# Sharpe Ratio Calculator (Drawdown, Sortino, Kelly)

This Sharpe ratio calculator (also a max drawdown calculator and Kelly criterion calculator) takes a list of periodic returns or prices and returns one row of trading performance metrics: Sharpe, Sortino, Calmar, CAGR, volatility, max drawdown, win rate, payoff ratio and Kelly fraction. One call costs US$0.002.

## What you get (trading performance metrics, quant formulas)

No code, no spreadsheet. Paste a return or price series from your backtest, broker export or bot log and get the standard risk/return numbers instantly. Everything is computed offline from the numbers you send; nothing is fetched from the web.

## Input example

```json
{
  "series": [0.012, -0.008, 0.015, 0.003, -0.011, 0.009, 0.007, -0.004, 0.013, -0.006],
  "seriesType": "returns",
  "periodsPerYear": 252,
  "riskFreeRateAnnual": 0.02
}
```

- `series`: array of numbers (or a comma-separated string), max 100000 values.
- `seriesType`: `returns` (decimals, 0.01 = 1%, each > -1) or `prices` (each > 0, at least 2).
- `periodsPerYear`: integer 1-100000 (252 daily, 52 weekly, 12 monthly).
- `riskFreeRateAnnual`: decimal between -1 and 1.

## Output example

For input `{"series": [100, 120, 90, 108], "seriesType": "prices", "periodsPerYear": 1}` the key fields are:

```json
{
  "status": "ok",
  "observations": 3,
  "totalReturn": 0.08,
  "maxDrawdown": 0.25,
  "winRate": 0.666667,
  "payoffRatio": 0.8,
  "kellyFraction": 0.25,
  "warnings": ""
}
```

The row also contains `cagr`, `averageReturn`, `annualizedVolatility`, `sharpeRatio`, `sortinoRatio` and `calmarRatio`.

## Formulas

- Sharpe = mean(excess return) / sample standard deviation x sqrt(periodsPerYear); excess = return - riskFreeRateAnnual / periodsPerYear.
- Sortino = mean(excess) / downside deviation (root mean square of negative excess returns over all periods) x sqrt(periodsPerYear).
- Max drawdown = largest peak-to-trough fall of the compounded equity curve, reported as a positive fraction (0.25 = 25%).
- CAGR = compounded growth annualised by periodsPerYear; Calmar = CAGR / max drawdown.
- Kelly fraction = p - (1 - p) / b, where p is the share of winning periods among non-zero periods and b = average win / average loss. A negative value means no edge. Kelly is a theoretical bet size; use a fraction of it in practice.

## Pricing

US$0.002 per calculation (one call = one row = one charge).

## Limits

- Up to 100000 values per call; simple (not log) returns; zero or equal-valued series return `null` for undefined metrics with an explanation in `warnings`.
- Fewer than 2 returns gives `status: "insufficient_data"`. Bad input (non-numbers, prices <= 0, returns <= -1, invalid options) is rejected with a clear error message.
- Not investment advice. Past performance does not predict future results.

## For AI agents (MCP)

Call this Actor through Apify's MCP server with the input below. One call costs US$0.002 and returns exactly one row. Always check `status` (`ok` or `insufficient_data`); `null` metrics are explained in `warnings`.

```json
{"series": [100, 120, 90, 108], "seriesType": "prices", "periodsPerYear": 252, "riskFreeRateAnnual": 0}
```

## Credits

The formulas are standard textbook definitions implemented with the Python standard library. The idea was inspired by the educational repository [51bodila/quant-trading-math](https://github.com/51bodila/quant-trading-math) (MIT license); no code from it is copied and it is not used as a dependency.


---
**Hosted version:** [Apify Store](https://apify.com/chun_yung_lo/sharpe-ratio-calculator) · **Docs:** [https://chunyunglo.github.io/afw-tools/sharpe-ratio-calculator/](https://chunyunglo.github.io/afw-tools/sharpe-ratio-calculator/)
