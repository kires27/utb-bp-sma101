import os

import requests

from datasource.logostream import LogoFetchError, LogoNotFound
from lib.functions.netstats import incr_logo

# Fallback stock logo provider (logo.dev CDN). Tried when logostream has no
# real logo (404 or its generated ticker-text SVG) or fails outright, so a
# symbol is only left without a logo when both providers lack it.
# `token` takes the PUBLISHABLE key (pk_); the secret sk_ key is for
# api.logo.dev and is rejected here with 401.
API_BASE = "https://img.logo.dev/ticker"
TIMEOUT_SECONDS = 20


class LogoDevSource:
	'''Per-symbol PNG logo fetch from img.logo.dev (512x512, no SVG).'''

	def __init__(self, api_key: str | None = None):
		self._api_key = api_key if api_key is not None else os.environ.get("LOGODEV_CDN", "")

	def logo(self, symbol: str) -> bytes:
		'''PNG bytes for one symbol. Raises LogoNotFound when the provider has
		no logo, LogoFetchError on anything else.'''
		if not self._api_key:
			raise LogoFetchError("LOGODEV_CDN is not set")

		incr_logo()
		try:
			resp = requests.get(
				f"{API_BASE}/{symbol}",
				params={
					"token": self._api_key,
					"format": "png",
					"size": 512,
					# 404 instead of the generated monogram: a 200 monogram
					# would be styled and stored as fake initials branding,
					# duplicating the web app's own letter avatar.
					"fallback": "404",
				},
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
		if not content_type.startswith("image/png"):
			raise LogoFetchError(f"{symbol}: unexpected content-type {content_type!r}")
		if not resp.content:
			raise LogoFetchError(f"{symbol}: empty body")

		return resp.content
