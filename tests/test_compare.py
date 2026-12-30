import pytest

import analytics.compare as ac


# build a small serie by hand for the tests, no call to yahoo
# input : ticker, list of dates, list of close prices
# output : list of rows in the common format
def make_serie(ticker, dates, closes):
    rows = []  # rows of the serie
    # one row for each date
    for d, c in zip(dates, closes):
        rows.append({"date": d, "ticker": ticker, "close": c, "volume": 0})
    return rows


# the 3 series have the same dates, nothing is removed
# input : nothing
# output : nothing, the test fails if an assert is false
def test_three_series_same_dates():
    dates = ["2026-01-02", "2026-01-05", "2026-01-06"]
    series = {t: make_serie(t, dates, [1, 2, 3]) for t in ["IDX", "A", "B"]}
    aligned, nb_removed = ac.align_series(series)
    assert sorted(aligned) == ["A", "B", "IDX"]
    assert nb_removed == 0
    assert [r["date"] for r in aligned["A"]] == dates


# dates not in the same order and not all the same in each serie
# input : nothing
# output : nothing
# only the common dates are kept, sorted
def test_dates_not_aligned():
    idx = make_serie("IDX", ["2026-01-06", "2026-01-02", "2026-01-05"], [3, 1, 2])
    a = make_serie("A", ["2026-01-02", "2026-01-06", "2026-01-07"], [10, 30, 40])
    b = make_serie("B", ["2026-01-05", "2026-01-02", "2026-01-06"], [5, 4, 6])
    aligned, nb_removed = ac.align_series({"IDX": idx, "A": a, "B": b})
    common = ["2026-01-02", "2026-01-06"]  # dates in the 3 series
    assert [r["date"] for r in aligned["IDX"]] == common
    assert [r["close"] for r in aligned["A"]] == [10, 30]
    assert nb_removed == 2


# a date missing in one serie is removed from the 2 others
# input : nothing
# output : nothing
def test_missing_date_removed():
    dates = ["2026-01-02", "2026-01-05", "2026-01-06"]
    idx = make_serie("IDX", dates, [100, 101, 102])
    a = make_serie("A", ["2026-01-02", "2026-01-06"], [50, 52])  # 5 january missing
    b = make_serie("B", dates, [20, 21, 22])
    aligned, nb_removed = ac.align_series({"IDX": idx, "A": a, "B": b})
    assert [r["date"] for r in aligned["B"]] == ["2026-01-02", "2026-01-06"]
    assert nb_removed == 1


# the base 100 starts at 100 and follows the price
# input : nothing
# output : nothing
def test_base_100():
    serie = make_serie("A", ["2026-01-02", "2026-01-05", "2026-01-06"], [50, 55, 40])
    base_100 = ac.compute_base_100(serie)
    assert base_100[0]["value"] == 100
    assert [round(p["value"], 6) for p in base_100] == [100, 110, 80]


# returns and gaps checked against values computed by hand
# input : nothing
# output : nothing
# a : 50 to 60 is +20 %, index : 100 to 110 is +10 %, so the gap is +10 points
def test_returns_and_gap():
    a = make_serie("A", ["2026-01-02", "2026-01-06"], [50, 60])
    idx = make_serie("IDX", ["2026-01-02", "2026-01-06"], [100, 110])
    return_a = ac.compute_period_return(a)
    return_idx = ac.compute_period_return(idx)
    assert return_a == pytest.approx(20)
    assert return_idx == pytest.approx(10)
    assert ac.compute_relative_perf(return_a, return_idx) == pytest.approx(10)


# full calculation chain on a stock with a missing first day
# A has no price on 2 january, so the 3 series must all start on 5 january
# without the alignment, the index would start at 100 instead of 105 and the gap would be +10 points instead of about +15.24 points
def test_gap_uses_same_start_day():
    dates = ["2026-01-02", "2026-01-05", "2026-01-06"]
    idx = make_serie("IDX", dates, [100, 105, 110])
    a = make_serie("A", ["2026-01-05", "2026-01-06"], [50, 60])
    b = make_serie("B", dates, [40, 44, 48])
    aligned, nb_removed = ac.align_series({"IDX": idx, "A": a, "B": b})
    cut = {t: ac.filter_period(rows, "1A") for t, rows in aligned.items()}
    return_idx = ac.compute_period_return(cut["IDX"])
    return_a = ac.compute_period_return(cut["A"])
    gap_a = ac.compute_relative_perf(return_a, return_idx)
    assert nb_removed == 1
    assert cut["IDX"][0]["date"] == "2026-01-05"  # same start day for all
    assert return_idx == pytest.approx(100 / 21)
    assert gap_a == pytest.approx(320 / 21)
