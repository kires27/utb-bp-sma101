from datasource.logodev import LogoDevSource
from datasource.logostream import (
	LogoFetchError, LogoNotFound, LogoPlaceholder, LogoStreamSource, label,
)
from lib.functions.logo_style import style_logo
from lib.module.printf import log_tb, level as lv
from lib.supabase.storage import upload_logo


def _fetch_logo(symbol: str, providers: list[tuple[str, object]]) -> tuple[bytes | None, str]:
	'''Try each provider in order. Returns (data, "ok"), (None, "missing") or
	(None, "failed").
	missing = at least one provider answered "no logo" (404 / placeholder)
	          and none errored.
	failed  = a provider errored and none produced a logo -> retried next run.
	'''
	answered_no_logo = False
	errors: list[tuple[str, Exception]] = []
	for name, source in providers:
		try:
			return source.logo(symbol), "ok"
		except (LogoNotFound, LogoPlaceholder):
			answered_no_logo = True
		except LogoFetchError as err:
			errors.append((name, err))
	for name, err in errors:
		log_tb(err, lv.ERROR, f"{name} {label(symbol)}")
	if errors:
		return None, "failed"
	return None, "missing" if answered_no_logo else "failed"


def fetch_missing_logos(symbols: list[str], stored_rows: dict, force: bool = False, source=None, fallback=None) -> dict:
	'''Fetch + upload logos for symbols whose stock.logo is NULL (or all when
	force). Overview calls this on its freshness-gated symbol list, so a logo
	is downloaded once per symbol and never again.

	logostream is the primary provider; logo.dev is the fallback, tried on any
	primary failure (404 / placeholder SVG / network). The logo is styled
	(desaturation + neumorphic inset) before upload.

	Returns {"urls": {symbol: public URL}, "missing": [...], "failed": [...]}.
	missing  = no provider has a real logo -> stock.logo stays NULL, info log;
	failed   = network/auth/storage error -> log_tb(ERROR), retried next run.
	'''
	source = source or LogoStreamSource()
	fallback = fallback or LogoDevSource()
	providers = [("logostream", source), ("logo.dev", fallback)]
	urls: dict[str, str] = {}
	missing: list[str] = []
	failed: list[str] = []

	for symbol in symbols:
		if not force and (stored_rows.get(symbol) or {}).get("logo"):
			continue

		data, outcome = _fetch_logo(symbol, providers)
		if outcome == "missing":
			missing.append(symbol)
			continue
		if outcome == "failed":
			failed.append(symbol)
			continue

		try:
			data = style_logo(data)
		except Exception as err:
			log_tb(err, lv.ERROR, f"logo style {label(symbol)}")
			failed.append(symbol)
			continue

		try:
			urls[symbol] = upload_logo(symbol, data)
		except Exception as err:
			log_tb(err, lv.ERROR, f"storage {label(symbol)}")
			failed.append(symbol)

	return {"urls": urls, "missing": missing, "failed": failed}
