"""Card de presentación del perfil /investigadora/[id].

Una sola card adaptable (antes había una con `rx.desktop_only` y otra con `rx.mobile_only`, que se
renderizaban ambas y se habían desalineado: el móvil contaba proyectos desde otro Excel).
Fondo y degradado: assets/perfil_card.css.
"""

import reflex as rx

from ..backend.backend import State
from ..backend.data_items import disciplinas_dict

_INV = State.current_investigator


# Color de cada área OCDE nivel 1 sobre la card oscura. Sigue los nombres de color Radix de
# `data_items.disciplinas_dict` (el filtro de áreas de /investigadoras), en tono claro para fondo negro.
_HEX_RADIX = {
    "green": "#34d399", "blue": "#38bdf8", "red": "#f87171",
    "purple": "#c084fc", "orange": "#fb923c", "gold": "#fcd34d",
}
_COLOR_AREA = rx.Var.create(
    {area: _HEX_RADIX.get(color, "#9ca3af") for area, color in disciplinas_dict.items()} | {"": "#9ca3af"}
)


def _disciplina(item: rx.Var[dict]) -> rx.Component:
    """Pill de disciplina OCDE nivel 2, con el color de su área nivel 1 (estilo: .disciplina-pill)."""
    return rx.el.span(
        rx.el.span(class_name="disciplina-punto", aria_hidden="true"),
        item["nombre"].to(str),
        title=item["area"].to(str),
        class_name="disciplina-pill",
        style={"--area": _COLOR_AREA[item["area"].to(str)]},
    )


def _area_leyenda(area: rx.Var[str]) -> rx.Component:
    return rx.el.span(
        rx.el.span(class_name="disciplina-punto", aria_hidden="true"),
        area,
        class_name="inline-flex items-center gap-1.5 text-white/60 text-xs",
        style={"--area": _COLOR_AREA[area]},
    )


# Ícono "file-text" adaptado de AnimateIcons / Lucide (https://animateicons.in)
# Author: Avijit Dey (@avijit07x). License: MIT. Source: https://github.com/Avijit07x/animateicons
# Versión sin motion/React: la animación (líneas que se escriben al pasar el mouse) está en
# assets/perfil_card.css (.icono-file-text).
def _icono_publicaciones() -> rx.Component:
    linea = lambda d: rx.el.svg.path(d=d, path_length=1, class_name="icono-file-text-linea")
    return rx.el.svg(
        rx.el.svg.path(
            d="M6 22a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h8a2.4 2.4 0 0 1 1.704.706l3.588 3.588A2.4 2.4 0 0 1 20 8v12a2 2 0 0 1-2 2z"
        ),
        rx.el.svg.path(d="M14 2v5a1 1 0 0 0 1 1h5"),
        linea("M10 9H8"),
        linea("M16 13H8"),
        linea("M16 17H8"),
        view_box="0 0 24 24",
        fill="none",
        stroke="currentColor",
        stroke_width=2,
        stroke_linecap="round",
        stroke_linejoin="round",
        aria_hidden="true",
        class_name="icono-file-text w-7 h-7 md:w-8 md:h-8 text-orange-400 flex-none",
    )


# Ícono "chart-gantt" adaptado de AnimateIcons / Lucide (https://animateicons.in)
# Author: Avijit Dey (@avijit07x). License: MIT. Source: https://github.com/Avijit07x/animateicons
# Versión sin motion/React: la animación (eje que se dibuja y luego las barras) está en
# assets/perfil_card.css (.icono-gantt).
def _icono_proyectos() -> rx.Component:
    return rx.el.svg(
        rx.el.svg.path(d="M3 3v16a2 2 0 0 0 2 2h16", path_length=1, class_name="icono-gantt-eje"),
        rx.el.svg.path(d="M10 6h8", path_length=1, class_name="icono-gantt-barra"),
        rx.el.svg.path(d="M8 11h7", path_length=1, class_name="icono-gantt-barra"),
        rx.el.svg.path(d="M12 16h6", path_length=1, class_name="icono-gantt-barra"),
        view_box="0 0 24 24",
        fill="none",
        stroke="currentColor",
        stroke_width=2,
        stroke_linecap="round",
        stroke_linejoin="round",
        aria_hidden="true",
        class_name="icono-gantt w-7 h-7 md:w-8 md:h-8 text-orange-400 flex-none",
    )


# Ícono "book-open-text" adaptado de AnimateIcons / Lucide (https://animateicons.in)
# Author: Avijit Dey (@avijit07x). License: MIT. Source: https://github.com/Avijit07x/animateicons
# Versión sin motion/React: la animación (el libro se balancea, el trazo se completa y las líneas de
# texto saltan) está en assets/perfil_card.css (.icono-libro).
def _icono_libros() -> rx.Component:
    trazo = lambda d, n: rx.el.svg.path(d=d, path_length=1, class_name=f"icono-libro-trazo icono-libro-trazo-{n}")
    linea = lambda d, n: rx.el.svg.path(d=d, class_name=f"icono-libro-linea icono-libro-linea-{n}")
    return rx.el.svg(
        trazo("M12 7v14", 0),
        linea("M16 12h2", 0),
        linea("M16 8h2", 1),
        trazo(
            "M3 18a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h5a4 4 0 0 1 4 4 4 4 0 0 1 4-4h5a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1h-6a3 3 0 0 0-3 3 3 3 0 0 0-3-3z",
            1,
        ),
        linea("M6 12h2", 2),
        linea("M6 8h2", 3),
        view_box="0 0 24 24",
        fill="none",
        stroke="currentColor",
        stroke_width=2,
        stroke_linecap="round",
        stroke_linejoin="round",
        aria_hidden="true",
        class_name="icono-libro w-7 h-7 md:w-8 md:h-8 text-orange-400 flex-none",
    )


def _indicador(icono: rx.Component, etiqueta: str, valor: rx.Var) -> rx.Component:
    return rx.el.div(
        icono,
        rx.el.span(etiqueta, class_name="text-white/80 text-xs md:text-sm md:flex-1"),
        rx.el.span(valor, class_name="text-white text-xl md:text-2xl font-semibold leading-none"),
        class_name=(
            "perfil-indicador flex flex-col md:flex-row items-center gap-1 md:gap-3 rounded-lg bg-white/10 "
            "border border-white/10 px-2 py-3 md:px-4 md:py-3 text-center md:text-left"
        ),
    )


def _acciones() -> rx.Component:
    return rx.el.div(
        rx.cond(
            _INV.orcid,
            rx.link(
                rx.image(src="/orcid_icon.png", alt="", class_name="w-5 h-5"),
                "ORCID",
                href=_INV.orcid.to(str),
                is_external=True,
                title="Perfil ORCID: identificador único y permanente de la investigadora",
                underline="none",
                class_name=(
                    "inline-flex items-center gap-2 rounded-full bg-white text-gray-900 text-sm font-medium "
                    "px-3 py-1.5 hover:bg-gray-100 transition-colors"
                ),
            ),
        ),
        rx.cond(
            _INV.email,
            rx.link(
                rx.icon("mail", size=16, class_name="flex-none"),
                rx.el.span(_INV.email, class_name="truncate"),
                href=f"mailto:{_INV.email}",
                title="Enviar correo",
                underline="none",
                class_name=(
                    "inline-flex items-center gap-2 min-w-0 max-w-full rounded-full text-white text-sm "
                    "font-medium px-3 py-1.5 bg-gradient-to-r from-cyan-500 to-blue-500 "
                    "hover:bg-gradient-to-bl transition-colors"
                ),
            ),
        ),
        class_name="flex flex-wrap items-center justify-center md:justify-start gap-3",
    )


def tarjeta_perfil() -> rx.Component:
    return rx.el.section(
        rx.avatar(
            fallback=State.get_initials,
            size=rx.breakpoints(initial="7", md="9"),
            variant="solid",
            radius="full",
            color_scheme="iris",
            class_name="text-white flex-none shadow-lg",
        ),
        rx.el.div(
            rx.heading(
                State.current_investigator_fullname,
                as_="h1",
                class_name="text-2xl md:text-3xl font-bold text-white break-words",
            ),
            rx.text(
                _INV.grado_mayor,
                class_name="text-white/85 text-base md:text-lg font-light break-words",
            ),
            _acciones(),
            rx.el.div(
                rx.text(
                    "Disciplinas OCDE nivel 2",
                    class_name="text-white/70 text-xs uppercase tracking-widest",
                ),
                rx.cond(
                    State.disciplinas_perfil,
                    rx.el.div(
                        rx.el.div(
                            rx.foreach(State.disciplinas_perfil, _disciplina),
                            class_name="flex flex-wrap justify-center md:justify-start gap-2",
                        ),
                        # Leyenda: deja ver el área también en móvil, donde no hay hover.
                        rx.el.div(
                            rx.foreach(State.areas_perfil, _area_leyenda),
                            class_name="flex flex-wrap justify-center md:justify-start gap-x-4 gap-y-1",
                        ),
                        class_name="flex flex-col gap-2",
                    ),
                    rx.text("Sin disciplinas registradas", class_name="text-white/50 text-sm"),
                ),
                class_name="flex flex-col gap-2 pt-1",
            ),
            class_name="flex flex-col gap-3 flex-1 min-w-0 w-full text-center md:text-left",
        ),
        rx.el.div(
            _indicador(_icono_proyectos(), "Proyectos", State.total_items),
            _indicador(_icono_publicaciones(), "Publicaciones", State.total_items_pub),
            _indicador(_icono_libros(), "Libros", State.total_items_libros),
            class_name="grid grid-cols-3 md:grid-cols-1 gap-2 md:gap-3 w-full md:w-auto md:min-w-[230px] flex-none",
        ),
        class_name=(
            "perfil-card w-full flex flex-col md:flex-row items-center gap-5 md:gap-8 "
            "rounded-[10px] p-5 md:p-8 shadow-lg"
        ),
    )
