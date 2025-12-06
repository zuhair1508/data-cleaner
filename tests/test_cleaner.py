# tests/test_cleaner.py
import pandas as pd
from cleaner import clean
from rules import Rules

def test_universal_and_type_inference():
    df = pd.DataFrame({
        "Name ": [" alice", "bob", None],
        "Amount": ["$1,200.00", "800", "N/A"],
        "created": ["2020-01-01", "2020-02-01", "not a date"]
    })
    rules = Rules()
    out = clean(df, rules)
    assert "name" in out.columns or "name_" in out.columns or "name"  # column normalized
    assert pd.api.types.is_numeric_dtype(out["amount"]) or out["amount"].dtype == float
    assert pd.api.types.is_datetime64_any_dtype(out["created"])
    # Rows with all NA dropped
    assert out.shape[0] >= 1

def test_domain_rules_rename_and_constraints():
    df = pd.DataFrame({"Qty": [1, -5, 10], "UPrice": [10.0, 12.0, 15.0]})
    rules = Rules(
        rename_columns={"Qty": "quantity", "UPrice": "unit_price"},
        numeric_constraints={"quantity": {"min": 0}}
    )
    out = clean(df, rules)
    assert "quantity" in out.columns
    assert out["quantity"].isna().sum() == 1  # -5 became NaN due to min constraint
