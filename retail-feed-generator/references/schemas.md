# Retail feed schemas

Reference for every feed type the generator supports. Read the section for the feed type the user asked for.

## Table of contents

1. [Filename convention](#filename-convention)
2. [`customers` — standard customer feed](#customers--standard-customer-feed)
3. [`customers-inbound` — JSON-encoded customer feed](#customers-inbound--json-encoded-customer-feed)
4. [`transactions` — full transaction feed](#transactions--full-transaction-feed)
5. [`transaction-updates` — simpler transaction feed](#transaction-updates--simpler-transaction-feed)
6. [`subscribe` — opt-in / opt-out feed](#subscribe--opt-in--opt-out-feed)
7. [`products` — product catalogue feed](#products--product-catalogue-feed)
8. [`extended-attributes` — attribute definitions feed](#extended-attributes--attribute-definitions-feed)

---

## Filename convention

Generated feeds use:

```
{retailer}-{feedtype}-{YYYYMMDD}-{6digit}.csv
```

The generator picks a random 6-digit suffix and stamps today's date. The `{feedtype}` segment differs slightly from the internal feed name:

| Internal type           | Filename segment              |
| ----------------------- | ----------------------------- |
| `customers`             | `customers`                   |
| `customers-inbound`     | `customers-inbound`           |
| `transactions`          | `transactions`                |
| `transaction-updates`   | `transactionupdates`          |
| `subscribe`             | `subscribe-unsubscribe`       |
| `products`              | `products`                    |
| `extended-attributes`   | `customer-extend-attributes`  |

Examples:
- `demo-customers-20260330-774080.csv`
- `samplebrand-transactionupdates-20251104-992043.csv`
- `demo-subscribe-unsubscribe-20260327-140330.csv`

---

## `customers` — standard customer feed

**28 columns, hyphenated headers, flat-value addresses.** Most retailers ingest this format.

| # | Column | Notes |
|---|--------|-------|
| 1 | `id` | Numeric customer ID. Unique per row. |
| 2 | `first-name` | Free text. |
| 3 | `last-name` | Free text. May contain `PII` as a redaction tag in QA feeds. |
| 4 | `email-default` | Primary email. Can be empty. |
| 5 | `email-alternates` | Same value or comma-separated list. |
| 6 | `phone-default` | Phone in any of `+1XXXXXXXXXX`, `(XXX) XXX-XXXX`, `XXX-XXX-XXXX`. |
| 7 | `phone-alternates` | Same value or comma-separated list. |
| 8 | `status` | Typically `new`. |
| 9 | `store-id` | Retailer store identifier. Free-form string. |
| 10 | `employee-id` | Assigned associate's employee ID. |
| 11 | `tag-id` | Tag identifier. Often empty. |
| 12 | `secondary-employee-ids` | Single or comma-separated list. |
| 13 | `secondary-store-ids` | Single or comma-separated list. |
| 14 | `sf-contact-record-id` | Optional internal contact ID. Usually empty on inbound. |
| 15 | `addresses` | `street; city; state zip [country]`. Multiple addresses separated by another semicolon-joined block. |
| 16 | `facebook` | Profile URL or handle. |
| 17 | `twitter` | Profile URL or handle. |
| 18 | `instagram` | Profile URL or handle. |
| 19 | `website` | Any URL. |
| 20 | `birthday` | `YYYY-MM-DD`. |
| 21 | `anniversary` | `YYYY-MM-DD` or empty. |
| 22 | `misc-date` | `YYYY-MM-DD` or empty. |
| 23 | `crm-last-processed` | `YYYY-MM-DD H:MM:SS` (note: hour may be **non-zero-padded**, matching observed real samples). |
| 24 | `sf-email-subscription` | `0` = unknown, `1` = subscribed, `2` = unsubscribed. |
| 25 | `preferred-language` | e.g., `en_US`, `fr_CA`. |
| 26 | `extended-attributes` | JSON array of `{attribute_id, attribute_value}`. Usually empty. |
| 27 | `limited-visibility` | `0` or `1`. |
| 28 | `sf-sms-subscription` | `0` / `1` / `2`. |

**Edge values seen in real QA feeds** (enabled via `--edge-cases`):
- Last name set to literal `PII` for redacted records.
- Email like `/test2@example\.com/i` (regex-looking) or `wrong@com` (malformed).
- Phone like `12345`, `+abcdefg12`, `/^\+14448825071$/i`.

---

## `customers-inbound` — JSON-encoded customer feed

**28 columns, camelCase headers for the first 11, hyphenated for the rest.** Used for inbound feeds from systems that send structured payloads.

| # | Column | Notes |
|---|--------|-------|
| 1 | `id` | Numeric. |
| 2 | `firstName` | (Real-world samples sometimes have first/last swapped — replicate as-is.) |
| 3 | `lastName` | Free text. |
| 4 | `emailDefault` | Primary email. |
| 5 | `emailAlternates` | Same as default or comma-separated. |
| 6 | `phoneDefault` | Phone. |
| 7 | `phoneAlternates` | Same or alternate phone. |
| 8 | `status` | Typically `new`. |
| 9 | `retailerStoreId` | Store ID. |
| 10 | `employeeId` | Associate ID. |
| 11 | `tags` | Tag identifiers. Often empty. |
| 12 | `secondary-employee-ids` | Hyphenated from here on. |
| 13 | `secondary-store-ids` | |
| 14 | `sf-contact-record-id` | |
| 15 | `addresses` | **JSON array** of `{address_line_1, city, state, country, postal_code, label, is_default}`. |
| 16 | `facebook` | Handle (not URL). |
| 17 | `twitter` | Handle. |
| 18 | `instagram` | Handle. |
| 19 | `website` | URL. |
| 20 | `birthday` | **JSON object**: `{"year": "YYYY", "month": "M", "date": "D"}`. |
| 21 | `anniversary` | Same JSON shape as `birthday` or empty. |
| 22 | `misc-date` | Same JSON shape or empty. |
| 23 | `crm-last-processed` | `YYYY-MM-DD H:MM:SS`. |
| 24 | `sf-email-subscription` | `0` / `1`. |
| 25 | `preferred-language` | e.g. `en_US`. |
| 26 | `attributes` | **JSON array** of `{attribute_id, attribute_value}` (note: column is `attributes`, not `extended-attributes`). |
| 27 | `limited-visibility` | `0` / `1`. |
| 28 | `sf-sms-subscription` | `0` / `1` / `2`. |

---

## `transactions` — full transaction feed

**16 columns.** Customer reference is by ID. Use this when the retailer provides a customer-id from their POS.

| # | Column | Notes |
|---|--------|-------|
| 1 | `parent-id` | Order ID (groups line items). |
| 2 | `id` | Line item ID. Often equals `parent-id` for single-line orders. |
| 3 | `type` | `sale`, `return`, or `canceled`. |
| 4 | `date` | `YYYY-MM-DD HH:MM:SS` (zero-padded hour). |
| 5 | `customer-id` | Foreign key to a customer feed's `id`. |
| 6 | `store-id` | Store identifier. |
| 7 | `fulfillment` | Free text (e.g., `pickup`, `ship`). Often empty. |
| 8 | `currency` | ISO 4217 code: `USD`, `CAD`, etc. |
| 9 | `product-id` | SKU. Often empty in stripped-down test feeds. |
| 10 | `product-attribute-1` | Color/variant. Often empty. |
| 11 | `product-attribute-2` | Size/variant. Often empty. |
| 12 | `unit-price` | Decimal with 2 places (`1500.00`). |
| 13 | `units` | Integer quantity. |
| 14 | `employee-id` | Associate who rang it up. Often empty. |
| 15 | `last-updated` | `YYYY-MM-DD HH:MM:SS` or empty. |
| 16 | `brand` | Often empty. |

---

## `transaction-updates` — simpler transaction feed

**13 columns.** Customer reference is by email + name (no customer-id). Useful for workflows where transactions arrive before customers are matched.

| # | Column | Notes |
|---|--------|-------|
| 1 | `parent-id` | Numeric order ID. |
| 2 | `id` | Numeric line item ID. |
| 3 | `type` | Typically `sale`. |
| 4 | `date` | `YYYY-MM-DD HH:MM:SS`. |
| 5 | `employee-id` | Associate ID. |
| 6 | `store-id` | Store ID. |
| 7 | `customer-email` | Email — used as the join key against the customer feed. |
| 8 | `customer-name` | Display name; not used for matching but often populated. |
| 9 | `currency` | ISO code. |
| 10 | `transaction-total` | Numeric. Equals `unit-price × units` for single-line orders. |
| 11 | `product-id` | SKU. |
| 12 | `unit-price` | Numeric. |
| 13 | `units` | Integer. |

---

## `subscribe` — opt-in / opt-out feed

**2 columns, title-case headers (different style from other feeds — keep as-is).**

| # | Column | Notes |
|---|--------|-------|
| 1 | `Email Address` | Email. |
| 2 | `Current Opt-In Status` | `Y` = opted in, `N` = opted out. |

---

## `products` — product catalogue feed

**34 columns, all values double-quoted.** Models a single parent product with multiple SKU variants (color × size).

| # | Column | Notes |
|---|--------|-------|
| 1 | `id` | SKU (variant ID). |
| 2 | `parent-id` | Style ID; same for all variants of one product. |
| 3 | `gtin` | Barcode. Often equals `id`. |
| 4 | `title` | Product title. |
| 5 | `description` | Product description. |
| 6 | `brand` | Brand name. |
| 7 | `link` | Product PDP URL. |
| 8 | `image-link` | Main image URL. |
| 9 | `is-available` | `0` or `1`. |
| 10 | `price` | Regular price, decimal. |
| 11 | `sale-price` | Sale price or empty. |
| 12 | `sale-start-date` | `YYYY-MM-DD` or empty. |
| 13 | `sale-end-date` | `YYYY-MM-DD` or empty. |
| 14 | `category-level1-id` | Top-level category slug. |
| 15 | `category-level1-title` | Display title. |
| 16 | `category-level2-id` | Sub-category slug. |
| 17 | `category-level2-title` | Display title. |
| 18 | `arrival-date` | `YYYY-MM-DD`. |
| 19 | `language-code` | e.g., `en_US`. |
| 20-23 | `variant-attribute-1-{name,value,group,swatch-url}` | Typically Color. |
| 24-27 | `variant-attribute-2-{name,value,group,swatch-url}` | Typically Size. |
| 28-31 | `variant-attribute-3-{name,value,group,swatch-url}` | Often empty. |
| 32 | `is-default` | `0` or `1` — the default variant for a parent. |
| 33 | `categories` | Extra category data. Often empty. |
| 34 | `badge` | JSON: `{"badge_text":"…","badge_color":"#RRGGBB","badge_start_date":"…","badge_end_date":"…"}`. Empty string if no badge. |

---

## `extended-attributes` — attribute definitions feed

**16 columns.** Defines the custom attributes a retailer's associates fill in on customer profiles. This is **schema-definition data**, not customer data — generate only a handful of rows.

| # | Column | Notes |
|---|--------|-------|
| 1 | `attribute_id` | Numeric ID. |
| 2 | `description` | Internal description. |
| 3 | `attribute_type` | One of `text`, `string`, `date`, `time`, `datetime`, `boolean`, `single-select`, `multi-select`, `decimal`, `int`, `currency`. |
| 4 | `label` | Display label shown to associate. |
| 5 | `position` | Sort order within panel. |
| 6 | `default_value` | For select types: JSON array of `{value, label}`. Empty otherwise. |
| 7 | `place_holder` | Placeholder text. |
| 8 | `is_required` | `0` / `1`. |
| 9 | `is_editable` | `0` / `1`. |
| 10 | `is_visible` | `0` / `1`. |
| 11 | `is_searchable` | `0` / `1`. |
| 12 | `is_filterable` | `0` / `1`. |
| 13 | `validation_rule` | Regex or empty. |
| 14 | `panel_id` | Numeric ID of the UI panel. |
| 15 | `panel_label` | Panel display name (e.g., `Personal Info`, `Shopping Preferences`). |
| 16 | `panel_position` | Panel sort order. |
