import json

from lib.functions.data_types import utc_now
from lib.module.printf import level as lv, log_tb
from constants.pipeline import SYMBOL_COL_WIDTH


def build_overview_row(symbol: str, info: dict, db_meta: dict) -> dict:
	'''
	Map a yfinance info record to a stock-table row.

	info: yfinance info dict; key_executives come from info.companyOfficers.
	db_meta: existing {name, exchange} from DB - wins over fallbacks,
	keeps old values alive on upsert (omitted keys are not updated).

	NOTE: Standard GICS convention — stock.sector stores the broad sector
	(Technology, Healthcare, ...), stock.industry the fine-grained industry
	(Consumer Electronics, Banks - Diversified, ...).
	'''
	try:
		row = {
			"maintenance_update": utc_now(),
			"address": info.get("address1"),
			"description": info.get("longBusinessSummary"),
			"employees": info.get("fullTimeEmployees"),
			"sector": info.get("sector"),
			"industry": info.get("industry"),
			"key_executives": json.dumps(info.get("companyOfficers") or []),
			"phone_number": info.get("phone"),
			"website": info.get("website"),
			"symbol": symbol,
			"logo": None,
			"city": info.get("city"),
			"country": info.get("country"),
			"zip": info.get("zip"),
		}

		name = db_meta.get("name") or info.get("longName") or info.get("shortName")
		exchange = db_meta.get("exchange") or info.get("fullExchangeName") or info.get("exchange")
		if name:
			row["name"] = name
		if exchange:
			row["exchange"] = exchange

		# Reporting currency of the financial statements (yfinance
		# financialCurrency), NOT the trading currency — differs for ADRs.
		fin_ccy = info.get("financialCurrency")
		if fin_ccy:
			row["statement_currency"] = fin_ccy

		return row
	except Exception as err:
		log_tb(err, lv.ERROR, f"{symbol:<{SYMBOL_COL_WIDTH}}")
		return {}