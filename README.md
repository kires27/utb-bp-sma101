# README

[![Toolkit stocks hourly](https://github.com/kires27/utb-bp-sma101/actions/workflows/toolkit-stocks-hourly.yml/badge.svg)](https://github.com/kires27/utb-bp-sma101/actions/workflows/toolkit-stocks-hourly.yml)
[![Toolkit stocks calendar](https://github.com/kires27/utb-bp-sma101/actions/workflows/toolkit-stocks-calendar.yml/badge.svg)](https://github.com/kires27/utb-bp-sma101/actions/workflows/toolkit-stocks-calendar.yml)
[![Toolkit stocks daily](https://github.com/kires27/utb-bp-sma101/actions/workflows/toolkit-stocks-daily.yml/badge.svg)](https://github.com/kires27/utb-bp-sma101/actions/workflows/toolkit-stocks-daily.yml)
[![Toolkit stocks discover](https://github.com/kires27/utb-bp-sma101/actions/workflows/toolkit-stocks-discover.yml/badge.svg)](https://github.com/kires27/utb-bp-sma101/actions/workflows/toolkit-stocks-discover.yml)
[![Toolkit stocks tests](https://github.com/kires27/utb-bp-sma101/actions/workflows/toolkit-stocks-tests.yml/badge.svg)](https://github.com/kires27/utb-bp-sma101/actions/workflows/toolkit-stocks-tests.yml)


# Commands

## Git

### Inspect branch state
`git log --oneline --graph --decorate --all -20`

### .gitignore
If file already tracked, .gitignore does nothing. Remove from index:
`git rm --cached path/to/file`

or do for whole repo:
```sh
git rm -r --cached .
git add .
git commit -m ""
```

### Workflow — work on dev
```sh
git switch develop
git pull
git add .
git commit -m "Describe your changes"
git push
```

### Workflow — release to prod
```sh
git switch prod
git pull
git merge --ff-only develop
git push
```

### Upstream
Check tracking: `git branch -vv`
Setup upstream (usually on first push): `git push -u origin prod`

## Python

**Create a virtual environment:** `python3 -m venv venv`

**Activation:** `source ./.venv/bin/activate` · deactivate: `deactivate` · list packages: `pip list`

**Get python requirements:** `pip freeze > requirements.txt`

---

# Repo Layers

## toolkit-stocks (stock data pipeline)

Fetches financial data from yfinance, transforms it, and uploads it to Supabase/PostgreSQL. Consumed by the web app. Built to scale to ~4000 stocks (see `PLAN-rewrite-toolkit.md`).

### How it works (data flow)

```
symbols (--symbols db | file | screener)
    │  db = already in `stock` · file = manual list · screener = auto-discovery
    ▼
1. FETCH ────── yfinance only, two modes
    hourly:  batched v7/quote (≤500 symbols/call), marketState-gated
    daily/backfill: per-symbol threaded history() + statements + profile
                    (daily incremental from last stored date, backfill = full)
    calendar: paginated POST sweep of Yahoo's v1/finance/visualization
              endpoint (earnings by region + global economic events)
    │
    ▼
2. TRANSFORM ── payloads → DB rows (lib/transforms/)
    e.g. recompute dividend/split-adjusted close over
    full history, group statement line items per report date,
    map fields to the DB schema
    │
    ▼
3. ENRICH ───── business logic (domain/)
    financial-analysis metrics (ROE, margins, growth…),
    peer-normalized quality score, DCF intrinsic value
    │
    ▼
4. UPLOAD ───── psycopg2 → PostgreSQL/Supabase
    chunked bulk inserts (RowFlusher), per-table conflict strategy
    (stock, stock_historical_price, stock_statement_*, stock_quote,
    stock_financial_analysis …)
```

Entry: `src/main.py --phases <comma,list> --symbols <db|file|screener> [--full] [--force]` → `pipeline/runner.py:run_phases()`. Phase order in `--phases` is irrelevant — execution order is fixed in the runner:

- `quote` — batched v7/quote → prices (gated on marketState / newer regularMarketTime)
- `overview` / `statements` / `prices` / `dividends` / `splits` / `fa` / `fqs` — daily set (fa = financial analysis, fqs = quality score post-pass)
- `calendar` / `exchange` — standalone sweeps, no symbol discovery (Yahoo earnings + economic events → `stock_economic_calendar`)

Global flags: `--full` = full-history fetch (vs incremental from last stored date); `--force` = bypass freshness checks, re-pull everything.

### Commands

```sh
cd toolkit-stocks
source .venv/bin/activate
pip install -r requirements.txt          # .env needs DATABASE_URL

# run pipeline
python3 src/main.py --phases quote --symbols db                        # hourly prices
python3 src/main.py --phases quote,overview,statements,prices,dividends,splits,fa,fqs,calendar --symbols db   # full daily set
python3 src/main.py --phases overview,statements,prices,dividends,splits,fa,fqs --symbols screener --full   # discovery + full backfill
python3 src/main.py --phases quote,overview,statements,prices,dividends,splits,fa,fqs,calendar --symbols db --force   # correction mode
python3 src/main.py --phases calendar                                  # earnings + economic event sweep

# tests
python -m pytest tests/                  # unit + golden (live auto-excluded)
python -m pytest tests/ -m live --override-ini="addopts="   # live smoke (real network)
python tests/capture_fixtures.py         # capture fixture payloads + expected rows
python tests/capture_fixtures.py --update   # recompute expected rows from stored fixtures
```

### Test layout

| Folder | What |
|---|---|
| `tests/unit/` | pure-function tests, no network |
| `tests/golden/` | frozen API payloads → mappers → expected DB rows |
| `tests/live/` | live smoke, invariants only (network) |
| `tests/fixtures/` | frozen payloads + expected rows |

Known: `test_intrinsic_value.py` xfails on a stale golden value (163.43 vs 54.56) — see AGENTS.md.

## web

Nuxt 4 app (main deliverable). Run from `web/`. Package manager **pnpm**.

### Commands

```sh
cd web
pnpm install
pnpm dev          # http://localhost:3000
pnpm build
pnpm preview      # preview production build
pnpm test         # vitest (unit)
pnpm test:e2e     # playwright
pnpm db:types     # regenerate Supabase types (reads ../toolkit-stocks/.env)
```

### Layout

`app/` (pages, features, ui, layouts, middleware, utils, styles) · `server/` (api endpoints, utils) ·
`shared/` (pure JS for both sides, `#shared` alias) · `i18n/locales/` · `tests/` · `supabase/`.
Config: `nuxt.config.ts`. Design tokens: `app/styles/app.css`.

### Useful links

- https://nuxt.com/docs/getting-started/introduction
- https://shadcn-vue.com/
- https://vue-bits.dev/
- https://uiverse.io/elements
- https://icon-sets.iconify.design/material-symbols/page-3.html
- https://supabase.nuxtjs.org/services/serversupabaseclient


# CI

GitHub Actions in `.github/workflows/` (Python 3.14). Workflows are `workflow_dispatch`-only — all scheduling lives in **Supabase pg_cron** (jobs `gh-dispatch-*` call the GitHub API using the `github_pat` Vault secret):

Dispatch jobs (`gh-dispatch-*`, ordered so dependencies run first — calendar → daily → tests; all minutes rounded to the nearest 10):

| Workflow | Cron job | Schedule (UTC) | Command |
|---|---|---|---|
| `toolkit-stocks-hourly.yml` | `gh-dispatch-hourly` | hourly :40 | `--phases quote --symbols db` |
| `toolkit-stocks-calendar.yml` | `gh-dispatch-calendar` | daily 06:10 | `--phases calendar` (earnings/economic sweep — feeds daily's stagger gating) |
| `toolkit-stocks-daily.yml` | `gh-dispatch-daily` | daily 08:20 | `--phases overview,statements,prices,dividends,splits,fa,fqs --symbols db` + verify.py |
| `toolkit-stocks-tests.yml` (live-smoke job) | `gh-dispatch-tests` | daily 08:50 + manual dispatch | live smoke tests |
| `toolkit-stocks-discover.yml` | — | manual only | `--phases overview,statements,prices,dividends,splits,fa,fqs --symbols screener --full` |
| `toolkit-stocks-tests.yml` (unit job) | — | push/PR (`toolkit-stocks/**`) | unit + golden tests |

Direct SQL maintenance jobs (pg_cron, no GitHub side):

| Job | Schedule (UTC) | Command |
|---|---|---|
| `purge-old-calendar-events` | daily 03:10 | purge `stock_economic_calendar` rows older than 6 months |
| `purge-old-prices` | Sundays 09:20 | purge `stock_historical_price` rows older than 10 years |
| `delete-job-run-details` | daily 12:00 | purge `cron.job_run_details` > 7 days |
