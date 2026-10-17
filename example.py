"""AliExpress product research with the AliExpress Search Scraper on Apify.

Searches AliExpress for each keyword sorted by orders (best sellers first),
saves aliexpress_products.csv, and prints per keyword: median price, median
orders, Choice share, how many cards show a new-shopper welcome price, and a
shortlist of proven products (10,000+ orders, rating 4.7+, delivery <= 14 days).

Usage:
    pip install -r requirements.txt
    set APIFY_TOKEN=<YOUR_APIFY_TOKEN>      (export on macOS/Linux)
    python example.py "mechanical keyboard" "phone case"
"""
import csv
import os
import sys
from collections import defaultdict
from statistics import median

from apify_client import ApifyClient

ACTOR_ID = "rel8ble/aliexpress-search-scraper"
MIN_ORDERS, MIN_RATING, MAX_DAYS = 10_000, 4.7, 14

token = os.environ.get("APIFY_TOKEN", "<YOUR_APIFY_TOKEN>")
keywords = sys.argv[1:] or ["mechanical keyboard"]

client = ApifyClient(token)
run = client.actor(ACTOR_ID).call(run_input={
    "keywords": keywords,
    "sort": "orders",            # most sold first
    "shipToCountry": "US",
    "currency": "USD",
    "maxItemsPerSearch": 120,    # two pages per keyword (~$0.18 each)
    "includeAds": False,         # organic results only
})
items = list(client.dataset(run["defaultDatasetId"]).iterate_items())
print(f"{len(items)} products for {len(keywords)} keyword(s)\n")

fields = ["keyword", "position", "productId", "title", "price", "regularPrice",
          "originalPrice", "discountPercent", "priceIsNewShopperDeal", "rating",
          "ordersCount", "isChoice", "deliveryDaysMin", "deliveryDaysMax",
          "listedAt", "url"]
with open("aliexpress_products.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
    w.writeheader()
    w.writerows(items)

by_kw = defaultdict(list)
for it in items:
    by_kw[it["keyword"]].append(it)

for kw, rows in by_kw.items():
    prices = [r["price"] for r in rows if r.get("price") is not None]
    orders = [r["ordersCount"] for r in rows if r.get("ordersCount") is not None]
    choice = sum(1 for r in rows if r.get("isChoice"))
    welcome = sum(1 for r in rows if r.get("priceIsNewShopperDeal"))
    print(f"== {kw} ({len(rows)} products)")
    if prices:
        print(f"   median price ${median(prices):.2f}")
    if orders:
        print(f"   median orders {median(orders):,.0f}")
    print(f"   AliExpress Choice: {choice}/{len(rows)}, new-shopper welcome price: {welcome}/{len(rows)}")

    shortlist = [r for r in rows
                 if (r.get("ordersCount") or 0) >= MIN_ORDERS
                 and (r.get("rating") or 0) >= MIN_RATING
                 and (r.get("deliveryDaysMax") or 99) <= MAX_DAYS]
    print(f"   proven ({MIN_ORDERS:,}+ orders, {MIN_RATING}+ stars, <= {MAX_DAYS} days): {len(shortlist)}")
    for r in shortlist[:10]:
        flag = " (welcome price)" if r.get("priceIsNewShopperDeal") else ""
        print(f"     ${r['price']:>6.2f}  {r['ordersCount']:>7,} orders  {r['rating']}*  {r['title'][:60]}{flag}")
    print()
