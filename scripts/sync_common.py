"""
sync_common.py
--------------
Utilidades compartidas por los scripts de sincronización semanal.

- configurar_salida(): stdout/stderr en UTF-8 y sin buffer de bloque, para que
  el progreso se vea en vivo también cuando la salida se redirige a un log (cron).
- split_nombre(): criterio ÚNICO para separar nombre/apellidos antes de buscar
  en extranet.ufro.cl.
- scrape_academicas(): ejecuta UNA pasada de scraping para todas las académicas.
  Cada registro trae proyectos y publicaciones, así que el resultado sirve para
  ambas sincronizaciones.
"""

import sys
import tempfile
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from scraper_publicaciones import scrape  # noqa: E402


def configurar_salida() -> None:
    """Fuerza UTF-8 y line buffering en stdout/stderr."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
        except (AttributeError, ValueError):
            pass


def normalizar_rut_basico(rut) -> str:
    """Quita espacios y puntos, K en mayúscula. Preserva ceros iniciales."""
    return str(rut).strip().upper().replace(".", "")


def split_nombre(nombre_completo: str) -> dict:
    """
    Separa un nombre completo en nombre / apellido1 / apellido2.

    Asume que los dos últimos términos son los apellidos:
    - "Ana Pérez Soto"        → nombre="Ana",        apellido1="Pérez"
    - "María José Pérez Soto" → nombre="María José", apellido1="Pérez"
    """
    partes = str(nombre_completo).strip().split()
    if len(partes) >= 4:
        return {"nombre": " ".join(partes[:-2]), "apellido1": partes[-2], "apellido2": partes[-1]}
    if len(partes) == 3:
        return {"nombre": partes[0], "apellido1": partes[1], "apellido2": partes[2]}
    if len(partes) == 2:
        return {"nombre": partes[0], "apellido1": partes[1], "apellido2": ""}
    return {"nombre": str(nombre_completo).strip(), "apellido1": "", "apellido2": ""}


def scrape_academicas(academicas_path: Path, delay: float = 1.5) -> list:
    """
    Scrapea extranet.ufro.cl para todas las académicas de academicas.xlsx.

    Returns:
        Lista de CVInvestigador (cada uno con .proyectos y .publicaciones como JSON).
    """
    if not academicas_path.exists():
        raise FileNotFoundError(f"No se encontró {academicas_path}")

    df = pd.read_excel(academicas_path, dtype=str).fillna("")
    if "name" not in df.columns or "rut_ir" not in df.columns:
        raise ValueError("academicas.xlsx debe tener columnas 'name' y 'rut_ir'")

    partes = df["name"].apply(lambda x: pd.Series(split_nombre(x)))
    df[["nombre", "apellido1", "apellido2"]] = partes
    df["rut_ir"] = df["rut_ir"].apply(normalizar_rut_basico)

    # CSV temporal en el directorio temporal del sistema
    # (en Docker, /app no es escribible por el usuario 'reflex')
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".csv", prefix="academicas_", delete=False, encoding="utf-8-sig", newline=""
    ) as tmp:
        df[["rut_ir", "nombre", "apellido1", "apellido2"]].to_csv(tmp, index=False)
        csv_path = Path(tmp.name)

    try:
        return scrape(str(csv_path), delay=delay)
    finally:
        csv_path.unlink(missing_ok=True)
