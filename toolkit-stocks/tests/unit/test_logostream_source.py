'''LogoStreamSource: request shape + tri-state outcome mapping.

404 -> LogoNotFound (expected, no logo), anything else -> LogoFetchError.
'''
import pytest

import datasource.logostream as ls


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

	monkeypatch.setattr(ls.requests, "get", fake_get)
	return calls


def test_logo_request_shape(monkeypatch):
	calls = _patch_get(monkeypatch, FakeResponse(content=b"abc"))

	data = ls.LogoStreamSource("secret").logo("VOD.L")

	assert data == b"abc"
	assert calls[0]["url"] == f"{ls.API_BASE}/VOD.L"
	assert calls[0]["params"] == {"format": "png", "shape": "square", "size": 512}
	# provider wants x-api-key; Bearer is rejected with 401
	assert calls[0]["headers"] == {"x-api-key": "secret"}


def test_missing_logo_raises_not_found(monkeypatch):
	_patch_get(monkeypatch, FakeResponse(status_code=404, content=b"", text="not found"))

	with pytest.raises(ls.LogoNotFound):
		ls.LogoStreamSource("secret").logo("NOPE")


@pytest.mark.parametrize("status", [401, 429, 500, 503])
def test_http_errors_raise_fetch_error(monkeypatch, status):
	_patch_get(monkeypatch, FakeResponse(status_code=status, content=b'{"error":"nope"}', text='{"error":"nope"}'))

	with pytest.raises(ls.LogoFetchError):
		ls.LogoStreamSource("secret").logo("AAPL")


def test_placeholder_svg_raises_placeholder(monkeypatch):
	# Provider fallback for symbols with no real logo: dark ticker-text tile
	# as SVG (format=png ignored) — expected, like 404, not an error.
	_patch_get(monkeypatch, FakeResponse(content_type="image/svg+xml", content=b"<svg/>"))

	with pytest.raises(ls.LogoPlaceholder):
		ls.LogoStreamSource("secret").logo("JPM")


def test_non_png_body_raises_fetch_error(monkeypatch):
	_patch_get(monkeypatch, FakeResponse(content_type="text/html", content=b"<html/>"))

	with pytest.raises(ls.LogoFetchError):
		ls.LogoStreamSource("secret").logo("AAPL")


def test_empty_body_raises_fetch_error(monkeypatch):
	_patch_get(monkeypatch, FakeResponse(content=b""))

	with pytest.raises(ls.LogoFetchError):
		ls.LogoStreamSource("secret").logo("AAPL")


def test_network_error_raises_fetch_error(monkeypatch):
	import requests
	_patch_get(monkeypatch, error=requests.ConnectionError("boom"))

	with pytest.raises(ls.LogoFetchError):
		ls.LogoStreamSource("secret").logo("AAPL")


def test_missing_api_key_raises_fetch_error(monkeypatch):
	calls = _patch_get(monkeypatch, FakeResponse())

	with pytest.raises(ls.LogoFetchError):
		ls.LogoStreamSource("").logo("AAPL")
	assert calls == []  # no request attempted without a key


def test_each_request_is_counted_for_workflow_logs(monkeypatch):
	import lib.functions.netstats as ns

	monkeypatch.setattr(ns, "_counters", {"yfinance": 0, "db": 0, "logo": 0})
	_patch_get(monkeypatch, FakeResponse(status_code=404, content=b""))

	with pytest.raises(ls.LogoNotFound):
		ls.LogoStreamSource("secret").logo("NOPE")

	assert ns.snapshot()["logo"] == 1
