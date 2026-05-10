"""yfinance-backed data layer with filter logic.

Fetches price + free-float per ticker, caches for 15 minutes, and
returns rows grouped by Biotechnology category folder.
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass

import streamlit as st
import yfinance as yf

from universe import UNIVERSE, all_tickers

MIN_PRICE = 1.0
MAX_PRICE = 20.0
MAX_FLOAT = 20_000_000


@dataclass(frozen=True)
class Quote:
    ticker: str
    price: float | None
    float_shares: int | None
    market_cap: int | None
    sector: str | None
    industry: str | None
    error: str | None = None

    def passes_filter(self) -> bool:
        if self.error or self.price is None or self.float_shares is None:
            return False
        return (
            MIN_PRICE <= self.price <= MAX_PRICE
            and self.float_shares < MAX_FLOAT
        )


def _fetch_one(ticker: str) -> Quote:
    try:
        info = yf.Ticker(ticker).info
        if not info or info.get("regularMarketPrice") is None and info.get("currentPrice") is None:
            return Quote(ticker, None, None, None, None, None, error="no data")
        price = info.get("currentPrice") or info.get("regularMarketPrice")
        return Quote(
            ticker=ticker,
            price=float(price) if price is not None else None,
            float_shares=info.get("floatShares"),
            market_cap=info.get("marketCap"),
            sector=info.get("sector"),
            industry=info.get("industry"),
        )
    except Exception as exc:
        return Quote(ticker, None, None, None, None, None, error=str(exc)[:120])


@st.cache_data(ttl=900, show_spinner=False)
def fetch_quotes(tickers: tuple[str, ...]) -> dict[str, Quote]:
    """Fetch quotes for the given tickers in parallel. Cached 15 min."""
    out: dict[str, Quote] = {}
    with ThreadPoolExecutor(max_workers=10) as pool:
        futures = {pool.submit(_fetch_one, t): t for t in tickers}
        for fut in as_completed(futures):
            q = fut.result()
            out[q.ticker] = q
    return out


def filtered_by_category() -> dict[str, list[Quote]]:
    """Return surviving quotes grouped by Biotechnology folder."""
    quotes = fetch_quotes(tuple(sorted(all_tickers())))
    result: dict[str, list[Quote]] = {}
    for folder, tickers in UNIVERSE.items():
        rows = [quotes[t] for t in tickers if t in quotes and quotes[t].passes_filter()]
        rows.sort(key=lambda q: (q.float_shares or 0))
        result[folder] = rows
    return result
