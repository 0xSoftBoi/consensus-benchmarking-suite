"""
Consensus Benchmarking Suite — CLI entry point.

Usage:
    python cli.py benchmark [OPTIONS]

Options:
    --algo      pbft|pos|pow|all          (default: all)
    --nodes     comma-separated ints      (default: 4,7,10,16)
    --txs       comma-separated ints      (default: 100,1000)
    --output    directory for results     (default: results/)
    --visualize save interactive HTML charts
"""

import json
import os

import click
import pandas as pd
from tabulate import tabulate

from benchmarks.runner import BenchmarkRunner
from benchmarks.visualize import save_charts

ALL_ALGOS = ["pbft", "pos", "pow"]


def validate_output_dir(ctx, param, value):
    """Ensure output dir is within current working directory or an explicit allowed base."""
    abs_output = os.path.abspath(value)
    cwd = os.path.abspath(".")
    # Allow: subdirs of cwd, or /tmp
    if not (abs_output.startswith(cwd) or abs_output.startswith("/tmp")):
        raise click.BadParameter(
            f"Output directory must be within current directory or /tmp. Got: {abs_output}"
        )
    return value


def _parse_int_list(ctx, param, value):
    try:
        parsed = [int(x.strip()) for x in value.split(",") if x.strip()]
        if not all(1 <= x <= 1000 for x in parsed):
            raise click.BadParameter("Values must be between 1 and 1000")
        return parsed
    except ValueError:
        raise click.BadParameter("Must be comma-separated integers")


@click.group()
def cli():
    """Consensus algorithm benchmarking suite."""
    pass


@cli.command()
@click.option(
    "--algo",
    default="all",
    show_default=True,
    help="Algorithm(s) to benchmark: pbft, pos, pow, or all.",
)
@click.option(
    "--nodes",
    default="4,7,10,16",
    show_default=True,
    help="Comma-separated list of node counts.",
    callback=_parse_int_list,
    is_eager=False,
)
@click.option(
    "--txs",
    default="100,1000",
    show_default=True,
    help="Comma-separated list of transaction counts per round.",
    callback=_parse_int_list,
    is_eager=False,
)
@click.option(
    "--output",
    default="results",
    show_default=True,
    help="Directory to write results (CSV + optional charts).",
    callback=validate_output_dir,
    is_eager=False,
)
@click.option(
    "--visualize",
    is_flag=True,
    default=False,
    help="Generate and save interactive Plotly HTML charts.",
)
@click.option(
    "--rounds",
    default=5,
    show_default=True,
    type=click.IntRange(1, 100),
    help="Simulation rounds per configuration (results are averaged). Max 100.",
)
def benchmark(algo, nodes, txs, output, visualize, rounds):
    """Run consensus algorithm benchmarks and print a comparison table."""
    # Resolve algorithm list
    if algo.lower() == "all":
        algorithms = ALL_ALGOS
    else:
        algorithms = [a.strip().lower() for a in algo.split(",")]
        unknown = [a for a in algorithms if a not in ALL_ALGOS]
        if unknown:
            raise click.BadParameter(
                f"Unknown algorithm(s): {unknown}. Choose from: {ALL_ALGOS}"
            )

    node_counts = nodes
    tx_counts = txs

    click.echo(f"\nRunning benchmarks:")
    click.echo(f"  Algorithms : {', '.join(a.upper() for a in algorithms)}")
    click.echo(f"  Node counts: {node_counts}")
    click.echo(f"  TX counts  : {tx_counts}")
    click.echo(f"  Rounds/cfg : {rounds}")
    click.echo("")

    runner = BenchmarkRunner(
        algorithms=algorithms,
        node_counts=node_counts,
        tx_counts=tx_counts,
        rounds=rounds,
    )

    results = runner.run_all()

    # Print summary table
    display_cols = ["algorithm", "n_nodes", "tx_count", "tps", "latency_ms", "finality_ms"]
    display = results[display_cols].copy()
    display.columns = ["Algorithm", "Nodes", "TXs", "TPS", "Latency (ms)", "Finality (ms)"]
    display["TPS"] = display["TPS"].map("{:.1f}".format)
    display["Latency (ms)"] = display["Latency (ms)"].map("{:.1f}".format)
    display["Finality (ms)"] = display["Finality (ms)"].map("{:.1f}".format)

    click.echo(tabulate(display, headers="keys", tablefmt="github", showindex=False))

    # Winner summary
    click.echo("\n--- Winners ---")
    winners = runner.compare(results)
    click.echo(
        f"  Best TPS      : {winners['best_tps']['algorithm']} "
        f"({winners['best_tps']['value']:.1f} TPS)"
    )
    click.echo(
        f"  Best Latency  : {winners['best_latency']['algorithm']} "
        f"({winners['best_latency']['value']:.1f} ms)"
    )
    click.echo(
        f"  Best Finality : {winners['best_finality']['algorithm']} "
        f"({winners['best_finality']['value']:.1f} ms)"
    )

    # Save results
    os.makedirs(output, exist_ok=True)
    csv_path = os.path.join(output, "benchmark_results.csv")
    results.to_csv(csv_path, index=False)
    click.echo(f"\nResults saved to {csv_path}")

    json_path = os.path.join(output, "benchmark_winners.json")
    with open(json_path, "w") as f:
        json.dump(winners, f, indent=2)
    click.echo(f"Winners saved to  {json_path}")

    # Optionally generate charts
    if visualize:
        click.echo("\nGenerating charts...")
        chart_paths = save_charts(results, output_dir=output)
        for p in chart_paths:
            click.echo(f"  Chart: {p}")

    click.echo("\nDone.")


if __name__ == "__main__":
    cli()
