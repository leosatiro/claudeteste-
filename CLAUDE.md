# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run the app
streamlit run app.py
```

The app runs at `http://localhost:8501` by default.

## Architecture

Single-file Streamlit app (`app.py`) that fetches Brazilian stock data via `yfinance` and renders interactive charts with Plotly.

**Data flow:**
1. `carregar_dados(start, end)` — downloads closing prices for each ticker individually (sequential, not bulk) to avoid SQLite lock errors from yfinance's cache. Returns a `pd.DataFrame` with columns `PETR4`, `ITUB4`, `VALE3` and `date` index.
2. `calcular_retorno(df)` — normalizes prices to percentage return relative to the first row.
3. UI renders top-down: summary cards → price chart → return chart → quotations table.

**Key constants at module level:**
- `TICKERS` — maps short name → Yahoo Finance ticker symbol (`.SA` suffix for B3)
- `CORES` — per-ticker Plotly line colors
- `DATA_MIN / DATA_MAX` — period locked to 2025 (capped at today)

**Caching:** `@st.cache_data(ttl=3600)` on `carregar_dados` — cache busts hourly. Sidebar date inputs are passed as cache key arguments.

## Adding a New Stock

1. Add entry to `TICKERS`, `CORES`, and `NOMES` dicts.
2. No other changes needed — all charts and the table iterate over `TICKERS`.

## GitHub Auto-Sync

Repository: `https://github.com/leosatiro/claudeteste-`

A Stop hook in `.claude/settings.json` automatically commits and pushes all changes to GitHub at the end of every Claude Code response. No manual `git push` is needed.

The hook runs:
```bash
git add -A && git diff --cached --quiet || (git commit -m 'Auto-update via Claude Code' && git push origin main)
```

To disable auto-sync temporarily, comment out or remove the `Stop` hook in `.claude/settings.json`.
