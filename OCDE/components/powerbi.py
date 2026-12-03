"""Embed de informes Power BI ("Publicar en la web").

Un solo iframe por página: `rx.desktop_only` / `rx.mobile_and_tablet` solo ocultan con CSS, así que tener
uno de cada uno descargaba el informe dos veces (~6 MB extra por visita).
"""

import reflex as rx

# 16:9 en todas las pantallas. Los informes actuales no tienen "diseño para móvil": en celular Power BI
# reduce la página de escritorio al ancho disponible, así que un formato vertical solo agregaba espacio en
# blanco. Si se crea ese diseño en Power BI Desktop, usar "aspect-[3/4] md:aspect-video" para mostrarlo.
_ASPECTO = "aspect-video"

# Espacio que se deja libre arriba y abajo del informe al ajustarlo al alto de la ventana.
_MARGEN_VERTICAL = "2rem"


def powerbi_embed(src: str, titulo: str) -> rx.Component:
    """Informe Power BI con aviso de carga.

    El aviso queda detrás del iframe: un iframe vacío es transparente, así que se ve hasta que Power BI
    pinta su propia pantalla de carga. No necesita JavaScript ni estado.
    """
    return rx.box(
        rx.vstack(
            rx.spinner(size="3", class_name="text-indigo-600"),
            rx.text("Cargando indicadores…", size="3", class_name="text-indigo-600"),
            align="center",
            justify="center",
            spacing="3",
            class_name="absolute inset-0 z-0",
        ),
        rx.el.iframe(
            src=src,
            title=titulo,
            allow_full_screen=True,
            class_name="relative z-10 w-full h-full border-0 bg-transparent",
        ),
        class_name=f"relative mx-auto {_ASPECTO} bg-gray-50",
        # Todo el ancho, salvo que así quede más alto que la ventana: entonces se angosta (centrado) para que
        # el informe completo, con la barra inferior de Power BI, quepa en pantalla sin hacer scroll.
        style={"width": f"min(100%, calc((100dvh - {_MARGEN_VERTICAL}) * 16 / 9))"},
    )


def powerbi_seccion(src: str, titulo: str) -> rx.Component:
    """Contenedor con los mismos márgenes que tenían las páginas de indicadores."""
    return rx.box(
        powerbi_embed(src, titulo),
        width="100%",
        class_name="px-3 sm:p-2 lg:p-10",
        style={"overflowX": "hidden"},
    )
