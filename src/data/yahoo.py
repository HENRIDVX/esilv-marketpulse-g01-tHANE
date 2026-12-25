import yfinance as yf

# index of reference and the 2 stocks of the project, yahoo ticker -> name
UNIVERSE = {"^FCHI": "CAC 40", "MC.PA": "LVMH", "TTE.PA": "TotalEnergies"}
INDEX_TICKER = "^FCHI"  # ticker of the index
PRICE_COLUMNS = ["Open", "High", "Low", "Close", "Volume"]  # columns kept from yahoo


# download one serie from yahoo and put it in the common format
# input : yahoo ticker, period and interval of the history
# output : list of rows with date, ticker, open, high, low, close and volume
# a day with a missing value is dropped, then treated like a missing date
def fetch_yahoo_rows(ticker, period="1y", interval="1d"):
    stock = yf.Ticker(ticker)  # yahoo object of the ticker
    history = stock.history(period=period, interval=interval, auto_adjust=False)
    history = history.dropna(subset=PRICE_COLUMNS)  # drop days with a gap
    # stop with a clear message if yahoo sent nothing
    if history.empty:
        raise ValueError(f"no data from yahoo for {ticker}")
    rows = []  # rows in the common format
    # convert each day of the table
    for day, line in history.iterrows():
        row = {"date": day.strftime("%Y-%m-%d"), "ticker": ticker}  # date as text
        row["open"] = float(line["Open"])
        row["high"] = float(line["High"])
        row["low"] = float(line["Low"])
        row["close"] = float(line["Close"])  # close not adjusted for dividends
        row["volume"] = int(line["Volume"])
        rows.append(row)
    return rows


# download the 3 series of the project
# input : nothing, the tickers come from the universe dict
# output : dict ticker -> list of rows
def fetch_all_series():
    return {ticker: fetch_yahoo_rows(ticker) for ticker in UNIVERSE}
