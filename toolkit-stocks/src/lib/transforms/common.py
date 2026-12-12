from lib.functions.data_types import utc_now_iso
from lib.supabase.sql_functions import get_statements_by_stock
import constants.db_tables as dbt


def require_stock_id(stock_id: int) -> None:
	'''Guard for build_* transforms — raise inside the caller's try block
	so log_tb logs it with the frame location.'''
	if stock_id is None:
		raise TypeError("stock_id is None")


def ttm_anchor(stock_id: int, cash_flows: list[dict] | None = None) -> tuple[str, str]:
	'''(fiscal_date, "TTM") anchor for analysis-table rows. Latest cash-flow
	filing date is the anchor because TTM needs a full cash-flow window.'''
	if cash_flows is None:
		cash_flows = get_statements_by_stock(stock_id, dbt.cash_flow, 1)
	return cash_flows[0].get("fiscal_date").isoformat(), "TTM"


def analysis_envelope(stock_id: int, fiscal_date: str, period: str, metrics: dict) -> dict:
	'''Standard {data: {...}, fiscal_date, period} payload upserted into
	stock_financial_analysis by the fa / fqs phases.'''
	return {
		"data": {
			"stock_id": stock_id,
			"fiscal_date": fiscal_date,
			"period": period,
			"maintenance_update": utc_now_iso(),
			**metrics,
		},
		"fiscal_date": fiscal_date,
		"period": period,
	}
