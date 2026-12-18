from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon

ROOT = Path(__file__).resolve().parent.parent
ANALISE = ROOT / "analise"
OUT = ANALISE / "figuras"
OUT.mkdir(parents=True, exist_ok=True)

NAVY = "#0F2740"
TEAL = "#0E7C7B"
BLUE = "#3B82A0"
ORANGE = "#E67E22"
RED = "#C0392B"
GREEN = "#2E8B57"
GRAY = "#94A3B8"
LIGHT = "#E2E8F0"

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.edgecolor": "#CBD5E1",
        "axes.labelcolor": NAVY,
        "text.color": NAVY,
        "xtick.color": "#475569",
        "ytick.color": "#475569",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
    }
)


def save(fig, name: str) -> None:
    fig.savefig(OUT / name, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def load_data():
    inv = list(csv.DictReader((ANALISE / "inventario-testes.csv").open(encoding="utf-8")))
    classes = list(csv.DictReader((ANALISE / "metricas-classes.csv").open(encoding="utf-8")))
    methods = list(csv.DictReader((ANALISE / "metricas-metodos.csv").open(encoding="utf-8")))
    cov = json.loads((ANALISE / "coverage.json").read_text(encoding="utf-8"))
    mut_before = json.loads((ANALISE / "mutacao-antes-cicd.json").read_text(encoding="utf-8"))
    mut_after = json.loads((ANALISE / "mutacao-depois-cicd.json").read_text(encoding="utf-8"))
    return inv, classes, methods, cov, mut_before, mut_after


def fig_suite_cases(inv) -> None:
    by = defaultdict(int)
    for r in inv:
        by[r["arquivo"].replace("tests/test_", "").replace(".py", "")] += int(r["casos"])
    items = sorted(by.items(), key=lambda x: x[1])
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    labels = [k for k, _ in items]
    vals = [v for _, v in items]
    bars = ax.barh(labels, vals, color=TEAL, height=0.68)
    for b, v in zip(bars, vals):
        ax.text(b.get_width() + 5, b.get_y() + b.get_height() / 2, str(v), va="center", fontsize=9)
    ax.set_xlabel("Casos coletados pelo pytest")
    ax.set_xlim(0, max(vals) * 1.15)
    ax.grid(axis="x", color=LIGHT, linewidth=0.7)
    ax.set_axisbelow(True)
    save(fig, "fig_suite_casos.png")


def fig_pyramid(inv) -> None:
    levels = Counter()
    cases = Counter()
    for r in inv:
        levels[r["nivel"]] += 1
        cases[r["nivel"]] += int(r["casos"])
    fig, ax = plt.subplots(figsize=(7.4, 4.6))
    ax.set_xlim(-5.8, 5.8)
    ax.set_ylim(-0.2, 3.4)
    ax.axis("off")
    # base (unidade), meio (integração), topo (sistema)
    polys = [
        ([(-5.0, 0.0), (5.0, 0.0), (3.9, 1.05), (-3.9, 1.05)], "#0E7C7B", "Unidade", levels["unidade"], cases["unidade"], 69.4),
        ([(-3.9, 1.15), (3.9, 1.15), (2.6, 2.2), (-2.6, 2.2)], "#3B82A0", "Integração", levels["integracao"], cases["integracao"], 30.6),
        ([(-2.6, 2.3), (2.6, 2.3), (0.0, 3.25)], "#E67E22", "Sistema", levels["sistema"], cases["sistema"], 0.0),
    ]
    for pts, color, label, n_methods, n_cases, pct in polys:
        ax.add_patch(Polygon(pts, closed=True, facecolor=color, edgecolor="white", linewidth=2))
        cy = sum(p[1] for p in pts) / len(pts)
        if label == "Sistema":
            ax.text(0, 2.64, f"{label}\n{n_methods} métodos · {n_cases} casos\n(0,0%)", ha="center", va="center", color="white", fontsize=7.5, fontweight="bold", linespacing=1.15)
        elif label == "Unidade":
            ax.text(0, 0.52, f"{label}\n{n_methods} métodos (56,8%)  ·  {n_cases} casos ({pct:.1f}%)", ha="center", va="center", color="white", fontsize=10.5, fontweight="bold")
        else:
            ax.text(0, 1.66, f"{label}\n{n_methods} métodos (43,2%)\n{n_cases} casos ({pct:.1f}%)", ha="center", va="center", color="white", fontsize=10, fontweight="bold", linespacing=1.2)
    ax.text(-5.6, 0.1, "Base", fontsize=8, color="#64748B")
    ax.text(-5.6, 3.0, "Topo", fontsize=8, color="#64748B")
    save(fig, "fig_piramide.png")


def fig_pyramid_files(inv) -> None:
    by = defaultdict(lambda: Counter())
    for r in inv:
        name = r["arquivo"].replace("tests/test_", "").replace(".py", "")
        by[name][r["nivel"]] += 1
    items = sorted(by.items(), key=lambda x: sum(x[1].values()))
    names = [x[0] for x in items]
    unit = [x[1]["unidade"] for x in items]
    integ = [x[1]["integracao"] for x in items]
    fig, ax = plt.subplots(figsize=(7.4, 4.3))
    y = range(len(names))
    b1 = ax.barh(list(y), unit, color=TEAL, height=0.68, label="Unidade")
    b2 = ax.barh(list(y), integ, left=unit, color=BLUE, height=0.68, label="Integração")
    for i, (u, it) in enumerate(zip(unit, integ)):
        ax.text(u + it + 1.5, i, str(u + it), va="center", fontsize=8.5)
    ax.set_yticks(list(y))
    ax.set_yticklabels(names)
    ax.set_xlabel("Métodos test_*")
    ax.set_xlim(0, max(u + it for u, it in zip(unit, integ)) * 1.12)
    ax.grid(axis="x", color=LIGHT, linewidth=0.7)
    ax.set_axisbelow(True)
    ax.legend(loc="lower right", frameon=False)
    save(fig, "fig_piramide_arquivos.png")


def fig_coverage_files(cov) -> None:
    rows = []
    for f, info in cov["files"].items():
        s = info["summary"]
        if s["num_statements"] == 0:
            continue
        name = f.replace("src/marshmallow/", "").replace("experimental/", "exp/")
        rows.append((name, s["percent_statements_covered"], s["percent_branches_covered"]))
    rows.sort(key=lambda x: x[2])
    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    y = list(range(len(rows)))
    h = 0.36
    ax.barh([i + h / 2 for i in y], [r[1] for r in rows], height=h, color=TEAL, label="C0")
    ax.barh([i - h / 2 for i in y], [r[2] for r in rows], height=h, color=BLUE, label="C1")
    for i, (_, c0, c1) in enumerate(rows):
        ax.text(c0 + 0.5, i + h / 2, f"{c0:.1f}", va="center", fontsize=7.5)
        ax.text(c1 + 0.5, i - h / 2, f"{c1:.1f}", va="center", fontsize=7.5)
    ax.set_yticks(y)
    ax.set_yticklabels([r[0] for r in rows], fontsize=8.5)
    ax.set_xlim(0, 109)
    ax.set_xlabel("Cobertura (%)")
    ax.grid(axis="x", color=LIGHT, linewidth=0.7)
    ax.set_axisbelow(True)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.27), frameon=False, ncol=2)
    save(fig, "fig_cobertura_arquivos.png")


def fig_coverage_donut(cov) -> None:
    t = cov["totals"]
    covered = t["covered_lines"] + t["covered_branches"]
    missing = t["missing_lines"] + t["missing_branches"]
    fig, ax = plt.subplots(figsize=(4.2, 4.2))
    ax.pie(
        [covered, missing],
        colors=[TEAL, "#E2E8F0"],
        startangle=90,
        counterclock=False,
        wedgeprops=dict(width=0.28, edgecolor="white", linewidth=2),
    )
    ax.text(0, 0.08, f"{t['percent_covered']:.2f}%", ha="center", va="center", fontsize=22, fontweight="bold", color=NAVY)
    ax.text(0, -0.22, "cobertura combinada", ha="center", va="center", fontsize=9, color="#475569")
    ax.text(0, -1.32, f"{covered} cobertos  ·  {missing} lacunas", ha="center", fontsize=8.5, color="#475569")
    save(fig, "fig_cobertura_donut.png")


def fig_coverage_gaps(cov) -> None:
    rows = []
    for f, info in cov["files"].items():
        ml = len(info.get("missing_lines", []))
        mb = len(info.get("missing_branches", []))
        if ml or mb:
            name = f.replace("src/marshmallow/", "")
            rows.append((name, ml, mb))
    rows.sort(key=lambda x: (x[1] + x[2]))
    fig, ax = plt.subplots(figsize=(6.6, 3.0))
    names = [r[0] for r in rows]
    ml = [r[1] for r in rows]
    mb = [r[2] for r in rows]
    ax.barh(names, ml, color=ORANGE, label="Linhas descobertas")
    ax.barh(names, mb, left=ml, color=RED, label="Branches descobertos")
    for i, (a, b) in enumerate(zip(ml, mb)):
        ax.text(a + b + 0.4, i, f"{a}+{b}", va="center", fontsize=9)
    ax.set_xlabel("Lacunas")
    ax.set_xlim(0, max(a + b for a, b in zip(ml, mb)) * 1.2)
    ax.grid(axis="x", color=LIGHT, linewidth=0.7)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    save(fig, "fig_cobertura_lacunas.png")


def fig_cc_rank(methods) -> None:
    c = Counter(r["rank"] for r in methods)
    ranks = ["A", "B", "C", "D", "E", "F"]
    vals = [c.get(r, 0) for r in ranks]
    colors = [TEAL, BLUE, ORANGE, RED, "#7F1D1D", "#450A0A"]
    fig, ax = plt.subplots(figsize=(5.8, 3.2))
    bars = ax.bar(ranks, vals, color=colors, width=0.62)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 3, str(v), ha="center", fontsize=9)
    ax.set_ylabel("Métodos/funções")
    ax.set_xlabel("Rank de complexidade (radon)")
    ax.set_ylim(0, max(vals) * 1.15)
    ax.grid(axis="y", color=LIGHT, linewidth=0.7)
    ax.set_axisbelow(True)
    save(fig, "fig_cc_rank.png")


def fig_cc_top(methods) -> None:
    top = sorted(methods, key=lambda r: -int(r["complexidade"]))[:10]
    labels = [f"{r['classe'].replace('(módulo)', 'módulo')}.{r['metodo']} ({r['arquivo']}:{r['linha']})" for r in top]
    vals = [int(r["complexidade"]) for r in top]
    fig, ax = plt.subplots(figsize=(8.0, 3.8))
    y = list(range(len(top)))[::-1]
    bars = ax.barh(y, vals, color=[RED if v >= 20 else ORANGE if v >= 15 else BLUE for v in vals], height=0.66)
    for b, v in zip(bars, vals):
        ax.text(v + 0.3, b.get_y() + b.get_height() / 2, str(v), va="center", fontsize=9)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=8)
    ax.set_xlabel("Complexidade ciclomática (CC)")
    ax.set_xlim(0, max(vals) * 1.14)
    ax.grid(axis="x", color=LIGHT, linewidth=0.7)
    ax.set_axisbelow(True)
    save(fig, "fig_cc_top.png")


def fig_lcom_top(classes) -> None:
    top = sorted(classes, key=lambda r: -int(r["lcom"]))[:10]
    labels = [f"{r['classe']} ({r['arquivo']})" for r in top]
    vals = [int(r["lcom"]) for r in top]
    fig, ax = plt.subplots(figsize=(7.2, 3.7))
    y = list(range(len(top)))[::-1]
    bars = ax.barh(y, vals, color=[RED if v > 50 else ORANGE if v > 10 else BLUE for v in vals], height=0.66)
    for b, v in zip(bars, vals):
        ax.text(v + max(vals) * 0.01, b.get_y() + b.get_height() / 2, str(v), va="center", fontsize=9)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=8.5)
    ax.set_xlabel("LCOM (Chidamber & Kemerer)")
    ax.set_xlim(0, max(vals) * 1.15)
    ax.grid(axis="x", color=LIGHT, linewidth=0.7)
    ax.set_axisbelow(True)
    save(fig, "fig_lcom_top.png")


def fig_cbo_top(classes) -> None:
    top = sorted(classes, key=lambda r: -int(r["cbo"]))[:10]
    labels = [f"{r['classe']} ({r['arquivo']})" for r in top]
    vals = [int(r["cbo"]) for r in top]
    fig, ax = plt.subplots(figsize=(7.2, 3.7))
    y = list(range(len(top)))[::-1]
    bars = ax.barh(y, vals, color=[RED if v > 10 else ORANGE if v > 5 else BLUE for v in vals], height=0.66)
    for b, v in zip(bars, vals):
        ax.text(v + 0.15, b.get_y() + b.get_height() / 2, str(v), va="center", fontsize=9)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=8.5)
    ax.set_xlabel("CBO (classes distintas referenciadas)")
    ax.set_xlim(0, max(vals) * 1.16)
    ax.grid(axis="x", color=LIGHT, linewidth=0.7)
    ax.set_axisbelow(True)
    save(fig, "fig_cbo_top.png")


def fig_first() -> None:
    labels = ["Fast", "Isolated", "Repeatable", "Self-\nvalidating", "Timely"]
    vals = [20, 19, 18, 19, 19]
    colors = [TEAL if v == 20 else BLUE for v in vals]
    fig, ax = plt.subplots(figsize=(5.8, 3.1))
    bars = ax.bar(labels, vals, color=colors, width=0.6)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.3, f"{v}/20", ha="center", fontsize=9)
    ax.set_ylim(0, 22)
    ax.set_ylabel("Métodos que atendem plenamente")
    ax.set_xlabel("Critério FIRST")
    ax.grid(axis="y", color=LIGHT, linewidth=0.7)
    ax.set_axisbelow(True)
    save(fig, "fig_first.png")


def fig_orderedset_cov() -> None:
    labels = ["C0 (comandos)", "C1 (branches)", "Combinada"]
    before = [68.52, 55.56, 65.28]
    after = [90.74, 94.44, 91.67]
    fig, ax = plt.subplots(figsize=(6.0, 3.3))
    x = range(len(labels))
    w = 0.34
    b1 = ax.bar([i - w / 2 for i in x], before, width=w, color=GRAY, label="Antes (suíte base)")
    b2 = ax.bar([i + w / 2 for i in x], after, width=w, color=TEAL, label="Depois (novos testes)")
    for bars in (b1, b2):
        for b in bars:
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 1.5, f"{b.get_height():.1f}%", ha="center", fontsize=8)
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels)
    ax.set_ylim(0, 112)
    ax.set_ylabel("Cobertura (%)")
    ax.grid(axis="y", color=LIGHT, linewidth=0.7)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    save(fig, "fig_orderedset_cov.png")


def fig_mutation(before, after) -> None:
    fig, ax = plt.subplots(figsize=(6.2, 3.2))
    cats = ["Mortos", "Sobreviveram", "Timeout", "Sem testes"]
    x = [0, 1]
    vals_b = [before["killed"], before["survived"], before.get("timeout", 0), before.get("no_tests", 0)]
    vals_a = [after["killed"], after["survived"], after.get("timeout", 0), after.get("no_tests", 0)]
    colors = [TEAL, RED, ORANGE, GRAY]
    bottoms = [0, 0]
    for c, color in zip(range(4), colors):
        b_vals = [vals_b[c], vals_a[c]]
        ax.bar(x, b_vals, bottom=bottoms, color=color, width=0.48, label=cats[c])
        for i, v in enumerate(b_vals):
            if v:
                ax.text(x[i], bottoms[i] + v / 2, str(v), ha="center", va="center", color="white", fontsize=9, fontweight="bold")
        bottoms = [bottoms[i] + b_vals[i] for i in range(2)]
    ax.set_xticks(x)
    ax.set_xticklabels(["Antes", "Depois"])
    ax.set_ylabel("Mutantes (total = 59)")
    ax.set_ylim(0, 66)
    ax.grid(axis="y", color=LIGHT, linewidth=0.7)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=8, ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.16))
    save(fig, "fig_mutacao.png")


def main() -> None:
    inv, classes, methods, cov, mut_before, mut_after = load_data()
    fig_suite_cases(inv)
    fig_pyramid(inv)
    fig_pyramid_files(inv)
    fig_coverage_files(cov)
    fig_coverage_donut(cov)
    fig_coverage_gaps(cov)
    fig_cc_rank(methods)
    fig_cc_top(methods)
    fig_lcom_top(classes)
    fig_cbo_top(classes)
    fig_first()
    fig_orderedset_cov()
    fig_mutation(mut_before, mut_after)
    print("Figuras geradas em:", OUT)
    for p in sorted(OUT.glob("*.png")):
        print(" -", p.name)


if __name__ == "__main__":
    main()
