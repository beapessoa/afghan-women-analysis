"""Weighted percentages and rates with a 95% interval that respects the survey design.

The interval comes from a cluster bootstrap: whole clusters (the sampled areas) are drawn
again with replacement within each stratum, as the pipeline plan asks ("reamostrando os
setores geográficos visitados"). Everything returned is aggregated.

    from src.estimates import wpercent, wrate
    wpercent(df, "married", weight="w", cluster="cl", strata="st")
    -> {"pct": 32.1, "lo": 30.4, "hi": 33.9, "n": 2140}
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def _cluster_sums(df: pd.DataFrame, num: pd.Series, den: pd.Series, cluster: str, strata: str | None):
    g = pd.DataFrame({"num": num, "den": den, "cl": df[cluster].to_numpy(),
                      "st": df[strata].to_numpy() if strata else 0})
    return g.groupby(["st", "cl"], sort=False)[["num", "den"]].sum().reset_index()


def _bootstrap(sums: pd.DataFrame, n_boot: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    out = np.empty(n_boot)
    groups = [s[["num", "den"]].to_numpy() for _, s in sums.groupby("st", sort=False)]
    for b in range(n_boot):
        num = den = 0.0
        for arr in groups:
            pick = arr[rng.integers(0, len(arr), len(arr))]
            num += pick[:, 0].sum()
            den += pick[:, 1].sum()
        out[b] = num / den if den > 0 else np.nan
    return out


def ratio(df: pd.DataFrame, num: pd.Series, den: pd.Series, cluster: str, strata: str | None = None,
          scale: float = 100.0, n_boot: int = 500, seed: int = 2026, digits: int = 1) -> dict:
    """sum(num) / sum(den) times `scale`, with a cluster-bootstrap 95% interval."""
    sums = _cluster_sums(df, num, den, cluster, strata)
    est = sums["num"].sum() / sums["den"].sum()
    boot = _bootstrap(sums, n_boot, seed)
    lo, hi = np.nanpercentile(boot, [2.5, 97.5])
    return {"est": round(scale * est, digits), "lo": round(scale * lo, digits), "hi": round(scale * hi, digits),
            "n": int((den > 0).sum())}


def wpercent(df: pd.DataFrame, flag: str, weight: str, cluster: str, strata: str | None = None,
             denom_factor: str | None = None, **kw) -> dict:
    """Weighted % of `flag` (0/1, NaN dropped). `denom_factor` multiplies the denominator's
    weights: DHS all-woman factor (awfactt / 100) to count never-married women back in."""
    d = df[df[flag].notna()]
    w = d[weight]
    den = w * (d[denom_factor] if denom_factor else 1.0)
    r = ratio(d, d[flag] * w, den, cluster, strata, **kw)
    return {"pct": r["est"], "lo": r["lo"], "hi": r["hi"], "n": r["n"]}
