"""Marriage timing models: person-period data, a weighted Poisson rate regression with a
cluster bootstrap, and weighted Kaplan-Meier curves. Everything returned is aggregated
(coefficients, rates, curves); the person-period table stays in memory.

Dates are century-month codes (CMC). In MICS6 they are Shamsi months with base 1200:
cmc = (year - 1200) * 12 + month, so Sunbula 1400 (late August 2021) is 2406.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

NEVER = 10**9  # "marriage month" for never-married women


def person_periods(df: pd.DataFrame, start: int, end: int, age_min: int, age_max: int,
                   birth: str = "WDOB", marriage: str = "marriage_cmc", interview: str = "WDOI",
                   period_start: int | None = None, keep: list[str] = ()) -> pd.DataFrame:
    """One row per woman x 12-month period x single year of age with the months she spent
    single and aged `age_min`-`age_max` between months `start` and `end` (inclusive), and
    whether she married in that time. Periods are counted in years from `period_start`
    (default `start`). Months from the interview on are not observed."""
    period_start = start if period_start is None else period_start
    b = df[birth].to_numpy()
    m = df[marriage].fillna(NEVER).to_numpy()
    last = df[interview].to_numpy() - 1
    parts = []
    for month in range(start, end + 1):
        age = (month - b) // 12
        at_risk = (age >= age_min) & (age <= age_max) & (month <= m) & (month <= last)
        if not at_risk.any():
            continue
        idx = np.flatnonzero(at_risk)
        parts.append(pd.DataFrame({"row": idx, "period": (month - period_start) // 12, "age": age[idx].astype(int),
                                   "months": 1, "event": (m[idx] == month).astype(int)}))
    pp = pd.concat(parts).groupby(["row", "period", "age"], as_index=False)[["months", "event"]].sum()
    extra = df.reset_index(drop=True)[list(keep)]
    return pp.join(extra, on="row")


def design(pp: pd.DataFrame, numeric: list[str], categorical: dict[str, str],
           interactions: list[tuple[str, str]] = ()) -> pd.DataFrame:
    """Model matrix: numeric columns as they are, categorical columns as dummies with the given
    reference level dropped, and products for the interactions (names of columns already in it)."""
    X = pp[numeric].astype(float).copy()
    for col, ref in categorical.items():
        v = pp[col]
        if pd.api.types.is_numeric_dtype(v):
            v = v.astype("Int64")  # 15.0 -> "15"
        d = pd.get_dummies(v.astype(str), prefix=col, dtype=float)
        X = X.join(d.drop(columns=f"{col}_{ref}"))
    for a, b in interactions:
        X[f"{a} x {b}"] = X[a] * X[b]
    return X


def _fit(X: np.ndarray, rate: np.ndarray, weight: np.ndarray, start: np.ndarray | None = None,
         max_iter: int = 50, tol: float = 1e-9) -> np.ndarray:
    """Weighted Poisson regression by Newton-Raphson (IRLS) with an intercept. Same estimates as
    an unpenalized PoissonRegressor, much faster; `start` warm-starts the bootstrap fits."""
    Xc = np.column_stack([np.ones(len(X)), X])
    b = np.zeros(Xc.shape[1]) if start is None else start.copy()
    if start is None:
        b[0] = np.log(np.average(rate, weights=weight))
    for _ in range(max_iter):
        mu = np.exp(np.clip(Xc @ b, -50, 50))
        grad = Xc.T @ (weight * (rate - mu))
        hess = (Xc * (weight * mu)[:, None]).T @ Xc
        step = np.linalg.lstsq(hess + 1e-10 * np.eye(len(b)), grad, rcond=None)[0]
        b += step
        if np.max(np.abs(step)) < tol:
            break
    return b


def rate_model(pp: pd.DataFrame, X: pd.DataFrame, weight: str, cluster: str, strata: str | None,
               n_boot: int = 200, seed: int = 2026) -> pd.DataFrame:
    """Weighted Poisson regression of marriages per month at risk (rate = event / months,
    weight = months x survey weight). Returns rate ratios exp(b) with cluster-bootstrap 95%
    intervals (clusters drawn with replacement within strata)."""
    rate = (pp["event"] / pp["months"]).to_numpy()
    base_w = (pp["months"] * pp[weight]).to_numpy()
    Xv = X.to_numpy()
    coef = _fit(Xv, rate, base_w)
    rng = np.random.default_rng(seed)
    cl = pp[cluster].to_numpy()
    st = pp[strata].to_numpy() if strata else np.zeros(len(pp))
    unit = pd.MultiIndex.from_arrays([st, cl])
    codes, uniq = pd.factorize(unit)  # one code per cluster (within stratum)
    strata_of = pd.factorize(uniq.get_level_values(0))[0]
    by_stratum = [np.flatnonzero(strata_of == s) for s in range(strata_of.max() + 1)]
    boots = []
    for _ in range(n_boot):
        mult = np.zeros(len(uniq))
        for units in by_stratum:  # draw clusters with replacement within each stratum
            np.add.at(mult, rng.choice(units, size=len(units), replace=True), 1)
        boots.append(_fit(Xv, rate, base_w * mult[codes], start=coef))
    boots = np.array(boots)
    names = ["(base, por mês)"] + list(X.columns)
    lo, hi = np.percentile(boots, [2.5, 97.5], axis=0)
    out = pd.DataFrame({"termo": names, "razao_taxas": np.exp(coef), "lo": np.exp(lo), "hi": np.exp(hi)}).round(3)
    out.attrs["coef"] = pd.Series(coef, index=names)
    out.attrs["draws"] = pd.DataFrame(boots, columns=names)  # bootstrap coefficients, for combinations
    return out


def combine(result: pd.DataFrame, terms: list[str]) -> dict:
    """Rate ratio of a sum of coefficients (e.g. post + post x poor), with its bootstrap interval."""
    est = np.exp(result.attrs["coef"][terms].sum())
    draws = np.exp(result.attrs["draws"][terms].sum(axis=1))
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return {"razao_taxas": round(est, 3), "lo": round(lo, 3), "hi": round(hi, 3)}


def km_curve(time: np.ndarray, event: np.ndarray, weight: np.ndarray, grid: np.ndarray) -> np.ndarray:
    """Weighted Kaplan-Meier: share who had the event by each time in `grid` (same unit as
    `time`). `time` is the event time, or the censoring time when `event` is 0."""
    order = np.argsort(time)
    t, e, w = time[order], event[order], weight[order]
    uniq = np.unique(t[e == 1])
    at_risk_total = w.sum()
    surv, s, i = {}, 1.0, 0
    cum_w = np.r_[0, np.cumsum(w)]
    for u in uniq:
        left = np.searchsorted(t, u, side="left")
        right = np.searchsorted(t, u, side="right")
        at_risk = at_risk_total - cum_w[left]
        d = w[left:right][e[left:right] == 1].sum()
        s *= 1 - d / at_risk
        surv[u] = s
    keys = np.array(list(surv))
    vals = np.array(list(surv.values()))
    out = []
    for g in grid:
        k = np.searchsorted(keys, g, side="right") - 1
        out.append(1 - (vals[k] if k >= 0 else 1.0))
    return 100 * np.array(out)
