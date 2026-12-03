"""Página /privacidad: política de privacidad del Observatorio (Ley 19.628 modificada por Ley 21.719).

Texto fuente: .compliance/docs/21719-politica-privacidad.md. Si cambia uno, actualizar el otro.
Estructura basada en la página de privacidad del Mapa FONDEQUIP UFRO; tipografía, color (text-indigo-900),
márgenes y padding iguales a /obs_repositorio.
"""

import reflex as rx

COLOR = "text-indigo-900"
CORREO = "jorge.castillo@ufrontera.cl"
ACTUALIZACION = "1 de diciembre de 2026"

_TEXTO = f"{COLOR} leading-[1.7] mb-3"


def _p(*children, class_name: str = _TEXTO) -> rx.Component:
    return rx.text(*children, as_="p", class_name=class_name)


def _b(texto: str) -> rx.Component:
    return rx.el.strong(texto)


def _correo() -> rx.Component:
    return rx.el.strong(
        rx.el.a(CORREO, href=f"mailto:{CORREO}", class_name=f"underline {COLOR} hover:text-indigo-600")
    )


def _lista(*items, marcas: bool = False) -> rx.Component:
    if marcas:
        return rx.el.ul(
            *[
                rx.el.li(
                    rx.el.span("✓", class_name=f"absolute left-0 font-bold {COLOR}"),
                    *item,
                    class_name=f"relative pl-6 mb-3 {COLOR} leading-[1.7]",
                )
                for item in items
            ],
            class_name="list-none p-0 my-3",
        )
    return rx.el.ul(
        *[rx.el.li(*item, class_name=f"mb-1.5 {COLOR} leading-[1.7]") for item in items],
        class_name="list-disc pl-8 my-3",
    )


def _seccion(titulo: str, *children, class_name: str = "") -> rx.Component:
    return rx.el.section(
        rx.heading(titulo, as_="h2", size="6", weight="light", class_name=f"{COLOR} mt-6 mb-4"),
        *children,
        class_name=f"mb-10 {class_name}",
    )


def _h3(texto: str) -> rx.Component:
    return rx.heading(texto, as_="h3", size="4", weight="medium", class_name=f"{COLOR} mt-4 mb-2")


def _tabla(encabezados: list[str], filas: list[list]) -> rx.Component:
    celda = f"p-2 md:p-3 text-left align-top border border-gray-200 {COLOR}"
    return rx.el.div(
        rx.el.table(
            rx.el.thead(
                rx.el.tr(*[rx.el.th(h, class_name=f"{celda} bg-gray-50 font-semibold") for h in encabezados])
            ),
            rx.el.tbody(*[rx.el.tr(*[rx.el.td(*c, class_name=celda) for c in fila]) for fila in filas]),
            class_name="w-full border-collapse text-xs md:text-sm",
        ),
        class_name="my-4 overflow-x-auto",
    )


def contenido_privacidad() -> rx.Component:
    return rx.el.article(
        rx.el.div(
            rx.heading(
                "Política de Privacidad Observatorio de Género y Ciencia UFRO",
                as_="h1", size="8", weight="light", class_name=f"{COLOR} mb-2",
            ),
            rx.text(f"Última actualización: {ACTUALIZACION}", as_="p", size="2", class_name="text-indigo-700 m-0"),
            class_name="mb-10 pb-4 border-b-2 border-indigo-900",
        ),
        rx.el.div(
            _seccion(
                "1. Responsable del tratamiento",
                _p(
                    "La ", _b("Universidad de La Frontera"), " (RUT 87.912.900-1), Av. Francisco Salazar 01145, "
                    "Temuco, a través de su ", _b("Vicerrectoría de Investigación y Postgrado"),
                    ", es responsable de los datos personales que trata este Observatorio.",
                ),
                _p(
                    "Como universidad estatal, la UFRO es un órgano público y trata datos para cumplir sus funciones "
                    "legales (artículo 20 de la Ley 19.628, modificada por la Ley 21.719).",
                ),
                _p("Contacto para datos personales del Observatorio: ", _correo(), "."),
            ),
            _seccion(
                "2. Qué datos tratamos",
                _h3("De las investigadoras de la UFRO"),
                _lista(
                    [_b("Identificación académica: "), "nombre, grado académico, unidad, disciplinas OCDE e identificador ORCID."],
                    [_b("Contacto: "), "correo institucional."],
                    [_b("Producción científica: "), "proyectos, publicaciones y libros, incluidos los nombres de coautores y coinvestigadores."],
                    [_b("RUT: "), "se usa solo internamente para vincular registros y ", _b("nunca se publica"), "."],
                ),
                _h3("De quienes visitan el sitio"),
                _lista(
                    [_b("Consultas: "), "el texto que escribes en el buscador con IA o en el asistente del repositorio."],
                    [_b("Formulario de contacto: "), "los datos que envías al escribirnos."],
                    [_b("Datos técnicos: "), "dirección IP y navegador, que reciben los servicios embebidos de la sección 4."],
                ),
                _p(_b("No tratamos datos sensibles"), " (salud, origen étnico, creencias, datos biométricos u otros)."),
            ),
            _seccion(
                "3. Finalidad y base de licitud",
                _tabla(
                    ["Finalidad", "Base de licitud"],
                    [
                        [["Visibilizar la producción científica de las investigadoras de la UFRO y generar indicadores de género en ciencia"],
                         [_b("Función pública"), " (Art. 20)"]],
                        [["Responder búsquedas y preguntas de visitantes"], [_b("Función pública"), " (Art. 20)"]],
                        [["Responder mensajes del formulario de contacto"], [_b("Función pública"), " (Art. 20)"]],
                    ],
                ),
                _p("Como órgano público, la UFRO ", _b("no requiere tu consentimiento"), " para estos tratamientos (Art. 20)."),
            ),
            _seccion(
                "4. Con quién compartimos los datos",
                _p("El sitio se aloja en servidores de la UFRO en Chile. Usamos estos proveedores:"),
                _tabla(
                    ["Proveedor", "Para qué", "País"],
                    [
                        [[_b("Anthropic PBC")], ["Procesar las consultas del buscador con IA y del asistente"], ["EE.UU."]],
                        [[_b("Google LLC")], ["Formulario de contacto y tipografías"], ["EE.UU."]],
                        [[_b("Microsoft")], ["Tableros de indicadores (Power BI)"], ["EE.UU."]],
                        [[_b("Digital Science")], ["Métricas de publicaciones (Dimensions, Altmetric)"], ["Reino Unido / EE.UU."]],
                    ],
                ),
                _p(
                    _b("Transferencia internacional: "),
                    "las transferencias fuera de Chile se amparan en cláusulas contractuales con garantías adecuadas "
                    "(artículo 27 letra b).",
                ),
                _p(_b("No escribas datos personales en el buscador ni en el asistente.")),
                _p(_b("No vendemos ni compartimos datos personales con fines comerciales.")),
            ),
            _seccion(
                "5. Por cuánto tiempo",
                _lista(
                    [_b("Perfiles de investigadoras: "), "se conservan como registro histórico de la producción científica de la UFRO, "
                     "también después de que la investigadora deje la universidad. Puedes oponerte (sección 6)."],
                    [_b("Consultas al buscador y al asistente: "), "la sesión se borra del servidor tras 1 hora de inactividad."],
                    [_b("Respaldos internos: "), "1 año."],
                    [_b("Mensajes del formulario: "), "el tiempo necesario para responder, y como máximo 2 años."],
                ),
            ),
            _seccion(
                "6. Tus derechos",
                _p("Como titular de datos personales, tienes derecho a:"),
                _lista(
                    [_b("Acceso: "), "conocer qué datos tuyos tratamos."],
                    [_b("Rectificación: "), "corregir datos inexactos o incompletos."],
                    [_b("Supresión: "), "solicitar la eliminación de tus datos."],
                    [_b("Oposición: "), "oponerte al tratamiento, por ejemplo a que se publique tu perfil o tu correo."],
                    [_b("Portabilidad: "), "recibir tus datos en un formato estructurado."],
                    [_b("Bloqueo: "), "solicitar la suspensión temporal del tratamiento."],
                    marcas=True,
                ),
                rx.el.div(
                    _h3("¿Cómo ejercerlos?"),
                    _p("Envía tu solicitud a ", _correo(), " indicando:"),
                    _lista(["Tu nombre completo."], ["El derecho que quieres ejercer."], ["Un correo o domicilio para responderte."]),
                    _p(
                        _b("Plazo de respuesta: "),
                        "30 días corridos desde la solicitud, prorrogable una sola vez por otros 30 (Art. 11). "
                        "Las solicitudes se dirigen al jefe superior del servicio (Art. 23).",
                    ),
                    _p(_b("Gratuidad: "), "la rectificación, la supresión y la oposición son siempre gratuitas."),
                    _p(
                        "Si eres investigadora y quieres corregir un dato o retirar tu perfil o tu correo, escríbenos a la misma dirección.",
                        class_name=f"{COLOR} leading-[1.7] m-0",
                    ),
                    class_name="p-4 md:p-6 mt-4 bg-white rounded border border-gray-300",
                ),
                class_name="p-4 md:p-6 rounded-md border-l-4 border-indigo-900 bg-indigo-50",
            ),
            _seccion(
                "7. Decisiones automatizadas",
                _p(
                    _b("No tomamos decisiones automatizadas con efectos jurídicos o significativos sobre ninguna persona. "),
                    "El buscador con IA solo ordena resultados según tu consulta.",
                ),
            ),
            _seccion(
                "8. Origen de los datos",
                _p(
                    "Los datos de las investigadoras provienen de los registros institucionales de la UFRO"
                    " y el sistema de investigación y de ORCID.",
                ),
            ),
            _seccion(
                "9. Seguridad",
                _h3("Técnicas"),
                _lista(
                    ["Conexión cifrada (HTTPS) en todo el sitio."],
                    ["Datos alojados en servidores de la UFRO en Chile."],
                    ["El RUT y el correo se excluyen de lo que se entrega a buscadores y a la IA."],
                ),
                _h3("Organizativas"),
                _lista(
                    ["Acceso a los archivos de origen restringido al equipo del Observatorio."],
                    ["Plan de respuesta ante incidentes y registro de vulneraciones."],
                ),
            ),
            _seccion(
                "10. Cookies y tecnologías de seguimiento",
                _p(
                    _b("Este sitio no usa cookies de publicidad ni de analítica. "),
                    "Solo guarda en tu navegador un identificador técnico de sesión, necesario para que la página funcione.",
                ),
                _p("Los servicios embebidos (Power BI, formularios de Google, métricas de publicaciones) pueden usar sus propias cookies."),
            ),
            _seccion(
                "11. Cambios a esta política",
                _p("Publicaremos aquí la versión vigente con su fecha de actualización."),
            ),
            _seccion(
                "12. Reclamos",
                _p(
                    _b("Si la UFRO rechaza tu solicitud o no responde en plazo, puedes reclamar ante la Agencia de "
                       "Protección de Datos Personales"),
                    " (artículos 23 y 41).",
                ),
            ),
            rx.el.section(
                rx.heading("Contacto del Responsable de Datos", as_="h2", size="6", weight="light", class_name=f"{COLOR} mt-0 mb-4"),
                _p(
                    _b("Universidad de La Frontera"), rx.el.br(),
                    "Vicerrectoría de Investigación y Postgrado", rx.el.br(),
                    "Email: ", _correo(), rx.el.br(),
                    "Domicilio: Av. Francisco Salazar 01145, Temuco, Chile",
                    class_name=f"{COLOR} leading-[1.7] m-0",
                ),
                class_name="p-4 md:p-6 rounded-md text-center bg-[#fafafa]",
            ),
            rx.el.div(
                rx.text(
                    "Esta política se rige por la Ley 19.628 sobre protección de la vida privada, modificada por la "
                    "Ley 21.719, vigente desde el 1 de diciembre de 2026.",
                    as_="p", size="2", class_name=f"italic m-0 {COLOR}",
                ),
                class_name="mt-10 p-4 rounded border-l-4 border-indigo-900 bg-indigo-50",
            ),
        ),
        class_name="w-full",
    )
