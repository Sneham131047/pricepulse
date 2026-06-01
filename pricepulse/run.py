"""Run PricePulse end-to-end. Start mock server first: uvicorn mock_sources.store_server:app --port 8001"""

from __future__ import annotations

import time

import pandas as pd

from pricepulse.ml_train import train_models
from pricepulse.pipeline import build_price_history, engineer_features, run_pipeline
from pricepulse.scrape import scrape_all_retailers


def simulate_history(n_snapshots: int = 8) -> pd.DataFrame:
    """Multiple scrapes to build a short price history for demo."""
    try:
        import httpx
        httpx.get("http://127.0.0.1:8001/api/products", params={"limit": 1}, timeout=1.0)
        snapshots = []
        for _ in range(n_snapshots):
            snapshots.append(scrape_all_retailers())
            time.sleep(0.3)
        return build_price_history(snapshots)
    except Exception:
        from pricepulse.synthetic import generate_catalog_history
        return generate_catalog_history(n_snapshots=n_snapshots)


def main() -> None:
    print("PricePulse: scraping mock store...")
    raw = scrape_all_retailers()
    silver = run_pipeline(raw)
    print(f"  Silver rows: {len(silver)}")

    print("Building synthetic multi-snapshot history...")
    history = simulate_history()
    history = run_pipeline(history)
    features = engineer_features(history)
    print(f"  Feature rows: {len(features)}")

    print("Training models...")
    metrics = train_models(features)
    print("  Metrics:", metrics)


if __name__ == "__main__":
    main()
