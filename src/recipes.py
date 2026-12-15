"""Build the IRT items of each theme from the recipes in config/receitas.csv (Stage 1).

Usage (from the repository root):

    python -m src.recipes            # writes data/processed/{mulheres,respostas,roster_educacao}.parquet
                                     # and reports/etapa1/<tema>_prevalencias.csv

    from src.recipes import build_items, build_mulheres, build_roster
    wide = build_items("parto")       # one row per woman, one column per item
    mulheres = build_mulheres()       # harmonize_all() + id_mulher + universe flags
    roster = build_roster("educacao") # one row per household member, one column per roster item

Each recipe row says, for one item in one survey, which file (`mulheres` or `roster`) and
which variables to read, and how to turn them into 0/1 or ordinal 0..k values (see RULES).
Common rules for every theme:

- Higher value = more of the theme.
- Outside the item's universe = missing (NaN), never 0.
- Gates (`sem_pn=VAR:code`, `nunca=VAR:code` force 0; `forca_sim=VAR:code` forces 1) handle
  questionnaire skips (e.g. no antenatal care, never attended school, or secondary+ literacy).
- MICS ticked answers: '' = not ticked, letter = ticked, '?' = no answer (NaN).
- Ordinal items (rule `faixas`) take 0, 1, 2...; the prevalence table reports the % at or
  above each level (`idade_casamento>=1` = married before 18, `>=2` = before 15).
- A variable written `hl.HL3` comes from the MICS household roster (hl file), joined to the
  woman by cluster, household and line number.
- `rotulo_esperado` must appear in the first variable's label: variables are paired by
  their question text, never by their code (WB4 is education in MICS4 and age in MICS6).

Women are identified by `id_mulher` and roster members by `id_pessoa` (survey prefix +
cluster, household and line number). Everything written by main() to data/processed/ is
individual-level and must never be committed; only aggregated prevalence tables go to reports/.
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

ROSTER_SURVEYS = {
    "MICS4 2010-11": {
        "loader": load_mics4, "file": "hl", "prefix": "M4",
        "keys": ["HH1", "HH2", "HL1"], "completed": None,
        "cluster": "HH1", "weight": "hhweight",
        "sex": "HL4", "age": "HL6", "de_jure": None, "extra": ["schage"],
    },
    "AfDHS 2015": {
        "loader": load_dhs, "file": "PR", "prefix": "D15",
        "keys": ["hv001", "hv002", "hvidx"], "completed": ("hv015", 1),
        "cluster": "hv021", "weight": "hv005",
        "sex": "hv104", "age": "hv105", "de_jure": "hv102", "extra": [],
    },
    "MICS6 2022-23": {
        "loader": load_mics6, "file": "hl", "prefix": "M6",
        "keys": ["HH1", "HH2", "HL1"], "completed": None,
        "cluster": "HH1", "weight": "hhweight",
        "sex": "HL4", "age": "HL6", "de_jure": None, "extra": ["schage"],
    },
}

SURVEY_FILES = {
    "mulheres": SURVEYS,
    "roster": ROSTER_SURVEYS,
}

# Universes: which women or roster members an item applies to. Outside it the item is NaN.
_ROSTER_AGE_BANDS = {
    "roster_f_7_12": (7, 12),
    "roster_f_13_18": (13, 18),
    "roster_f_15_24": (15, 24),
    "roster_f_25_49": (25, 49),
}

_ROSTER_POP_LABELS = {
    "roster_f_7_12": "meninas_7_12",
    "roster_f_13_18": "meninas_13_18",
    "roster_f_15_24": "mulheres_15_24",
    "roster_f_25_49": "mulheres_25_49",
}

ORDINAL_EDU_LABELS = {
    0: "0_nunca",
    1: "1_lt6",
    2: "2_6a8",
    3: "3_9a11",
    4: "4_12mais",
}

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
    "todas": {s: [] for s in SURVEY_ORDER},
    **{
        name: {
            "MICS4 2010-11": ["HL4", "HL6"],
            "AfDHS 2015": ["hv102", "hv104", "hv105"],
            "MICS6 2022-23": ["HL4", "HL6"],
        }
        for name in _ROSTER_AGE_BANDS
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
    """Boolean mask of the women or roster members inside a universe."""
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
    if name == "todas":  # all interviewed women (caveat: AfDHS 2015 is ever-married only)
        return pd.Series(True, index=raw.index)
    if name in _ROSTER_AGE_BANDS:
        lo, hi = _ROSTER_AGE_BANDS[name]
        if survey == "AfDHS 2015":  # de jure (usual resident) females, interview age
            return (raw["hv102"] == 1) & (raw["hv104"] == 2) & raw["hv105"].between(lo, hi)
        if survey in ("MICS4 2010-11", "MICS6 2022-23"):  # females, interview age (HL6)
            return (raw["HL4"] == 2) & raw["HL6"].between(lo, hi)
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


def read_recipes(
    path: Path = RECIPES_PATH,
    tema: str | None = None,
    arquivo: str | None = None,
) -> pd.DataFrame:
    rec = pd.read_csv(path, dtype=str, keep_default_na=False)
    if "arquivo" not in rec.columns:
        rec.insert(1, "arquivo", "mulheres")
    bad = set(rec["arquivo"]) - set(SURVEY_FILES)
    if bad:
        raise ValueError(f"Unknown file target(s) in {path.name}: {sorted(bad)}")
    bad = set(rec["pesquisa"]) - set(SURVEYS)
    if bad:
        raise ValueError(f"Unknown survey(s) in {path.name}: {sorted(bad)}")
    bad = set(rec["regra"]) - set(RULES)
    if bad:
        raise ValueError(f"Unknown rule(s) in {path.name}: {sorted(bad)}")
    dup = rec.duplicated(["tema", "arquivo", "item", "pesquisa"])
    if dup.any():
        raise ValueError(
            f"Duplicated recipe rows: {rec.loc[dup, ['tema', 'arquivo', 'item', 'pesquisa']].values.tolist()}"
        )
    if tema is not None:
        rec = rec[rec["tema"] == tema]
        if rec.empty:
            raise ValueError(f"No recipes for theme {tema!r}")
    if arquivo is not None:
        rec = rec[rec["arquivo"] == arquivo]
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


def _anos_completos(raw: pd.DataFrame, variables: list[str], params: dict[str, list[str]]) -> tuple[pd.Series, pd.Series]:
    """Derive (attended_primary_plus, completed_years) from level + grade (+ completion flag)."""
    if len(variables) == 2:
        nivel_var, serie_var = variables
        concluiu_var = None
    elif len(variables) == 3:
        nivel_var, serie_var, concluiu_var = variables
    else:
        raise ValueError(f"Expected 2 or 3 variables for completed years, got {variables}")

    sem = _codes(params["sem"])
    com = _codes(params["com"])
    ausente = _codes(params.get("ausente", []))

    frequentou = pd.Series(np.nan, index=raw.index)
    frequentou[raw[nivel_var].isin(sem)] = 0.0
    frequentou[raw[nivel_var].isin(com)] = 1.0
    for var, codes, val in _gates(params):
        if val == 0.0:
            frequentou[raw[var].isin(codes)] = 0.0

    anos = pd.Series(np.nan, index=raw.index, dtype=float)
    anos[frequentou == 0.0] = 0.0
    serie = raw[serie_var].astype(float)
    serie_ok = serie.notna() & ~serie.isin(ausente)
    if concluiu_var is not None:
        completo = _codes(params["completo"])
        incompleto = _codes(params["incompleto"])
        ok = (frequentou == 1.0) & serie_ok & raw[concluiu_var].isin(completo | incompleto)
        anos[ok] = serie[ok] - raw.loc[ok, concluiu_var].isin(incompleto).astype(float)
    else:
        ok = (frequentou == 1.0) & serie_ok
        anos[ok] = serie[ok]
    return frequentou, anos


def _rule_escolaridade_ordinal(raw, variables, params):
    """Ordinal schooling from level + completed years:
    0 = never attended (or ECE only), 1 = attended but < cut[0], 2..k by cortes."""
    frequentou, anos = _anos_completos(raw, variables, params)
    cortes = [float(c) for c in params["cortes"]]
    out = pd.Series(np.nan, index=raw.index)
    out[frequentou == 0.0] = 0.0
    ok = (frequentou == 1.0) & anos.notna()
    vals = np.ones(int(ok.sum()), dtype=float)
    a = anos[ok].to_numpy()
    for c in cortes:
        vals += (a >= c)
    out[ok] = vals
    return out


def _rule_escolaridade_minimo(raw, variables, params):
    """Binary threshold on completed years derived from level + grade (+ completion)."""
    frequentou, anos = _anos_completos(raw, variables, params)
    limiar = float(params["min"][0])
    out = pd.Series(np.nan, index=raw.index)
    out[frequentou == 0.0] = 0.0
    ok = (frequentou == 1.0) & anos.notna()
    out[ok] = (anos[ok] >= limiar).astype(float)
    return out


def _rule_frequencia(raw, variables, params):
    """School attendance in a given school year from (attendance_flag, level_attended):
    1 if attended at primary+ level, 0 if did not attend or ECE/preschool only, NaN otherwise."""
    freq_var, nivel_var = variables
    out = pd.Series(np.nan, index=raw.index)
    freq_sim = _codes(params["freq_sim"])
    freq_nao = _codes(params["freq_nao"])
    nivel_sim = _codes(params["nivel_sim"])
    nivel_nao = _codes(params["nivel_nao"])
    out[raw[freq_var].isin(freq_nao)] = 0.0
    out[raw[freq_var].isin(freq_sim) & raw[nivel_var].isin(nivel_nao)] = 0.0
    out[raw[freq_var].isin(freq_sim) & raw[nivel_var].isin(nivel_sim)] = 1.0
    return out


RULES = {
    "codigo": _rule_codigo,
    "faixas": _rule_faixas,
    "diferenca": _rule_diferenca,
    "minimo": _rule_minimo,
    "marcado": _rule_marcado,
    "algum": _rule_algum,
    "escolaridade_ordinal": _rule_escolaridade_ordinal,
    "escolaridade_minimo": _rule_escolaridade_minimo,
    "frequencia": _rule_frequencia,
}


_GATE_VALUES = {
    "sem_pn": 0.0,
    "nunca": 0.0,
    "forca_sim": 1.0,
}


def _gates(params) -> list[tuple[str, set[float], float]]:
    out = []
    for key, fill_value in _GATE_VALUES.items():
        if key in params:
            for spec in params[key]:
                var, _, codes = spec.partition(":")
                out.append((var, _codes(codes.split(",")), fill_value))
    return out


def apply_recipe(raw: pd.DataFrame, row: pd.Series) -> pd.Series:
    """The item of one recipe row, NaN outside its universe."""
    variables = _split(row["variaveis"])
    params = parse_params(row["parametros"])
    item = RULES[row["regra"]](raw, variables, params)
    for var, codes, val in _gates(params):
        item[raw[var].isin(codes)] = val
    inside = universe(raw, row["pesquisa"], row["universo"])
    return item.where(inside)


def _needed_columns(rec: pd.DataFrame, survey: str, arquivo: str = "mulheres") -> list[str]:
    s = SURVEY_FILES[arquivo][survey]
    cols = list(s["keys"]) + [s["cluster"], s["weight"]] + list(s["extra"])
    if s["completed"] is not None:
        cols.append(s["completed"][0])
    if arquivo == "roster":
        cols += [s["sex"], s["age"]]
        if s["de_jure"] is not None:
            cols.append(s["de_jure"])
    sub = rec[(rec["pesquisa"] == survey) & (rec["arquivo"] == arquivo)]
    for _, row in sub.iterrows():
        cols += [v for v in _split(row["variaveis"]) if not v.startswith(ROSTER_PREFIX)]
        for var, _, _ in _gates(parse_params(row["parametros"])):
            cols.append(var)
        cols += UNIVERSE_VARS[row["universo"]][survey]
    return list(dict.fromkeys(cols))


def make_id(raw: pd.DataFrame, survey: str, arquivo: str = "mulheres") -> pd.Series:
    s = SURVEY_FILES[arquivo][survey]
    parts = [raw[k].astype(int).astype(str) for k in s["keys"]]
    out = s["prefix"] + "-" + parts[0]
    for p in parts[1:]:
        out = out + "-" + p
    return out


def load_raw(survey: str, rec: pd.DataFrame, arquivo: str = "mulheres") -> tuple[pd.DataFrame, object]:
    """Load one survey file (`mulheres` or `roster`), keeping completed interviews in file order."""
    s = SURVEY_FILES[arquivo][survey]
    raw, meta = s["loader"](s["file"], columns=_needed_columns(rec, survey, arquivo=arquivo))
    if s["completed"] is not None:
        var, code = s["completed"]
        raw = raw[raw[var] == code].reset_index(drop=True)
    if arquivo == "mulheres":
        roster = sorted({v for v in rec.loc[(rec["pesquisa"] == survey) & (rec["arquivo"] == "mulheres"), "variaveis"]
                         .map(_split).sum() if v.startswith(ROSTER_PREFIX)})
        if roster:
            hl, _ = s["loader"]("hl", columns=["HH1", "HH2", "HL1"] + [v[len(ROSTER_PREFIX):] for v in roster])
            hl = hl.rename(columns={"HL1": "LN", **{v[len(ROSTER_PREFIX):]: v for v in roster}})
            n = len(raw)
            raw = raw.merge(hl, on=["HH1", "HH2", "LN"], how="left", validate="one_to_one")
            if len(raw) != n:
                raise ValueError(f"{survey}: roster join changed the number of women")
    id_col = "id_mulher" if arquivo == "mulheres" else "id_pessoa"
    raw[id_col] = make_id(raw, survey, arquivo=arquivo)
    if raw[id_col].duplicated().any():
        raise ValueError(f"{survey} ({arquivo}): {id_col} is not unique")
    return raw, meta


def check_recipes(rec: pd.DataFrame) -> list[str]:
    """Problems found: missing variables or labels that do not match the recipe."""
    problems = []
    for arquivo in dict.fromkeys(rec["arquivo"]):
        for survey in SURVEY_ORDER:
            sub = rec[(rec["arquivo"] == arquivo) & (rec["pesquisa"] == survey)]
            if sub.empty:
                continue
            s = SURVEY_FILES[arquivo][survey]
            _, meta = s["loader"](s["file"], metadata_only=True)
            labels = dict(meta.column_names_to_labels)
            if arquivo == "mulheres" and sub["variaveis"].str.contains(ROSTER_PREFIX, regex=False).any():
                _, hl_meta = s["loader"]("hl", metadata_only=True)
                labels.update({ROSTER_PREFIX + k: v for k, v in hl_meta.column_names_to_labels.items()})
            for _, row in sub.iterrows():
                variables = _split(row["variaveis"])
                gate_vars = [v for v, _, _ in _gates(parse_params(row["parametros"]))]
                for v in variables + gate_vars:
                    if v not in labels:
                        problems.append(f"{survey} ({arquivo}) {row['item']}: variable {v} not in file")
                first = variables[0]
                expected = row["rotulo_esperado"].lower()
                label = str(labels.get(first, "")).lower()
                if expected and expected not in label:
                    problems.append(
                        f"{survey} ({arquivo}) {row['item']}: label of {first} is {label!r}, expected {expected!r}"
                    )
    return problems


# ---------------------------------------------------------------------------
# outputs


def build_items(tema: str | None = None, rec: pd.DataFrame | None = None) -> pd.DataFrame:
    """Wide table for women's file items: id_mulher, survey, one column per item."""
    rec = read_recipes(tema=tema, arquivo="mulheres") if rec is None else rec[rec["arquivo"] == "mulheres"]
    problems = check_recipes(rec)
    if problems:
        raise ValueError("Recipe check failed:\n  " + "\n  ".join(problems))
    frames = []
    for survey in SURVEY_ORDER:
        sub = rec[rec["pesquisa"] == survey]
        if sub.empty:
            continue
        raw, _ = load_raw(survey, rec, arquivo="mulheres")
        wide = pd.DataFrame({"id_mulher": raw["id_mulher"], "survey": survey})
        for _, row in sub.iterrows():
            wide[row["item"]] = apply_recipe(raw, row)
        frames.append(wide)
    return pd.concat(frames, ignore_index=True)


def build_roster(tema: str | None = "educacao", rec: pd.DataFrame | None = None) -> pd.DataFrame:
    """Wide table for household roster items: id_pessoa, survey, demographics, weight, items."""
    rec = read_recipes(tema=tema, arquivo="roster") if rec is None else rec[rec["arquivo"] == "roster"]
    problems = check_recipes(rec)
    if problems:
        raise ValueError("Recipe check failed:\n  " + "\n  ".join(problems))
    item_order = list(dict.fromkeys(rec["item"]))
    frames = []
    for survey in SURVEY_ORDER:
        sub = rec[rec["pesquisa"] == survey]
        if sub.empty:
            continue
        s = ROSTER_SURVEYS[survey]
        raw, _ = load_raw(survey, rec, arquivo="roster")
        peso = raw[s["weight"]] / 1e6 if survey == "AfDHS 2015" else raw[s["weight"]]
        idade = raw[s["age"]].where(raw[s["age"]] < 98).astype(float)
        if "schage" in raw:
            schage = raw["schage"].where(raw["schage"] < 95).astype(float)
        else:
            schage = pd.Series(np.nan, index=raw.index)
        de_jure = (raw[s["de_jure"]] == 1) if s["de_jure"] is not None else pd.Series(True, index=raw.index)
        wide = pd.DataFrame({
            "id_pessoa": raw["id_pessoa"],
            "survey": survey,
            "cluster": raw[s["cluster"]],
            "idade": idade,
            "schage": schage,
            "sexo": raw[s["sex"]].where(raw[s["sex"]].isin([1, 2])).astype(float),
            "de_jure": de_jure.to_numpy(bool),
            "peso": peso.astype(float),
        })
        for _, row in sub.iterrows():
            wide[row["item"]] = apply_recipe(raw, row)
        frames.append(wide)
    out = pd.concat(frames, ignore_index=True)
    meta_cols = ["id_pessoa", "survey", "cluster", "idade", "schage", "sexo", "de_jure", "peso"]
    return out[meta_cols + [c for c in item_order if c in out.columns]]


def to_long(wide: pd.DataFrame, rec: pd.DataFrame) -> pd.DataFrame:
    """respostas.parquet: one row per observed answer (items not asked have no row).
    `valor` is int8 and supports binary (0/1) as well as ordinal (0..k) items."""
    rec_wm = rec[rec["arquivo"] == "mulheres"]
    meta = rec_wm[["tema", "item", "pesquisa", "ancora"]].rename(columns={"pesquisa": "survey"})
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
        cols = list(s["keys"]) + [s["completed"][0], s["cluster"], s["weight"]] + list(s["extra"])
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
    ok = x.notna() & w.notna()
    return float(np.average(x[ok], weights=w[ok])) if ok.any() else np.nan


def prevalences(wide: pd.DataFrame, mulheres: pd.DataFrame, rec: pd.DataFrame) -> pd.DataFrame:
    """Weighted % of each binary women's item by survey: all in universe and married 25-49."""
    rec_wm = rec[rec["arquivo"] == "mulheres"]
    d = wide.merge(mulheres[["id_mulher", "weight", "casada_25_49"]], on="id_mulher", validate="one_to_one")
    rows = []
    for (tema, item), sub_rec in rec_wm.groupby(["tema", "item"], sort=False):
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


def _append_prev_rows(
    rows: list[dict],
    tema: str,
    arquivo: str,
    item: str,
    survey: str,
    pop: str,
    x: pd.Series,
    w: pd.Series,
    is_ordinal: bool,
) -> None:
    ok = x.notna() & w.notna()
    n = int(ok.sum())
    if n == 0:
        return
    xv, wv = x[ok], w[ok]
    if is_ordinal:
        for code, cat_label in ORDINAL_EDU_LABELS.items():
            pct = round(100 * float(np.average((xv == code).astype(float), weights=wv)), 1)
            rows.append({
                "tema": tema, "arquivo": arquivo, "item": item, "categoria": cat_label,
                "survey": survey, "populacao": pop, "n": n, "prev_pct": pct,
            })
    else:
        pct = round(100 * float(np.average(xv, weights=wv)), 1)
        rows.append({
            "tema": tema, "arquivo": arquivo, "item": item, "categoria": "1",
            "survey": survey, "populacao": pop, "n": n, "prev_pct": pct,
        })


def education_prevalences(
    wide: pd.DataFrame,
    mulheres: pd.DataFrame,
    roster: pd.DataFrame,
    rec: pd.DataFrame,
) -> pd.DataFrame:
    """Weighted % for education items (women + roster), including full category distributions
    for ordinal items (`edu_nivel`, `r_edu_nivel_15_24`, `r_edu_nivel_25_49`)."""
    rows: list[dict] = []

    rec_wm = rec[rec["arquivo"] == "mulheres"]
    if not rec_wm.empty:
        d = wide.merge(
            mulheres[["id_mulher", "weight", "ever_married", "age", "casada_25_49"]],
            on="id_mulher",
            validate="one_to_one",
        )
        for (tema, item), sub_rec in rec_wm.groupby(["tema", "item"], sort=False):
            is_ord = sub_rec["regra"].iloc[0] == "escolaridade_ordinal"
            for survey in SURVEY_ORDER:
                if survey not in set(sub_rec["pesquisa"]):
                    continue
                g = d[d["survey"] == survey]
                pops = [
                    ("todas", np.ones(len(g), bool)),
                    ("casadas_25_49", g["casada_25_49"].to_numpy()),
                    ("casadas_15_24", ((g["ever_married"] == 1) & g["age"].between(15, 24)).to_numpy()),
                    ("nunca_casadas", (g["ever_married"] == 0).to_numpy()),
                ]
                for pop, mask in pops:
                    _append_prev_rows(
                        rows, tema, "mulheres", item, survey, pop,
                        g.loc[mask, item], g.loc[mask, "weight"], is_ord,
                    )

    rec_r = rec[rec["arquivo"] == "roster"]
    if not rec_r.empty:
        for (tema, item), sub_rec in rec_r.groupby(["tema", "item"], sort=False):
            is_ord = sub_rec["regra"].iloc[0] == "escolaridade_ordinal"
            pop = _ROSTER_POP_LABELS[sub_rec["universo"].iloc[0]]
            for survey in SURVEY_ORDER:
                if survey not in set(sub_rec["pesquisa"]):
                    continue
                g = roster[roster["survey"] == survey]
                _append_prev_rows(
                    rows, tema, "roster", item, survey, pop,
                    g[item], g["peso"], is_ord,
                )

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
        rec_wm = rec[rec["arquivo"] == "mulheres"]
        rec_r = rec[rec["arquivo"] == "roster"]

        wide = build_items(rec=rec_wm) if not rec_wm.empty else pd.DataFrame()
        if not wide.empty:
            longs.append(to_long(wide, rec_wm))

        roster = pd.DataFrame()
        if not rec_r.empty:
            roster = build_roster(rec=rec_r)
            roster_path = PROCESSED_DIR / f"roster_{tema}.parquet"
            roster.to_parquet(roster_path, index=False)
            print(f"\nroster_{tema}.parquet: {len(roster)} rows (data/processed/, not versioned)")

        has_ordinal = (rec["regra"] == "escolaridade_ordinal").any()
        if has_ordinal or not rec_r.empty:
            prev = education_prevalences(wide, mulheres, roster, rec)
            prev.to_csv(REPORTS_DIR / f"{tema}_prevalencias.csv", index=False)
            print(f"\n{tema}: weighted % by survey")
            print(
                prev.pivot_table(
                    index=["arquivo", "item", "categoria", "populacao"],
                    columns="survey",
                    values="prev_pct",
                    sort=False,
                )[[s for s in SURVEY_ORDER if s in set(prev["survey"])]].to_string()
            )
        else:
            prev = prevalences(wide, mulheres, rec_wm)
            prev.to_csv(REPORTS_DIR / f"{tema}_prevalencias.csv", index=False)
            print(f"\n{tema}: weighted % by survey")
            print(
                prev.pivot_table(index=["item", "populacao"], columns="survey", values="prev_pct", sort=False)
                [[s for s in SURVEY_ORDER if s in set(prev["survey"])]].to_string()
            )

    long = pd.concat(longs, ignore_index=True)
    mulheres.to_parquet(PROCESSED_DIR / "mulheres.parquet", index=False)
    long.to_parquet(PROCESSED_DIR / "respostas.parquet", index=False)
    print(f"\nmulheres.parquet: {len(mulheres)} rows; respostas.parquet: {len(long)} rows (data/processed/, not versioned)")


if __name__ == "__main__":
    main()
