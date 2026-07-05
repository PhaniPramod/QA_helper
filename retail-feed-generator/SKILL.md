---
name: retail-feed-generator
description: Generate sample/test CSV feeds for retail QA workflows, including customer feeds (standard and JSON-encoded inbound), transaction feeds (full and update variants), email subscribe/unsubscribe feeds, product catalogue feeds, and extended-attribute definition feeds, using a configurable `{retailer}-{feedtype}-YYYYMMDD-NNNNNN.csv` filename pattern. Trigger this skill when the user asks for retail sample data, dummy customer or transaction CSVs, opt-in feeds, product catalogue CSVs, QA feed fixtures, or filenames matching the `{retailer}-{feedtype}-` pattern. Always confirm retailer slug and environment (dev/qa/staging/prod) before generating.
---

# Retail feed generator

This skill produces sample CSV feeds for retail CRM, ecommerce, and QA ingestion workflows. The schemas are generic fixtures that model common customer, transaction, subscription, product, and extended-attribute feed shapes.

## Feed types

| Type                  | Purpose                                                | Columns |
| --------------------- | ------------------------------------------------------ | ------- |
| `customers`           | Standard customer feed (flat values, hyphenated cols)  | 28      |
| `customers-inbound`   | Customer feed with JSON-encoded addresses & attributes | 28      |
| `transactions`        | Full transaction feed (customer-id reference)          | 16      |
| `transaction-updates` | Shorter transaction feed (email+name reference)        | 13      |
| `subscribe`           | Email opt-in / opt-out                                 | 2       |
| `products`            | Product catalogue (all values quoted, variant SKUs)    | 34      |
| `extended-attributes` | Customer attribute definitions (schema, not data)      | 16      |

Full column-by-column spec lives in [references/schemas.md](references/schemas.md). Read the relevant section before generating to confirm header names and value formats. Feed ingestion systems are often strict about column order and casing.

## How to handle a request

### 1. Collect the two required parameters

Every feed needs both:

- **Retailer slug** — lowercase, hyphen-free if possible. Examples: `demo`, `samplebrand`, `qashop`. This goes into the filename.
- **Environment** — one of `dev`, `qa`, `staging`, `prod`. This affects defaults like store IDs and employee IDs:
  - For non-prod environments the generator uses obviously-fake test values (`test-store-a`, `test-store-b`, `test-associate-1`, `test-associate-2`).
  - For prod it uses neutral structured IDs (`store-001`, `emp-1001`).

If the user hasn't said the retailer or environment, ask both in a single clarifying question before running anything. Don't guess — these are baked into the filename and downstream systems care.

### 2. Confirm scope

For each request, also pin down (use sensible defaults if user is breezy):

- **Feed type** — match the user's words against the table above. If they say "customer feed" without specifying, default to `customers` (the standard variant). Only use `customers-inbound` when the user explicitly mentions inbound, JSON, or shows a sample with camelCase headers.
- **Count** — number of rows. Default `50`. For products feed default `20` (variants explode quickly). For `extended-attributes` default `10` (it's a schema definition, not bulk data).
- **Edge cases on/off** — pass `--edge-cases` when the user wants QA-style invalid emails, redacted `PII` last names, or regex-looking values mixed in. Default off.
- **Output directory** — default to current working dir. Ask if it matters.

### 3. Run the generator

Invoke the bundled script. It writes the CSV with the configured filename pattern and prints the path:

```bash
python3 scripts/generate_feed.py \
  --type <feed-type> \
  --retailer <retailer> \
  --env <env> \
  --count <N> \
  [--edge-cases] \
  [--seed <int>] \
  [--output-dir <dir>]
```

The script is stdlib-only — no `pip install` needed.

**Examples:**

```bash
# 100-row customer feed for staging
python3 scripts/generate_feed.py --type customers --retailer demo --env staging --count 100

# 200-row transaction-updates feed with QA edge cases
python3 scripts/generate_feed.py --type transaction-updates --retailer samplebrand --env qa --count 200 --edge-cases

# Inbound customer feed with attribute payloads
python3 scripts/generate_feed.py --type customers-inbound --retailer qashop --env dev --count 50

# Reproducible run — same --seed always produces the same data
python3 scripts/generate_feed.py --type customers --retailer demo --env prod --count 50 --seed 42
```

### 4. Report back

After the script runs, tell the user the output path, row count, and feed type. If the file is small enough, offer to show the first few rows so they can sanity-check headers.

## Notes on accuracy

- **Filename casing matters.** The script handles this for you — don't override unless the user gave an exact name.
- **Hour formatting in `crm-last-processed`.** Some legacy feed processors expect non-zero-padded hours (`8:01:07`, not `08:01:07`). The generator preserves this on macOS/Linux but falls back to zero-padded on Windows.
- **JSON-in-CSV fields.** For `customers-inbound` `addresses`/`birthday`/`attributes` and the products `badge`, the script emits valid JSON. Python's `csv.QUOTE_MINIMAL` quotes them because they contain commas.
- **Customer-transaction linking.** The transactions generator currently makes up its own customer IDs. If the user wants transactions that reference an already-generated customers feed, mention this is a manual step right now: read IDs from the customer CSV and feed them in (or generate both with the same `--seed` and use `--type customers` then `--type transactions` with matching IDs — a future enhancement spot).
- **Products feed structure.** A single run produces variants (color × size) of the *same* parent product. To get multiple distinct products, run the generator multiple times.
- **Subscribe feed headers** are title-case (`Email Address`, `Current Opt-In Status`). Other feeds use lowercase. Don't normalize them.

## When NOT to use this skill

- The user is parsing or validating an *existing* feed — this skill only generates.
- The user wants to import/load feeds into a live system - out of scope.
- The user wants Excel/XLSX output — this skill is CSV-only.
