from __future__ import annotations

import hashlib
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = ROOT / "marshmallow"
OUT = ROOT / "analise" / "ambiente.txt"


def run(cmd: list[str], cwd: Path | None = None) -> str:
    result = subprocess.run(
        cmd, cwd=cwd, capture_output=True, text=True, check=False
    )
    return result.stdout.strip() if result.returncode == 0 else ""


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    digest.update(path.read_bytes())
    return digest.hexdigest()


def main() -> None:
    lines: list[str] = []
    lines.append("Ambiente de execução — Raio-X do Projeto Marshmallow")
    lines.append(
        f"Gerado em (UTC): {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')}"
    )
    lines.append("")
    lines.append("[Interpretador]")
    lines.append(f"Python: {sys.version}")
    lines.append(f"Executável: {sys.executable}")
    lines.append(f"Implementação: {platform.python_implementation()}")
    lines.append(f"Plataforma: {platform.platform()}")
    lines.append("")
    lines.append("[Código analisado]")
    lines.append(f"Diretório: {REPO}")
    lines.append(f"Commit: {run(['git', 'rev-parse', 'HEAD'], REPO)}")
    lines.append(f"Tag: {run(['git', 'describe', '--tags', '--always'], REPO)}")
    lines.append(
        f"Alterações pendentes: {run(['git', 'status', '--short'], REPO) or '(vazio)'}"
    )
    lines.append("")
    lines.append("[Pacotes instalados]")
    frozen = run([sys.executable, "-m", "pip", "freeze"])
    lines.extend(frozen.splitlines())
    lines.append("")
    lines.append("[SHA-256 dos arquivos analisados]")
    files = sorted((REPO / "src" / "marshmallow").rglob("*.py")) + sorted(
        (REPO / "tests").glob("*.py")
    )
    for path in files:
        lines.append(f"{sha256(path)}  {path.relative_to(REPO)}")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Arquivo gerado em: {OUT}")


if __name__ == "__main__":
    main()
