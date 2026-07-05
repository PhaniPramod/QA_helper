#!/usr/bin/env python3
"""
Retail feed generator.

Produces sample CSV feeds for retail QA and ingestion testing.
Output filename convention: {retailer}-{feedtype}-{YYYYMMDD}-{6digit}.csv

Usage:
  python generate_feed.py --type customers --retailer demo --env staging --count 100
  python generate_feed.py --type transactions --retailer samplebrand --env prod --count 200
  python generate_feed.py --type customers-inbound --retailer qashop --env dev --count 50

Run with --help for full list of feed types and options.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
import sys
from datetime import datetime, timedelta
from pathlib import Path

FEED_TYPES = [
    "customers",            # hyphenated headers, flat values
    "customers-inbound",    # camelCase headers, JSON-encoded addresses/attributes
    "transactions",         # full transactions feed (16 cols)
    "transaction-updates",  # simpler transaction feed w/ customer-email + name
    "subscribe",            # opt-in / opt-out (2 cols)
    "products",             # product catalogue (34 cols)
    "extended-attributes",  # attribute definitions (16 cols)
]

# ---------- realistic pools ----------

FIRST_NAMES = [
    "Asub", "King", "Stephanie", "Marie", "Hyman", "Lester", "Anais", "Arturo", "Clifford",
    "Casey", "Meredith", "Velda", "Zane", "Chris", "Ramon", "Meta", "Elsa", "Gerardo", "Isai",
    "Lloyd", "Levi", "Eunice", "Samantha", "Leta", "Katrina", "Tia", "Theresa", "Alivia",
    "Quinton", "Kendra", "Shawna", "Cameron", "Eduardo", "Giovani", "Aubrey", "Javier",
    "Hazel", "Paolo", "Lorraine", "June", "Douglas", "Tammy", "Hilton", "Wilfrid", "Patrick",
    "Bertha", "Kristen", "Jerry", "Calvin", "Willard", "Marjorie", "Larue", "Nyah", "Parker",
]

LAST_NAMES = [
    "Scriber", "John", "Marie", "Goldner", "Mosciski", "Quigley", "Conroy", "Hills", "Gulgowski",
    "Nitzsche-Harris", "Bartoletti", "Koch", "Powlowski-Ruecker", "Kohler", "Runolfsdottir",
    "Lebsack", "Reichel", "Kuvalis", "Wilderman", "Schultz", "Champlin", "Conn", "Graham",
    "Tillman", "Lockman-Adams", "O'Kon", "Jones", "Grant", "Crist", "Bogisich", "Kuhic",
    "Waters", "Kutch", "Windler", "Denesik", "Bradtke", "McKenzie", "Oberbrunner", "Veum",
    "Rowe-Schneider", "Glover", "Swift", "O'Conner", "Mante-Stoltenberg", "Swaniawski", "Borer",
    "Blick", "Weber", "Brekke", "Muller",
]

CITIES = [
    "Port Santina", "Johnsonstad", "Orrinstead", "Medhurstbury", "South Alan", "Ondrickaborough",
    "West Shaniafurt", "Othoborough", "Gibsonshire", "West Columbus", "New Mitchellport",
    "North Cathrinebury", "West Rachael", "Jadetown", "Wallaceburgh", "Fort Kim", "East Dan",
    "New Guiseppeland", "Predovicview", "West Koreyberg", "Larkinfield", "D'angelofort",
    "South Ronburgh", "North Edward", "Lake Edmond", "Reingercester", "West Angelville",
    "Fort Adellville", "North Darren", "West Garfield", "West Randolphtown", "Darleneville",
    "North Emersonhaven", "North Kevinside", "Lake Kaylahberg", "Angelinaland",
]

STATES = [
    "UT", "WY", "DE", "IL", "WI", "KS", "CO", "MS", "AZ", "LA", "ND", "GA", "SD", "ID", "CT",
    "MO", "NY", "MA", "PA", "MI", "NJ", "HI", "SC", "AL", "FL", "TX", "OK", "AR", "IN", "NH",
    "TN", "WA", "OR", "NV", "MT", "MN", "OH", "KY", "VA", "NC", "ME", "VT", "RI", "WV", "AK",
]

STREET_PREFIXES = [
    "Fred Pass", "Carter Road", "W 8th Street", "Sierra Well", "Ollie Mall", "Fisher Shores",
    "Liberty Street", "Ward-Denesik Passage", "Carter Manor", "S Broadway", "S Main",
    "Vicky Shoal", "E 10th Street", "Rath Harbor", "Carmen Knoll", "Lafayette Street",
    "First Street", "Oberbrunner Trafficway", "S 1st Avenue", "Wintheiser Ville",
    "W North Street", "Lon Viaduct", "Parker Hollow", "Joanna Turnpike", "Morissette Mountain",
    "S 7th Street", "Raynor Trace", "Broad Street", "Bayer Crest", "Delores Mount",
    "E 12th Street", "Chesley Cove", "Smith Gateway", "Daugherty Extension", "Hassie Glen",
    "Morris Harbor", "N 6th Street", "E Jefferson Street", "Estelle Meadows", "S 1st Street",
    "4th Street", "Rohan Lock", "Bridge Street", "Harber Mount", "N Main", "River Road",
    "Dietrich Squares", "Lorenzo Overpass", "Western Avenue", "Ebert Green",
]

STREET_SUFFIXES = ["Apt.", "Suite", ""]

DOMAINS_NORMAL = ["example.com", "example.net", "example.org", "mail.test", "customer.example"]
WEBSITE_ADJ = [
    "reflecting", "crooked", "young", "juicy", "huge", "decisive", "impressionable", "pessimistic",
    "hollow", "colossal", "unsteady", "ethical", "whirlwind", "measly", "strange", "unlined",
    "wicked", "golden", "spanish", "agitated", "avaricious", "altruistic", "well-to-do", "ample",
    "obvious", "forsaken", "juicy", "puzzled", "trim", "last", "coarse", "bitter", "splendid",
    "amused", "majestic", "animated", "willing", "official", "unhealthy", "colossal",
    "classic", "unwieldy", "lean", "spirited", "warm", "buttery", "mixed", "chilly", "disloyal",
]
WEBSITE_NOUN = [
    "mythology", "metabolite", "confusion", "alligator", "entry", "mentor", "zen", "resource",
    "tuba", "haversack", "vicinity", "cellar", "deck", "tributary", "sweatshop", "taro",
    "boulevard", "step", "mantua", "chops", "birth", "carboxyl", "lay", "bungalow", "solution",
    "steak", "remark", "peninsula", "lady", "popularity", "nucleotidase", "accompanist",
    "laughter", "lox", "sermon", "inspection", "request", "chiffonier", "unique", "teammate",
    "retention", "custody", "siege", "retention", "cardboard", "underpants", "disadvantage",
    "effector",
]
TLDS = ["com", "net", "org", "info", "us", "biz", "name"]

# Edge-case values intentionally seen in real test feeds — included sparingly when --edge-cases
EDGE_LAST_NAMES = ["PII", "PII", "PII"]
EDGE_EMAILS = [
    "/test2@example\\.com/i",             # regex-looking
    "wrong@com",                            # malformed
    "invalid_email@outlook.com",
    "invalid_email@yahoo.ca",
]
EDGE_PHONES = ["12345", "+abcdefg12", "/^\\+14448825071$/i", "(514) 555-0101"]

# Product catalogue pools
PRODUCT_BRANDS = ["Northline", "Market Studio", "Everyday Goods", "City Thread", "Outpost Makers"]
PRODUCT_CATEGORIES = [
    ("mens", "Men's", "mens-t-shirts", "T-Shirts"),
    ("mens", "Men's", "mens-jeans", "Jeans"),
    ("mens", "Men's", "mens-jackets", "Jackets"),
    ("womens", "Women's", "womens-tops", "Tops"),
    ("womens", "Women's", "womens-dresses", "Dresses"),
    ("womens", "Women's", "womens-denim", "Denim"),
    ("accessories", "Accessories", "belts", "Belts"),
    ("accessories", "Accessories", "bags", "Bags"),
]
PRODUCT_COLORS = [("BRN", "Brown"), ("WHT", "White"), ("BLK", "Black"), ("NVY", "Navy"), ("GRY", "Grey"), ("RED", "Red")]
PRODUCT_SIZES = [
    ("02 - X-Small", "X-Small"), ("04 - Small", "Small"), ("06 - Medium", "Medium"),
    ("08 - Large", "Large"), ("10 - X-Large", "X-Large"), ("12 - XX-Large", "XX-Large"),
    ("13 - XXX-Large", "XXX-Large"),
]


# ---------- helpers ----------

def rand_phone(rng: random.Random) -> str:
    style = rng.choice(["e164", "paren", "dashed"])
    area = rng.randint(200, 989)
    p1 = rng.randint(200, 999)
    p2 = rng.randint(1000, 9999)
    if style == "e164":
        return f"+1{area}{p1}{p2}"
    if style == "paren":
        return f"({area}) {p1}-{p2:04d}"
    return f"{area}-{p1}-{p2:04d}"


def rand_email(rng: random.Random, first: str, last: str) -> str:
    domain = rng.choice(DOMAINS_NORMAL)
    local = f"{first.lower()}.{last.lower().replace(' ', '').replace(chr(39), '')}{rng.randint(1, 99)}"
    return f"{local}@{domain}"


def rand_website(rng: random.Random) -> str:
    return f"https://{rng.choice(WEBSITE_ADJ)}-{rng.choice(WEBSITE_NOUN)}.{rng.choice(TLDS)}"


def rand_address_parts(rng: random.Random) -> dict:
    num = rng.randint(100, 99999)
    street = rng.choice(STREET_PREFIXES)
    suffix = rng.choice(STREET_SUFFIXES)
    unit = f" {suffix} {rng.randint(100, 999)}" if suffix else ""
    city = rng.choice(CITIES)
    state = rng.choice(STATES)
    zipcode = f"{rng.randint(1000, 99999):05d}"
    return {
        "line1": f"{num} {street}{unit}",
        "city": city,
        "state": state,
        "postal_code": zipcode,
        "country": "US",
    }


def rand_birthday(rng: random.Random) -> str:
    year = rng.randint(1945, 2007)
    month = rng.randint(1, 12)
    day = rng.randint(1, 28)
    return f"{year}-{month:02d}-{day:02d}"


def rand_datetime_str(rng: random.Random, start: datetime, end: datetime, hour_padded: bool = False) -> str:
    delta = end - start
    seconds = rng.randint(0, int(delta.total_seconds()))
    dt = start + timedelta(seconds=seconds)
    if hour_padded:
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    return f"{dt.year}-{dt.month:02d}-{dt.day:02d} {dt.hour}:{dt.minute:02d}:{dt.second:02d}"


def filename(retailer: str, feed_type: str, when: datetime | None = None, rng: random.Random | None = None) -> str:
    when = when or datetime.now()
    rng = rng or random.Random()
    return f"{retailer}-{feed_type}-{when:%Y%m%d}-{rng.randint(100000, 999999)}.csv"


def write_csv(path: Path, headers: list[str], rows: list[list], quote_all: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    quoting = csv.QUOTE_ALL if quote_all else csv.QUOTE_MINIMAL
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh, quoting=quoting)
        writer.writerow(headers)
        writer.writerows(rows)


# ---------- generators ----------

def gen_customers(count: int, rng: random.Random, edge: bool, env: str) -> tuple[list[str], list[list]]:
    """Standard customer feed — 28 hyphenated columns, semicolon-joined address."""
    headers = [
        "id", "first-name", "last-name", "email-default", "email-alternates",
        "phone-default", "phone-alternates", "status", "store-id", "employee-id",
        "tag-id", "secondary-employee-ids", "secondary-store-ids", "sf-contact-record-id",
        "addresses", "facebook", "twitter", "instagram", "website",
        "birthday", "anniversary", "misc-date", "crm-last-processed",
        "sf-email-subscription", "preferred-language", "extended-attributes",
        "limited-visibility", "sf-sms-subscription",
    ]
    store_ids = ["test-store-a", "test-store-b", "test-store-c", "13", "14"] if env != "prod" else ["store-001", "store-002", "store-003"]
    employee_ids = ["test-associate-1", "test-associate-2", "test-associate-3"] if env != "prod" else ["emp-1001", "emp-1002", "emp-1003"]
    now = datetime.now()
    base_id = 990000
    rows = []
    for i in range(count):
        first = rng.choice(FIRST_NAMES)
        last = rng.choice(EDGE_LAST_NAMES) if edge and rng.random() < 0.05 else rng.choice(LAST_NAMES)
        has_email = rng.random() < 0.6
        if edge and rng.random() < 0.05:
            email = rng.choice(EDGE_EMAILS)
        else:
            email = rand_email(rng, first, last) if has_email else ""
        if edge and rng.random() < 0.05:
            phone = rng.choice(EDGE_PHONES)
        else:
            phone = rand_phone(rng) if not has_email or rng.random() < 0.5 else ""
        addr = rand_address_parts(rng) if rng.random() < 0.9 else None
        address_str = f"{addr['line1']}; {addr['city']}; {addr['state']} {addr['postal_code']}" if addr else ""
        social_present = rng.random() < 0.3
        rows.append([
            base_id + i,
            first,
            last,
            email,
            email,
            phone,
            phone,
            "new",
            rng.choice(store_ids) if rng.random() < 0.7 else "",
            rng.choice(employee_ids) if rng.random() < 0.6 else "",
            "",
            rng.choice(employee_ids) if rng.random() < 0.3 else "",
            rng.choice(store_ids) if rng.random() < 0.2 else "",
            "",
            address_str,
            "https://example.com/social/demo-retail/facebook" if social_present else "",
            "https://example.com/social/demo-retail/x" if social_present else "",
            "https://example.com/social/demo-retail/instagram" if social_present else "",
            rand_website(rng),
            rand_birthday(rng),
            "",
            "",
            (now - timedelta(days=rng.randint(0, 120))).strftime("%Y-%m-%d %-H:%M:%S") if sys.platform != "win32"
                else (now - timedelta(days=rng.randint(0, 120))).strftime("%Y-%m-%d %H:%M:%S"),
            rng.choice([0, 1, 2]),
            "en_US",
            "",
            "",
            rng.choice([0, 1, 2]),
        ])
    return headers, rows


def gen_customers_inbound(count: int, rng: random.Random, edge: bool, env: str) -> tuple[list[str], list[list]]:
    """Inbound customer feed — camelCase headers, JSON-encoded addresses/attributes."""
    headers = [
        "id", "firstName", "lastName", "emailDefault", "emailAlternates",
        "phoneDefault", "phoneAlternates", "status", "retailerStoreId", "employeeId",
        "tags", "secondary-employee-ids", "secondary-store-ids", "sf-contact-record-id",
        "addresses", "facebook", "twitter", "instagram", "website",
        "birthday", "anniversary", "misc-date", "crm-last-processed",
        "sf-email-subscription", "preferred-language", "attributes",
        "limited-visibility", "sf-sms-subscription",
    ]
    now = datetime.now()
    base_id = 79900
    rows = []
    for i in range(count):
        first = rng.choice(FIRST_NAMES)
        last = rng.choice(LAST_NAMES)
        email = f"qatest+{first.lower()}{rng.randint(1,99)}@example.com"
        phone_a = rand_phone(rng)
        phone_b = rand_phone(rng)
        addr = rand_address_parts(rng)
        addresses_json = json.dumps([{
            "address_line_1": addr["line1"],
            "city": addr["city"],
            "state": addr["state"],
            "country": "United States",
            "postal_code": addr["postal_code"],
            "label": "Home",
            "is_default": 1,
        }], separators=(",", ":"))
        by = rng.randint(1945, 2007)
        bm = rng.randint(1, 12)
        bd = rng.randint(1, 28)
        bday_json = json.dumps({"year": str(by), "month": str(bm), "date": str(bd)}, separators=(",", ":"))
        attrs = []
        # Example attribute payload — small, random subset
        if rng.random() < 0.6:
            attrs.append({"attribute_id": "1001", "attribute_value": f"nick{rng.randint(1,999)}"})
        if rng.random() < 0.4:
            attrs.append({"attribute_id": "1007", "attribute_value": str(rng.randint(1, 3))})
        if rng.random() < 0.3:
            attrs.append({"attribute_id": "1009", "attribute_value": f"{rng.uniform(5, 13):.1f}"})
        attrs_json = json.dumps(attrs, separators=(",", ":")) if attrs else ""
        rows.append([
            base_id + i,
            last,  # note: inbound sample shows firstName="Rambola" lastName="Jackie" (swapped); replicate variability
            first,
            email,
            email,
            phone_a,
            phone_b,
            "new",
            str(rng.randint(1, 50)),
            str(rng.randint(10000000, 99999999)),
            "",
            "",
            "",
            "",
            addresses_json,
            f"{first.lower()}.{last.lower()}",
            f"{first.lower()[:3]}{rng.randint(100,999)}",
            f"{first.lower()}{rng.randint(10,99)}",
            rand_website(rng),
            bday_json,
            bday_json,
            bday_json,
            (now - timedelta(days=rng.randint(0, 120))).strftime("%Y-%m-%d %H:%M:%S"),
            rng.choice([0, 1]),
            "en_US",
            attrs_json,
            0,
            rng.choice([0, 1, 2]),
        ])
    return headers, rows


def gen_transactions(count: int, rng: random.Random, edge: bool, env: str, customer_ids: list[str] | None = None) -> tuple[list[str], list[list]]:
    """Full transactions feed — 16 columns, customer-id reference."""
    headers = [
        "parent-id", "id", "type", "date", "customer-id", "store-id", "fulfillment",
        "currency", "product-id", "product-attribute-1", "product-attribute-2",
        "unit-price", "units", "employee-id", "last-updated", "brand",
    ]
    end = datetime.now()
    start = end - timedelta(days=365)
    store_ids = ["13", "14", "15"] if env == "prod" else ["13", "test-store-a", "test-store-b"]
    types = ["sale"] * 18 + ["return", "canceled"]
    cust_pool = customer_ids or [f"cpd2818-r-{i:03d}" for i in range(1, 50)]
    rows = []
    for i in range(count):
        cust = rng.choice(cust_pool)
        tx_id = f"{cust}-{rng.randint(1, 9)}"
        rows.append([
            tx_id,
            tx_id,
            rng.choice(types),
            rand_datetime_str(rng, start, end, hour_padded=True),
            cust,
            rng.choice(store_ids),
            "",
            rng.choice(["USD", "USD", "USD", "CAD"]),
            "",
            "",
            "",
            f"{rng.uniform(20, 5000):.2f}",
            1,
            "",
            "",
            "",
        ])
    return headers, rows


def gen_transaction_updates(count: int, rng: random.Random, edge: bool, env: str) -> tuple[list[str], list[list]]:
    """Simpler transaction feed — uses customer-email + customer-name, includes transaction-total."""
    headers = [
        "parent-id", "id", "type", "date", "employee-id", "store-id",
        "customer-email", "customer-name", "currency", "transaction-total",
        "product-id", "unit-price", "units",
    ]
    end = datetime.now()
    start = end - timedelta(days=180)
    store_ids = ["test-store-a", "test-store-b"] if env != "prod" else ["store-001", "store-002"]
    rows = []
    parent_id = rng.randint(100000, 999999)
    for i in range(count):
        first = rng.choice(FIRST_NAMES)
        last = rng.choice(LAST_NAMES)
        if edge and rng.random() < 0.1:
            email = rng.choice(EDGE_EMAILS)
        else:
            email = rand_email(rng, first, last)
        units = rng.randint(1, 10)
        unit_price = rng.randint(20, 2000)
        rows.append([
            parent_id,
            parent_id + (i + 1) * 100,
            "sale",
            rand_datetime_str(rng, start, end, hour_padded=True),
            str(rng.randint(10000000, 99999999)),
            rng.choice(store_ids),
            email,
            f"{first} {last}",
            rng.choice(["USD", "CAD"]),
            unit_price * units,
            str(rng.randint(10000000, 99999999)),
            unit_price,
            units,
        ])
    return headers, rows


def gen_subscribe(count: int, rng: random.Random, edge: bool, env: str) -> tuple[list[str], list[list]]:
    """Email subscribe/unsubscribe feed — 2 columns with title-case headers."""
    headers = ["Email Address", "Current Opt-In Status"]
    rows = []
    for _ in range(count):
        first = rng.choice(FIRST_NAMES)
        last = rng.choice(LAST_NAMES)
        if edge and rng.random() < 0.05:
            email = rng.choice(["wrong@com", "invalid_email@yahoo.ca", "/test@example\\.com/i"])
        else:
            email = rand_email(rng, first, last)
        rows.append([email, rng.choice(["Y", "N"])])
    return headers, rows


def gen_products(count: int, rng: random.Random, edge: bool, env: str) -> tuple[list[str], list[list]]:
    """Products catalogue — 34 columns, all values quoted."""
    headers = [
        "id", "parent-id", "gtin", "title", "description", "brand", "link", "image-link",
        "is-available", "price", "sale-price", "sale-start-date", "sale-end-date",
        "category-level1-id", "category-level1-title", "category-level2-id", "category-level2-title",
        "arrival-date", "language-code",
        "variant-attribute-1-name", "variant-attribute-1-value", "variant-attribute-1-group",
        "variant-attribute-1-swatch-url",
        "variant-attribute-2-name", "variant-attribute-2-value", "variant-attribute-2-group",
        "variant-attribute-2-swatch-url",
        "variant-attribute-3-name", "variant-attribute-3-value", "variant-attribute-3-group",
        "variant-attribute-3-swatch-url",
        "is-default", "categories", "badge",
    ]
    rows = []
    parent_id = f"{rng.randint(10000, 99999)}FK{rng.randint(100, 999)}"
    title = "Reclaim Drop Needle Thermal"
    desc = "Solid knit thermal. Contrast stitch details."
    cat = rng.choice(PRODUCT_CATEGORIES)
    arrival = (datetime.now() - timedelta(days=rng.randint(30, 3000))).strftime("%Y-%m-%d")
    price = f"{rng.uniform(19.95, 199.95):.2f}"
    brand = rng.choice(PRODUCT_BRANDS)
    badge = json.dumps({
        "badge_text": "Best Seller #1", "badge_color": "#00FF00",
        "badge_start_date": "2024-12-31", "badge_end_date": "2026-12-31",
    }, separators=(",", ":"))
    for i in range(count):
        sku = str(rng.randint(4_000_000_000, 4_999_999_999))
        color_code, color_name = rng.choice(PRODUCT_COLORS)
        size_value, size_group = rng.choice(PRODUCT_SIZES)
        link = f"https://catalog.example.com/products/{parent_id}/skus/{sku}"
        image = f"https://assets.example.com/products/{parent_id}/{color_code}/images/{rng.getrandbits(64):x}.jpg"
        swatch = f"https://assets.example.com/products/{parent_id}/{color_code}/swatches/{rng.getrandbits(64):x}.jpg"
        rows.append([
            sku, parent_id, sku, title, desc, brand, link, image,
            rng.choice([1, 1, 1, 0]),  # mostly available
            price, "", "", "",
            cat[0], cat[1], cat[2], cat[3],
            arrival, "en_US",
            "Color", color_name, color_name, swatch,
            "Size", size_value, size_group, "",
            "", "", "", "",
            0, "", badge,
        ])
    return headers, rows


def gen_extended_attributes(count: int, rng: random.Random, edge: bool, env: str) -> tuple[list[str], list[list]]:
    """Customer extended attribute definitions — 16 columns."""
    headers = [
        "attribute_id", "description", "attribute_type", "label", "position",
        "default_value", "place_holder", "is_required", "is_editable", "is_visible",
        "is_searchable", "is_filterable", "validation_rule", "panel_id", "panel_label",
        "panel_position",
    ]
    sample_attrs = [
        ("Nickname", "text"),
        ("Family Bio", "string"),
        ("Date of Kids Birthday", "date"),
        ("Preferred Shopping Time", "time"),
        ("Suggested Next Visit", "datetime"),
        ("Outlet Shopper?", "boolean"),
        ("Favourite Color", "single-select"),
        ("Preferred Brands", "multi-select"),
        ("Shoe Size", "decimal"),
        ("Suit Size", "int"),
        ("Spending Limit", "currency"),
    ]
    select_options_color = json.dumps([
        {"value": "1", "label": "Black"},
        {"value": "2", "label": "Red"},
        {"value": "3", "label": "Green"},
    ])
    select_options_brand = json.dumps([
        {"value": "1", "label": "Hugo Boss"},
        {"value": "2", "label": "Armani"},
        {"value": "3", "label": "Zegna"},
    ])
    rows = []
    for i in range(count):
        label, atype = sample_attrs[i % len(sample_attrs)]
        default = ""
        if atype == "single-select" and "Color" in label:
            default = select_options_color
        elif atype == "multi-select":
            default = select_options_brand
        panel_id = 1 if i % 3 == 0 else 2
        panel_label = "Personal Info" if panel_id == 1 else "Shopping Preferences"
        rows.append([
            1001 + i, label, atype, label, (i % 8) + 1, default, "",
            0, 1, 1, 1, 1, "", panel_id, panel_label, (i % 3) + 1,
        ])
    return headers, rows


GENERATORS = {
    "customers": gen_customers,
    "customers-inbound": gen_customers_inbound,
    "transactions": gen_transactions,
    "transaction-updates": gen_transaction_updates,
    "subscribe": gen_subscribe,
    "products": gen_products,
    "extended-attributes": gen_extended_attributes,
}


def main() -> int:
    p = argparse.ArgumentParser(description="Generate sample retail CSV feeds.")
    p.add_argument("--type", required=True, choices=FEED_TYPES, help="Feed type to generate.")
    p.add_argument("--retailer", required=True, help="Retailer slug used in filename (e.g., demo, samplebrand, qashop).")
    p.add_argument("--env", required=True, choices=["dev", "qa", "staging", "prod"],
                   help="Target environment — affects defaults like store/employee IDs.")
    p.add_argument("--count", type=int, default=50, help="Number of rows to generate.")
    p.add_argument("--output-dir", default=".", help="Directory to write the CSV into.")
    p.add_argument("--seed", type=int, help="Random seed for reproducible output.")
    p.add_argument("--edge-cases", action="store_true",
                   help="Sprinkle invalid emails, PII tags, regex-looking values for QA scenarios.")
    p.add_argument("--filename", help="Override generated filename (skill should usually let it auto-name).")
    args = p.parse_args()

    rng = random.Random(args.seed)
    gen = GENERATORS[args.type]
    headers, rows = gen(args.count, rng, args.edge_cases, args.env)

    fname = args.filename or filename(args.retailer, _filename_segment(args.type), rng=rng)
    out_path = Path(args.output_dir) / fname
    quote_all = args.type == "products"
    write_csv(out_path, headers, rows, quote_all=quote_all)
    print(f"Wrote {len(rows)} rows -> {out_path}")
    return 0


def _filename_segment(feed_type: str) -> str:
    # Map internal type names to filename segments used by the generated files.
    return {
        "customers": "customers",
        "customers-inbound": "customers-inbound",
        "transactions": "transactions",
        "transaction-updates": "transactionupdates",
        "subscribe": "subscribe-unsubscribe",
        "products": "products",
        "extended-attributes": "customer-extend-attributes",
    }[feed_type]


if __name__ == "__main__":
    raise SystemExit(main())
