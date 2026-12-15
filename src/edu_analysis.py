"""Descriptive analysis of education across MICS4 2010-11, AfDHS 2015, and MICS6 2022-23.

All public functions return aggregated tables only (weighted percentages, unweighted counts,
and 95% stratified cluster bootstrap confidence intervals). Individual microdata rows are
never printed or written to disk.

Survey weights & design:
- Roster: MICS4/MICS6 `hhweight` (matched to `hh` via HH1+HH2; MICS4 `stratum` merged from `hh`),
  AfDHS 2015 `hv005 / 1e6` restricted to completed households (`hv015 == 1`) and de jure
  members (`hv102 == 1`).
- Women: `data/processed/mulheres.parquet` + `respostas.parquet` (`wmweight` in MICS,
  `v005 / 1e6` in AfDHS 2015).
- Uncertainty: stratified cluster bootstrap (`N_BOOT = 200`, fixed seed), resampling clusters
  (PSUs) with replacement within each stratum. People are never resampled independently.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

try:
    from .harmonize import PROVINCES, _province
    from .load import load_dhs, load_mics4, load_mics6
    from .recipes import ORDINAL_EDU_LABELS, PROCESSED_DIR, SURVEY_ORDER
except ImportError:
    from harmonize import PROVINCES, _province
    from load import load_dhs, load_mics4, load_mics6
    from recipes import ORDINAL_EDU_LABELS, PROCESSED_DIR, SURVEY_ORDER

N_BOOT = 200
BOOT_SEED = 20260414
MIN_CELL_N = 25

EXCEPTION_PROVINCES = frozenset({
    "Balkh", "Kunduz", "Jawzjan", "Sar-e-Pul", "Faryab", "Daykundi",
})

# Warm-climate provinces (school year ~Sep-Jun vs cold-climate ~Mar-Dec)
WARM_PROVINCES = frozenset({
    "Kandahar", "Nangarhar", "Helmand", "Laghman", "Kunarha", "Nimroz", "Farah",
})

# Approximate Shamsi month (1..12) -> Gregorian month (1..12) and year offset (+0 or +1)
# Shamsi 1394 began on 21 Mar 2015 (Hamal=1). Most of month 1 falls in Apr, ..., month 9 (Qaws)
# falls in Nov/Dec 2015, month 10 (Jadi) mostly Jan 2016, month 11 (Dalwa) Jan/Feb 2016.
_SHAMSI_TO_GREG_MONTH = {
    1: (4, 0), 2: (5, 0), 3: (6, 0), 4: (7, 0), 5: (8, 0), 6: (9, 0),
    7: (10, 0), 8: (11, 0), 9: (12, 0), 10: (1, 1), 11: (2, 1), 12: (3, 1),
}

COHORT_STARTS = list(range(1950, 2000, 5))  # 1950-1954 through 1995-1999


@dataclass(frozen=True)
class BootstrapDesign:
    """Stratified cluster bootstrap replicate multiplicity matrix for one survey."""

    survey: str
    cluster_ids: np.ndarray        # unique cluster identifiers (length C)
    cluster_idx: np.ndarray        # integer 0..C-1 mapping each row to its cluster
    replicate_counts: np.ndarray   # shape (C, B), number of times cluster c is drawn in replicate b
    n_strata: int
    n_singleton_strata: int


def make_bootstrap_design(
    df: pd.DataFrame,
    survey: str,
    cluster_col: str = "cluster",
    stratum_col: str = "stratum",
    n_boot: int = N_BOOT,
    seed: int = BOOT_SEED,
) -> BootstrapDesign:
    """Build stratified cluster bootstrap replicate counts once per survey.

    Within each stratum h containing n_h clusters, draws n_h clusters with replacement
    in each of the B replicates. A singleton stratum (n_h == 1, e.g. MICS6 stratum 121
    in Paktika urban) deterministically draws its single cluster once per replicate.
    """
    # Derive deterministic per-survey seed so survey replicates are independent & reproducible
    survey_offset = SURVEY_ORDER.index(survey) * 10_000 if survey in SURVEY_ORDER else 99_000
    rng = np.random.default_rng(seed + survey_offset)

    # Map each row to a 0..C-1 cluster index; pair (stratum, cluster) ensures uniqueness
    pairs = df[[stratum_col, cluster_col]].copy()
    pairs["_c_key"] = pairs[stratum_col].astype(str) + "__" + pairs[cluster_col].astype(str)
    codes, uniques = pd.factorize(pairs["_c_key"], sort=True)
    n_clusters = len(uniques)

    # Extract stratum for each unique cluster
    first_pos = np.empty(n_clusters, dtype=int)
    # Factorize preserves first occurrence; use groupby on cluster index
    c_strata = pd.Series(pairs[stratum_col].to_numpy()).groupby(codes).first().to_numpy()

    counts = np.zeros((n_clusters, n_boot), dtype=np.float64)
    unique_strata = pd.unique(c_strata)
    n_singleton = 0
    for st in unique_strata:
        c_in_h = np.flatnonzero(c_strata == st)
        n_h = len(c_in_h)
        if n_h == 1:
            n_singleton += 1
            counts[c_in_h[0], :] = 1.0
        else:
            draws = rng.integers(0, n_h, size=(n_boot, n_h))
            for b in range(n_boot):
                counts[c_in_h, b] = np.bincount(draws[b], minlength=n_h)

    return BootstrapDesign(
        survey=survey,
        cluster_ids=uniques.to_numpy(),
        cluster_idx=codes,
        replicate_counts=counts,
        n_strata=len(unique_strata),
        n_singleton_strata=n_singleton,
    )


def _cluster_sums(
    cluster_idx: np.ndarray,
    n_clusters: int,
    values: np.ndarray,
) -> np.ndarray:
    """Fast cluster-level sum of a 1-D float array."""
    return np.bincount(cluster_idx, weights=values, minlength=n_clusters)


def boot_weighted_prop(
    y: np.ndarray,
    w: np.ndarray,
    mask: np.ndarray,
    design: BootstrapDesign,
    scale: float = 100.0,
) -> tuple[int, float, float, float, np.ndarray]:
    """Weighted proportion (or mean) and 95% stratified cluster bootstrap CI.

    Returns (n_unweighted, point_est, ci_low, ci_high, boot_replicates).
    """
    valid = mask & np.isfinite(y) & np.isfinite(w) & (w > 0)
    n = int(valid.sum())
    if n == 0:
        return 0, np.nan, np.nan, np.nan, np.full(design.replicate_counts.shape[1], np.nan)

    cidx = design.cluster_idx[valid]
    yv = y[valid]
    wv = w[valid]
    n_c = len(design.cluster_ids)

    num_c = _cluster_sums(cidx, n_c, yv * wv)
    den_c = _cluster_sums(cidx, n_c, wv)

    den_tot = den_c.sum()
    est = scale * (num_c.sum() / den_tot) if den_tot > 0 else np.nan

    boot_num = design.replicate_counts.T @ num_c
    boot_den = design.replicate_counts.T @ den_c
    with np.errstate(divide="ignore", invalid="ignore"):
        reps = np.where(boot_den > 0, scale * (boot_num / boot_den), np.nan)

    if np.all(np.isnan(reps)):
        lo, hi = np.nan, np.nan
    else:
        lo, hi = np.nanpercentile(reps, [2.5, 97.5])
    return n, float(est), float(lo), float(hi), reps


def boot_ci_from_reps(est: float, reps: np.ndarray) -> tuple[float, float, float]:
    """Return (point_est, ci_low, ci_high) from an already-computed replicate vector."""
    if np.isnan(est) or np.all(np.isnan(reps)):
        return np.nan, np.nan, np.nan
    lo, hi = np.nanpercentile(reps, [2.5, 97.5])
    return float(est), float(lo), float(hi)


# ---------------------------------------------------------------------------
# Harmonized roster loading (both sexes, all 3 surveys)


def _att_flag(
    freq: pd.Series,
    level: pd.Series,
    never: pd.Series | None,
    freq_sim: set[float],
    freq_nao: set[float],
    level_sim: set[float],
    level_nao: set[float],
) -> pd.Series:
    """School attendance (primary+ = 1, none/ECE = 0, missing = NaN)."""
    out = pd.Series(np.nan, index=freq.index, dtype=float)
    if never is not None:
        out[never] = 0.0
    out[freq.isin(freq_nao)] = 0.0
    out[freq.isin(freq_sim) & level.isin(level_nao)] = 0.0
    out[freq.isin(freq_sim) & level.isin(level_sim)] = 1.0
    return out


def load_full_roster() -> dict[str, pd.DataFrame]:
    """Load harmonized household roster (both sexes) for all 3 surveys.

    Returns dict[survey_name -> DataFrame] with standardized columns:
    cluster, stratum, peso, sexo (1=M, 2=F), idade, schage, urban (1/0), province,
    interview_year_greg, interview_month_greg, birth_year_greg,
    ever_attended (0/1), completed_6plus (0/1),
    att_cur (0/1), att_cur_no_isl (0/1), att_prev (0/1),
    level_cur (int/NaN), level_prev (int/NaN).
    """
    out: dict[str, pd.DataFrame] = {}

    # --- 1. MICS4 2010-11 ---
    m4hh, _ = load_mics4("hh", columns=["HH1", "HH2", "stratum", "hhweight"])
    m4_cols = [
        "HH1", "HH2", "HL1", "HL4", "HL6", "schage", "HH6", "province",
        "HH5M", "HH5Y", "hhweight",
        "ED3", "ED4A", "ED4B", "ED5", "ED6A", "ED7", "ED8A",
    ]
    m4, m4_meta = load_mics4("hl", columns=m4_cols)
    m4 = m4.merge(
        m4hh[["HH1", "HH2", "stratum", "hhweight"]],
        on=["HH1", "HH2"],
        how="left",
        validate="many_to_one",
        suffixes=("", "_hh"),
    )
    if m4["stratum"].isna().any():
        raise ValueError("MICS4 hl->hh merge produced missing strata")

    idade4 = m4["HL6"].where(m4["HL6"] < 98).astype(float)
    # 95 is top-coded '95+', exclude from exact birth-year calculation
    idade4_exata = m4["HL6"].where(m4["HL6"] < 95).astype(float)
    never4 = m4["ED3"] == 2
    ever4 = pd.Series(np.nan, index=m4.index, dtype=float)
    ever4[never4 | (m4["ED4A"] == 0)] = 0.0
    ever4[m4["ED4A"].isin([1, 2, 3])] = 1.0

    anos4 = pd.Series(np.nan, index=m4.index, dtype=float)
    anos4[ever4 == 0.0] = 0.0
    s4 = m4["ED4B"].astype(float)
    ok4 = (ever4 == 1.0) & s4.notna() & ~s4.isin([97, 98, 99])
    anos4[ok4] = s4[ok4]
    comp6_4 = (anos4 >= 6).astype(float).where(anos4.notna())

    att_cur4 = _att_flag(m4["ED5"], m4["ED6A"], never4, {1}, {2}, {1, 2, 3}, {0})
    att_prev4 = _att_flag(m4["ED7"], m4["ED8A"], never4, {1}, {2}, {1, 2, 3}, {0})

    out["MICS4 2010-11"] = pd.DataFrame({
        "survey": "MICS4 2010-11",
        "cluster": m4["HH1"].astype(int),
        "stratum": m4["stratum"].astype(int),
        "peso": m4["hhweight_hh"].astype(float),
        "sexo": m4["HL4"].where(m4["HL4"].isin([1, 2])).astype(float),
        "idade": idade4,
        "idade_exata": idade4_exata,
        "schage": m4["schage"].where(m4["schage"] < 95).astype(float),
        "urban": np.where(m4["HH6"] == 1, 1.0, np.where(m4["HH6"] == 2, 0.0, np.nan)),
        "province": _province(m4["province"], m4_meta.variable_value_labels["province"]),
        "interview_year_greg": m4["HH5Y"].astype(float),
        "interview_month_greg": m4["HH5M"].astype(float),
        "birth_year_greg": m4["HH5Y"].astype(float) - idade4_exata,
        "ever_attended": ever4,
        "completed_6plus": comp6_4,
        "att_cur": att_cur4,
        "att_cur_no_isl": att_cur4,
        "att_prev": att_prev4,
        "level_cur": m4["ED6A"].where(m4["ED5"] == 1).astype(float),
        "level_prev": m4["ED8A"].where(m4["ED7"] == 1).astype(float),
    })

    # --- 2. AfDHS 2015 ---
    d_cols = [
        "hv001", "hv002", "hvidx", "hv005", "hv006", "hv007", "hv015",
        "hv021", "hv022", "hv024", "hv025",
        "hv102", "hv104", "hv105", "hv106", "hv108", "hv121", "hv122",
    ]
    dhs, d_meta = load_dhs("PR", columns=d_cols)
    dhs = dhs[(dhs["hv015"] == 1) & (dhs["hv102"] == 1)].reset_index(drop=True)

    idade_d = dhs["hv105"].where(dhs["hv105"] < 98).astype(float)
    idade_d_exata = dhs["hv105"].where(dhs["hv105"] < 95).astype(float)

    # Convert Shamsi interview date (1394, month 1..11) to approximate Gregorian year & month
    greg_m = dhs["hv006"].map(lambda m: _SHAMSI_TO_GREG_MONTH.get(int(m), (np.nan, 0))[0] if pd.notna(m) else np.nan)
    greg_y_off = dhs["hv006"].map(lambda m: _SHAMSI_TO_GREG_MONTH.get(int(m), (np.nan, 0))[1] if pd.notna(m) else np.nan)
    greg_y = dhs["hv007"].astype(float) + 621.0 + greg_y_off

    # For adults 20+: hv106 matches recipes.py; for children 7-12, hv106 excludes grade 1 currently attending
    ever_d_stock = pd.Series(np.nan, index=dhs.index, dtype=float)
    ever_d_stock[dhs["hv106"] == 0] = 0.0
    ever_d_stock[dhs["hv106"].isin([1, 2, 3])] = 1.0

    # For children (G9): count current primary+ attendance in hv121/hv122 as ever attended too
    att_cur_d = _att_flag(dhs["hv121"], dhs["hv122"], None, {2}, {0}, {1, 2, 3}, {0})
    ever_d = ever_d_stock.copy()
    ever_d[att_cur_d == 1.0] = 1.0

    anos_d = pd.Series(np.nan, index=dhs.index, dtype=float)
    anos_d[ever_d_stock == 0.0] = 0.0
    sd = dhs["hv108"].astype(float)
    ok_d = (ever_d_stock == 1.0) & sd.notna() & ~sd.isin([97, 98, 99])
    anos_d[ok_d] = sd[ok_d]
    comp6_d = (anos_d >= 6).astype(float).where(anos_d.notna())

    out["AfDHS 2015"] = pd.DataFrame({
        "survey": "AfDHS 2015",
        "cluster": dhs["hv021"].astype(int),
        "stratum": dhs["hv022"].astype(int),
        "peso": dhs["hv005"].astype(float) / 1e6,
        "sexo": dhs["hv104"].where(dhs["hv104"].isin([1, 2])).astype(float),
        "idade": idade_d,
        "idade_exata": idade_d_exata,
        "schage": np.nan,
        "urban": np.where(dhs["hv025"] == 1, 1.0, np.where(dhs["hv025"] == 2, 0.0, np.nan)),
        "province": _province(dhs["hv024"], d_meta.variable_value_labels["hv024"]),
        "interview_year_greg": greg_y.astype(float),
        "interview_month_greg": greg_m.astype(float),
        "birth_year_greg": greg_y.astype(float) - idade_d_exata,
        "ever_attended": ever_d,
        "ever_attended_stock": ever_d_stock,
        "completed_6plus": comp6_d,
        "att_cur": att_cur_d,
        "att_cur_no_isl": att_cur_d,
        "att_prev": np.nan,
        "level_cur": dhs["hv122"].where(dhs["hv121"] == 2).astype(float),
        "level_prev": np.nan,
    })

    # --- 3. MICS6 2022-23 ---
    m6hh, _ = load_mics6("hh", columns=["HH1", "HH2", "hhweight"])
    m6_cols = [
        "HH1", "HH2", "HL1", "HL4", "HL6", "schage", "HH6", "HH7",
        "HH5M_G", "HH5Y_G", "hhweight", "stratum",
        "ED4", "ED5A", "ED5B", "ED6", "ED9", "ED10A", "ED10B", "ED11", "ED15", "ED16A",
    ]
    m6, m6_meta = load_mics6("hl", columns=m6_cols)
    m6 = m6.merge(
        m6hh[["HH1", "HH2", "hhweight"]],
        on=["HH1", "HH2"],
        how="left",
        validate="many_to_one",
        suffixes=("", "_hh"),
    )

    idade6 = m6["HL6"].where(m6["HL6"] < 98).astype(float)
    idade6_exata = m6["HL6"].where(m6["HL6"] < 95).astype(float)
    never6 = m6["ED4"] == 2

    ever6 = pd.Series(np.nan, index=m6.index, dtype=float)
    ever6[never6 | (m6["ED5A"] == 0)] = 0.0
    ever6[m6["ED5A"].isin([1, 2, 3, 4, 5])] = 1.0

    anos6 = pd.Series(np.nan, index=m6.index, dtype=float)
    anos6[ever6 == 0.0] = 0.0
    s6 = m6["ED5B"].astype(float)
    ok6 = (ever6 == 1.0) & s6.notna() & ~s6.isin([98, 99]) & m6["ED6"].isin([1, 2])
    anos6[ok6] = s6[ok6] - (m6.loc[ok6, "ED6"] == 2).astype(float)
    comp6_6 = (anos6 >= 6).astype(float).where(anos6.notna())

    att_cur6 = _att_flag(m6["ED9"], m6["ED10A"], never6, {1}, {2}, {1, 2, 3, 4, 5}, {0})
    att_cur6_no_isl = _att_flag(m6["ED9"], m6["ED10A"], never6, {1}, {2}, {1, 2, 3, 4}, {0, 5})
    att_prev6 = _att_flag(m6["ED15"], m6["ED16A"], never6, {1}, {2}, {1, 2, 3, 4, 5}, {0})

    out["MICS6 2022-23"] = pd.DataFrame({
        "survey": "MICS6 2022-23",
        "cluster": m6["HH1"].astype(int),
        "stratum": m6["stratum"].astype(int),
        "peso": m6["hhweight_hh"].astype(float),
        "sexo": m6["HL4"].where(m6["HL4"].isin([1, 2])).astype(float),
        "idade": idade6,
        "idade_exata": idade6_exata,
        "schage": m6["schage"].where(m6["schage"] < 95).astype(float),
        "urban": np.where(m6["HH6"] == 1, 1.0, np.where(m6["HH6"] == 2, 0.0, np.nan)),
        "province": _province(m6["HH7"], m6_meta.variable_value_labels["HH7"]),
        "interview_year_greg": m6["HH5Y_G"].astype(float),
        "interview_month_greg": m6["HH5M_G"].astype(float),
        "birth_year_greg": m6["HH5Y_G"].astype(float) - idade6_exata,
        "ever_attended": ever6,
        "completed_6plus": comp6_6,
        "att_cur": att_cur6,
        "att_cur_no_isl": att_cur6_no_isl,
        "att_prev": att_prev6,
        "level_cur": m6["ED10A"].where(m6["ED9"] == 1).astype(float),
        "level_prev": m6["ED16A"].where(m6["ED15"] == 1).astype(float),
    })

    # Ensure MICS4 & MICS6 also have ever_attended_stock alias
    out["MICS4 2010-11"]["ever_attended_stock"] = out["MICS4 2010-11"]["ever_attended"]
    out["MICS6 2022-23"]["ever_attended_stock"] = out["MICS6 2022-23"]["ever_attended"]
    return out


def build_roster_designs(rosters: dict[str, pd.DataFrame]) -> dict[str, BootstrapDesign]:
    """Build stratified cluster bootstrap designs for the 3 survey rosters."""
    return {s: make_bootstrap_design(rosters[s], s) for s in SURVEY_ORDER}


# ---------------------------------------------------------------------------
# G1 & G2: Birth cohorts (age 20+) and gender gap


def compute_g1_g2(
    rosters: dict[str, pd.DataFrame],
    designs: dict[str, BootstrapDesign],
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """G1 (cohort stock, 20+) and G2 (female - male difference by cohort)."""
    g1_rows: list[dict] = []
    g2_rows: list[dict] = []

    # Last complete 5-year cohort for age 20+ in each survey (all 5 birth years observed):
    # MICS4 (2010-11): 1985-1989 (1990-94 only observes 1990-91)
    # AfDHS 2015 (2015-16): 1990-1994 (1995-99 only observes 1995-96)
    # MICS6 (2022-23): 1995-1999 (2000-04 only observes 2000-03)
    max_complete_start = {
        "MICS4 2010-11": 1985,
        "AfDHS 2015": 1990,
        "MICS6 2022-23": 1995,
    }

    indicators = [
        ("ja_frequentou", "ever_attended_stock", "Já frequentou escola (primário+)"),
        ("seis_anos_mais", "completed_6plus", "6+ anos de estudo completos"),
    ]

    for survey in SURVEY_ORDER:
        df = rosters[survey]
        des = designs[survey]
        w = df["peso"].to_numpy()
        age = df["idade_exata"].to_numpy()
        sex = df["sexo"].to_numpy()
        byear = df["birth_year_greg"].to_numpy()
        adult = np.isfinite(age) & (age >= 20)

        for ind_key, col, ind_lbl in indicators:
            y = df[col].to_numpy()
            for start in COHORT_STARTS:
                end = start + 4
                coorte_lbl = f"{start}-{end}"
                completa = start <= max_complete_start[survey]
                in_c = adult & (byear >= start) & (byear <= end)

                sex_res = {}
                for sex_val, sex_lbl in [(2, "Mulheres"), (1, "Homens")]:
                    mask = in_c & (sex == sex_val)
                    n, est, lo, hi, reps = boot_weighted_prop(y, w, mask, des)
                    sex_res[sex_val] = (n, est, reps)
                    if n == 0:
                        continue
                    g1_rows.append({
                        "pesquisa": survey,
                        "grupo": f"{ind_key}|{sex_lbl}|{coorte_lbl}",
                        "indicador": ind_key,
                        "indicador_rotulo": ind_lbl,
                        "sexo": sex_lbl,
                        "coorte": coorte_lbl,
                        "coorte_inicio": start,
                        "coorte_completa": completa,
                        "n_nao_ponderado": n,
                        "n_menor_25": n < MIN_CELL_N,
                        "%_ponderado": round(est, 2) if np.isfinite(est) else np.nan,
                        "ic_inf": round(lo, 2) if np.isfinite(lo) else np.nan,
                        "ic_sup": round(hi, 2) if np.isfinite(hi) else np.nan,
                    })

                nf, ef, rf = sex_res[2]
                nm, em, rm = sex_res[1]
                if nf > 0 and nm > 0:
                    diff_est, diff_lo, diff_hi = boot_ci_from_reps(ef - em, rf - rm)
                    ratio_est = ef / em if em > 0 else np.nan
                    with np.errstate(divide="ignore", invalid="ignore"):
                        ratio_reps = np.where(rm > 0, rf / rm, np.nan)
                    _, r_lo, r_hi = boot_ci_from_reps(ratio_est, ratio_reps)
                    g2_rows.append({
                        "pesquisa": survey,
                        "grupo": f"{ind_key}|{coorte_lbl}",
                        "indicador": ind_key,
                        "indicador_rotulo": ind_lbl,
                        "coorte": coorte_lbl,
                        "coorte_inicio": start,
                        "coorte_completa": completa,
                        "n_nao_ponderado": min(nf, nm),
                        "n_mulheres": nf,
                        "n_homens": nm,
                        "n_menor_25": min(nf, nm) < MIN_CELL_N,
                        "%_ponderado": round(diff_est, 2) if np.isfinite(diff_est) else np.nan,
                        "ic_inf": round(diff_lo, 2) if np.isfinite(diff_lo) else np.nan,
                        "ic_sup": round(diff_hi, 2) if np.isfinite(diff_hi) else np.nan,
                        "razao_f_m": round(ratio_est, 3) if np.isfinite(ratio_est) else np.nan,
                        "razao_ic_inf": round(r_lo, 3) if np.isfinite(r_lo) else np.nan,
                        "razao_ic_sup": round(r_hi, 3) if np.isfinite(r_hi) else np.nan,
                    })

    return pd.DataFrame(g1_rows), pd.DataFrame(g2_rows)


# ---------------------------------------------------------------------------
# G3: Current attendance by single age (6-18) and sex across all 3 surveys


def compute_g3(
    rosters: dict[str, pd.DataFrame],
    designs: dict[str, BootstrapDesign],
) -> pd.DataFrame:
    """G3: Current school attendance (primary+) by single age 6-18 and sex."""
    rows: list[dict] = []
    for survey in SURVEY_ORDER:
        df = rosters[survey]
        des = designs[survey]
        y = df["att_cur"].to_numpy()
        w = df["peso"].to_numpy()
        age = df["idade"].to_numpy()
        sex = df["sexo"].to_numpy()

        for sex_val, sex_lbl in [(2, "Meninas"), (1, "Meninos")]:
            for a in range(6, 19):
                mask = (sex == sex_val) & (age == a)
                n, est, lo, hi, _ = boot_weighted_prop(y, w, mask, des)
                rows.append({
                    "pesquisa": survey,
                    "grupo": f"{sex_lbl}|idade_{a}",
                    "sexo": sex_lbl,
                    "idade": a,
                    "n_nao_ponderado": n,
                    "n_menor_25": n < MIN_CELL_N,
                    "%_ponderado": round(est, 2) if np.isfinite(est) else np.nan,
                    "ic_inf": round(lo, 2) if np.isfinite(lo) else np.nan,
                    "ic_sup": round(hi, 2) if np.isfinite(hi) else np.nan,
                })
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# G4 & G5: Previous vs current school year by single age & sex (MICS6 & MICS4)
# plus level breakdown in MICS6 1401 for ages 13-18


def _compute_prev_cur_by_age(
    df: pd.DataFrame,
    des: BootstrapDesign,
    survey: str,
    prev_label: str,
    cur_label: str,
) -> pd.DataFrame:
    rows: list[dict] = []
    w = df["peso"].to_numpy()
    age = df["idade"].to_numpy()
    sex = df["sexo"].to_numpy()
    y_prev = df["att_prev"].to_numpy()
    y_cur = df["att_cur"].to_numpy()

    for sex_val, sex_lbl in [(2, "Meninas"), (1, "Meninos")]:
        for a in range(6, 19):
            mask = (sex == sex_val) & (age == a)
            for ano_lbl, y in [(prev_label, y_prev), (cur_label, y_cur)]:
                n, est, lo, hi, _ = boot_weighted_prop(y, w, mask, des)
                rows.append({
                    "pesquisa": survey,
                    "grupo": f"{sex_lbl}|{ano_lbl}|idade_{a}",
                    "sexo": sex_lbl,
                    "ano_letivo": ano_lbl,
                    "idade": a,
                    "n_nao_ponderado": n,
                    "n_menor_25": n < MIN_CELL_N,
                    "%_ponderado": round(est, 2) if np.isfinite(est) else np.nan,
                    "ic_inf": round(lo, 2) if np.isfinite(lo) else np.nan,
                    "ic_sup": round(hi, 2) if np.isfinite(hi) else np.nan,
                })
    return pd.DataFrame(rows)


def compute_g4(
    rosters: dict[str, pd.DataFrame],
    designs: dict[str, BootstrapDesign],
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """G4: MICS6 1400 vs 1401 by single age & sex + 1401 level breakdown for 13-18."""
    survey = "MICS6 2022-23"
    df = rosters[survey]
    des = designs[survey]

    by_age = _compute_prev_cur_by_age(df, des, survey, "1400 (anterior)", "1401 (corrente)")

    # Level breakdown for ages 13-18 in 1401 (both as % of total 13-18 and % of attending)
    level_specs = [
        ("Primário (1ª–6ª)", {1.0}),
        ("Secundário inferior (7ª–9ª)", {2.0}),
        ("Secundário superior (10ª–12ª)", {3.0}),
        ("Ensino islâmico formal", {5.0}),
        ("Superior / outro", {4.0}),
    ]
    w = df["peso"].to_numpy()
    age = df["idade"].to_numpy()
    sex = df["sexo"].to_numpy()
    att = df["att_cur"].to_numpy()
    lvl = df["level_cur"].to_numpy()
    in_exc = df["province"].isin(EXCEPTION_PROVINCES).to_numpy()

    lvl_rows: list[dict] = []
    for sex_val, sex_lbl in [(2, "Meninas"), (1, "Meninos")]:
        base_pop = (sex == sex_val) & (age >= 13) & (age <= 18) & np.isfinite(att)
        base_att = base_pop & (att == 1.0)
        for lvl_lbl, codes in level_specs:
            is_lvl = np.isin(lvl, list(codes)) & (att == 1.0)
            y_ind = is_lvl.astype(float)

            # % of total 13-18 population
            n_pop, est_pop, lo_pop, hi_pop, _ = boot_weighted_prop(y_ind, w, base_pop, des)
            # % of attending 13-18
            n_att, est_att, lo_att, hi_att, _ = boot_weighted_prop(y_ind, w, base_att, des)
            # Share living in the 6 exception provinces (among those attending this level)
            m_lvl = base_att & is_lvl
            n_lvl = int(m_lvl.sum())
            _, est_exc, _, _, _ = boot_weighted_prop(in_exc.astype(float), w, m_lvl, des)

            lvl_rows.append({
                "pesquisa": survey,
                "grupo": f"{sex_lbl}|{lvl_lbl}",
                "sexo": sex_lbl,
                "nivel_1401": lvl_lbl,
                "n_nao_ponderado": n_pop,
                "n_no_nivel": n_lvl,
                "n_menor_25": n_pop < MIN_CELL_N,
                "%_ponderado": round(est_pop, 2) if np.isfinite(est_pop) else np.nan,
                "ic_inf": round(lo_pop, 2) if np.isfinite(lo_pop) else np.nan,
                "ic_sup": round(hi_pop, 2) if np.isfinite(hi_pop) else np.nan,
                "pct_entre_frequentam": round(est_att, 2) if np.isfinite(est_att) else np.nan,
                "ic_inf_entre_frequentam": round(lo_att, 2) if np.isfinite(lo_att) else np.nan,
                "ic_sup_entre_frequentam": round(hi_att, 2) if np.isfinite(hi_att) else np.nan,
                "pct_nas_6_excecoes": round(est_exc, 1) if np.isfinite(est_exc) else np.nan,
            })

    return by_age, pd.DataFrame(lvl_rows)


def compute_g5(
    rosters: dict[str, pd.DataFrame],
    designs: dict[str, BootstrapDesign],
) -> pd.DataFrame:
    """G5: MICS4 placebo — previous school year (2008-09, ED7) vs current (2009-10, ED5)."""
    survey = "MICS4 2010-11"
    return _compute_prev_cur_by_age(
        rosters[survey], designs[survey], survey, "2008-09 (anterior)", "2009-10 (corrente)"
    )


# ---------------------------------------------------------------------------
# G6: Joint DiD / DDD estimation (with interactions + stratified cluster bootstrap
#     + analytical cluster-robust WLS cross-check)


def _joint_wls_ddd_check(
    df_m6: pd.DataFrame,
    df_m4: pd.DataFrame,
    control_kind: str,
) -> dict[str, tuple[float, float]]:
    """Fully saturated joint WLS linear probability model with interactions:

        Y = b0 + b1*post + b2*treat + b3*m6
            + b4*(post*treat) + b5*(post*m6) + b6*(treat*m6)
            + b7*(post*treat*m6) + e

    Clustered at (survey, cluster), weighted by household weight.
    Returns dict of key linear combinations -> (estimate_pp, cr1_se_pp).
    Because the model is fully saturated, coefficients equal exact weighted cell contrasts.
    """
    frames = []
    for s_flag, df in [(0.0, df_m4), (1.0, df_m6)]:
        age = df["idade"]
        sex = df["sexo"]
        is_treat = (sex == 2) & age.between(13, 18)
        if control_kind == "meninos_13_18":
            is_ctrl = (sex == 1) & age.between(13, 18)
        else:
            is_ctrl = (sex == 2) & age.between(7, 12)
        keep = is_treat | is_ctrl
        sub = df.loc[keep, ["cluster", "peso", "att_prev", "att_cur"]].copy()
        sub["treat"] = is_treat.loc[keep].astype(float).to_numpy()
        sub["m6"] = s_flag
        sub["cid"] = f"{int(s_flag)}_" + sub["cluster"].astype(str)

        for post_val, col in [(0.0, "att_prev"), (1.0, "att_cur")]:
            part = sub[["cid", "peso", "treat", "m6", col]].rename(columns={col: "y"}).dropna(subset=["y"])
            part["post"] = post_val
            frames.append(part)

    stacked = pd.concat(frames, ignore_index=True)
    p = stacked["post"].to_numpy()
    t = stacked["treat"].to_numpy()
    m = stacked["m6"].to_numpy()
    y = stacked["y"].to_numpy() * 100.0
    w = stacked["peso"].to_numpy()

    X = np.column_stack([
        np.ones(len(y)), p, t, m, p * t, p * m, t * m, p * t * m,
    ])
    XtW = X.T * w
    bread = np.linalg.inv(XtW @ X)
    beta = bread @ (XtW @ y)
    resid = y - X @ beta

    # Cluster-robust (CR1) meat matrix
    codes, _ = pd.factorize(stacked["cid"])
    n_c = int(codes.max()) + 1
    k = X.shape[1]
    scores = (X * (w * resid)[:, None])
    # Aggregate scores per cluster
    meat = np.zeros((k, k), dtype=np.float64)
    c_scores = np.zeros((n_c, k), dtype=np.float64)
    for j in range(k):
        c_scores[:, j] = np.bincount(codes, weights=scores[:, j], minlength=n_c)
    meat = c_scores.T @ c_scores
    n_obs = len(y)
    scale = (n_c / (n_c - 1)) * ((n_obs - 1) / (n_obs - k))
    vcov = scale * (bread @ meat @ bread)

    # Linear combinations:
    # DiD MICS4 = b4; DiD MICS6 = b4 + b7; DDD = b7
    def lincomb(vec: np.ndarray) -> tuple[float, float]:
        est = float(vec @ beta)
        se = float(np.sqrt(vec @ vcov @ vec))
        return est, se

    return {
        "did_mics4": lincomb(np.array([0, 0, 0, 0, 1, 0, 0, 0], float)),
        "did_mics6": lincomb(np.array([0, 0, 0, 0, 1, 0, 0, 1], float)),
        "ddd": lincomb(np.array([0, 0, 0, 0, 0, 0, 0, 1], float)),
    }


def compute_g6(
    rosters: dict[str, pd.DataFrame],
    designs: dict[str, BootstrapDesign],
) -> pd.DataFrame:
    """G6: Joint Difference-in-Differences & Triple-Difference for the secondary ban."""
    m6, d6 = rosters["MICS6 2022-23"], designs["MICS6 2022-23"]
    m4, d4 = rosters["MICS4 2010-11"], designs["MICS4 2010-11"]

    def group_delta(df: pd.DataFrame, des: BootstrapDesign, sex_val: int, lo: int, hi: int):
        mask = (df["sexo"].to_numpy() == sex_val) & (df["idade"].to_numpy() >= lo) & (df["idade"].to_numpy() <= hi)
        w = df["peso"].to_numpy()
        n0, e0, _, _, r0 = boot_weighted_prop(df["att_prev"].to_numpy(), w, mask, des)
        n1, e1, _, _, r1 = boot_weighted_prop(df["att_cur"].to_numpy(), w, mask, des)
        delta_est, delta_lo, delta_hi = boot_ci_from_reps(e1 - e0, r1 - r0)
        return {
            "n_prev": n0, "n_cur": n1,
            "prev_pct": e0, "cur_pct": e1,
            "delta": delta_est, "lo": delta_lo, "hi": delta_hi, "reps": r1 - r0,
        }

    # Treated group: girls 13-18
    t6 = group_delta(m6, d6, 2, 13, 18)
    t4 = group_delta(m4, d4, 2, 13, 18)

    rows: list[dict] = []
    specs = [
        ("meninos_13_18", "Controle: Meninos 13–18", 1, 13, 18),
        ("meninas_7_12", "Controle: Meninas 7–12", 2, 7, 12),
    ]

    for spec_key, spec_lbl, ctrl_sex, ctrl_lo, ctrl_hi in specs:
        c6 = group_delta(m6, d6, ctrl_sex, ctrl_lo, ctrl_hi)
        c4 = group_delta(m4, d4, ctrl_sex, ctrl_lo, ctrl_hi)

        # Joint bootstrap DiD & DDD (same replicate index b across groups within survey;
        # independent surveys across MICS6 & MICS4)
        did6_est, did6_lo, did6_hi = boot_ci_from_reps(t6["delta"] - c6["delta"], t6["reps"] - c6["reps"])
        did4_est, did4_lo, did4_hi = boot_ci_from_reps(t4["delta"] - c4["delta"], t4["reps"] - c4["reps"])
        ddd_reps = (t6["reps"] - c6["reps"]) - (t4["reps"] - c4["reps"])
        ddd_est, ddd_lo, ddd_hi = boot_ci_from_reps(did6_est - did4_est, ddd_reps)

        wls = _joint_wls_ddd_check(m6, m4, spec_key)

        entries = [
            ("MICS6 2022-23", "Δ Meninas 13–18 (1401−1400)", t6["n_cur"], t6["delta"], t6["lo"], t6["hi"], np.nan),
            ("MICS6 2022-23", f"Δ {spec_lbl.replace('Controle: ', '')} (1401−1400)", c6["n_cur"], c6["delta"], c6["lo"], c6["hi"], np.nan),
            ("MICS6 2022-23", "DiD MICS6 (Tratadas − Controle)", t6["n_cur"] + c6["n_cur"], did6_est, did6_lo, did6_hi, wls["did_mics6"][1]),
            ("MICS4 2010-11", "Δ Meninas 13–18 (Placebo)", t4["n_cur"], t4["delta"], t4["lo"], t4["hi"], np.nan),
            ("MICS4 2010-11", f"Δ {spec_lbl.replace('Controle: ', '')} (Placebo)", c4["n_cur"], c4["delta"], c4["lo"], c4["hi"], np.nan),
            ("MICS4 2010-11", "DiD MICS4 Placebo (Tratadas − Controle)", t4["n_cur"] + c4["n_cur"], did4_est, did4_lo, did4_hi, wls["did_mics4"][1]),
            ("MICS6 − MICS4", "DDD: Efeito líquido do veto (MICS6 − Placebo)", t6["n_cur"] + c6["n_cur"] + t4["n_cur"] + c4["n_cur"], ddd_est, ddd_lo, ddd_hi, wls["ddd"][1]),
        ]
        for pesquisa, comp_lbl, n_obs, est, lo, hi, cr1_se in entries:
            rows.append({
                "pesquisa": pesquisa,
                "grupo": f"{spec_key}|{comp_lbl}",
                "especificacao": spec_key,
                "especificacao_rotulo": spec_lbl,
                "componente": comp_lbl,
                "n_nao_ponderado": int(n_obs),
                "n_menor_25": int(n_obs) < MIN_CELL_N,
                "%_ponderado": round(est, 2),
                "ic_inf": round(lo, 2),
                "ic_sup": round(hi, 2),
                "ep_wls_cluster": round(cr1_se, 2) if np.isfinite(cr1_se) else np.nan,
            })

    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# G7: Province-level drop 1400 -> 1401 for girls 13-18 in MICS6


def compute_g7(
    rosters: dict[str, pd.DataFrame],
    designs: dict[str, BootstrapDesign],
) -> pd.DataFrame:
    """G7: MICS6 province-level change (1401 - 1400) for girls 13-18, with 95% CI."""
    survey = "MICS6 2022-23"
    df = rosters[survey]
    des = designs[survey]

    w = df["peso"].to_numpy()
    y0 = df["att_prev"].to_numpy()
    y1 = df["att_cur"].to_numpy()
    base = (df["sexo"].to_numpy() == 2) & (df["idade"].to_numpy() >= 13) & (df["idade"].to_numpy() <= 18)
    prov_arr = df["province"].astype(str).to_numpy()

    rows: list[dict] = []
    for prov in PROVINCES:
        mask = base & (prov_arr == prov)
        n0, e0, lo0, hi0, r0 = boot_weighted_prop(y0, w, mask, des)
        n1, e1, lo1, hi1, r1 = boot_weighted_prop(y1, w, mask, des)
        d_est, d_lo, d_hi = boot_ci_from_reps(e1 - e0, r1 - r0)
        n_eff = min(n0, n1)
        rows.append({
            "pesquisa": survey,
            "grupo": prov,
            "provincia": prov,
            "excecao_relatada": prov in EXCEPTION_PROVINCES,
            "n_nao_ponderado": n_eff,
            "n_menor_25": n_eff < MIN_CELL_N,
            "pct_1400": round(e0, 2) if np.isfinite(e0) else np.nan,
            "pct_1401": round(e1, 2) if np.isfinite(e1) else np.nan,
            "ic_inf_1401": round(lo1, 2) if np.isfinite(lo1) else np.nan,
            "ic_sup_1401": round(hi1, 2) if np.isfinite(hi1) else np.nan,
            "%_ponderado": round(d_est, 2) if np.isfinite(d_est) else np.nan,
            "ic_inf": round(d_lo, 2) if np.isfinite(d_lo) else np.nan,
            "ic_sup": round(d_hi, 2) if np.isfinite(d_hi) else np.nan,
        })

    return pd.DataFrame(rows).sort_values("%_ponderado", ascending=True).reset_index(drop=True)


# ---------------------------------------------------------------------------
# G8: Interviewed women, ever-married 25-49 (reusing Stage 1 processed files)


def compute_g8() -> pd.DataFrame:
    """G8: Married 25-49 women — edu_nivel (0-4) distribution & literacy, total and urban/rural."""
    m = pd.read_parquet(PROCESSED_DIR / "mulheres.parquet")
    r = pd.read_parquet(PROCESSED_DIR / "respostas.parquet")
    r_edu = r[(r["tema"] == "educacao") & (r["item"].isin(["edu_nivel", "alfabetizada"]))]
    wide = r_edu.pivot(index="id_mulher", columns="item", values="valor")
    df = m.set_index("id_mulher").join(wide, how="left").reset_index()

    rows: list[dict] = []
    areas = [
        ("Total", None),
        ("Urbano", 1.0),
        ("Rural", 0.0),
    ]

    for survey in SURVEY_ORDER:
        g = df[df["survey"] == survey].reset_index(drop=True)
        des = make_bootstrap_design(g, survey, cluster_col="cluster", stratum_col="stratum")
        w = g["weight"].to_numpy()
        c25 = g["casada_25_49"].to_numpy(bool)
        urb = g["urban"].to_numpy()
        edu = g["edu_nivel"].to_numpy(dtype=float)
        lit = g["alfabetizada"].to_numpy(dtype=float)

        for area_lbl, area_val in areas:
            m_area = c25 if area_val is None else (c25 & (urb == area_val))

            # edu_nivel 0..4
            has_edu = m_area & np.isfinite(edu)
            for code, cat_lbl in ORDINAL_EDU_LABELS.items():
                y_cat = (edu == code).astype(float)
                n, est, lo, hi, _ = boot_weighted_prop(y_cat, w, has_edu, des)
                rows.append({
                    "pesquisa": survey,
                    "grupo": f"edu_nivel|{cat_lbl}|{area_lbl}",
                    "indicador": "edu_nivel",
                    "categoria": cat_lbl,
                    "area": area_lbl,
                    "n_nao_ponderado": n,
                    "n_menor_25": n < MIN_CELL_N,
                    "%_ponderado": round(est, 2) if np.isfinite(est) else np.nan,
                    "ic_inf": round(lo, 2) if np.isfinite(lo) else np.nan,
                    "ic_sup": round(hi, 2) if np.isfinite(hi) else np.nan,
                })

            # alfabetizada
            n, est, lo, hi, _ = boot_weighted_prop(lit, w, m_area, des)
            rows.append({
                "pesquisa": survey,
                "grupo": f"alfabetizada|1|{area_lbl}",
                "indicador": "alfabetizada",
                "categoria": "Alfabetizada",
                "area": area_lbl,
                "n_nao_ponderado": n,
                "n_menor_25": n < MIN_CELL_N,
                "%_ponderado": round(est, 2) if np.isfinite(est) else np.nan,
                "ic_inf": round(lo, 2) if np.isfinite(lo) else np.nan,
                "ic_sup": round(hi, 2) if np.isfinite(hi) else np.nan,
            })

    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# G9: Investigation of the primary attendance drop (7-12: 52.6% -> 39.2%)


def compute_g9(
    rosters: dict[str, pd.DataFrame],
    designs: dict[str, BootstrapDesign],
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """G9: Primary (7-12) drop diagnostics:
    1) g9_subgrupos: attendance, ever_attended, and Islamic-education share by sex, urban/rural,
       single age 6-12, schage, and common-province / reweighted checks.
    2) g9_meses: weighted interview month distribution (Gregorian) by survey.
    3) g9_provincias: girls & boys 7-12 attendance in all 34 common provinces across the 3 surveys.
    """
    sub_rows: list[dict] = []
    mes_rows: list[dict] = []
    prov_rows: list[dict] = []

    # Identify provinces with both urban and rural sampled (n >= 25) in all 3 surveys for sensitivity check
    common_all = set(PROVINCES)
    for survey in SURVEY_ORDER:
        df = rosters[survey]
        present = set(df.loc[(df["sexo"] == 2) & df["idade"].between(7, 12), "province"].dropna().unique())
        common_all &= present

    for survey in SURVEY_ORDER:
        df = rosters[survey]
        des = designs[survey]
        w = df["peso"].to_numpy()
        age = df["idade"].to_numpy()
        schage = df["schage"].to_numpy()
        sex = df["sexo"].to_numpy()
        urb = df["urban"].to_numpy()
        att = df["att_cur"].to_numpy()
        att_no_isl = df["att_cur_no_isl"].to_numpy()
        ever = df["ever_attended"].to_numpy()
        lvl = df["level_cur"].to_numpy()
        prov_arr = df["province"].astype(str).to_numpy()
        in_common = np.isin(prov_arr, list(common_all))

        # A. Sex x Urban/Rural for 7-12 (att_cur, ever_attended, att_cur_no_isl, islamic share)
        for sex_val, sex_lbl in [(2, "Meninas"), (1, "Meninos")]:
            for area_lbl, area_val in [("Total", None), ("Urbano", 1.0), ("Rural", 0.0)]:
                m = (sex == sex_val) & (age >= 7) & (age <= 12)
                if area_val is not None:
                    m = m & (urb == area_val)

                for ind_key, y in [
                    ("frequenta_7_12", att),
                    ("ja_frequentou_7_12", ever),
                    ("frequenta_sem_islamico_7_12", att_no_isl),
                ]:
                    n, est, lo, hi, _ = boot_weighted_prop(y, w, m, des)
                    sub_rows.append({
                        "pesquisa": survey,
                        "grupo": f"{ind_key}|{sex_lbl}|{area_lbl}",
                        "corte": ind_key,
                        "sexo": sex_lbl,
                        "subgrupo": area_lbl,
                        "n_nao_ponderado": n,
                        "n_menor_25": n < MIN_CELL_N,
                        "%_ponderado": round(est, 2) if np.isfinite(est) else np.nan,
                        "ic_inf": round(lo, 2) if np.isfinite(lo) else np.nan,
                        "ic_sup": round(hi, 2) if np.isfinite(hi) else np.nan,
                    })

                if area_lbl == "Total":
                    # Formal Islamic education share (pop & among attending)
                    is_isl = ((att == 1.0) & (lvl == 5.0)).astype(float)
                    n, est, lo, hi, _ = boot_weighted_prop(is_isl, w, m & np.isfinite(att), des)
                    sub_rows.append({
                        "pesquisa": survey,
                        "grupo": f"islamico_pop_7_12|{sex_lbl}|Total",
                        "corte": "islamico_pop_7_12",
                        "sexo": sex_lbl,
                        "subgrupo": "Total",
                        "n_nao_ponderado": n,
                        "n_menor_25": n < MIN_CELL_N,
                        "%_ponderado": round(est, 2) if np.isfinite(est) else np.nan,
                        "ic_inf": round(lo, 2) if np.isfinite(lo) else np.nan,
                        "ic_sup": round(hi, 2) if np.isfinite(hi) else np.nan,
                    })
                    # schage 7-12 (MICS4 & MICS6)
                    if np.isfinite(schage).any():
                        m_sc = (sex == sex_val) & (schage >= 7) & (schage <= 12)
                        n, est, lo, hi, _ = boot_weighted_prop(att, w, m_sc, des)
                        sub_rows.append({
                            "pesquisa": survey,
                            "grupo": f"frequenta_schage_7_12|{sex_lbl}|Total",
                            "corte": "frequenta_schage_7_12",
                            "sexo": sex_lbl,
                            "subgrupo": "schage 7-12",
                            "n_nao_ponderado": n,
                            "n_menor_25": n < MIN_CELL_N,
                            "%_ponderado": round(est, 2) if np.isfinite(est) else np.nan,
                            "ic_inf": round(lo, 2) if np.isfinite(lo) else np.nan,
                            "ic_sup": round(hi, 2) if np.isfinite(hi) else np.nan,
                        })
                    # Warm vs Cold provinces
                    for clim_lbl, is_warm in [("Frias", False), ("Quentes", True)]:
                        mc = m & (np.isin(prov_arr, list(WARM_PROVINCES)) == is_warm)
                        n, est, lo, hi, _ = boot_weighted_prop(att, w, mc, des)
                        sub_rows.append({
                            "pesquisa": survey,
                            "grupo": f"clima_7_12|{sex_lbl}|{clim_lbl}",
                            "corte": "clima_7_12",
                            "sexo": sex_lbl,
                            "subgrupo": clim_lbl,
                            "n_nao_ponderado": n,
                            "n_menor_25": n < MIN_CELL_N,
                            "%_ponderado": round(est, 2) if np.isfinite(est) else np.nan,
                            "ic_inf": round(lo, 2) if np.isfinite(lo) else np.nan,
                            "ic_sup": round(hi, 2) if np.isfinite(hi) else np.nan,
                        })
                    # Common 34 provinces (explicitly verified)
                    n, est, lo, hi, _ = boot_weighted_prop(att, w, m & in_common, des)
                    sub_rows.append({
                        "pesquisa": survey,
                        "grupo": f"provincias_comuns_7_12|{sex_lbl}|34_provincias",
                        "corte": "provincias_comuns_7_12",
                        "sexo": sex_lbl,
                        "subgrupo": f"{len(common_all)} províncias comuns",
                        "n_nao_ponderado": n,
                        "n_menor_25": n < MIN_CELL_N,
                        "%_ponderado": round(est, 2) if np.isfinite(est) else np.nan,
                        "ic_inf": round(lo, 2) if np.isfinite(lo) else np.nan,
                        "ic_sup": round(hi, 2) if np.isfinite(hi) else np.nan,
                    })

            # Single age 6-12
            for a in range(6, 13):
                ma = (sex == sex_val) & (age == a)
                n, est, lo, hi, _ = boot_weighted_prop(att, w, ma, des)
                sub_rows.append({
                    "pesquisa": survey,
                    "grupo": f"idade_simples|{sex_lbl}|idade_{a}",
                    "corte": "idade_simples",
                    "sexo": sex_lbl,
                    "subgrupo": str(a),
                    "n_nao_ponderado": n,
                    "n_menor_25": n < MIN_CELL_N,
                    "%_ponderado": round(est, 2) if np.isfinite(est) else np.nan,
                    "ic_inf": round(lo, 2) if np.isfinite(lo) else np.nan,
                    "ic_sup": round(hi, 2) if np.isfinite(hi) else np.nan,
                })

        # B. Interview month distribution (Gregorian 1..12) among children 7-12
        m_ch = (age >= 7) & (age <= 12) & np.isfinite(df["interview_month_greg"].to_numpy())
        im = df["interview_month_greg"].to_numpy()
        for month in range(1, 13):
            is_m = (im == month).astype(float)
            n_in_m = int((m_ch & (im == month)).sum())
            _, share, lo, hi, _ = boot_weighted_prop(is_m, w, m_ch, des)
            # Also girls 7-12 attendance in that month (only if n >= 25)
            mf_m = m_ch & (sex == 2) & (im == month)
            nf_m, att_f, att_lo, att_hi, _ = boot_weighted_prop(att, w, mf_m, des)
            mes_rows.append({
                "pesquisa": survey,
                "grupo": f"mes_{month:02d}",
                "mes_gregoriano": month,
                "n_nao_ponderado": n_in_m,
                "n_menor_25": n_in_m < MIN_CELL_N,
                "%_ponderado": round(share, 2) if np.isfinite(share) else np.nan,
                "ic_inf": round(lo, 2) if np.isfinite(lo) else np.nan,
                "ic_sup": round(hi, 2) if np.isfinite(hi) else np.nan,
                "n_meninas_7_12_mes": nf_m,
                "freq_meninas_7_12_mes": round(att_f, 2) if (nf_m >= MIN_CELL_N and np.isfinite(att_f)) else np.nan,
                "freq_ic_inf": round(att_lo, 2) if (nf_m >= MIN_CELL_N and np.isfinite(att_lo)) else np.nan,
                "freq_ic_sup": round(att_hi, 2) if (nf_m >= MIN_CELL_N and np.isfinite(att_hi)) else np.nan,
            })

        # C. All 34 common provinces for girls & boys 7-12
        for prov in PROVINCES:
            for sex_val, sex_lbl in [(2, "Meninas"), (1, "Meninos")]:
                mp = (sex == sex_val) & (age >= 7) & (age <= 12) & (prov_arr == prov)
                n, est, lo, hi, _ = boot_weighted_prop(att, w, mp, des)
                prov_rows.append({
                    "pesquisa": survey,
                    "grupo": f"{prov}|{sex_lbl}",
                    "provincia": prov,
                    "sexo": sex_lbl,
                    "n_nao_ponderado": n,
                    "n_menor_25": n < MIN_CELL_N,
                    "%_ponderado": round(est, 2) if np.isfinite(est) else np.nan,
                    "ic_inf": round(lo, 2) if np.isfinite(lo) else np.nan,
                    "ic_sup": round(hi, 2) if np.isfinite(hi) else np.nan,
                })

    # D. Reweighting check (2022 reweighted to 2015 province x urban shares) — added to g9_subgrupos
    d15 = rosters["AfDHS 2015"]
    d22 = rosters["MICS6 2022-23"]
    for sex_val, sex_lbl in [(2, "Meninas"), (1, "Meninos")]:
        s15 = d15[(d15["sexo"] == sex_val) & d15["idade"].between(7, 12) & d15["att_cur"].notna()]
        s22 = d22[(d22["sexo"] == sex_val) & d22["idade"].between(7, 12) & d22["att_cur"].notna()]
        w15 = s15.groupby(["province", "urban"], observed=True)["peso"].sum()
        r22 = s22.groupby(["province", "urban"], observed=True).apply(
            lambda g: np.average(g["att_cur"], weights=g["peso"]), include_groups=False
        )
        common_cells = w15.index.intersection(r22.index)
        w15_c = w15.loc[common_cells] / w15.loc[common_cells].sum()
        reweighted = 100.0 * float((w15_c * r22.loc[common_cells]).sum())
        sub_rows.append({
            "pesquisa": "MICS6 2022-23",
            "grupo": f"reponderado_2015_prov_urb|{sex_lbl}|Total",
            "corte": "reponderado_2015_prov_urb",
            "sexo": sex_lbl,
            "subgrupo": "pesos prov×urb 2015",
            "n_nao_ponderado": int(len(s22)),
            "n_menor_25": False,
            "%_ponderado": round(reweighted, 2),
            "ic_inf": np.nan,
            "ic_sup": np.nan,
        })

    return pd.DataFrame(sub_rows), pd.DataFrame(mes_rows), pd.DataFrame(prov_rows)
