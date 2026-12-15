"""Harmonized household roster (both sexes) for the education axis: MICS4 2010-11, AfDHS 2015, MICS6 2022-23.

`load_full_roster()` reads the household member files (MICS `hl` + `hh`, DHS `PR`) and returns one
table per survey with the same columns. All calculations and charts (weighted percentages,
cluster bootstrap, cohorts, difference-in-differences) live in notebooks/03_educacao.ipynb.

Weights: MICS `hhweight` (from `hh`, by HH1+HH2; MICS4 `stratum` also from `hh`); AfDHS 2015
`hv005 / 1e6`, completed households (`hv015 == 1`) and de jure members (`hv102 == 1`).
The returned tables have one row per person: keep them in memory or in data/processed/, never in git.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

try:
    from .harmonize import _province
    from .load import load_dhs, load_mics4, load_mics6
except ImportError:
    from harmonize import _province
    from load import load_dhs, load_mics4, load_mics6

# Provinces reported to keep some girls' secondary schools open in late 2021-2022
EXCEPTION_PROVINCES = frozenset({
    "Balkh", "Kunduz", "Jawzjan", "Sar-e-Pul", "Faryab", "Daykundi",
})

# Warm-climate provinces (school year ~Sep-Jun vs cold-climate ~Mar-Dec)
WARM_PROVINCES = frozenset({
    "Kandahar", "Nangarhar", "Helmand", "Laghman", "Kunarha", "Nimroz", "Farah",
})

# Approximate Shamsi month (1..12) -> Gregorian month (1..12) and year offset (+0 or +1)
# Shamsi 1394 began on 21 Mar 2015 (Hamal=1). Month 10 (Jadi) falls mostly in Jan 2016.
_SHAMSI_TO_GREG_MONTH = {
    1: (4, 0), 2: (5, 0), 3: (6, 0), 4: (7, 0), 5: (8, 0), 6: (9, 0),
    7: (10, 0), 8: (11, 0), 9: (12, 0), 10: (1, 1), 11: (2, 1), 12: (3, 1),
}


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


# Official 8 statistical regions from MICS4 HH7 (verified against province labels)
PROVINCE_TO_REGION: dict[str, str] = {
    "Kabul": "Central", "Kapisa": "Central", "Parwan": "Central",
    "Wardak": "Central", "Logar": "Central", "Panjsher": "Central",
    "Bamyan": "Central Highlands", "Daykundi": "Central Highlands",
    "Nangarhar": "East", "Laghman": "East", "Kunarha": "East", "Nooristan": "East",
    "Baghlan": "North", "Badakhshan": "North", "Takhar": "North", "Kunduz": "North",
    "Samangan": "North East", "Balkh": "North East", "Sar-e-Pul": "North East",
    "Jawzjan": "North East", "Faryab": "North East",
    "Urozgan": "South", "Zabul": "South", "Kandahar": "South",
    "Helmand": "South", "Nimroz": "South",
    "Ghazni": "South East", "Paktika": "South East", "Paktya": "South East", "Khost": "South East",
    "Ghor": "West", "Badghis": "West", "Herat": "West", "Farah": "West",
}


def load_ml_roster(rosters: dict[str, pd.DataFrame] | None = None) -> dict[str, pd.DataFrame]:
    """Enrich `load_full_roster()` with household covariates for Part 4 ML models.

    Appends (aligned row-for-row with `load_full_roster()`, so cluster bootstrap matrices
    from `desenho()` remain valid):
    - `region`: 8 statistical regions matching MICS4 HH7.
    - `wealth_q`: wealth quintile 1..5 (1=poorest, 5=richest; relative within each survey).
    - `head_edu`: household head education (0=none/ECE, 1=primary, 2=secondary+, NaN=DK/missing).
    - `chefe_mulher`: 1 if household head is female, 0 if male (HHSEX / hv219).
    - `rel_chefe`: relationship to household head ('filho', 'conjuge_nora', 'outro'; HL3 / hv101).
    - `mulher_adulta_esc`: 1 if at least one adult woman (20+) in the household ever attended school.
    """
    base = load_full_roster() if rosters is None else {k: v.copy() for k, v in rosters.items()}

    def _map_rel(s: pd.Series, conj_codes: set[float], missing_codes: set[float]) -> np.ndarray:
        out = pd.Series("outro", index=s.index, dtype=object)
        out[s == 3] = "filho"
        out[s.isin(conj_codes)] = "conjuge_nora"
        out[s.isna() | s.isin(missing_codes)] = np.nan
        return out.to_numpy()

    def _adult_woman_edu(df_r: pd.DataFrame, hh_keys: pd.DataFrame) -> np.ndarray:
        tmp = hh_keys.copy()
        tmp["_adult_f_edu"] = (
            (df_r["sexo"].to_numpy() == 2)
            & (df_r["idade"].to_numpy() >= 20)
            & (df_r["ever_attended_stock"].to_numpy() == 1.0)
        ).astype(float)
        key_cols = list(hh_keys.columns)
        has_any = tmp.groupby(key_cols)["_adult_f_edu"].transform("max")
        return has_any.to_numpy(dtype=float)

    # --- 1. MICS4 2010-11 ---
    m4hh, _ = load_mics4("hh", columns=["HH1", "HH2", "HHSEX"])
    m4hl, _ = load_mics4("hl", columns=["HH1", "HH2", "HL3", "windex5", "helevel"])
    m4m = m4hl.merge(m4hh, on=["HH1", "HH2"], how="left", validate="many_to_one")
    df4 = base["MICS4 2010-11"].copy()
    assert len(df4) == len(m4m), "MICS4 row count mismatch"
    df4["region"] = df4["province"].astype(str).map(PROVINCE_TO_REGION)
    df4["wealth_q"] = m4m["windex5"].where(m4m["windex5"].isin([1, 2, 3, 4, 5])).astype(float).to_numpy()
    df4["head_edu"] = m4m["helevel"].map({1.0: 0.0, 2.0: 1.0, 3.0: 2.0}).astype(float).to_numpy()
    df4["chefe_mulher"] = m4m["HHSEX"].map({1.0: 0.0, 2.0: 1.0}).astype(float).to_numpy()
    df4["rel_chefe"] = _map_rel(m4m["HL3"], {2.0, 4.0}, {97.0, 98.0, 99.0})
    df4["mulher_adulta_esc"] = _adult_woman_edu(df4, m4hl[["HH1", "HH2"]])

    # --- 2. AfDHS 2015 ---
    pr, _ = load_dhs("PR", columns=[
        "hv001", "hv002", "hv015",
        "hv101", "hv102", "hv106", "hv219", "hv270",
    ])
    pr_comp = pr[pr["hv015"] == 1]
    heads = pr_comp[pr_comp["hv101"] == 1][["hv001", "hv002", "hv106"]].drop_duplicates(subset=["hv001", "hv002"])
    heads["head_edu"] = heads["hv106"].map({0: 0.0, 1: 1.0, 2: 2.0, 3: 2.0}).astype(float)
    pr_dj = pr_comp[pr_comp["hv102"] == 1].reset_index(drop=True)
    pr_dj = pr_dj.merge(heads[["hv001", "hv002", "head_edu"]], on=["hv001", "hv002"], how="left", validate="many_to_one")
    df15 = base["AfDHS 2015"].copy()
    assert len(df15) == len(pr_dj), "AfDHS 2015 row count mismatch"
    df15["region"] = df15["province"].astype(str).map(PROVINCE_TO_REGION)
    df15["wealth_q"] = pr_dj["hv270"].where(pr_dj["hv270"].isin([1, 2, 3, 4, 5])).astype(float).to_numpy()
    df15["head_edu"] = pr_dj["head_edu"].astype(float).to_numpy()
    df15["chefe_mulher"] = pr_dj["hv219"].map({1: 0.0, 2: 1.0}).astype(float).to_numpy()
    df15["rel_chefe"] = _map_rel(pr_dj["hv101"], {2, 4, 9}, {98})
    df15["mulher_adulta_esc"] = _adult_woman_edu(df15, pr_dj[["hv001", "hv002"]])

    # --- 3. MICS6 2022-23 ---
    m6hh, _ = load_mics6("hh", columns=["HH1", "HH2", "HHSEX"])
    m6hl, _ = load_mics6("hl", columns=["HH1", "HH2", "HL3", "windex5", "helevel"])
    m6m = m6hl.merge(m6hh, on=["HH1", "HH2"], how="left", validate="many_to_one")
    df6 = base["MICS6 2022-23"].copy()
    assert len(df6) == len(m6m), "MICS6 row count mismatch"
    df6["region"] = df6["province"].astype(str).map(PROVINCE_TO_REGION)
    df6["wealth_q"] = m6m["windex5"].where(m6m["windex5"].isin([1, 2, 3, 4, 5])).astype(float).to_numpy()
    df6["head_edu"] = m6m["helevel"].map({0.0: 0.0, 1.0: 1.0, 2.0: 2.0, 3.0: 2.0, 4.0: 2.0}).astype(float).to_numpy()
    df6["chefe_mulher"] = m6m["HHSEX"].map({1.0: 0.0, 2.0: 1.0}).astype(float).to_numpy()
    df6["rel_chefe"] = _map_rel(m6m["HL3"], {2.0, 4.0}, {98.0, 99.0})
    df6["mulher_adulta_esc"] = _adult_woman_edu(df6, m6hl[["HH1", "HH2"]])

    return {
        "MICS4 2010-11": df4,
        "AfDHS 2015": df15,
        "MICS6 2022-23": df6,
    }

