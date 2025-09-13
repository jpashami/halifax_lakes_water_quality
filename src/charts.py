from typing import List

import pandas as pd
import plotly.express as px


def line_trend(df: pd.DataFrame, y_col: str = "REPORT_VALUE_NUM", color: str = "BEACH"):
    """Time series line chart for selected metric.

    Args:
        df: Dataframe with DATE and metric columns.
        y_col: Metric to plot on Y.
        color: Series to color by (e.g., BEACH).

    Returns:
        plotly.graph_objs.Figure: Line chart.
    """
    d = df.dropna(subset=["DATE"]).sort_values("DATE")
    fig = px.line(d, x="DATE", y=y_col, color=color, markers=True)
    fig.update_layout(margin=dict(l=0, r=0, t=10, b=0))
    return fig


def bar_exceedance_rate(df: pd.DataFrame, group_cols: List[str], flag_col: str = "SINGLE_EXCEED"):
    """Bar chart of exceedance rates by groups.

    Args:
        df: Input data.
        group_cols: Columns to group by (e.g., ["BEACH", "YEAR"]).
        flag_col: Boolean flag column for exceedance.

    Returns:
        plotly.graph_objs.Figure: Bar chart.
    """
    g = (
        df.groupby(group_cols)[flag_col]
        .agg(rate=lambda s: (s.fillna(False).sum() / max(len(s), 1)) * 100,
             n="count")
        .reset_index()
    )
    fig = px.bar(g, x=group_cols[0], y="rate", color=group_cols[1] if len(group_cols) > 1 else None,
                 hover_data=["n"], labels={"rate": "% Exceed"})
    fig.update_layout(margin=dict(l=0, r=0, t=10, b=0))
    return fig


def weekly_all_lakes_median(df: pd.DataFrame, threshold: float = 70.0):
    """Aggregated weekly median Enterococci across all beaches.

    Args:
        df: Input dataframe with DATE and REPORT_VALUE.
        threshold: Threshold to draw as a reference line.

    Returns:
        plotly.graph_objs.Figure: Single-line weekly median plot.
    """
    if df.empty:
        return px.line()

    d = (
        df.dropna(subset=["DATE"]).copy()
    )
    d["WEEK_START"] = d["DATE"].dt.to_period("W-SUN").apply(lambda r: r.start_time)
    g = (
        d.groupby("WEEK_START")["REPORT_VALUE_NUM"].median().reset_index()
        .sort_values("WEEK_START")
    )
    fig = px.line(g, x="WEEK_START", y="REPORT_VALUE_NUM", markers=True)
    fig.update_traces(name="Weekly median", showlegend=False)
    if threshold is not None:
        fig.add_hline(y=threshold, line_dash="dash", line_color="#C62828", annotation_text="70 CFU/100mL")
    fig.update_layout(margin=dict(l=0, r=0, t=10, b=0))
    return fig



def bar_closure_counts(df: pd.DataFrame, group_cols: List[str]):
    """Bar chart of closure-flag counts (CLOSED==True) by group.

    Args:
        df: Input data with a boolean CLOSED column.
        group_cols: Columns to group by, e.g., ["BEACH", "YEAR"].

    Returns:
        plotly.graph_objs.Figure: Bar chart of closure counts.
    """
    if "CLOSED" not in df.columns:
        return px.bar()

    g = (
        df.groupby(group_cols)["CLOSED"].agg(closures=lambda s: int(s.fillna(False).sum()), n="count").reset_index()
    )
    fig = px.bar(
        g,
        x=group_cols[0],
        y="closures",
        color=group_cols[1] if len(group_cols) > 1 else None,
        hover_data=["n"],
        labels={"closures": "Closure flag count"},
    )
    fig.update_layout(margin=dict(l=0, r=0, t=10, b=0))
    return fig


def percent_exceed_by_beach(df: pd.DataFrame, flag_col: str) -> "px.bar":
    """Percent exceedance by beach (single selected year assumed in df).

    Args:
        df: Filtered dataframe for a single YEAR.
        flag_col: Column name of the boolean exceedance flag.

    Returns:
        plotly.graph_objs.Figure
    """
    g = (
        df.groupby(["BEACH"])[flag_col]
        .agg(rate=lambda s: (s.fillna(False).sum() / max(len(s), 1)) * 100, n="count")
        .reset_index()
        .sort_values("rate", ascending=False)
    )
    fig = px.bar(g, x="BEACH", y="rate", hover_data=["n"], labels={"rate": "% Exceed"})
    fig.update_layout(margin=dict(l=0, r=0, t=10, b=100))
    return fig


def count_days_by_beach(df: pd.DataFrame, day_flag_col: str) -> "px.bar":
    """Count unique dates with a given flag by beach (interpreted as days).

    Args:
        df: Filtered dataframe for a single YEAR.
        day_flag_col: Boolean column to count by unique DATE (e.g., 'SINGLE_EXCEED' or 'CLOSED').

    Returns:
        plotly.graph_objs.Figure
    """
    if df.empty:
        return px.bar()
    d = df[df[day_flag_col].fillna(False)].copy()
    d["DAY"] = d["DATE"].dt.date
    g = (
        d.groupby("BEACH")["DAY"].nunique().reset_index(name="days")
        .sort_values("days", ascending=False)
    )
    fig = px.bar(g, x="BEACH", y="days", labels={"days": "Days"})
    fig.update_layout(margin=dict(l=0, r=0, t=10, b=100))
    return fig

