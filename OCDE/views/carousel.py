"""
Carrusel de la portada con los banners de generoenciencia.ufro.cl
(State.load_slider → backend/slider_genero.py).
"""
import reflex as rx

from ..backend.backend import CAROUSEL_SLEEP_SECONDS, State

# Los banners del slider miden 1920x600 (16:5): el contenedor reserva ese alto
# antes de que lleguen las imágenes y no recorta los textos del banner.
_PROPORCION = "aspect-[16/5]"


def carousel_item(slide: dict, index: int) -> rx.Component:
    activo = State.current_index == index
    return rx.link(
        rx.image(
            src=slide["src"],
            alt=f"Noticia de Género en Ciencia UFRO {index + 1}",
            loading=rx.cond(index == 0, "eager", "lazy"),
            class_name="w-full h-full object-cover",
        ),
        href=slide["link"],
        is_external=True,
        tab_index=rx.cond(activo, 0, -1),
        aria_hidden=rx.cond(activo, "false", "true"),
        class_name=rx.cond(
            activo,
            "absolute inset-0 transition-opacity duration-700 opacity-100 z-10",
            "absolute inset-0 transition-opacity duration-700 opacity-0 pointer-events-none",
        ),
    )


def carousel_control_button(is_prev: bool) -> rx.Component:
    return rx.el.button(
        rx.icon(tag="chevron-left" if is_prev else "chevron-right", size=22, class_name="text-white"),
        type="button",
        aria_label="Banner anterior" if is_prev else "Banner siguiente",
        on_click=State.prev_image if is_prev else State.next_image,
        class_name=(
            f"absolute top-1/2 -translate-y-1/2 {'left-2 md:left-4' if is_prev else 'right-2 md:right-4'} z-20 "
            # Ocultas bajo 640px: el banner mide ~115px de alto y la flecha tapa su texto
            "hidden sm:flex items-center justify-center w-8 h-8 md:w-10 md:h-10 rounded-full "
            "bg-black/30 hover:bg-black/50 transition-colors cursor-pointer"
        ),
    )


def carousel_dot(slide: dict, index: int) -> rx.Component:
    return rx.el.button(
        type="button",
        aria_label=f"Ir al banner {index + 1}",
        on_click=State.go_to_image(index),
        class_name=rx.cond(
            State.current_index == index,
            "w-3 h-1 sm:w-6 sm:h-2 rounded-full bg-white transition-all cursor-pointer",
            "w-1 h-1 sm:w-2 sm:h-2 rounded-full bg-white/60 hover:bg-white transition-all cursor-pointer",
        ),
    )


def carousel() -> rx.Component:
    """Se oculta si generoenciencia no entregó banners; mientras carga, reserva el espacio."""
    return rx.cond(
        State.image_urls.length() > 0,
        rx.box(
            rx.foreach(State.image_urls, carousel_item),
            carousel_control_button(is_prev=True),
            carousel_control_button(is_prev=False),
            rx.el.div(
                rx.foreach(State.image_urls, carousel_dot),
                class_name="absolute bottom-1.5 sm:bottom-2 md:bottom-4 left-1/2 -translate-x-1/2 z-20 flex items-center gap-1 sm:gap-2",
            ),
            # Temporizador en el navegador: avanza mientras la página está abierta
            # y se detiene solo al salir (no deja tareas corriendo en el servidor).
            rx.moment(
                interval=CAROUSEL_SLEEP_SECONDS * 1000,
                on_change=State.autoplay_image,
                class_name="hidden",
            ),
            role="region",
            aria_label="Noticias de Género en Ciencia UFRO",
            class_name=f"relative w-full {_PROPORCION} overflow-hidden bg-slate-200",
        ),
        rx.cond(
            State.slider_cargado,
            rx.fragment(),
            rx.box(class_name=f"w-full {_PROPORCION} bg-slate-200 animate-pulse"),
        ),
    )
