from __future__ import annotations

import argparse
from utils import setup_logging
from typing import Any, Dict, Optional
import sys
import json

from pydantic import BaseModel, Field

import yaml

logging = setup_logging()

class NumericConstraint(BaseModel):
    min: Optional[float] = None
    max: Optional[float] = None

class Rules(BaseModel):
    rename_columns: Dict[str, str] = {}
    numeric_constraints: Dict[str, NumericConstraint] = {}
    categorical_mappings: Dict[str, Dict[str, list]] = {}
    impute: Dict[str, Optional[str]] = Field(
        default_factory=lambda: {
            "numeric": "median", 
            "categorical": "mode", 
            "datetime": None
        }
    )

def load_rules(path: str) -> Rules:
    try:
        with open(path, "r", encoding="utf8") as f:
            raw = yaml.safe_load(f)
        return Rules(**(raw or {}))
    except Exception as e:
        logger.error(f"Failed to load rules from {path}:{e}")
        raise
