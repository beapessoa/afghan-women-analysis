"""Build one women-level dataframe per survey with the same standardized columns.

Usage:

    from harmonize import harmonize_all, ever_married_only
    df = harmonize_all()                 # AfDHS 2015 + MICS6 2022-23 + MICS4 2010-11
    comparable = ever_married_only(df)   # see pitfall 1 below

One row per woman with a completed interview. Standard columns (0/1 flags are floats,
NaN = missing or not applicable):

| column               | meaning                                                                 |
|----------------------|-------------------------------------------------------------------------|
| survey, survey_year  | "AfDHS 2015" / "MICS6 2022-23" / "MICS4 2010-11"; 2015 / 2022 / 2010     |
| cluster, stratum     | sampling cluster (PSU) and stratum, for cluster-based splits             |
| weight               | woman's sample weight                                                   |
| age                  | age in completed years                                                  |
| province             | one of the 34 provinces (categorical, same names in all surveys)        |
| urban                | 1 urban, 0 rural                                                        |
| wealth_q             | wealth quintile, 1 poorest to 5 richest (survey-specific index)         |
| education            | 0 none, 1 primary, 2 secondary or higher                                |
| literate             | 1 reads a whole sentence or has secondary+ education                    |
| ever_married         | 1 ever married / in union                                               |
| age_first_union      | age at first marriage/union (NaN if never married)                      |
| married_before_18    | 1 first union before 18; 0 if later or never married                    |
| birth_last_2y        | 1 last live birth in the 24 months before the interview                 |
| skilled_birth        | last birth (last 2 years) attended by doctor, nurse/midwife or          |
|                      | auxiliary midwife (when the survey has that category)                   |
| skilled_birth_strict | same, doctor or nurse/midwife only (identical categories in all surveys) |
| owns_phone           | 1 owns a mobile phone (MICS6 only)                                       |
| interviewer          | interviewer id (MICS only; not released in AfDHS 2015)                   |

Harmonization pitfalls handled here (see data/README.md):

1. AfDHS 2015 interviewed only ever-married women; MICS interviewed all women 15-49.
   Use ever_married_only() before comparing surveys, and say so in the analysis.
2. Delivery window: MICS asks about the last live birth in the last 2 years, so the DHS
   birth is restricted to the most recent birth within 24 months of the interview.
3. Skilled provider: MICS6 has no "auxiliary midwife" category, MICS4 and the DHS do.
   skilled_birth follows each survey's categories; skilled_birth_strict uses only the
   categories all three share. Check both against the official reports (DHS FR323,
   section 9.1.1).
4. Province codes differ in format (numbers, zero-padded strings, spellings): provinces
   are matched by name to PROVINCES.
"""

from __future__ import annotations

import re

import numpy as np
import pandas as pd

try:  # imported as src.harmonize (from the repository root)
    from .load import load_dhs, load_mics4, load_mics6
except ImportError:  # imported with src/ on sys.path
    from load import load_dhs, load_mics4, load_mics6

STANDARD_COLUMNS = [
    "survey",
    "survey_year",
    "cluster",
    "stratum",
    "weight",
    "age",
    "province",
    "urban",
    "wealth_q",
    "education",
    "literate",
    "ever_married",
    "age_first_union",
    "married_before_18",
    "birth_last_2y",
    "skilled_birth",
    "skilled_birth_strict",
    "owns_phone",
    "interviewer",
]

# The 34 provinces, in the code order shared by the three surveys (1 = Kabul ... 34 = Nimroz).
PROVINCES = [
    "Kabul", "Kapisa", "Parwan", "Wardak", "Logar", "Nangarhar", "Laghman", "Panjsher",
    "Baghlan", "Bamyan", "Ghazni", "Paktika", "Paktya", "Khost", "Kunarha", "Nooristan",
    "Badakhshan", "Takhar", "Kunduz", "Samangan", "Balkh", "Sar-e-Pul", "Ghor", "Daykundi",
    "Urozgan", "Zabul", "Kandahar", "Jawzjan", "Faryab", "Helmand", "Badghis", "Herat",
    "Farah", "Nimroz",
]
_PROVINCE_ALIASES = {"maidanwardak": "wardak"}

# Source variables of each standard concept (documentation; the functions below use them).
VARIABLES = {
    "AfDHS 2015": {
        "file": "IR (women)",
        "cluster": "v021", "stratum": "v022", "weight": "v005 / 1e6", "age": "v012",
        "province": "v024", "urban": "v025", "wealth_q": "v190", "education": "v106",
        "literate": "v155 (+ v106)", "ever_married": "v502", "age_first_union": "v511",
        "birth_last_2y": "v008 - b3_01 < 24, midx_1 == 1",
        "skilled_birth": "m3a_1, m3b_1, m3c_1 (strict: m3a_1, m3b_1)",
        "owns_phone": "v169a (not collected)", "interviewer": "v028 (not released)",
    },
    "MICS6 2022-23": {
        "file": "wm",
        "cluster": "HH1", "stratum": "stratum", "weight": "wmweight", "age": "WB4",
        "province": "HH7", "urban": "HH6", "wealth_q": "windex5", "education": "welevel",
        "literate": "WB14 (+ welevel)", "ever_married": "MSTATUS", "age_first_union": "WAGEM",
        "birth_last_2y": "CM17", "skilled_birth": "MN19A, MN19B (no auxiliary midwife category)",
        "owns_phone": "MT11", "interviewer": "WM5",
    },
    "MICS4 2010-11": {
        "file": "wm (+ hh for stratum)",
        "cluster": "HH1", "stratum": "stratum (hh)", "weight": "wmweight", "age": "WB2",
        "province": "province (HH7 is the region!)", "urban": "HH6", "wealth_q": "windex5",
        "education": "welevel", "literate": "WB7 (+ welevel)", "ever_married": "MSTATUS",
        "age_first_union": "WAGEM", "birth_last_2y": "CM13",
        "skilled_birth": "MN17A, MN17B, MN17C (strict: MN17A, MN17B)",
        "owns_phone": "(not collected)", "interviewer": "WM5",
    },
}


# ---------------------------------------------------------------------------
# helpers


def _key(name: str) -> str:
    key = re.sub(r"[^a-z]", "", str(name).lower())
    return _PROVINCE_ALIASES.get(key, key)


_PROVINCE_BY_KEY = {_key(p): p for p in PROVINCES}


def _province(codes: pd.Series, value_labels: dict) -> pd.Series:
    """Map survey codes to standard province names through the file's value labels."""
    names = {}
    for code, label in value_labels.items():
        key = _key(label)
        if key not in _PROVINCE_BY_KEY:
            raise ValueError(f"Unknown province label {label!r}: add it to _PROVINCE_ALIASES")
        names[code] = _PROVINCE_BY_KEY[key]
    return pd.Categorical(codes.map(names), categories=PROVINCES)


def _flag(series: pd.Series, yes, no) -> pd.Series:
    """1.0 if value in yes, 0.0 if in no, NaN otherwise."""
    out = pd.Series(np.nan, index=series.index)
    out[series.isin(yes)] = 1.0
    out[series.isin(no)] = 0.0
    return out


def _recode(series: pd.Series, mapping: dict) -> pd.Series:
    return series.map(mapping).astype(float)


def _literate(reading: pd.Series, cannot: list, whole: list, education: pd.Series) -> pd.Series:
    """Reads a whole sentence, or has secondary+ education (not tested in MICS)."""
    lit = _flag(reading, yes=whole, no=cannot)
    lit[education >= 2] = 1.0
    return lit


def _married_before_18(ever_married: pd.Series, age_first_union: pd.Series) -> pd.Series:
    out = pd.Series(np.nan, index=ever_married.index)
    out[ever_married == 0] = 0.0
    known = (ever_married == 1) & age_first_union.notna()
    out[known] = (age_first_union[known] < 18).astype(float)
    return out


def _skilled_from_letters(df: pd.DataFrame, eligible: pd.Series, cols: list[str], skilled: list[str], strict: list[str]):
    """MICS multiple-response letters (e.g. MN19A == 'A'). '?' = missing answer."""
    answered = df[cols].replace("", np.nan)
    has_missing = (answered == "?").any(axis=1)
    has_any = answered.notna().any(axis=1)
    valid = eligible & has_any & ~has_missing

    def any_of(letters):
        out = pd.Series(np.nan, index=df.index)
        hit = pd.concat([df[f"{c}"] == c[-1] for c in cols if c[-1] in letters], axis=1).any(axis=1)
        out[valid] = hit[valid].astype(float)
        return out

    return any_of(skilled), any_of(strict)


def _finish(df: pd.DataFrame) -> pd.DataFrame:
    for col in STANDARD_COLUMNS:
        if col not in df:
            df[col] = np.nan
    return df[STANDARD_COLUMNS].reset_index(drop=True)


# ---------------------------------------------------------------------------
# surveys


def harmonize_dhs2015() -> pd.DataFrame:
    m3 = [f"m3{c}_1" for c in "abcdefghijklmn"]
    cols = ["v005", "v008", "v012", "v015", "v021", "v022", "v024", "v025", "v106", "v155",
            "v190", "v502", "v511", "b3_01", "midx_1"] + m3
    raw, meta = load_dhs("IR", columns=cols)
    raw = raw[raw["v015"] == 1]

    df = pd.DataFrame(index=raw.index)
    df["survey"] = "AfDHS 2015"
    df["survey_year"] = 2015
    df["cluster"] = raw["v021"]
    df["stratum"] = raw["v022"]
    df["weight"] = raw["v005"] / 1e6
    df["age"] = raw["v012"].astype(float)
    df["province"] = _province(raw["v024"], meta.variable_value_labels["v024"])
    df["urban"] = _flag(raw["v025"], yes=[1], no=[2])
    df["wealth_q"] = raw["v190"].astype(float)
    df["education"] = _recode(raw["v106"], {0: 0, 1: 1, 2: 2, 3: 2})
    df["literate"] = _literate(raw["v155"], cannot=[0, 1], whole=[2], education=df["education"])
    df["ever_married"] = _flag(raw["v502"], yes=[1, 2], no=[0])
    df["age_first_union"] = raw["v511"].where(df["ever_married"] == 1).astype(float)
    df["married_before_18"] = _married_before_18(df["ever_married"], df["age_first_union"])

    months_since_birth = raw["v008"] - raw["b3_01"]
    df["birth_last_2y"] = (months_since_birth < 24).astype(float)
    eligible = (df["birth_last_2y"] == 1) & (raw["midx_1"] == 1)
    answered = raw[m3].isin([0, 1]).any(axis=1)
    valid = eligible & answered
    for name, letters in [("skilled_birth", "abc"), ("skilled_birth_strict", "ab")]:
        hit = (raw[[f"m3{c}_1" for c in letters]] == 1).any(axis=1)
        df[name] = np.where(valid, hit.astype(float), np.nan)
    return _finish(df)


def harmonize_mics6() -> pd.DataFrame:
    mn19 = ["MN19A", "MN19B", "MN19F", "MN19G", "MN19H", "MN19X", "MN19Y"]
    cols = ["HH1", "stratum", "wmweight", "WM5", "WM17", "WB4", "HH6", "HH7", "windex5", "welevel",
            "WB14", "MSTATUS", "WAGEM", "CM17", "MT11"] + mn19
    raw, meta = load_mics6("wm", columns=cols)
    raw = raw[raw["WM17"] == 1]

    df = pd.DataFrame(index=raw.index)
    df["survey"] = "MICS6 2022-23"
    df["survey_year"] = 2022
    df["cluster"] = raw["HH1"]
    df["stratum"] = raw["stratum"]
    df["weight"] = raw["wmweight"]
    df["age"] = raw["WB4"].astype(float)
    df["province"] = _province(raw["HH7"], meta.variable_value_labels["HH7"])
    df["urban"] = _flag(raw["HH6"], yes=[1], no=[2])
    df["wealth_q"] = raw["windex5"].astype(float)
    df["education"] = _recode(raw["welevel"], {0: 0, 1: 1, 2: 2, 3: 2, 4: 2})
    df["literate"] = _literate(raw["WB14"], cannot=[1, 2], whole=[3], education=df["education"])
    df["ever_married"] = _flag(raw["MSTATUS"], yes=[1, 2], no=[3])
    df["age_first_union"] = raw["WAGEM"].where(df["ever_married"] == 1).astype(float)
    df["married_before_18"] = _married_before_18(df["ever_married"], df["age_first_union"])
    df["birth_last_2y"] = _flag(raw["CM17"], yes=[1], no=[0])
    df["skilled_birth"], df["skilled_birth_strict"] = _skilled_from_letters(
        raw, df["birth_last_2y"] == 1, mn19, skilled=["A", "B"], strict=["A", "B"]
    )
    df["owns_phone"] = _flag(raw["MT11"], yes=[1], no=[2])
    df["interviewer"] = raw["WM5"]
    return _finish(df)


def harmonize_mics4() -> pd.DataFrame:
    mn17 = ["MN17A", "MN17B", "MN17C", "MN17F", "MN17G", "MN17H", "MN17X", "MN17Y"]
    cols = ["HH1", "HH2", "wmweight", "WM5", "WM7", "WB2", "HH6", "province", "windex5", "welevel",
            "WB7", "MSTATUS", "WAGEM", "CM13"] + mn17
    raw, meta = load_mics4("wm", columns=cols)
    raw = raw[raw["WM7"] == 1]
    hh, _ = load_mics4("hh", columns=["HH1", "HH2", "stratum"])
    raw = raw.merge(hh, on=["HH1", "HH2"], how="left", validate="many_to_one")

    df = pd.DataFrame(index=raw.index)
    df["survey"] = "MICS4 2010-11"
    df["survey_year"] = 2010
    df["cluster"] = raw["HH1"]
    df["stratum"] = raw["stratum"]
    df["weight"] = raw["wmweight"]
    df["age"] = raw["WB2"].where(raw["WB2"].between(15, 49)).astype(float)
    df["province"] = _province(raw["province"], meta.variable_value_labels["province"])
    df["urban"] = _flag(raw["HH6"], yes=[1], no=[2])
    df["wealth_q"] = raw["windex5"].astype(float)
    df["education"] = _recode(raw["welevel"], {1: 0, 2: 1, 3: 2})
    df["literate"] = _literate(raw["WB7"], cannot=[1, 2], whole=[3], education=df["education"])
    df["ever_married"] = _flag(raw["MSTATUS"], yes=[1, 2], no=[3])
    age_union = raw["WAGEM"].where(raw["WAGEM"].between(5, 49))
    df["age_first_union"] = age_union.where(df["ever_married"] == 1).astype(float)
    df["married_before_18"] = _married_before_18(df["ever_married"], df["age_first_union"])
    df["birth_last_2y"] = _flag(raw["CM13"], yes=["Y"], no=["N"])
    df["skilled_birth"], df["skilled_birth_strict"] = _skilled_from_letters(
        raw, df["birth_last_2y"] == 1, mn17, skilled=["A", "B", "C"], strict=["A", "B"]
    )
    df["interviewer"] = raw["WM5"]
    return _finish(df)


def harmonize_all() -> pd.DataFrame:
    """The three surveys stacked, with province as a categorical column."""
    df = pd.concat([harmonize_mics4(), harmonize_dhs2015(), harmonize_mics6()], ignore_index=True)
    df["province"] = pd.Categorical(df["province"], categories=PROVINCES)
    return df


def ever_married_only(df: pd.DataFrame) -> pd.DataFrame:
    """Restrict to ever-married women, the only population AfDHS 2015 interviewed (pitfall 1)."""
    return df[df["ever_married"] == 1].copy()


def weighted_mean(df: pd.DataFrame, column: str, by: str | list[str] | None = None) -> pd.Series | float:
    """Weighted share of a 0/1 column, ignoring missing values."""
    d = df[df[column].notna()]
    if by is None:
        return np.average(d[column], weights=d["weight"])
    return d.groupby(by, observed=True).apply(lambda g: np.average(g[column], weights=g["weight"]))
