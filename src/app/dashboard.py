import plotly.graph_objects as go
from dash import Dash, Input, Output, dcc, html
from yfinance.exceptions import YFException

import analytics.compare as ac
from data.yahoo import INDEX_TICKER, UNIVERSE, fetch_all_series

# choices of the period selector, same keys as in the analytics
PERIODS = ["1M", "3M", "6M", "1A"]
STOCK_TICKERS = ["MC.PA", "TTE.PA"]  # display order matching the scope sketch
SOURCE_TEXT = "Source : Yahoo Finance, données journalières, clôture non ajustée"
ASSETS_TEXT = (
    "Actifs : LVMH (MC.PA) | TotalEnergies (TTE.PA) | "
    "CAC 40 (^FCHI, indice) — Euronext Paris, EUR"
)

_DATA_CACHE = None  # loaded once on first use so imports stay offline


# download and align the 3 series once when the app starts
# input : nothing
# output : aligned series, nb of removed dates, error message or none
# yahoo can be down, so the error is kept to be shown on the page
def load_data():
    # catch download problems (network, yahoo, empty serie) so the page still shows
    try:
        series = fetch_all_series()  # 3 raw series
    except (ValueError, OSError, YFException) as error:
        return None, 0, f"Données Yahoo indisponibles : {error}"
    aligned, nb_removed = ac.align_series(series)  # same dates for the 3 series
    # no common date means there is nothing to compare
    if len(aligned[INDEX_TICKER]) == 0:
        return None, 0, "Aucune date commune entre les 3 séries"
    return aligned, nb_removed, None


# return the cached dataset, fetching it on the first call
# input : nothing
# output : aligned series, nb of removed dates, error message or none
def get_data():
    global _DATA_CACHE
    if _DATA_CACHE is None:
        _DATA_CACHE = load_data()
    return _DATA_CACHE


# small box with a title and a value for the kpi rows
# input : title and value as text
# output : html div of the box
def kpi_box(title, value):
    style = {
        "border": "1px solid #ccc",
        "borderRadius": "6px",
        "padding": "10px",
        "flex": "1",
        "backgroundColor": "#f9f9f9",
    }
    title_el = html.H4(title, style={"margin": "0 0 6px 0"})
    value_el = html.P(
        value, style={"margin": 0, "fontSize": "1.2rem", "fontWeight": "bold"}
    )
    return html.Div([title_el, value_el], style=style)


# build the two rows of kpi cards matching the scope sketch
# input : dict ticker -> cumulative return in %
# output : list of two html row divs
def build_kpi_rows(returns):
    order = [*STOCK_TICKERS, INDEX_TICKER]
    perf_boxes = [kpi_box(f"Perf {UNIVERSE[t]}", f"{returns[t]:+.2f} %") for t in order]
    index_name = UNIVERSE[INDEX_TICKER]
    gap_boxes = [
        kpi_box(
            f"Écart {UNIVERSE[t]} vs {index_name}",
            f"{ac.compute_relative_perf(returns[t], returns[INDEX_TICKER]):+.2f} pts",
        )
        for t in STOCK_TICKERS
    ]
    perf_row = html.Div(
        perf_boxes, style={"display": "flex", "gap": "8px", "marginBottom": "8px"}
    )
    gap_row = html.Div(gap_boxes, style={"display": "flex", "gap": "8px"})
    return [perf_row, gap_row]


# build the base 100 plotly chart with the 3 series
# input : dict ticker -> filtered aligned rows
# output : plotly figure
def build_figure(cut):
    fig = go.Figure()
    for ticker in [*STOCK_TICKERS, INDEX_TICKER]:
        base_100 = ac.compute_base_100(cut[ticker])
        dates = [p["date"] for p in base_100]
        values = [p["value"] for p in base_100]
        name = f"{UNIVERSE[ticker]} ({ticker})"
        fig.add_trace(go.Scatter(x=dates, y=values, mode="lines", name=name))
    fig.add_hline(y=100, line_dash="dash", line_color="#888")
    fig.update_layout(
        title="Performance comparée en base 100",
        xaxis_title="Date",
        yaxis_title="Base 100",
        hovermode="x unified",
    )
    return fig


# compute the chart, kpi rows and footer text for a given period
# input : aligned series, nb of removed dates, error text or none, period key
# output : figure, list of kpi row divs, info text
def build_dashboard_view(aligned, nb_removed, error, period):
    # nothing to compute if the data could not be loaded
    if error:
        return go.Figure(), [], error
    cut = {t: ac.filter_period(rows, period) for t, rows in aligned.items()}
    if not cut[INDEX_TICKER]:
        return (
            go.Figure(),
            [],
            "Aucune observation disponible sur la période sélectionnée",
        )
    returns = {t: ac.compute_period_return(rows) for t, rows in cut.items()}
    fig = build_figure(cut)
    kpi_rows = build_kpi_rows(returns)
    rows = cut[INDEX_TICKER]  # same dates for the 3 series
    text = (
        f"Du {rows[0]['date']} au {rows[-1]['date']} | {len(rows)} observations | "
        f"{nb_removed} dates retirées sur l'année (absentes d'une série)"
    )
    return fig, kpi_rows, text


app = Dash(__name__)  # dash application
title = html.H1("MarketPulse - LVMH et TotalEnergies vs CAC 40")
assets = html.P(ASSETS_TEXT)
source = html.P(SOURCE_TEXT)
options = [{"label": p, "value": p} for p in PERIODS]  # choices of the selector
selector = dcc.RadioItems(id="period", options=options, value="1A", inline=True)
selector_row = html.Div(
    [
        html.Span("Période : ", style={"fontWeight": "bold", "marginRight": "8px"}),
        selector,
    ],
    style={"display": "flex", "alignItems": "center", "margin": "12px 0"},
)
kpis = html.Div(id="kpis", style={"margin": "12px 0"})
graph = dcc.Graph(id="chart")
info = html.P(id="info")
container_style = {
    "maxWidth": "1000px",
    "margin": "0 auto",
    "padding": "16px",
    "fontFamily": "sans-serif",
}
app.layout = html.Div(
    [title, assets, source, selector_row, kpis, graph, info], style=container_style
)
outs = [
    Output("chart", "figure"),
    Output("kpis", "children"),
    Output("info", "children"),
]


# rebuild the chart and the kpi when the period changes
# input : period chosen in the selector
# output : figure, list of kpi row divs, text with dates and nb of observations
@app.callback(outs, Input("period", "value"))
def update_dashboard(period):
    aligned, nb_removed, error = get_data()
    return build_dashboard_view(aligned, nb_removed, error, period)


# start the local server only when the file is launched
if __name__ == "__main__":
    get_data()
    app.run(debug=False)
