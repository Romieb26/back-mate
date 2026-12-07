"""Regenera docs/RETOS.md con el catálogo de retos de app/grading/.

    python scripts/export_retos.py
"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DATABASE_URL", "sqlite://")
os.environ.setdefault("JWT_SECRET", "solo-para-exportar-los-retos-" + "x" * 16)

from app import grading  # noqa: E402

NAMES = {"logica": "Lógica proposicional", "conjuntos": "Teoría de conjuntos", "relaciones": "Relaciones",
         "funciones": "Funciones", "grafos": "Grafos", "arboles": "Árboles", "conteo": "Conteo",
         "recurrencias": "Recurrencias", "booleana": "Álgebra booleana"}

lines = ["# Catálogo de retos", "",
         "Generado desde `app/grading/` con `python scripts/export_retos.py`. El servidor asigna un reto",
         "a cada intento y lo rota con cada intento nuevo: `(attempt_number − 1 + activity_id) mod n`.", ""]
for lab, g in grading.GRADERS.items():
    lines += [f"## {NAMES[lab.value]} (`{lab.value}`)", "", "| Clave | Reto |", "| --- | --- |"]
    lines += [f"| `{t.key}` | {t.text} |" for t in g.tasks]
    lines.append("")
out = ROOT / "docs" / "RETOS.md"
out.write_text("\n".join(lines), encoding="utf-8")
print(f"Escrito {out.relative_to(ROOT)} ({sum(len(g.tasks) for g in grading.GRADERS.values())} retos)")
