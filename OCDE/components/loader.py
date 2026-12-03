import reflex as rx
from ..backend.backend import State


def repositorio_loader() -> rx.Component:
    """Loader animado para la sección de repositorio."""
    return rx.box(
        rx.box(
            rx.box(
                "loading ",
                rx.box(
                    rx.el.span("reportes", class_name="loader-repo-word"),
                    rx.el.span("documentos", class_name="loader-repo-word"),
                    class_name="loader-repo-words",
                ),
                class_name="loader-repo",
            ),
            class_name="loader-repo-card",
        ),
        class_name="loader-repo-container",
    )


# From Uiverse.io by alexruix - https://uiverse.io/alexruix/big-octopus-60
# MIT License, Copyright (c) alexruix (Alex Ruiz)
# Estilos: assets/loader_perfil.css
def loader_datos() -> rx.Component:
    """Animación "cargando datos" (sin contenedor)."""
    return rx.box(
        rx.el.span("cargando datos", class_name="perfil-loader-texto"),
        rx.el.span(class_name="perfil-loader-barra"),
        class_name="perfil-loader",
        role="status",
        aria_label="Cargando datos",
    )


def perfil_loader() -> rx.Component:
    """Pantalla de carga del perfil de investigadora.

    Cubre la página hasta que terminan sus on_load (`State.is_hydrated`): al abrir el perfil en una
    pestaña nueva, evita ver el perfil vacío mientras se conecta el backend y se cargan los datos.
    """
    return rx.cond(
        ~State.is_hydrated,
        rx.box(
            loader_datos(),
            class_name="fixed inset-0 z-50 flex items-center justify-center bg-[#dfdfdf]",
        ),
    )
