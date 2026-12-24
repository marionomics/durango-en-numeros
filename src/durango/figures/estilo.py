"""Estilo fijo de las gráficas de Durango en Números.

Aplica las reglas de casa de docs/interno/guia_visualizacion.md (sección 6):
escala de grises sin colores de partido, IBM Plex Sans, título que dice el hallazgo,
unidad bajo el título, fuente al pie, sin marco ni marcas de eje, barras desde cero.
Ninguna gráfica define colores ni fuentes por su cuenta: todo sale de aquí.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

from durango.config import FIGURES, ROOT  # noqa: E402

# Paleta: máximo tres tonos de datos por gráfica.
PRINCIPAL = "#1A1A1A"   # Durango, el municipio destacado, la estimación
COMPARACION = "#6B6B6B"  # nacional, segundo grupo
CONTEXTO = "#BDBDBD"     # el resto; siempre con etiqueta escrita
REJILLA = "#E0E0E0"
CERO = "#9E9E9E"
TEXTO = "#1A1A1A"
TEXTO_SECUNDARIO = "#555555"
FONDO = "#FFFFFF"

FUENTE = "IBM Plex Sans"
_DIR_FUENTES = ROOT / "assets" / "fonts" / "ibm-plex-sans"

# Ancho útil de una página carta con márgenes de 1 pulgada.
ANCHO_IN = 6.5


def aplicar() -> None:
    """Registra la tipografía y fija los parámetros globales de matplotlib."""
    for ttf in sorted(_DIR_FUENTES.glob("*.ttf")):
        font_manager.fontManager.addfont(str(ttf))
    plt.rcParams.update(
        {
            "font.family": FUENTE,
            "font.size": 9.5,
            "text.color": TEXTO,
            "axes.labelcolor": TEXTO_SECUNDARIO,
            "axes.edgecolor": CERO,
            "axes.facecolor": FONDO,
            "figure.facecolor": FONDO,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.spines.left": False,
            "axes.grid": False,
            "xtick.color": TEXTO_SECUNDARIO,
            "ytick.color": TEXTO_SECUNDARIO,
            "xtick.major.size": 0,
            "ytick.major.size": 0,
            "xtick.major.pad": 4,
            "ytick.major.pad": 4,
            "lines.linewidth": 2,
            "hatch.linewidth": 0.8,  # rayado de las estimaciones
            "lines.solid_capstyle": "round",
            "legend.frameon": False,
            # Texto convertido a trazos: se ve idéntico en Canva aunque no tenga la fuente.
            "svg.fonttype": "path",
            # SVG idénticos si los datos no cambian: ids fijos y sin fecha (ver guardar).
            "svg.hashsalt": "durango-en-numeros",
            "savefig.dpi": 300,
            "savefig.facecolor": FONDO,
        }
    )


def rejilla_y(ax, cero: float | None = None) -> None:
    """Rejilla horizontal fina y clara; la línea de referencia (cero o 100) un poco más oscura."""
    ax.yaxis.grid(True, color=REJILLA, linewidth=0.6)
    ax.set_axisbelow(True)
    ax.spines["bottom"].set_visible(False)
    if cero is not None:
        ax.axhline(cero, color=CERO, linewidth=0.9, zorder=1)


def rejilla_x(ax, cero: float | None = 0) -> None:
    """Para barras horizontales: rejilla vertical clara y eje en cero."""
    ax.xaxis.grid(True, color=REJILLA, linewidth=0.6)
    ax.set_axisbelow(True)
    ax.spines["bottom"].set_visible(False)
    if cero is not None:
        ax.axvline(cero, color=CERO, linewidth=0.9, zorder=3)


def miles(decimales: int = 0) -> FuncFormatter:
    """Formato mexicano: coma de miles, punto decimal."""
    return FuncFormatter(lambda v, _: f"{v:,.{decimales}f}")


def con_signo(decimales: int = 0) -> FuncFormatter:
    """Para variaciones: signo menos tipográfico (−) y + en positivos."""
    def f(v, _):
        if abs(v) < 1e-9:
            return "0"
        return f"{'−' if v < 0 else '+'}{abs(v):,.{decimales}f}"
    return FuncFormatter(f)


def lienzo(
    titulo: str,
    unidad: str,
    fuente: str,
    nota: str | None = None,
    alto_in: float = 4.2,
    izq_in: float = 0.45,
    der_in: float = 0.25,
):
    """Figura del ancho de página con título, unidad y pie ya colocados.

    Los márgenes se fijan en pulgadas para que el encabezado y el pie no dependan del
    alto de la gráfica. Devuelve (fig, ax).
    """
    fig = plt.figure(figsize=(ANCHO_IN, alto_in))
    n_titulo = titulo.count("\n") + 1
    n_pie = 1 + (nota.count("\n") + 1 if nota else 0)
    arriba_in = 0.30 + 0.24 * n_titulo + 0.22
    abajo_in = 0.35 + 0.16 * n_pie
    ax = fig.add_axes(
        [izq_in / ANCHO_IN, abajo_in / alto_in,
         1 - (izq_in + der_in) / ANCHO_IN, 1 - (arriba_in + abajo_in) / alto_in]
    )
    y = lambda pulgadas: 1 - pulgadas / alto_in  # noqa: E731
    fig.text(0, 1, titulo, ha="left", va="top", fontsize=13, fontweight="semibold",
             color=TEXTO, linespacing=1.2)
    fig.text(0, y(0.24 * n_titulo + 0.08), f"({unidad})", ha="left", va="top",
             fontsize=9.5, color=TEXTO_SECUNDARIO)
    texto = f"Fuente: {fuente}"
    if nota:
        texto += f"\nNota: {nota}"
    fig.text(0, 0, texto, ha="left", va="bottom", fontsize=7.5, color=TEXTO_SECUNDARIO,
             linespacing=1.45)
    return fig, ax


def guardar(fig, nombre: str) -> list[Path]:
    """Guarda SVG y PNG (300 ppp) con el mismo nombre en figures/."""
    FIGURES.mkdir(parents=True, exist_ok=True)
    rutas = [FIGURES / f"{nombre}.svg", FIGURES / f"{nombre}.png"]
    for ruta in rutas:
        meta = {"Date": None} if ruta.suffix == ".svg" else {}
        fig.savefig(ruta, bbox_inches="tight", pad_inches=0.15, metadata=meta)
    plt.close(fig)
    return rutas
