from __future__ import annotations

import argparse
import ast
import csv
from collections import defaultdict
from pathlib import Path

from radon.complexity import cc_rank, cc_visit

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SRC = ROOT / "marshmallow" / "src" / "marshmallow"
DEFAULT_OUT_DIR = ROOT / "analise"

BUILTINS = set(dir(__builtins__))
TYPOING_MODULES = {"typing", "typing_extensions", "__future__", "types"}


def is_overload(node: ast.AST) -> bool:
    for dec in getattr(node, "decorator_list", []):
        name = dotted_name(dec) if isinstance(dec, (ast.Name, ast.Attribute)) else None
        if name and name.split(".")[-1] == "overload":
            return True
    return False


def module_name(src_dir: Path, path: Path) -> str:
    rel = path.relative_to(src_dir.parent).with_suffix("")
    parts = list(rel.parts)
    if parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts)


def dotted_name(node: ast.AST) -> str | None:
    """Reconstrói uma cadeia `a.b.c` a partir de um nó Attribute/Name."""
    parts: list[str] = []
    cur = node
    while isinstance(cur, ast.Attribute):
        parts.append(cur.attr)
        cur = cur.value
    if not isinstance(cur, ast.Name):
        return None
    parts.append(cur.id)
    return ".".join(reversed(parts))


class ClassInfo:
    def __init__(self, node: ast.ClassDef, file: str, module: str, qualname: str):
        self.node = node
        self.file = file
        self.module = module
        self.qualname = qualname
        self.fqn = f"{module}.{qualname}"
        self.methods: dict[str, list[ast.FunctionDef | ast.AsyncFunctionDef]] = defaultdict(list)
        for child in node.body:
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                self.methods[child.name].append(child)


def collect_imports(tree: ast.Module) -> tuple[dict[str, str], set[str]]:
    """Mapeia nomes locais -> alvo qualificado e devolve os aliases de módulo."""
    symbols: dict[str, str] = {}
    module_aliases: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.asname:
                    symbols[alias.asname] = alias.name
                    module_aliases.add(alias.asname)
                else:
                    root = alias.name.split(".")[0]
                    symbols[root] = root
                    module_aliases.add(root)
        elif isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            for alias in node.names:
                if alias.name == "*":
                    continue
                local = alias.asname or alias.name
                symbols[local] = f"{mod}.{alias.name}" if mod else alias.name
    return symbols, module_aliases


def self_attributes(func: ast.AST) -> set[str]:
    attrs: set[str] = set()
    for node in ast.walk(func):
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            if node.value.id == "self":
                attrs.add(node.attr)
    return attrs


def self_method_calls(func: ast.AST) -> set[str]:
    calls: set[str] = set()
    for node in ast.walk(func):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if isinstance(node.func.value, ast.Name) and node.func.value.id == "self":
                calls.add(node.func.attr)
    return calls


def lcom_ck(methods: list[ast.AST]) -> int:
    """LCOM de Chidamber & Kemerer (LCOM1): max(0, P - Q).

    P = pares de métodos que não compartilham nenhum atributo de instância (self.x);
    Q = pares que compartilham ao menos um atributo.
    """
    n = len(methods)
    if n < 2:
        return 0
    sets = [self_attributes(m) for m in methods]
    p = q = 0
    for i in range(n):
        for j in range(i + 1, n):
            if sets[i] & sets[j]:
                q += 1
            else:
                p += 1
    return max(0, p - q)


def lcom4(method_nodes: list[ast.AST]) -> int:
    """LCOM4 (Hitz & Montazeri): componentes conexos ligando métodos que
    compartilham atributo de instância ou que um chama o outro via self."""
    n = len(method_nodes)
    if n == 0:
        return 0
    names = [m.name for m in method_nodes]
    attrs = [self_attributes(m) for m in method_nodes]
    calls = [self_method_calls(m) for m in method_nodes]
    parent = list(range(n))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    for i in range(n):
        for j in range(i + 1, n):
            if attrs[i] & attrs[j]:
                union(i, j)
    name_to_idx = {name: idx for idx, name in enumerate(names)}
    for i, called in enumerate(calls):
        for c in called:
            if c in name_to_idx and name_to_idx[c] != i:
                union(i, name_to_idx[c])
    return len({find(i) for i in range(n)})


class CboResolver:
    def __init__(self, project_classes: set[str]):
        self.project_classes = project_classes

    def _is_class_like(self, fqn: str) -> bool:
        if fqn in self.project_classes:
            return True
        last = fqn.rsplit(".", 1)[-1]
        if fqn.startswith(("typing.", "typing_extensions.", "__future__.")):
            return False
        if last in BUILTINS:
            return False
        return last[:1].isupper()

    def resolve_name(self, name: str, module: str, imports: dict[str, str],
                     local_classes: set[str]) -> str | None:
        if name in BUILTINS:
            return None
        if name in local_classes:
            return f"{module}.{name}"
        if name in imports:
            target = imports[name]
            if target in self.project_classes:
                return target
            # símbolo do próprio projeto que não é classe (constante/função)
            if target.startswith("marshmallow."):
                return None
            if self._is_class_like(target):
                return target
        return None

    def references(self, node: ast.ClassDef, module: str, imports: dict[str, str],
                   module_aliases: set[str], local_classes: set[str],
                   own_fqn: str) -> set[str]:
        refs: set[str] = set()

        def walk(n: ast.AST) -> None:
            if isinstance(n, ast.ClassDef) and n is not node:
                return
            if isinstance(n, ast.Attribute):
                chain = dotted_name(n)
                if chain is not None and "." in chain:
                    root, rest = chain.split(".", 1)
                    if root in module_aliases and root in imports:
                        fq = f"{imports[root]}.{rest}"
                        if fq in self.project_classes:
                            refs.add(fq)
                        elif not fq.startswith("marshmallow.") and self._is_class_like(fq):
                            refs.add(fq)
                        return
                    if root in module_aliases and root not in imports:
                        if chain in self.project_classes:
                            refs.add(chain)
                        elif not chain.startswith("marshmallow.") and self._is_class_like(chain):
                            refs.add(chain)
                        return
                    # atributo de instância/objeto (ex.: self.attr): visita a raiz
                    walk(n.value)
                    return
            if isinstance(n, ast.Name):
                if isinstance(n.ctx, ast.Load):
                    fq = self.resolve_name(n.id, module, imports, local_classes)
                    if fq:
                        refs.add(fq)
                return
            for child in ast.iter_child_nodes(n):
                walk(child)

        for base in node.bases:
            walk(base)
        for kw in node.keywords:
            walk(kw.value)
        for child in node.body:
            walk(child)
        refs.discard(own_fqn)
        return refs


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--src", type=Path, default=DEFAULT_SRC)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    args = parser.parse_args()

    files = sorted(args.src.rglob("*.py"))
    parsed: dict[Path, tuple[str, ast.Module, dict[str, str], set[str]]] = {}
    project_classes: set[str] = set()
    local_classes_by_module: dict[str, set[str]] = {}
    class_infos: list[ClassInfo] = []
    module_functions: list[tuple[str, str, ast.FunctionDef | ast.AsyncFunctionDef]] = []

    for path in files:
        mod = module_name(args.src, path)
        tree = ast.parse(path.read_text(encoding="utf-8"))
        imports, module_aliases = collect_imports(tree)
        parsed[path] = (mod, tree, imports, module_aliases)
        locals_: set[str] = set()
        for node in tree.body:
            if isinstance(node, ast.ClassDef):
                locals_.add(node.name)
                project_classes.add(f"{mod}.{node.name}")
                class_infos.append(ClassInfo(node, path.name, mod, node.name))
                for sub in node.body:
                    if isinstance(sub, ast.ClassDef):
                        project_classes.add(f"{mod}.{node.name}.{sub.name}")
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if not is_overload(node):
                    module_functions.append((path.name, mod, node))
        local_classes_by_module[mod] = locals_

    resolver = CboResolver(project_classes)

    # complexidade ciclomática via radon: método -> (cc, rank)
    cc_by_method: dict[tuple[str, int, str], tuple[int, str]] = {}
    cc_module: dict[tuple[str, str], tuple[int, str]] = {}
    for path in files:
        source = path.read_text(encoding="utf-8")
        try:
            blocks = cc_visit(source)
        except Exception:
            blocks = []
        for block in blocks:
            if type(block).__name__ == "Class":
                continue
            key = (path.name, block.lineno, block.name)
            rank = cc_rank(block.complexity)
            cc_by_method[key] = (block.complexity, rank)
            if block.name and "." not in block.name:
                cc_module[(path.name, block.name)] = (block.complexity, rank)

    class_rows: list[dict] = []
    method_rows: list[dict] = []

    for info in class_infos:
        mod_entry = next(v for v in parsed.values() if v[0] == info.module)
        mod, tree, imports, module_aliases = mod_entry
        local_classes = local_classes_by_module[mod]
        node = info.node

        method_nodes = [
            m
            for m in node.body
            if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))
            and not is_overload(m)
        ]
        method_line_names = [(m.name, m.lineno) for m in method_nodes]
        method_cplx: list[int] = []
        for m in method_nodes:
            cc, rank = cc_by_method.get((info.file, m.lineno, m.name), (1, "A"))
            # radon nomeia método como "Classe.metodo" em alguns casos
            if (info.file, m.lineno, m.name) not in cc_by_method:
                for (f, line, name), val in cc_by_method.items():
                    if f == info.file and line == m.lineno and name.endswith(f".{m.name}"):
                        cc, rank = val
                        break
            method_cplx.append(cc)
            method_rows.append(
                {
                    "arquivo": info.file,
                    "classe": info.qualname,
                    "metodo": m.name,
                    "linha": m.lineno,
                    "loc": (m.end_lineno or m.lineno) - m.lineno + 1,
                    "complexidade": cc,
                    "rank": rank,
                }
            )

        lcom = lcom_ck(method_nodes)
        l4 = lcom4(method_nodes)
        cbo = len(
            resolver.references(
                node, mod, imports, module_aliases, local_classes, info.fqn
            )
        )
        all_attrs: set[str] = set()
        for m in method_nodes:
            all_attrs |= self_attributes(m)
        class_rows.append(
            {
                "arquivo": info.file,
                "modulo": mod,
                "classe": info.qualname,
                "linha": node.lineno,
                "loc": (node.end_lineno or node.lineno) - node.lineno + 1,
                "metodos": len(method_nodes),
                "atributos_instancia": len(all_attrs),
                "lcom": lcom,
                "lcom4": l4,
                "cbo": cbo,
                "wmc": sum(method_cplx),
                "cc_media": round(sum(method_cplx) / len(method_cplx), 2) if method_cplx else 0.0,
                "cc_max": max(method_cplx) if method_cplx else 0,
            }
        )

    for filename, mod, node in module_functions:
        cc, rank = cc_by_method.get((filename, node.lineno, node.name), (1, "A"))
        if (filename, node.lineno, node.name) not in cc_by_method:
            for (f, line, name), val in cc_by_method.items():
                if f == filename and line == node.lineno and name.endswith(f".{node.name}"):
                    cc, rank = val
                    break
        method_rows.append(
            {
                "arquivo": filename,
                "classe": "(módulo)",
                "metodo": node.name,
                "linha": node.lineno,
                "loc": (node.end_lineno or node.lineno) - node.lineno + 1,
                "complexidade": cc,
                "rank": rank,
            }
        )

    class_rows.sort(key=lambda r: (r["arquivo"], r["linha"]))
    method_rows.sort(key=lambda r: (r["arquivo"], r["linha"]))

    args.out_dir.mkdir(parents=True, exist_ok=True)
    classes_csv = args.out_dir / "metricas-classes.csv"
    methods_csv = args.out_dir / "metricas-metodos.csv"

    class_fields = [
        "arquivo", "modulo", "classe", "linha", "loc", "metodos",
        "atributos_instancia", "lcom", "lcom4", "cbo", "wmc", "cc_media", "cc_max",
    ]
    method_fields = ["arquivo", "classe", "metodo", "linha", "loc", "complexidade", "rank"]

    with classes_csv.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=class_fields)
        writer.writeheader()
        writer.writerows(class_rows)
    with methods_csv.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=method_fields)
        writer.writeheader()
        writer.writerows(method_rows)

    # resumo no terminal
    total_methods = len(method_rows)
    ccs = [r["complexidade"] for r in method_rows]
    print(f"Classes analisadas: {len(class_rows)}")
    print(f"Métodos/funções analisados: {total_methods}")
    print(f"Complexidade ciclomática média: {sum(ccs)/len(ccs):.2f} | máxima: {max(ccs)}")
    print(
        f"LCOM médio: {sum(r['lcom'] for r in class_rows)/len(class_rows):.2f} | "
        f"CBO médio: {sum(r['cbo'] for r in class_rows)/len(class_rows):.2f}"
    )
    print("\nTop 10 complexidade de método:")
    for r in sorted(method_rows, key=lambda x: -x["complexidade"])[:10]:
        print(f"  {r['complexidade']:>3} {r['rank']}  {r['arquivo']}::{r['classe']}.{r['metodo']} (L{r['linha']})")
    print("\nTop 10 LCOM:")
    for r in sorted(class_rows, key=lambda x: -x["lcom"])[:10]:
        print(f"  LCOM={r['lcom']:>3} LCOM4={r['lcom4']:>2} CBO={r['cbo']:>2}  {r['arquivo']}::{r['classe']}")
    print("\nTop 10 CBO:")
    for r in sorted(class_rows, key=lambda x: -x["cbo"])[:10]:
        print(f"  CBO={r['cbo']:>3} LCOM={r['lcom']:>3}  {r['arquivo']}::{r['classe']}")
    print(f"\nCSVs gerados em: {classes_csv} e {methods_csv}")


if __name__ == "__main__":
    main()
