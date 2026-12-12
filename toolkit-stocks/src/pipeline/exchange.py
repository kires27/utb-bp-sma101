'''Seed stock_exchange table from static exchange list (data/exchanges.py).
Idempotent: re-running updates session times, never duplicates rows.'''

from psycopg2 import sql

from lib.functions.data_types import utc_now
from lib.module.printf import printf, level as lv
from lib.supabase.init import get_connection
from lib.supabase.sql_functions import insert_rows_bulk
from lib.functions.stats import new_phase, count_symbol
import constants.db_tables as dbt
from data.exchanges import exchanges

SEED_COLUMNS = [
	"exchange_code", "mic", "short_name", "long_name", "country",
	"timezone", "open_time", "break_start_time", "break_end_time",
	"close_time", "week_pattern", "currency",
]


def _validate_seed() -> list[str]:
	'''Structural sanity of the static seed. Empty list = valid.'''
	errors = []
	seen = set()
	for ex in exchanges:
		code = ex.get("exchange_code")
		if not code:
			errors.append(f"missing exchange_code: {ex}")
			continue
		if code in seen:
			errors.append(f"duplicate exchange_code: {code}")
		seen.add(code)
		for field in ("short_name", "long_name", "timezone", "open_time", "close_time"):
			if not ex.get(field):
				errors.append(f"{code}: missing {field}")
		wp = ex.get("week_pattern", "1111100")
		if len(wp) != 7 or any(c not in "01" for c in wp):
			errors.append(f"{code}: bad week_pattern {wp!r}")
	return errors


def _seed_rows() -> list[dict]:
	'''Static seed -> row dicts (conflict key + all updated columns).'''
	return [
		{**{col: ex.get(col) for col in SEED_COLUMNS},
			"week_pattern": ex.get("week_pattern", "1111100"),
			"updated_at": utc_now()}
		for ex in exchanges
	]


def run_exchange(force: bool = False) -> dict:
	'''Seed the stock_exchange table. force is a no-op: upsert is idempotent.'''
	stats = new_phase("exchange", len(exchanges))

	seed_errors = _validate_seed()
	for err in seed_errors:
		printf(err, lv.ERROR)
	if seed_errors:
		count_symbol(stats, False, "seed")
		return stats

	# Bulk upsert: every non-key column from EXCLUDED, updated_at re-stamped.
	inserted = insert_rows_bulk(dbt.stock_exchange, _seed_rows(), conflict_keys=["exchange_code"])
	if inserted:
		count_symbol(stats, True, rows=inserted)
	else:
		count_symbol(stats, False, "seed")

	# Coverage check: every exchange in stock table should be in the seed.
	# Missing row = that exchange can't be session-gated later (reference data, not fatal).
	try:
		conn = get_connection()
		cursor = conn.cursor()
		cursor.execute(
			sql.SQL("SELECT DISTINCT exchange FROM {}").format(sql.Identifier(dbt.stock))
		)
		db_codes = {row[0] for row in cursor.fetchall() if row[0]}
		unmapped = db_codes - {ex["exchange_code"] for ex in exchanges}
		for code in sorted(unmapped):
			printf(f"Exchange {code!r} in stock table missing from seed", lv.WARNING)
	except Exception as err:
		printf(f"Coverage check failed: {err}", lv.WARNING)

	return stats
