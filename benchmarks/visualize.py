"""
Plotly-based visualization for consensus benchmark results.
"""

import os

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def plot_tps_comparison(df: pd.DataFrame) -> go.Figure:
    """
    Grouped bar chart: TPS by algorithm and node count.

    Each group of bars represents a node count; bars are colored by algorithm.
    """
    fig = px.bar(
        df.sort_values(["n_nodes", "algorithm"]),
        x="n_nodes",
        y="tps",
        color="algorithm",
        barmode="group",
        facet_col="tx_count" if df["tx_count"].nunique() > 1 else None,
        title="Throughput Comparison (TPS) by Algorithm and Node Count",
        labels={
            "tps": "Transactions per Second (TPS)",
            "n_nodes": "Node Count",
            "algorithm": "Algorithm",
            "tx_count": "TX Count",
        },
        template="plotly_dark",
        color_discrete_sequence=px.colors.qualitative.Bold,
    )
    fig.update_layout(
        legend_title_text="Algorithm",
        xaxis_title="Node Count",
        yaxis_title="TPS",
    )
    return fig


def plot_latency_scaling(df: pd.DataFrame) -> go.Figure:
    """
    Line chart: confirmation latency vs. node count, one line per algorithm.

    Uses the median latency across tx_count variations.
    """
    agg = (
        df.groupby(["algorithm", "n_nodes"])["latency_ms"]
        .median()
        .reset_index()
    )

    fig = px.line(
        agg.sort_values(["algorithm", "n_nodes"]),
        x="n_nodes",
        y="latency_ms",
        color="algorithm",
        markers=True,
        title="Latency Scaling vs. Node Count",
        labels={
            "latency_ms": "Confirmation Latency (ms)",
            "n_nodes": "Node Count",
            "algorithm": "Algorithm",
        },
        template="plotly_dark",
        color_discrete_sequence=px.colors.qualitative.Bold,
    )
    fig.update_layout(
        legend_title_text="Algorithm",
        xaxis_title="Node Count",
        yaxis_title="Latency (ms)",
    )
    return fig


def plot_finality_comparison(df: pd.DataFrame) -> go.Figure:
    """
    Bar chart: finality time by algorithm (averaged across node counts and tx counts).
    """
    agg = df.groupby("algorithm")["finality_ms"].mean().reset_index()

    fig = px.bar(
        agg.sort_values("finality_ms"),
        x="algorithm",
        y="finality_ms",
        color="algorithm",
        title="Average Finality Time by Algorithm",
        labels={
            "finality_ms": "Finality Time (ms)",
            "algorithm": "Algorithm",
        },
        template="plotly_dark",
        color_discrete_sequence=px.colors.qualitative.Bold,
    )
    fig.update_layout(showlegend=False)
    return fig


def save_charts(df: pd.DataFrame, output_dir: str) -> list:
    """
    Generate all charts and save as HTML files to output_dir.

    Returns a list of saved file paths.
    """
    os.makedirs(output_dir, exist_ok=True)

    charts = {
        "tps_comparison.html": plot_tps_comparison(df),
        "latency_scaling.html": plot_latency_scaling(df),
        "finality_comparison.html": plot_finality_comparison(df),
    }

    saved = []
    for filename, fig in charts.items():
        path = os.path.join(output_dir, filename)
        fig.write_html(path)
        saved.append(path)

    return saved
