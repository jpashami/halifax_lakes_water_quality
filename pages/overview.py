"""
Overview page for Halifax Lakes Water Quality Dashboard.

Displays key performance indicators and summary charts.
"""

from dash import html, dcc, register_page, callback, Input, Output
import dash_bootstrap_components as dbc

from src.prep import load_and_prepare
from src.charts import weekly_all_lakes_median, line_trend


register_page(__name__, path="/", name="Overview")


df, cfg = load_and_prepare()

# Calculate KPIs
total_samples = len(df)
total_exceedances = df['SINGLE_EXCEED'].sum()
exceedance_rate = (total_exceedances / total_samples) * 100 if total_samples > 0 else 0
total_closures = df['CLOSED'].sum()
closure_rate = (total_closures / total_samples) * 100 if total_samples > 0 else 0
safe_days = df['SAFE_DAY'].sum()
safe_rate = (safe_days / total_samples) * 100 if total_samples > 0 else 0

# Get unique beaches and years
beaches = sorted(df['BEACH'].dropna().unique().tolist())
years = sorted(df['YEAR'].dropna().unique().tolist())

# Create charts
weekly_median_fig = weekly_all_lakes_median(df, threshold=70.0)
trend_fig = line_trend(df)

# Top 5 beaches by exceedance rate
beach_exceedance = (
    df.groupby('BEACH')['SINGLE_EXCEED']
    .agg(rate=lambda s: (s.sum() / len(s)) * 100, count='count')
    .reset_index()
    .sort_values('rate', ascending=False)
    .head(5)
)

# Top 5 beaches by safety rate
beach_safety = (
    df.groupby('BEACH')['SAFE_DAY']
    .agg(rate=lambda s: (s.sum() / len(s)) * 100, count='count')
    .reset_index()
    .sort_values('rate', ascending=False)
    .head(5)
)


layout = dbc.Container([
    # Hidden store for chart context
    dcc.Store(id="overview-chart-context", data={}),
    
    # Header section
    dbc.Row([
        dbc.Col([
            html.H4("Water Quality Overview", className="mb-2"),
            html.P("Key performance indicators and trends for Halifax Lakes Water Quality monitoring.", className="text-muted mb-3")
        ], md=12)
    ], className="mb-4"),
    
    # Information section
    dbc.Row([
        dbc.Col([
            dbc.Alert([
                html.H6("About This Dashboard", className="alert-heading"),
                html.P("• KPI tiles show overall dataset statistics and compliance rates", className="mb-1"),
                html.P("• Weekly median chart shows city-wide water quality trends", className="mb-1"),
                html.P("• Individual beach trends show patterns by location", className="mb-1"),
                html.P("• Top 5 lists highlight best and worst performing beaches", className="mb-0")
            ], color="info", className="mb-3")
        ], md=12)
    ]),
    
    # KPI Cards
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4(f"{total_samples:,}", className="text-primary mb-0"),
                    html.P("Total Samples", className="text-muted mb-0")
                ])
            ], className="text-center")
        ], md=3),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4(f"{exceedance_rate:.1f}%", className="text-warning mb-0"),
                    html.P("Single Sample Exceedances", className="text-muted mb-0")
                ])
            ], className="text-center")
        ], md=3),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4(f"{total_closures:,}", className="text-danger mb-0"),
                    html.P("Total Closures", className="text-muted mb-0")
                ])
            ], className="text-center")
        ], md=3),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4(f"{safe_rate:.1f}%", className="text-success mb-0"),
                    html.P("Safe Swimming Days", className="text-muted mb-0")
                ])
            ], className="text-center")
        ], md=3)
    ], className="mb-4"),
    
    # Charts Row
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("Weekly Median Enterococci Levels - All Lakes"),
                    dcc.Graph(figure=weekly_median_fig)
                ])
            ])
        ], md=8),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("Individual Beach Trends"),
                    dcc.Graph(figure=trend_fig)
                ])
            ])
        ], md=4)
    ], className="mb-4"),
    
    # Top 5 Lists
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader([
                    html.H5("Top 5 Riskiest Beaches (by exceedance rate)", className="mb-0")
                ]),
                dbc.CardBody([
                    html.Div([
                        html.Div([
                            html.Span(f"{i+1}. ", className="fw-bold"),
                            html.Span(row['BEACH']),
                            html.Span(f" ({row['rate']:.1f}%)", className="text-muted ms-2")
                        ], className="mb-1")
                        for i, (_, row) in enumerate(beach_exceedance.iterrows())
                    ])
                ])
            ])
        ], md=6),
        dbc.Col([
            dbc.Card([
                dbc.CardHeader([
                    html.H5("Top 5 Safest Beaches (by safety rate)", className="mb-0")
                ]),
                dbc.CardBody([
                    html.Div([
                        html.Div([
                            html.Span(f"{i+1}. ", className="fw-bold"),
                            html.Span(row['BEACH']),
                            html.Span(f" ({row['rate']:.1f}%)", className="text-muted ms-2")
                        ], className="mb-1")
                        for i, (_, row) in enumerate(beach_safety.iterrows())
                    ])
                ])
            ])
        ], md=6)
    ])
], fluid=True)


# Chart context is now handled centrally in src/callbacks.py
