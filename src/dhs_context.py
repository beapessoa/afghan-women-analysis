"""Themes only AfDHS 2015 measured: decisions, marital control, spousal violence, barriers to
health care, work and assets, plus the wife-beating norms that MICS4 2010-11 also asked.

Builds 0/1 indicators per woman in memory and returns only weighted percentages. Rules
(docs/temas_so_dhs_PT.pdf):
- control and violence use the domestic-violence weight `d005`, only among women selected and
  interviewed in private for that module (`v044 == 1`); everything else uses `v005`;
- estimates from fewer than 25 women are hidden and those from 25-49 are flagged, as in DHS reports;
- violence is never shown by province.

    from src.dhs_context import load_women, table, INDICATORS
    women = load_women()
    table(women, ["controle_3", "fisica_sexual"], by="escolaridade")
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.load import load_dhs, load_mics4

D103 = ["d103a", "d103b", "d103c"]
D105 = ["d105a", "d105b", "d105c", "d105d", "d105e", "d105f", "d105h", "d105i", "d105j", "d105k"]
COLUMNS = [
    "v005", "v012", "v013", "v021", "v022", "v025", "v106", "v150", "v190", "v502", "v505", "v511", "v730",
    "v714", "v731", "v739", "v741", "v743a", "v743b", "v743d", "v743f", "v744a", "v744b", "v744c", "v744d",
    "v744e", "v745a", "v745b", "v467b", "v467c", "v467d", "v467f", "v044", "d005", "d101a", "d101b", "d101c",
    "d101d", "d101e", "d102", "d104", "d106", "d107", "d108", "d111", "d119y", "d121", "d122a", "d128",
    "d129", *D103, *D105,
]
NORMS = {"sai sem avisar": ("v744a", "DV1A"), "descuida dos filhos": ("v744b", "DV1B"),
         "discute com o marido": ("v744c", "DV1C"), "recusa sexo": ("v744d", "DV1D"),
         "queima a comida": ("v744e", "DV1E")}

# name -> (block, label, universe). Universes: "todas" (all interviewed, i.e. ever-married
# women 15-49), "casadas" (currently married), "violencia" (domestic-violence module),
# "violencia_fs" (module women who reported physical or sexual violence), "ganha" (currently
# married women paid in cash).
INDICATORS = {
    "part_saude": ("decisões", "Participa da decisão sobre a própria saúde", "casadas"),
    "part_compras": ("decisões", "Participa da decisão sobre compras grandes", "casadas"),
    "part_visitas": ("decisões", "Participa da decisão sobre visitas à família", "casadas"),
    "part_dinheiro_marido": ("decisões", "Participa da decisão sobre o dinheiro do marido", "casadas"),
    "part_tres": ("decisões", "Participa das três decisões (saúde, compras, visitas)", "casadas"),
    "part_nenhuma": ("decisões", "Não participa de nenhuma das três", "casadas"),
    "decide_proprio_dinheiro": ("decisões", "Participa da decisão sobre o próprio salário", "ganha"),
    "barreira_permissao": ("barreiras", "Precisar de permissão para ir ao médico", "todas"),
    "barreira_dinheiro": ("barreiras", "Conseguir dinheiro para o tratamento", "todas"),
    "barreira_distancia": ("barreiras", "Distância até o serviço de saúde", "todas"),
    "barreira_sozinha": ("barreiras", "Não querer ir sozinha", "todas"),
    "barreira_alguma": ("barreiras", "Pelo menos uma dessas é um grande problema", "todas"),
    "ciume": ("controle", "Tem ciúme se ela fala com outros homens", "violencia"),
    "infidelidade": ("controle", "Acusa de infidelidade", "violencia"),
    "amigas": ("controle", "Não deixa ver as amigas", "violencia"),
    "familia": ("controle", "Limita o contato com a família dela", "violencia"),
    "onde_esta": ("controle", "Insiste em saber onde ela está", "violencia"),
    "controle_3": ("controle", "Três ou mais desses comportamentos", "violencia"),
    "medo": ("controle", "Tem medo do marido (às vezes ou quase sempre)", "violencia"),
    "medo_sempre": ("controle", "Tem medo do marido quase sempre", "violencia"),
    "emocional": ("violência", "Violência emocional", "violencia"),
    "fisica": ("violência", "Violência física", "violencia"),
    "fisica_grave": ("violência", "Violência física grave (chutes, estrangulamento, arma)", "violencia"),
    "sexual": ("violência", "Violência sexual", "violencia"),
    "fisica_sexual": ("violência", "Violência física ou sexual", "violencia"),
    "qualquer": ("violência", "Qualquer violência do marido", "violencia"),
    "emocional_12m": ("violência", "Violência emocional, últimos 12 meses", "violencia"),
    "fisica_sexual_12m": ("violência", "Violência física ou sexual, últimos 12 meses", "violencia"),
    "pai_batia": ("violência", "O pai dela batia na mãe", "violencia"),
    "lesao": ("depois da violência", "Teve lesão (machucado, queimadura, fratura)", "violencia_fs"),
    "buscou_ajuda": ("depois da violência", "Buscou ajuda de alguém", "violencia_fs"),
    "contou": ("depois da violência", "Contou para alguém", "violencia_fs"),
    "trabalha": ("trabalho e bens", "Trabalha atualmente", "todas"),
    "trabalha_dinheiro": ("trabalho e bens", "Trabalha e recebe em dinheiro", "todas"),
    "casa": ("trabalho e bens", "Tem casa (sozinha ou junto)", "todas"),
    "terra": ("trabalho e bens", "Tem terra (sozinha ou junto)", "todas"),
    **{f"norma_{k}": ("normas", f"Justifica bater se ela {k}", "todas") for k in NORMS},
    "norma_alguma": ("normas", "Justifica bater em pelo menos uma situação", "todas"),
}

GROUPS = {
    "idade": "Idade",
    "area": "Área",
    "riqueza": "Riqueza do domicílio",
    "escolaridade": "Escolaridade",
    "idade_casamento": "Idade ao casar",
    "posicao": "Posição no domicílio",
    "poligamia": "Marido tem outra esposa",
    "dif_idade": "Diferença de idade do marido",
    "pai_batia_grupo": "O pai dela batia na mãe",
}


def _yes(s: pd.Series, codes=(1,)) -> pd.Series:
    """1 if the code is in `codes`, 0 otherwise, NaN where the question was not asked."""
    return s.isin(codes).astype(float).where(s.notna())


def load_women() -> pd.DataFrame:
    """One row per woman of the AfDHS 2015 women's file, with weights, groups and indicators.
    Keep it in memory only: never print or save rows."""
    d, _ = load_dhs("IR", columns=COLUMNS)
    out = pd.DataFrame(index=d.index)
    out["w"] = d["v005"] / 1e6
    out["wd"] = d["d005"] / 1e6
    out["cluster"], out["strata"] = d["v021"], d["v022"]
    married = d["v502"] == 1
    dv = d["v044"] == 1

    out["u_todas"] = True
    out["u_casadas"] = married
    out["u_violencia"] = dv
    out["u_ganha"] = married & d["v741"].isin([1, 2])

    # groups
    out["idade"] = pd.cut(d["v012"], [14, 19, 24, 29, 34, 39, 44, 49],
                          labels=["15-19", "20-24", "25-29", "30-34", "35-39", "40-44", "45-49"])
    out["area"] = d["v025"].map({1: "urbana", 2: "rural"})
    out["riqueza"] = d["v190"].map({1: "Q1 mais pobres", 2: "Q2", 3: "Q3", 4: "Q4", 5: "Q5 mais ricas"})
    out["escolaridade"] = d["v106"].map({0: "nenhuma", 1: "primário", 2: "secundário ou mais", 3: "secundário ou mais"})
    out["idade_casamento"] = pd.cut(d["v511"], [0, 14, 17, 49], labels=["antes dos 15", "15-17", "18 ou mais"])
    out["posicao"] = d["v150"].map({1: "chefe", 2: "esposa do chefe", 4: "nora do chefe"}).fillna("outra")
    out["poligamia"] = np.where(married & d["v505"].between(1, 20), "sim",
                                np.where(married & (d["v505"] == 0), "não", None))
    gap = d["v730"].where(d["v730"].between(15, 95)) - d["v012"]
    out["dif_idade"] = np.where(married & gap.notna(), np.where(gap >= 10, "10 anos ou mais", "menos de 10"), None)
    out["pai_batia_grupo"] = d["d121"].map({1: "sim", 0: "não"}).where(dv)

    # decisions (alone or with the husband)
    for k, v in {"saude": "v743a", "compras": "v743b", "visitas": "v743d"}.items():
        out["part_" + k] = d[v].isin([1, 2]).astype(float).where(married)  # missing counts as no, as in the report
    out["part_dinheiro_marido"] = d["v743f"].isin([1, 2]).astype(float).where(married & (d["v743f"] != 7))
    three = out[["part_saude", "part_compras", "part_visitas"]]
    out["part_tres"] = three.min(axis=1, skipna=False)
    out["part_nenhuma"] = (three.sum(axis=1, min_count=3) == 0).astype(float).where(three.notna().all(axis=1))
    out["decide_proprio_dinheiro"] = _yes(d["v739"], (1, 2)).where(out["u_ganha"])
    for k in ("saude", "compras", "visitas", "dinheiro_marido"):
        v = {"saude": "v743a", "compras": "v743b", "visitas": "v743d", "dinheiro_marido": "v743f"}[k]
        out["quem_" + k] = d[v].map({1: "ela sozinha", 2: "ela e o marido", 3: "outra pessoa", 4: "o marido sozinho",
                                     5: "outra pessoa", 6: "outra pessoa"}).where(married)

    # barriers to health care ("big problem")
    for k, v in {"permissao": "v467b", "dinheiro": "v467c", "distancia": "v467d", "sozinha": "v467f"}.items():
        out["barreira_" + k] = _yes(d[v], (1,))
    out["barreira_alguma"] = out[[c for c in out if c.startswith("barreira_")]].max(axis=1)

    # marital control and violence (module women only)
    for k, v in {"ciume": "d101a", "infidelidade": "d101b", "amigas": "d101c", "familia": "d101d", "onde_esta": "d101e"}.items():
        out[k] = _yes(d[v]).where(dv)
    out["n_controle"] = d["d102"].where(dv)
    out["controle_3"] = (d["d102"] >= 3).astype(float).where(dv)
    out["medo"] = _yes(d["d129"], (1, 2)).where(dv)
    out["medo_sempre"] = _yes(d["d129"], (1,)).where(dv)
    out["emocional"] = _yes(d["d104"]).where(dv)
    out["fisica"] = ((d["d106"] == 1) | (d["d107"] == 1)).astype(float).where(dv)
    out["fisica_grave"] = _yes(d["d107"]).where(dv)
    out["sexual"] = _yes(d["d108"]).where(dv)
    out["fisica_sexual"] = out[["fisica", "sexual"]].max(axis=1)
    out["qualquer"] = out[["fisica_sexual", "emocional"]].max(axis=1)
    out["emocional_12m"] = d[D103].isin([1, 2]).any(axis=1).astype(float).where(dv)
    out["fisica_sexual_12m"] = d[D105].isin([1, 2]).any(axis=1).astype(float).where(dv)
    out["pai_batia"] = _yes(d["d121"]).where(dv)
    out["u_violencia_fs"] = dv & (out["fisica_sexual"] == 1)
    fs = out["u_violencia_fs"]
    out["lesao"] = _yes(d["d111"]).where(fs)
    out["buscou_ajuda"] = (d["d119y"] == 0).astype(float).where(fs & d["d119y"].notna())
    out["contou"] = _yes(d["d128"]).where(fs & d["d128"].notna())
    out["interrompida_marido"] = d["d122a"].isin([1, 2]).astype(float).where(dv)

    # work and assets
    out["trabalha"] = _yes(d["v714"])
    out["trabalha_dinheiro"] = ((d["v714"] == 1) & d["v741"].isin([1, 2])).astype(float).where(d["v714"].notna())
    out["casa"] = (d["v745a"] > 0).astype(float).where(d["v745a"].notna())
    out["terra"] = (d["v745b"] > 0).astype(float).where(d["v745b"].notna())

    # norms: "don't know" counts as no, as in the DHS report
    for k, (v, _) in NORMS.items():
        out["norma_" + k] = (d[v] == 1).astype(float)
    out["norma_alguma"] = out[[f"norma_{k}" for k in NORMS]].max(axis=1)
    return out


def load_norms_2010() -> pd.DataFrame:
    """MICS4 2010-11 ever-married women with the same five norms items and the same groups."""
    m, _ = load_mics4("wm", columns=["HH1", "WM7", "MSTATUS", "wmweight", "HH6", "windex5", "welevel",
                                     "DV1A", "DV1B", "DV1C", "DV1D", "DV1E"])
    m = m[(m["WM7"] == 1) & m["MSTATUS"].isin([1, 2])]
    out = pd.DataFrame({"w": m["wmweight"], "cluster": m["HH1"], "u_todas": True}, index=m.index)
    out["area"] = m["HH6"].map({1: "urbana", 2: "rural"})
    out["riqueza"] = m["windex5"].map({1: "Q1 mais pobres", 2: "Q2", 3: "Q3", 4: "Q4", 5: "Q5 mais ricas"})
    out["escolaridade"] = m["welevel"].map({1: "nenhuma", 2: "primário", 3: "secundário ou mais"})
    for k, (_, v) in NORMS.items():
        out["norma_" + k] = (m[v] == 1).astype(float)
    out["norma_alguma"] = out[[f"norma_{k}" for k in NORMS]].max(axis=1)
    return out


def _weight(name: str) -> str:
    return "wd" if INDICATORS.get(name, ("", "", ""))[2].startswith("violencia") else "w"


def table(women: pd.DataFrame, indicators: list[str], by: str | None = None, min_n: int = 25) -> pd.DataFrame:
    """Weighted % for each indicator (overall or by one group), with the unweighted n.
    Below `min_n` women the % is hidden; from `min_n` to 49 it is flagged (`poucas = True`)."""
    rows = []
    for name in indicators:
        universe = "u_" + INDICATORS[name][2] if name in INDICATORS else "u_todas"
        d = women[women[universe] & women[name].notna()]
        w = d[_weight(name)] if _weight(name) in d else d["w"]
        groups = [("todas", d, w)] if by is None else [
            (g, d[d[by] == g], w[d[by] == g]) for g in _order(d[by])]
        for g, dd, ww in groups:
            n = len(dd)
            pct = 100 * np.average(dd[name], weights=ww) if n >= min_n else np.nan
            rows.append({"indicador": name, "grupo": g, "pct": round(pct, 1), "n": n, "poucas": min_n <= n < 50})
    return pd.DataFrame(rows)


def _order(s: pd.Series) -> list:
    if isinstance(s.dtype, pd.CategoricalDtype):
        return [c for c in s.cat.categories if (s == c).any()]
    return sorted(s.dropna().unique())
