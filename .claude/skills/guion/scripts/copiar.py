"""Copia la skill de guion a otro repo y deja constancia de qué versión es, o revisa si una copia quedó vieja.

    python .claude/skills/guion/scripts/copiar.py ../AI-News-Daily            # copia a ../AI-News-Daily/.claude/skills/guion
    python .claude/skills/guion/scripts/copiar.py ../AI-News-Daily --revisar  # sólo dice si la copia difiere

La fuente de verdad es harness-video (`.claude/skills/guion/`). Cada copia lleva `ORIGEN.md` con el commit y la
huella de cada archivo; no se edita en el otro repo: se cambia aquí y se vuelve a copiar. Sin red ni dependencias.
"""
from __future__ import annotations

import argparse
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
NO_COPIAR = {"__pycache__", "ORIGEN.md"}


def archivos(raiz: Path) -> dict:
    return {str(p.relative_to(raiz)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(raiz.rglob("*")) if p.is_file() and not (set(p.relative_to(raiz).parts) & NO_COPIAR)}


def commit() -> str:
    try:
        return subprocess.run(["git", "-C", str(SKILL), "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "desconocido"


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("repo", type=Path, help="raíz del repo destino")
    p.add_argument("--revisar", action="store_true", help="no copia; sale con 1 si la copia difiere")
    a = p.parse_args(argv)
    destino = a.repo / ".claude" / "skills" / "guion"
    fuente = archivos(SKILL)
    if a.revisar:
        actual = archivos(destino) if destino.exists() else {}
        distintos = sorted(k for k in set(fuente) | set(actual) if fuente.get(k) != actual.get(k))
        print("la copia está al día" if not distintos else "difieren: " + ", ".join(distintos))
        return 1 if distintos else 0
    if destino.exists():
        shutil.rmtree(destino)
    shutil.copytree(SKILL, destino, ignore=shutil.ignore_patterns(*NO_COPIAR))
    lineas = ["# Copia de la skill de guion", "",
              "Copiada de jcval94/harness-video, `.claude/skills/guion/`, commit " + commit() + ".",
              "No la edites aquí: cámbiala en harness-video y vuelve a copiarla con `scripts/copiar.py`.", "",
              "| Archivo | sha256 |", "|---|---|"] + [f"| `{k}` | `{v}` |" for k, v in fuente.items()]
    (destino / "ORIGEN.md").write_text("\n".join(lineas) + "\n", encoding="utf-8")
    print(f"copiada a {destino} ({len(fuente)} archivos)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
