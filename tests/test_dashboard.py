from app import dashboard


# build a small aligned dataset by hand for dashboard tests, no call to yahoo
# input : list of dates and dict ticker -> list of close prices
# output : dict ticker -> list of rows in the common format
def make_aligned(dates, prices):
    aligned = {}
    for ticker, closes in prices.items():
        aligned[ticker] = [
            {"date": d, "ticker": ticker, "close": c, "volume": 0}
            for d, c in zip(dates, closes)
        ]
    return aligned


# check that the dashboard view builds 3 base 100 curves, 2 kpi rows and info text
# input : nothing
# output : nothing
def test_dashboard_view_curves_kpis_and_info():
    dates = ["2026-01-02", "2026-01-06"]
    prices = {
        "^FCHI": [100.0, 110.0],  # +10.00 %
        "MC.PA": [50.0, 60.0],  # +20.00 % (gap +10.00 pts)
        "TTE.PA": [40.0, 36.0],  # -10.00 % (gap -20.00 pts)
    }
    aligned = make_aligned(dates, prices)
    fig, kpi_rows, info = dashboard.build_dashboard_view(
        aligned, nb_removed=2, error=None, period="1A"
    )
    assert [trace.name for trace in fig.data] == [
        "LVMH (MC.PA)",
        "TotalEnergies (TTE.PA)",
        "CAC 40 (^FCHI)",
    ]
    assert [trace.y[0] for trace in fig.data] == [100.0, 100.0, 100.0]
    assert len(kpi_rows) == 2
    perf_cards = kpi_rows[0].children
    gap_cards = kpi_rows[1].children
    assert [card.children[1].children for card in perf_cards] == [
        "+20.00 %",
        "-10.00 %",
        "+10.00 %",
    ]
    assert [card.children[1].children for card in gap_cards] == [
        "+10.00 pts",
        "-20.00 pts",
    ]
    assert "Du 2026-01-02 au 2026-01-06" in info
    assert "2 observations" in info
    assert "2 dates retirées" in info


# check that choosing 1M cuts the series and rebases at 100 on the new first day
# input : nothing
# output : nothing
def test_dashboard_view_period_filter():
    dates = ["2026-01-02", "2026-02-15", "2026-03-10"]
    prices = {
        "^FCHI": [100.0, 200.0, 220.0],
        "MC.PA": [50.0, 100.0, 120.0],
        "TTE.PA": [40.0, 80.0, 72.0],
    }
    aligned = make_aligned(dates, prices)
    fig, kpi_rows, info = dashboard.build_dashboard_view(
        aligned, nb_removed=0, error=None, period="1M"
    )
    assert list(fig.data[0].x) == ["2026-02-15", "2026-03-10"]
    assert list(fig.data[0].y) == [100.0, 120.0]
    perf_values = [card.children[1].children for card in kpi_rows[0].children]
    assert perf_values == ["+20.00 %", "-10.00 %", "+10.00 %"]
    assert "Du 2026-02-15 au 2026-03-10" in info


# check that an error message returns an empty chart and no kpis
# input : nothing
# output : nothing
def test_dashboard_view_error_message():
    message = "Données Yahoo indisponibles : timeout"
    fig, kpi_rows, info = dashboard.build_dashboard_view(None, 0, message, "1A")
    assert len(fig.data) == 0
    assert kpi_rows == []
    assert info == message


# check that load_data catches a yahoo failure without crashing
# input : monkeypatch
# output : nothing
def test_load_data_handles_yahoo_error(monkeypatch):
    def fake_fetch():
        raise ValueError("no data from yahoo for MC.PA")

    monkeypatch.setattr(dashboard, "fetch_all_series", fake_fetch)
    aligned, nb_removed, error = dashboard.load_data()
    assert aligned is None
    assert nb_removed == 0
    assert error.startswith("Données Yahoo indisponibles :")


# check that load_data reports when the 3 series share no common date
# input : monkeypatch
# output : nothing
def test_load_data_handles_no_common_dates(monkeypatch):
    def fake_fetch():
        return {
            "^FCHI": [{"date": "2026-01-02", "ticker": "^FCHI", "close": 100.0}],
            "MC.PA": [{"date": "2026-01-05", "ticker": "MC.PA", "close": 50.0}],
            "TTE.PA": [{"date": "2026-01-06", "ticker": "TTE.PA", "close": 40.0}],
        }

    monkeypatch.setattr(dashboard, "fetch_all_series", fake_fetch)
    aligned, nb_removed, error = dashboard.load_data()
    assert aligned is None
    assert nb_removed == 0
    assert error == "Aucune date commune entre les 3 séries"
