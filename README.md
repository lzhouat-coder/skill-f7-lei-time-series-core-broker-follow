# F7 Lei Time-Series Core Broker Follow

Reusable SSQuant/PandaAI skill package for the F7 scientific broker-pool time-series futures signal.

## Summary

This package converts the F7 time-series broker-follow idea into a GitHub-ready skill repository. It keeps the runnable research scripts, production factor output, visual diagnostics, and harness acceptance report in one place.

The signal computes an expanding z-score of the F7 broker-pool factor within each product history and uses thresholded z-score signals for timing.

## Acceptance

- Status: PASS
- Rows: 3,761
- Effective products: 67
- Main contracts: 139
- Date range: 20250102 to 20250331
- Factor ID: `F7_TS`

See `harness_report.md` and `验收摘要.md` for the full checks and research summary.

## Layout

```text
skill-f7-lei-time-series-core-broker-follow/
├── SKILL.md
├── README.md
├── LICENSE
├── 开发产物/
│   ├── scripts/
│   ├── references/
│   └── main_factor_panel.csv
├── 生产产物/
│   ├── 数据库.parquet
│   └── factor_result.csv
├── 展示图片/
├── harness_report.md
└── 验收摘要.md
```

## Reproduce

Run from the repository root:

```bash
python3 开发产物/scripts/factor.py --panel-file 开发产物/main_factor_panel.csv --output-dir 生产产物
python3 开发产物/scripts/validate.py --panel-file 开发产物/main_factor_panel.csv
python3 开发产物/scripts/backtest.py --panel-file 开发产物/main_factor_panel.csv
python3 开发产物/scripts/harness.py --root .
```

## GitHub Upload Target

Recommended repository name under `quantskills`:

```text
skill-f7-lei-time-series-core-broker-follow
```
