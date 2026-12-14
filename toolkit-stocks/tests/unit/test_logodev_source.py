'''LogoDevSource: request shape + outcome mapping.

404 (fallback=404) -> LogoNotFound, anything else -> LogoFetchError.
'''
import pytest

import datasource.logodev as ld


class FakeResponse:
	def __init__(self, status_code=200, content=b"png-bytes", content_type="image/png", text=""):
		self.status_code = status_code
		self.content = content
		self.headers = {"Content-Type": content_type}
		self.text = text


def _patch_get(monkeypatch, response=None, error=None):
	calls = []

	def fake_get(url, params=None, headers=None, timeout=None):
		calls.append({"url": url, "params": params, "headers": headers, "timeout": timeout})
		if error is not None:
			raise error
		return response

	monkeypatch.setattr(ld.requests, "get", fake_get)
	return calls


def test_logo_request_shape(monkeypatch):
	calls = _patch_get(monkeypatch, FakeResponse(content=b"abc"))

	data = ld.LogoDevSource("pk_secret").logo("JPM")

	assert data == b"abc"
	assert calls[0]["url"] == f"{ld.API_BASE}/JPM"
	assert calls[0]["params"] == {
		"token": "pk_secret",
		"format": "png",
		"size": 512,
		# critical: without it the CDN returns a 200 monogram instead of 404
		"fallback": "404",
	}
	# key travels in the query param, not a header
	assert calls[0]["headers"] is None


def test_missing_logo_raises_not_found(monkeypatch):
	_patch_get(monkeypatch, FakeResponse(status_code=404, content=b'{"error":"not found"}', text='{"error":"not found"}'))

	with pytest.raises(ld.LogoNotFound):
		ld.LogoDevSource("pk_secret").logo("NOPE.XX")


@pytest.mark.parametrize("status", [401, 429, 500, 503])
def test_http_errors_raise_fetch_error(monkeypatch, status):
	_patch_get(monkeypatch, FakeResponse(status_code=status, content=b"{}", text="{}"))

	with pytest.raises(ld.LogoFetchError):
		ld.LogoDevSource("pk_secret").logo("JPM")


def test_non_png_body_raises_fetch_error(monkeypatch):
	_patch_get(monkeypatch, FakeResponse(content_type="application/json", content=b"{}"))

	with pytest.raises(ld.LogoFetchError):
		ld.LogoDevSource("pk_secret").logo("JPM")


def test_empty_body_raises_fetch_error(monkeypatch):
	_patch_get(monkeypatch, FakeResponse(content=b""))

	with pytest.raises(ld.LogoFetchError):
		ld.LogoDevSource("pk_secret").logo("JPM")


def test_network_error_raises_fetch_error(monkeypatch):
	import requests
	_patch_get(monkeypatch, error=requests.ConnectionError("boom"))

	with pytest.raises(ld.LogoFetchError):
		ld.LogoDevSource("pk_secret").logo("JPM")


def test_missing_api_key_raises_fetch_error(monkeypatch):
	calls = _patch_get(monkeypatch, FakeResponse())

	with pytest.raises(ld.LogoFetchError):
		ld.LogoDevSource("").logo("JPM")
	assert calls == []  # no request attempted without a key


def test_each_request_is_counted_for_workflow_logs(monkeypatch):
	import lib.functions.netstats as ns

	monkeypatch.setattr(ns, "_counters", {"yfinance": 0, "db": 0, "logo": 0})
	_patch_get(monkeypatch, FakeResponse(status_code=404, content=b""))

	with pytest.raises(ld.LogoNotFound):
		ld.LogoDevSource("pk_secret").logo("NOPE.XX")

	assert ns.snapshot()["logo"] == 1
