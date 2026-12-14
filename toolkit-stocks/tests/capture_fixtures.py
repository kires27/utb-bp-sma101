'''
Capture real API payloads once, save as frozen fixtures + expected rows.

Run manually with network + venv:
	.venv/bin/python tests/capture_fixtures.py            # capture + write expected
	.venv/bin/python tests/capture_fixtures.py --update   # regenerate expected rows only

Files written:
	tests/fixtures/yfinance/aapl/<kind>.json
	... plus sibling <kind>.expected.json files (mapper output at capture time)
'''
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

FIXTURES = Path(__file__).parent / "fixtures"
SYMBOL_US = "AAPL"
SYMBOL_INTL = "ASML.AS"


def strip_volatile(rows):
	'''Drop nondeterministic fields before saving expected rows.'''
	if isinstance(rows, dict):
		return {k: v for k, v in rows.items() if k != "maintenance_update"}
	return [{k: v for k, v in row.items() if k != "maintenance_update"} for row in rows]


def write(path: Path, data):
	path.parent.mkdir(parents=True, exist_ok=True)
	with open(path, "w", encoding="utf-8") as fh:
		json.dump(data, fh, indent=1, default=str, sort_keys=True)
	print(f"wrote {path.relative_to(FIXTURES.parent)} ({len(json.dumps(data, default=str))} chars)")


def expected_path(path: Path) -> Path:
	return path.with_name(path.stem + ".expected.json")


def capture_yfinance_symbol(source, sym: str, intl: bool):
	from lib.transforms import (
		build_price_rows, build_overview_row, build_quote_row,
	)
	from lib.transforms.statements import build_statement_rows

	base = FIXTURES / "yfinance" / sym.lower()
	history = source.history_payload(sym)
	info = source.info(sym)
	quote = source.quote(sym)

	write(base / "history.json", history)
	write(base / "info.json", info)

	# expected rows (stock_id=1 sentinel, latest=None -> full history)
	write(expected_path(base / "history.json"), strip_volatile(build_price_rows(
		sym, 1, history["price_rows"], None
	)))
	write(expected_path(base / "info.json"), strip_volatile(build_overview_row(sym, info, {})))
	write(expected_path(base / "quote.json"), strip_volatile(build_quote_row(sym, 1, quote)))
	write(base / "quote.json", quote)

	for kind, name in [("income_statement", "income"), ("balance_sheet", "balance"), ("cash_flow", "cash")]:
		grouped = source.statements_payload(sym, kind)
		if grouped is None:
			print(f"{sym}: no {kind}, skipping")
			continue
		write(base / f"statements_{name}.json", grouped)
		write(expected_path(base / f"statements_{name}.json"), strip_volatile(build_statement_rows(sym, 1, grouped, "annual", kind)))

		qgrouped = source.statements_payload(sym, kind, "quarterly")
		if qgrouped is None:
			print(f"{sym}: no quarterly {kind}, skipping")
			continue
		write(base / f"statements_{name}_quarterly.json", qgrouped)
		write(expected_path(base / f"statements_{name}_quarterly.json"), strip_volatile(build_statement_rows(sym, 1, qgrouped, "quarterly", kind)))


def main():
	update_only = "--update" in sys.argv
	if not update_only:
		yfs = __import__("datasource.yfinance_source", fromlist=["YFinanceSource"]).YFinanceSource()
		capture_yfinance_symbol(yfs, SYMBOL_US, intl=False)
		capture_yfinance_symbol(yfs, SYMBOL_INTL, intl=True)
	else:
		# --update: re-run mappers over existing fixtures, refresh expected files
		_recompute_expected()
	print("done")


def _recompute_expected():
	from lib.transforms import (
		build_price_rows, build_overview_row, build_quote_row, build_statement_rows,
	)

	for sym_dir in sorted((FIXTURES / "yfinance").iterdir()):
		sym = sym_dir.name.upper()
		h = json.load(open(sym_dir / "history.json"))
		write(expected_path(sym_dir / "history.json"), strip_volatile(build_price_rows(
			sym, 1, h["price_rows"], None
		)))
		info = json.load(open(sym_dir / "info.json"))
		write(expected_path(sym_dir / "info.json"), strip_volatile(build_overview_row(sym, info, {})))
		quote = json.load(open(sym_dir / "quote.json"))
		write(expected_path(sym_dir / "quote.json"), strip_volatile(build_quote_row(sym, 1, quote)))
		for name in ["income", "balance", "cash"]:
			p = sym_dir / f"statements_{name}.json"
			if not p.exists():
				continue
			grouped = json.load(open(p))
			ft = {"income": "income_statement", "balance": "balance_sheet", "cash": "cash_flow"}[name]
			write(expected_path(sym_dir / f"statements_{name}.json"), strip_volatile(build_statement_rows(sym, 1, grouped, "annual", ft)))


if __name__ == "__main__":
	main()
