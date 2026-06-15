import argparse
import numpy as np
import pandas as pd

def expanding_z(series, min_periods=10):
    mean = series.expanding(min_periods=min_periods).mean().shift(1)
    std = series.expanding(min_periods=min_periods).std().shift(1)
    return (series - mean) / std.replace(0, np.nan)

def run_backtest(panel_file, z_entry=1.0):
    df = pd.read_csv(panel_file)
    df["date"] = pd.to_datetime(df["date"].astype(str))
    df = df.sort_values(["underlying", "date"]).copy()
    df["ts_z"] = df.groupby("underlying")["factor_value"].transform(expanding_z)
    df["signal"] = np.select([df["ts_z"] >= z_entry, df["ts_z"] <= -z_entry], [1, -1], default=0)
    rows = []
    for h in [1, 5, 10]:
        ret = f"ret_{h}d"
        for mode, multiplier in [("trend", 1), ("reverse", -1)]:
            tmp = df.dropna(subset=[ret]).copy()
            tmp["strategy_ret"] = multiplier * tmp["signal"] * tmp[ret]
            daily = tmp.groupby("date")["strategy_ret"].mean().reset_index()
            daily["equity"] = (1 + daily["strategy_ret"].fillna(0)).cumprod()
            mean = daily["strategy_ret"].mean()
            std = daily["strategy_ret"].std()
            sharpe = np.sqrt(252 / h) * mean / std if std and std > 0 else np.nan
            rows.append({"horizon": f"{h}D", "mode": mode, "mean_ret": mean, "sharpe_approx": sharpe, "final_equity": daily["equity"].iloc[-1]})
    result = pd.DataFrame(rows)
    print(result)
    return result

def parse_args():
    parser = argparse.ArgumentParser(description="Backtest F7 time-series signal.")
    parser.add_argument("--panel-file", default="../main_factor_panel.csv")
    parser.add_argument("--z-entry", type=float, default=1.0)
    return parser.parse_args()

if __name__ == "__main__":
    args = parse_args()
    run_backtest(args.panel_file, args.z_entry)
