# gridmaps

**A general-purpose Google Maps business scraper CLI.** Point it at any location and any search terms, and it collects business listings — name, address, phone, website, rating, reviews, price level — into CSV, Excel, or JSON. No paid API: it drives a real Chromium browser via Playwright.

gridmaps is a location-agnostic generalization of a battle-tested Arizona-specific scraper. All the hard-won reliability logic (consent-wall handling, CAPTCHA/block recovery with escalating cooldowns, scroll-to-end feed loading, resumable checkpoints) is preserved.

---

## Features

- **Any location, any terms** — free-form location strings (`"Phoenix, AZ"`, `"Austin, TX"`, `"Berlin, Germany"`). No hardcoded state.
- **Rich fields** — business name, address, phone, website, rating, review count, Maps category, price level, and the place URL.
- **Two ways to drive it** — CLI flags for quick one-off jobs, or a saved YAML/JSON job file for big, repeatable runs.
- **Optional enrichment** — scrape emails and social profiles (Facebook, Instagram, LinkedIn, X/Twitter, YouTube, TikTok) from each business's website. (Reads server-rendered HTML only; contacts injected purely by JavaScript are not captured.)
- **CSV / Excel / JSON export** — pick any combination, or `all`.
- **Resume / checkpoint** — writes after every search and records completed searches, so an interrupted run picks up exactly where it left off.
- **Block recovery** — detects Google's `/sorry/` CAPTCHA page and soft-blocks, then waits (15 → 30 → 60 → 60 → 120 min) with a fresh browser and retries.
- **Presets** — curated location and term bundles (e.g. `arizona.all`, `arizona.categories`) for large sweeps without hand-listing everything.

---

## Install

```bash
pip install -e .
playwright install chromium   # one-time: download the browser
```

> The unit tests do **not** need the browser; you only need `playwright install chromium` to run a real scrape.

Requires Python 3.9+.

---

## Quickstart

**One-off search (CLI flags):**

```bash
gridmaps quick \
  --terms "coffee shop, bakery" \
  --locations "Sedona, AZ, Flagstaff, AZ" \
  --output results/az_coffee.csv \
  --format csv,xlsx \
  --tos-accept
```

**Preview the plan without launching a browser:**

```bash
gridmaps quick --terms "gym" --locations "Austin, TX" --dry-run --tos-accept
```

**Saved job (YAML):**

```bash
gridmaps run examples/arizona_full.yaml
```

---

## Configuration file reference

A job config is YAML or JSON. Full schema:

```yaml
name: my-job                       # label for the run

terms:                             # what to search for. Any of:
  preset: arizona.categories       #   (a) a term preset, OR
  # - coffee shop                  #   (b) a list of plain strings, OR
  # - term: cafe                   #   (c) a list of tagged dicts
  #   category: Food
  #   subcategory: Coffee

locations:                         # where to search. Any of:
  preset: arizona.all              #   (a) a location preset, OR
  # - Phoenix, AZ                  #   (b) a list of "City, State" strings, OR
  # "Phoenix, AZ, Tucson, AZ"      #   (c) a comma-separated string

output:
  path: results/out.csv            # base path; extension is swapped per format
  formats: [csv, xlsx]             # csv | xlsx | json | all

scroll: 25                         # max scroll steps per search
limit: null                        # stop after N total rows (null = no limit)

enrich:
  emails: false                    # scrape emails/socials from websites
  workers: 20                      # enrichment thread pool size

rate:
  min_delay: 2.0                   # min per-scroll delay (seconds)
  max_delay: 3.0                   # max per-scroll delay (seconds)

headless: true                     # run the browser headless
tos_accept: true                   # accept the ToS notice (see Legal)
```

Every field is optional except `terms` and `locations` (a job with neither is rejected). CLI overrides (`--output`, `--format`, `--limit`, `--scroll`, `--enrich-emails`, `--no-headless`, `--dry-run`, `--tos-accept`) win over the file.

---

## CLI reference

| Command | What it does |
|---|---|
| `gridmaps run <config>` | Run a saved YAML/JSON job. Overrides: `--output --format --limit --scroll --enrich-emails --no-headless --dry-run --tos-accept`. |
| `gridmaps quick --terms T --locations L` | One-off job. Extra flags: `--output --format --limit --scroll --enrich-emails --min-delay --max-delay --dry-run --tos-accept`. |
| `gridmaps validate <config>` | Build the job, print a summary (terms, locations, total searches), exit 0. Invalid → stderr + exit 1. |
| `gridmaps presets` | List built-in location and term presets with counts. |
| `gridmaps version` | Print the version. |

`--format` takes a comma list (`csv,xlsx,json`) or `all`. Exit codes: `0` success, `1` config error, `2` ToS not accepted.

---

## Output schema

Every export has these 17 columns (CSV is UTF-8-BOM for Excel friendliness):

| Column | Description |
|---|---|
| `term` | The search term used |
| `category` | Taxonomy category (if tagged) |
| `subcategory` | Taxonomy subcategory (if tagged) |
| `business_name` | Business name |
| `address` | Address, with the searched location appended if absent |
| `location_searched` | The location string queried |
| `phone` | Phone number |
| `website` | Website URL (ad/redirect links filtered out) |
| `rating` | Star rating (e.g. `4.5`) |
| `reviews` | Review count (digits only) |
| `maps_category` | Google's own category label for the listing |
| `price_level` | `$` … `$$$$` |
| `place_url` | Google Maps place URL |
| `emails` | Comma-joined emails (only if `--enrich-emails`) |
| `socials` | Comma-joined social profile URLs (only if `--enrich-emails`) |
| `source_query` | `maps:<term> <location>` provenance |
| `scraped_at` | UTC timestamp (ISO 8601, seconds) |

---

## Presets

Run `gridmaps presets` for the live list. Shipped presets:

- **Locations:** `arizona.tier1` (20 metro cities), `arizona.tier2` (~68 towns), `arizona.all` (~88 cities).
- **Terms:** `arizona.categories` (~130 curated business search terms across 21 categories).

Reference a preset in a config with `{preset: <name>}` under `terms` or `locations`.

---

## Resume & checkpoints

gridmaps writes the output CSV after **every** search, and appends each completed search's key to a `<output>.csv.progress` file. On restart it reloads both: rows are de-duplicated by a normalized `name|location` key, and already-completed searches are skipped. You can safely Ctrl-C a long run (or lose the connection on a remote box) and re-run the same command — nothing is lost or re-scraped.

---

## Legal / ToS

gridmaps drives a real browser to read Google Maps result pages. **Automated browser scraping of Google Maps may conflict with Google's Terms of Service.** This is a legal gray area (the data is public business listings), and **you are solely responsible** for how you use this tool and for compliance with applicable laws and terms.

For production or commercial use, prefer the **official Google Places API** (paid) — it is the clean, supported path.

To acknowledge this and run, you must opt in via one of:

- `--tos-accept` on the CLI,
- `tos_accept: true` in the job config, or
- `export GRIDMAPS_TOS_ACCEPT=1`.

Without it, `run`/`quick` print the notice and exit with code `2` (unless `--dry-run`).

---

## Development

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/pytest -q
```

The test suite is pure logic (parser, dedup, config, output round-trips) and never touches the network or a browser.

### Architecture

See [`docs/DESIGN.md`](docs/DESIGN.md). In short: `parser.py` (pure extraction) and `browser.py` (Playwright DOM) are cleanly split so the parser is unit-testable; `engine.run_job(JobSpec, on_progress)` is the single orchestration entrypoint (and the future SaaS-worker seam); `JobSpec` is fully serializable (`to_dict`/`from_dict`) so it doubles as an API request body.

## License

MIT — see [LICENSE](LICENSE).
