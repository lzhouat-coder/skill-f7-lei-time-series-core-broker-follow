import argparse
from pathlib import Path

import numpy as np
import pandas as pd


def expanding_z(series, min_periods=10):
    mean = series.expanding(min_periods=min_periods).mean().shift(1)
    std = series.expanding(min_periods=min_periods).std().shift(1)
    return (series - mean) / std.replace(0, np.nan)


def build_time_series_factor(panel_file, output_dir, z_entry=1.0):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(panel_file)
    df["date_dt"] = pd.to_datetime(df["date"].astype(str), format="%Y%m%d", errors="coerce")
    df = df.dropna(subset=["date_dt"]).sort_values(["underlying", "date_dt"]).copy()
    df["factor_value"] = pd.to_numeric(df["factor_value"], errors="coerce")
    df["ts_z"] = df.groupby("underlying")["factor_value"].transform(expanding_z)
    df["score"] = (50 + 10 * df["ts_z"]).clip(0, 100).fillna(50)
    df["signal"] = np.select([df["ts_z"] >= z_entry, df["ts_z"] <= -z_entry], [1, -1], default=0)
    df["confidence"] = (df["ts_z"].abs() / 3).clip(0, 1).fillna(0)
    df["trade_date"] = df["date_dt"].dt.strftime("%Y%m%d")
    df["asset_type"] = "future"
    df["factor_id"] = "F7_TS"
    df["factor_name"] = "Scientific Broker Pool Consensus Time-Series Factor"
    df["data_version"] = "pandaai_scientific_broker_pool_timeseries_v2"
    df["update_time"] = pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S")
    extra = [
        "consensus_ratio",
        "consensus_direction",
        "active_core_brokers",
        "bullish_core_brokers",
        "bearish_core_brokers",
        "core_broker_list",
        "selected_broker_count",
        "broker_selection_method",
        "consensus_threshold",
        "core_brokers",
    ]
    cols = [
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
    ] + [c for c in extra if c in df.columns] + ["data_version", "update_time"]
    df[cols].to_parquet(output_dir / "数据库.parquet", index=False)
    df[cols].to_csv(output_dir / "factor_result.csv", index=False, encoding="utf-8-sig")
    return df[cols]


def parse_args():
    parser = argparse.ArgumentParser(description="Build F7 scientific broker-pool time-series signal.")
    parser.add_argument("--panel-file", default="../main_factor_panel.csv")
    parser.add_argument("--output-dir", default="../../生产产物")
    parser.add_argument("--z-entry", type=float, default=1.0)
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    out = build_time_series_factor(args.panel_file, args.output_dir, args.z_entry)
    print("rows:", len(out))
