"""LCOM, CBO e complexidade ciclomática de src/marshmallow.

Uso (na raiz do repositório): python scripts/metricas_projeto.py
Requer: radon
"""

import ast
import csv
import itertools
import pathlib

from radon.complexity import cc_visit
from radon.visitors import Class

ROOT = pathlib.Path(__file__).resolve().parent.parent
src = ROOT / "marshmallow" / "src" / "marshmallow"
out = ROOT / "analise"
out.mkdir(parents=True, exist_ok=True)
FUNC = (ast.FunctionDef, ast.AsyncFunctionDef)


def modname(path):
    parts = list(path.relative_to(src).with_suffix("").parts)
    return ".".join(p for p in parts if p != "__init__")


trees = {modname(p): ast.parse(p.read_text()) for p in sorted(src.rglob("*.py"))}
def find_classes(node, prefix=""):
    """Classes de um módulo, incluindo as aninhadas (ex.: URL.RegexMemoizer)."""
    for n in node.body:
        if isinstance(n, ast.ClassDef):
            yield prefix + n.name, n
            yield from find_classes(n, f"{prefix}{n.name}.")


classes, module_of = {}, {}
for m, t in trees.items():
    for qualname, node in find_classes(t):
        classes[f"{m}.{qualname}"] = node
        module_of[f"{m}.{qualname}"] = m


def walk_own(node):
    """Como ast.walk, sem entrar em classes aninhadas."""
    yield node
    for child in ast.iter_child_nodes(node):
        if not isinstance(child, ast.ClassDef):
            yield from walk_own(child)


def names_of(module):
    """Nome local -> classe ou módulo do projeto (segue imports e apelidos)."""
    env = {}
    for n in ast.walk(trees[module]):
        if isinstance(n, ast.ImportFrom) and (n.module or "").startswith("marshmallow"):
            base = n.module.removeprefix("marshmallow").lstrip(".")
            for a in n.names:
                full = f"{base}.{a.name}".lstrip(".")
                env[a.asname or a.name] = full
    for n in trees[module].body:
        if isinstance(n, ast.ClassDef):
            env[n.name] = f"{module}.{n.name}"
    for n in trees[module].body:
        if isinstance(n, ast.Assign) and isinstance(n.value, ast.Name):
            for t in n.targets:
                if isinstance(t, ast.Name) and n.value.id in env:
                    env[t.id] = env[n.value.id]
    return env


def references(node, env):
    found = set()
    for n in walk_own(node):
        ref = None
        if isinstance(n, ast.Name):
            ref = env.get(n.id)
        elif isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name):
            if n.value.id in env:
                ref = f"{env[n.value.id]}.{n.attr}"
        # anotações escritas como string, ex.: "Schema"
        annotations = []
        if isinstance(n, ast.arg | ast.AnnAssign):
            annotations.append(n.annotation)
        if isinstance(n, FUNC):
            annotations.append(n.returns)
        for ann in filter(None, annotations):
            for c in ast.walk(ann):
                if isinstance(c, ast.Constant) and isinstance(c.value, str):
                    try:
                        found |= references(ast.parse(c.value, mode="eval"), env)
                    except SyntaxError:
                        pass
        if ref in classes:
            found.add(ref)
    return found


efferent = {}
for name, node in classes.items():
    env = names_of(module_of[name])
    refs = references(node, env)
    # o nome curto de uma classe aninhada só vale no corpo da classe que a contém
    nested = {n.name: f"{name}.{n.name}" for n in node.body if isinstance(n, ast.ClassDef)}
    for statement in node.body:
        if nested and not isinstance(statement, (*FUNC, ast.ClassDef)):
            refs |= references(statement, env | nested)
    efferent[name] = refs - {name}


def arquivo(module):
    base = src / pathlib.Path(*module.split("."))
    path = base.with_suffix(".py") if module else src / "__init__.py"
    return path.relative_to(src.parent.parent).as_posix()


def decorators(f):
    return {ast.unparse(d).split("(")[0].split(".")[-1] for d in f.decorator_list}


def cohesion(cls):
    """LCOM1 (Chidamber e Kemerer) e LCOM4 (Hitz e Montazeri)."""
    methods = {
        f.name: f
        for f in cls.body
        if isinstance(f, FUNC)
        and f.name != "__init__"
        and not decorators(f) & {"staticmethod", "classmethod", "overload"}
    }
    attrs, calls = {}, {}
    for name, f in methods.items():
        used = {
            n.attr
            for n in ast.walk(f)
            if isinstance(n, ast.Attribute)
            and isinstance(n.value, ast.Name)
            and n.value.id == "self"
        }
        calls[name] = used & methods.keys()
        attrs[name] = used - methods.keys()
    if len(methods) < 2:
        return len(methods), "", ""
    pairs = list(itertools.combinations(methods, 2))
    q = sum(bool(attrs[a] & attrs[b]) for a, b in pairs)
    lcom1 = max(len(pairs) - 2 * q, 0)
    parent = {m: m for m in methods}

    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x

    for a, b in pairs:
        if attrs[a] & attrs[b] or b in calls[a] or a in calls[b]:
            parent[find(a)] = find(b)
    return len(methods), lcom1, len({find(m) for m in methods})


rows = []
for name, node in classes.items():
    ce = efferent[name]
    ca = {other for other, refs in efferent.items() if name in refs}
    n, lcom1, lcom4 = cohesion(node)
    module = module_of[name]
    classe = name.removeprefix(f"{module}.")
    rows.append([arquivo(module), classe, n, lcom1, lcom4, len(ce), len(ca), len(ce | ca)])

cc_rows = []
for path in sorted(src.rglob("*.py")):
    blocks = list(cc_visit(path.read_text()))
    while blocks:
        block = blocks.pop(0)
        if isinstance(block, Class):
            # os métodos já vêm na lista; os de classes aninhadas, não
            for inner in block.inner_classes:
                for method in inner.methods:
                    blocks.append(method._replace(classname=f"{block.name}.{inner.name}"))
                blocks.append(inner._replace(methods=[]))
            continue
        owner = getattr(block, "classname", None) or ""
        cc_rows.append(
            [arquivo(modname(path)), owner, block.name, block.lineno, block.complexity]
        )
cc_rows.sort(key=lambda r: (-r[4], r[0], r[3]))


def save(file, header, data):
    with open(out / file, "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        w.writerows(data)


save("metricas-classes.csv",
     ["arquivo", "classe", "metodos_lcom", "lcom1", "lcom4", "ce", "ca", "cbo"], rows)
save("metricas-complexidade.csv",
     ["arquivo", "classe", "funcao", "linha", "cc"], cc_rows)
