from __future__ import absolute_import, division, print_function, unicode_literals

import datetime
import os.path
import sys

# Import backtrader platform
import backtrader as bt

import yfinance as yf
import pandas as pd


# Create a Stratey
class SMACrossMini(bt.Strategy):
    params = (
        ('fast', 10),
        ('slow', 30),
        ('printlog', True),
    )

    def log(self, txt, dt=None, doprint=True):
        ''' Logging function for this strategy'''
        if self.params.printlog or doprint:
            dt = dt or self.datas[0].datetime.date(0)
            print(f'{dt.isoformat()}, {txt}')

    def __init__(self):
        # Store orders and trades
        self.order = None
        self.trades_log = []

        # Strategy indicators
        self.sma_fast = bt.indicators.SMA(self.datas[0].close, period=self.p.fast)
        self.sma_slow = bt.indicators.SMA(self.datas[0].close, period=self.p.slow)
        self.crossover_ind = bt.indicators.CrossOver(self.sma_fast, self.sma_slow)

    def start(self):
        # Optional hook called at the beginning of every Cerebro run
        self.log("Backtest started")

    def notify_order(self, order):
        # Called when order status changes (Submitted -> Completed, Cancelled, Rejected)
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
        self.order = None

    def notify_trade(self, trade):
        # If a trade is completed, then add it to trade_logs and log a message
        if trade.isclosed:
            self.trades_log.append(dict(
                datetime = self.datas[0].datetime.datetime(0),
                size = trade.size,
                price = trade.price,
                pnl = trade.pnl,
                pnlcomm = trade.pnlcomm,
            ))
            self.log(f"TRADE CLOSED pnl {trade.pnl:.2f} pnlcomm {trade.pnlcomm:.2f}")

    def next(self):
        # If pending order, do nothing
        if self.order:
            return
        # If there is no open position, and crossover happened, BUY
        if not self.position and self.crossover_ind > 0:
            self.buy()
        # If there is an open position and crossover happened, SELL
        elif self.position and self.crossover_ind < 0:
            self.sell()

    def stop(self):
        # Optional hook at the end for cleanup
        self.log(f"(SMA Fast {self.params.fast} SMA Slow {self.params.slow}) Ending Value {self.broker.getvalue():.2f}")
        if self.trades_log:
            # Dump all trades into CSV file and log a message
            pd.DataFrame(self.trades_log).to_csv("trades_sma_logged.csv", index=False)
            self.log("Saved trades_sma_logged.csv")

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
