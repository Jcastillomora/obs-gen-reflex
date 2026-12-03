"""Corrección de nombres de disciplinas OCDE (nivel 2) al cargar los Excel.

Los Excel (academicas.xlsx, proyectos_total.xlsx) traen los nombres sin tildes y con
errores ("ARTE (ARTES", "INGENERIA DE LOS MATERIALES"). Se corrigen al cargar, en
DataCache, para no depender de editar los archivos del servidor (y para que los
proyectos nuevos que agrega el sync semanal también queden corregidos).

Varios nombres oficiales OCDE llevan comas ("AGRICULTURA, SILVICULTURA Y PESCA"), así
que la lista de disciplinas de una investigadora se une con SEPARADOR ("; ") y NUNCA se
debe separar por coma: usar `separar()`.

La búsqueda se hace por clave normalizada (sin tildes, mayúsculas, espacios simples),
así que un nombre que ya venga bien escrito se mantiene, y uno desconocido pasa igual.
"""

from __future__ import annotations

import re
import unicodedata


SEPARADOR = "; "


def sin_tildes(texto: str) -> str:
    """'Clínica' -> 'clinica'. Para comparar textos sin importar tildes ni mayúsculas."""
    return unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode("ascii").lower()


def _clave(nombre: str) -> str:
    return re.sub(r"\s+", " ", sin_tildes(nombre)).strip().upper()


# Nombres correctos (español, mayúsculas, con tildes). Clasificación OCDE nivel 2.
_CORRECTOS = [
    "AGRICULTURA, SILVICULTURA Y PESCA",
    "ANTROPOLOGÍA",
    "ARTE (ARTES, HISTORIA DEL ARTE, ARTES ESCÉNICAS, MÚSICA)",
    "BIOTECNOLOGÍA AGRÍCOLA",
    "BIOTECNOLOGÍA AMBIENTAL",
    "BIOTECNOLOGÍA INDUSTRIAL",
    "BIOTECNOLOGÍA MÉDICA",
    "CIENCIA ANIMAL Y LECHERÍA",
    "CIENCIAS BIOLÓGICAS",
    "CIENCIAS DE LA EDUCACIÓN",
    "CIENCIAS DE LA INFORMACIÓN Y COMPUTACIÓN",
    "CIENCIAS DE LA SALUD",
    "CIENCIAS DE LA TIERRA Y DEL MEDIO AMBIENTE",
    "CIENCIAS FÍSICAS",
    "CIENCIAS POLÍTICAS",
    "CIENCIAS QUÍMICAS",
    "CIENCIAS VETERINARIAS",
    "COMUNICACIÓN Y MEDIOS",
    "DERECHO",
    "ECONOMÍA Y NEGOCIOS",
    "FILOSOFÍA, ÉTICA Y RELIGIÓN",
    "GEOGRAFÍA ECONÓMICA Y SOCIAL",
    "HISTORIA Y ARQUEOLOGÍA",
    "INGENIERÍA AMBIENTAL",
    "INGENIERÍA CIVIL",
    "INGENIERÍA DE LOS MATERIALES",
    "INGENIERÍA ELÉCTRICA, INGENIERÍA ELECTRÓNICA, INFORMÁTICA",
    "INGENIERÍA MECÁNICA",
    "INGENIERÍA MÉDICA",
    "INGENIERÍA QUÍMICA",
    "LENGUAJE Y LITERATURA",
    "MATEMÁTICAS",
    "MEDICINA BÁSICA",
    "MEDICINA CLÍNICA",
    "NANOTECNOLOGÍA",
    "OTRAS CIENCIAS MÉDICAS",
    "OTRAS CIENCIAS SOCIALES",
    "OTRAS INGENIERÍAS Y TECNOLOGÍAS",
    "PSICOLOGÍA",
    "SOCIOLOGÍA",
]

_CORRECCIONES = {_clave(n): n for n in _CORRECTOS}
# Errores de tipeo / truncamiento detectados en los Excel
_CORRECCIONES.update({
    # En los Excel falta el paréntesis de cierre
    "ARTE (ARTES, HISTORIA DEL ARTE, ARTES ESCENICAS, MUSICA": "ARTE (ARTES, HISTORIA DEL ARTE, ARTES ESCÉNICAS, MÚSICA)",
    "INGENERIA DE LOS MATERIALES": "INGENIERÍA DE LOS MATERIALES",
})


def corregir_disciplina(nombre) -> str:
    """Una disciplina: 'MEDICINA CLINICA' -> 'MEDICINA CLÍNICA'. Desconocidas pasan sin cambio."""
    if nombre is None:
        return ""
    texto = re.sub(r"\s+", " ", str(nombre)).strip()
    return _CORRECCIONES.get(_clave(texto), texto)


def separar(valor) -> list[str]:
    """Lista de disciplinas de un valor ya corregido (separado por '#' o ';', nunca por coma)."""
    if valor is None:
        return []
    return [p.strip() for p in re.split(r"[#;]", str(valor)) if p.strip() and p.strip().lower() != "nan"]


def corregir_lista(valor) -> str:
    """'CIENCIAS QUIMICAS#MEDICINA BASICA' -> 'CIENCIAS QUÍMICAS; MEDICINA BÁSICA'.

    Acepta el formato original de academicas.xlsx (separado por '#') o uno ya corregido
    (separado por ';'). Devuelve separado por SEPARADOR y sin repetidos.
    """
    if valor is None:
        return ""
    texto = str(valor)
    if texto.strip().lower() in {"", "nan", "none"}:
        return ""
    vistas: list[str] = []
    for p in separar(texto):
        d = corregir_disciplina(p)
        if d and d not in vistas:
            vistas.append(d)
    return SEPARADOR.join(vistas)
