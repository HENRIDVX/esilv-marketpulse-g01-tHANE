import plotly.graph_objects as go
from dash import Dash, Input, Output, dcc, html
from yfinance.exceptions import YFException

import analytics.compare as ac
from data.yahoo import INDEX_TICKER, UNIVERSE, fetch_all_series

# choices of the period selector, same keys as in the analytics
PERIODS = ["1M", "3M", "6M", "1A"]
SOURCE_TEXT = "Source : Yahoo Finance, données journalières, clôture non ajustée"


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


# small box with a title and a value for the kpi row
# input : title and value as text
# output : html div of the box
def kpi_box(title, value):
    style = {"border": "1px solid #ccc", "padding": "8px", "flex": "1"}  # box look
    return html.Div([html.H4(title), html.P(value)], style=style)


ALIGNED, NB_REMOVED, ERROR = load_data()  # data loaded once at start
INDEX_NAME = UNIVERSE[INDEX_TICKER]  # name of the index

app = Dash(__name__)  # dash application
title = html.H1(f"MarketPulse : LVMH et TotalEnergies face au {INDEX_NAME}")
assets = html.P(" | ".join(f"{name} ({t})" for t, name in UNIVERSE.items()))
source = html.P(SOURCE_TEXT)
options = [{"label": p, "value": p} for p in PERIODS]  # choices of the selector
selector = dcc.RadioItems(id="period", options=options, value="1A", inline=True)
kpis = html.Div(id="kpis", style={"display": "flex", "gap": "8px"})
graph = dcc.Graph(id="chart")
info = html.P(id="info")
app.layout = html.Div([title, assets, source, selector, kpis, graph, info])
chart_out = Output("chart", "figure")  # figure of the graph
outs = [chart_out, Output("kpis", "children"), Output("info", "children")]


# rebuild the chart and the kpi when the period changes
# input : period chosen in the selector
# output : figure, list of kpi boxes, text with dates and nb of observations
@app.callback(outs, Input("period", "value"))
def update_dashboard(period):
    # nothing to compute if the data could not be loaded
    if ERROR:
        return go.Figure(), [], ERROR
    cut = {t: ac.filter_period(rows, period) for t, rows in ALIGNED.items()}
    fig = go.Figure()  # empty chart
    returns = {}  # perf of each serie in %
    # one curve and one perf for each serie
    for ticker, rows in cut.items():
        base_100 = ac.compute_base_100(rows)  # serie starting at 100
        dates = [p["date"] for p in base_100]
        values = [p["value"] for p in base_100]
        curve = go.Scatter(x=dates, y=values, mode="lines", name=UNIVERSE[ticker])
        fig.add_trace(curve)
        returns[ticker] = ac.compute_period_return(rows)
    fig.update_layout(title="Performance comparée en base 100")
    fig.update_layout(xaxis_title="Date", yaxis_title="Base 100")
    boxes = []  # kpi boxes
    # perf box for each serie
    for ticker in cut:
        boxes.append(kpi_box(f"Perf {UNIVERSE[ticker]}", f"{returns[ticker]:+.2f} %"))
    # gap box for the 2 stocks against the index
    for ticker in [t for t in cut if t != INDEX_TICKER]:
        gap = ac.compute_relative_perf(returns[ticker], returns[INDEX_TICKER])
        label = f"Écart {UNIVERSE[ticker]} vs {INDEX_NAME}"  # title of the box
        boxes.append(kpi_box(label, f"{gap:+.2f} pts"))
    rows = cut[INDEX_TICKER]  # same dates for the 3 series
    text = f"Du {rows[0]['date']} au {rows[-1]['date']}, {len(rows)} observations"
    text = text + f", {NB_REMOVED} dates retirées sur l'année (absentes d'une série)"
    return fig, boxes, text


# start the local server only when the file is launched
if __name__ == "__main__":
    app.run(debug=False)
