from datetime import datetime, timedelta, timezone
from datetime import date as dtdate

# Max age of historical prices (10 years, incl. leap days).
PRICE_HISTORY_DAYS = 3652
PRICE_HISTORY_PERIOD = "10y"


def price_history_cutoff() -> dtdate:
	'''Oldest date kept for historical prices (today - 10 years).'''
	return dtdate.today() - timedelta(days=PRICE_HISTORY_DAYS)


def time_to_timestamptz(time: str, time_format: str = "%Y-%m-%d %H:%M:%S") -> str:
	dt = datetime.strptime(time, time_format)
	return datetime_to_timestamptz(dt.replace(tzinfo=timezone.utc))


def datetime_to_timestamptz(dt: datetime) -> str:
	'''UTC datetime -> ISO timestamptz string (Z suffix).'''
	return dt.isoformat().replace("+00:00", "Z")


def utc_now() -> datetime:
	'''Timezone-aware UTC now — single stamp helper for maintenance_update columns.'''
	return datetime.now(timezone.utc)


def utc_now_iso() -> str:
	return datetime_to_timestamptz(utc_now())


def to_float(value) -> float | None:
	'''Coerce to float; None / NaN / non-numeric -> None.'''
	try:
		if value is None:
			return None
		f = float(value)
		return None if f != f else f	# NaN check without pandas
	except (TypeError, ValueError):
		return None


def rounded(value, dp: int) -> float | None:
	'''to_float + round to dp decimals; None passes through.'''
	f = to_float(value)
	return None if f is None else round(f, dp)


def rounded_int(value) -> int | None:
	f = to_float(value)
	return None if f is None else round(f)


def map_latest_yahoo_historical(db_date: datetime.date) -> str | None:
	today = dtdate.today()
	diff_days = (today - db_date).days

	if diff_days <= 1:
		return "1d"
	elif diff_days <= 5:
		return "5d"
	elif diff_days <= 90:
		return "3mo"
	elif diff_days <= 180:
		return "6mo"
	elif diff_days <= 365:
		return "1y"
	elif diff_days <= 1825:
		return "5y"
	else:
		return None


def to_date(x):
	if isinstance(x, datetime):
		return x.date()
	return x
