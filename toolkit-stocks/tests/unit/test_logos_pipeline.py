'''pipeline.logos: which symbols get a download, the three outcomes
(ok / missing 404 / failed error), and the logostream -> logo.dev fallback.
Upload is stubbed — no Storage calls, no network.'''
import pytest

import pipeline.logos as pl
from datasource.logostream import LogoFetchError, LogoNotFound, LogoPlaceholder

URL = "https://project.supabase.co/storage/v1/object/public/logos/{}.png"


class FakeSource:
	def __init__(self, missing=(), failed=(), placeholder=()):
		self.missing = set(missing)
		self.failed = set(failed)
		self.placeholder = set(placeholder)
		self.requested = []

	def logo(self, symbol):
		self.requested.append(symbol)
		if symbol in self.missing:
			raise LogoNotFound(symbol)
		if symbol in self.failed:
			raise LogoFetchError(f"{symbol}: HTTP 500")
		if symbol in self.placeholder:
			raise LogoPlaceholder(symbol)
		return b"png-bytes"


class MissingSource:
	'''Fallback that never has a logo — the default so tests cannot hit the
	real logo.dev CDN (explicit fallback= is passed where it matters).'''

	def logo(self, symbol):
		raise LogoNotFound(symbol)


@pytest.fixture(autouse=True)
def fake_upload(monkeypatch):
	uploads = []

	def upload(symbol, data):
		uploads.append((symbol, data))
		return URL.format(symbol)

	monkeypatch.setattr(pl, "upload_logo", upload)
	# FakeSource bytes are not real PNGs — skip the Pillow transform here
	# (it has its own test module) so these tests exercise only the flow.
	monkeypatch.setattr(pl, "style_logo", lambda data: data)
	monkeypatch.setattr(pl, "LogoDevSource", MissingSource)
	return uploads


def test_fetches_only_symbols_without_stored_logo(fake_upload):
	source = FakeSource()
	stored = {"AAA": {"logo": URL.format("AAA")}, "BBB": {"logo": None}}

	out = pl.fetch_missing_logos(["AAA", "BBB", "CCC"], stored, source=source)

	assert source.requested == ["BBB", "CCC"]
	assert sorted(out["urls"]) == ["BBB", "CCC"]
	assert out["urls"]["BBB"] == URL.format("BBB")
	assert [s for s, _ in fake_upload] == ["BBB", "CCC"]


def test_force_reuploads_stored_logo(fake_upload):
	source = FakeSource()
	stored = {"AAA": {"logo": URL.format("AAA")}}

	out = pl.fetch_missing_logos(["AAA"], stored, force=True, source=source)

	assert source.requested == ["AAA"]
	assert out["urls"]["AAA"] == URL.format("AAA")


def test_not_found_is_missing_not_failed(fake_upload):
	source = FakeSource(missing=["NOPE"])
	stored = {"NOPE": {"logo": None}}

	out = pl.fetch_missing_logos(["NOPE"], stored, source=source)

	assert out == {"urls": {}, "missing": ["NOPE"], "failed": []}
	assert fake_upload == []


def test_placeholder_is_missing_not_failed(fake_upload):
	source = FakeSource(placeholder=["JPM"])
	stored = {"JPM": {"logo": None}}

	out = pl.fetch_missing_logos(["JPM"], stored, source=source)

	assert out == {"urls": {}, "missing": ["JPM"], "failed": []}
	assert fake_upload == []


def test_fetch_error_is_failed_not_missing(fake_upload):
	source = FakeSource(failed=["AAA"])

	out = pl.fetch_missing_logos(["AAA"], {}, source=source)

	assert out == {"urls": {}, "missing": [], "failed": ["AAA"]}
	assert fake_upload == []


def test_placeholder_falls_back_to_secondary(fake_upload):
	'''logostream placeholder SVG (no real logo) -> logo.dev logo is used.'''
	primary = FakeSource(placeholder=["JPM"])
	backup = FakeSource()

	out = pl.fetch_missing_logos(["JPM"], {"JPM": {"logo": None}}, source=primary, fallback=backup)

	assert out == {"urls": {"JPM": URL.format("JPM")}, "missing": [], "failed": []}
	assert backup.requested == ["JPM"]
	assert [s for s, _ in fake_upload] == ["JPM"]


def test_primary_error_falls_back_to_secondary(fake_upload):
	primary = FakeSource(failed=["AAA"])
	backup = FakeSource()

	out = pl.fetch_missing_logos(["AAA"], {}, source=primary, fallback=backup)

	assert out == {"urls": {"AAA": URL.format("AAA")}, "missing": [], "failed": []}
	assert backup.requested == ["AAA"]


def test_both_sources_missing_is_missing(fake_upload):
	primary = FakeSource(missing=["NOPE"])
	backup = FakeSource(missing=["NOPE"])

	out = pl.fetch_missing_logos(["NOPE"], {}, source=primary, fallback=backup)

	assert out == {"urls": {}, "missing": ["NOPE"], "failed": []}
	assert backup.requested == ["NOPE"]
	assert fake_upload == []


def test_primary_ok_never_calls_fallback(fake_upload):
	primary = FakeSource()
	backup = FakeSource()

	out = pl.fetch_missing_logos(["AAA"], {}, source=primary, fallback=backup)

	assert out["urls"]["AAA"] == URL.format("AAA")
	assert backup.requested == []


def test_primary_error_and_fallback_missing_is_failed(fake_upload):
	'''An errored primary still deserves a retry next run, even though the
	fallback explicitly answered "no logo".'''
	primary = FakeSource(failed=["AAA"])
	backup = FakeSource(missing=["AAA"])

	out = pl.fetch_missing_logos(["AAA"], {}, source=primary, fallback=backup)

	assert out == {"urls": {}, "missing": [], "failed": ["AAA"]}


def test_both_sources_failed_is_failed(fake_upload):
	primary = FakeSource(failed=["AAA"])
	backup = FakeSource(failed=["AAA"])

	out = pl.fetch_missing_logos(["AAA"], {}, source=primary, fallback=backup)

	assert out == {"urls": {}, "missing": [], "failed": ["AAA"]}
	assert fake_upload == []


def test_upload_error_is_failed(monkeypatch):
	def broken_upload(symbol, data):
		raise RuntimeError("storage down")

	monkeypatch.setattr(pl, "upload_logo", broken_upload)

	out = pl.fetch_missing_logos(["AAA"], {}, source=FakeSource())

	assert out == {"urls": {}, "missing": [], "failed": ["AAA"]}


def test_uploaded_url_is_written_once(fake_upload):
	source = FakeSource()

	out = pl.fetch_missing_logos(["AAA", "AAA"], {}, source=source)

	# Duplicate symbols cannot happen in a run (universe is unique) but the
	# map stays consistent if they did: one entry, last URL wins.
	assert out["urls"] == {"AAA": URL.format("AAA")}
