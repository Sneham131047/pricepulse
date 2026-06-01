# PricePulse

Competitive pricing intelligence with scrape pipelines and LightGBM forecasting.

## Stack
- **Scraping:** httpx, BeautifulSoup, FastAPI mock source
- **Pipeline:** bronze/silver Parquet, data quality checks
- **ML:** See `requirements.txt`

## Quick start

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Optional mock API (port 8001)
uvicorn mock_server.store_server:app --port 8001

python -m pricepulse.run
streamlit run dashboard/app.py
```

Metrics and models are written under `data/metrics/` and `data/models/`.

## License
MIT
