import json

from lib.transforms.overview import build_overview_row


def _info(**overrides):
	info = {
		"address1": "1 Infinite Loop",
		"longBusinessSummary": "Phones",
		"fullTimeEmployees": 160000,
		"industry": "Consumer Electronics",
		"sector": "Technology",
		"companyOfficers": [{"name": "Tim"}],
		"phone": "123",
		"website": "apple.com",
		"city": "Cupertino",
		"country": "US",
		"zip": "95014",
		"longName": "Apple Inc.",
		"fullExchangeName": "NMS",
	}
	info.update(overrides)
	return info


def _row(**overrides):
	return build_overview_row("AAPL", _info(**overrides), {})


def test_yf_snake_case_shape():
	row = _row()
	assert row["address"] == "1 Infinite Loop"
	assert row["description"] == "Phones"
	assert row["employees"] == 160000
	assert row["phone_number"] == "123"
	assert row["website"] == "apple.com"


def test_sector_industry_standard_mapping():
	row = _row()
	assert row["sector"] == "Technology"	# broad field (GICS convention)
	assert row["industry"] == "Consumer Electronics"	# fine-grained field


def test_db_meta_wins_over_info():
	row = build_overview_row("AAPL", {}, {"name": "Old Name", "exchange": "OLD"})
	assert row["name"] == "Old Name"
	assert row["exchange"] == "OLD"


def test_info_name_used_when_db_meta_empty():
	row = build_overview_row("AAPL", _info(), {})
	assert row["name"] == "Apple Inc."
	assert row["exchange"] == "NMS"


def test_officers_from_info():
	row = _row()
	assert json.loads(row["key_executives"]) == [{"name": "Tim"}]
	# none anywhere -> empty list
	row2 = build_overview_row("AAPL", {}, {})
	assert json.loads(row2["key_executives"]) == []


def test_omitted_name_keys_not_in_row():
	row = build_overview_row("AAPL", {}, {})
	assert "name" not in row
	assert "exchange" not in row
	assert "currency" not in row


def test_error_returns_empty_dict():
	assert build_overview_row("AAPL", None, {}) == {}