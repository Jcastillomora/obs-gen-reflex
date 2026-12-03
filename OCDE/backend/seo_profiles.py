"""SEO de los perfiles de investigadoras (/investigadora/<id>).

El perfil es una ruta dinámica: el frontend estático solo tiene un HTML "cascarón"
vacío y los datos llegan por websocket. Buscadores y redes sociales no ven nada.

Este módulo agrega rutas al backend (vía `api_transformer` de rx.App):

- GET /investigadora/{id}       -> el mismo cascarón de la app, con <title>,
                                   description, Open Graph, canonical, JSON-LD
                                   (ProfilePage/Person) y un resumen en HTML del
                                   perfil. La app React se hidrata encima igual.
- GET /sitemap-investigadoras.xml -> sitemap con todos los perfiles.

En producción, Caddy envía esas rutas al backend (ver Caddyfile).
Nunca se exponen RUT ni email.
"""

from __future__ import annotations

import html
import json
import logging
from functools import lru_cache
from pathlib import Path

import pandas as pd
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import HTMLResponse, Response
from starlette.routing import Route

from ..seo import OG_IMAGE, SITE_NAME, SITE_URL
from .data_cache import DataCache
from .disciplinas import separar

logger = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parents[2]
SHELL_CANDIDATES = [
    ROOT / ".web" / "build" / "client" / "__spa-fallback.html",
    ROOT / ".web" / "build" / "client" / "404.html",
]
MAX_ITEMS = 50  # títulos de proyectos/publicaciones listados en el resumen
MINUSCULAS = {"de", "del", "la", "las", "los", "y", "e", "en", "el", "a", "para", "por", "con"}


# ---------------------------------------------------------------------------
# Textos (compartidos con State para que el título del navegador coincida)
# ---------------------------------------------------------------------------

def capitalizar(texto: str | None) -> str:
    """'MEDICINA BASICA' -> 'Medicina Basica'; respeta conectores ('de', 'y'...)."""
    def mayuscula_inicial(p: str) -> str:
        # Primera letra, saltando signos iniciales: "(artes," -> "(Artes,"
        for j, ch in enumerate(p):
            if ch.isalpha():
                return p[:j] + ch.upper() + p[j + 1:]
        return p

    palabras = str(texto or "").strip().lower().split()
    return " ".join(
        p if (i > 0 and p in MINUSCULAS) else mayuscula_inicial(p)
        for i, p in enumerate(palabras)
    )


def areas(row: dict) -> str:
    """'CIENCIAS QUÍMICAS; MEDICINA BÁSICA' -> 'Ciencias Químicas; Medicina Básica'."""
    vistos = []
    for parte in separar(row.get("ocde_2")):
        p = capitalizar(parte)
        if p and p.lower() != "nan" and p not in vistos:
            vistos.append(p)
    return "; ".join(vistos)


def nombre_completo(row: dict) -> str:
    partes = [row.get("nombre"), row.get("apellido1"), row.get("apellido2")]
    return capitalizar(" ".join(str(p) for p in partes if p and str(p) != "nan"))


def _limpio(valor) -> str:
    if valor is None or (isinstance(valor, float) and pd.isna(valor)):
        return ""
    s = str(valor).strip()
    return "" if s.lower() in {"nan", "none", "sin info", "sin informacion", "sin información"} else s


def oracion(texto: str) -> str:
    """'ESTUDIO DE LOS EFECTOS' -> 'Estudio de los efectos' (títulos largos en mayúsculas)."""
    t = _limpio(texto)
    if t and t.upper() == t:
        t = t.lower()
    return t[:1].upper() + t[1:]


ROLES = {"IR": "Investigadora responsable", "CO-I": "Coinvestigadora"}


def rol_legible(rol) -> str:
    r = _limpio(rol)
    return ROLES.get(r.upper(), capitalizar(r))


def orcid_valido(row: dict) -> str:
    o = _limpio(row.get("orcid"))
    return o if o.startswith("https://orcid.org/") and len(o) > len("https://orcid.org/") else ""


def _plural(n: int, singular: str, plural: str) -> str:
    return f"{n} {singular if n == 1 else plural}"


def titulo_perfil(row: dict) -> str:
    return f"{nombre_completo(row)} - Investigadora UFRO | {SITE_NAME}"


def descripcion_perfil(row: dict) -> str:
    rut = str(row.get("rut_ir", ""))
    n_proy = DataCache.get_proyectos_count(rut)
    n_pub = DataCache.get_publicaciones_count(rut)
    n_lib = DataCache.get_libros_count(rut)
    area = areas(row)
    unidad = capitalizar(_limpio(row.get("unidad_contrato")))
    donde = " en " + area if area else ""
    if unidad:
        donde += f" ({unidad})"
    return (
        f"{nombre_completo(row)}, investigadora de la Universidad de La Frontera{donde}: "
        f"{_plural(n_proy, 'proyecto', 'proyectos')} de investigación, "
        f"{_plural(n_pub, 'publicación', 'publicaciones')} y {_plural(n_lib, 'libro', 'libros')}."
    )


# ---------------------------------------------------------------------------
# HTML inyectado
# ---------------------------------------------------------------------------

def _records(df: pd.DataFrame) -> list[dict]:
    return [] if df is None or df.empty else df.to_dict("records")


def _ordenar_por_año(rows: list[dict], *claves: str) -> list[dict]:
    def año(r):
        for k in claves:
            v = _limpio(r.get(k))
            if v[:4].isdigit():
                return int(v[:4])
        return 0
    return sorted(rows, key=año, reverse=True)


def _json_ld(row: dict, url: str) -> str:
    person = {
        "@type": "Person",
        "name": nombre_completo(row),
        "url": url,
        "jobTitle": capitalizar(_limpio(row.get("grado_mayor"))) or "Investigadora",
        "affiliation": {
            "@type": "CollegeOrUniversity",
            "name": "Universidad de La Frontera",
            "url": "https://www.ufro.cl",
        },
        "worksFor": {"@type": "CollegeOrUniversity", "name": "Universidad de La Frontera"},
    }
    if area := areas(row):
        person["knowsAbout"] = area
    if orcid := orcid_valido(row):
        person["sameAs"] = [orcid]
    data = {
        "@context": "https://schema.org",
        "@type": "ProfilePage",
        "url": url,
        "name": titulo_perfil(row),
        "isPartOf": {"@type": "WebSite", "name": SITE_NAME, "url": SITE_URL + "/"},
        "mainEntity": person,
    }
    # "</" dentro de un <script> cerraría la etiqueta antes de tiempo.
    return json.dumps(data, ensure_ascii=False).replace("</", "<\\/")


def _head_tags(row: dict, url: str) -> str:
    e = html.escape
    titulo, desc = titulo_perfil(row), descripcion_perfil(row)
    metas = [
        f"<title data-seo-ssr>{e(titulo)}</title>",
        f'<meta name="description" content="{e(desc)}" data-seo-ssr/>',
        '<meta name="robots" content="index, follow"/>',
        f'<link rel="canonical" href="{e(url)}"/>',
        '<meta property="og:type" content="profile"/>',
        f'<meta property="og:site_name" content="{e(SITE_NAME)}"/>',
        '<meta property="og:locale" content="es_CL"/>',
        f'<meta property="og:url" content="{e(url)}"/>',
        f'<meta property="og:title" content="{e(titulo)}"/>',
        f'<meta property="og:description" content="{e(desc)}"/>',
        f'<meta property="og:image" content="{e(OG_IMAGE)}"/>',
        '<meta property="og:image:width" content="1200"/>',
        '<meta property="og:image:height" content="630"/>',
        f'<meta property="profile:first_name" content="{e(capitalizar(row.get("nombre")))}"/>',
        f'<meta property="profile:last_name" content="{e(capitalizar(" ".join(filter(None, [row.get("apellido1"), row.get("apellido2")]))))}"/>',
        '<meta name="twitter:card" content="summary_large_image"/>',
        f'<meta name="twitter:title" content="{e(titulo)}"/>',
        f'<meta name="twitter:description" content="{e(desc)}"/>',
        f'<meta name="twitter:image" content="{e(OG_IMAGE)}"/>',
        f'<script type="application/ld+json">{_json_ld(row, url)}</script>',
    ]
    return "".join(metas)


def _resumen_html(row: dict) -> str:
    """Resumen del perfil con los mismos datos que muestra la app.

    Queda visualmente oculto (patrón 'sr-only') porque la app React dibuja el perfil
    completo encima; sirve a buscadores y lectores sin JavaScript.
    """
    e = html.escape
    rut = str(row.get("rut_ir", ""))
    proyectos = _ordenar_por_año(_records(DataCache.get_proyectos_by_rut(rut)), "año", "a_inicio")
    pubs = _ordenar_por_año(_records(DataCache.get_publicaciones_by_rut(rut)), "año")
    libros = _ordenar_por_año(_records(DataCache.get_libros_by_rut(rut)), "año")

    partes = [
        f"<h1>{e(nombre_completo(row))}</h1>",
        f"<p>{e(descripcion_perfil(row))}</p>",
    ]
    datos = [
        ("Grado", capitalizar(_limpio(row.get("grado_mayor")))),
        ("Disciplina OCDE", areas(row)),
        ("Unidad", capitalizar(_limpio(row.get("unidad_contrato")))),
    ]
    partes.append("<ul>" + "".join(f"<li>{k}: {e(v)}</li>" for k, v in datos if v))
    if orcid := orcid_valido(row):
        partes.append(f'<li>ORCID: <a href="{e(orcid)}">{e(orcid)}</a></li>')
    partes.append("</ul>")

    def lista(titulo: str, rows: list[dict], fmt) -> None:
        if not rows:
            return
        rows = [r for r in rows if _limpio(r.get("titulo"))]
        if not rows:
            return
        items = "".join(f"<li>{fmt(r)}</li>" for r in rows[:MAX_ITEMS])
        extra = f"<p>Y {len(rows) - MAX_ITEMS} más.</p>" if len(rows) > MAX_ITEMS else ""
        partes.append(f"<h2>{titulo} ({len(rows)})</h2><ul>{items}</ul>{extra}")

    def detalle(*vals) -> str:
        v = [e(capitalizar(x) if i == 0 else x) for i, x in enumerate(vals) if x]
        return f" ({', '.join(v)})" if v else ""

    lista("Proyectos de investigación", proyectos, lambda r: e(oracion(r.get("titulo")))
          + detalle(_limpio(r.get("tipo_proyecto")) or _limpio(r.get("fuente")), _limpio(r.get("año")) or _limpio(r.get("a_inicio")), rol_legible(r.get("rol"))))
    lista("Publicaciones", pubs, lambda r: e(oracion(r.get("titulo")))
          + detalle(capitalizar(_limpio(r.get("revista"))), _limpio(r.get("año")), _limpio(r.get("indexacion"))))
    lista("Libros y capítulos", libros, lambda r: e(oracion(r.get("titulo")))
          + detalle(_limpio(r.get("editorial")), _limpio(r.get("año"))))
    partes.append(f'<p><a href="{SITE_URL}/investigadoras">Ver todas las investigadoras UFRO</a></p>')

    estilo = ("position:absolute;width:1px;height:1px;padding:0;margin:-1px;"
              "overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0")
    return f'<div id="seo-perfil" style="{estilo}">{"".join(partes)}</div>'


# Al hidratar, React agrega su propio <title>/<meta description> (reactivos al perfil).
# Quitamos los inyectados para que no queden duplicados ni desactualizados al navegar
# a otro perfil sin recargar. Sin JavaScript (bots de redes sociales) quedan los inyectados.
LIMPIEZA_JS = """<script>(function(){var h=document.head;function limpiar(){
var t=h.querySelectorAll('title'),d=h.querySelectorAll('meta[name="description"]');
if(t.length>1)h.querySelectorAll('title[data-seo-ssr]').forEach(function(e){e.remove()});
if(d.length>1)h.querySelectorAll('meta[data-seo-ssr]').forEach(function(e){e.remove()});
if(!h.querySelector('[data-seo-ssr]'))o.disconnect()}
var o=new MutationObserver(limpiar);o.observe(h,{childList:true})})();</script>"""


@lru_cache(maxsize=1)
def _shell() -> str:
    for path in SHELL_CANDIDATES:
        if path.exists():
            return path.read_text(encoding="utf-8")
    logger.warning("seo_profiles: no se encontró el HTML base del frontend; se usa uno mínimo.")
    return '<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"/></head><body></body></html>'


def render_perfil(investigador_id: int) -> tuple[int, str]:
    shell = _shell()
    row = DataCache.get_investigador_by_id(investigador_id)
    if row is None:
        # 404 real para que Google no indexe ids inexistentes; la app igual se carga.
        return 404, shell.replace("</head>", '<meta name="robots" content="noindex"/></head>', 1)
    url = f"{SITE_URL}/investigadora/{investigador_id}"
    page = shell.replace("</head>", _head_tags(row, url) + "</head>", 1)
    page = page.replace("</body>", _resumen_html(row) + LIMPIEZA_JS + "</body>", 1)
    return 200, page


def sitemap_perfiles() -> str:
    if not DataCache.is_initialized():
        DataCache.initialize()
    urls = "".join(
        f"<url><loc>{SITE_URL}/investigadora/{int(r['id'])}</loc><changefreq>weekly</changefreq></url>"
        for r in sorted(DataCache.investigadores_list, key=lambda r: int(r["id"]))
    )
    return ('<?xml version="1.0" encoding="UTF-8"?>'
            f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')


# ---------------------------------------------------------------------------
# Rutas (Starlette) montadas delante del backend de Reflex
# ---------------------------------------------------------------------------

async def _perfil_endpoint(request: Request) -> Response:
    try:
        investigador_id = int(request.path_params["id"])
    except (ValueError, KeyError):
        return HTMLResponse(_shell(), status_code=404)
    await DataCache.ensure_initialized()
    status, body = render_perfil(investigador_id)
    return HTMLResponse(body, status_code=status, headers={"Cache-Control": "public, max-age=3600"})


async def _sitemap_endpoint(request: Request) -> Response:
    await DataCache.ensure_initialized()
    return Response(sitemap_perfiles(), media_type="application/xml",
                    headers={"Cache-Control": "public, max-age=3600"})


seo_api = Starlette(routes=[
    Route("/investigadora/{id}", _perfil_endpoint, methods=["GET", "HEAD"]),
    Route("/sitemap-investigadoras.xml", _sitemap_endpoint, methods=["GET", "HEAD"]),
])
