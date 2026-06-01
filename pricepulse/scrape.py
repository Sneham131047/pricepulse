from __future__ import annotations

import httpx
import pandas as pd
from bs4 import BeautifulSoup

from shared.config import MOCK_STORE_URL


def scrape_api(retailer: str = "alpha_shop", base_url: str = MOCK_STORE_URL) -> pd.DataFrame:
    """Collect catalog via JSON API (preferred)."""
    rows: list[dict] = []
    offset = 0
    with httpx.Client(timeout=30.0) as client:
        while True:
            resp = client.get(
                f"{base_url}/api/products",
                params={"retailer": retailer, "limit": 50, "offset": offset},
            )
            resp.raise_for_status()
            batch = resp.json()
            if not batch:
                break
            rows.extend(batch)
            offset += len(batch)
            if len(batch) < 50:
                break
    return pd.DataFrame(rows)


def scrape_html(retailer: str = "alpha_shop", base_url: str = MOCK_STORE_URL) -> pd.DataFrame:
    """Collect catalog via HTML table (BeautifulSoup demo)."""
    with httpx.Client(timeout=30.0) as client:
        resp = client.get(f"{base_url}/catalog", params={"retailer": retailer})
        resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "lxml")
    records = []
    for tr in soup.select("#products tbody tr"):
        records.append({
            "sku": tr.get("data-sku"),
            "title": tr.find_all("td")[1].get_text(strip=True),
            "price": float(tr.find_all("td")[2].get_text(strip=True)),
            "category": tr.find_all("td")[3].get_text(strip=True),
            "brand": tr.find_all("td")[4].get_text(strip=True),
            "in_stock": tr.find_all("td")[5].get_text(strip=True) == "true",
            "retailer": retailer,
        })
    return pd.DataFrame(records)


def scrape_all_retailers(base_url: str = MOCK_STORE_URL) -> pd.DataFrame:
    try:
        frames = []
        for retailer in ("alpha_shop", "beta_mart", "gamma_store"):
            try:
                frames.append(scrape_api(retailer, base_url))
            except httpx.HTTPError:
                frames.append(scrape_html(retailer, base_url))
        return pd.concat(frames, ignore_index=True)
    except httpx.HTTPError:
        from pricepulse.synthetic import generate_catalog_history
        return generate_catalog_history(n_snapshots=1)
