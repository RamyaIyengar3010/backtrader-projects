from __future__ import absolute_import, division, print_function, unicode_literals

import datetime
import os.path
import sys

# Import backtrader platform
import backtrader as bt

import yfinance as yf


# Create a Stratey
class SMACrossMini(bt.Strategy):
    params = (
        ('fast', 10),
        ('slow', 30),
        ('printlog', True),
    )

    def log(self, txt, dt=None, doprint=True):
        ''' Logging function fot this strategy'''
        if self.params.printlog or doprint:
            dt = dt or self.datas[0].datetime.date(0)
            print(f'{dt.isoformat()}, {txt}')

    def __init__(self):
        self.sma_fast = bt.indicators.SMA(self.datas[0].close, period=self.p.fast)
        self.sma_slow = bt.indicators.SMA(self.datas[0].close, period=self.p.slow)
        self.crossover_ind = bt.indicators.CrossOver(self.sma_fast, self.sma_slow)

    def notify_order(self, order):
        if order.status in [order.Submitted, order.Accepted]:
            # Buy/Sell order submitted/accepted to/by broker - Nothing to do
            return

        # Check if an order has been completed
        # Attention: broker could reject order if not enough cash
        if order.status in [order.Completed]:
            if order.isbuy():
                self.log(
                    'BUY EXECUTED, Price: %.2f, Cost: %.2f, Comm %.2f' %
                    (order.executed.price,
                     order.executed.value,
                     order.executed.comm))

            else:  # Sell
                self.log('SELL EXECUTED, Price: %.2f, Cost: %.2f, Comm %.2f' %
                         (order.executed.price,
                          order.executed.value,
                          order.executed.comm))

        elif order.status in [order.Canceled, order.Margin, order.Rejected]:
            self.log('Order Canceled/Margin/Rejected')

    def next(self):
        if not self.position:
            if self.crossover_ind > 0:
                self.buy()
            elif self.crossover_ind < 0:
                self.sell()

    def stop(self):
        self.log(f"(SMA Fast {self.params.fast} SMA Slow {self.params.slow}) Ending Value {self.broker.getvalue():.2f}")

def run_strategy(ticker = "INFY"):
    df = yf.download(ticker, period="1y", interval="1d", progress=False).droplevel(1,1)
    if hasattr(df.index, "tz"):
        try: df.index.tz_localize(None)
        except: pass

    cerebro = bt.Cerebro()
    cerebro.adddata(bt.feeds.PandasData(dataname=df))
    cerebro.addstrategy(SMACrossMini, fast = 10, slow = 30)
    cerebro.broker.setcash(10000.0)
    cerebro.broker.setcommission(0.001)
    cerebro.addsizer(bt.sizers.PercentSizer, percents=95)
    cerebro.run()
    cerebro.plot()

if __name__=='__main__':
    run_strategy()
