from __future__ import absolute_import, division, print_function, unicode_literals

import datetime
import os.path
import sys

# Import backtrader platform
import backtrader as bt

import yfinance as yf

class TestStrategy(bt.Strategy):
    def log(self, txt, dt=None):
        '''Logging function for this strategy'''
        dt = dt or self.datas[0].datetime.date(0)
        print(f"{dt.isoformat()}, {txt}")

    def __init__(self) -> None:
        # the strategy already has a list of datas present in the platform
        self.dataclose = self.datas[0].close    # Datas is a standard list; can be accessed in the order they were inserted
        # The first data in the list self.datas[0] is the default data for trading operations.
        # self.dataclose keeps a reference to the close line.

    def next(self) -> None:
        # The next method will be called on each bar of the system clock (self.datas[0])
        # Simple log the closing price of the series from the reference
        self.log(f"Close, {self.dataclose[0]}")

        if self.dataclose[0] < self.dataclose[-1]:
            # Current close is less than previous close
            if self.dataclose[-1] < self.dataclose[-2]:
                self.log(f"BUY CREATE, {self.dataclose[0]}")
                self.buy()

if __name__=='__main__':
    # Initialize data
    df = yf.download("BTC-USD", period="1y", interval="1d").droplevel(1,1)

    cerebro = bt.Cerebro()  # Creates a broker instance in the background

    # Add a strategy
    cerebro.addstrategy(TestStrategy)

    # print(f"Starting Portfolio Value: {cerebro.broker.getvalue()}") # The instance already has some cash to start with
    # Create a data feed
    data = bt.feeds.PandasData(dataname=df,
        open='Open',
        high='High',
        low='Low',
        close='Close',
        openinterest=None
    )

    cerebro.adddata(data)

    cerebro.broker.setcash(100000.0)
    print(f"Starting Portfolio Value: {cerebro.broker.getvalue()}") # The instance already has some cash to start with

    cerebro.run()

    print(f"Final Portfolio value {cerebro.broker.getvalue()}")
