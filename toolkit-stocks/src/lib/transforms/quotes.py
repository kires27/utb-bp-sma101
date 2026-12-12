from datetime import datetime, timezone

from lib.functions.data_types import time_to_timestamptz, datetime_to_timestamptz, utc_now, rounded
from lib.module.printf import level as lv, log_tb
from lib.transforms.common import require_stock_id
from constants.pipeline import SYMBOL_COL_WIDTH


QUOTE_DECIMALS = 2


def build_quote_row(symbol: str, stock_id: int, quote: dict) -> dict:
	'''
	quote: normalized {stock_price, market_cap, regular_market_change_percent,
	regular_market_change, regular_market_time, source}.
	'''
	try:
		if not isinstance(symbol, str):
			raise TypeError(f"symbol has wrong data type: {type(symbol)}")
		require_stock_id(stock_id)

		row = {
			"stock_id": stock_id,
			"maintenance_update": utc_now(),
			"stock_price": quote.get("stock_price"),
			"market_cap": quote.get("market_cap"),
			"regular_market_change_percent": rounded(quote.get("regular_market_change_percent"), QUOTE_DECIMALS),
			"regular_market_change": rounded(quote.get("regular_market_change"), QUOTE_DECIMALS),
			"currency": quote.get("currency"),
		}

		raw_time = quote.get("regular_market_time")
		if raw_time:
			row["regular_market_time"] = time_to_timestamptz(
				str(raw_time), "%Y-%m-%d %H:%M:%S"
			) if isinstance(raw_time, str) else datetime_to_timestamptz(datetime.fromtimestamp(int(raw_time), tz=timezone.utc))

		return row
	except Exception as err:
		log_tb(err, lv.ERROR, f"{symbol:<{SYMBOL_COL_WIDTH}}")
		return {}
