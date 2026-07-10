# gridmaps — copy-paste examples

All commands assume you have run `pip install -e .` and `playwright install chromium`.
Every real run needs a ToS acknowledgement (`--tos-accept`, `tos_accept: true`,
or `GRIDMAPS_TOS_ACCEPT=1`) — see the README "Legal / ToS" section.

## `quick` — one-off jobs from flags

Single term, single city:

```bash
gridmaps quick --terms "coffee shop" --locations "Sedona, AZ" --tos-accept
```

Multiple terms and cities (comma-separated), CSV + Excel out:

```bash
gridmaps quick \
  --terms "gym, yoga studio, pilates studio" \
  --locations "Austin, TX, San Antonio, TX" \
  --output results/tx_fitness.csv \
  --format csv,xlsx \
  --tos-accept
```

International location, JSON output, with email/social enrichment:

```bash
gridmaps quick \
  --terms "coworking space" \
  --locations "Berlin, Germany" \
  --format json \
  --enrich-emails \
  --tos-accept
```

Cap the run at 200 rows and slow the scroll cadence down:

```bash
gridmaps quick \
  --terms "restaurant" \
  --locations "Phoenix, AZ" \
  --limit 200 \
  --min-delay 3 --max-delay 5 \
  --tos-accept
```

Preview the plan (no browser launched, no ToS gate):

```bash
gridmaps quick --terms "law firm" --locations "Miami, FL" --dry-run
```

## `run` — saved job files

Run the shipped Arizona sweep:

```bash
gridmaps run examples/arizona_full.yaml
```

Run a saved job but override the output and add enrichment on the fly:

```bash
gridmaps run examples/arizona_full.yaml \
  --output results/az_enriched.csv \
  --format all \
  --enrich-emails
```

Validate a config before committing to a long run:

```bash
gridmaps validate examples/arizona_full.yaml
```

## Housekeeping

```bash
gridmaps presets     # list built-in location/term presets
gridmaps version     # print the version
```
