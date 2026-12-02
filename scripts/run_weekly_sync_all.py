"""
run_weekly_sync_all.py
----------------------
Orquestador de sincronización semanal completa (proyectos + publicaciones)

Hace UNA sola pasada de scraping por extranet.ufro.cl (cada ficha trae proyectos
y publicaciones) y reutiliza el resultado en memoria para:
1. Scraping de todas las académicas
2. Actualizar proyectos.xlsx
3. Sincronizar proyectos nuevos a proyectos_total.xlsx
4. Sincronizar publicaciones nuevas a publicaciones_total.xlsx

La salida se muestra en vivo (también al redirigirla a un log desde cron).

Uso:
    python scripts/run_weekly_sync_all.py [--delay FLOAT] [--dry-run]

    --dry-run hace el scraping real (para probar el flujo completo) pero no
    modifica ningún archivo.

Automatización:
    - Windows: Programador de Tareas, viernes 2:00 AM
    - Linux/Docker: Cron job, viernes 2:00 AM
"""

import argparse
import json
import sys
import time
import traceback
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sync_common import configurar_salida, scrape_academicas  # noqa: E402
from update_proyectos_from_scraping import update_proyectos  # noqa: E402
from sync_proyectos_to_db import sync_proyectos  # noqa: E402
from sync_publicaciones_to_db import main as sync_publicaciones  # noqa: E402

# =========================================================
# CONFIGURACIÓN
# =========================================================

ROOT = Path(__file__).resolve().parent.parent
ACADEMICAS_FILE = ROOT / "academicas.xlsx"
LAST_SYNC_FILE = ROOT / ".last_sync.json"
TOTAL_PASOS = 4


# =========================================================
# FUNCIONES AUXILIARES
# =========================================================

def guardar_fecha_ultimo_sync(proyectos_nuevos: int = 0, publicaciones_nuevas: int = 0):
    """Guarda la fecha y estadísticas de la última sincronización completa."""
    try:
        sync_data = {
            "last_sync": datetime.now().isoformat(),
            "proyectos_nuevos": proyectos_nuevos,
            "publicaciones_nuevas": publicaciones_nuevas,
        }
        with open(LAST_SYNC_FILE, "w", encoding="utf-8") as f:
            json.dump(sync_data, f, indent=2, ensure_ascii=False)
        print(f"   [OK] Fecha de sincronizacion guardada en .last_sync.json")
    except Exception as e:
        print(f"   [WARN] No se pudo guardar .last_sync.json: {e}")


def _duracion(segundos: float) -> str:
    m, s = divmod(int(segundos), 60)
    return f"{m}m{s:02d}s"


def ejecutar_paso(numero: int, titulo: str, fn):
    """
    Ejecuta un paso mostrando encabezado, hora y duración.

    Returns:
        (ok, resultado)
    """
    print("\n" + "=" * 70)
    print(f"[PASO {numero}/{TOTAL_PASOS}] {titulo}  ({datetime.now():%H:%M:%S})")
    print("=" * 70)
    t0 = time.monotonic()
    try:
        resultado = fn()
        print(f"\n[OK] Paso {numero} completado en {_duracion(time.monotonic() - t0)}")
        return True, resultado
    except Exception:
        print(f"\n[ERROR] Paso {numero} fallo tras {_duracion(time.monotonic() - t0)}:")
        traceback.print_exc(file=sys.stdout)
        return False, None


# =========================================================
# FUNCIÓN PRINCIPAL
# =========================================================

def run_weekly_sync(delay: float = 1.5, dry_run: bool = False) -> bool:
    """
    Ejecuta sincronización semanal completa.

    Args:
        delay: Segundos entre requests en scraping
        dry_run: Si True, scrapea pero no modifica archivos

    Returns:
        True si todos los pasos terminaron bien.
    """
    configurar_salida()  # UTF-8 + salida en vivo, también si se importa como módulo
    t_inicio = time.monotonic()

    print("=" * 70)
    print("SINCRONIZACION SEMANAL COMPLETA")
    print("=" * 70)
    print(f"Fecha: {datetime.now():%Y-%m-%d %H:%M:%S}")
    print(f"Delay: {delay}s")
    print(f"Modo: {'DRY RUN (scrapea, pero no modifica archivos)' if dry_run else 'REAL (modificara archivos)'}")
    print("=" * 70)

    resultados = {}

    # 1. Scraping único (proyectos + publicaciones en la misma pasada)
    ok, registros = ejecutar_paso(
        1, "SCRAPING DE EXTRANET.UFRO.CL (proyectos + publicaciones)",
        lambda: scrape_academicas(ACADEMICAS_FILE, delay=delay),
    )
    resultados["scraping"] = ok

    if ok:
        print(f"   {len(registros)} registros obtenidos")

        # 2. proyectos.xlsx
        ok, df_proyectos = ejecutar_paso(
            2, "ACTUALIZAR PROYECTOS.XLSX",
            lambda: update_proyectos(registros=registros, dry_run=dry_run),
        )
        resultados["proyectos.xlsx"] = ok

        # 3. proyectos_total.xlsx (solo si el paso 2 produjo datos válidos)
        if ok:
            ok, proyectos_nuevos = ejecutar_paso(
                3, "SINCRONIZAR PROYECTOS A PROYECTOS_TOTAL.XLSX",
                lambda: sync_proyectos(dry_run=dry_run, df_scraping=df_proyectos),
            )
        else:
            print(f"\n[SKIP] Paso 3 omitido: el paso 2 fallo")
            ok, proyectos_nuevos = False, None
        resultados["proyectos_total.xlsx"] = ok

        # 4. publicaciones_total.xlsx (independiente de los pasos 2 y 3)
        ok, publicaciones_nuevas = ejecutar_paso(
            4, "SINCRONIZAR PUBLICACIONES A PUBLICACIONES_TOTAL.XLSX",
            lambda: sync_publicaciones(delay=delay, dry_run=dry_run,
                                       registros=registros, guardar_fecha=False),
        )
        resultados["publicaciones_total.xlsx"] = ok
    else:
        print(f"\n[SKIP] Pasos 2-4 omitidos: sin scraping no hay datos que sincronizar")
        proyectos_nuevos = publicaciones_nuevas = None
        for paso in ("proyectos.xlsx", "proyectos_total.xlsx", "publicaciones_total.xlsx"):
            resultados[paso] = False

    # =========================================================
    # RESUMEN FINAL
    # =========================================================

    exitosos = sum(resultados.values())
    fallidos = TOTAL_PASOS - exitosos

    print("\n" + "=" * 70)
    print("RESUMEN DE SINCRONIZACION")
    print("=" * 70)
    for paso, ok in resultados.items():
        print(f"  {'[OK]   ' if ok else '[ERROR]'} {paso}")
    print(f"\n  Exitosos: {exitosos}/{TOTAL_PASOS}")
    print(f"  Fallidos: {fallidos}/{TOTAL_PASOS}")
    if proyectos_nuevos is not None:
        print(f"  Proyectos nuevos: {proyectos_nuevos}")
    if publicaciones_nuevas is not None:
        print(f"  Publicaciones nuevas: {publicaciones_nuevas}")
    print(f"  Duracion total: {_duracion(time.monotonic() - t_inicio)}")

    if fallidos == 0:
        print("\n[OK] Sincronizacion semanal completada exitosamente!")
        if not dry_run:
            guardar_fecha_ultimo_sync(
                proyectos_nuevos=proyectos_nuevos or 0,
                publicaciones_nuevas=publicaciones_nuevas or 0,
            )
            print("\n[IMPORTANTE] Reiniciar la aplicacion para que DataCache recargue:")
            print("  docker compose restart app   (o 'reflex run' en local)")
    else:
        print(f"\n[WARN] Sincronizacion completada con {fallidos} error(es)")
        print("  Revisar los logs arriba para mas detalles")

    print("=" * 70)
    return fallidos == 0


# =========================================================
# MAIN
# =========================================================

if __name__ == "__main__":
    configurar_salida()
    parser = argparse.ArgumentParser(description="Sincronizacion semanal completa (proyectos + publicaciones)")
    parser.add_argument("--delay", type=float, default=1.5, help="Segundos entre requests (default: 1.5)")
    parser.add_argument("--dry-run", action="store_true", help="Scrapear sin modificar archivos")
    args = parser.parse_args()

    success = run_weekly_sync(delay=args.delay, dry_run=args.dry_run)

    # Exit code para cron/scheduler
    sys.exit(0 if success else 1)
