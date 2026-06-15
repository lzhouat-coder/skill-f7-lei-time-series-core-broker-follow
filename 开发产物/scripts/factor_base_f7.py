import argparse
import os
import re
import time
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
import panda_data


DEFAULT_TARGET_SYMBOLS = [
    "A", "B", "C", "CS", "EB", "EG", "FB", "I", "J", "JD", "JM", "L", "LH",
    "M", "P", "PG", "PP", "RR", "V", "Y", "AG", "AL", "AO", "AU", "BR",
    "BU", "CU", "FU", "HC", "NI", "PB", "RB", "RU", "SN", "SP", "SS", "WR",
    "ZN", "AP", "CF", "CJ", "CY", "FG", "JR", "LR", "MA", "OI", "PF", "PK",
    "PM", "PX", "RI", "RM", "RS", "SA", "SF", "SH", "SM", "SR", "TA", "UR",
    "WH", "ZC", "BC", "EC", "LU", "NR", "SC", "LC", "SI", "IC", "IF", "IH",
    "IM", "T", "TF", "TL", "TS",
]
DEFAULT_HORIZONS = [1, 5, 10]
DATA_VERSION = "pandaai_futures_position_v1"
def safe_api_call(func, *args, **kwargs):

    retry = 0
    max_retry = 10

    while True:

        try:
            return func(*args, **kwargs)

        except Exception as e:

            msg = str(e)

            # PandaAI限流
            if "500010" in msg:

                print(
                    "\n[PandaAI] 触发限流(500010)，等待60秒后重试...\n"
                )

                time.sleep(60)

            # 网络超时
            elif "timed out" in msg.lower():

                retry += 1

                if retry > max_retry:
                    raise

                wait = min(30, retry * 5)

                print(
                    f"\n[PandaAI] 请求超时，"
                    f"{wait}秒后重试 "
                    f"({retry}/{max_retry})\n"
                )

                time.sleep(wait)

            else:
                raise

def month_ranges(start_date: str, end_date: str):
    start = datetime.strptime(start_date, "%Y%m%d")
    end = datetime.strptime(end_date, "%Y%m%d")
    current = start
    while current <= end:
        if current.month == 12:
            month_end = current.replace(year=current.year + 1, month=1, day=1) - timedelta(days=1)
        else:
            month_end = current.replace(month=current.month + 1, day=1) - timedelta(days=1)
        month_end = min(month_end, end)
        yield current.strftime("%Y%m%d"), month_end.strftime("%Y%m%d")
        current = month_end + timedelta(days=1)


def extract_underlying(symbol):
    match = re.match(r"([A-Z]+)", str(symbol).upper())
    return match.group(1) if match else np.nan


def extract_contract(symbol):
    match = re.search(r"([A-Z]+\d{4})", str(symbol).upper())
    return match.group(1) if match else np.nan


def ensure_dir(path):
    os.makedirs(path, exist_ok=True)

def init_pandaai(username=None, password=None):
    username = username or "8613420581088"
    password = password or "06079716kC81"

    panda_data.init_token(
        username=username,
        password=password
    )

def download_dominant_quotes(
    target_symbols,
    quote_start,
    quote_end,
    sleep_seconds=3.0
):
    """
    下载主力连续合约行情
    """

    frames = []

    total_tasks = len(target_symbols) * len(list(month_ranges(quote_start, quote_end)))
    counter = 0

    for sym in target_symbols:

        for start, end in month_ranges(quote_start, quote_end):

            counter += 1

            print(
                f"[Quotes] {counter}/{total_tasks} "
                f"{sym} {start}~{end}"
            )

            tmp = safe_api_call(
                panda_data.get_future_daily_post,
                symbol=[f"{sym}_DOMINANT"],
                start_date=start,
                end_date=end,
            )

            if tmp is not None and len(tmp) > 0:
                frames.append(tmp)

            time.sleep(sleep_seconds)

    if not frames:
        raise ValueError("No quote data downloaded.")

    result = (
        pd.concat(frames, ignore_index=True)
        .drop_duplicates()
    )

    print(f"\n行情数据下载完成，共 {len(result):,} 行\n")

    return result


def build_dominant_map(quote_df, target_symbols):
    required = ["date", "dominant_id", "underlying_symbol", "exchange", "close"]
    missing = [col for col in required if col not in quote_df.columns]
    if missing:
        raise ValueError(f"Quote data missing columns: {missing}")

    quote_df = quote_df.copy()
    quote_df["date"] = quote_df["date"].astype(str).str.replace("-", "", regex=False)
    quote_df["underlying"] = quote_df["underlying_symbol"].astype(str).str.upper()
    quote_df["dominant_contract"] = quote_df["dominant_id"].astype(str).str.upper().apply(extract_contract)
    quote_df = quote_df[quote_df["underlying"].isin(target_symbols)].copy()

    dominant_map = quote_df[["underlying", "date", "dominant_contract", "exchange"]].drop_duplicates()
    dominant_map = dominant_map.dropna(subset=["dominant_contract"])
    if dominant_map.empty:
        raise ValueError("Dominant contract map is empty.")
    return quote_df, dominant_map


def build_future_returns(quote_df, horizons):
    quote_df = quote_df.copy()
    quote_df["close"] = pd.to_numeric(quote_df["close"], errors="coerce")
    quote_df = quote_df.dropna(subset=["close"]).sort_values(["underlying", "date"])
    for horizon in horizons:
        quote_df[f"ret_{horizon}d"] = quote_df.groupby("underlying")["close"].shift(-horizon) / quote_df["close"] - 1
    return quote_df[["underlying", "date", "close"] + [f"ret_{h}d" for h in horizons]]


def download_position_data(
    position_start,
    position_end,
    rank_max=20,
    sleep_seconds=3.0
):
    """
    下载席位持仓数据
    """

    frames = []

    ranges = list(month_ranges(position_start, position_end))

    for i, (start, end) in enumerate(ranges, start=1):

        print(
            f"[Position] {i}/{len(ranges)} "
            f"{start}~{end}"
        )

        tmp = safe_api_call(
            panda_data.get_future_symbol_posi,
            start_date=start,
            end_date=end,
            rank_max=rank_max,
        )

        if tmp is not None and len(tmp) > 0:
            frames.append(tmp)

        time.sleep(sleep_seconds)

    if not frames:
        raise ValueError("No position data downloaded.")

    result = (
        pd.concat(frames, ignore_index=True)
        .drop_duplicates()
    )

    print(f"\n席位数据下载完成，共 {len(result):,} 行\n")

    return result

def clean_position_data(posi_df, target_symbols):
    required = ["date", "symbol", "position_type", "change_oi", "open_interest", "rank_num"]
    missing = [col for col in required if col not in posi_df.columns]
    if missing:
        raise ValueError(f"Position data missing columns: {missing}")

    posi_df = posi_df.copy()
    posi_df["date"] = posi_df["date"].astype(str).str.replace("-", "", regex=False)
    posi_df["symbol"] = posi_df["symbol"].astype(str).str.upper()
    posi_df["position_type"] = posi_df["position_type"].astype(str).str.lower()
    posi_df["underlying"] = posi_df["symbol"].apply(extract_underlying)
    posi_df["contract"] = posi_df["symbol"].apply(extract_contract)
    for col in ["change_oi", "open_interest", "rank_num"]:
        posi_df[col] = pd.to_numeric(posi_df[col], errors="coerce")

    posi_df = posi_df[posi_df["underlying"].isin(target_symbols)]
    posi_df = posi_df[posi_df["position_type"].isin(["long", "short"])]
    posi_df = posi_df.dropna(subset=["date", "underlying", "contract", "change_oi", "open_interest", "rank_num"])
    return posi_df[posi_df["open_interest"] > 0].copy()


def calc_consensus_factor(group):
    vote = np.sign(group["change_oi"]) * np.sqrt(group["open_interest"]) / group["rank_num"]
    denominator = np.abs(vote).sum()
    if denominator <= 0:
        return np.nan
    return np.abs(vote.sum()) / denominator


def standardize_score(series):
    std = series.std()
    if std == 0 or pd.isna(std):
        return pd.Series(50.0, index=series.index)
    return (50 + 10 * (series - series.mean()) / std).clip(0, 100)


def make_signal(score):
    if pd.isna(score):
        return 0
    if score >= 60:
        return 1
    if score <= 40:
        return -1
    return 0


def build_factor_panel(main_posi_df):
    factor_df = (
        main_posi_df.groupby(["underlying", "date", "dominant_contract", "exchange"])
        .apply(calc_consensus_factor)
        .reset_index(name="factor_value")
        .dropna(subset=["factor_value"])
    )
    factor_df["trade_date"] = factor_df["date"]
    factor_df["symbol"] = factor_df["dominant_contract"]
    factor_df["factor_id"] = "F7"
    factor_df["factor_name"] = "Main Position Consensus Factor"
    factor_df["asset_type"] = "future"
    factor_df["score"] = factor_df.groupby("date")["factor_value"].transform(standardize_score)
    factor_df["rank"] = factor_df.groupby("date")["factor_value"].rank(ascending=False, method="first").astype(int)
    factor_df["signal"] = factor_df["score"].apply(make_signal)
    factor_df["data_version"] = DATA_VERSION
    factor_df["update_time"] = pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S")
    return factor_df


def run_factor_pipeline(args):
    target_symbols = load_target_symbols(args)
    horizons = [int(x.strip()) for x in args.horizons.split(",") if x.strip()]
    init_pandaai(args.username, args.password)

    quote_df = download_dominant_quotes(target_symbols, args.quote_start, args.quote_end)
    quote_df, dominant_map = build_dominant_map(quote_df, target_symbols)
    quote_ret_df = build_future_returns(quote_df, horizons)

    posi_df = download_position_data(args.position_start, args.position_end, args.rank_max)
    posi_df = clean_position_data(posi_df, target_symbols)
    main_posi_df = posi_df.merge(
        dominant_map,
        left_on=["underlying", "date", "contract"],
        right_on=["underlying", "date", "dominant_contract"],
        how="inner",
    )
    if main_posi_df.empty:
        raise ValueError("Main contract position data is empty after matching.")

    factor_df = build_factor_panel(main_posi_df)
    merged_df = factor_df.merge(quote_ret_df, on=["underlying", "date"], how="inner")
    merged_df = merged_df.dropna(subset=["factor_value"] + [f"ret_{h}d" for h in horizons])

    ensure_dir(args.output_dir)
    production_cols = [
        "trade_date", "asset_type", "symbol", "underlying", "exchange", "factor_id", "factor_name",
        "factor_value", "score", "rank", "signal", "data_version", "update_time",
    ]
    factor_df[production_cols].to_parquet(os.path.join(args.output_dir, "数据库.parquet"), index=False)
    factor_df[production_cols].to_csv(os.path.join(args.output_dir, "factor_result.csv"), index=False, encoding="utf-8-sig")
    merged_df.to_csv(os.path.join(args.output_dir, "main_factor_panel.csv"), index=False, encoding="utf-8-sig")
    dominant_map.to_csv(os.path.join(args.output_dir, "dominant_contract_map.csv"), index=False, encoding="utf-8-sig")
    return factor_df, merged_df


def parse_args():
    parser = argparse.ArgumentParser(description="F7 Main Position Consensus Factor")
    parser.add_argument("--symbols", default=",".join(DEFAULT_TARGET_SYMBOLS))
    parser.add_argument(
        "--symbols-file",
        default=None,
        help="CSV file with a symbol column. When provided, it overrides --symbols.",
    )
    parser.add_argument("--position-start", default="20250101")
    parser.add_argument("--position-end", default="20250331")
    parser.add_argument("--quote-start", default="20250101")
    parser.add_argument("--quote-end", default="20250430")
    parser.add_argument("--horizons", default=",".join(str(x) for x in DEFAULT_HORIZONS))
    parser.add_argument("--rank-max", type=int, default=20)
    parser.add_argument("--output-dir", default="outputs")
    parser.add_argument("--username", default=None)
    parser.add_argument("--password", default=None)
    return parser.parse_args()


def load_target_symbols(args):
    if args.symbols_file:
        symbol_df = pd.read_csv(args.symbols_file)
        if "symbol" not in symbol_df.columns:
            raise ValueError("--symbols-file must contain a symbol column.")
        symbols = symbol_df["symbol"].dropna().astype(str).str.upper().str.strip().tolist()
    else:
        symbols = [x.strip().upper() for x in args.symbols.split(",") if x.strip()]
    return list(dict.fromkeys(symbols))


if __name__ == "__main__":
    factor, panel = run_factor_pipeline(parse_args())
    print(f"factor rows: {len(factor)}")
    print(f"panel rows: {len(panel)}")
