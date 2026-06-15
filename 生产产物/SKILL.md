---
name: alpha-F7-time-series-production
description: Read the production Parquet result for the F7 time-series signal.
tags: [quant, alpha, production, future, time-series]
---

# F7 Time-Series Production Result

## Result File
- Path: `???.parquet`
- Format: Parquet
- Key: `trade_date + symbol + factor_id`

## Fields
- `factor_id`: `F7_TS`
- `factor_value`: raw F7
- `ts_z`: within-product historical z-score
- `score`: 0-100 score from `ts_z`
- `signal`: 1 long, 0 hold, -1 short
- `confidence`: signal confidence

Trading agents should read this file directly and must not recalculate the factor during invocation.
