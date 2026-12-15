"""Check the Stage 1 education outputs (women + roster) against reference figures (all weighted).

Usage (from the repository root, after `python -m src.recipes`):

    python scripts/check_etapa1_educacao.py

Reads data/processed/ and reports/etapa1/ and prints one line per check. Exits with 1 if any
check fails. Prints only aggregates.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from src.recipes import (  # noqa: E402
    PROCESSED_DIR,
    REPORTS_DIR,
    SURVEY_ORDER,
    _ROSTER_AGE_BANDS,
    check_recipes,
    read_recipes,
)

CANDIDATES = REPO_ROOT / "reports" / "harmonizacao" / "itens_comuns" / "itens_candidatos.csv"

failures = 0


def check(name: str, got, expected, tol: float = 0.1) -> None:
    global failures
    got_a, exp_a = np.atleast_1d(np.asarray(got, float)), np.atleast_1d(np.asarray(expected, float))
    ok = got_a.shape == exp_a.shape and np.allclose(got_a, exp_a, atol=tol, equal_nan=True)
    failures += not ok
    fmt = lambda a: " / ".join(
        "nan" if np.isnan(v) else (f"{v:,.1f}".replace(",", ".") if v % 1 else f"{v:,.0f}".replace(",", "."))
        for v in a
    )
    print(f"[{'ok' if ok else 'FALHOU'}] {name}: {fmt(got_a)}" + ("" if ok else f" (esperado {fmt(exp_a)})"))


def wpct(series: pd.Series, weights: pd.Series) -> float:
    ok = series.notna() & weights.notna()
    return 100.0 * float(np.average(series[ok], weights=weights[ok])) if ok.any() else np.nan


def main() -> int:
    rec = read_recipes(tema="educacao")
    problems = check_recipes(rec)
    check("receitas de educação sem variável faltando ou rótulo trocado", len(problems), 0, tol=0)
    for p in problems:
        print("   ", p)

    m = pd.read_parquet(PROCESSED_DIR / "mulheres.parquet")
    r = pd.read_parquet(PROCESSED_DIR / "respostas.parquet")
    roster = pd.read_parquet(PROCESSED_DIR / "roster_educacao.parquet")
    prev = pd.read_csv(REPORTS_DIR / "educacao_prevalencias.csv")

    r_edu = r[r["tema"] == "educacao"]
    roster_items = set(rec.loc[rec["arquivo"] == "roster", "item"])
    check("nenhum item do roster entrou em respostas.parquet",
          int(r["item"].isin(roster_items).sum()), 0, tol=0)
    check("id_pessoa único em roster_educacao.parquet",
          int(roster["id_pessoa"].duplicated().sum()), 0, tol=0)

    anchors = set(r_edu.loc[r_edu["ancora"], "item"])
    check("âncoras de educação em respostas.parquet == {edu_nivel, alfabetizada}",
          int(anchors != {"edu_nivel", "alfabetizada"}), 0, tol=0)

    # Wide women education items from respostas.parquet
    edu_wide = r_edu.pivot(index="id_mulher", columns="item", values="valor")
    mw = m.set_index("id_mulher").join(edu_wide, how="left")

    # Values range check
    edu_vals = set(mw["edu_nivel"].dropna().unique())
    check("edu_nivel tem categorias 0..4", int(edu_vals != {0, 1, 2, 3, 4}), 0, tol=0)

    # Literacy matches harmonize.py exactly and reproduces reference prevalences
    lit_recipe = mw["alfabetizada"].dropna()
    lit_harm = mw["literate"].dropna()
    same_lit_idx = lit_recipe.index.sort_values().equals(lit_harm.index.sort_values())
    check("alfabetizada == literate do harmonize.py (mulheres diferentes)",
          int((lit_recipe.reindex(lit_harm.index) != lit_harm).sum()) + int(not same_lit_idx), 0, tol=0)

    for label, mask, exp in [
        ("alfabetizadas, nunca casadas (%)", mw["ever_married"] == 0, [29.9, np.nan, 43.7]),
        ("alfabetizadas, casadas 15-24 (%)", (mw["ever_married"] == 1) & mw["age"].between(15, 24), [10.3, 19.4, 27.5]),
        ("alfabetizadas, casadas 25-49 (%)", mw["casada_25_49"], [5.8, 7.2, 13.9]),
    ]:
        g = mw[mask]
        got = [wpct(g.loc[g["survey"] == s, "alfabetizada"], g.loc[g["survey"] == s, "weight"]) for s in SURVEY_ORDER]
        check(label, got, exp, tol=0.1)

    # Ordinal reproduces binary thresholds (women)
    both_freq = mw["edu_nivel"].notna() & mw["edu_frequentou"].notna()
    check("edu_nivel >= 1 == edu_frequentou (onde ambos observados)",
          int(((mw.loc[both_freq, "edu_nivel"] >= 1).astype(int) != mw.loc[both_freq, "edu_frequentou"]).sum()),
          0, tol=0)
    for k, col in [(2, "edu_6anos"), (3, "edu_9anos"), (4, "edu_12anos")]:
        same_na = (mw["edu_nivel"].notna() != mw[col].notna()).sum()
        ok = mw["edu_nivel"].notna() & mw[col].notna()
        diff = ((mw.loc[ok, "edu_nivel"] >= k).astype(int) != mw.loc[ok, col]).sum()
        check(f"edu_nivel >= {k} == {col} (divergências)", int(same_na + diff), 0, tol=0)

    # Ordinal reproduces binary thresholds (roster)
    for tag in ["15_24", "25_49"]:
        ord_col = f"r_edu_nivel_{tag}"
        freq_col = f"r_frequentou_{tag}"
        both = roster[ord_col].notna() & roster[freq_col].notna()
        check(f"{ord_col} >= 1 == {freq_col} (onde ambos observados)",
              int(((roster.loc[both, ord_col] >= 1).astype(int) != roster.loc[both, freq_col]).sum()),
              0, tol=0)
        for k, col in [(2, f"r_6anos_{tag}"), (3, f"r_9anos_{tag}"), (4, f"r_12anos_{tag}")]:
            same_na = (roster[ord_col].notna() != roster[col].notna()).sum()
            ok = roster[ord_col].notna() & roster[col].notna()
            diff = ((roster.loc[ok, ord_col] >= k).astype(int) != roster.loc[ok, col]).sum()
            check(f"{ord_col} >= {k} == {col} (divergências)", int(same_na + diff), 0, tol=0)

    # Ordinal category sums in educacao_prevalencias.csv == 100%
    ord_prev = prev[prev["item"].isin(["edu_nivel", "r_edu_nivel_15_24", "r_edu_nivel_25_49"])]
    sums = ord_prev.groupby(["item", "survey", "populacao"])["prev_pct"].sum()
    max_sum_err = float((sums - 100.0).abs().max())
    check("soma ponderada das categorias ordinais == 100% (erro máx p.p.)", max_sum_err, 0.0, tol=0.25)

    # Nobody outside universe has a value
    check("respostas de educação sem mulher em mulheres.parquet",
          int((~r_edu["id_mulher"].isin(m["id_mulher"])).sum()), 0, tol=0)
    dhs_never = int(((mw["survey"] == "AfDHS 2015") & (mw["ever_married"] == 0)).sum())
    check("AfDHS 2015 não tem nunca casadas no arquivo de mulheres", dhs_never, 0, tol=0)

    roster_outside = 0
    for item, sub_rec in rec[rec["arquivo"] == "roster"].groupby("item", sort=False):
        univ_name = sub_rec["universo"].iloc[0]
        lo, hi = _ROSTER_AGE_BANDS[univ_name]
        allowed_surveys = set(sub_rec["pesquisa"])
        inside = (
            roster["survey"].isin(allowed_surveys)
            & roster["de_jure"]
            & (roster["sexo"] == 2)
            & roster["idade"].between(lo, hi)
        )
        roster_outside += int(roster.loc[~inside, item].notna().sum())
    check("valores fora do universo em roster_educacao.parquet", roster_outside, 0, tol=0)

    # Reference prevalences from itens_candidatos.csv (all 4. Educação lines)
    if CANDIDATES.is_file():
        cand = pd.read_csv(CANDIDATES)
        cand_edu = cand[cand["construto"] == "4. Educação"].set_index("item")

        # Women items (casadas 25-49)
        wm_items = ["edu_frequentou", "edu_6anos", "edu_9anos", "edu_12anos", "edu_secundario", "alfabetizada"]
        prev_wm = prev[(prev["arquivo"] == "mulheres") & (prev["populacao"] == "casadas_25_49")]
        for item in wm_items:
            got = [prev_wm.loc[(prev_wm["item"] == item) & (prev_wm["survey"] == s), "prev_pct"].item()
                   for s in SURVEY_ORDER]
            exp = cand_edu.loc[item, ["prev_2010", "prev_2015", "prev_2022"]].to_numpy(float)
            check(f"{item} = itens_candidatos.csv (%)", got, exp, tol=0.1)

        # Also check that edu_nivel cumulative shares match itens_candidatos.csv (casadas 25-49)
        c25 = mw[mw["casada_25_49"]]
        for k, ref_item in [(1, "edu_frequentou"), (2, "edu_6anos"), (3, "edu_9anos"), (4, "edu_12anos")]:
            got = [
                wpct((c25.loc[c25["survey"] == s, "edu_nivel"] >= k).astype(float).where(
                    c25.loc[c25["survey"] == s, "edu_nivel"].notna()
                ), c25.loc[c25["survey"] == s, "weight"])
                for s in SURVEY_ORDER
            ]
            exp = cand_edu.loc[ref_item, ["prev_2010", "prev_2015", "prev_2022"]].to_numpy(float)
            check(f"edu_nivel >= {k} = {ref_item} (%)", got, exp, tol=0.1)

        # Roster items (all 12 binary roster items in itens_candidatos.csv)
        prev_r = prev[prev["arquivo"] == "roster"]
        r_ref_items = [
            "r_frequentou_15_24", "r_6anos_15_24", "r_9anos_15_24", "r_12anos_15_24",
            "r_frequentou_25_49", "r_6anos_25_49", "r_9anos_25_49", "r_12anos_25_49",
            "r_frequenta_atual_7_12", "r_frequenta_atual_13_18",
            "r_frequentava_1400_7_12", "r_frequentava_1400_13_18",
        ]
        for item in r_ref_items:
            sub = prev_r[prev_r["item"] == item]
            got = [
                sub.loc[sub["survey"] == s, "prev_pct"].item() if (sub["survey"] == s).any() else np.nan
                for s in SURVEY_ORDER
            ]
            exp = cand_edu.loc[item, ["prev_2010", "prev_2015", "prev_2022"]].to_numpy(float)
            check(f"{item} = itens_candidatos.csv (%)", got, exp, tol=0.1)
    else:
        print(f"[pulado] {CANDIDATES.relative_to(REPO_ROOT)} não existe")

    # Informative notes on known pitfalls (resumo.md sections 3-4)
    m6_r = roster[roster["survey"] == "MICS6 2022-23"]
    p1400_13 = wpct(m6_r["r_frequentava_1400_13_18"], m6_r["peso"])
    p1401_13 = wpct(m6_r["r_frequenta_atual_13_18"], m6_r["peso"])
    print(f"[info] MICS6 meninas 13-18 (mesmas meninas): 1400 = {p1400_13:.1f}% -> 1401 = {p1401_13:.1f}% ({p1401_13 - p1400_13:+.1f} p.p.)")

    no_edu_c25 = mw[mw["casada_25_49"] & (mw["edu_nivel"] == 0)]
    lit_no_edu = [
        wpct(no_edu_c25.loc[no_edu_c25["survey"] == s, "alfabetizada"],
             no_edu_c25.loc[no_edu_c25["survey"] == s, "weight"])
        for s in SURVEY_ORDER
    ]
    print(f"[info] alfabetizadas entre casadas 25-49 sem escolaridade (armadilha MICS6): "
          f"{lit_no_edu[0]:.1f}% / {lit_no_edu[1]:.1f}% / {lit_no_edu[2]:.1f}%")

    tracked = subprocess.run(["git", "ls-files", "data/processed"], cwd=REPO_ROOT, capture_output=True, text=True).stdout
    ign_m = subprocess.run(["git", "check-ignore", "-q", "data/processed/mulheres.parquet"], cwd=REPO_ROOT).returncode == 0
    ign_r = subprocess.run(["git", "check-ignore", "-q", "data/processed/roster_educacao.parquet"], cwd=REPO_ROOT).returncode == 0
    check("data/processed/ (incl. roster_educacao.parquet) ignorado pelo git",
          int(bool(tracked.strip())) + int(not ign_m) + int(not ign_r), 0, tol=0)

    print("\nTudo certo." if not failures else f"\n{failures} checagem(ns) falharam.")
    return int(failures > 0)


if __name__ == "__main__":
    sys.exit(main())
