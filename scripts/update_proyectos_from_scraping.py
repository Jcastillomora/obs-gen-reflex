"""
update_proyectos_from_scraping.py
----------------------------------
Actualiza proyectos.xlsx con los proyectos scrapeados desde extranet.ufro.cl

Uso standalone:
    python scripts/update_proyectos_from_scraping.py [--delay FLOAT] [--dry-run]

Uso desde el orquestador (sin volver a scrapear):
    from update_proyectos_from_scraping import update_proyectos
    df = update_proyectos(registros=registros)

Este script:
1. Scrapea extranet.ufro.cl (solo si no recibe registros ya scrapeados)
2. Parsea el campo 'fuente_anios' para extraer fuente, a_inicio, a_fin
3. Guarda/actualiza proyectos.xlsx (con backup en data/)

Nota: Este script se debe ejecutar ANTES de sync_proyectos_to_db.py
"""

import argparse
import json
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from sync_common import configurar_salida, scrape_academicas  # noqa: E402

# =========================================================
# CONFIGURACIÓN
# =========================================================

ROOT = Path(__file__).resolve().parent.parent
ACADEMICAS_FILE = ROOT / "academicas.xlsx"
PROYECTOS_OUTPUT = ROOT / "proyectos.xlsx"

COLUMNAS = ["rut_ir", "parametro_id", "nombre_completo", "fuente", "a_inicio", "a_fin",
            "titulo", "rol", "investigadores"]


# =========================================================
# FUNCIONES AUXILIARES
# =========================================================

def parse_fuente_anios(fuente_anios: str) -> tuple:
    """
    Parsea el campo 'fuente_anios' para extraer fuente, a_inicio, a_fin.

    Ejemplos:
    - "FONDECYT 2019-2022" → ("FONDECYT", 2019, 2022)
    - "DIUFRO 2020" → ("DIUFRO", 2020, 2020)
    - "FAPESP BRASIL 2020-2022" → ("FAPESP BRASIL", 2020, 2022)
    """
    if not fuente_anios or pd.isna(fuente_anios):
        return ("", "", "")

    texto = str(fuente_anios).strip()

    # Patrón: "FUENTE YYYY-YYYY" o "FUENTE YYYY" (años al final del string)
    match = re.search(r'(\d{4})(?:\s*-\s*(\d{4}))?$', texto)

    if match:
        a_inicio = match.group(1)
        a_fin = match.group(2) if match.group(2) else a_inicio
        fuente = texto[:match.start()].strip()
        return (fuente, a_inicio, a_fin)

    # No se encontraron años, todo es la fuente
    return (texto, "", "")


def extraer_proyectos(registros: list) -> pd.DataFrame:
    """Convierte los registros del scraper en un DataFrame de proyectos."""
    proyectos_list = []

    for cv in registros:
        try:
            proyectos_json = json.loads(cv.proyectos)
        except (TypeError, json.JSONDecodeError):
            proyectos_json = []

        for proyecto in proyectos_json:
            fuente, a_inicio, a_fin = parse_fuente_anios(proyecto.get('fuente_anios', ''))
            proyectos_list.append({
                'rut_ir': cv.rut_ir,
                'parametro_id': cv.parametro_id,
                'nombre_completo': cv.nombre_completo,
                'fuente': fuente,
                'a_inicio': a_inicio,
                'a_fin': a_fin,
                'titulo': proyecto.get('titulo', ''),
                'rol': proyecto.get('rol', ''),
                'investigadores': proyecto.get('investigadores', ''),
            })

    return pd.DataFrame(proyectos_list, columns=COLUMNAS)


def guardar_proyectos(df_proyectos: pd.DataFrame) -> None:
    """Guarda proyectos.xlsx, creando antes un backup en data/."""
    if PROYECTOS_OUTPUT.exists():
        timestamp = datetime.now().strftime("%Y%m%d_%H%M")
        # data/ es escribible en Docker, igual que en los otros scripts de sync
        backup_dir = ROOT / "data"
        backup_dir.mkdir(exist_ok=True)
        backup_path = backup_dir / f"proyectos_backup_{timestamp}.xlsx"
        shutil.copy2(PROYECTOS_OUTPUT, backup_path)
        print(f"   [OK] Backup creado: {backup_path.name}")

    df_proyectos.to_excel(PROYECTOS_OUTPUT, index=False)
    print(f"   [OK] proyectos.xlsx actualizado: {len(df_proyectos)} proyectos")


# =========================================================
# FUNCIÓN PRINCIPAL
# =========================================================

def update_proyectos(delay: float = 1.5, registros: Optional[list] = None,
                     dry_run: bool = False) -> pd.DataFrame:
    """
    Actualiza proyectos.xlsx a partir del scraping.

    Args:
        delay: Segundos entre requests (solo si hay que scrapear)
        registros: Resultado de scrape_academicas(). Si es None, se scrapea aquí.
        dry_run: Si True, no escribe proyectos.xlsx

    Returns:
        DataFrame con los proyectos scrapeados.

    Raises:
        Exception si falla la lectura, el scraping o la escritura.
    """
    print("=" * 70)
    print("ACTUALIZACION DE PROYECTOS DESDE SCRAPING")
    print("=" * 70)

    if registros is None:
        print(f"\n[1/3] Scrapeando extranet.ufro.cl (delay={delay}s)...")
        registros = scrape_academicas(ACADEMICAS_FILE, delay=delay)
        print(f"\n   [OK] Scraping completado: {len(registros)} registros")
    else:
        print(f"\n[1/3] Usando scraping ya realizado: {len(registros)} registros")

    print(f"\n[2/3] Extrayendo proyectos...")
    df_proyectos = extraer_proyectos(registros)
    print(f"   [OK] {len(df_proyectos)} proyectos extraidos")

    if len(df_proyectos) == 0:
        # Proteger proyectos.xlsx: un scraping vacío casi siempre es un error de red/sitio
        raise RuntimeError("El scraping no devolvió proyectos; no se sobrescribe proyectos.xlsx")

    if dry_run:
        print(f"\n[3/3] DRY RUN: proyectos.xlsx no se modifica")
    else:
        print(f"\n[3/3] Guardando proyectos.xlsx...")
        guardar_proyectos(df_proyectos)

    print(f"\n[OK] Actualizacion de proyectos completada")
    return df_proyectos


# =========================================================
# MAIN
# =========================================================

if __name__ == "__main__":
    configurar_salida()
    parser = argparse.ArgumentParser(description="Actualizar proyectos.xlsx desde scraping")
    parser.add_argument("--delay", type=float, default=1.5, help="Segundos entre requests (default: 1.5)")
    parser.add_argument("--dry-run", action="store_true", help="Simular sin guardar proyectos.xlsx")
    args = parser.parse_args()

    update_proyectos(delay=args.delay, dry_run=args.dry_run)
