"""Check the Stage 1 outputs against facts already verified (all weighted).

Usage (from the repository root, after `python -m src.recipes`):

    python scripts/check_etapa1.py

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

from src.recipes import PROCESSED_DIR, REPORTS_DIR, SURVEY_ORDER, check_recipes, read_recipes  # noqa: E402

CANDIDATES = REPO_ROOT / "reports" / "harmonizacao" / "itens_comuns" / "itens_candidatos.csv"

failures = 0


def check(name: str, got, expected, tol: float = 0.05) -> None:
    global failures
    got_a, exp_a = np.atleast_1d(np.asarray(got, float)), np.atleast_1d(np.asarray(expected, float))
    ok = got_a.shape == exp_a.shape and np.allclose(got_a, exp_a, atol=tol, equal_nan=True)
    failures += not ok
    fmt = lambda a: " / ".join(f"{v:,.1f}".replace(",", ".") if v % 1 else f"{v:,.0f}".replace(",", ".") for v in a)
    print(f"[{'ok' if ok else 'FALHOU'}] {name}: {fmt(got_a)}" + ("" if ok else f" (esperado {fmt(exp_a)})"))


def wpct(d: pd.DataFrame, col: str) -> float:
    x = d[d[col].notna()]
    return 100 * np.average(x[col], weights=x["weight"])


def by_survey(df: pd.DataFrame, f) -> list:
    return [f(df[df["survey"] == s]) for s in SURVEY_ORDER]


def main() -> int:
    rec = read_recipes()
    problems = check_recipes(rec)
    check("receitas sem variável faltando ou rótulo trocado", len(problems), 0)
    for p in problems:
        print("   ", p)

    m = pd.read_parquet(PROCESSED_DIR / "mulheres.parquet")
    r = pd.read_parquet(PROCESSED_DIR / "respostas.parquet")

    check("mulheres no arquivo", by_survey(m, len), [21290, 29461, 44341])
    check("id_mulher único", m["id_mulher"].duplicated().sum(), 0)
    c = m[m["casada_25_49"]]
    check("casadas 25-49 (n)", by_survey(c, len), [11082, 21549, 21503])
    check("universo do parto, casadas 25-49 (n)", by_survey(c, lambda g: int(g["univ_parto"].sum())), [3194, 7469, 8837])
    check("univ_parto == birth_last_2y do harmonize",
          ((m["univ_parto"] == 1) != (m["birth_last_2y"] == 1)).sum(), 0)
    check("parto com profissional, casadas 25-49 (%)", by_survey(c, lambda g: wpct(g, "skilled_birth_strict")),
          [35.6, 48.4, 67.0])

    def gap(g):
        return wpct(g[g["urban"] == 1], "skilled_birth_strict") - wpct(g[g["urban"] == 0], "skilled_birth_strict")

    check("urbana − rural, parto com profissional (p.p.)", by_survey(c, gap), [40.4, 37.4, 26.8])

    lit = []
    for label, mask in [("nunca casadas", m["ever_married"] == 0),
                        ("casadas 15-24", (m["ever_married"] == 1) & m["age"].between(15, 24)),
                        ("casadas 25-49", m["casada_25_49"])]:
        g = m[mask]
        vals = [wpct(g[g["survey"] == s], "literate") if (g["survey"] == s).any() else np.nan for s in SURVEY_ORDER]
        lit.append((label, vals))
    check("alfabetizadas, nunca casadas (%)", lit[0][1], [29.9, np.nan, 43.7])
    check("alfabetizadas, casadas 15-24 (%)", lit[1][1], [10.3, 19.4, 27.5])
    check("alfabetizadas, casadas 25-49 (%)", lit[2][1], [5.8, 7.2, 13.9])

    # The item built from the recipe must equal harmonize.py's skilled_birth_strict.
    prof = r[r["item"] == "parto_profissional"].set_index("id_mulher")["valor"]
    sbs = m.set_index("id_mulher")["skilled_birth_strict"].dropna()
    same_index = prof.index.sort_values().equals(sbs.index.sort_values())
    check("parto_profissional == skilled_birth_strict (mulheres diferentes)",
          (prof.reindex(sbs.index) != sbs).sum() + (not same_index), 0)

    # Nobody outside the universe has an answer.
    outside = r.merge(m[["id_mulher", "univ_parto"]], on="id_mulher")
    check("respostas fora do universo do parto", (~outside.loc[outside["item"].str.startswith(("pn_", "parto_")),
                                                            "univ_parto"]).sum(), 0)

    # Same weighted prevalences as the anchor mapping (reports/harmonizacao/itens_comuns/).
    if CANDIDATES.is_file():
        cand = pd.read_csv(CANDIDATES).set_index("item")
        prev = pd.read_csv(REPORTS_DIR / "parto_prevalencias.csv")
        prev = prev[prev["populacao"] == "casadas_25_49"]
        for item in dict.fromkeys(prev["item"]):
            got = [prev.loc[(prev["item"] == item) & (prev["survey"] == s), "prev_pct"].item() for s in SURVEY_ORDER]
            exp = cand.loc[item, ["prev_2010", "prev_2015", "prev_2022"]].to_numpy(float)
            check(f"{item} = itens_candidatos.csv (%)", got, exp)
        # Marriage: the ordinal item gives "before 18" (>=1) and "before 15" (>=2).
        prev = pd.read_csv(REPORTS_DIR / "casamento_prevalencias.csv")
        prev = prev[prev["populacao"] == "universo"]
        names = {"idade_casamento>=1": "casou_antes_18", "idade_casamento>=2": "casou_antes_15"}
        for item in dict.fromkeys(prev["item"]):
            cand_item = names.get(item, item)
            got = [prev.loc[(prev["item"] == item) & (prev["survey"] == s), "prev_pct"].item() for s in SURVEY_ORDER]
            exp = cand.loc[cand_item, ["prev_2010", "prev_2015", "prev_2022"]].to_numpy(float)
            check(f"{item} = itens_candidatos.csv {cand_item} (%)", got, exp)
    else:
        print(f"[pulado] {CANDIDATES.relative_to(REPO_ROOT)} não existe")

    # Marriage answers only from ever-married women aged 25-49.
    cas = r[r["tema"] == "casamento"].merge(m[["id_mulher", "casada_25_49"]], on="id_mulher")
    check("respostas de casamento fora das casadas 25-49", (~cas["casada_25_49"]).sum(), 0)
    atual = r[r["item"].isin(["poligamia", "dif_idade_10", "nora_do_chefe"])].merge(
        m[["id_mulher", "atual_casada_25_49"]], on="id_mulher")
    check("respostas fora das atualmente casadas 25-49", (~atual["atual_casada_25_49"]).sum(), 0)
    check("atualmente casadas 25-49 (n)", by_survey(m[m["atual_casada_25_49"]], len), [10767, 20839, 20722])

    after = m[(m["survey"] == "MICS6 2022-23") & (m["univ_parto"])]
    share = 100 * np.average(after["parto_pos_ago2021"], weights=after["weight"])
    print(f"[info] MICS6, partos depois de ago/2021: {share:.1f}% do universo do parto (n = {int(after['parto_pos_ago2021'].sum())})")

    tracked = subprocess.run(["git", "ls-files", "data/processed"], cwd=REPO_ROOT, capture_output=True, text=True).stdout
    ignored = subprocess.run(["git", "check-ignore", "-q", "data/processed/mulheres.parquet"], cwd=REPO_ROOT).returncode == 0
    check("data/processed/ ignorado pelo git", int(bool(tracked.strip())) + int(not ignored), 0)

    print("\nTudo certo." if not failures else f"\n{failures} checagem(ns) falharam.")
    return int(failures > 0)


if __name__ == "__main__":
    sys.exit(main())
