# src/datacleaner/ingestion.py
from __future__ import annotations

import argparse
import logging
from utils import setup_logging  
from typing import Any, Optional
import sys
import json

import pandas as pd

# Configure logging
logger = logging.getLogger(__name__)   


def read_input(path: str, nrows: Optional[int] = None) -> pd.DataFrame:
    if path.endswith(".csv"):
        df = pd.read_csv(path, encoding='utf-8', encoding_errors="replace", nrows=nrows)
    elif path.endswith(".parquet"):
        df = pd.read_parquet(path)
    elif path.endswith(".json") or path.endswith(".jsonl"):
        df = pd.read_json(path, lines=True)
    else:
        raise ValueError("Unsupported input format: " + path)
    logger.info("Loaded %d rows, %d cols from %s", df.shape[0], df.shape[1], path)
    return df
