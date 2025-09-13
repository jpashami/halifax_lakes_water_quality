from dash import html, dcc, register_page, callback, Input, Output
import dash_bootstrap_components as dbc

from src.prep import load_and_prepare
from src.charts import (
    bar_exceedance_rate,
    bar_closure_counts,
    percent_exceed_by_beach,
    count_days_by_beach,
)


register_page(__name__, path="/compliance", name="Compliance")


df, cfg = load_and_prepare()
years = sorted(df["YEAR"].dropna().unique().tolist())
default_year = years[-1] if years else None


layout = dbc.Container([
    # Hidden store for chart context
    dcc.Store(id="compliance-chart-context", data={}),
    
    # Header section with filter
    dbc.Row([
        dbc.Col([
            html.H4("Compliance Analysis", className="mb-2"),
            html.P("Assess exceedance rates against regulatory thresholds. Use the year filter to focus on a specific year.", className="text-muted mb-3")
        ], md=8),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.Label("Select Year", className="form-label fw-bold"),
                    dcc.Dropdown(
                        options=[{"label": str(y), "value": int(y)} for y in years], 
                        value=default_year, 
                        id="year-filter",
                        clearable=True,
                        placeholder="All Years",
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
                html.H6("Compliance Metrics", className="alert-heading"),
                html.P("• % Single-sample Exceedances = (samples > 70 CFU/100mL) / (all samples) × 100", className="mb-1"),
                html.P("• % Geometric-Mean Exceedances = (GM > 35 CFU/100mL) / (all samples) × 100", className="mb-1"),
                html.P("• Days = unique dates meeting the condition (exceedance or closure)", className="mb-0")
            ], color="info", className="mb-3")
        ], md=12)
    ]),
    # Charts section
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader([
                    html.H5("Single-Sample Exceedance Rates", className="mb-0")
                ]),
                dbc.CardBody([
                    dcc.Graph(id="fig-single", style={"height": "400px"})
                ])
            ])
        ], md=12)
    ], className="mb-3"),
    
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader([
                    html.H5("Geometric-Mean Exceedance Rates", className="mb-0")
                ]),
                dbc.CardBody([
                    dcc.Graph(id="fig-gm", style={"height": "400px"})
                ])
            ])
        ], md=12)
    ], className="mb-3"),
    
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader([
                    html.H5("Days with Single-Sample Exceedances", className="mb-0")
                ]),
                dbc.CardBody([
                    dcc.Graph(id="fig-days-exceed", style={"height": "350px"})
                ])
            ])
        ], md=6),
        dbc.Col([
            dbc.Card([
                dbc.CardHeader([
                    html.H5("Days with Closures", className="mb-0")
                ]),
                dbc.CardBody([
                    dcc.Graph(id="fig-days-closure", style={"height": "350px"})
                ])
            ])
        ], md=6)
    ])
], fluid=True)


@callback(
    Output("fig-single", "figure"),
    Output("fig-gm", "figure"),
    Output("fig-days-exceed", "figure"),
    Output("fig-days-closure", "figure"),
    Output("global-chart-context", "data", allow_duplicate=True),
    Input("year-filter", "value"),
    prevent_initial_call=True
)
def update_compliance(selected_year: int):
    d = df if selected_year is None else df[df["YEAR"] == selected_year]
    fig_single_local = percent_exceed_by_beach(d, "SINGLE_EXCEED")
    fig_gm_local = percent_exceed_by_beach(d, "GM_EXCEED")
    fig_days_exceed = count_days_by_beach(d, "SINGLE_EXCEED")
    fig_days_closure = count_days_by_beach(d, "CLOSED")
    
    # Update global chart context for AI chat
    year_text = f"Year {selected_year}" if selected_year else "All Years"
    sample_count = len(d)
    single_exceed_rate = (d['SINGLE_EXCEED'].sum() / sample_count * 100) if sample_count > 0 else 0
    gm_exceed_rate = (d['GM_EXCEED'].sum() / sample_count * 100) if sample_count > 0 else 0
    
    chart_context = {
        "page": "Compliance",
        "chart_type": "Multiple bar charts (exceedance rates and day counts)",
        "title": f"Compliance Analysis - {year_text}",
        "data_summary": f"Compliance data for {year_text} with {sample_count:,} samples. Single sample exceedance: {single_exceed_rate:.1f}%, GM exceedance: {gm_exceed_rate:.1f}%",
        "filters": f"Year: {year_text}",
        "selected_year": selected_year,
        "charts": [
            "Single sample exceedance rates by beach",
            "Geometric mean exceedance rates by beach", 
            "Days with single sample exceedance by beach",
            "Days with closures by beach"
        ]
    }
    
    return fig_single_local, fig_gm_local, fig_days_exceed, fig_days_closure, chart_context


