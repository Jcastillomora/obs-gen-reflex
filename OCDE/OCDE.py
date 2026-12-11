import asyncio
import logging
import os
from dotenv import load_dotenv
load_dotenv()  # cargar .env antes de cualquier import que use variables de entorno

from .backend.backend import State
from .backend.admin_state import AdminState
from .views.navbar import navbar
from .views.table import main_table, pub_table, libros_table
from .views.stats import stats_ui
from .views.footer import footer
from .views.searchbar import navbar_searchbar, navbar_searchbar_notsearch
from .views.repositorio import repo_menu
from .views.privacidad import contenido_privacidad
from .views.perfil_card import tarjeta_perfil
from .components.powerbi import powerbi_seccion
from .components.loader import loader_datos, perfil_loader
from .views.admin import admin_page
from .views.home import (
    huincha,
    contenido_home,
    superbanner,
    footer_inst,
    navbar_main,
    banner_generator,
)
from .views.carousel import carousel
from .views.noticias import seccion_concursos, seccion_noticias
from .views.filtros import areas_selector
from .components.chatbot import chatbot_assistant
from .seo import OG_IMAGE, seo_page
from .backend.seo_profiles import seo_api
import reflex as rx
from reflex.components.core.breakpoints import Breakpoints


# Página de inicio
@rx.page(route="/", on_load=[State.load_slider, State.load_noticias, State.load_concursos], **seo_page("/", "Inicio",
    "Observatorio de Género y Ciencia Universidad de La Frontera: datos, indicadores y "
    "visibilización de las investigadoras, sus proyectos y publicaciones científicas."))
def obs_inicio():
    return rx.vstack(
        huincha(),
        banner_generator("/banner_home.jpg"),
        navbar_main(),
        carousel(),
        contenido_home(),
        seccion_noticias(),
        seccion_concursos(),
        superbanner(),
        footer_inst(),
        spacing="0",
        align="stretch",
        class_name="w-full",
    )


# Página de indicadores
@rx.page(route="/obs_indicadores", **seo_page("/obs_indicadores", "Indicadores de género",
    "Indicadores de género en investigación de la UFRO: participación de mujeres en proyectos, "
    "publicaciones y clasificación por áreas del conocimiento OCDE."))
def obs_indicadores():
    return rx.vstack(
        huincha(),
        banner_generator("/banner_indicadores.png"),
        navbar_main(),
        powerbi_seccion(
            "https://app.powerbi.com/view?r=eyJrIjoiZjM2MGFmMzgtNzllMi00YjkyLWIxNjItMDIxNGZjMDZmZGExIiwidCI6ImZjZDlhYmQ4LWRmY2QtNGExYS1iNzE5LThhMTNhY2ZkNWVkOSIsImMiOjR9",
            "Indicadores de género ANID — UFRO",
        ),
        superbanner(),
        footer_inst(),
        spacing="0",
        class_name="w-full bg-white",
    )


# Página de indicadores
@rx.page(route="/obs_otros_indicadores", **seo_page("/obs_otros_indicadores", "Otros indicadores",
    "Indicadores complementarios sobre equidad de género en la academia y la investigación "
    "de la Universidad de La Frontera."))
def obs_otros_indicadores():
    return rx.vstack(
        huincha(),
        banner_generator("/banner_indicadores.png"),
        navbar_main(),
        powerbi_seccion(
            "https://app.powerbi.com/view?r=eyJrIjoiM2U1MzJmZTItYzEyZC00ZjBiLTkwMDItODVjOTIwOGNmOWZjIiwidCI6ImZjZDlhYmQ4LWRmY2QtNGExYS1iNzE5LThhMTNhY2ZkNWVkOSIsImMiOjR9",
            "Otros indicadores de género — UFRO",
        ),
        superbanner(),
        footer_inst(),
        spacing="0",
        class_name="w-full bg-white",
    )

@rx.page(route="/huella_genero", **seo_page("/huella_genero", "Huella de Género",
    "Huella de Género UFRO: medición de la perspectiva de género en la actividad académica "
    "y científica de la Universidad de La Frontera."))
def obs_huella_genero():
    return rx.vstack(
        huincha(),
        banner_generator("/banner_indicadores.png"),
        navbar_main(),
        powerbi_seccion(
            "https://app.powerbi.com/view?r=eyJrIjoiZmJhMzk1ZTQtZTc5OS00NTJmLWEyNWMtY2RlMDFhZGY2YzM5IiwidCI6ImZjZDlhYmQ4LWRmY2QtNGExYS1iNzE5LThhMTNhY2ZkNWVkOSIsImMiOjR9",
            "Huella de Género — UFRO",
        ),
        superbanner(),
        footer_inst(),
        spacing="0",
        class_name="w-full bg-white",
    )


# Página de repositorio
@rx.page(route="/obs_repositorio", on_load=State.load_repositorio, **seo_page("/obs_repositorio", "Repositorio",
    "Repositorio de documentos y reportes sobre género y ciencia del Observatorio "
    "de la Universidad de La Frontera."))
def obs_repositorio():
    return rx.vstack(
        huincha(),
        banner_generator("/banner_repositorio.jpg"),
        navbar_main(),
        rx.vstack(
            rx.spacer(),
            repo_menu(),
            chatbot_assistant(),
            class_name="w-full bg-white sm:w-3/4 p-5",
            spacing="2",
        ),
        superbanner(),
        footer_inst(),
        spacing="0",
        align="center",
        class_name="w-full bg-white",
    )


# Página de contacto
@rx.page(route="/obs_contacto", **seo_page("/obs_contacto", "Contacto",
    "Contacta al Observatorio de Género y Ciencia de la Universidad de La Frontera, Temuco, Chile."))
def obs_contacto():
    return rx.vstack(
        huincha(),
        banner_generator("/banner_contacto.png"),
        navbar_main(),
        rx.desktop_only(
            rx.flex(
                rx.html(
                    """
                <iframe src="https://docs.google.com/forms/d/e/1FAIpQLSdxHZqMCyLNV9LOs5zO0P7Dzj4YTatTpMNpjEGNf62T8DhDuw/viewform?embedded=true" width="640" height="1325" frameborder="0" marginheight="0" marginwidth="0">Cargando…</iframe>
                """,
                ),
                rx.html(
                    """
                <iframe src="https://docs.google.com/forms/d/e/1FAIpQLSdbf9MB2Urtx5eaViOJrsusbcDuFEyBKOIy_d2cIIt5_vdx4Q/viewform?embedded=true" width="640" height="1280" frameborder="0" marginheight="0" marginwidth="0">Cargando…</iframe>
                """,
                ),
                spacing="1",
                class_name="p-10",
            ),
        ),
        rx.mobile_and_tablet(
            rx.flex(
                rx.html(
                    """
                <iframe src="https://docs.google.com/forms/d/e/1FAIpQLSdbf9MB2Urtx5eaViOJrsusbcDuFEyBKOIy_d2cIIt5_vdx4Q/viewform?embedded=true" width="300" height="1280" frameborder="0" marginheight="0" marginwidth="0">Cargando…</iframe>
                """,
                ),
                rx.html(
                    """
                <iframe src="https://docs.google.com/forms/d/e/1FAIpQLSdxHZqMCyLNV9LOs5zO0P7Dzj4YTatTpMNpjEGNf62T8DhDuw/viewform?embedded=true" width="300" height="1325" frameborder="0" marginheight="0" marginwidth="0">Cargando…</iframe>
                """,
                ),
                spacing="6",
                class_name="p-2",
                direction="column",
            ),
        ),
        superbanner(),
        footer_inst(),
        spacing="0",
        align="center",
        background_image="url('/bg_inv.jpg')",
        background_size="cover",
        background_repeat="no-repeat",
        background_position="center",
        class_name="w-full bg-white",
    )


# Política de privacidad (Ley 19.628 modificada por Ley 21.719)
@rx.page(route="/privacidad", **seo_page("/privacidad", "Política de privacidad",
    "Cómo el Observatorio de Género y Ciencia UFRO trata los datos personales de investigadoras y visitantes, y cómo ejercer tus derechos (Ley 21.719)."))
def obs_privacidad():
    return rx.vstack(
        huincha(),
        navbar_main(),
        rx.vstack(
            rx.spacer(),
            contenido_privacidad(),
            class_name="w-full bg-white sm:w-3/4 p-5",
            spacing="2",
        ),
        superbanner(),
        footer_inst(),
        spacing="0",
        align="center",
        # Mismo fondo que /investigadoras
        background_image="url('/bg_aca_.jpg')",
        background_size="cover",
        background_repeat="no-repeat",
        background_position="center",
        background_attachment="fixed",
        background_color="#f0f0f0",
        class_name="w-full h-auto",
    )


# Página de investigadores
@rx.page(route="/investigadoras", on_load=State.load_academicas, **seo_page("/investigadoras", "Investigadoras",
    "Directorio de investigadoras de la Universidad de La Frontera: busca por nombre, área OCDE, "
    "proyectos y publicaciones científicas."))
def academicas():
    return rx.vstack(
        huincha(),
        banner_generator("/banner_home.jpg"),
        navbar_main(),
        navbar_searchbar(),
        areas_selector(),
        # Fecha del último scraping completo (proyectos + publicaciones)
        rx.cond(
            State.last_sync_message != "",
            rx.box(
                rx.text(
                    State.last_sync_message,
                    size="2",
                    class_name="text-gray-500 text-center italic"
                ),
                width="100%",
                class_name="md:px-40 px-5 pt-2"
            ),
        ),
        # Mensaje de feedback de búsqueda. Mientras corre load_academicas (is_hydrated en False) la lista
        # está vacía y el mensaje diría "No hay datos disponibles": se muestra el loader en su lugar.
        rx.box(
            rx.cond(
                State.is_hydrated | ~State.search_results_empty,
                rx.text(
                    State.search_message,
                    size="3",
                    class_name="text-gray-600 text-center p-4"
                ),
                rx.flex(loader_datos(), justify="center", class_name="w-full py-10"),
            ),
            width="100%",
            class_name="md:px-40 px-5"
        ),
        rx.flex(
            rx.cond(
                ~State.search_results_empty | ~State.is_hydrated,
                rx.flex(
                    rx.foreach(State.filtered_investigators, investigador_card),
                    class_name="flex flex-wrap justify-center gap-6 w-full py-4",
                ),
                rx.box(
                    rx.text(
                        "Intenta ajustar los filtros de búsqueda.",
                        size="2",
                        class_name="text-gray-500 text-center"
                    ),
                    class_name="py-8"
                )
            ),
            class_name="w-full md:px-40 p-5",
            flex="1",
        ),
        footer_inst(),
        spacing="0",
        align="stretch",
        # wrap="wrap",
        background_image="url('/bg_aca_.jpg')",
        background_size="cover",
        background_repeat="no-repeat",
        background_position="center",
        background_attachment="fixed",
        background_color="#f0f0f0",
        class_name="w-full h-auto",
    )

def investigador_card(
    inv, on_load=[State.load_academicas, State.load_entries_pub, State.load_entries]
):
    # Estilo y animación de entrada al hacer scroll: assets/investigadoras_cards.css
    return rx.box(
        rx.box(
            rx.hstack(
                rx.image(src="/icono_inv.png", alt="Icono investigadora", class_name="flex-none"),
                rx.vstack(
                    rx.heading(
                        inv["nombre"] + " " + inv["apellido1"] + " " + inv["apellido2"],
                        size="4",
                        class_name="text-indigo-900 investigadora-nombre",
                    ),
                    rx.text(
                        inv["grado_mayor"],
                        size="2",
                        weight="medium",
                        class_name="text-indigo-600",
                    ),
                    spacing="1",
                    width="100%",
                ),
                spacing="4",
                align="center",
                width="100%",
            ),
            rx.el.footer(
                rx.cond(
                    inv["orcid"],
                    rx.link(
                        rx.image(src="/orcid_icon.png", alt="ORCID", width="24px", height="24px"),
                        href=inv["orcid"].to(str),
                        is_external=True,
                    ),
                    rx.box(),
                ),
                rx.link(
                    rx.el.span(
                        rx.icon("circle-arrow-right", size=16),
                        "Ver más",
                        class_name="investigadora-boton",
                    ),
                    href=rx.cond(
                        inv["id"],
                        f"/investigadora/{inv['id']}",
                        "#",
                    ),
                    underline="none",
                ),
                class_name="investigadora-footer",
            ),
            class_name="investigadora-card",
        ),
        class_name="investigadora-card-wrapper flex-none",
    )


def _tabs_trigger(text: str, icon: str, value: str):
    return rx.tabs.trigger(
        rx.hstack(
            rx.icon(icon, size=24, class_name="text-indigo-900"),
            rx.heading(text, size="5", class_name="text-indigo-900"),
            spacing="2",
            align="center",
            width="100%",
        ),
        value=value,
    )

# Página perfil del investigador
@rx.page(
    route="/investigadora/[id]",
    # Título/descripción reactivos al id. En producción, el backend además entrega este
    # mismo HTML con metadatos, JSON-LD y resumen ya incluidos (backend/seo_profiles.py).
    title=State.seo_profile_title,
    description=State.seo_profile_description,
    image=OG_IMAGE,
    on_load=[State.load_entries_pub, State.load_entries, State.load_grid_data, State.load_entries_libros],
)
def investigator_page():
    """Muestra el detalle del investigador según el índice en la URL."""
    return rx.vstack(
        perfil_loader(),
        huincha(),
        navbar_searchbar_notsearch(),
        rx.spacer(),
        rx.box(
            tarjeta_perfil(),
            class_name="w-full p-5 max-w-[1400px] mx-auto",
        ),
        rx.flex(
            rx.tabs.root(
                rx.tabs.list(
                    _tabs_trigger("Proyectos", "notebook-pen", value="projects"),
                    _tabs_trigger("Publicaciones", "scroll-text", value="publications"),
                    _tabs_trigger("Libros", "book-open", value="books"),
                    class_name="w-full flex flex-col sm:flex-row gap-2",
                ),
                rx.tabs.content(
                    main_table(),
                    value="projects",
                    class_name="w-full overflow-x-auto py-5 text-base",
                ),
                rx.tabs.content(
                    pub_table(),
                    value="publications",
                    class_name="w-full overflow-x-auto py-5 text-base",
                ),
                rx.tabs.content(
                    libros_table(),
                    value="books",
                    class_name="w-full overflow-x-auto py-5 text-base",
                ),
                default_value="projects",
                width="100%",
            ),
            class_name="w-full max-w-[1400px] mx-auto px-5 pt-5 pb-10",
            spacing="0",
        ),
        rx.flex(
            rx.link(
                rx.button("Volver", cursor="pointer", class_name="bg-[#a280f6]"),
                href="/investigadoras",
                color="#a280f6",
                class_name="text-center px-10 py-5",
            ),
            width="100%",
            spacing="1",
        ),
        footer_inst(),
        width="100%",
        spacing="0",
        background_color="#dfdfdf",
        overflow_x="hidden",
    )


# Panel administrativo (protegido por Clerk)
@rx.page(route="/admin", title="Admin", on_load=AdminState.load_documents)
def obs_admin():
    return admin_page()


# Estilos personalizados
base_stylesheets = [
    "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap",
    "grid.css",
    "/loader.css",
    "/loader_repositorio.css",
    "/investigadoras_cards.css",
    "/loader_perfil.css",
    "/perfil_card.css",
    "/text_generate.css",
    "/noticias.css",
]

# Estilos globales para todos los componentes
base_style = {
    rx.text: {
        "text_decoration": "none",
        "font_family": "Open Sans",
    },
    rx.heading: {
        "font_family": "Open Sans",
    },
    rx.link: {
        "text_decoration": "none",
    },
    rx.icon: {
        "text_decoration": "none",
    },
}

# Aplicación principal de Reflex, backend y frontend
app = rx.App(
    html_lang="es",
    # Rutas SEO del backend: /investigadora/{id} con metadatos y /sitemap-investigadoras.xml
    api_transformer=seo_api,
    style=base_style,
    stylesheets=base_stylesheets,
    theme=rx.theme(
        has_background=True,
        radius="large",
        accent_color="indigo",
        appearance="light",
    ),
    head_components=[
        rx.script(
            src="https://badge.dimensions.ai/badge.js", async_=True, char_set="utf-8"
        ),
        rx.script(
            src="https://d1bxh8uas1mnw7.cloudfront.net/assets/embed.js",
        ),
        rx.el.link(rel="preconnect", href="https://app.powerbi.com"),
        rx.el.link(rel="preconnect", href="https://fonts.googleapis.com"),
        rx.el.link(rel="preconnect", href="https://fonts.gstatic.com", cross_origin=""),
        rx.el.link(
            href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Inline:opsz,wght@10..72,100..900&family=Big+Shoulders:opsz,wght@10..72,100..900&family=Grenze+Gotisch:wght@100..900&family=Montserrat:ital,wght@0,100..900;1,100..900&family=Open+Sans:ital,wght@0,300..800;1,300..800&family=Outfit&family=Playfair+Display:ital,wght@0,400..900;1,400..900&family=Roboto+Mono:ital,wght@0,100..700;1,100..700&family=Roboto:ital,wght@0,100;0,300;0,400;0,500;0,700;0,900;1,100;1,300;1,400;1,500;1,700;1,900&display=swap",
            rel="stylesheet",
        ),
    ],
)

# Carga los Excel al arrancar (en un hilo), así la primera visita no espera ni bloquea el backend.
async def _precargar_datos():
    from .backend.data_cache import DataCache

    from .backend.concursos_genero import get_concursos
    from .backend.noticias_genero import get_noticias
    from .backend.slider_genero import get_slides

    # Portada: banners, noticias y concursos de generoenciencia.ufro.cl (si fallan, se reintenta en la visita)
    portada = asyncio.gather(
        asyncio.to_thread(get_slides), asyncio.to_thread(get_noticias), asyncio.to_thread(get_concursos),
        return_exceptions=True,
    )
    try:
        await DataCache.ensure_initialized()
    except Exception:
        logging.getLogger(__name__).exception("No se pudo precargar DataCache al arrancar")
    await portada


app.register_lifespan_task(_precargar_datos)
