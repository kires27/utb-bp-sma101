import time
import re

from yfinance.exceptions import YFRateLimitError

from lib.functions.netstats import incr_yf
from lib.module.printf import printf, level as lv
from constants.pipeline import MAX_RETRIES

# Pence-quoted symbols (LSE) report price and change in GBp while statements
# are in GBP — see normalize_gbp().
GBP_STYLE_CURRENCIES = ("GBp", "GBX")


def yf_data():
	'''Shared yfinance raw-request session (YfData) for non-Ticker sources.'''
	from yfinance.data import YfData

	return YfData()


def with_backoff(label: str, fn, *args, retries: int = MAX_RETRIES, **kwargs):
	'''Run fn with exponential backoff on Yahoo rate limits (YFRateLimitError).
	Other exceptions propagate. After `retries` exhausted: log ERROR, return
	None — callers treat None as "no data" (e.g. `with_backoff(...) or []`).'''
	for attempt in range(retries):
		incr_yf()
		try:
			return fn(*args, **kwargs)
		except YFRateLimitError as err:
			wait = 2 ** attempt
			printf(f"{label}: rate limited, retry in {wait}s ({err})", lv.WARNING)
			time.sleep(wait)
	printf(f"{label}: giving up after {retries} retries", lv.ERROR)
	return None


def normalize_gbp(price, change, currency):
	'''Pence-quoted symbols (LSE) report price and change in GBp; statements
	are in GBP. Scale both to pounds; marketCap is already base currency.
	Currency label normalized to the ISO code (GBP).'''
	if currency in GBP_STYLE_CURRENCIES:
		if price is not None:
			price = price / 100
		if change is not None:
			change = change / 100
		currency = "GBP"
	return price, change, currency


# DB statement fields and the statement line-item titles that feed them.
# yfinance uses Title Case row labels (both derive from the same Yahoo
# taxonomy), so one alias map serves the normalize step.
STATEMENT_FIELD_MAP: dict[str, list[str]] = {
	"total_revenue": ["total_revenue"],
	"gross_profit": ["gross_profit"],
	"net_income": ["net_income", "net_income_common_stockholders"],
	"operating_income": ["operating_income"],
	"basic_average_shares": ["basic_average_shares"],
	"diluted_average_shares": ["diluted_average_shares"],
	"otherunder_preferred_stock_dividend": ["otherunder_preferred_stock_dividend"],
	"total_assets": ["total_assets"],
	"current_assets": ["current_assets"],
	"total_liabilities_net_minority_interest": ["total_liabilities_net_minority_interest"],
	"current_liabilities": ["current_liabilities"],
	"net_tangible_assets": ["net_tangible_assets"],
	"stockholders_equity": ["stockholders_equity"],
	"retained_earnings": ["retained_earnings"],
	"share_issued": ["share_issued"],
	"ordinary_shares_number": ["ordinary_shares_number"],
	"treasury_shares_number": ["treasury_shares_number"],
	"preferred_shares_number": ["preferred_shares_number"],
	"cash_cash_equivalents_and_short_term_investments": ["cash_cash_equivalents_and_short_term_investments"],
	"total_debt": ["total_debt"],
	"free_cash_flow": ["free_cash_flow"],
	"capital_expenditure": ["capital_expenditure"],
	"operating_cash_flow": ["operating_cash_flow"],
}

STATEMENT_FIELDS: dict[str, list[str]] = {
	"income_statement": [
		"total_revenue", "net_income", "gross_profit", "operating_income",
		"basic_average_shares", "diluted_average_shares", "otherunder_preferred_stock_dividend",
	],
	"balance_sheet": [
		"total_assets", "current_assets", "total_liabilities_net_minority_interest",
		"current_liabilities", "net_tangible_assets", "stockholders_equity",
		"retained_earnings", "share_issued", "ordinary_shares_number", "treasury_shares_number",
		"preferred_shares_number",
		"cash_cash_equivalents_and_short_term_investments", "total_debt",
	],
	"cash_flow": [
		"free_cash_flow", "capital_expenditure", "operating_cash_flow",
	],
}

_normalized_cache: dict[str, str] = {}


def normalize_title(title: str) -> str:
	'''Normalize a statement line-item title to snake_case lookup key.'''
	cached = _normalized_cache.get(title)
	if cached is not None:
		return cached
	key = re.sub(r"[^a-z0-9]+", "_", title.strip().lower()).strip("_")
	_normalized_cache[title] = key
	return key


def pick_statement_value(fields: dict, db_field: str):
	'''Pick the first matching line-item value for a DB field from a normalized field dict.'''
	for alias in STATEMENT_FIELD_MAP[db_field]:
		if alias in fields:
			return fields[alias]
	return None
