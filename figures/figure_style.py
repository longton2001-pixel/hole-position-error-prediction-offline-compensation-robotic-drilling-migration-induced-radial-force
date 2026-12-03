"""Fonts, print dimensions, series styles, and export settings."""

from pathlib import Path

import matplotlib as mpl
from matplotlib import font_manager


FIGURE_DIR = Path(__file__).resolve().parents[1] / "generated"
TEXT_WIDTH_MM = 146
PNG_DPI = 600
SINGLE_COLUMN_MM = 88.9
DOUBLE_COLUMN_MM = 182.0
FIG02_STEP_HEADING_PT = 10.8 * TEXT_WIDTH_MM / DOUBLE_COLUMN_MM
TMECH_FORMATS = ("eps", "pdf", "svg", "png")
PAPER_INK = "#000000"

AXIAL_THRUST_BLUE = "#216691"
RADIAL_REACTION_RED = "#A93032"
LATERAL_MOTION_ORANGE = "#B85D12"

# Use consistent color and marker pairs for each robot configuration.
POSE_STYLES = {
    1: {"color": "#2274A5", "marker": "o"},
    2: {"color": "#C56B26", "marker": "s"},
    3: {"color": "#32865D", "marker": "^"},
    4: {"color": "#9C4A75", "marker": "D"},
    5: {"color": "#626C76", "marker": "v"},
    6: {"color": "#7659A5", "marker": "P"},
}

# Use one series style for each hole-center prediction method.
METHOD_STYLES = {
    "CMM": {"color": PAPER_INK, "marker": "o", "linestyle": "-"},
    "M1": {"color": "#8DB3D3", "marker": "s", "linestyle": "--"},
    "M2": {"color": "#9290BA", "marker": "D", "linestyle": "-."},
    "M3": {"color": "#258A83", "marker": "^", "linestyle": "-"},
}


def solid_marker(color, marker):
    return dict(color=color, marker=marker, markerfacecolor=color,
                markeredgecolor="none", markeredgewidth=0)

# Distinguish configurations by marker shape and fill in print.
TMECH_POSE_STYLES = {
    pose: {
        "color": color, "marker": POSE_STYLES[pose]["marker"], "markersize": size,
        "markerfacecolor": color if filled else "none",
        "markeredgecolor": "white" if filled else color,
        "markeredgewidth": 0.45 if filled else 0.85,
    }
    for pose, (color, filled, size) in {
        1: ("#245E88", True, 4.7), 2: ("#AE542B", False, 4.1),
        3: ("#217568", True, 5.4), 4: ("#775477", False, 4.0),
        5: ("#535B62", True, 5.3), 6: ("#524785", False, 4.8),
    }.items()
}
TMECH_EQUALITY_LINE = {
    "color": "#656A70", "linewidth": 0.8, "linestyle": (0, (4.5, 3)),
    "marker": "", "zorder": 1,
}

# Use markers for individual holes and lines for condition means.
TMECH_FORCE_SERIES = {
    "observed": {
        "label": "Measured (per hole)", "color": "#294551", "linestyle": "none",
        "marker": "o", "markersize": 3.3, "markerfacecolor": "white",
        "markeredgecolor": "#294551", "markeredgewidth": 0.72,
    },
    "pred": {
        "label": "Predicted (per hole)", "color": "#A46B54", "linestyle": "none",
        "marker": "_", "markersize": 2.9, "markeredgewidth": 0.76,
    },
    "pred_mean": {
        "label": "Predicted mean (3 holes)", "color": "#A0492C", "linestyle": "-",
        "linewidth": 1.2, "marker": "D", "markersize": 2.75,
        "markerfacecolor": "#A0492C", "markeredgecolor": "#A0492C", "markeredgewidth": 0.35,
    },
}

REFERENCE_LINE = {
    "color": "#626A71", "linewidth": 0.85, "linestyle": (0, (4, 3)),
    "marker": "", "zorder": 1,
}
NOTE_STYLE = {"fontsize": 8, "color": "#4B5258"}


def figure_size(height_mm=83, width_mm=TEXT_WIDTH_MM):
    """Convert print dimensions in millimeters to inches."""
    return width_mm / 25.4, height_mm / 25.4


def paper_style(*, tmech=False):
    """Return a Matplotlib style context for the manuscript figures."""
    installed = {font.name for font in font_manager.fontManager.ttflist}
    if tmech:
        preferred = ("Arial", "Liberation Sans", "Microsoft YaHei", "Noto Sans CJK SC", "DejaVu Sans")
    else:
        preferred = (
            "Times New Roman", "Liberation Serif", "SimSun", "Noto Serif CJK SC",
            "Source Han Serif SC", "STSong", "Microsoft YaHei", "DejaVu Serif",
        )
    families = [name for name in preferred if name in installed]
    ink = PAPER_INK if tmech else "#25292C"
    settings = {
        "font.family": families,
        "font.size": 9,
        "mathtext.fontset": "stix",
        "figure.figsize": figure_size(),
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
        "savefig.bbox": None,
        "savefig.transparent": False,
        "text.color": ink,
        "axes.labelcolor": ink,
        "xtick.color": ink,
        "ytick.color": ink,
        "axes.edgecolor": ink,
        "axes.linewidth": 0.7,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.axisbelow": True,
        "axes.grid": True,
        "axes.grid.axis": "y",
        "grid.color": "#DEE1E4",
        "grid.linewidth": 0.45,
        "grid.linestyle": "-",
        "axes.titlesize": 10,
        "axes.titlelocation": "left",
        "axes.titlepad": 5,
        "axes.labelsize": 9,
        "axes.labelpad": 3,
        "axes.unicode_minus": True,
        "xtick.labelsize": 8,
        "ytick.labelsize": 8,
        "xtick.direction": "out",
        "ytick.direction": "out",
        "xtick.major.size": 3,
        "ytick.major.size": 3,
        "xtick.major.width": 0.7,
        "ytick.major.width": 0.7,
        "lines.linewidth": 1.25,
        "lines.markersize": 4.4,
        "lines.markeredgewidth": 0.75,
        "axes.prop_cycle": mpl.cycler(
            color=[style["color"] for style in POSE_STYLES.values()],
            marker=[style["marker"] for style in POSE_STYLES.values()],
        ),
        "legend.fontsize": 8,
        "legend.frameon": False,
        "legend.handlelength": 2,
        "legend.handletextpad": 0.5,
        "legend.columnspacing": 1.5,
        "errorbar.capsize": 2,
        "pdf.fonttype": 42,
        "svg.fonttype": "path",
        "savefig.dpi": PNG_DPI,
    }
    if tmech:
        settings.update({
            "figure.figsize": figure_size(height_mm=62, width_mm=SINGLE_COLUMN_MM),
            "axes.grid": False,
            "axes.spines.top": True, "axes.spines.right": True,
            "axes.linewidth": 0.6, "axes.labelsize": 9.5, "axes.titlesize": 9.5,
            "xtick.direction": "in", "ytick.direction": "in",
            "xtick.major.width": 0.6, "ytick.major.width": 0.6,
            "xtick.labelsize": 9, "ytick.labelsize": 9,
            "xtick.major.pad": 3, "ytick.major.pad": 3,
            "lines.linewidth": 1.15, "lines.markersize": 4.6,
            "axes.prop_cycle": mpl.cycler(
                color=[style["color"] for style in TMECH_POSE_STYLES.values()],
                marker=[style["marker"] for style in TMECH_POSE_STYLES.values()],
            ),
            "legend.fontsize": 9, "legend.handletextpad": 0.45,
            "legend.columnspacing": 1.5, "legend.handlelength": 1.6,
            "ps.fonttype": 42, "svg.fonttype": "none",
        })
    return mpl.rc_context(settings)


def save_figure(fig, stem, *, formats=("svg", "pdf", "png")):
    """Save the figure in each requested format using the same canvas."""
    FIGURE_DIR.mkdir(exist_ok=True)
    for extension in formats:
        path = FIGURE_DIR / f"{stem}.{extension}"
        fig.savefig(path)
        print(path)


METHODS = ("M1", "M2", "M3")


def panel_label(fig, x, y, label):
    fig.text(x, y, label, ha="center", va="center", fontsize=8, family="Times New Roman")
