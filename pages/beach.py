from dash import html, dcc, register_page, callback, Input, Output
import dash_bootstrap_components as dbc
import pandas as pd

from src.prep import load_and_prepare
from src.charts import line_trend


register_page(__name__, path="/beach", name="Beach Detail")


df, cfg = load_and_prepare()

beaches = sorted(df["BEACH"].dropna().unique().tolist())
default_beach = beaches[0] if beaches else None

trend_fig = line_trend(df[df["BEACH"] == default_beach] if default_beach else df)


layout = dbc.Container([
    # Hidden store for chart context
    dcc.Store(id="beach-chart-context", data={}),
    
    # Header section
    dbc.Row([
        dbc.Col([
            html.H4("Beach Detail", className="mb-2"),
            html.P("Explore Enterococci levels and recent samples for a selected beach.", className="text-muted mb-3")
        ], md=8),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.Label("Select Beach", className="form-label fw-bold"),
                    dcc.Dropdown(
                        options=[{"label": b, "value": b} for b in beaches], 
                        value=default_beach, 
                        id="beach-select",
                        clearable=False,
                        style={"minHeight": "40px"}
                    )
                ], className="py-2")
            ])
        ], md=4)
    ], className="mb-4"),
    
    # Information section
    dbc.Row([
        dbc.Col([
            dbc.Alert([
                html.H6("About This Chart", className="alert-heading"),
                html.P("Time series shows raw sample REPORT_VALUE for the selected beach.", className="mb-1"),
                html.P("Exceedance definitions: single-sample > 70 CFU/100mL; geometric mean > 35 CFU/100mL.", className="mb-0")
            ], color="info", className="mb-3")
        ], md=12)
    ]),
    
    # Main chart section
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader([
                    html.H5("Beach Time Series", className="mb-0")
                ]),
                dbc.CardBody([
                    dcc.Graph(id="beach-trend", figure=trend_fig, style={"height": "500px"})
                ])
            ])
        ], md=12)
    ])
], fluid=True)


@callback(
    Output("beach-trend", "figure"),
    Output("global-chart-context", "data", allow_duplicate=True),
    Input("beach-select", "value"),
    prevent_initial_call=True
)
def update_beach_trend(selected_beach: str):
    d = df if not selected_beach else df[df["BEACH"] == selected_beach]
    fig = line_trend(d)
    
    # Update global chart context for AI chat
    beach_name = selected_beach or "All Beaches"
    sample_count = len(d)
    exceedance_rate = (d['SINGLE_EXCEED'].sum() / sample_count * 100) if sample_count > 0 else 0
    
    chart_context = {
        "page": "Beach Detail",
        "chart_type": "Time series line chart",
        "title": f"Enterococci Levels - {beach_name}",
        "data_summary": f"Time series for {beach_name} with {sample_count:,} samples. Exceedance rate: {exceedance_rate:.1f}%",
        "filters": f"Beach: {beach_name}",
        "selected_beach": beach_name
    }
    
    return fig, chart_context


