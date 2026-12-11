"""
Noticias de la portada, tomadas de https://generoenciencia.ufro.cl/category/noticias/
(páginas 1 a NOTICIAS_PAGINAS).

Igual que slider_genero.py: se descargan en el backend y quedan en memoria por
CACHE_TTL segundos; si el sitio no responde se siguen mostrando las últimas obtenidas.
"""
import logging
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import requests
from bs4 import BeautifulSoup

from .slider_genero import _url_segura

logger = logging.getLogger(__name__)

NOTICIAS_URL = "https://generoenciencia.ufro.cl/category/noticias/"
NOTICIAS_PAGINAS = 6
CACHE_TTL = 3600
RETRY_AFTER = 300
TIMEOUT = 15

_MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
_FECHA_EN_URL = re.compile(r"/(\d{4})/(\d{2})/(\d{2})/")
_ELIPSIS_FINAL = re.compile(r"\s*\[(?:…|\.\.\.)\]\s*$")

_lock = threading.Lock()
_noticias: list[dict[str, str]] = []
_next_fetch = 0.0


def url_pagina(n: int) -> str:
    return NOTICIAS_URL if n == 1 else f"{NOTICIAS_URL}page/{n}/"


def parse_noticias(html: str) -> list[dict[str, str]]:
    """[{titulo, link, imagen, resumen, fecha, fecha_texto}] de un listado de WordPress."""
    noticias = []
    for art in BeautifulSoup(html, "html.parser").select("article.post"):
        a = art.select_one(".entry-title a")
        link = _url_segura(a.get("href")) if a else ""
        if not link:
            continue
        # WP Rocket: SVG vacío en src y la imagen real en data-lazy-src
        imagen = ""
        for img in art.find_all("img"):
            imagen = _url_segura(img.get("data-lazy-src")) or _url_segura(img.get("src"))
            if imagen:
                break
        p = art.find("p")
        resumen = _ELIPSIS_FINAL.sub("…", p.get_text(" ", strip=True)) if p else ""
        m = _FECHA_EN_URL.search(link)
        fecha = fecha_texto = ""
        if m:
            y, mes, d = m.groups()
            fecha = f"{y}-{mes}-{d}"
            fecha_texto = f"{int(d)} {_MESES[int(mes) - 1]} {y}"
        noticias.append({
            "titulo": a.get_text(" ", strip=True),
            "link": link,
            "imagen": imagen,
            "resumen": resumen,
            "fecha": fecha,
            "fecha_texto": fecha_texto,
        })
    return noticias


def _descargar(n: int) -> list[dict[str, str]]:
    resp = requests.get(url_pagina(n), timeout=TIMEOUT, headers={"User-Agent": "Mozilla/5.0"})
    resp.raise_for_status()
    return parse_noticias(resp.text)


def get_noticias() -> list[dict[str, str]]:
    """Noticias vigentes, de la más reciente a la más antigua (bloqueante: usar asyncio.to_thread)."""
    global _noticias, _next_fetch
    with _lock:
        if time.monotonic() < _next_fetch:
            return list(_noticias)
        with ThreadPoolExecutor(max_workers=3) as pool:
            futuros = [pool.submit(_descargar, n) for n in range(1, NOTICIAS_PAGINAS + 1)]
        nuevas, fallos = [], 0
        for n, fut in enumerate(futuros, start=1):
            try:
                nuevas.extend(fut.result())
            except Exception as e:
                fallos += 1
                logger.warning("[Noticias] No se pudo leer %s: %s", url_pagina(n), e)

        vistas, unicas = set(), []
        for noticia in nuevas:
            if noticia["link"] not in vistas:
                vistas.add(noticia["link"])
                unicas.append(noticia)
        unicas.sort(key=lambda x: x["fecha"], reverse=True)

        # Con páginas caídas, no reemplazar una lista completa por una parcial.
        if unicas and (not fallos or not _noticias):
            _noticias = unicas
        _next_fetch = time.monotonic() + (RETRY_AFTER if fallos or not unicas else CACHE_TTL)
        return list(_noticias)
