import pandas as pd
import numpy as np


def calculate_commission(price, shares=1, rate=0.001, min_fee=0.01):
    fee = price * shares * rate
    return max(fee, min_fee)


def intraday_strategy(data, commission_rate=0.001):
    df = data.copy()
    daily_return = df["Close"] / df["Open"] * (1 - commission_rate) ** 2 - 1
    df["daily_return"] = daily_return
    df["cumulative_return"] = (1 + df["daily_return"]).cumprod()
    return df


def overnight_strategy(data, commission_rate=0.001):
    df = data.copy()
    df["next_open"] = df["Open"].shift(-1)
    daily_return = df["next_open"] / df["Close"] * (1 - commission_rate) ** 2 - 1
    df["daily_return"] = daily_return
    df = df.dropna()
    df["cumulative_return"] = (1 + df["daily_return"]).cumprod()
    return df


def buy_and_hold_strategy(data, commission_rate=0.001):
    df = data.copy()
    df["daily_return"] = df["Close"].pct_change()
    df.loc[df.index[0], "daily_return"] = 0.0

    commission_factor = (1 - commission_rate) ** 2
    df["cumulative_return"] = (1 + df["daily_return"]).cumprod() * commission_factor

    df.loc[df.index[0], "daily_return"] = commission_factor - 1

    return df


def run_all_strategies(data, commission_rate=0.001):
    strategies = {}

    strategies["日内交易"] = intraday_strategy(data, commission_rate)
    strategies["隔夜交易"] = overnight_strategy(data, commission_rate)
    strategies["长期持有"] = buy_and_hold_strategy(data, commission_rate)

    return strategies
