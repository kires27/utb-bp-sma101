
from lib.functions.data_types import rounded, rounded_int
from lib.module.printf import level as lv, log_tb
from lib.transforms.common import require_stock_id
from constants.pipeline import SYMBOL_COL_WIDTH


PRICE_DECIMALS = 4


def build_price_rows(symbol: str, stock_id: int, rows_desc: list[dict], latest_date) -> list[dict]:
	'''
	Transform price history into DB rows, incremental: only dates on/after
	latest_date are emitted (None = full history, e.g. --force).

	Rows are as-traded OHLCV; adjustment (dividends/splits) is derived on
	read from stock_dividend + stock_split, not stored.
	Prices are rounded to PRICE_DECIMALS — float64 sources carry binary
	noise (e.g. 342.6700134277344) that pollutes the numeric columns.
	'''
	try:
		require_stock_id(stock_id)

		rows = []
		for row in rows_desc:
			d = str(row["date"])[:10]
			if latest_date is not None and d < str(latest_date):
				continue

			close = rounded(row["close"], PRICE_DECIMALS)
			if close is None:
				continue

			rows.append({
				"stock_id": stock_id,
				"date": d,
				"open": rounded(row.get("open"), PRICE_DECIMALS),
				"high": rounded(row.get("high"), PRICE_DECIMALS),
				"low": rounded(row.get("low"), PRICE_DECIMALS),
				"close": close,
				"volume": rounded_int(row.get("volume")),
			})

		return rows
	except Exception as err:
		log_tb(err, lv.ERROR, f"{symbol:<{SYMBOL_COL_WIDTH}}")
		return []
