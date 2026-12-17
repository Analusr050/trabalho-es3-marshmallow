from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CSV = ROOT / "analise" / "inventario-testes.csv"


def classify(arquivo: str, classe: str, metodo: str) -> tuple[str, str]:
    name = Path(arquivo).name
    if name == "test_validate.py":
        return (
            "unidade",
            "Validador de validate testado isoladamente com entradas fixas; sem Schema.",
        )
    if name == "test_utils.py":
        return (
            "unidade",
            "Funções utilitárias puras de utils com entradas fixas.",
        )
    if name == "test_exceptions.py":
        return (
            "unidade",
            "Comportamento de ValidationError isolado (mensagens e normalização).",
        )
    if name == "test_error_store.py":
        return (
            "unidade",
            "ErrorStore isolado (merge_errors, armazenamento e limpeza de erros).",
        )
    if name == "test_registry.py":
        return (
            "unidade",
            "Registro de classes em class_registry e resolução de nomes, sem I/O.",
        )
    if name == "test_options.py":
        return (
            "unidade",
            "Opções do Schema (ordem de campos, include, many) em schemas mínimos; configuração sem fluxo completo.",
        )
    if name == "test_fields.py":
        if classe in ("TestNestedField", "TestListNested", "TestTupleNested", "TestDictNested"):
            return (
                "unidade",
                "Campo Nested/List/Tuple/Dict isolado; Schema mínimo apenas como apoio.",
            )
        if classe == "TestFieldPreAndPostLoad":
            return (
                "unidade",
                "Callbacks pre_load/post_load do campo isolado; Schema mínimo apenas como apoio.",
            )
        if classe == "TestAbstractBaseFields":
            return (
                "unidade",
                "Criação e instanciação das classes-base abstratas de fields.",
            )
        return (
            "unidade",
            "Campo de fields testado isoladamente (serialização, desserialização, metadados ou erros).",
        )
    if name == "test_serialization.py":
        if classe == "TestFieldSerialization":
            return (
                "unidade",
                "Campo isolado de fields serializado/desserializado sem orquestração de Schema.",
            )
        return (
            "integracao",
            "Schema real orquestra fields no dump/load; fluxo de serialização de ponta a ponta em processo.",
        )
    if name == "test_deserialization.py":
        if classe in ("TestDeserializingNone", "TestFieldDeserialization"):
            return (
                "unidade",
                "Campo isolado de fields desserializado com entradas fixas e exceções esperadas.",
            )
        return (
            "integracao",
            "Schema + fields + validação/erros; fluxo de load de ponta a ponta em processo.",
        )
    if name == "test_schema.py":
        if classe == "MySchema":
            return (
                "integracao",
                "Schema + fields + handler de erro; NÃO coletado pelo pytest: classe MySchema não segue o padrão Test*.",
            )
        return (
            "integracao",
            "Schema orquestra fields, validadores, hooks e contexto; fluxo completo de dump/load em processo.",
        )
    if name == "test_decorators.py":
        return (
            "integracao",
            "Hooks/decoradores (pre_load, post_load, validates) atravessam Schema e fields.",
        )
    if name == "test_context.py":
        return (
            "integracao",
            "Context experimental em cooperação com Schema/fields durante load.",
        )
    return ("unidade", "Teste de unidade por escopo predominante.")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV)
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args()
    out = args.out or args.csv

    with args.csv.open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))

    order = ["unidade", "integracao", "sistema"]
    method_counts: Counter[str] = Counter()
    case_counts: Counter[str] = Counter()
    by_file: dict[str, dict[str, int]] = defaultdict(lambda: {"metodos": 0, "casos": 0})

    for row in rows:
        nivel, justificativa = classify(
            row["arquivo"], row.get("classe", ""), row["metodo"]
        )
        row["nivel"] = nivel
        row["justificativa"] = justificativa
        row["casos"] = int(row.get("casos", 0))
        method_counts[nivel] += 1
        case_counts[nivel] += row["casos"]
        by_file[row["arquivo"]]["metodos"] += 1
        by_file[row["arquivo"]]["casos"] += row["casos"]

    fields = [
        "arquivo",
        "classe",
        "metodo",
        "linha",
        "casos",
        "nivel",
        "justificativa",
    ]
    with out.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({field: row[field] for field in fields})

    total_methods = sum(method_counts.values())
    total_cases = sum(case_counts.values())
    print("Classificação na pirâmide de testes")
    print(f"{'Nível':<12}{'Métodos':>10}{'%':>8}{'Casos':>8}{'%':>8}")
    for level in order:
        pm = 100 * method_counts[level] / total_methods if total_methods else 0
        pc = 100 * case_counts[level] / total_cases if total_cases else 0
        print(
            f"{level:<12}{method_counts[level]:>10}{pm:>7.1f}%{case_counts[level]:>8}{pc:>7.1f}%"
        )
    print("-" * 46)
    print(f"{'TOTAL':<12}{total_methods:>10}{100.0:>7.1f}%{total_cases:>8}{100.0:>7.1f}%")
    print()
    print(f"{'Arquivo':<40}{'Métodos':>8}{'Casos':>8}")
    for name in sorted(by_file):
        print(f"{name:<40}{by_file[name]['metodos']:>8}{by_file[name]['casos']:>8}")
    print(f"Arquivo atualizado em: {out}")


if __name__ == "__main__":
    main()
