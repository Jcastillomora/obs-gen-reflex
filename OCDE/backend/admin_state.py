"""
AdminState — CRUD de documentos para el panel administrativo.
Usa SQLite vía rx.session() y almacena archivos en assets/uploads/.
"""
import reflex as rx
import reflex_clerk as clerk
import asyncio
import logging
import shutil
from pathlib import Path
from datetime import datetime
from sqlmodel import select
from .models import Documento

logger = logging.getLogger(__name__)

# Únicos emails autorizados para el panel de administración
ALLOWED_ADMIN_EMAILS = {
    "jorge.castillo@ufrontera.cl",
    "genero.ciencia@ufrontera.cl",
}


def _init_clerk_backend() -> None:
    """
    Workaround para Python 3.13: reflex_clerk usa @classmethod @property,
    patrón que quedó roto en Python 3.13 (classmethod ya no invoca el getter
    de property). Los atributos jwt_public_keys y clerk_api_client retornan
    el objeto de método en vez de sus valores, por lo que set_clerk_session
    nunca puede validar tokens JWT.

    Solución: obtener las claves JWT al arranque y reemplazar los descriptores
    rotos con atributos planos de clase.
    """
    import os
    from reflex_clerk.lib.clerk_provider import ClerkState
    from reflex_clerk.clerk_client.clerk_client import get_client

    sk = os.environ.get("CLERK_SECRET_KEY", "")
    if not sk:
        logger.warning("[Clerk] CLERK_SECRET_KEY no configurada — el admin no funcionará.")
        return
    try:
        client = get_client(sk)
        keys = client.get_jwks().dict()["keys"]
        # Reflex 0.11 prohíbe asignar en la clase los atributos con "_" (son
        # backend vars de ClerkState); solo se reemplazan los descriptores rotos.
        ClerkState.jwt_public_keys = keys
        ClerkState.clerk_api_client = client
        logger.info(f"[Clerk] Inicializado correctamente ({len(keys)} clave(s) JWT)")
    except Exception as e:
        logger.error(f"[Clerk] Error al inicializar: {e}")


_init_clerk_backend()


def _patch_clerk_synchronizer() -> None:
    """
    Reflex 0.11 renombró ``Event`` a ``ReflexEvent`` en ``$/utils/state``, pero
    reflex-clerk 1.0.3 sigue generando ``import {Event} from "$/utils/state"``:
    el build del frontend falla con MISSING_EXPORT. Misma firma, solo cambia el nombre.
    """
    from reflex_clerk.lib.clerk_provider import ClerkSessionSynchronizer

    original_imports = ClerkSessionSynchronizer.add_imports
    original_code = ClerkSessionSynchronizer.add_custom_code

    def add_imports(self):
        imports = dict(original_imports(self))
        imports["/utils/state"] = ["ReflexEvent"]
        return imports

    def add_custom_code(self):
        return [code.replace("[Event(", "[ReflexEvent(") for code in original_code(self)]

    ClerkSessionSynchronizer.add_imports = add_imports
    ClerkSessionSynchronizer.add_custom_code = add_custom_code


_patch_clerk_synchronizer()


def _patch_clerk_set_user() -> None:
    """
    Reflex 0.11 ya no genera setters automáticos (set_<var>), pero
    ClerkState.fetch_user llama self.set_user(user). Sin esto, el login se valida
    pero user queda vacío y AdminAuthState.is_authorized siempre da False.
    """
    from reflex_clerk.lib.clerk_provider import ClerkState

    if hasattr(ClerkState, "set_user"):
        return

    def set_user(self, user) -> None:
        self.user = user

    ClerkState.set_user = set_user


_patch_clerk_set_user()


class AdminAuthState(clerk.ClerkState):
    """Estado de autorización: verifica que el email del usuario esté en la lista blanca."""

    @rx.var
    def is_authorized(self) -> bool:
        if not self.user or not self.user.email_addresses:
            return False
        for email_obj in self.user.email_addresses:
            if email_obj.email_address in ALLOWED_ADMIN_EMAILS:
                return True
        return False


async def _require_admin(state: rx.State) -> bool:
    """
    Verificación en el servidor: la UI oculta el panel con rx.cond, pero los
    eventos pueden enviarse por websocket sin pasar por la UI.
    """
    auth = await state.get_state(AdminAuthState)
    if auth.is_authorized:
        return True
    logger.warning(
        "[Admin] Acción rechazada: sesión sin autorización (signed_in=%s, user_id=%s)",
        auth.is_signed_in, auth.user_id,
    )
    return False

# Ruta absoluta: OCDE/backend/admin_state.py → 3 niveles arriba = raíz del proyecto
_PROJECT_ROOT = Path(__file__).parent.parent.parent
UPLOADS_DIR = _PROJECT_ROOT / "assets" / "uploads"


def _write_bytes(path: Path, data: bytes) -> None:
    path.write_bytes(data)


class AdminState(rx.State):
    # Lista de todos los documentos cargados de DB (como dicts para serialización)
    documentos: list[dict] = []

    # Campos del formulario de subida
    upload_titulo: str = ""
    upload_descripcion: str = ""
    upload_tipo: str = "reporte"

    # Campos de edición inline
    edit_id: int = 0
    edit_titulo: str = ""
    edit_descripcion: str = ""
    edit_dialog_open: bool = False

    is_uploading: bool = False
    upload_status: str = ""

    pub_upload_status: str = ""
    is_uploading_pub: bool = False

    # =========================================================
    # COMPUTED VARS
    # =========================================================

    @rx.var
    def reportes_admin(self) -> list[dict]:
        return [d for d in self.documentos if d.get("tipo") == "reporte"]

    @rx.var
    def documentos_admin(self) -> list[dict]:
        return [d for d in self.documentos if d.get("tipo") == "documento"]

    # =========================================================
    # EVENT HANDLERS
    # =========================================================

    @rx.event
    def load_documents(self):
        with rx.session() as session:
            docs = session.exec(select(Documento)).all()
            self.documentos = [
                {
                    "id": doc.id,
                    "titulo": doc.titulo,
                    "descripcion": doc.descripcion,
                    "tipo": doc.tipo,
                    "filename": doc.filename,
                    "created_at": doc.created_at,
                }
                for doc in docs
            ]

    @rx.event
    async def handle_upload(self, files: list[rx.UploadFile]):
        if not await _require_admin(self):
            self.upload_status = "No autorizado."
            return
        if not files:
            self.upload_status = "No se seleccionó ningún archivo."
            return
        UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
        self.is_uploading = True
        self.upload_status = ""
        for file in files:
            # Reflex 0.8.x usa .name (no .filename); el archivo ya está en file.path
            raw_name = file.name or (file.path.name if file.path else "uploaded.pdf")
            # Solo el nombre: el valor viene del navegador ("../x" escribiría fuera de uploads/)
            filename = Path(raw_name.replace("\\", "/")).name.replace(" ", "_") or "uploaded.pdf"
            filepath = UPLOADS_DIR / filename
            if file.path and file.path.exists():
                await asyncio.to_thread(shutil.copy, file.path, filepath)
            else:
                data = await file.read()
                await asyncio.to_thread(_write_bytes, filepath, data)
            with rx.session() as session:
                doc = Documento(
                    titulo=self.upload_titulo or filename,
                    descripcion=self.upload_descripcion,
                    tipo=self.upload_tipo,
                    filename=f"uploads/{filename}",   # URL pública: /uploads/filename
                    created_at=datetime.now().strftime("%Y-%m-%d"),
                )
                session.add(doc)
                session.commit()
        self.is_uploading = False
        self.upload_titulo = ""
        self.upload_descripcion = ""
        # Recargar el agente IA para que incluya el nuevo documento
        try:
            from .chatbot.pdf_agent import reload_pdf_chatbot
            await asyncio.to_thread(reload_pdf_chatbot)
            self.upload_status = "Subida exitosa. Chatbot actualizado con el nuevo documento."
        except Exception as e:
            logger.warning(f"Documento subido pero el chatbot no pudo recargarse: {e}")
            self.upload_status = f"Documento subido exitosamente, pero el chatbot no pudo recargarse: {e}"
        yield AdminState.load_documents

    @rx.event
    async def delete_document(self, doc_id: int):
        if not await _require_admin(self):
            return
        with rx.session() as session:
            doc = session.get(Documento, doc_id)
            if doc:
                # filename puede ser "uploads/foo.pdf" o "foo.pdf" (datos semilla en assets/)
                filepath = _PROJECT_ROOT / "assets" / doc.filename
                if filepath.exists():
                    filepath.unlink()
                session.delete(doc)
                session.commit()
        yield AdminState.load_documents

    @rx.event
    def start_edit(self, doc_id: int, titulo: str, descripcion: str):
        self.edit_id = doc_id
        self.edit_titulo = titulo
        self.edit_descripcion = descripcion
        self.edit_dialog_open = True

    @rx.event
    async def save_edit(self):
        if not await _require_admin(self):
            return
        with rx.session() as session:
            doc = session.get(Documento, self.edit_id)
            if doc:
                doc.titulo = self.edit_titulo
                doc.descripcion = self.edit_descripcion
                session.add(doc)
                session.commit()
        self.edit_dialog_open = False
        yield AdminState.load_documents

    @rx.event
    def set_edit_dialog_open(self, value: bool):
        self.edit_dialog_open = value

    @rx.event
    def set_upload_titulo(self, value: str):
        self.upload_titulo = value

    @rx.event
    def set_upload_descripcion(self, value: str):
        self.upload_descripcion = value

    @rx.event
    def set_upload_tipo(self, value: str):
        self.upload_tipo = value

    @rx.event
    def set_edit_titulo(self, value: str):
        self.edit_titulo = value

    @rx.event
    def set_edit_descripcion(self, value: str):
        self.edit_descripcion = value

    @rx.event
    async def upload_publicaciones(self, files: list[rx.UploadFile]):
        """
        Reemplaza publicaciones_total.xlsx con el Excel subido por el admin
        y recarga el DataCache sin reiniciar el servidor.
        """
        if not files:
            self.pub_upload_status = "No se seleccionó ningún archivo."
            return
        if not await _require_admin(self):
            self.pub_upload_status = "❌ No autorizado."
            return

        file = files[0]
        filename = file.name or "publicaciones.xlsx"
        if not filename.lower().endswith((".xlsx", ".xls")):
            self.pub_upload_status = "❌ El archivo debe ser un Excel (.xlsx o .xls)"
            return

        self.is_uploading_pub = True
        self.pub_upload_status = "Procesando archivo..."
        yield

        import io
        import pandas as pd
        from pathlib import Path
        from datetime import datetime
        from .data_cache import DataCache, PUBLICACIONES_FILE

        try:
            # Leer bytes
            if file.path and file.path.exists():
                data = await asyncio.to_thread(file.path.read_bytes)
            else:
                data = await file.read()

            # Validar columna mínima requerida
            df_nuevo = await asyncio.to_thread(pd.read_excel, io.BytesIO(data))
            if "rut_ir" not in df_nuevo.columns:
                self.pub_upload_status = (
                    f"❌ Columna 'rut_ir' no encontrada. "
                    f"Columnas detectadas: {', '.join(df_nuevo.columns.tolist())}"
                )
                self.is_uploading_pub = False
                return

            # Determinar ruta de destino (misma que lee DataCache)
            output_path = Path(DataCache._data_directory) / PUBLICACIONES_FILE

            # Backup del archivo anterior si existe
            if output_path.exists():
                backup = output_path.with_name(
                    f"publicaciones_total_backup_{datetime.now():%Y%m%d_%H%M}.xlsx"
                )
                await asyncio.to_thread(output_path.rename, backup)

            # Guardar nuevo archivo
            await asyncio.to_thread(_write_bytes, output_path, data)

            # Recargar DataCache
            total = await asyncio.to_thread(DataCache.reload_publicaciones)
            self.pub_upload_status = (
                f"✅ {total} publicaciones cargadas desde '{filename}'"
            )

        except Exception as e:
            self.pub_upload_status = f"❌ Error: {e}"
        finally:
            self.is_uploading_pub = False
