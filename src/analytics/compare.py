from datetime import date, timedelta

# nb of calendar days kept for each choice of the period selector
PERIOD_DAYS = {"1M": 30, "3M": 91, "6M": 182, "1A": 365}


# index the rows of one serie by their date
# input : list of rows of one serie
# output : dict date -> row
def index_by_date(rows):
    return {row["date"]: row for row in rows}


# keep only the dates that exist in every serie
# input : dict ticker -> list of rows
# output : dict ticker -> aligned rows, and nb of removed dates
# a date missing in only one serie is removed from all of them
def align_series(series):
    indexed = {t: index_by_date(rows) for t, rows in series.items()}  # rows by date
    date_sets = [set(by_date) for by_date in indexed.values()]  # dates of each serie
    common_dates = sorted(set.intersection(*date_sets))  # dates in every serie
    nb_removed = len(set.union(*date_sets)) - len(common_dates)  # dates dropped
    aligned = {t: [by_date[d] for d in common_dates] for t, by_date in indexed.items()}
    return aligned, nb_removed


# cut a serie to the period chosen in the dashboard
# input : list of rows sorted by date, period key (1M, 3M, 6M or 1A)
# output : list of rows inside the period
def filter_period(rows, period):
    last_date = date.fromisoformat(rows[-1]["date"])  # last day of the serie
    start_date = last_date - timedelta(days=PERIOD_DAYS[period])  # first day kept
    return [row for row in rows if date.fromisoformat(row["date"]) >= start_date]


# cumulative performance of a serie over its whole period
# input : list of rows sorted by date
# output : performance in %
def compute_period_return(rows):
    first_close = rows[0]["close"]  # price of the first day
    last_close = rows[-1]["close"]  # price of the last day
    return (last_close / first_close - 1) * 100


# rescale a serie so that it starts at 100
# input : list of rows sorted by date
# output : list of dicts with date, ticker and value
# needed to put the cac 40 points and the stock prices on the same chart
def compute_base_100(rows):
    first = rows[0]["close"]  # reference price
    base_100 = []  # rescaled serie
    # rescale the price of each day
    for r in rows:
        value = r["close"] / first * 100  # rescaled price
        base_100.append({"date": r["date"], "ticker": r["ticker"], "value": value})
    return base_100


# gap between a stock and the index
# input : performance of the stock in %, performance of the index in %
# output : gap in percentage points, positive if the stock did better
def compute_relative_perf(stock_return, index_return):
    return stock_return - index_return
