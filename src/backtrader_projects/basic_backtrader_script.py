from __future__ import absolute_import, division, print_function, unicode_literals

import datetime
import os.path
import sys

# Import backtrader platform
import backtrader as bt

import yfinance as yf

class TestStrategy(bt.Strategy):
    params = (
        ( 'exitbars', 5),
        ('myparam', 19)
    )
    def log(self, txt, dt=None):
        '''Logging function for this strategy'''
        dt = dt or self.datas[0].datetime.date(0)
        print(f"{dt.isoformat()}, {txt}")

    def __init__(self) -> None:
        # the strategy already has a list of datas present in the platform
        self.dataclose = self.datas[0].close    # Datas is a standard list; can be accessed in the order they were inserted
        # The first data in the list self.datas[0] is the default data for trading operations.
        # self.dataclose keeps a reference to the close line.

        # To keep track of pending orders
        self.order = None

    def notify_order(self, order):
        if order.status in [order.Submitted, order.Accepted]:
            # Buy/Sell order submitted/accepted to/by broker - nothing more to do
            return
        if order.status in [order.Completed]:
            if order.isbuy():
                self.log(f"BUY Executed, {order.executed.price}")
            elif order.issell():
                self.log(f"SELL Executed, Price: {order.executed.price}, Cost: {order.executed.value}, Comm {order.executed.comm}")
            self.bar_executed = len(self)

        elif order.status in [order.Canceled, order.Margin, order.Rejected]:
            self.log("Order Canceled/Margin/Rejected")

        self.order = None

    def notify_trade(self, trade):
        if not trade.isclosed:
            return
        self.log(f"OPERATION PROFIT, GROSS {trade.pnl}, NET {trade.pnlcomm}")

    def next(self) -> None:
        # The next method will be called on each bar of the system clock (self.datas[0])
        # Simple log the closing price of the series from the reference
        self.log(f"Close, {self.dataclose[0]}")

        # If an order in pending, we cannot send a 2nd one
        if self.order:
            return

        # Check if we are in the market
        if not self.position:
            # We are no - we might buy
            if self.dataclose[0] < self.dataclose[-1] and self.dataclose[-1] < self.dataclose[-2]:
                # Buy with all default parameters
                self.log(f"BUY CREATE, {self.dataclose[0]}")
                # Keep track of the created order to prevent 2nd order
                self.order = self.buy()
        else:
            # Already in market - we might sell
            if len(self) >= (self.bar_executed + self.params.exitbars):
                # Sell with all possible default parameters
                self.log(f"SELL CREATE, {self.dataclose[0]}")
                # Keep track of the created order to prevent 2nd order
                self.order = self.sell()


if __name__=='__main__':
    # Initialize data
    df = yf.download("BTC-USD", period="1y", interval="1d").droplevel(1,1)

    cerebro = bt.Cerebro()  # Creates a broker instance in the background

    # Add a strategy
    cerebro.addstrategy(TestStrategy, myparam=10, exitbars=7)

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

    # Add a FixedSize sizer according to the stake
    cerebro.addsizer(bt.sizers.FixedSize, stake=10)

    # Set a desired cash start
    cerebro.broker.setcash(10000000.0)

    # Set a commision - 0.1%
    cerebro.broker.setcommission(commission=0.001)
    print(f"Starting Portfolio Value: {cerebro.broker.getvalue()}") # The instance already has some cash to start with

    cerebro.run()

    print(f"Final Portfolio value {cerebro.broker.getvalue()}")
