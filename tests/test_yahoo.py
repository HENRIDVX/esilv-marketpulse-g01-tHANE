import pandas as pd
import pytest

from data import yahoo


# fake yahoo object that gives back a table written by hand
# input : the table that history has to return
# output : object with a history method, like yf.Ticker
# so the tests never call the network
class FakeTicker:
    def __init__(self, table):
        self.table = table  # table sent back by history

    # same param as the real history of yfinance, they are not used here
    # input : period, interval and auto_adjust
    # output : the table of the fake ticker
    def history(self, period, interval, auto_adjust):
        return self.table


# small yahoo table built by hand
# input : list of dates, list of close prices
# output : dataframe with the same columns as yahoo
def make_table(dates, closes):
    index = pd.to_datetime(dates)  # yahoo puts the dates in the index
    volumes = [1000] * len(closes)  # same volume every day
    cols = {name: closes for name in ["Open", "High", "Low", "Close"]}  # same price
    cols["Volume"] = volumes
    return pd.DataFrame(cols, index=index)


# the yahoo table is put in the common format of the project
# input : monkeypatch of pytest to replace yf.Ticker
# output : nothing, the test fails if an assert is false
def test_rows_common_format(monkeypatch):
    table = make_table(["2026-01-02", "2026-01-05"], [100.5, 101.0])
    monkeypatch.setattr(yahoo.yf, "Ticker", lambda ticker: FakeTicker(table))
    rows = yahoo.fetch_yahoo_rows("MC.PA")
    assert len(rows) == 2
    keys = ["close", "date", "high", "low", "open", "ticker", "volume"]  # common format
    assert sorted(rows[0]) == keys
    assert rows[0]["date"] == "2026-01-02"  # date kept as text
    assert rows[0]["ticker"] == "MC.PA"
    assert rows[1]["close"] == 101.0
    assert isinstance(rows[0]["volume"], int)


# a day with a missing price is removed
# input : monkeypatch
# output : nothing
# the 5 january has no close so only 2 days stay
def test_day_with_gap_dropped(monkeypatch):
    dates = ["2026-01-02", "2026-01-05", "2026-01-06"]
    table = make_table(dates, [100.0, float("nan"), 102.0])
    monkeypatch.setattr(yahoo.yf, "Ticker", lambda ticker: FakeTicker(table))
    rows = yahoo.fetch_yahoo_rows("TTE.PA")
    assert [r["date"] for r in rows] == ["2026-01-02", "2026-01-06"]


# yahoo sends an empty table, the fct must stop with a clear error
# input : monkeypatch
# output : nothing
def test_empty_table_raises(monkeypatch):
    table = make_table([], [])
    monkeypatch.setattr(yahoo.yf, "Ticker", lambda ticker: FakeTicker(table))
    with pytest.raises(ValueError):
        yahoo.fetch_yahoo_rows("^FCHI")


# yahoo must be asked for the close not adjusted for dividends
def test_close_not_adjusted(monkeypatch):
    calls = []  # auto_adjust value received by the fake history

    class SpyTicker(FakeTicker):
        def history(self, period, interval, auto_adjust):
            calls.append(auto_adjust)
            return self.table

    table = make_table(["2026-01-02"], [100.0])
    monkeypatch.setattr(yahoo.yf, "Ticker", lambda ticker: SpyTicker(table))
    yahoo.fetch_yahoo_rows("MC.PA")
    assert calls == [False]


# input : monkeypatch
# output : nothing
def test_fetch_all_series_tickers(monkeypatch):
    def fake_rows(ticker):
        return [{"date": "2026-01-02", "ticker": ticker, "close": 1.0}]

    monkeypatch.setattr(yahoo, "fetch_yahoo_rows", fake_rows)
    series = yahoo.fetch_all_series()
    assert sorted(series) == ["MC.PA", "TTE.PA", "^FCHI"]
    assert series["^FCHI"][0]["ticker"] == "^FCHI"
