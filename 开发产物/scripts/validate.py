import argparse
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

def validate(panel_file):
    df = pd.read_csv(panel_file)
    rows = []
    for h in [1, 5, 10]:
        ret = f"ret_{h}d"
        for underlying, g in df.groupby("underlying"):
            v = g[["factor_value", ret]].dropna()
            if len(v) >= 20 and v["factor_value"].nunique() >= 5 and v[ret].nunique() >= 5:
                ic, p_value = spearmanr(v["factor_value"], v[ret])
                if np.isfinite(ic):
                    rows.append({"underlying": underlying, "horizon": f"{h}D", "n": len(v), "ts_ic": ic, "p_value": p_value})
    result = pd.DataFrame(rows)
    print(result.groupby("horizon")["ts_ic"].agg(["count", "mean", "median"]))
    return result

def parse_args():
    parser = argparse.ArgumentParser(description="Validate F7 time-series IC.")
    parser.add_argument("--panel-file", default="../main_factor_panel.csv")
    return parser.parse_args()

if __name__ == "__main__":
    validate(parse_args().panel_file)
