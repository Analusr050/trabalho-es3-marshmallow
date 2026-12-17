from __future__ import annotations

import argparse
import ast
import csv
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_REPO = ROOT / "marshmallow"
DEFAULT_OUT = ROOT / "analise" / "inventario-testes.csv"


def collect_cases(repo: Path) -> Counter[tuple[str, str, str]]:
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "--collect-only",
            "-q",
            "-p",
            "no:cacheprovider",
        ],
        cwd=repo,
        capture_output=True,
        text=True,
        check=True,
    )
    counts: Counter[tuple[str, str, str]] = Counter()
    for raw in result.stdout.splitlines():
        line = raw.strip()
        if "::" not in line:
            continue
        prefix = line.split("[", 1)[0]
        parts = prefix.split("::")
        if len(parts) < 2:
            continue
        filename = parts[0]
        if len(parts) == 2:
            cls, method = "", parts[1]
        else:
            cls, method = parts[-2], parts[-1]
        counts[(filename, cls, method)] += 1
    return counts


def discover_tests(repo: Path) -> list[dict[str, str | int]]:
    rows: list[dict[str, str | int]] = []
    for path in sorted((repo / "tests").glob("test_*.py")):
        relative = path.relative_to(repo).as_posix()
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if node.name.startswith("test_"):
                    rows.append(
                        {
                            "arquivo": relative,
                            "classe": "",
                            "metodo": node.name,
                            "linha": node.lineno,
                        }
                    )
            elif isinstance(node, ast.ClassDef):
                for child in node.body:
                    if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        if child.name.startswith("test_"):
                            rows.append(
                                {
                                    "arquivo": relative,
                                    "classe": node.name,
                                    "metodo": child.name,
                                    "linha": child.lineno,
                                }
                            )
    return rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", type=Path, default=DEFAULT_REPO)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()

    cases = collect_cases(args.repo)
    rows = discover_tests(args.repo)

    for row in rows:
        key = (str(row["arquivo"]), str(row["classe"]), str(row["metodo"]))
        row["casos"] = cases.get(key, 0)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    fields = ["arquivo", "classe", "metodo", "linha", "casos"]
    with args.out.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)

    by_file_methods: Counter[str] = Counter()
    by_file_cases: Counter[str] = Counter()
    not_collected = 0
    for row in rows:
        by_file_methods[str(row["arquivo"])] += 1
        by_file_cases[str(row["arquivo"])] += int(row["casos"])
        if int(row["casos"]) == 0:
            not_collected += 1

    print("Resumo do Inventário de Testes (Marshmallow 4.4.0)")
    print(f"{'Arquivo':<28}{'Métodos':>8}{'Casos':>8}")
    for name in sorted(by_file_methods):
        print(
            f"{name:<28}{by_file_methods[name]:>8}{by_file_cases[name]:>8}"
        )
    print("-" * 44)
    print(f"{'TOTAL':<28}{len(rows):>8}{sum(by_file_cases.values()):>8}")
    print(f"Métodos sem casos coletados: {not_collected}")
    print(f"Arquivo gerado em: {args.out}")


if __name__ == "__main__":
    main()
