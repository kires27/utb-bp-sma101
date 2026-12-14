'''run_overview: Python-side change detection (no DB trigger).
_differs type-quirk cases + unchanged rows skip the write, changed rows
write a partial update (changed cells + fresh stamp only).'''
from types import SimpleNamespace

import pytest

import pipeline.overview as ov
from pipeline.overview import _differs, run_overview


class FakeCtx:
	def __init__(self, symbols, known=True, force=False):
		self.args = SimpleNamespace(force=force, full=False)
		self.symbols = symbols
		# known=False simulates symbols not yet in stock (discovery flow);
		# without force they are dropped by the stale gate before any fetch
		self.stock_ids = {s: i + 1 for i, s in enumerate(symbols)} if known else {}
		self.symbol_meta = {}
		self.yfs = FakeYfs()


class FakeYfs:
	def map_symbols(self, fn, symbols, label):
		return {s: fn(s) for s in symbols}

	@staticmethod
	def profile(symbol):
		return {
			"longName": f"{symbol} Inc",
			"sector": "Technology",
			"fullTimeEmployees": 123000,
			"website": "https://example.com",
		}


@pytest.mark.parametrize("new,old,expected", [
	# identical / both None
	("Technology", "Technology", False),
	(None, None, False),
	# int/float vs Decimal-from-DB
	(123000, 123000.0, False),
	(123000, 123001, True),
	(123000, None, True),
	(None, 123000, True),
	# jsonb list from DB vs JSON string on the fetched side
	([{"name": "CEO"}], '[{"name": "CEO"}]', False),
	([{"name": "CEO"}], '[{"name": "CFO"}]', True),
	('["a"]', ["a"], False),
	# plain mismatches
	("a", "b", True),
	("a", None, True),
	(None, "a", True),
])
def test_differs(new, old, expected):
	assert _differs(new, old) is expected


def _install_fakes(monkeypatch, existing_rows, inserted, updated, logos=None):
	monkeypatch.setattr(ov, "get_stale_stock_ids", lambda ids, days: set(ids))
	monkeypatch.setattr(ov, "get_stock_overview_rows", lambda ids: existing_rows)
	monkeypatch.setattr(ov, "refresh_ids", lambda ctx: None)
	monkeypatch.setattr(
		ov, "fetch_missing_logos",
		lambda symbols, rows, force=False, source=None: logos
		or {"urls": {}, "missing": [], "failed": []},
	)

	def fake_insert(row, table, **kwargs):
		inserted.append(row)
		return 1

	def fake_update(table, data, keys, label=""):
		updated.append({**data, **keys})
		return 1

	monkeypatch.setattr(ov, "insert_data_statement", fake_insert)
	monkeypatch.setattr(ov, "update_row", fake_update)


def test_unchanged_profile_skips_write(monkeypatch):
	inserted = []
	updated = []
	existing = {
		"symbol": "AAA", "address": None, "description": None,
		"employees": 123000, "industry": None, "key_executives": [],
		"phone_number": None, "sector": "Technology",
		"website": "https://example.com", "name": "AAA Inc",
		"exchange": None, "city": None, "country": None, "zip": None,
		"statement_currency": None,
	}
	_install_fakes(monkeypatch, {"AAA": existing}, inserted, updated)

	stats = run_overview(FakeCtx(["AAA"]))

	assert inserted == []
	assert updated == []
	assert stats["skipped_unchanged"] == 1


def test_changed_profile_writes_partial_row(monkeypatch):
	# Regression: a partial update must go through UPDATE, never the INSERT
	# half of an upsert (stock.name is NOT NULL -> NotNullViolation before
	# conflict resolution; broke the daily workflow 2026-11-16).
	inserted = []
	updated = []
	existing = {
		"symbol": "AAA", "address": None, "description": None,
		"employees": 999, "industry": None, "key_executives": [],
		"phone_number": None, "sector": "Technology",
		"website": "https://example.com", "name": "AAA Inc",
		"exchange": None, "city": None, "country": None, "zip": None,
		"statement_currency": None,
	}
	_install_fakes(monkeypatch, {"AAA": existing}, inserted, updated)

	stats = run_overview(FakeCtx(["AAA"]))

	assert inserted == []
	assert len(updated) == 1
	row = updated[0]
	# only the changed cell + key + fresh stamp; nothing else touched
	assert set(row) == {"employees", "symbol", "maintenance_update"}
	assert row["employees"] == 123000
	assert row["symbol"] == "AAA"
	assert row["maintenance_update"] is not None
	assert "skipped_unchanged" not in stats


def test_new_symbol_writes_full_row(monkeypatch):
	inserted = []
	updated = []
	_install_fakes(monkeypatch, {}, inserted, updated)

	stats = run_overview(FakeCtx(["NEW"], known=False, force=True))

	assert updated == []
	assert len(inserted) == 1
	row = inserted[0]
	assert row["name"] == "NEW Inc"
	assert row["sector"] == "Technology"
	assert row["maintenance_update"] is not None
	assert "skipped_unchanged" not in stats


def test_known_symbol_without_stored_row_updates_full_row(monkeypatch):
	# stored-row read failed (empty map): known symbol keeps the full fetched
	# row and still goes through UPDATE (NOT NULL columns all present).
	inserted = []
	updated = []
	_install_fakes(monkeypatch, {}, inserted, updated)

	stats = run_overview(FakeCtx(["AAA"]))

	assert inserted == []
	assert len(updated) == 1
	row = updated[0]
	assert row["name"] == "AAA Inc"
	assert row["symbol"] == "AAA"
	assert "skipped_unchanged" not in stats


def _existing_with_logo(logo=None):
	return {
		"symbol": "AAA", "address": None, "description": None,
		"employees": 123000, "industry": None, "key_executives": [],
		"phone_number": None, "sector": "Technology",
		"website": "https://example.com", "name": "AAA Inc",
		"exchange": None, "city": None, "country": None, "zip": None,
		"statement_currency": None, "logo": logo,
	}


def test_logo_is_written_even_when_profile_unchanged(monkeypatch):
	# Stored logo NULL + identical profile: only the logo cell is written.
	inserted, updated = [], []
	logo_url = "https://project.supabase.co/storage/v1/object/public/logos/AAA.png"
	_install_fakes(
		monkeypatch, {"AAA": _existing_with_logo()}, inserted, updated,
		logos={"urls": {"AAA": logo_url}, "missing": [], "failed": []},
	)

	stats = run_overview(FakeCtx(["AAA"]))

	assert inserted == []
	assert len(updated) == 1
	assert updated[0]["logo"] == logo_url
	assert updated[0]["symbol"] == "AAA"
	assert "maintenance_update" in updated[0]
	assert stats["logo_fetched"] == 1


def test_stored_logo_is_not_refetched(monkeypatch):
	inserted, updated = [], []
	stored = "https://project.supabase.co/storage/v1/object/public/logos/AAA.png"
	calls = []

	def fake_logos(symbols, rows, force=False, source=None):
		calls.append(list(symbols))
		return {"urls": {}, "missing": [], "failed": []}

	_install_fakes(monkeypatch, {"AAA": _existing_with_logo(stored)}, inserted, updated)
	monkeypatch.setattr(ov, "fetch_missing_logos", fake_logos)

	stats = run_overview(FakeCtx(["AAA"]))

	assert calls == [[]]  # nothing needs a logo
	assert updated == []
	assert stats["logo_fetched"] == 0


def test_new_symbol_inserts_with_logo_url(monkeypatch):
	inserted, updated = [], []
	logo_url = "https://project.supabase.co/storage/v1/object/public/logos/NEW.png"
	_install_fakes(
		monkeypatch, {}, inserted, updated,
		logos={"urls": {"NEW": logo_url}, "missing": [], "failed": []},
	)

	run_overview(FakeCtx(["NEW"], known=False, force=True))

	assert updated == []
	assert inserted[0]["logo"] == logo_url


def test_missing_logo_keeps_row_untouched(monkeypatch):
	# 404 from the provider: no logo cell in the write, symbol still ok.
	inserted, updated = [], []
	_install_fakes(
		monkeypatch, {"AAA": _existing_with_logo()}, inserted, updated,
		logos={"urls": {}, "missing": ["AAA"], "failed": []},
	)

	stats = run_overview(FakeCtx(["AAA"]))

	assert updated == []
	assert stats["symbols_ok"] == 1
	assert stats["logo_missing"] == 1
	assert stats["logo_failed"] == 0
	assert stats["failed_symbols"] == []


def test_logo_failure_does_not_fail_symbol(monkeypatch):
	inserted, updated = [], []
	_install_fakes(
		monkeypatch, {"AAA": _existing_with_logo()}, inserted, updated,
		logos={"urls": {}, "missing": [], "failed": ["AAA"]},
	)

	stats = run_overview(FakeCtx(["AAA"]))

	assert stats["failed_symbols"] == []
	assert stats["logo_failed"] == 1
