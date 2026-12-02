"""
sync_publicaciones_to_db.py
----------------------------
Script semanal para scraping de publicaciones y actualización de Excel.

Funcionalidad:
1. Lee publicaciones existentes del Excel (evita duplicados)
2. Ejecuta scraper de extranet.ufro.cl
3. Agrega solo publicaciones nuevas al Excel (append)
4. Crea backup automático del Excel anterior
5. Genera reporte de publicaciones agregadas

Uso:
    python scripts/sync_publicaciones_to_db.py [--delay 1.5] [--dry-run]

Opciones:
    --delay     Segundos entre requests (default: 1.5)
    --dry-run   Simula la ejecución sin modificar el Excel

Variables de entorno:
    SCRAPER_DELAY   Override del delay (default: 1.5)

Nota: Las publicaciones se almacenan en Excel, no en base de datos SQLite.
      DataCache las carga en memoria al inicio de la aplicación.
"""

import sys
import os
import json
import argparse
import pandas as pd
import re
import shutil
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional, Set, Tuple

# Agregar raíz del proyecto al path para imports
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).parent))

# Imports del proyecto
from sync_common import configurar_salida, normalizar_rut_basico, scrape_academicas  # noqa: E402

# ── Rutas ──────────────────────────────────────────────────────────────────────
ACADEMICAS_FILE = ROOT / "academicas.xlsx"
OUTPUT_EXCEL = ROOT / "publicaciones_total.xlsx"
LAST_SYNC_FILE = ROOT / ".last_sync.json"  # Raíz del proyecto (no OCDE/)

DEFAULT_DELAY = float(os.environ.get("SCRAPER_DELAY", "1.5"))

# ── Helpers ────────────────────────────────────────────────────────────────────
normalizar_rut = normalizar_rut_basico  # quita puntos, K mayúscula, preserva ceros iniciales

def extraer_año_revista(revista: str) -> str:
    """Extrae año desde campo revista (formato: ..., 2023 ...)"""
    m = re.search(r",\s*(\d{4})\s", revista)
    return m.group(1) if m else ""

def limpiar_nombre_revista(revista: str) -> str:
    """Limpia nombre de revista (antes de Vol. o primera coma)"""
    return revista.split(",")[0].split("Vol.")[0].strip()

COLUMNAS_PUBLICACIONES = ["año", "titulo", "revista", "rut_ir", "autor", "indexacion"]


def cargar_publicaciones_existentes() -> Tuple[pd.DataFrame, Set[Tuple[str, str]]]:
    """
    Lee publicaciones_total.xlsx UNA vez.

    Returns:
        (DataFrame existente, set de claves (titulo_lower, rut_ir) para detectar duplicados)

    Raises:
        Exception si el archivo existe pero no se puede leer (no se asume vacío:
        eso haría que todas las publicaciones se agreguen duplicadas).
    """
    if not OUTPUT_EXCEL.exists():
        print("      [INFO] No existe Excel previo, todas las publicaciones serán nuevas")
        return pd.DataFrame(columns=COLUMNAS_PUBLICACIONES), set()

    df = pd.read_excel(OUTPUT_EXCEL, dtype=str).fillna("")
    claves = {
        (str(titulo).lower().strip(), normalizar_rut(rut))
        for titulo, rut in zip(df["titulo"], df["rut_ir"])
        if titulo and rut
    }
    return df, claves

def procesar_scraping_results(registros: list) -> List[Dict]:
    """Convierte resultados del scraper en lista de dicts para publicaciones"""
    filas = []
    for cv in registros:
        rut = normalizar_rut(str(getattr(cv, "rut_ir", "")))
        if not rut:
            continue

        pubs_raw = getattr(cv, "publicaciones", "[]")
        try:
            pubs = json.loads(pubs_raw) if isinstance(pubs_raw, str) else pubs_raw
        except json.JSONDecodeError:
            continue

        for pub in pubs:
            revista_raw = pub.get("revista", "")
            año = extraer_año_revista(revista_raw)
            revista_limpia = limpiar_nombre_revista(revista_raw)

            filas.append({
                "año": año or "Sin info",
                "titulo": pub.get("titulo", "Sin info").strip(),
                "revista": revista_limpia or "Sin info",
                "rut_ir": rut,
                "autor": pub.get("autores", "Sin info").strip(),
                "indexacion": pub.get("tipo", "Otra"),
            })

    return filas

def guardar_fecha_ultimo_sync(publicaciones_nuevas: int, dry_run: bool = False) -> None:
    """Guarda la fecha del último scraping exitoso en archivo JSON (uso standalone)."""
    if dry_run:
        return

    try:
        data = {
            "last_sync": datetime.now().isoformat(),
            "publicaciones_nuevas": publicaciones_nuevas,
        }
        with open(LAST_SYNC_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"      Fecha de último sync guardada: {data['last_sync']}")
    except Exception as e:
        print(f"      [WARNING] No se pudo guardar fecha de último sync: {e}")

def actualizar_excel(df_existente: pd.DataFrame, df_nuevas: pd.DataFrame, dry_run: bool = False) -> int:
    """
    Agrega las publicaciones nuevas al Excel (con backup previo). Retorna total final.

    Raises:
        Exception si no se puede escribir el Excel.
    """
    df_combinado = pd.concat([df_existente, df_nuevas], ignore_index=True)

    if dry_run:
        print(f"      [DRY-RUN] Se agregarían {len(df_nuevas)} publicaciones al Excel")
        print(f"      [DRY-RUN] Total final: {len(df_combinado)} publicaciones")
        return len(df_combinado)

    # Backup del anterior en data/ (escribible en Docker)
    if OUTPUT_EXCEL.exists():
        try:
            backup_dir = ROOT / "data"
            backup_dir.mkdir(exist_ok=True)
            backup = backup_dir / f"publicaciones_total_backup_{datetime.now():%Y%m%d_%H%M}.xlsx"
            shutil.copy2(OUTPUT_EXCEL, backup)
            print(f"      ✓ Backup creado: {backup.name}")
        except OSError as e:
            print(f"      ⚠ Backup omitido (error: {e})")

    df_combinado.to_excel(OUTPUT_EXCEL, index=False)
    print(f"      ✓ Excel actualizado: {len(df_combinado)} publicaciones totales ({len(df_nuevas)} nuevas agregadas)")
    return len(df_combinado)

# ── Main ───────────────────────────────────────────────────────────────────────
def main(delay: float = DEFAULT_DELAY, dry_run: bool = False,
         registros: Optional[list] = None, guardar_fecha: bool = True) -> int:
    """
    Sincroniza publicaciones_total.xlsx.

    Args:
        delay: Segundos entre requests (solo si hay que scrapear)
        dry_run: Si True, no modifica archivos
        registros: Resultado de scrape_academicas(). Si es None, se scrapea aquí.
        guardar_fecha: Si True, escribe .last_sync.json (el orquestador lo hace él mismo)

    Returns:
        Cantidad de publicaciones nuevas.
    """
    inicio = datetime.now()
    print("=" * 80)
    print(f"[{inicio:%Y-%m-%d %H:%M}] Sync de publicaciones iniciado")
    print("=" * 80)

    print("\n[1/4] Cargando publicaciones existentes del Excel...")
    df_existente, existentes = cargar_publicaciones_existentes()
    print(f"      {len(existentes)} publicaciones existentes")

    if registros is None:
        print(f"\n[2/4] Scrapeando extranet.ufro.cl (delay={delay}s)...")
        registros = scrape_academicas(ACADEMICAS_FILE, delay=delay)
        print(f"      {len(registros)} CVs procesados")
    else:
        print(f"\n[2/4] Usando scraping ya realizado: {len(registros)} CVs")

    print("\n[3/4] Procesando publicaciones y filtrando duplicados...")
    filas_scrapeadas = procesar_scraping_results(registros)
    nuevas = []
    for pub in filas_scrapeadas:
        key = (pub["titulo"].lower().strip(), normalizar_rut(pub["rut_ir"]))
        if key not in existentes:
            existentes.add(key)  # evita duplicados dentro del mismo scraping
            nuevas.append(pub)

    print(f"      {len(filas_scrapeadas)} publicaciones scrapeadas")
    print(f"      {len(nuevas)} publicaciones NUEVAS")
    print(f"      {len(filas_scrapeadas) - len(nuevas)} duplicados ignorados")

    if nuevas:
        print(f"\n[4/4] Actualizando Excel...")
        df_nuevas = pd.DataFrame(nuevas, columns=COLUMNAS_PUBLICACIONES)
        actualizar_excel(df_existente, df_nuevas, dry_run=dry_run)
    else:
        print("\n[4/4] No hay publicaciones nuevas para insertar")

    if guardar_fecha:
        guardar_fecha_ultimo_sync(publicaciones_nuevas=len(nuevas), dry_run=dry_run)

    fin = datetime.now()
    print("\n" + "=" * 80)
    print(f"[{fin:%Y-%m-%d %H:%M}] Sync de publicaciones completado en {(fin - inicio).seconds}s")
    print("=" * 80)
    return len(nuevas)


if __name__ == "__main__":
    configurar_salida()
    parser = argparse.ArgumentParser(description="Sync semanal de publicaciones")
    parser.add_argument("--delay", type=float, default=DEFAULT_DELAY, help="Delay entre requests (seg)")
    parser.add_argument("--dry-run", action="store_true", help="Simula sin modificar el Excel")
    args = parser.parse_args()

    main(delay=args.delay, dry_run=args.dry_run)
