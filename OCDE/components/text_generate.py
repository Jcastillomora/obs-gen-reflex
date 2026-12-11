"""
Texto que aparece palabra por palabra (fundido + desenfoque), adaptado de
TextGenerateEffect (motion/react).

Versión sin motion/React: la animación está en assets/text_generate.css. Empieza cuando
el texto entra en pantalla (IntersectionObserver), no al cargar la página: en la
portada el párrafo queda bajo el carrusel y la animación terminaría antes de verse.
"""
import reflex as rx

# Marca los textos visibles para que el CSS inicie la animación. Se ejecuta en cada
# montaje (la navegación interna de Reflex no recarga la página).
_OBSERVAR = """
(() => {
  const pendientes = document.querySelectorAll('.texto-generado:not(.texto-generado-visible)');
  const mostrar = (el) => el.classList.add('texto-generado-visible');
  if (!('IntersectionObserver' in window)) { pendientes.forEach(mostrar); return; }
  const io = new IntersectionObserver((entradas) => {
    entradas.forEach((e) => { if (e.isIntersecting) { mostrar(e.target); io.unobserve(e.target); } });
  }, { threshold: 0.25 });
  pendientes.forEach((el) => io.observe(el));
})()
"""


def text_generate_effect(
    texto: str,
    class_name: str = "",
    stagger: float = 0.05,
    duracion: float = 0.5,
) -> rx.Component:
    """
    Args:
        texto: texto fijo (se separa por espacios en tiempo de compilación).
        stagger: segundos entre una palabra y la siguiente.
        duracion: segundos que tarda cada palabra en aparecer.
    """
    palabras = [
        rx.el.span(
            f"{palabra} ",
            class_name="texto-generado-palabra",
            style={"animation_delay": f"{i * stagger:.2f}s", "animation_duration": f"{duracion}s"},
        )
        for i, palabra in enumerate(texto.split())
    ]
    return rx.text(
        *palabras,
        class_name=f"texto-generado {class_name}",
        on_mount=rx.call_script(_OBSERVAR),
    )
