"""
Concursos de la portada, tomados de https://generoenciencia.ufro.cl/concursos/

La página es de Elementor (no un listado de posts): cada concurso es un bloque con
imagen, estado ("Cerrado"/"Abierto"), título, un párrafo de fechas y un enlace
"Ver más". Misma lógica que noticias_genero.py: caché en memoria por CACHE_TTL segundos
y, si el sitio no responde, se siguen mostrando los últimos obtenidos.
"""
import logging
import threading
import time

import requests
from bs4 import BeautifulSoup

from .slider_genero import _url_segura

logger = logging.getLogger(__name__)

CONCURSOS_URL = "https://generoenciencia.ufro.cl/concursos/"
CACHE_TTL = 3600
RETRY_AFTER = 300
TIMEOUT = 15

_lock = threading.Lock()
_concursos: list[dict[str, str]] = []
_next_fetch = 0.0


def _es_ver_mas(a) -> bool:
    return "ver m" in a.get_text(" ", strip=True).lower()


def _bloque(enlace):
    """Sube desde el enlace "Ver más" hasta el bloque más grande que contiene solo ese enlace."""
    nodo = enlace
    while nodo.parent is not None and sum(_es_ver_mas(a) for a in nodo.parent.select("a[href]")) == 1:
        nodo = nodo.parent
    return nodo


def _lineas(widget) -> list[str]:
    for br in widget.find_all("br"):
        br.replace_with("\n")
    texto = widget.get_text().replace("\xa0", " ")
    return [" ".join(linea.split()) for linea in texto.split("\n") if linea.strip()]


def parse_concursos(html: str) -> list[dict[str, str]]:
    """[{titulo, link, imagen, estado, fechas}] en el orden de la página.

    fechas: una línea por dato ("Inicio: 27 de marzo, 2026\\nCierre: ...").
    """
    soup = BeautifulSoup(html, "html.parser")
    contenido = soup.select_one('[data-elementor-type="wp-page"]') or soup.body
    if contenido is None:
        return []

    concursos = []
    for enlace in [a for a in contenido.select("a[href]") if _es_ver_mas(a)]:
        link = _url_segura(enlace.get("href"))
        bloque = _bloque(enlace)
        textos = bloque.select(".elementor-widget-text-editor")
        if not link or not textos:
            continue
        imagen = ""
        for img in bloque.find_all("img"):
            imagen = _url_segura(img.get("data-lazy-src")) or _url_segura(img.get("src"))
            if imagen:
                break
        estado = bloque.select_one(".elementor-button-text")
        fechas = [linea for widget in textos[1:] for linea in _lineas(widget)]
        concursos.append({
            "titulo": textos[0].get_text(" ", strip=True),
            "link": link,
            "imagen": imagen,
            "estado": estado.get_text(" ", strip=True) if estado else "",
            "fechas": "\n".join(fechas),
        })
    return concursos


def get_concursos() -> list[dict[str, str]]:
    """Concursos vigentes (bloqueante: usar asyncio.to_thread)."""
    global _concursos, _next_fetch
    with _lock:
        if time.monotonic() < _next_fetch:
            return list(_concursos)
        try:
            resp = requests.get(CONCURSOS_URL, timeout=TIMEOUT, headers={"User-Agent": "Mozilla/5.0"})
            resp.raise_for_status()
            nuevos = parse_concursos(resp.text)
            if nuevos:
                _concursos = nuevos
                _next_fetch = time.monotonic() + CACHE_TTL
            else:
                logger.warning("[Concursos] %s no tiene concursos reconocibles", CONCURSOS_URL)
                _next_fetch = time.monotonic() + RETRY_AFTER
        except Exception as e:
            logger.warning("[Concursos] No se pudo leer %s: %s", CONCURSOS_URL, e)
            _next_fetch = time.monotonic() + RETRY_AFTER
        return list(_concursos)
