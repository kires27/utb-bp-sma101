from datasource.base import yf_data, with_backoff, normalize_gbp
from lib.module.printf import printf, level as lv, log_tb


CHUNK_SIZE = 500
QUOTE_URL = "https://query1.finance.yahoo.com/v7/finance/quote"


class QuotesBatchSource:
	'''
	Batched v7/finance/quote source via yfinance's own request machinery
	(YfData.get_raw_json). One request per <=500-symbol chunk: Yahoo's rate
	limiter counts requests, not payload size, so batching is ~free.

	Returns the same normalized quote dict as YFinanceSource.quote() plus
	extra gating fields (market_state, currency, volume) the quote phase
	uses to skip closed markets. No DB writes.
	'''

	def __init__(self, chunk_size: int = CHUNK_SIZE):
		self._data = yf_data()
		self._chunk_size = chunk_size

	def _chunks(self, symbols: list[str]):
		for i in range(0, len(symbols), self._chunk_size):
			yield symbols[i:i + self._chunk_size]

	def _fetch_chunk(self, symbols: list[str]) -> list[dict]:
		'''Raw quote records for one chunk, with backoff on rate limits.'''

		def fetch():
			resp = self._data.get_raw_json(QUOTE_URL, params={"symbols": ",".join(symbols)})
			return resp.get("quoteResponse", {}).get("result") or []

		return with_backoff(f"quotes_batch (chunk of {len(symbols)})", fetch) or []

	def fetch(self, symbols: list[str]) -> dict[str, dict]:
		'''symbol -> normalized quote dict; symbols absent from Yahoo response are omitted.'''
		out: dict[str, dict] = {}
		for chunk in self._chunks(symbols):
			try:
				records = self._fetch_chunk(chunk)
			except Exception as err:
				log_tb(err, lv.ERROR, "quotes_batch chunk failed")
				continue
			for record in records:
				symbol = record.get("symbol")
				if not symbol:
					continue
				out[symbol] = self._normalize(record)
		printf(f"quotes_batch: {len(out)}/{len(symbols)} symbols fetched", lv.INFO)
		return out

	@staticmethod
	def _normalize(record: dict) -> dict:
		'''
		Raw v7/quote record -> normalized quote dict. Same five contract keys
		as YFinanceSource.quote() (stock_price, market_cap, change, change_pct,
		regular_market_time) + gating extras.
		'''
		price = record.get("regularMarketPrice")
		change = record.get("regularMarketChange")
		# Pence-quoted symbols (LSE): statements are in GBP, scale to pounds.
		price, change, currency = normalize_gbp(price, change, record.get("currency"))

		return {
			"stock_price": price,
			"market_cap": record.get("marketCap"),
			"regular_market_change": change,
			"regular_market_change_percent": record.get("regularMarketChangePercent"),
			"regular_market_time": record.get("regularMarketTime"),
			# gating extras (not part of build_quote_row contract)
			"market_state": record.get("marketState"),
			"currency": currency,
			"volume": record.get("regularMarketVolume"),
			"previous_close": record.get("regularMarketPreviousClose"),
		}
