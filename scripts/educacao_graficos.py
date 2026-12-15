"""Generate all descriptive education tables (CSV) and charts (PNG, 150 dpi) for G1-G9.

Usage (from the repository root):

    uv run python scripts/educacao_graficos.py

Writes only aggregated weighted statistics and 95% stratified cluster bootstrap confidence
intervals to:
- reports/educacao/*.csv
- reports/educacao/figuras/*.png

Never prints or exports individual microdata rows.
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd
import seaborn as sns

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from src.edu_analysis import (  # noqa: E402
    N_BOOT,
    build_roster_designs,
    compute_g1_g2,
    compute_g3,
    compute_g4,
    compute_g5,
    compute_g6,
    compute_g7,
    compute_g8,
    compute_g9,
    load_full_roster,
)
from src.recipes import ORDINAL_EDU_LABELS, SURVEY_ORDER  # noqa: E402

OUT_DIR = REPO_ROOT / "reports" / "educacao"
FIG_DIR = OUT_DIR / "figuras"

# Consistent palettes across all charts
SURVEY_COLORS = {
    "MICS4 2010-11": "#2B5C8F",
    "AfDHS 2015": "#E69F00",
    "MICS6 2022-23": "#C83E37",
}
SURVEY_MARKERS = {
    "MICS4 2010-11": "o",
    "AfDHS 2015": "s",
    "MICS6 2022-23": "^",
}
SURVEY_SHORT = {
    "MICS4 2010-11": "MICS4 (2010-11)",
    "AfDHS 2015": "AfDHS (2015)",
    "MICS6 2022-23": "MICS6 (2022-23)",
}
SEX_COLORS = {
    "Meninas": "#9B2C5C",
    "Mulheres": "#9B2C5C",
    "Meninos": "#1F6E8C",
    "Homens": "#1F6E8C",
}

YEAR_PAIR_COLORS = {
    "prev": "#4A7FB5",
    "cur": "#C83E37",
}

SOURCE_ALL = (
    f"Fonte: MICS4 2010-11, AfDHS 2015 (de jure) e MICS6 2022-23. "
    f"Estimativas ponderadas; IC 95% por bootstrap de conglomerados dentro de estratos ({N_BOOT} réplicas)."
)
SOURCE_M6 = (
    f"Fonte: MICS6 2022-23 (roster domiciliar, peso hhweight). "
    f"Estimativas ponderadas; IC 95% por bootstrap de conglomerados dentro de estratos ({N_BOOT} réplicas)."
)
SOURCE_M4 = (
    f"Fonte: MICS4 2010-11 (roster domiciliar, peso hhweight). "
    f"Estimativas ponderadas; IC 95% por bootstrap de conglomerados dentro de estratos ({N_BOOT} réplicas)."
)
SOURCE_M6_M4 = (
    f"Fonte: MICS6 2022-23 e MICS4 2010-11 (roster domiciliar, peso hhweight). "
    f"Estimativa conjunta ponderada; IC 95% por bootstrap de conglomerados dentro de estratos ({N_BOOT} réplicas)."
)
SOURCE_WM = (
    f"Fonte: MICS4 2010-11 (wm), AfDHS 2015 (IR) e MICS6 2022-23 (wm) — mulheres já casadas de 25–49 anos. "
    f"Estimativas ponderadas; IC 95% por bootstrap de conglomerados dentro de estratos ({N_BOOT} réplicas)."
)


def _setup_style() -> None:
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update({
        "figure.dpi": 150,
        "savefig.dpi": 150,
        "font.size": 10,
        "axes.titlesize": 11.5,
        "axes.titleweight": "bold",
        "axes.labelsize": 10,
        "legend.fontsize": 9,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
        "axes.edgecolor": "#CCCCCC",
        "grid.color": "#E6E6E6",
        "grid.linewidth": 0.7,
    })


def _add_footnote(fig: plt.Figure, text: str, y: float = 0.01) -> None:
    fig.text(0.01, y, text, fontsize=8, color="#555555", ha="left", va="bottom")


def _save(fig: plt.Figure, name: str) -> Path:
    path = FIG_DIR / name
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


# ---------------------------------------------------------------------------
# Plotters G1 - G9


def plot_g1(g1: pd.DataFrame) -> Path:
    """G1: Cohort stock (20+), ever attended and 6+ completed years, by sex and survey."""
    # Plot only complete 5-year cohorts (and n >= 25) so right-edge truncation does not distort lines
    d = g1[(g1["coorte_completa"]) & (~g1["n_menor_25"])].copy()
    cohorts = sorted(d["coorte"].unique())
    x_map = {c: i for i, c in enumerate(cohorts)}

    fig, axes = plt.subplots(2, 2, figsize=(12.5, 8.2), sharex=True, sharey="row")
    inds = [
        ("ja_frequentou", "Já frequentou escola (primário+, %)"),
        ("seis_anos_mais", "6+ anos de estudo completos (%)"),
    ]
    sexes = ["Mulheres", "Homens"]

    for r, (ind_key, ylbl) in enumerate(inds):
        for c, sex_lbl in enumerate(sexes):
            ax = axes[r, c]
            sub = d[(d["indicador"] == ind_key) & (d["sexo"] == sex_lbl)]
            for survey in SURVEY_ORDER:
                s = sub[sub["pesquisa"] == survey].sort_values("coorte_inicio")
                if s.empty:
                    continue
                xs = [x_map[v] for v in s["coorte"]]
                ys = s["%_ponderado"].to_numpy()
                lo = s["ic_inf"].to_numpy()
                hi = s["ic_sup"].to_numpy()
                col = SURVEY_COLORS[survey]
                ax.fill_between(xs, lo, hi, color=col, alpha=0.14, linewidth=0)
                ax.plot(
                    xs, ys, marker=SURVEY_MARKERS[survey], markersize=5,
                    linewidth=2.0, color=col, label=SURVEY_SHORT[survey],
                )
            if r == 0:
                ax.set_title(sex_lbl)
            if c == 0:
                ax.set_ylabel(ylbl)
            ax.set_ylim(0, 78 if r == 0 else 58)
            ax.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
            ax.set_xticks(range(len(cohorts)))
            ax.set_xticklabels(cohorts, rotation=35, ha="right")
            if r == 1:
                ax.set_xlabel("Coorte de nascimento (faixas de 5 anos, calendário gregoriano)")
            sns.despine(ax=ax)

    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 0.945), ncol=3, frameon=False)
    fig.suptitle(
        "G1. Estoque educacional por coorte de nascimento (pessoas com 20+ anos, roster domiciliar)",
        fontsize=13, fontweight="bold", y=0.99,
    )
    fig.tight_layout(rect=[0, 0.04, 1, 0.91])
    _add_footnote(
        fig,
        SOURCE_ALL + "  Coortes completas de 5 anos (ano gregoriano da entrevista − idade; AfDHS 2015 convertido de Shamsi 1394).",
    )
    return _save(fig, "g1_coortes_estoque.png")


def plot_g2(g2: pd.DataFrame) -> Path:
    """G2: Female − Male difference (p.p.) by 5-year birth cohort."""
    d = g2[(g2["coorte_completa"]) & (~g2["n_menor_25"])].copy()
    cohorts = sorted(d["coorte"].unique())
    x_map = {c: i for i, c in enumerate(cohorts)}

    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.0), sharex=True, sharey=True)
    inds = [
        ("ja_frequentou", "Já frequentou escola (primário+)"),
        ("seis_anos_mais", "6+ anos de estudo completos"),
    ]

    for ax, (ind_key, title) in zip(axes, inds):
        sub = d[d["indicador"] == ind_key]
        ax.axhline(0, color="#666666", linestyle="--", linewidth=1.0)
        for survey in SURVEY_ORDER:
            s = sub[sub["pesquisa"] == survey].sort_values("coorte_inicio")
            if s.empty:
                continue
            xs = [x_map[v] for v in s["coorte"]]
            ys = s["%_ponderado"].to_numpy()
            lo = s["ic_inf"].to_numpy()
            hi = s["ic_sup"].to_numpy()
            col = SURVEY_COLORS[survey]
            ax.fill_between(xs, lo, hi, color=col, alpha=0.14, linewidth=0)
            ax.plot(
                xs, ys, marker=SURVEY_MARKERS[survey], markersize=5,
                linewidth=2.0, color=col, label=SURVEY_SHORT[survey],
            )
        ax.set_title(title)
        ax.set_xticks(range(len(cohorts)))
        ax.set_xticklabels(cohorts, rotation=35, ha="right")
        ax.set_xlabel("Coorte de nascimento (5 anos)")
        sns.despine(ax=ax)

    axes[0].set_ylabel("Diferença Mulheres − Homens (p.p.)")
    axes[0].set_ylim(-48, 4)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 0.92), ncol=3, frameon=False)
    fig.suptitle(
        "G2. Desigualdade de gênero no estoque educacional por coorte (Mulheres − Homens, 20+ anos)",
        fontsize=12.5, fontweight="bold", y=0.985,
    )
    fig.tight_layout(rect=[0, 0.06, 1, 0.87])
    _add_footnote(fig, SOURCE_ALL + "  Valores negativos indicam vantagem masculina (em pontos percentuais).")
    return _save(fig, "g2_gap_sexo_coortes.png")


def plot_g3(g3: pd.DataFrame) -> Path:
    """G3: Current school attendance by single age (6-18) and sex across the 3 surveys."""
    d = g3[~g3["n_menor_25"]].copy()
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.2), sharex=True, sharey=True)

    for ax, sex_lbl in zip(axes, ["Meninas", "Meninos"]):
        sub = d[d["sexo"] == sex_lbl]
        ax.axvspan(12.5, 18.4, color="#FDECEC", alpha=0.55, zorder=0)
        ax.text(
            15.5, 86, "Faixa do veto ao\nsecundário (13–18)" if sex_lbl == "Meninas" else "Secundário (13–18)\nsem veto para meninos",
            ha="center", va="top", fontsize=8.5, color="#7A2E2E" if sex_lbl == "Meninas" else "#444444",
        )
        for survey in SURVEY_ORDER:
            s = sub[sub["pesquisa"] == survey].sort_values("idade")
            xs = s["idade"].to_numpy()
            ys = s["%_ponderado"].to_numpy()
            lo = s["ic_inf"].to_numpy()
            hi = s["ic_sup"].to_numpy()
            col = SURVEY_COLORS[survey]
            ax.fill_between(xs, lo, hi, color=col, alpha=0.14, linewidth=0)
            ax.plot(
                xs, ys, marker=SURVEY_MARKERS[survey], markersize=5,
                linewidth=2.1, color=col, label=SURVEY_SHORT[survey],
            )
        ax.set_title(sex_lbl)
        ax.set_xlabel("Idade na entrevista (anos)")
        ax.set_xticks(range(6, 19))
        ax.set_xlim(5.6, 18.4)
        ax.set_ylim(0, 90)
        ax.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
        sns.despine(ax=ax)

    axes[0].set_ylabel("Frequenta escola no ano letivo corrente (%)")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 0.92), ncol=3, frameon=False)
    fig.suptitle(
        "G3. Frequência escolar atual por idade simples (6–18 anos) e sexo nas três pesquisas",
        fontsize=12.5, fontweight="bold", y=0.985,
    )
    fig.tight_layout(rect=[0, 0.06, 1, 0.87])
    _add_footnote(fig, SOURCE_ALL + "  Frequência em primário ou superior (pré-escola/ECE = 0; MICS6 inclui ensino islâmico formal).")
    return _save(fig, "g3_frequencia_idade_sexo.png")


def plot_g4(g4_age: pd.DataFrame, g4_lvl: pd.DataFrame) -> Path:
    """G4: MICS6 1400 vs 1401 by single age & sex + 1401 level composition for ages 13-18."""
    d = g4_age[~g4_age["n_menor_25"]].copy()
    fig = plt.figure(figsize=(12.8, 8.6))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.15, 1.0], hspace=0.38, wspace=0.18)

    ax_f = fig.add_subplot(gs[0, 0])
    ax_m = fig.add_subplot(gs[0, 1], sharey=ax_f)
    ax_lvl = fig.add_subplot(gs[1, :])

    # Top row: 1400 vs 1401 by single age
    for ax, sex_lbl in [(ax_f, "Meninas"), (ax_m, "Meninos")]:
        sub = d[d["sexo"] == sex_lbl]
        ax.axvspan(12.5, 18.4, color="#FDECEC", alpha=0.55, zorder=0)
        for ano_lbl, c_key, ls, mk in [
            ("1400 (anterior)", "prev", "--", "o"),
            ("1401 (corrente)", "cur", "-", "^"),
        ]:
            s = sub[sub["ano_letivo"] == ano_lbl].sort_values("idade")
            xs = s["idade"].to_numpy()
            ys = s["%_ponderado"].to_numpy()
            lo = s["ic_inf"].to_numpy()
            hi = s["ic_sup"].to_numpy()
            col = YEAR_PAIR_COLORS[c_key]
            ax.fill_between(xs, lo, hi, color=col, alpha=0.15, linewidth=0)
            ax.plot(xs, ys, linestyle=ls, marker=mk, markersize=5, linewidth=2.1, color=col, label=ano_lbl)
        ax.set_title(f"{sex_lbl} — MICS6 (mesmas crianças, idade atual)")
        ax.set_xlabel("Idade na entrevista (anos)")
        ax.set_xticks(range(6, 19))
        ax.set_xlim(5.6, 18.4)
        ax.set_ylim(0, 72)
        ax.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
        sns.despine(ax=ax)

    ax_f.set_ylabel("Frequência escolar (%)")
    ax_f.legend(loc="upper right", frameon=True, facecolor="white", framealpha=0.85)

    # Bottom row: 1401 level breakdown for 13-18 (as % of 13-18 population, annotated with % of attending)
    levels = [
        "Primário (1ª–6ª)",
        "Secundário inferior (7ª–9ª)",
        "Secundário superior (10ª–12ª)",
        "Ensino islâmico formal",
        "Superior / outro",
    ]
    x = np.arange(len(levels))
    width = 0.36

    for offset, sex_lbl in [(-width / 2, "Meninas"), (width / 2, "Meninos")]:
        sub = g4_lvl[g4_lvl["sexo"] == sex_lbl].set_index("nivel_1401").loc[levels]
        vals = sub["%_ponderado"].to_numpy()
        yerr_lo = np.maximum(0, vals - sub["ic_inf"].to_numpy())
        yerr_hi = np.maximum(0, sub["ic_sup"].to_numpy() - vals)
        bars = ax_lvl.bar(
            x + offset, vals, width=width, color=SEX_COLORS[sex_lbl], alpha=0.88,
            label=f"{sex_lbl} 13–18 (total em 1401: {vals.sum():.1f}%)",
        )
        ax_lvl.errorbar(
            x + offset, vals, yerr=[yerr_lo, yerr_hi],
            fmt="none", ecolor="#222222", elinewidth=1.1, capsize=3,
        )
        for xi, val, share_att in zip(x + offset, vals, sub["pct_entre_frequentam"].to_numpy()):
            ax_lvl.text(
                xi, val + yerr_hi[int(round(xi - offset))] + 0.5,
                f"{val:.1f}%\n({share_att:.0f}%)",
                ha="center", va="bottom", fontsize=8, color="#222222",
            )

    ax_lvl.set_title(
        "Em que nível estudam jovens de 13–18 anos em 1401? (% da população 13–18; entre parênteses: % dos que frequentam)"
    )
    ax_lvl.set_xticks(x)
    ax_lvl.set_xticklabels(levels)
    ax_lvl.set_ylabel("% da população de 13–18 anos")
    ax_lvl.set_ylim(0, 26)
    ax_lvl.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    ax_lvl.legend(loc="upper right", frameon=True, facecolor="white")
    sns.despine(ax=ax_lvl)

    fig.suptitle(
        "G4. MICS6 2022-23: comparação 1400 × 1401 e composição por nível escolar em 13–18 anos",
        fontsize=13, fontweight="bold", y=0.985,
    )
    fig.subplots_adjust(top=0.91, bottom=0.08, left=0.07, right=0.98)
    _add_footnote(
        fig,
        SOURCE_M6 + "  Das meninas 13–18 no secundário (inf./sup.) em 1401, ~69% vivem nas 6 províncias de exceção.",
    )
    return _save(fig, "g4_mics6_1400_1401.png")


def plot_g5(g5: pd.DataFrame) -> Path:
    """G5: MICS4 placebo — previous school year (2008-09) vs current (2009-10)."""
    d = g5[~g5["n_menor_25"]].copy()
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.1), sharex=True, sharey=True)

    for ax, sex_lbl in zip(axes, ["Meninas", "Meninos"]):
        sub = d[d["sexo"] == sex_lbl]
        ax.axvspan(12.5, 18.4, color="#F3F4F6", alpha=0.8, zorder=0)
        for ano_lbl, c_key, ls, mk in [
            ("2008-09 (anterior)", "prev", "--", "o"),
            ("2009-10 (corrente)", "cur", "-", "^"),
        ]:
            s = sub[sub["ano_letivo"] == ano_lbl].sort_values("idade")
            xs = s["idade"].to_numpy()
            ys = s["%_ponderado"].to_numpy()
            lo = s["ic_inf"].to_numpy()
            hi = s["ic_sup"].to_numpy()
            col = YEAR_PAIR_COLORS[c_key]
            ax.fill_between(xs, lo, hi, color=col, alpha=0.15, linewidth=0)
            ax.plot(xs, ys, linestyle=ls, marker=mk, markersize=5, linewidth=2.1, color=col, label=ano_lbl)
        ax.set_title(f"{sex_lbl} — MICS4 2010-11 (placebo sem troca de regime)")
        ax.set_xlabel("Idade na entrevista (anos)")
        ax.set_xticks(range(6, 19))
        ax.set_xlim(5.6, 18.4)
        ax.set_ylim(0, 82)
        ax.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
        sns.despine(ax=ax)

    axes[0].set_ylabel("Frequência escolar (%)")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 0.92), ncol=2, frameon=False)
    fig.suptitle(
        "G5. Placebo MICS4 2010-11: ano letivo anterior (ED7) × corrente (ED5) nas mesmas crianças",
        fontsize=12.5, fontweight="bold", y=0.985,
    )
    fig.tight_layout(rect=[0, 0.06, 1, 0.87])
    _add_footnote(fig, SOURCE_M4 + "  Mesma estrutura de pergunta do MICS6, sem proibição ao secundário feminino.")
    return _save(fig, "g5_placebo_mics4.png")


def plot_g6(g6: pd.DataFrame) -> Path:
    """G6: Joint DiD & DDD estimates with 95% CIs (both control groups)."""
    keep_keys = [
        "DiD MICS6 (Tratadas − Controle)",
        "DiD MICS4 Placebo (Tratadas − Controle)",
        "DDD: Efeito líquido do veto (MICS6 − Placebo)",
    ]
    d = g6[g6["componente"].isin(keep_keys)].copy()

    fig, axes = plt.subplots(1, 2, figsize=(12.6, 4.8), sharex=True, sharey=True)
    specs = [
        ("meninos_13_18", "Controle: Meninos de 13–18 anos"),
        ("meninas_7_12", "Controle: Meninas de 7–12 anos"),
    ]
    colors = {
        "DiD MICS6 (Tratadas − Controle)": "#C83E37",
        "DiD MICS4 Placebo (Tratadas − Controle)": "#2B5C8F",
        "DDD: Efeito líquido do veto (MICS6 − Placebo)": "#111111",
    }
    short_lbl = {
        "DiD MICS6 (Tratadas − Controle)": "DiD MICS6\n(1400 → 1401)",
        "DiD MICS4 Placebo (Tratadas − Controle)": "DiD MICS4\n(Placebo)",
        "DDD: Efeito líquido do veto (MICS6 − Placebo)": "DDD Líquido\n(MICS6 − Placebo)",
    }

    y_pos = np.arange(len(keep_keys))[::-1]
    for ax, (spec_key, title) in zip(axes, specs):
        sub = d[d["especificacao"] == spec_key].set_index("componente").loc[keep_keys]
        ax.axvline(0, color="#666666", linestyle="--", linewidth=1.1)
        for yi, comp in zip(y_pos, keep_keys):
            row = sub.loc[comp]
            est, lo, hi = row["%_ponderado"], row["ic_inf"], row["ic_sup"]
            col = colors[comp]
            is_ddd = comp.startswith("DDD")
            ax.errorbar(
                est, yi, xerr=[[est - lo], [hi - est]],
                fmt="D" if is_ddd else "o",
                markersize=8 if is_ddd else 7,
                color=col, ecolor=col, elinewidth=2.4 if is_ddd else 1.8, capsize=4,
            )
            ax.text(
                est, yi + 0.22,
                f"{est:+.1f} p.p. [{lo:+.1f}; {hi:+.1f}]",
                ha="center", va="bottom", fontsize=9,
                fontweight="bold" if is_ddd else "normal", color=col,
                bbox=dict(facecolor="white", edgecolor="none", pad=1.2, alpha=0.88),
            )
        ax.set_title(title)
        ax.set_xlabel("Diferença na variação da frequência escolar (p.p.)")
        ax.set_yticks(y_pos)
        ax.set_yticklabels([short_lbl[k] for k in keep_keys])
        ax.set_ylim(-0.6, 2.75)
        ax.set_xlim(-22, 5)
        sns.despine(ax=ax)

    fig.suptitle(
        "G6. Efeito estimado do veto ao secundário feminino (13–18 anos): DiD e Tripla Diferença (DDD)",
        fontsize=12.5, fontweight="bold", y=0.98,
    )
    fig.tight_layout(rect=[0, 0.06, 1, 0.92])
    _add_footnote(
        fig,
        SOURCE_M6_M4 + "  Estimativa conjunta equivalente a modelo linear de probabilidade ponderado com interações ano×grupo×pesquisa.",
    )
    return _save(fig, "g6_did_veto.png")


def plot_g7(g7: pd.DataFrame) -> Path:
    """G7: MICS6 province-level drop 1400 -> 1401 for girls 13-18, highlighting 6 exception provinces."""
    d = g7.sort_values("%_ponderado", ascending=True).reset_index(drop=True)
    y = np.arange(len(d))

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(13.2, 10.2), sharey=True,
        gridspec_kw={"width_ratios": [1.55, 1.0], "wspace": 0.08},
    )

    ax1.axvline(0, color="#666666", linestyle="--", linewidth=1.0)
    for i, row in d.iterrows():
        is_exc = bool(row["excecao_relatada"])
        col = "#1B7837" if is_exc else "#B8332A"
        mk = "D" if is_exc else "o"
        if row["n_menor_25"]:
            ax1.text(0.5, i, "n<25", va="center", fontsize=8, color="#666666")
            continue
        est, lo, hi = row["%_ponderado"], row["ic_inf"], row["ic_sup"]
        ax1.errorbar(
            est, i, xerr=[[est - lo], [hi - est]],
            fmt=mk, markersize=6 if is_exc else 5,
            color=col, ecolor=col, elinewidth=1.4, capsize=2.5,
        )
        # Right panel: 1400 -> 1401 levels (dumbbell)
        p0, p1 = row["pct_1400"], row["pct_1401"]
        ax2.plot([p0, p1], [i, i], color=col, linewidth=1.5, alpha=0.65)
        ax2.scatter([p0], [i], color="white", edgecolor=col, s=28, linewidth=1.3, zorder=3)
        ax2.scatter([p1], [i], color=col, s=34, zorder=4)

    # Custom legend handles
    from matplotlib.lines import Line2D
    h1 = [
        Line2D([0], [0], marker="D", color="#1B7837", lw=1.4, markersize=6, label="Exceção relatada (6 províncias)"),
        Line2D([0], [0], marker="o", color="#B8332A", lw=1.4, markersize=5, label="Demais províncias (28)"),
    ]
    ax1.legend(handles=h1, loc="upper left", frameon=True, facecolor="white")
    h2 = [
        Line2D([0], [0], marker="o", color="none", markerfacecolor="white", markeredgecolor="#333333", markersize=6, label="1400 (anterior)"),
        Line2D([0], [0], marker="o", color="none", markerfacecolor="#333333", markeredgecolor="#333333", markersize=6, label="1401 (corrente)"),
    ]
    ax2.legend(handles=h2, loc="upper right", frameon=True, facecolor="white")

    labels = [
        f"{row['provincia']} (exc.)" if row["excecao_relatada"] else row["provincia"]
        for _, row in d.iterrows()
    ]
    ax1.set_yticks(y)
    ax1.set_yticklabels(labels, fontsize=8.8)
    for tick, is_exc in zip(ax1.get_yticklabels(), d["excecao_relatada"]):
        if is_exc:
            tick.set_fontweight("bold")
            tick.set_color("#1B7837")

    ax1.set_xlabel("Mudança na frequência 1401 − 1400 (p.p., com IC 95%)")
    ax1.set_title("Queda 1400 → 1401 (ordenada)")
    ax1.set_xlim(-57, 14)

    ax2.set_xlabel("Frequência escolar das meninas 13–18 (%)")
    ax2.set_title("Nível em 1400 (oco) → 1401 (cheio)")
    ax2.set_xlim(0, 68)
    ax2.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))

    sns.despine(ax=ax1)
    sns.despine(ax=ax2)

    fig.suptitle(
        "G7. MICS6 2022-23 por província: queda 1400→1401 na frequência de meninas de 13–18 anos",
        fontsize=13, fontweight="bold", y=0.985,
    )
    fig.subplots_adjust(top=0.93, bottom=0.07, left=0.16, right=0.98)
    _add_footnote(
        fig,
        SOURCE_M6 + "  (exc.) = 6 províncias relatadas com exceções locais em 2021–22 (Balkh, Kunduz, Jawzjan, Sar-e-Pul, Faryab, Daykundi). Todas têm n >= 319.",
    )
    return _save(fig, "g7_provincias_mics6.png")


def plot_g8(g8: pd.DataFrame) -> Path:
    """G8: Married women 25-49 — edu_nivel (0-4) distribution and literacy, total & urban/rural."""
    d = g8[~g8["n_menor_25"]].copy()
    fig = plt.figure(figsize=(13.2, 6.2))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.55, 1.0], wspace=0.22)

    # Left panel: edu_nivel (0..4) across surveys, faceted inside or grouped by area
    gs_left = gs[0].subgridspec(3, 1, hspace=0.22)
    cat_order = list(ORDINAL_EDU_LABELS.values())
    cat_short = {
        "0_nunca": "Nunca / ECE",
        "1_lt6": "<6 anos",
        "2_6a8": "6–8 anos",
        "3_9a11": "9–11 anos",
        "4_12mais": "12+ anos",
    }
    x = np.arange(len(cat_order))
    width = 0.26

    edu_df = d[d["indicador"] == "edu_nivel"]
    axes_l = []
    for idx, area in enumerate(["Total", "Urbano", "Rural"]):
        ax = fig.add_subplot(gs_left[idx, 0], sharex=axes_l[0] if axes_l else None)
        axes_l.append(ax)
        sub = edu_df[edu_df["area"] == area]
        for s_i, survey in enumerate(SURVEY_ORDER):
            s = sub[sub["pesquisa"] == survey].set_index("categoria").loc[cat_order]
            vals = s["%_ponderado"].to_numpy()
            yerr_lo = np.maximum(0, vals - s["ic_inf"].to_numpy())
            yerr_hi = np.maximum(0, s["ic_sup"].to_numpy() - vals)
            offs = (s_i - 1) * width
            ax.bar(
                x + offs, vals, width=width, color=SURVEY_COLORS[survey], alpha=0.9,
                label=SURVEY_SHORT[survey] if idx == 0 else None,
            )
            ax.errorbar(
                x + offs, vals, yerr=[yerr_lo, yerr_hi],
                fmt="none", ecolor="#222222", elinewidth=0.9, capsize=2,
            )
        ax.set_ylabel(f"{area} (%)")
        ax.set_ylim(0, 102)
        ax.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
        if idx == 0:
            ax.set_title("Distribuição de escolaridade (edu_nivel, 0–4)")
        if idx < 2:
            plt.setp(ax.get_xticklabels(), visible=False)
        else:
            ax.set_xticks(x)
            ax.set_xticklabels([cat_short[c] for c in cat_order])
        sns.despine(ax=ax)

    # Right panel: Literacy (%) by area and survey
    ax_r = fig.add_subplot(gs[1])
    lit_df = d[d["indicador"] == "alfabetizada"]
    areas = ["Total", "Urbano", "Rural"]
    xa = np.arange(len(areas))
    w_r = 0.25
    for s_i, survey in enumerate(SURVEY_ORDER):
        s = lit_df[lit_df["pesquisa"] == survey].set_index("area").loc[areas]
        vals = s["%_ponderado"].to_numpy()
        yerr_lo = np.maximum(0, vals - s["ic_inf"].to_numpy())
        yerr_hi = np.maximum(0, s["ic_sup"].to_numpy() - vals)
        offs = (s_i - 1) * w_r
        ax_r.bar(
            xa + offs, vals, width=w_r, color=SURVEY_COLORS[survey], alpha=0.9,
            label=SURVEY_SHORT[survey],
        )
        ax_r.errorbar(
            xa + offs, vals, yerr=[yerr_lo, yerr_hi],
            fmt="none", ecolor="#222222", elinewidth=1.1, capsize=3,
        )
        for xi, v, hi in zip(xa + offs, vals, yerr_hi):
            ax_r.text(xi, v + hi + 0.8, f"{v:.1f}%", ha="center", va="bottom", fontsize=8.5)

    ax_r.set_title("Alfabetização (%) — casadas 25–49 anos")
    ax_r.set_xticks(xa)
    ax_r.set_xticklabels(areas)
    ax_r.set_ylabel("Alfabetizada (%)")
    ax_r.set_ylim(0, 42)
    ax_r.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    sns.despine(ax=ax_r)

    handles, labels = axes_l[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 0.925), ncol=3, frameon=False)
    fig.suptitle(
        "G8. Mulheres entrevistadas já casadas (25–49 anos): escolaridade ordinal e alfabetização",
        fontsize=13, fontweight="bold", y=0.985,
    )
    fig.subplots_adjust(top=0.83, bottom=0.11, left=0.07, right=0.98)
    _add_footnote(fig, SOURCE_WM + "  Alfabetização: lê frase inteira ou secundário+.")
    return _save(fig, "g8_mulheres_casadas_25_49.png")


def plot_g9(g9_sub: pd.DataFrame, g9_mes: pd.DataFrame, g9_prov: pd.DataFrame) -> Path:
    """G9: 4-panel investigation of the primary attendance drop (7-12: 52.6% -> 39.2%)."""
    fig, axes = plt.subplots(2, 2, figsize=(13.5, 9.6))

    # Panel A: Single age 6-12 by sex (2010, 2015, 2022)
    ax_a = axes[0, 0]
    sub_age = g9_sub[(g9_sub["corte"] == "idade_simples") & (~g9_sub["n_menor_25"])].copy()
    sub_age["idade"] = sub_age["subgrupo"].astype(int)
    for survey in SURVEY_ORDER:
        col = SURVEY_COLORS[survey]
        for sex_lbl, ls, mk in [("Meninas", "-", "o"), ("Meninos", "--", "^")]:
            s = sub_age[(sub_age["pesquisa"] == survey) & (sub_age["sexo"] == sex_lbl)].sort_values("idade")
            xs = s["idade"].to_numpy()
            ys = s["%_ponderado"].to_numpy()
            ax_a.fill_between(xs, s["ic_inf"], s["ic_sup"], color=col, alpha=0.09, linewidth=0)
            ax_a.plot(
                xs, ys, linestyle=ls, marker=mk, markersize=4.5, linewidth=1.8, color=col,
                label=f"{SURVEY_SHORT[survey]} — {sex_lbl}",
            )
    ax_a.set_title("A. Frequência por idade (6–12) e sexo: meninos caem mais")
    ax_a.set_xlabel("Idade na entrevista (anos)")
    ax_a.set_ylabel("Frequência escolar (%)")
    ax_a.set_xticks(range(6, 13))
    ax_a.set_ylim(0, 92)
    ax_a.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    ax_a.legend(fontsize=7.3, ncol=2, loc="upper left", frameon=True, facecolor="white", framealpha=0.88)
    sns.despine(ax=ax_a)

    # Panel B: 7-12 by sex x urban/rural + ever_attended vs attending gap
    ax_b = axes[0, 1]
    groups_b = [
        ("Meninas", "Total", "frequenta_7_12", "Meninas\nTotal"),
        ("Meninas", "Total", "ja_frequentou_7_12", "Meninas\nJá freq."),
        ("Meninas", "Urbano", "frequenta_7_12", "Meninas\nUrbano"),
        ("Meninas", "Rural", "frequenta_7_12", "Meninas\nRural"),
        ("Meninos", "Total", "frequenta_7_12", "Meninos\nTotal"),
        ("Meninos", "Total", "ja_frequentou_7_12", "Meninos\nJá freq."),
        ("Meninos", "Urbano", "frequenta_7_12", "Meninos\nUrbano"),
        ("Meninos", "Rural", "frequenta_7_12", "Meninos\nRural"),
    ]
    xb = np.arange(len(groups_b))
    wb = 0.26
    for s_i, survey in enumerate(SURVEY_ORDER):
        vals, elo, ehi = [], [], []
        for sex_lbl, area_lbl, corte, _ in groups_b:
            r = g9_sub[
                (g9_sub["pesquisa"] == survey)
                & (g9_sub["corte"] == corte)
                & (g9_sub["sexo"] == sex_lbl)
                & (g9_sub["subgrupo"] == area_lbl)
            ].iloc[0]
            v = r["%_ponderado"]
            vals.append(v)
            elo.append(max(0.0, v - r["ic_inf"]))
            ehi.append(max(0.0, r["ic_sup"] - v))
        offs = (s_i - 1) * wb
        ax_b.bar(xb + offs, vals, width=wb, color=SURVEY_COLORS[survey], alpha=0.9, label=SURVEY_SHORT[survey])
        ax_b.errorbar(xb + offs, vals, yerr=[elo, ehi], fmt="none", ecolor="#222222", elinewidth=0.9, capsize=2)

    ax_b.set_title("B. 7–12 anos: urbano/rural e folga 'já frequentou' − 'frequenta'")
    ax_b.set_xticks(xb)
    ax_b.set_xticklabels([g[3] for g in groups_b], fontsize=8)
    ax_b.set_ylabel("Porcentagem ponderada (%)")
    ax_b.set_ylim(0, 104)
    ax_b.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    ax_b.legend(loc="upper left", fontsize=8, frameon=True, facecolor="white")
    # Annotate Islamic education weight
    isl_f = g9_sub[(g9_sub["pesquisa"] == "MICS6 2022-23") & (g9_sub["corte"] == "islamico_pop_7_12") & (g9_sub["sexo"] == "Meninas")]["%_ponderado"].iloc[0]
    isl_m = g9_sub[(g9_sub["pesquisa"] == "MICS6 2022-23") & (g9_sub["corte"] == "islamico_pop_7_12") & (g9_sub["sexo"] == "Meninos")]["%_ponderado"].iloc[0]
    ax_b.text(
        0.99, 0.96,
        f"MICS6 ensino islâmico formal (7–12):\nMeninas {isl_f:.1f}% | Meninos {isl_m:.1f}%",
        transform=ax_b.transAxes, ha="right", va="top", fontsize=8,
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#FFF9E6", edgecolor="#D4B86A"),
    )
    sns.despine(ax=ax_b)

    # Panel C: Interview month distribution (Gregorian)
    ax_c = axes[1, 0]
    mes_nomes = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]
    xm = np.arange(1, 13)
    for survey in SURVEY_ORDER:
        s = g9_mes[g9_mes["pesquisa"] == survey].sort_values("mes_gregoriano")
        col = SURVEY_COLORS[survey]
        ax_c.plot(
            xm, s["%_ponderado"], marker=SURVEY_MARKERS[survey], markersize=5,
            linewidth=2.0, color=col, label=SURVEY_SHORT[survey],
        )
        ax_c.fill_between(xm, s["ic_inf"], s["ic_sup"], color=col, alpha=0.12, linewidth=0)
    ax_c.axvspan(3.5, 11.5, color="#EEF6EE", alpha=0.45, zorder=0)
    ax_c.text(7.5, 43, "Ano letivo nas províncias frias\n(~mar–dez)", ha="center", va="top", fontsize=8, color="#2D5A2D")
    ax_c.set_title("C. Mês de entrevista (calendário gregoriano) — crianças 7–12")
    ax_c.set_xticks(xm)
    ax_c.set_xticklabels(mes_nomes)
    ax_c.set_ylabel("% ponderado das entrevistas no mês")
    ax_c.set_ylim(0, 48)
    ax_c.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    ax_c.legend(loc="upper right", fontsize=8, frameon=True, facecolor="white")
    sns.despine(ax=ax_c)

    # Panel D: Same 34 provinces — Girls 7-12 in 2015 vs 2022
    ax_d = axes[1, 1]
    pf = g9_prov[g9_prov["sexo"] == "Meninas"]
    p15 = pf[pf["pesquisa"] == "AfDHS 2015"][["provincia", "%_ponderado", "ic_inf", "ic_sup", "n_menor_25"]]
    p22 = pf[pf["pesquisa"] == "MICS6 2022-23"][["provincia", "%_ponderado", "ic_inf", "ic_sup", "n_menor_25"]]
    joined = p15.merge(p22, on="provincia", suffixes=("_15", "_22")).set_index("provincia")
    joined = joined[(~joined["n_menor_25_15"]) & (~joined["n_menor_25_22"])]
    ax_d.plot([0, 90], [0, 90], linestyle="--", color="#666666", linewidth=1.0, label="Sem mudança (2022 = 2015)")

    x15 = joined["%_ponderado_15"].to_numpy()
    y22 = joined["%_ponderado_22"].to_numpy()
    xerr = [np.maximum(0, x15 - joined["ic_inf_15"].to_numpy()), np.maximum(0, joined["ic_sup_15"].to_numpy() - x15)]
    yerr = [np.maximum(0, y22 - joined["ic_inf_22"].to_numpy()), np.maximum(0, joined["ic_sup_22"].to_numpy() - y22)]
    ax_d.errorbar(
        x15, y22, xerr=xerr, yerr=yerr, fmt="o", markersize=5,
        color="#9B2C5C", ecolor="#9B2C5C", alpha=0.65, elinewidth=0.8, capsize=0,
    )
    # Label notable outlier provinces with clean non-overlapping offsets
    label_offsets = {
        "Zabul": (1.8, -1.5, "left"),
        "Badghis": (2.0, -3.5, "left"),
        "Ghor": (-2.0, 2.5, "right"),
        "Kapisa": (2.0, 2.0, "left"),
        "Panjsher": (1.8, 1.0, "left"),
        "Kabul": (1.8, 1.0, "left"),
        "Bamyan": (-1.8, 1.8, "right"),
        "Herat": (-1.8, 1.5, "right"),
        "Wardak": (-1.8, 1.5, "right"),
        "Kandahar": (1.8, 1.5, "left"),
    }
    for prov, (dx, dy, ha) in label_offsets.items():
        if prov in joined.index:
            row = joined.loc[prov]
            ax_d.text(
                row["%_ponderado_15"] + dx, row["%_ponderado_22"] + dy,
                prov, fontsize=7.8, ha=ha, color="#222222",
            )

    n_drop = int((joined["%_ponderado_22"] < joined["%_ponderado_15"]).sum())
    rw_f = g9_sub[(g9_sub["corte"] == "reponderado_2015_prov_urb") & (g9_sub["sexo"] == "Meninas")]["%_ponderado"].iloc[0]
    ax_d.text(
        0.03, 0.96,
        f"Mesmas 34 províncias (queda em {n_drop}/34)\nMICS6 reponderado por prov×urb 2015: {rw_f:.1f}%",
        transform=ax_d.transAxes, ha="left", va="top", fontsize=8,
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#F4F6F9", edgecolor="#9AA8B8"),
    )
    ax_d.set_title("D. Meninas 7–12 nas mesmas 34 províncias: AfDHS 2015 × MICS6 2022")
    ax_d.set_xlabel("Frequência no AfDHS 2015 (%)")
    ax_d.set_ylabel("Frequência no MICS6 2022-23 (%)")
    ax_d.set_xlim(0, 90)
    ax_d.set_ylim(0, 90)
    ax_d.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    ax_d.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    sns.despine(ax=ax_d)

    fig.suptitle(
        "G9. Investigação da queda no primário (7–12 anos: meninas 52,6% → 39,2%; meninos 72,1% → 51,6%)",
        fontsize=13, fontweight="bold", y=0.985,
    )
    fig.tight_layout(rect=[0, 0.04, 1, 0.955])
    _add_footnote(fig, SOURCE_ALL + "  Em C, meses do AfDHS 2015 convertidos de Shamsi 1394 para gregoriano aproximado.")
    return _save(fig, "g9_investigacao_primario.png")


# ---------------------------------------------------------------------------
# Main orchestration


def main() -> None:
    _setup_style()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    print("1/4 Carregando rosters harmonizados (MICS4, AfDHS 2015, MICS6)...")
    rosters = load_full_roster()
    for s in SURVEY_ORDER:
        print(f"  {s}: {len(rosters[s]):,} membros no roster (agregado)")

    print(f"2/4 Construindo bootstrap de conglomerados dentro de estratos ({N_BOOT} réplicas)...")
    designs = build_roster_designs(rosters)
    for s in SURVEY_ORDER:
        d = designs[s]
        print(f"  {s}: {len(d.cluster_ids)} conglomerados, {d.n_strata} estratos (unitários: {d.n_singleton_strata})")

    print("3/4 Calculando tabelas agregadas (G1–G9) e salvando CSVs em reports/educacao/...")
    g1, g2 = compute_g1_g2(rosters, designs)
    g3 = compute_g3(rosters, designs)
    g4_age, g4_lvl = compute_g4(rosters, designs)
    g5 = compute_g5(rosters, designs)
    g6 = compute_g6(rosters, designs)
    g7 = compute_g7(rosters, designs)
    g8 = compute_g8()
    g9_sub, g9_mes, g9_prov = compute_g9(rosters, designs)

    tables = {
        "g1_coortes_estoque.csv": g1,
        "g2_gap_sexo_coortes.csv": g2,
        "g3_frequencia_idade_sexo.csv": g3,
        "g4_mics6_1400_1401.csv": g4_age,
        "g4_mics6_niveis_13_18.csv": g4_lvl,
        "g5_placebo_mics4.csv": g5,
        "g6_did_veto.csv": g6,
        "g7_provincias_mics6.csv": g7,
        "g8_mulheres_casadas_25_49.csv": g8,
        "g9_investigacao_primario.csv": g9_sub,
        "g9_mes_entrevista.csv": g9_mes,
        "g9_provincias_primario.csv": g9_prov,
    }
    for fname, df in tables.items():
        df.to_csv(OUT_DIR / fname, index=False)
        n_lt25 = int(df["n_menor_25"].sum()) if "n_menor_25" in df.columns else 0
        print(f"  {fname}: {len(df)} linhas agregadas (células n<25: {n_lt25})")

    print("4/4 Gerando figuras PNG (150 dpi) em reports/educacao/figuras/...")
    figs = [
        plot_g1(g1),
        plot_g2(g2),
        plot_g3(g3),
        plot_g4(g4_age, g4_lvl),
        plot_g5(g5),
        plot_g6(g6),
        plot_g7(g7),
        plot_g8(g8),
        plot_g9(g9_sub, g9_mes, g9_prov),
    ]
    for p in figs:
        print(f"  {p.relative_to(REPO_ROOT)}")

    print("\n=== Resumo G6 (Diferença-em-diferenças e Tripla Diferença, p.p.) ===")
    cols_g6 = ["especificacao_rotulo", "pesquisa", "componente", "n_nao_ponderado", "%_ponderado", "ic_inf", "ic_sup", "ep_wls_cluster"]
    print(g6[cols_g6].to_string(index=False))

    print("\nConcluído com sucesso.")


if __name__ == "__main__":
    main()
