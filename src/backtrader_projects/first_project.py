# -*- coding: utf-8 -*-
"""
Backtrader Trading Strategy Template
Essential imports for algorithmic trading backtests
"""

from __future__ import (absolute_import, division, print_function,
                        unicode_literals)
import sys

import backtrader as bt
import datetime
import pandas as pd
import yfinance as yf
import matplotlib.pyplot as plt

print("Trading environment successfully initialized!")

symbol='INFY'
start_date = '2023-01-01'
end_date = '2026-12-01'

print(f"Fetching {symbol} data from {start_date} to {end_date}")

try:
    # Fetch day-wise stock data
    stock_data = yf.download(symbol, start=start_date, end=end_date)

    # Clean column structure (remove multi-level indexes if present)
    if stock_data.columns.nlevels > 1:
        stock_data.columns = stock_data.columns.droplevel(1)
    print(f"Successfully retrieved {stock_data.shape[0]} trading days")

    # Ensure proper date indexing
    if not isinstance(stock_data.index, pd.DatetimeIndex):
        print("Converting index to datetime format...")
        stock_data.index = pd.to_datetime(stock_data.index)

    # Validate data completeness
    if stock_data.empty:
        print("Warning: No data retrieved. Check symbol and date range.")
        exit(1)

    # Display sample data
    print("Market data successfully prepared for backtesting.")

    print(f"\nFirst 5 rows:")
    print(stock_data.head(5))

    print("\nData structure:")
    stock_data.info()

    data_feed = bt.feeds.PandasData(
        dataname=stock_data,
        datetime=None,
        open='Open',
        high='High',
        low='Low',
        close='Adj Close',
        volume='Volume',
        openinterest=None,
    )

    print(f"Backtrader data feed created: {type(data_feed)}")

    # Verify data feed properties
    # print(f"Data feed time range: {data_feed.fromdate} to {data_feed.todate}")
    print(f"Total data points: {len(data_feed)}")

    # Check for data completeness
    if len(data_feed) == 0:
        raise ValueError("Data feed is empty - check your data source")

except Exception as err:
    print(f"Data retrieval failed: {err}")
    sys.exit(1)
