---
name: f7-lei-time-series-core-broker-follow
description: Use this skill to reproduce, validate, and explain the F7 scientific broker-pool time-series futures signal.
tags: [quant, alpha, futures, pandaai, ssquant, time-series, broker-follow]
---

# F7 Lei Time-Series Core Broker Follow

## Purpose
This skill packages the F7 scientific broker-pool time-series companion signal as a reusable SSQuant/PandaAI trading research artifact.

Use it when the user wants to:
- explain the F7 time-series interpretation;
- regenerate the time-series signal from the F7 broker-pool panel;
- validate the production artifact with the included harness;
- inspect time-series IC and signal backtest diagnostics.

## Factor Logic
The signal interprets the F7 broker-pool consensus within each product's own history.

Core idea:
- Start from the scientific broker-pool F7 factor panel.
- For each `underlying`, compute an expanding historical z-score of F7.
- Emit long signals when `ts_z >= 1`.
- Emit short signals when `ts_z <= -1`.
- Hold otherwise.

The production factor is identified as `F7_TS`.

## Current Accepted Sample
- Rows: 3,761
- Effective products: 67
- Main contracts: 139
- Date range: 20250102 to 20250331
- Harness status: PASS

## Repository Layout
- `开发产物/`: reproducible research assets, scripts, references, and factor panel.
- `生产产物/`: production-ready factor result CSV, Parquet database, and production skill note.
- `展示图片/`: visual diagnostics and summary CSVs.
- `harness_report.md`: validation report.
- `验收摘要.md`: acceptance summary.

## Runbook
From the repository root:

```bash
python3 开发产物/scripts/factor.py --panel-file 开发产物/main_factor_panel.csv --output-dir 生产产物
python3 开发产物/scripts/validate.py --panel-file 开发产物/main_factor_panel.csv
python3 开发产物/scripts/backtest.py --panel-file 开发产物/main_factor_panel.csv
python3 开发产物/scripts/harness.py --root .
```

## Notes For Agents
- Preserve the `开发产物/` and `生产产物/` directory names because the validation harness expects this layout.
- Treat `生产产物/数据库.parquet` as the canonical production artifact.
- This is a timing and robustness view built on the scientific broker-pool F7 panel, not a separate raw seat factor.
