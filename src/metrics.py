from __future__ import annotations

import argparse
import logging
from typing import Any
import sys
import json

from prometheus_client import Counter, Gauge
from prometheus_client import start_http_server


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


ROWS_PROCESSED = Counter("datacleaner_rows_processed_total", "Rows processed")
ROWS_DROPPED = Counter("datacleaner_rows_dropped_total", "Rows dropped")
COLUMNS_CLEANED = Gauge("datacleaner_columns_cleaned", "Columns cleaned")

def start_metrics_server(port: int = 8000):
    start_http_server(port)
