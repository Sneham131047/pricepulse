"""Mock e-commerce catalog API for PricePulse (run: uvicorn mock_sources.store_server:app --port 8001)."""

from __future__ import annotations

import random
from datetime import datetime, timezone

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI(title="Mock Retail Store")

CATEGORIES = ["electronics", "home", "apparel", "grocery"]
BRANDS = ["NovaTech", "HomeBase", "UrbanWear", "FreshMart"]
RETAILERS = ["alpha_shop", "beta_mart", "gamma_store"]

PRODUCTS = [
    {"sku": f"SKU-{i:04d}", "title": f"Product {i}", "category": random.choice(CATEGORIES),
     "brand": random.choice(BRANDS), "base_price": round(random.uniform(12, 400), 2)}
    for i in range(1, 121)
]


def _price_for(sku: str, retailer: str) -> dict:
    base = next(p["base_price"] for p in PRODUCTS if p["sku"] == sku)
    noise = random.uniform(-0.08, 0.08)
    retailer_bias = {"alpha_shop": -0.02, "beta_mart": 0.0, "gamma_store": 0.03}[retailer]
    price = round(base * (1 + noise + retailer_bias), 2)
    on_sale = random.random() < 0.18
    return {
        "sku": sku,
        "retailer": retailer,
        "title": next(p["title"] for p in PRODUCTS if p["sku"] == sku),
        "category": next(p["category"] for p in PRODUCTS if p["sku"] == sku),
        "brand": next(p["brand"] for p in PRODUCTS if p["sku"] == sku),
        "price": round(price * 0.85, 2) if on_sale else price,
        "currency": "USD",
        "in_stock": random.random() > 0.05,
        "rating_count": random.randint(5, 2500),
        "scrape_ts": datetime.now(timezone.utc).isoformat(),
    }


@app.get("/api/products")
def list_products(retailer: str = "alpha_shop", limit: int = 50, offset: int = 0):
    if retailer not in RETAILERS:
        retailer = RETAILERS[0]
    slice_ = PRODUCTS[offset : offset + limit]
    return [_price_for(p["sku"], retailer) for p in slice_]


@app.get("/catalog", response_class=HTMLResponse)
def catalog_html(retailer: str = "alpha_shop"):
  rows = list_products(retailer=retailer, limit=30, offset=0)
  tr = "".join(
      f"<tr data-sku='{r['sku']}'><td>{r['sku']}</td><td>{r['title']}</td>"
      f"<td class='price'>{r['price']}</td><td>{r['category']}</td>"
      f"<td>{r['brand']}</td><td>{str(r['in_stock']).lower()}</td></tr>"
      for r in rows
  )
  return f"""<!DOCTYPE html><html><body>
  <h1>Catalog — {retailer}</h1>
  <table id='products'><thead><tr><th>SKU</th><th>Title</th><th>Price</th><th>Category</th><th>Brand</th><th>Stock</th></tr></thead>
  <tbody>{tr}</tbody></table></body></html>"""
