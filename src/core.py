import math
import re

MAX_N = 100000
EPS = 1e-12

KEYS = ['totalReturn', 'cagr', 'averageReturn', 'annualizedVolatility', 'sharpeRatio',
        'sortinoRatio', 'maxDrawdown', 'calmarRatio', 'winRate', 'payoffRatio', 'kellyFraction']


def _parse_series(v):
    if isinstance(v, str):
        parts = [p for p in re.split(r'[,\s;]+', v.strip()) if p]
    elif isinstance(v, (list, tuple)):
        parts = list(v)
    else:
        raise ValueError('"series" must be a list of numbers or a comma separated string')
    if not parts:
        raise ValueError('"series" must not be empty')
    if len(parts) > MAX_N:
        raise ValueError(f'"series" has more than {MAX_N} values')
    out = []
    for x in parts:
        if isinstance(x, bool):
            raise ValueError('"series" must contain only numbers')
        try:
            f = float(x)
        except (TypeError, ValueError):
            raise ValueError(f'"series" contains a non-numeric value: {x!r}')
        if not math.isfinite(f):
            raise ValueError('"series" contains a non-finite value')
        out.append(f)
    return out


def _r(x):
    if x is None:
        return None
    return round(x, 6) + 0.0


def run(data: dict) -> list[dict]:
    if not isinstance(data, dict):
        raise ValueError('input must be an object')
    values = _parse_series(data.get('series'))
    stype = data.get('seriesType', 'returns')
    if stype not in ('returns', 'prices'):
        raise ValueError('"seriesType" must be "returns" or "prices"')
    ppy = data.get('periodsPerYear', 252)
    if isinstance(ppy, bool) or not isinstance(ppy, (int, float)) or int(ppy) != ppy or not 1 <= ppy <= 100000:
        raise ValueError('"periodsPerYear" must be an integer between 1 and 100000')
    ppy = int(ppy)
    rf = data.get('riskFreeRateAnnual', 0)
    if isinstance(rf, bool) or not isinstance(rf, (int, float)) or not math.isfinite(rf) or not -1 <= rf <= 1:
        raise ValueError('"riskFreeRateAnnual" must be a number between -1 and 1')

    if stype == 'prices':
        if any(p <= 0 for p in values):
            raise ValueError('all prices must be greater than 0')
        returns = [values[i] / values[i - 1] - 1 for i in range(1, len(values))]
    else:
        if any(x <= -1 for x in values):
            raise ValueError('every return must be greater than -1 (i.e. -100%)')
        returns = values

    n = len(returns)
    row = {'status': 'ok', 'observations': n}
    for k in KEYS:
        row[k] = None
    row['warnings'] = ''
    if n < 2:
        row['status'] = 'insufficient_data'
        row['warnings'] = 'at least 2 returns (3 prices) are required'
        return [row]

    warnings = []
    mean = sum(returns) / n
    var = sum((x - mean) ** 2 for x in returns) / (n - 1)
    std = math.sqrt(var)
    rf_p = rf / ppy
    excess = [x - rf_p for x in returns]
    mean_ex = sum(excess) / n

    logs = [math.log1p(x) for x in returns]
    logsum = sum(logs)
    try:
        total = math.expm1(logsum)
    except OverflowError:
        total = None
    try:
        cagr = math.expm1(logsum * ppy / n)
    except OverflowError:
        cagr = None

    # max drawdown on the compounded equity curve (starting at 1)
    cum = 0.0
    peak = 0.0
    worst = 0.0
    for lg in logs:
        cum += lg
        if cum > peak:
            peak = cum
        dd = math.expm1(cum - peak)
        if dd < worst:
            worst = dd
    maxdd = max(0.0, -worst)

    sharpe = None
    if std < EPS:
        warnings.append('zero volatility: sharpeRatio unavailable')
    else:
        sharpe = mean_ex / std * math.sqrt(ppy)

    downside = math.sqrt(sum(min(x, 0.0) ** 2 for x in excess) / n)
    sortino = None
    if downside < EPS:
        warnings.append('no downside: sortinoRatio unavailable')
    else:
        sortino = mean_ex / downside * math.sqrt(ppy)

    calmar = None
    if maxdd > EPS and cagr is not None:
        calmar = cagr / maxdd
    elif maxdd <= EPS:
        warnings.append('no drawdown: calmarRatio unavailable')

    wins = [x for x in returns if x > 0]
    losses = [x for x in returns if x < 0]
    win_rate = len(wins) / n
    payoff = None
    kelly = None
    if wins and losses:
        p = len(wins) / (len(wins) + len(losses))
        payoff = (sum(wins) / len(wins)) / (-sum(losses) / len(losses))
        kelly = p - (1 - p) / payoff
    else:
        warnings.append('needs both winning and losing periods: payoffRatio and kellyFraction unavailable')

    row.update({
        'totalReturn': _r(total),
        'cagr': _r(cagr),
        'averageReturn': _r(mean),
        'annualizedVolatility': _r(std * math.sqrt(ppy)),
        'sharpeRatio': _r(sharpe),
        'sortinoRatio': _r(sortino),
        'maxDrawdown': _r(maxdd),
        'calmarRatio': _r(calmar),
        'winRate': _r(win_rate),
        'payoffRatio': _r(payoff),
        'kellyFraction': _r(kelly),
        'warnings': '; '.join(warnings),
    })
    return [row]
