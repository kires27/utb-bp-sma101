import os

import requests

# Public bucket holding one PNG per symbol: logos/{SYMBOL}.png. Objects are
# written with x-upsert, so the public URL never changes (no cache busting).
BUCKET = "logos"
TIMEOUT_SECONDS = 30


def storage_credentials() -> tuple[str, str]:
	'''(project URL, secret key) from the environment.

	The pipeline writes outside Postgres, so DATABASE_URL is not enough —
	Storage needs the project URL + a secret key (RLS bypass).'''
	url = os.environ.get("SUPABASE_URL", "").rstrip("/")
	key = os.environ.get("SUPABASE_SECRET_KEY") or os.environ.get("SUPABASE_KEY", "")
	return url, key


def public_logo_url(symbol: str) -> str:
	url, _ = storage_credentials()
	return f"{url}/storage/v1/object/public/{BUCKET}/{symbol}.png"


def upload_logo(symbol: str, data: bytes) -> str:
	'''Upload (overwrite) one symbol's PNG and return its public URL.
	Raises RuntimeError on missing credentials or a failed upload.'''
	url, key = storage_credentials()
	if not url or not key:
		raise RuntimeError(
			"SUPABASE_URL / SUPABASE_SECRET_KEY not set — cannot upload logos"
		)

	object_path = f"{symbol}.png"
	resp = requests.post(
		f"{url}/storage/v1/object/{BUCKET}/{object_path}",
		headers={
			"apikey": key,
			"Authorization": f"Bearer {key}",
			"Content-Type": "image/png",
			"x-upsert": "true",
			"cache-control": "max-age=31536000",
		},
		data=data,
		timeout=TIMEOUT_SECONDS,
	)
	if resp.status_code not in (200, 201):
		raise RuntimeError(
			f"storage upload {BUCKET}/{object_path} failed: "
			f"HTTP {resp.status_code} {resp.text[:200]}"
		)

	return public_logo_url(symbol)
