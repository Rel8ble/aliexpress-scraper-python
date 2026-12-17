# AliExpress Scraper in Python: search AliExpress products, prices and orders sold (API tutorial)

A Python tutorial for scraping **AliExpress search results** as data: product ID, title, price, original price, discount, new-shopper welcome price vs. regular price, star rating, exact orders sold, AliExpress Choice and ad flags, delivery estimate, category IDs, listing date and images. AliExpress has no open search API for this, so the examples use the [AliExpress Search Scraper](https://apify.com/rel8ble/aliexpress-search-scraper) on Apify through the `apify-client` package. Any ship-to country and currency (US/USD, DE/EUR, GB/GBP, CA, AU, BR...).

> Disclosure: I built this actor; it's a paid tool on Apify ($1.50 per 1,000 products). Apify's free plan includes $5/month of credit, which covers a few thousand products.

## What you can do with it

- **Dropshipping research**: sort by orders and shortlist products with 10,000+ sold, 4.7+ stars and two-week delivery.
- **Price monitoring**: run the same keywords daily and track `price`, `regularPrice` and `discountPercent`.
- **Market sizing**: compare orders sold across niches and ship-to countries.
- **Supplier sourcing**: pull a category page and open the best product URLs.

## Install

```bash
pip install "apify-client>=3"
```

Get an API token at https://console.apify.com/settings/integrations and replace `<YOUR_APIFY_TOKEN>`.

## Quick start (Python)

```python
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")
run = client.actor("rel8ble/aliexpress-search-scraper").call(run_input={
    "keywords": ["mechanical keyboard"],
    "sort": "orders",             # relevance | orders | price-asc | price-desc | newest
    "shipToCountry": "US",
    "currency": "USD",
    "maxPrice": 50,
    "maxItemsPerSearch": 60,      # 60 per page, up to 3,600
    "includeAds": False,
})

for p in client.dataset(run.default_dataset_id).iterate_items():
    print(p["position"], p["price"], p["ordersCount"], p["rating"], p["title"][:60])
```

## Quick start (Node.js)

```javascript
import { ApifyClient } from 'apify-client';

const client = new ApifyClient({ token: '<YOUR_APIFY_TOKEN>' });
const run = await client.actor('rel8ble/aliexpress-search-scraper').call({
    searchUrls: ['https://www.aliexpress.com/category/100003109/women-clothing.html'],
    maxItemsPerSearch: 120,
});
const { items } = await client.dataset(run.defaultDatasetId).listItems();
items.forEach((p) => console.log(p.price, p.ordersCount, p.title));
```

## Full example: best-seller shortlist per keyword

[`example.py`](example.py) searches each keyword sorted by orders, writes `aliexpress_products.csv`, and prints the median price and orders, the Choice share, how many cards show a welcome price, and the products that pass 10,000+ orders / 4.7+ stars / 14-day delivery:

```bash
pip install -r requirements.txt
export APIFY_TOKEN=<YOUR_APIFY_TOKEN>
python example.py "mechanical keyboard" "phone case"
```

## Output sample

Real row from a run on 9 Oct 2026 (`mechanical keyboard`, sorted by orders, ship to US, USD), trimmed:

```json
{
  "position": 1,
  "productId": "1005007539958713",
  "title": "AJAZZ AK820 and AK820PRO Mechanical Gaming Keyboard 75% Layout PBT OEM Keycap RGB Backlight Full Key Anti-Ghosting Type-C",
  "price": 21.7,
  "originalPrice": 60.83,
  "discountPercent": 64,
  "currency": "USD",
  "priceIsNewShopperDeal": false,
  "regularPrice": 21.7,
  "rating": 4.9,
  "ordersCount": 34938,
  "ordersText": "30K+ sold",
  "isAd": false,
  "isChoice": true,
  "deliveryDaysMin": 7,
  "deliveryDaysMax": 13,
  "categoryId": "70802",
  "listedAt": "2024-08-26",
  "url": "https://www.aliexpress.com/item/1005007539958713.html",
  "keyword": "mechanical keyboard",
  "shipToCountry": "US"
}
```

The top 3 of that search:

| # | Product | Price | Was | Orders | Rating | Welcome price? |
|---|---|---|---|---|---|---|
| 1 | AJAZZ AK820 / AK820PRO 75% | $21.70 | $60.83 | 34,938 | 4.9 | no |
| 2 | Akko MonsGeek FUN68 / FUN60 HE magnetic | $32.55 | $69.24 | 22,237 | 4.9 | no |
| 3 | AJAZZ NK61 hot-swap | $11.87 | $41.22 | 16,991 | 4.9 | yes |

Row 3 is a first-time-buyer welcome price (`priceIsNewShopperDeal: true`). When the card states the saving, `regularPrice` gives the normal price so you can compare like with like.

## Price and limits

- **$1.50 per 1,000 products**. One keyword x 60 products = $0.09; 50 keywords x 300 products = $22.50. Failed requests and duplicates are not charged.
- No browser and no login: it reads the product data AliExpress embeds in its search pages, about 600 products a minute.
- AliExpress shows 60 products per page and at most 60 pages per search; sorting by orders or narrowing by price gets more distinct products.
- `storeName` is only on cards where AliExpress includes it (mostly ads).
- Search and category listings only: no product-page variants or reviews.

## Links

- Actor on the Apify Store: https://apify.com/rel8ble/aliexpress-search-scraper
- Apify Python client docs: https://docs.apify.com/api/client/python

## License

MIT for the code in this repo. The actor itself is a paid service on Apify.
