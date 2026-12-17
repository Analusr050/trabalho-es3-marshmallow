from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_JSON = ROOT / "analise" / "coverage.json"
DEFAULT_CSV = ROOT / "analise" / "cobertura-classes.csv"

FIELDS = [
    "arquivo",
    "classe",
    "statements",
    "cobertos",
    "descobertos",
    "c0_pct",
    "branches",
    "branches_cobertos",
    "branches_parciais",
    "branches_descobertos",
    "c1_pct",
    "cobertura_pct",
    "linhas_descobertas",
    "branches_faltantes",
]


def pct(part: int, total: int, default: float = 100.0) -> float:
    if total == 0:
        return default
    return 100.0 * part / total


def coleta_rows(data: dict) -> list[dict]:
    rows: list[dict] = []
    for arquivo, info in data["files"].items():
        classes = info.get("classes", {})
        for classe, body in classes.items():
            summary = body["summary"]
            statements = summary["num_statements"]
            branches = summary["num_branches"]
            missing_lines = body.get("missing_lines", [])
            missing_branches = body.get("missing_branches", [])
            if statements == 0 and branches == 0 and not missing_lines and not missing_branches:
                continue
            rows.append(
                {
                    "arquivo": arquivo,
                    "classe": classe or "(módulo)",
                    "statements": statements,
                    "cobertos": summary["covered_lines"],
                    "descobertos": summary["missing_lines"],
                    "c0_pct": round(
                        pct(summary["covered_lines"], statements), 2
                    ),
                    "branches": branches,
                    "branches_cobertos": summary["covered_branches"],
                    "branches_parciais": summary["num_partial_branches"],
                    "branches_descobertos": summary["missing_branches"],
                    "c1_pct": round(
                        pct(summary["covered_branches"], branches), 2
                    ),
                    "cobertura_pct": round(summary["percent_covered"], 2),
                    "linhas_descobertas": ";".join(str(n) for n in missing_lines),
                    "branches_faltantes": ";".join(
                        f"{a}->{b}" for a, b in missing_branches
                    ),
                }
            )
    rows.sort(key=lambda row: (row["arquivo"], row["classe"]))
    return rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--coverage", type=Path, default=DEFAULT_JSON)
    parser.add_argument("--out", type=Path, default=DEFAULT_CSV)
    args = parser.parse_args()

    data = json.loads(args.coverage.read_text(encoding="utf-8"))
    rows = coleta_rows(data)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    totals = data["totals"]
    print("Cobertura por arquivo")
    print(f"{'Arquivo':<42}{'C0 %':>8}{'C1 %':>8}{'Comb %':>9}{'Lacunas':>9}")
    for arquivo in sorted(data["files"]):
        info = data["files"][arquivo]
        summary = info["summary"]
        gaps = len(info.get("missing_lines", [])) + len(
            info.get("missing_branches", [])
        )
        print(
            f"{arquivo:<42}{summary['percent_statements_covered']:>8.2f}"
            f"{summary['percent_branches_covered']:>8.2f}"
            f"{summary['percent_covered']:>9.2f}{gaps:>9}"
        )
    print("-" * 76)
    print(
        f"{'TOTAL':<42}{totals['percent_statements_covered']:>8.2f}"
        f"{totals['percent_branches_covered']:>8.2f}"
        f"{totals['percent_covered']:>9.2f}"
        f"{totals['missing_lines'] + totals['missing_branches']:>9}"
    )
    print()
    print(
        f"Classes: {len(rows)} | Statements: {totals['covered_lines']}/{totals['num_statements']}"
        f" ({totals['percent_statements_covered']:.2f} %) | Branches:"
        f" {totals['covered_branches']}/{totals['num_branches']}"
        f" ({totals['percent_branches_covered']:.2f} %) | Combinada:"
        f" {totals['percent_covered']:.2f} %"
    )
    print(f"CSV gerado em: {args.out}")


if __name__ == "__main__":
    main()
