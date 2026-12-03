"""Metadatos SEO compartidos (title, description, Open Graph, Twitter, canonical).

Uso en una página:

    @rx.page(route="/x", **seo_page("/x", "Título", "Descripción ..."))
"""

import json

import reflex as rx

SITE_URL = "https://observatoriogeneroyciencia.ufro.cl"
SITE_NAME = "Observatorio de Género y Ciencia UFRO"
OG_IMAGE = f"{SITE_URL}/og_image.jpg"

DEFAULT_DESCRIPTION = (
    "Observatorio de Género y Ciencia de la Universidad de La Frontera: "
    "investigadoras, proyectos, publicaciones e indicadores de género en la "
    "investigación científica en Chile."
)

KEYWORDS = (
    "observatorio de género, mujeres en ciencia, investigadoras, UFRO, "
    "Universidad de La Frontera, indicadores de género, brecha de género, "
    "investigación científica, Temuco, Chile, OCDE"
)


def organization_jsonld() -> rx.Component:
    """JSON-LD (schema.org) del observatorio y el sitio: habilita datos enriquecidos en Google."""
    data = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "ResearchOrganization",
                "@id": f"{SITE_URL}/#organizacion",
                "name": SITE_NAME,
                "alternateName": "Observatorio de Género y Ciencia",
                "url": f"{SITE_URL}/",
                "logo": f"{SITE_URL}/logo_ufro.png",
                "image": OG_IMAGE,
                "description": DEFAULT_DESCRIPTION,
                "address": {
                    "@type": "PostalAddress",
                    "addressLocality": "Temuco",
                    "addressRegion": "La Araucanía",
                    "addressCountry": "CL",
                },
                "parentOrganization": {
                    "@type": "CollegeOrUniversity",
                    "name": "Universidad de La Frontera",
                    "url": "https://www.ufro.cl",
                },
                "sameAs": [
                    "https://www.instagram.com/generoenciencia.ufro/",
                    "https://www.linkedin.com/in/generoencienciaufro/",
                ],
            },
            {
                "@type": "WebSite",
                "@id": f"{SITE_URL}/#sitio",
                "url": f"{SITE_URL}/",
                "name": SITE_NAME,
                "inLanguage": "es-CL",
                "publisher": {"@id": f"{SITE_URL}/#organizacion"},
            },
        ],
    }
    return rx.el.script(
        type="application/ld+json",
        # Sin escapar: React escaparía las comillas si fuera texto hijo.
        custom_attrs={
            "dangerouslySetInnerHTML": {"__html": json.dumps(data, ensure_ascii=False).replace("</", "<\\/")}
        },
    )


def seo_page(path: str | None, title: str, description: str = DEFAULT_DESCRIPTION) -> dict:
    """Devuelve los kwargs de `rx.page` (title, description, image, meta) para una ruta.

    `path=None` en rutas dinámicas (ej. /investigadora/[id]): omite og:url y canonical,
    para no declarar todas las fichas como duplicados de una misma URL.
    """
    full_title = f"{title} | {SITE_NAME}"
    page = {
        "title": full_title,
        "description": description,
        "image": OG_IMAGE,  # Reflex lo emite como <meta property="og:image">
        "meta": [
            {"name": "keywords", "content": KEYWORDS},
            {"name": "robots", "content": "index, follow"},
            {"name": "author", "content": "Universidad de La Frontera"},
            {"name": "theme-color", "content": "#1a1a1a"},
            # Open Graph (Facebook, LinkedIn, WhatsApp)
            {"property": "og:type", "content": "website"},
            {"property": "og:site_name", "content": SITE_NAME},
            {"property": "og:locale", "content": "es_CL"},
            {"property": "og:title", "content": full_title},
            {"property": "og:description", "content": description},
            {"property": "og:image:width", "content": "1200"},
            {"property": "og:image:height", "content": "630"},
            {"property": "og:image:alt", "content": SITE_NAME},
            # Twitter / X
            {"name": "twitter:card", "content": "summary_large_image"},
            {"name": "twitter:title", "content": full_title},
            {"name": "twitter:description", "content": description},
            {"name": "twitter:image", "content": OG_IMAGE},
        ],
    }
    if path == "/":
        page["meta"].append(organization_jsonld())
    if path is not None:
        url = f"{SITE_URL}{path}"
        page["meta"] += [
            {"property": "og:url", "content": url},
            # URL canónica (React 19 la eleva al <head>)
            rx.el.link(rel="canonical", href=url),
        ]
    return page
