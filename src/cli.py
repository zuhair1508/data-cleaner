# src/datacleaner/cli.py
import click
import logging
import sys
import os
from utils import setup_logging
from ingestion import read_input
from rules import load_rules
from cleaner import clean
from metrics import start_metrics_server
import pandas as pd

logger = logging.getLogger(__name__)   

@click.command()
@click.option("--input", "input_path", required=True, help="Path to input file (csv/parquet/jsonl)")
@click.option("--output", "output_path", required=True, help="Output path (parquet/csv)")
@click.option("--rules", "rules_path", required=False, help="YAML rules path")
@click.option("--metrics-port", default=8000, help="Prometheus metrics port (0 to disable)")
@click.option("--nrows", default=None, type=int, help="Limit rows (for local/debug)")
def main(input_path, output_path, rules_path, metrics_port, nrows):
    
    if metrics_port and metrics_port > 0:
        start_metrics_server(metrics_port)
        logger.info("Metrics server started on port %s", metrics_port)
    df = read_input(input_path, nrows=nrows)
    rules = None
    if rules_path:
        rules = load_rules(rules_path)
    cleaned = clean(df, rules)
    if output_path.endswith(".parquet"):
        cleaned.to_parquet(output_path, index=False)
    elif output_path.endswith(".csv"):
        cleaned.to_csv(output_path, index=False)
    else:
        raise click.ClickException("Unsupported output format")
    logger.info("Wrote cleaned output to %s", output_path)

if __name__ == "__main__":
    main()
