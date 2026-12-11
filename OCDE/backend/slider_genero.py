"""
Banners del carrusel de la portada, tomados del slider de generoenciencia.ufro.cl
(MetaSlider, div id="metaslider-id-2725").

Se descargan en el backend y se guardan en memoria por CACHE_TTL segundos: un banner
nuevo en generoenciencia aparece solo, sin tocar el código. Si el sitio no responde,
se siguen mostrando los últimos banners obtenidos.
"""
import logging
import threading
import time

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

SLIDER_URL = "https://generoenciencia.ufro.cl/"
SLIDER_ID = "metaslider-id-2725"
CACHE_TTL = 3600       # segundos entre descargas
RETRY_AFTER = 300      # si falla, reintentar a los 5 min (no en cada visita)
TIMEOUT = 10

_lock = threading.Lock()
_slides: list[dict[str, str]] = []
_next_fetch = 0.0


def _url_segura(url: str) -> str:
    """Solo http(s): el HTML es de un sitio externo (evita javascript:, data:, etc.)."""
    url = (url or "").strip()
    return url if url.startswith(("https://", "http://")) else ""


def parse_slides(html: str) -> list[dict[str, str]]:
    """Extrae [{src, link}] de cada <li> del slider, en el orden del sitio."""
    slider = BeautifulSoup(html, "html.parser").find(id=SLIDER_ID)
    if slider is None:
        return []

    slides, vistos = [], set()
    for li in slider.select("ul.slides > li"):
        # WP Rocket deja un SVG vacío en src y la imagen real en data-lazy-src
        # (y repite la imagen dentro de <noscript>).
        src = ""
        for img in li.find_all("img"):
            src = _url_segura(img.get("data-lazy-src")) or _url_segura(img.get("src"))
            if src:
                break
        if not src or src in vistos:
            continue
        vistos.add(src)
        a = li.find("a")
        slides.append({"src": src, "link": _url_segura(a.get("href")) if a else ""})
    return slides


def get_slides() -> list[dict[str, str]]:
    """Banners vigentes (bloqueante: llamar con asyncio.to_thread)."""
    global _slides, _next_fetch
    with _lock:
        if time.monotonic() < _next_fetch:
            return list(_slides)
        try:
            resp = requests.get(
                SLIDER_URL, timeout=TIMEOUT,
                headers={"User-Agent": "Mozilla/5.0"},
            )
            resp.raise_for_status()
            nuevos = parse_slides(resp.text)
            if nuevos:
                _slides = nuevos
                _next_fetch = time.monotonic() + CACHE_TTL
            else:
                logger.warning("[Slider] %s no tiene banners en #%s", SLIDER_URL, SLIDER_ID)
                _next_fetch = time.monotonic() + RETRY_AFTER
        except Exception as e:
            logger.warning("[Slider] No se pudo leer %s: %s", SLIDER_URL, e)
            _next_fetch = time.monotonic() + RETRY_AFTER
        return list(_slides)
