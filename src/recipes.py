"""Build the IRT items of each theme from the recipes in config/receitas.csv (Stage 1).

Usage (from the repository root):

    python -m src.recipes            # writes data/processed/{mulheres,respostas}.parquet
                                     # and reports/etapa1/<tema>_prevalencias.csv

    from src.recipes import build_items, build_mulheres
    wide = build_items("parto")       # one row per woman, one column per item
    mulheres = build_mulheres()       # harmonize_all() + id_mulher + universe flags

Each recipe row says, for one item in one survey, which variables to read and how to turn
them into 0/1 (see RULES). Common rules for every theme:

- Higher value = more of the theme.
- Outside the item's universe = missing (NaN), never 0.
- "No antenatal care" (`sem_pn=VAR:code`) forces 0 on the items that depend on antenatal
  care: a woman who saw no one did not have her blood pressure taken.
- MICS ticked answers: '' = not ticked, letter = ticked, '?' = no answer (NaN).
- Ordinal items (rule `faixas`) take 0, 1, 2...; the prevalence table reports the % at or
  above each level (`idade_casamento>=1` = married before 18, `>=2` = before 15).
- A variable written `hl.HL3` comes from the MICS household roster (hl file), joined to the
  woman by cluster, household and line number.
- `rotulo_esperado` must appear in the first variable's label: variables are paired by
  their question text, never by their code (WB4 is education in MICS4 and age in MICS6).

Women are identified by `id_mulher` (survey prefix + cluster, household and line number).
Everything written by main() to data/processed/ is individual-level and must never be
committed; only the aggregated prevalence tables go to reports/.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

try:  # imported as src.recipes (from the repository root)
    from .harmonize import harmonize_all
    from .load import REPO_ROOT, load_dhs, load_mics4, load_mics6
except ImportError:  # imported with src/ on sys.path
    from harmonize import harmonize_all
    from load import REPO_ROOT, load_dhs, load_mics4, load_mics6

RECIPES_PATH = REPO_ROOT / "config" / "receitas.csv"
PROCESSED_DIR = REPO_ROOT / "data" / "processed"
REPORTS_DIR = REPO_ROOT / "reports" / "etapa1"

SURVEY_ORDER = ["MICS4 2010-11", "AfDHS 2015", "MICS6 2022-23"]  # same order as harmonize_all()

SURVEYS = {
    "MICS4 2010-11": {
        "loader": load_mics4, "file": "wm", "prefix": "M4",
        "keys": ["HH1", "HH2", "LN"], "completed": ("WM7", 1),
        "cluster": "HH1", "weight": "wmweight", "extra": [],
    },
    "AfDHS 2015": {
        "loader": load_dhs, "file": "IR", "prefix": "D15",
        "keys": ["v001", "v002", "v003"], "completed": ("v015", 1),
        "cluster": "v021", "weight": "v005", "extra": ["awfactt"],
    },
    "MICS6 2022-23": {
        "loader": load_mics6, "file": "wm", "prefix": "M6",
        "keys": ["HH1", "HH2", "LN"], "completed": ("WM17", 1),
        "cluster": "HH1", "weight": "wmweight", "extra": ["WDOBLC"],
    },
}

# Universes: which women an item applies to. Outside it the item is NaN.
UNIVERSE_VARS = {
    "parto_2a": {
        "MICS4 2010-11": ["CM13"],
        "AfDHS 2015": ["v008", "b3_01", "midx_1"],
        "MICS6 2022-23": ["CM17"],
    },
    "casada_25_49": {  # ever married, 25-49 (same as harmonize.py: MSTATUS / v502 and age)
        "MICS4 2010-11": ["MSTATUS", "WB2"],
        "AfDHS 2015": ["v502", "v012"],
        "MICS6 2022-23": ["MSTATUS", "WB4"],
    },
    "atual_casada_25_49": {  # currently married, 25-49
        "MICS4 2010-11": ["MSTATUS", "WB2"],
        "AfDHS 2015": ["v502", "v012"],
        "MICS6 2022-23": ["MSTATUS", "WB4"],
    },
}

MARRIAGE = {  # marital status variable, codes for (ever married, currently married), age
    "MICS4 2010-11": ("MSTATUS", (1, 2), (1,), "WB2"),
    "AfDHS 2015": ("v502", (1, 2), (1,), "v012"),
    "MICS6 2022-23": ("MSTATUS", (1, 2), (1,), "WB4"),
}

ROSTER_PREFIX = "hl."  # MICS household roster variables, joined by HH1, HH2, LN = HL1

# MICS6 dates are Shamsi CMC with base 1200: cmc = (year - 1200) * 12 + month.
# The Taliban took Kabul on 15 August 2021 (24 Asad 1400); births from Sunbula 1400
# (month 6, from 23 August 2021) on are counted as after the takeover.
MICS6_CMC_AFTER_TAKEOVER = (1400 - 1200) * 12 + 6


def universe(raw: pd.DataFrame, survey: str, name: str) -> pd.Series:
    """Boolean mask of the women inside a universe."""
    if name == "parto_2a":  # last live birth in the 2 years before the interview
        if survey == "MICS4 2010-11":
            return raw["CM13"] == "Y"
        if survey == "MICS6 2022-23":
            return raw["CM17"] == 1
        if survey == "AfDHS 2015":  # same window as harmonize.py
            return ((raw["v008"] - raw["b3_01"]) < 24) & (raw["midx_1"] == 1)
    if name in ("casada_25_49", "atual_casada_25_49"):
        status, ever, current, age = MARRIAGE[survey]
        codes = ever if name == "casada_25_49" else current
        return raw[status].isin(codes) & raw[age].between(25, 49)
    raise ValueError(f"Unknown universe {name!r} for {survey!r}")


# ---------------------------------------------------------------------------
# recipes


def _split(value) -> list[str]:
    if value is None or (isinstance(value, float) and np.isnan(value)) or value == "":
        return []
    return [v.strip() for v in str(value).split(";") if v.strip()]


def parse_params(text) -> dict[str, list[str]]:
    """'sim=1;2 nao=0 sem_pn=MN1:2' -> {'sim': ['1', '2'], 'nao': ['0'], 'sem_pn': ['MN1:2']}."""
    out = {}
    for token in str(text).split() if isinstance(text, str) else []:
        key, _, value = token.partition("=")
        out[key] = _split(value)
    return out


def _codes(tokens: list[str]) -> set[float]:
    """['21-36', '76'] -> {21.0, ..., 36.0, 76.0}."""
    out = set()
    for t in tokens:
        if "-" in t:
            lo, hi = (int(x) for x in t.split("-"))
            out.update(float(c) for c in range(lo, hi + 1))
        else:
            out.add(float(t))
    return out


def read_recipes(path: Path = RECIPES_PATH, tema: str | None = None) -> pd.DataFrame:
    rec = pd.read_csv(path, dtype=str, keep_default_na=False)
    bad = set(rec["pesquisa"]) - set(SURVEYS)
    if bad:
        raise ValueError(f"Unknown survey(s) in {path.name}: {sorted(bad)}")
    bad = set(rec["regra"]) - set(RULES)
    if bad:
        raise ValueError(f"Unknown rule(s) in {path.name}: {sorted(bad)}")
    dup = rec.duplicated(["tema", "item", "pesquisa"])
    if dup.any():
        raise ValueError(f"Duplicated recipe rows: {rec.loc[dup, ['tema', 'item', 'pesquisa']].values.tolist()}")
    if tema is not None:
        rec = rec[rec["tema"] == tema]
        if rec.empty:
            raise ValueError(f"No recipes for theme {tema!r}")
    return rec.reset_index(drop=True)


def _rule_codigo(raw, variables, params):
    """One variable: 1 if code in sim, 0 if in nao, NaN otherwise."""
    (var,) = variables
    out = pd.Series(np.nan, index=raw.index)
    out[raw[var].isin(_codes(params["sim"]))] = 1.0
    out[raw[var].isin(_codes(params["nao"]))] = 0.0
    return out


def _rule_minimo(raw, variables, params):
    """One count variable: 1 if >= min, 0 if below, NaN if missing or in ausente."""
    (var,) = variables
    x = raw[var].where(~raw[var].isin(_codes(params.get("ausente", []))))
    out = (x >= float(params["min"][0])).astype(float)
    return out.where(x.notna())


def _rule_marcado(raw, variables, params):
    """MICS multiple response: 1 if any letter in sim is ticked, 0 if others only,
    NaN if nothing is ticked or any column says '?'."""
    cols = raw[variables].astype(str).replace({"": np.nan, "nan": np.nan, " ": np.nan})
    valid = cols.notna().any(axis=1) & ~(cols == "?").any(axis=1)
    letters = set(params["sim"])
    hit = pd.concat([raw[c] == c[-1] for c in variables if c[-1] in letters], axis=1).any(axis=1)
    return hit.astype(float).where(valid)


def _rule_algum(raw, variables, params):
    """DHS 0/1 columns: 1 if any is 1, 0 if all are 0, NaN otherwise."""
    cols = raw[variables]
    out = pd.Series(np.nan, index=raw.index)
    out[(cols == 0).all(axis=1)] = 0.0
    out[(cols == 1).any(axis=1)] = 1.0
    return out


def _rule_faixas(raw, variables, params):
    """One age (or count): ordinal item = how many cut-offs it is below.
    'cortes=18;15 valido=5-49' -> 0 if >= 18, 1 if 15-17, 2 if < 15; NaN outside valido."""
    (var,) = variables
    x = raw[var].where(raw[var].isin(_codes(params["valido"])))
    out = sum((x < float(c)).astype(float) for c in params["cortes"])
    return out.where(x.notna())


def _rule_diferenca(raw, variables, params):
    """Two variables A;B: 1 if A - B >= min, 0 if below; NaN if A is in ausente or missing.
    Used for the husband's age minus the woman's age."""
    a, b = variables
    x = raw[a].where(~raw[a].isin(_codes(params.get("ausente", [])))) - raw[b]
    out = (x >= float(params["min"][0])).astype(float)
    return out.where(x.notna())


RULES = {
    "codigo": _rule_codigo,
    "faixas": _rule_faixas,
    "diferenca": _rule_diferenca,
    "minimo": _rule_minimo,
    "marcado": _rule_marcado,
    "algum": _rule_algum,
}


def _gate(params) -> tuple[str, set[float]] | None:
    if "sem_pn" not in params:
        return None
    var, _, codes = params["sem_pn"][0].partition(":")
    return var, _codes(codes.split(","))


def apply_recipe(raw: pd.DataFrame, row: pd.Series) -> pd.Series:
    """The item of one recipe row, NaN outside its universe."""
    variables = _split(row["variaveis"])
    params = parse_params(row["parametros"])
    item = RULES[row["regra"]](raw, variables, params)
    gate = _gate(params)
    if gate is not None:
        var, codes = gate
        item[raw[var].isin(codes)] = 0.0
    inside = universe(raw, row["pesquisa"], row["universo"])
    return item.where(inside)


def _needed_columns(rec: pd.DataFrame, survey: str) -> list[str]:
    s = SURVEYS[survey]
    cols = list(s["keys"]) + [s["completed"][0], s["cluster"], s["weight"]] + list(s["extra"])
    for _, row in rec[rec["pesquisa"] == survey].iterrows():
        cols += [v for v in _split(row["variaveis"]) if not v.startswith(ROSTER_PREFIX)]
        gate = _gate(parse_params(row["parametros"]))
        if gate:
            cols.append(gate[0])
        cols += UNIVERSE_VARS[row["universo"]][survey]
    return list(dict.fromkeys(cols))


def make_id(raw: pd.DataFrame, survey: str) -> pd.Series:
    s = SURVEYS[survey]
    parts = [raw[k].astype(int).astype(str) for k in s["keys"]]
    out = s["prefix"] + "-" + parts[0]
    for p in parts[1:]:
        out = out + "-" + p
    return out


def load_raw(survey: str, rec: pd.DataFrame) -> tuple[pd.DataFrame, object]:
    """Completed interviews of one survey, in file order (the order harmonize.py keeps)."""
    s = SURVEYS[survey]
    raw, meta = s["loader"](s["file"], columns=_needed_columns(rec, survey))
    var, code = s["completed"]
    raw = raw[raw[var] == code].reset_index(drop=True)
    roster = sorted({v for v in rec.loc[rec["pesquisa"] == survey, "variaveis"].map(_split).sum()
                     if v.startswith(ROSTER_PREFIX)})
    if roster:
        hl, _ = s["loader"]("hl", columns=["HH1", "HH2", "HL1"] + [v[len(ROSTER_PREFIX):] for v in roster])
        hl = hl.rename(columns={"HL1": "LN", **{v[len(ROSTER_PREFIX):]: v for v in roster}})
        n = len(raw)
        raw = raw.merge(hl, on=["HH1", "HH2", "LN"], how="left", validate="one_to_one")
        if len(raw) != n:
            raise ValueError(f"{survey}: roster join changed the number of women")
    raw["id_mulher"] = make_id(raw, survey)
    if raw["id_mulher"].duplicated().any():
        raise ValueError(f"{survey}: id_mulher is not unique")
    return raw, meta


def check_recipes(rec: pd.DataFrame) -> list[str]:
    """Problems found: missing variables or labels that do not match the recipe."""
    problems = []
    for survey in SURVEY_ORDER:
        sub = rec[rec["pesquisa"] == survey]
        if sub.empty:
            continue
        s = SURVEYS[survey]
        _, meta = s["loader"](s["file"], metadata_only=True)
        labels = dict(meta.column_names_to_labels)
        if sub["variaveis"].str.contains(ROSTER_PREFIX, regex=False).any():
            _, hl_meta = s["loader"]("hl", metadata_only=True)
            labels.update({ROSTER_PREFIX + k: v for k, v in hl_meta.column_names_to_labels.items()})
        for _, row in sub.iterrows():
            variables = _split(row["variaveis"])
            gate = _gate(parse_params(row["parametros"]))
            for v in variables + ([gate[0]] if gate else []):
                if v not in labels:
                    problems.append(f"{survey} {row['item']}: variable {v} not in file")
            first = variables[0]
            expected = row["rotulo_esperado"].lower()
            label = str(labels.get(first, "")).lower()
            if expected and expected not in label:
                problems.append(f"{survey} {row['item']}: label of {first} is {label!r}, expected {expected!r}")
    return problems


# ---------------------------------------------------------------------------
# outputs


def build_items(tema: str | None = None, rec: pd.DataFrame | None = None) -> pd.DataFrame:
    """Wide table: id_mulher, survey, one column per item (NaN = outside universe or missing)."""
    rec = read_recipes(tema=tema) if rec is None else rec
    problems = check_recipes(rec)
    if problems:
        raise ValueError("Recipe check failed:\n  " + "\n  ".join(problems))
    frames = []
    for survey in SURVEY_ORDER:
        sub = rec[rec["pesquisa"] == survey]
        if sub.empty:
            continue
        raw, _ = load_raw(survey, rec)
        wide = pd.DataFrame({"id_mulher": raw["id_mulher"], "survey": survey})
        for _, row in sub.iterrows():
            wide[row["item"]] = apply_recipe(raw, row)
        frames.append(wide)
    return pd.concat(frames, ignore_index=True)


def to_long(wide: pd.DataFrame, rec: pd.DataFrame) -> pd.DataFrame:
    """respostas.parquet: one row per observed answer (items not asked have no row)."""
    meta = rec[["tema", "item", "pesquisa", "ancora"]].rename(columns={"pesquisa": "survey"})
    long = wide.melt(id_vars=["id_mulher", "survey"], var_name="item", value_name="valor").dropna(subset=["valor"])
    long = long.merge(meta, on=["survey", "item"], how="inner", validate="many_to_one")
    long["ancora"] = long["ancora"] == "sim"
    long["valor"] = long["valor"].astype("int8")
    return long[["id_mulher", "tema", "item", "valor", "ancora"]].reset_index(drop=True)


def build_mulheres() -> pd.DataFrame:
    """harmonize_all() plus id_mulher and one flag per universe.

    Rows are matched by position, as harmonize.py keeps file order; cluster and weight
    are checked row by row so a change in harmonize.py cannot misalign them silently.
    """
    df = harmonize_all()
    parts = []
    for survey in SURVEY_ORDER:
        s = SURVEYS[survey]
        cols = list(s["keys"]) + [s["completed"][0], s["cluster"], s["weight"]] + s["extra"]
        cols += UNIVERSE_VARS["parto_2a"][survey] + UNIVERSE_VARS["atual_casada_25_49"][survey]
        raw, _ = s["loader"](s["file"], columns=list(dict.fromkeys(cols)))
        var, code = s["completed"]
        raw = raw[raw[var] == code].reset_index(drop=True)
        out = pd.DataFrame({"id_mulher": make_id(raw, survey)})
        out["_cluster"] = raw[s["cluster"]].to_numpy()
        out["_weight"] = (raw["v005"] / 1e6 if survey == "AfDHS 2015" else raw["wmweight"]).to_numpy()
        out["univ_parto"] = universe(raw, survey, "parto_2a").to_numpy()
        out["univ_casada"] = universe(raw, survey, "casada_25_49").to_numpy()
        out["atual_casada_25_49"] = universe(raw, survey, "atual_casada_25_49").to_numpy()
        out["fator_todas"] = raw["awfactt"].to_numpy() / 100 if "awfactt" in raw else np.nan
        if "WDOBLC" in raw:
            after = (raw["WDOBLC"] >= MICS6_CMC_AFTER_TAKEOVER).astype(float).where(raw["WDOBLC"].notna())
            out["parto_pos_ago2021"] = after.where(out["univ_parto"]).to_numpy()
        else:
            out["parto_pos_ago2021"] = np.nan
        parts.append(out)
    ids = pd.concat(parts, ignore_index=True)
    if len(ids) != len(df):
        raise ValueError(f"harmonize_all() has {len(df)} rows, raw files {len(ids)}")
    if not (np.allclose(ids["_cluster"].astype(float), df["cluster"].astype(float))
            and np.allclose(ids["_weight"], df["weight"])):
        raise ValueError("Rows of harmonize_all() and of the raw files are not aligned")
    df.insert(0, "id_mulher", ids["id_mulher"])
    df["univ_parto"] = ids["univ_parto"].to_numpy()
    df["casada_25_49"] = (df["ever_married"] == 1) & df["age"].between(25, 49)
    if not (df["casada_25_49"].to_numpy() == ids["univ_casada"].to_numpy()).all():
        raise ValueError("casada_25_49 from harmonize.py differs from the casada_25_49 universe")
    df["atual_casada_25_49"] = ids["atual_casada_25_49"].to_numpy()
    df["parto_pos_ago2021"] = ids["parto_pos_ago2021"].to_numpy()
    df["fator_todas"] = ids["fator_todas"].to_numpy()
    return df


def _wmean(x: pd.Series, w: pd.Series) -> float:
    ok = x.notna()
    return float(np.average(x[ok], weights=w[ok])) if ok.any() else np.nan


def prevalences(wide: pd.DataFrame, mulheres: pd.DataFrame, rec: pd.DataFrame) -> pd.DataFrame:
    """Weighted % of each item by survey: all women in the universe and married 25-49 only."""
    d = wide.merge(mulheres[["id_mulher", "weight", "casada_25_49"]], on="id_mulher", validate="one_to_one")
    rows = []
    for (tema, item), sub_rec in rec.groupby(["tema", "item"], sort=False):
        for survey in SURVEY_ORDER:
            if survey not in set(sub_rec["pesquisa"]):
                continue
            g = d[d["survey"] == survey]
            ordinal = d[item].max() > 1
            levels = range(1, int(d[item].max()) + 1) if ordinal else [None]
            for pop, mask in [("universo", np.ones(len(g), bool)), ("casadas_25_49", g["casada_25_49"].to_numpy())]:
                x = g.loc[mask, item]
                for k in levels:
                    y = x if k is None else (x >= k).astype(float).where(x.notna())
                    rows.append({
                        "tema": tema, "item": item if k is None else f"{item}>={k}", "survey": survey,
                        "populacao": pop, "n": int(y.notna().sum()),
                        "prev_pct": round(100 * _wmean(y, g.loc[mask, "weight"]), 1),
                    })
    return pd.DataFrame(rows)


def main() -> None:
    """Build every theme in config/receitas.csv and write the outputs."""
    rec_all = read_recipes()
    mulheres = build_mulheres()
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    longs = []
    for tema in dict.fromkeys(rec_all["tema"]):
        rec = rec_all[rec_all["tema"] == tema]
        wide = build_items(rec=rec)
        longs.append(to_long(wide, rec))
        prev = prevalences(wide, mulheres, rec)
        prev.to_csv(REPORTS_DIR / f"{tema}_prevalencias.csv", index=False)
        print(f"\n{tema}: weighted % by survey")
        print(prev.pivot_table(index=["item", "populacao"], columns="survey", values="prev_pct", sort=False)
              [[s for s in SURVEY_ORDER if s in set(prev["survey"])]].to_string())
    long = pd.concat(longs, ignore_index=True)
    mulheres.to_parquet(PROCESSED_DIR / "mulheres.parquet", index=False)
    long.to_parquet(PROCESSED_DIR / "respostas.parquet", index=False)
    print(f"\nmulheres.parquet: {len(mulheres)} rows; respostas.parquet: {len(long)} rows (data/processed/, not versioned)")


if __name__ == "__main__":
    main()
