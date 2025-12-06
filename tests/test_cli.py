# tests/test_cli.py
import os
import pandas as pd
import tempfile
from click.testing import CliRunner
from cli import main

def test_cli_end_to_end(tmp_path):
    runner = CliRunner()
    raw = tmp_path / "raw.csv"
    out = tmp_path / "out.parquet"
    df = pd.DataFrame({"a":[1,2, None], "b":["x","y","z"]})
    df.to_csv(raw, index=False)
    result = runner.invoke(main, ["--input", str(raw), "--output", str(out), "--metrics-port", "0"])
    assert result.exit_code == 0
    assert out.exists()
    out_df = pd.read_parquet(out)
    assert "a" in out_df.columns
