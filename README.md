# F7 Lei Time-Series Core Broker Follow

Reusable SSQuant/PandaAI skill package for the F7 scientific broker-pool time-series futures signal.

![Daily F7_TS product counts with 614 long, 2,512 neutral and 635 short signals](展示图片/visuals/01-signals.png)

**57 trading days · 67 products · 139 dominant contracts**

The bars count long and short signals by session. Percentages cover all 3,761 [recorded product-days](生产产物/factor_result.csv). The 2,512 neutral observations include 670 warm-up rows, ten per product.

## Rank correlations with forward returns

![The mean 5-day IC is −0.039309 across 66 products. The 1-day mean is close to zero at −0.000972.](展示图片/visuals/02-ic.png)

Each dot represents one product’s Spearman correlation between its expanding z-score and forward return. The archived [product ICs](开发产物/time_series_ic_by_underlying.csv) match the z-score series. The original validation script uses raw F7, which gives different results. Vertical spacing separates overlapping dots. “IC above 0” is the share of positive correlations.

> Broker selection uses the full sample. Multi-day return windows overlap. These correlations describe the historical sample and do not establish out-of-sample performance.

<details>
<summary><strong>Signal rule · F7_TS</strong></summary>

![A2505 with ten warm-up observations and entry thresholds at plus and minus one](展示图片/visuals/03-rule.png)

A2505 illustrates the timing rule. The expanding mean and sample standard deviation use earlier observations of the same product. The shaded zones begin at z = +1 and −1. Sessions are spaced equally.

</details>

<details>
<summary><strong>Full signal map · 67 products across six exchanges</strong></summary>

[![All recorded signals by product and trading day, with 58 missing product-days marked separately](展示图片/visuals/04-map.png)](展示图片/visuals/04-map.png)

Open the map at full size to inspect individual dates. Slashes mark missing observations. All four figures use the January–March 2025 sample.

</details>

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
