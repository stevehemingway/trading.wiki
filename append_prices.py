#!/usr/bin/env python3
"""
Append a line with ISO-date, currency, and last/closing price
to every *.m4 file in the supplied directory, using Nasdaq Data Link (Quandl).

Environment variable NDQ_API_KEY must be set.
The script is idempotent: if the last line already looks like
a price line it will not append again.
"""

import os
import sys
import time
import re
from datetime import datetime, timedelta
import requests
import glob

API_URL = "https://data.nasdaq.com/api/v3/datasets"

PRICE_LINE_RE = re.compile(r"^(\d{4}-\d{2}-\d{2}) [A-Z]{3} \d+(?:\.\d+)?$")


def get_quote(symbol: str, api_key: str) -> dict:
    """
    Return the most recent price block from Nasdaq Data Link.
    Returns a dict with 'price', 'currency', 'date'.
    """
    # Build the dataset code for the WIKI dataset (or adjust as needed)
    dataset = f"WIKI/{symbol.upper()}"

    params = {
        "api_key": api_key,
        "limit": 2,
    }
    url = f"{API_URL}/{dataset}.json"
    r = requests.get(url, params=params, timeout=30)
    r.raise_for_status()
    data = r.json()

    dataset = data.get("dataset")
    if not dataset:
        raise RuntimeError(f"No dataset found for {symbol}")

    data_list = dataset.get("data")
    if not data_list or len(data_list) == 0:
        raise RuntimeError(f"No data returned for {symbol}")

    # data_list[0] is the most recent
    # The columns are typically: Date, Open, High, Low, Close, Volume, etc.
    recent_entry = data_list[0]
    date, close_price = recent_entry[0], recent_entry[4]
    currency = "USD"  # Nasdaq Data Link WIKI data is in USD
    return {"price": float(close_price), "currency": currency, "date": date}


def process_directory(directory: str, api_key: str):
    pattern = os.path.join(directory, "*.m4")
    files = sorted(glob.glob(pattern))
    if not files:
        print(f"No *.m4 files found in {directory}", file=sys.stderr)
        return

    for path in files:
        basename = os.path.basename(path)
        # filename is ticker.ext, e.g. AAPL.m4
        symbol = os.path.splitext(basename)[0]

        # skip files that clearly aren't tickers
        if symbol.startswith(".") or symbol.lower() in {".index", ".todo"}:
            continue

        # read last non-empty line
        last_line = ""
        try:
            with open(path, "rb") as fh:
                fh.seek(-2048, 2)  # last 2 KB
                last_line = fh.read().decode("utf-8").splitlines()[-1]
        except (OSError, IndexError):
            last_line = ""

        m = PRICE_LINE_RE.match(last_line)
        if m:
            last_date_str = m.group(1)
            last_date = datetime.strptime(last_date_str, "%Y-%m-%d").date()
            if datetime.utcnow().date() - last_date < timedelta(days=7):
                print(f"{basename}: price line is recent (< 7 days) – skipping")
                continue

        try:
            qt = get_quote(symbol, api_key)
        except Exception as e:
            print(f"Skipping {basename}: {e}", file=sys.stderr)
            continue

        line = f"{qt['date']} {qt['currency']} {qt['price']}\n"

        # append to file
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(line)

        print(f"{basename}: {line.rstrip()}")
        time.sleep(0.25)  # be polite with the API


def main():
    if len(sys.argv) != 2:
        print("Usage: append_prices.py DIRECTORY", file=sys.stderr)
        sys.exit(1)
    directory = sys.argv[1]
    api_key = os.getenv("NDQ_API_KEY")
    if not api_key:
        print("Environment variable NDQ_API_KEY not set", file=sys.stderr)
        sys.exit(1)

    process_directory(directory, api_key)


if __name__ == "__main__":
    main()
