from __future__ import annotations

import argparse
import logging
from typing import Any, Dict
import sys
import json

import pandas as pd

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


def profile(df: pd.DataFrame) -> Dict:
    report = {}
    report["n_rows"] = df.shape[0]
    report["n_cols"] = df.shape[1]
    report["missing_percent"] = (df.isna().sum() / max(1, len(df))).to_dict()
    report["dtypes"] = df.dtypes.astype(str).to_dict()
    # simple unique counts
    report["unique_counts"] = {c: int(df[c].nunique(dropna=True)) for c in df.columns}
    logger.debug("Profile: %s", report)
    return report
