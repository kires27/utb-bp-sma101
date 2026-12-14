import json

from lib.functions.data_types import utc_now
from lib.functions.stats import count_symbol, new_phase
from lib.transforms import build_overview_row
from lib.module.printf import printf, level as lv
from lib.supabase.sql_functions import (
	get_stock_overview_rows, get_stale_stock_ids, insert_data_statement, update_row,
)
import constants.db_tables as dbt
from constants.pipeline import OVERVIEW_MAX_AGE_DAYS, SYMBOL_COL_WIDTH
from .context import refresh_ids, force_full
from .logos import fetch_missing_logos

# Caps the "no logo" symbol list in the per-run summary line.
LOGO_LIST_CAP = 20

# Never diffed: maintenance_update is the freshness stamp itself (moves only
# on a real change), and logo is always None on the fetched side (the old
# suppress trigger never compared it either).
DIFF_SKIP_KEYS = {"maintenance_update", "logo"}


def _differs(new, old) -> bool:
	'''True when the fetched overview value differs from the stored one.
	Handles type quirks of the Postgres round-trip: numeric columns come
	back as Decimal, jsonb (key_executives) comes back as a list while the
	fetched side carries a JSON string.'''
	if isinstance(new, (int, float)) or isinstance(old, (int, float)):
		try:
			return float(new) != float(old)
		except (TypeError, ValueError):
			pass
	if isinstance(new, str) and isinstance(old, (list, dict)):
		try:
			new = json.loads(new)
		except ValueError:
			return True
	elif isinstance(old, str) and isinstance(new, (list, dict)):
		try:
			old = json.loads(old)
		except ValueError:
			return True
	return new != old


def run_overview(ctx):
	yfs = ctx.yfs
	stats = new_phase("overview", len(ctx.symbols))

	force, full = force_full(ctx)
	targets = ctx.symbols
	if not force and not full:
		# Fresh = maintenance_update within OVERVIEW_MAX_AGE_DAYS (overview
		# only writes rows whose cells changed -> recent stamp = profile
		# already synced).
		stale_ids = get_stale_stock_ids(
			[ctx.stock_ids[s] for s in targets if ctx.stock_ids.get(s) is not None],
			OVERVIEW_MAX_AGE_DAYS,
		)
		targets = [s for s in targets if ctx.stock_ids.get(s) in stale_ids]
		stats["skipped_fresh"] = len(ctx.symbols) - len(targets)
		printf(
			f"overview: fetching {len(targets)}/{len(ctx.symbols)} (stale: no profile refresh "
			f"in >{OVERVIEW_MAX_AGE_DAYS}d); skipped {stats['skipped_fresh']} fresh",
			lv.INFO,
		)
	else:
		printf(f"overview: {'force' if force else 'full'} set, fetching all symbols", lv.INFO)

	# Stored rows for change detection: identical profiles are skipped before
	# any write, changed ones are written as a partial update (changed cells
	# + fresh stamp only).
	existing_rows = get_stock_overview_rows(
		[ctx.stock_ids[s] for s in targets if ctx.stock_ids.get(s) is not None]
	)

	def yf_profile(sym):
		return yfs.profile(sym)

	infos = yfs.map_symbols(yf_profile, targets, "overview")
	rows = []
	for symbol, info in infos.items():
		row = build_overview_row(symbol, info, ctx.symbol_meta.get(symbol, {}) or {})
		if not row.get("name"):
			printf(f"{symbol:<{SYMBOL_COL_WIDTH}}: no name resolved, skipping overview row", lv.WARNING)
			count_symbol(stats, False, symbol)
			continue
		rows.append(row)

	# Logos ride the same freshness gate as the profile fetch: one download
	# per symbol into Storage. A stored URL is never refetched (it is
	# immutable, the object is overwritten in place) unless --force.
	logo_targets = [
		row["symbol"] for row in rows
		if force or not (existing_rows.get(row["symbol"]) or {}).get("logo")
	]
	logos = fetch_missing_logos(logo_targets, existing_rows, force=force)

	for row in rows:
		if not row:
			continue
		symbol = row["symbol"]
		existing = existing_rows.get(symbol)
		logo_url = logos["urls"].get(symbol)
		if existing is not None:
			changed = {
				k: v for k, v in row.items()
				if k not in DIFF_SKIP_KEYS and _differs(v, existing.get(k))
			}
			if logo_url:
				changed["logo"] = logo_url
			if not changed:
				stats["skipped_unchanged"] = stats.get("skipped_unchanged", 0) + 1
				# Healthy symbol: count ok so verify's failed = total - ok -
				# skipped_fresh does not mistake unchanged for a failure.
				count_symbol(stats, True)
				continue
			# Partial update: changed cells + fresh stamp only. Must go
			# through a plain UPDATE — an upsert of a partial row dies on
			# the INSERT half (stock.name is NOT NULL with no default and
			# Postgres evaluates the INSERT row before conflict resolution).
			row = {**changed, "maintenance_update": utc_now()}
		else:
			# Full row path (insert, or stored-row read failed): build row
			# carries logo=None, so set the fresh URL here.
			row["logo"] = logo_url
		if ctx.stock_ids.get(symbol) is not None:
			# Known symbol: UPDATE (partial after diff, full when the
			# stored-row read failed and change detection was skipped).
			rows_written = update_row(dbt.stock, row, {"symbol": symbol}, label=symbol)
		else:
			# Unknown symbol (discovery flow): full row insert; the name
			# guard above guarantees NOT NULL columns are populated.
			rows_written = insert_data_statement(row, dbt.stock, label=symbol)
		count_symbol(stats, True, rows=rows_written)

	updated = stats["symbols_ok"] - stats.get("skipped_unchanged", 0)
	printf(
		f"overview: {updated} updated, {stats.get('skipped_unchanged', 0)} unchanged "
		f"(fetched profile identical to stored), {len(stats['failed_symbols'])} failed",
		lv.INFO,
	)
	stats["logo_fetched"] = len(logos["urls"])
	stats["logo_missing"] = len(logos["missing"])
	stats["logo_failed"] = len(logos["failed"])
	printf(
		f"logo: fetched {stats['logo_fetched']}, missing {stats['logo_missing']}, "
		f"failed {stats['logo_failed']}",
		lv.ERROR if logos["failed"] else lv.INFO,
	)
	if logos["missing"]:
		printf(
			f"logo: no provider logo for "
			f"{', '.join(logos['missing'][:LOGO_LIST_CAP])}"
			f"{' ...' if len(logos['missing']) > LOGO_LIST_CAP else ''}",
			lv.INFO,
		)
	refresh_ids(ctx)
	return stats
