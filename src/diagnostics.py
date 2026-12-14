"""Stage 2 checks of a theme's items, always with the survey weight.

The four checks of the pipeline plan (docs/pipeline_plano.md, Etapa 2), by survey:

- prevalence: weighted % "yes" of each item (ordinal items: % at or above each level);
  below 5% or above 95% the item hardly separates women;
- coherence: weighted correlation between items (phi), item-rest correlation, Cronbach's
  alpha (equal to KR-20 for 0/1 items) and weighted odds ratios between pairs of items,
  which do not depend on how common each item is;
- one dimension: eigenvalues of the correlation matrix (a quick factor check);
- order: ranking of the items from most to least common, and its Spearman correlation
  between surveys (a change of order is a sign of DIF).

Everything returned is aggregated (one row per item, pair or survey), never one row per
woman, so the tables can be printed and saved under reports/.

    from src.diagnostics import diagnose
    out = diagnose(wide, items, weight="weight", group="survey")
"""

from __future__ import annotations

from itertools import combinations

import numpy as np
import pandas as pd
from scipy.stats import spearmanr


def wmean(x: pd.Series, w: pd.Series) -> float:
    ok = x.notna() & w.notna()
    return float(np.average(x[ok], weights=w[ok])) if ok.any() else np.nan


def wcov(X: np.ndarray, w: np.ndarray) -> np.ndarray:
    """Weighted covariance matrix of the columns of X (no missing values)."""
    w = w / w.sum()
    Xc = X - w @ X
    return (Xc * w[:, None]).T @ Xc


def wcorr(X: np.ndarray, w: np.ndarray) -> np.ndarray:
    c = wcov(X, w)
    sd = np.sqrt(np.diag(c))
    return c / np.outer(sd, sd)


def cronbach_alpha(X: np.ndarray, w: np.ndarray) -> float:
    """Weighted alpha; with 0/1 items it equals KR-20."""
    k = X.shape[1]
    c = wcov(X, w)
    return float(k / (k - 1) * (1 - np.trace(c) / c.sum()))


def weighted_odds_ratio(a: pd.Series, b: pd.Series, w: pd.Series) -> float:
    """Odds ratio of two 0/1 items from the weighted 2x2 table."""
    t = pd.crosstab(a, b, values=w, aggfunc="sum").reindex(index=[0, 1], columns=[0, 1]).fillna(0)
    num, den = t.loc[1, 1] * t.loc[0, 0], t.loc[1, 0] * t.loc[0, 1]
    return float(num / den) if den > 0 else np.inf


def levels(wide: pd.DataFrame, items: list[str]) -> pd.DataFrame:
    """0/1 version of every item: ordinal items become one column per level (item>=k)."""
    out = {}
    for item in items:
        x = wide[item]
        top = int(np.nanmax(x)) if x.notna().any() else 1
        if top <= 1:
            out[item] = x
        else:
            for k in range(1, top + 1):
                out[f"{item}>={k}"] = (x >= k).astype(float).where(x.notna())
    return pd.DataFrame(out, index=wide.index)


def prevalence(wide: pd.DataFrame, items: list[str], weight: str, group: str) -> pd.DataFrame:
    bins = levels(wide, items)
    rows = []
    for g, sub in wide.groupby(group, sort=False):
        b = bins.loc[sub.index]
        for col in b.columns:
            pct = 100 * wmean(b[col], sub[weight])
            rows.append({group: g, "item": col, "n": int(b[col].notna().sum()), "prev_pct": round(pct, 1),
                         "fora_5_95": not (5 <= pct <= 95)})
    return pd.DataFrame(rows)


def coherence(wide: pd.DataFrame, items: list[str], weight: str, group: str):
    """Per group: correlation matrix, item-rest correlations, alpha and pairwise odds ratios.
    Uses the women who have every item (listwise)."""
    corr, itemrest, summary, odds = {}, [], [], []
    bins = levels(wide, items)
    for g, sub in wide.groupby(group, sort=False):
        d = sub.dropna(subset=items)
        X, w = d[items].to_numpy(float), d[weight].to_numpy(float)
        R = wcorr(X, w)
        corr[g] = pd.DataFrame(R, index=items, columns=items).round(3)
        total = X.sum(axis=1)
        for j, item in enumerate(items):
            rest = total - X[:, j]
            r = wcorr(np.column_stack([X[:, j], rest]), w)[0, 1]
            itemrest.append({group: g, "item": item, "item_resto": round(float(r), 3)})
        eig = np.sort(np.linalg.eigvalsh(R))[::-1]
        summary.append({
            group: g, "n_completo": len(d), "alfa_kr20": round(cronbach_alpha(X, w), 3),
            "corr_media": round(float(R[np.triu_indices(len(items), 1)].mean()), 3),
            "autovalor_1": round(float(eig[0]), 2), "autovalor_2": round(float(eig[1]), 2),
            "var_1o_fator_pct": round(float(100 * eig[0] / eig.sum()), 1),
        })
        b = bins.loc[d.index]
        bin_items = [c for c in b.columns if not c.endswith(">=2")]  # one binary per item
        for a, c in combinations(bin_items, 2):
            odds.append({group: g, "par": f"{a} × {c}",
                         "razao_chances": round(weighted_odds_ratio(b[a], b[c], d[weight]), 2)})
    return corr, pd.DataFrame(itemrest), pd.DataFrame(summary), pd.DataFrame(odds)


def order(prev: pd.DataFrame, group: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Ranking of the items (1 = most common) by group, and Spearman between groups."""
    piv = prev.pivot(index="item", columns=group, values="prev_pct")
    groups = list(dict.fromkeys(prev[group]))
    piv = piv[groups]
    ranks = piv.rank(ascending=False).astype(int)
    pairs = []
    for a, b in combinations(groups, 2):
        rho = spearmanr(piv[a], piv[b]).statistic
        pairs.append({"par": f"{a} × {b}", "spearman": round(float(rho), 2),
                      "mesma_ordem": bool((ranks[a] == ranks[b]).all())})
    return ranks, pd.DataFrame(pairs)


def diagnose(wide: pd.DataFrame, items: list[str], weight: str = "weight", group: str = "survey") -> dict:
    """All four checks. `wide` has one row per woman, the items, the weight and the group."""
    prev = prevalence(wide, items, weight, group)
    corr, itemrest, summary, odds = coherence(wide, items, weight, group)
    ranks, rank_pairs = order(prev, group)
    return {"prevalencia": prev, "correlacao": corr, "item_resto": itemrest, "resumo": summary,
            "razao_chances": odds, "ordem": ranks, "ordem_pares": rank_pairs}
