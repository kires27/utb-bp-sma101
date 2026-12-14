import os

import requests

from constants.pipeline import SYMBOL_COL_WIDTH
from lib.functions.netstats import incr_logo

# Stock logo provider (logostream.dev). One download per symbol; the bytes
# land in Supabase Storage (see lib/supabase/storage.py), so the web app never
# hotlinks the provider and its monthly quota is irrelevant.
API_BASE = "https://api.logostream.dev/stocks/symbol"
QUERY = "format=png&shape=square&size=512"
TIMEOUT_SECONDS = 20


class LogoNotFound(Exception):
	'''Provider has no logo for this symbol (404). Expected, not an error —
	stock.logo stays NULL and the next overview cycle retries.'''


class LogoPlaceholder(Exception):
	'''Provider has no real logo and returned its generated fallback instead:
	a dark #1E1E1E tile with the ticker as white text (SVG — for it the
	format=png param is ignored). Treated like LogoNotFound downstream:
	stock.logo stays NULL, the web app shows its letter avatar, and the
	next overview cycle retries in case a real logo appears.'''


class LogoFetchError(Exception):
	'''Provider/network/auth failure (401, 5xx, timeout, non-PNG body).'''


class LogoStreamSource:
	'''Per-symbol PNG logo fetch. shape=square bakes the brand-colored
	background in; the default response is a transparent glyph SVG.'''

	def __init__(self, api_key: str | None = None):
		# Header is x-api-key, NOT Authorization: Bearer (401 otherwise).
		self._api_key = api_key if api_key is not None else os.environ.get("LOGOSTREAM_API", "")

	def logo(self, symbol: str) -> bytes:
		'''PNG bytes for one symbol. Raises LogoNotFound / LogoPlaceholder
		when the provider has no real logo (404 / generated SVG fallback),
		LogoFetchError on anything else.'''
		if not self._api_key:
			raise LogoFetchError("LOGOSTREAM_API is not set")

		incr_logo()
		try:
			resp = requests.get(
				f"{API_BASE}/{symbol}",
				params={"format": "png", "shape": "square", "size": 512},
				headers={"x-api-key": self._api_key},
				timeout=TIMEOUT_SECONDS,
			)
		except requests.RequestException as err:
			raise LogoFetchError(f"{symbol}: {err}") from err

		if resp.status_code == 404:
			raise LogoNotFound(symbol)
		if resp.status_code != 200:
			raise LogoFetchError(
				f"{symbol}: HTTP {resp.status_code} {resp.text[:120]!r}"
			)

		content_type = resp.headers.get("Content-Type", "")
		if content_type.startswith("image/svg+xml"):
			raise LogoPlaceholder(symbol)
		if not content_type.startswith("image/png"):
			raise LogoFetchError(f"{symbol}: unexpected content-type {content_type!r}")
		if not resp.content:
			raise LogoFetchError(f"{symbol}: empty body")

		return resp.content


def label(symbol: str) -> str:
	'''Log label in the repo's symbol column format.'''
	return f"{symbol:<{SYMBOL_COL_WIDTH}}"
