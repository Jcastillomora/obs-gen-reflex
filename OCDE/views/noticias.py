"""
Secciones de noticias y concursos de la portada
(State.load_noticias → backend/noticias_genero.py, State.load_concursos → backend/concursos_genero.py).

Tarjeta adaptada de "Reading Morph Card" (React + spring en JS). Versión sin React:
el cambio de cara está en assets/noticias.css. En reposo es la imagen oscura a sangre
con el título encima; con hover o foco se vuelve clara: la imagen se encoge a un marco,
aparecen el texto y el botón. En pantallas táctiles (sin hover) se muestra clara.
"""
import reflex as rx

from ..backend.backend import State


def _dato(valor, etiqueta: str, clase_valor="noticia-dato-valor") -> rx.Component:
    """Dato al pie de la tarjeta (fecha de la noticia, estado del concurso)."""
    return rx.el.div(
        rx.el.span(valor, class_name=clase_valor),
        rx.el.span(etiqueta, class_name="noticia-dato-label"),
        class_name="noticia-dato",
    )


def morph_card(item: dict, texto, dato: rx.Component, boton: str, clase_texto: str = "") -> rx.Component:
    """Tarjeta común. item: {titulo, link, imagen}; texto: lo que aparece en la cara abierta."""
    return rx.el.a(
        rx.el.div(
            rx.el.img(src=item["imagen"], alt="", loading="lazy", decoding="async", class_name="noticia-img"),
            rx.el.div(class_name="noticia-scrim"),
            class_name="noticia-frame",
        ),
        # Cara en reposo (oscura)
        rx.el.div(
            rx.el.div(
                rx.el.h3(item["titulo"], class_name="noticia-titulo"),
                rx.el.span(boton, class_name="noticia-pill"),
                class_name="noticia-head",
            ),
            dato,
            class_name="noticia-reposo",
            aria_hidden="true",
        ),
        # Cara abierta (clara)
        rx.el.div(
            rx.el.h3(item["titulo"], class_name="noticia-titulo"),
            rx.el.p(texto, class_name=f"noticia-resumen {clase_texto}".strip()),
            rx.el.div(
                dato,
                rx.el.span(boton, rx.icon("arrow-up-right", size=15), class_name="noticia-boton"),
                class_name="noticia-pie",
            ),
            class_name="noticia-abierta",
            aria_hidden="true",
        ),
        href=item["link"],
        target="_blank",
        rel="noopener noreferrer",
        aria_label=item["titulo"],
        class_name="noticia-card",
    )


def noticia_card(noticia: dict) -> rx.Component:
    return morph_card(noticia, noticia["resumen"], _dato(noticia["fecha_texto"], "Publicada"), "Leer noticia")


def concurso_card(concurso: dict) -> rx.Component:
    estado = _dato(
        concurso["estado"],
        "Estado",
        rx.cond(
            concurso["estado"].lower().contains("abiert"),
            "noticia-dato-valor noticia-estado-abierto",
            "noticia-dato-valor",
        ),
    )
    return morph_card(concurso, concurso["fechas"], estado, "Ver concurso", clase_texto="noticia-fechas")


def _esqueleto() -> rx.Component:
    return rx.el.div(class_name="h-[440px] rounded-[22px] bg-slate-300 animate-pulse")


def _seccion(titulo: str, items, cargados, mostrados, hay_mas, mostrar_mas, tarjeta, texto_boton: str) -> rx.Component:
    """Se oculta si no se pudo obtener ningún elemento."""
    grilla = "w-full grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6"
    return rx.cond(
        cargados & (items.length() == 0),
        rx.fragment(),
        rx.box(
            rx.el.section(
                rx.heading(titulo, size="8", class_name="text-indigo-900 mb-8"),
                rx.cond(
                    cargados,
                    rx.el.div(rx.foreach(mostrados, tarjeta), class_name=grilla),
                    rx.el.div(_esqueleto(), _esqueleto(), _esqueleto(), class_name=grilla),
                ),
                rx.cond(
                    hay_mas,
                    rx.el.div(
                        rx.button(
                            texto_boton,
                            on_click=mostrar_mas,
                            size="3",
                            variant="outline",
                            color_scheme="indigo",
                            class_name="cursor-pointer",
                        ),
                        class_name="w-full flex justify-center mt-10",
                    ),
                ),
                aria_label=titulo,
                class_name="w-full max-w-6xl mx-auto px-4 md:px-10 pb-20",
            ),
            class_name="w-full bg-slate-200",
        ),
    )


def seccion_noticias() -> rx.Component:
    return _seccion(
        "Noticias", State.noticias, State.noticias_cargadas, State.noticias_mostradas,
        State.hay_mas_noticias, State.mostrar_mas_noticias, noticia_card, "Ver más noticias",
    )


def seccion_concursos() -> rx.Component:
    return _seccion(
        "Concursos", State.concursos, State.concursos_cargados, State.concursos_mostrados,
        State.hay_mas_concursos, State.mostrar_mas_concursos, concurso_card, "Ver más concursos",
    )
