"""Offline fallback data when mock servers are unavailable."""

from __future__ import annotations

import random
from datetime import datetime, timedelta, timezone

import pandas as pd


def generate_catalog_history(n_snapshots: int = 10, n_skus: int = 80) -> pd.DataFrame:
    random.seed(42)
    retailers = ["alpha_shop", "beta_mart", "gamma_store"]
    categories = ["electronics", "home", "apparel"]
    rows = []
    base_ts = datetime.now(timezone.utc) - timedelta(days=n_snapshots)
    for snap in range(n_snapshots):
        ts = base_ts + timedelta(hours=snap * 6)
        for sku_i in range(n_skus):
            sku = f"SKU-{sku_i:04d}"
            base = 50 + (sku_i % 20) * 7.5
            for retailer in retailers:
                drift = snap * random.uniform(-0.5, 0.8)
                price = round(base * (1 + drift / 100) * random.uniform(0.95, 1.05), 2)
                rows.append({
                    "sku": sku,
                    "retailer": retailer,
                    "title": f"Product {sku_i}",
                    "category": categories[sku_i % len(categories)],
                    "brand": "NovaTech",
                    "price": price,
                    "currency": "USD",
                    "in_stock": True,
                    "rating_count": random.randint(20, 800),
                    "scrape_ts": ts.isoformat(),
                })
    return pd.DataFrame(rows)
