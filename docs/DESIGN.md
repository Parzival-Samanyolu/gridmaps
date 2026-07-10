# gridmaps — Design

A concise architecture and spec reference. gridmaps generalizes an
Arizona-specific Google Maps scraper into a location-agnostic, job-driven,
serializable package that is CLI-first today and worker/SaaS-ready tomorrow.

## Job model: terms × locations

A run is the cross product of **terms** and **locations**. Each cell is one
Google Maps query, `"{term} {location}"`. This is the whole mental model:

- `TermSpec(term, category, subcategory)` — the search string plus optional
  taxonomy tags that flow through to the output rows.
- `locations` — free-form strings (`"Austin, TX"`, `"Berlin, Germany"`). No
  hardcoded region.
- `JobSpec` — the full, serializable description of a run. `total_searches() =
  len(terms) * len(locations)`. `to_dict()`/`from_dict()` make it a drop-in API
  request body.

## Modules & responsibilities

| Module | Responsibility |
|---|---|
| `job.py` | `TermSpec`, `JobSpec` dataclasses; serialization. Pure data. |
| `taxonomies/` | Preset registry. `arizona.py` holds the copied city lists + category→term map; `__init__.py` exposes `location_preset`, `term_preset`, `list_presets`. |
| `config.py` | Load YAML/JSON, resolve preset/list/string specs, `build_job(config, overrides)` → validated `JobSpec`. |
| `parser.py` | **Pure**, Playwright-free extraction. `RawCard` (name + raw text + hrefs) → dict of structured fields via regex. Unit-tested. |
| `browser.py` | Playwright DOM layer: launch, build search URL, `extract_card` (DOM → `RawCard`), `scrape_search` (goto + consent + scroll + block detection). |
| `dedup.py` | `norm_key(name, location)` — accent/case/punct-insensitive dedup key. |
| `enrich.py` | Optional email/social scraping from business websites, threaded, stdlib-only, error-swallowing. |
| `output.py` | Fixed 17-column schema; CSV (UTF-8-BOM) / JSON / XLSX writers; `read_existing_csv` for resume. |
| `engine.py` | Orchestration: `run_job(JobSpec, on_progress)`. Resume, block recovery, checkpointing, enrichment, final write. |
| `cli.py` | argparse subcommands (`run`, `quick`, `validate`, `presets`, `version`) + ToS gate. |
| `errors.py` | `GridMapsError` → `ConfigError`, `Blocked`. |

## Data flow

```
config/CLI → build_job → JobSpec
                           │
                  engine.run_job (loop term × location)
                           │
        browser.scrape_search → [RawCard]  (DOM, fragile)
                           │
              parser.parse_card → dict     (pure, tested)
                           │
              dedup.norm_key → skip seen
                           │
              rows (+ enrich.enrich_rows)
                           │
        output.write_csv (checkpoint) / write_outputs (final)
```

The **parser/browser split** is deliberate: all extraction logic that can be
tested without a browser lives in `parser.py`; `browser.py` only turns DOM
handles into `RawCard`s and manages navigation/blocking.

## Reliability logic (ported, must not regress)

Carried over verbatim in behavior from the original scraper:

1. **Consent wall** — datacenter IPs get redirected to `consent.google.com`.
   Click `Reject all` (or `Accept all`), then **re-`goto()`** the URL so the feed
   actually loads; the cookie persists for the session (only the first search
   pays this cost).
2. **Hard block** — a `/sorry/` redirect raises `Blocked` immediately.
3. **Scroll-to-end** — scroll `div[role='feed']` until the card count is stable
   3× or the "end of the list" text appears. A single query caps around 120
   results, so coverage comes from many term×location queries + dedup.
4. **Ad-link filter** — website hrefs containing `/aclk` or `googleadservices`
   are dropped (sponsored redirects, not real sites).
5. **Zero-card sniff** — if a search yields no cards, the body text is checked
   for block markers ("unusual traffic", "recaptcha", …) → `Blocked`.
6. **Escalating cooldown** — on `Blocked` or 12 consecutive zero-result
   searches, wait 15 → 30 → 60 → 60 → 120 min, spawn a fresh browser, and retry
   the same search. A non-block crash just restarts the browser and skips that
   search (empty).
7. **Resume** — checkpoint the CSV after every search + append the search key to
   `<output>.progress`; on restart, reload rows (dedup) and skip completed keys.

## SaaS-forward seams

- `run_job(JobSpec, on_progress)` is the future worker entrypoint: a queue hands
  it a `JobSpec`, and `on_progress(dict)` streams `{done, total, term, location,
  added, total_rows}` events to a UI/websocket. The CLI's default progress
  printer is just one such callback.
- `JobSpec.to_dict()/from_dict()` = the API request/response body. A REST layer
  can accept the same dict the CLI builds from YAML.
- The `parser`/`browser`/`enrich`/`output` modules are independently reusable and
  side-effect-light, so they slot into a different runtime (Celery task, FastAPI
  background job) without change.
