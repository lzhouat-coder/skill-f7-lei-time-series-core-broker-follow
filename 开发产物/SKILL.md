---
name: alpha-F7-time-series
description: Use this skill to validate and produce the F7 time-series signal for futures.
tags: [quant, alpha, development, future, time-series]
---

# F7 Time-Series Direction

This direction tests F7 within each product's own history instead of ranking products cross-sectionally on the same date.

## Logic
- Base F7 is the main-seat consistency factor.
- For each `underlying`, compute expanding historical z-score of F7.
- Signal: long when `ts_z >= 1`, short when `ts_z <= -1`, otherwise hold.

## Current Sample
- Rows: 3,797
- Effective products: 67
- Main contracts: 139

## Commands
```bash
python scripts/factor.py --panel-file ../main_factor_panel.csv --output-dir ../../????
python scripts/validate.py --panel-file ../main_factor_panel.csv
python scripts/backtest.py --panel-file ../main_factor_panel.csv
python scripts/harness.py --root ../..
```
