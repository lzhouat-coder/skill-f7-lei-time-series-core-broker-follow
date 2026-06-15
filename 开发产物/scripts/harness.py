import argparse
import json
from pathlib import Path

import pandas as pd


REQUIRED = [
    "trade_date",
    "asset_type",
    "symbol",
    "underlying",
    "exchange",
    "factor_id",
    "factor_name",
    "factor_value",
    "ts_z",
    "score",
    "signal",
    "confidence",
    "consensus_ratio",
    "consensus_direction",
    "active_core_brokers",
    "selected_broker_count",
    "broker_selection_method",
    "data_version",
    "update_time",
]


def add(checks, name, passed, detail=""):
    checks.append({"name": name, "passed": bool(passed), "detail": detail})


def run(root):
    root = Path(root)
    prod = root / "生产产物" / "数据库.parquet"
    panel = root / "开发产物" / "main_factor_panel.csv"
    checks = []
    add(checks, "production parquet exists", prod.exists())
    add(checks, "development panel exists", panel.exists())
    df = pd.read_parquet(prod)
    missing = [c for c in REQUIRED if c not in df.columns]
    add(checks, "required fields", not missing, ", ".join(missing))
    add(checks, "primary key unique", int(df.duplicated(["trade_date", "symbol", "factor_id"]).sum()) == 0)
    add(checks, "score range", bool(((df["score"] >= 0) & (df["score"] <= 100)).all()))
    add(checks, "signal enum", set(df["signal"].dropna().unique()).issubset({-1, 0, 1}))
    add(checks, "factor id", sorted(df["factor_id"].dropna().astype(str).unique()) == ["F7_TS"])
    add(checks, "dynamic broker metadata", "selected_broker_count" in df.columns and df["selected_broker_count"].max() > 3)
    status = "PASS" if all(c["passed"] for c in checks) else "FAIL"
    report = {
        "factor_id": "F7_TS",
        "status": status,
        "rows": len(df),
        "underlyings": int(df["underlying"].nunique()),
        "symbols": int(df["symbol"].nunique()),
        "checks": checks,
    }
    (root / "harness_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = [
        "# F7 Scientific Time-Series Harness Report",
        "",
        f"- Status: {status}",
        f"- Rows: {len(df):,}",
        f"- Effective products: {df['underlying'].nunique()}",
        f"- Contracts: {df['symbol'].nunique()}",
        "",
        "| Check | Status | Detail |",
        "|---|---|---|",
    ]
    for c in checks:
        lines.append(f"| {c['name']} | {'PASS' if c['passed'] else 'FAIL'} | {c.get('detail', '')} |")
    (root / "harness_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("status:", status)
    print("markdown_report:", root / "harness_report.md")
    print("json_report:", root / "harness_report.json")


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default="../..")
    return parser.parse_args()


if __name__ == "__main__":
    run(parse_args().root)
