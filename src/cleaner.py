# src/datacleaner/ingestion.py
from __future__ import annotations

import argparse
import logging
from typing import Any, Optional
import sys
import json

import pandas as pd
import re

from utils import setup_logging
from rules import Rules
from metrics import ROWS_PROCESSED, ROWS_DROPPED, COLUMNS_CLEANED

# Configure logging
logger = logging.getLogger(__name__)   

COMMON_NULLS = {"", " ", "na", "n/a", "null", "none", "-", "nan", "NaN", None}

def _normalize_colname(c: str) -> str:
    return re.sub(r"\s+", "_", c.strip()).lower()

def universal_clean(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    # Trim, normalize column names
    df.columns = [_normalize_colname(c) for c in df.columns]
    # Replace common nulls and strip strings
    for col in df.columns:
        if pd.api.types.is_string_dtype(df[col]) or df[col].dtype == object:
            df[col] = df[col].astype(str).str.strip()
            # normalize common null strings -> NaN
            df[col] = df[col].replace(list(COMMON_NULLS), pd.NA)
            # collapse whitespace
            df[col] = df[col].replace(r"\s+", " ", regex=True)
    return df

def detect_text_columns(df: pd.DataFrame, threshold: float = 0.3) -> list[str]:
    """
    Return columns that should be treated as string/text.
    threshold: fraction of non-numeric values to classify as text
    """
    text_cols = []
    for col in df.columns:
        series = df[col].astype(str).str.strip()
        non_numeric_ratio = (~series.str.match(r"^-?\d+(\.\d+)?$")).mean()
        if non_numeric_ratio >= threshold:
            text_cols.append(col)
    return text_cols

def infer_and_cast(df: pd.DataFrame, preserve_cols: list[str] = None) -> pd.DataFrame:
    if preserve_cols is None:
        preserve_cols = []
    out = df.copy()
    for col in out.columns:
        if col in preserve_cols:
            continue  # skip auto-casting for this column
        series = out[col]
        # try datetime
        try:
            parsed = pd.to_datetime(series, format = "%d/%m/%Y", dayfirst=True)
            if parsed.notna().sum() > 0.5 * len(series):  # more than 50% parseable
                out[col] = parsed
                continue
        except Exception:
            pass
        # try numeric (strip non-numeric)
        cleaned = series.astype(str).str.replace(r"[^\d\-\.\,]", "", regex=True).str.replace(",", "")
        numeric_count = cleaned.dropna().apply(lambda x: bool(re.match(r"^-?\d+(\.\d+)?$", x))).sum()
        if numeric_count > 0.7 * len(series):
            out[col] = pd.to_numeric(cleaned, errors="coerce")
            continue
        # else keep as string/object
        out[col] = series
    return out

def apply_domain_rules(df: pd.DataFrame, rules: Rules) -> pd.DataFrame:
    df = df.copy()
    # rename
    rename_map = {k.lower().strip(): v for k, v in rules.rename_columns.items()}
    # we normalized columns earlier to lowercase, underscore separated
    def norm(k): return k.strip().lower()
    applicable_rename = {col: rename_map.get(col, rename_map.get(col.replace("_", ""), None))
                         for col in df.columns}
    # build safe mapping
    mapping = {k: v for k, v in applicable_rename.items() if v}
    if mapping:
        df = df.rename(columns=mapping)
    # numeric constraints
    for col, cons in rules.numeric_constraints.items():
        if col in df.columns and pd.api.types.is_numeric_dtype(df[col]):
            if cons.min is not None:
                df.loc[df[col] < cons.min, col] = pd.NA
            if cons.max is not None:
                df.loc[df[col] > cons.max, col] = pd.NA
    # categorical mappings (simple lower-case mapping)
    for col, mapping in rules.categorical_mappings.items():
        if col in df.columns:
            ser = df[col].astype(str).str.strip()
            # mapping is like: KEY: [variants...]
            inverse = {}
            for key, variants in mapping.items():
                for v in variants:
                    inverse[v.strip().lower()] = key
            df[col] = ser.apply(lambda x: inverse.get(str(x).strip().lower(), x))
    return df

def impute(df: pd.DataFrame, rules: Rules) -> pd.DataFrame:
    df = df.copy()
    for col in df.columns:
        if pd.api.types.is_numeric_dtype(df[col]):
            if rules.impute.get("numeric", "median") == "median":
                df[col] = df[col].fillna(df[col].median())
            else:
                df[col] = df[col].fillna(df[col].mean())
        elif pd.api.types.is_datetime64_any_dtype(df[col]):
            # leave datetime as NaT by default
            if rules.impute.get("datetime") == "now":
                df[col] = df[col].fillna(pd.Timestamp.now())
        else:
            # categorical
            if rules.impute.get("categorical") == "mode":
                try:
                    mode = df[col].mode(dropna=True)
                    if not mode.empty:
                        df[col] = df[col].fillna(mode[0])
                except Exception:
                    pass
    return df

def clean(df: pd.DataFrame, rules: Optional[Rules] = None) -> pd.DataFrame:
    if rules is None:
        from .rules import Rules as RulesModel
        rules = RulesModel()
    start_rows = df.shape[0]
    df1 = universal_clean(df)
    text_cols = detect_text_columns(df1)
    df2 = infer_and_cast(df1, preserve_cols=text_cols)
    df3 = apply_domain_rules(df2, rules)
    df4 = impute(df3, rules)
    # metrics
    ROWS_PROCESSED.inc(start_rows)
    COLUMNS_CLEANED.set(len(df4.columns))
    # drop completely NA rows
    before = df4.shape[0]
    df4 = df4.dropna(how="all")
    after = df4.shape[0]
    ROWS_DROPPED.inc(before - after)
    logger.info("Cleaning finished: start_rows=%d end_rows=%d cols=%d", start_rows, after, df4.shape[1])
    return df4
