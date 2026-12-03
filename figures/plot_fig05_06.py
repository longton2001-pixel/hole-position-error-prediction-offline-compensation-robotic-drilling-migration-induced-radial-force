"""Plot hole-center RMSE and condition-mean trajectories for Figures 5 and 6."""


import numpy as np

from figure_style import METHODS, panel_label
from figure_style import (
    DOUBLE_COLUMN_MM, FIGURE_DIR, METHOD_STYLES, PAPER_INK, SINGLE_COLUMN_MM, TMECH_FORMATS,
    figure_size, paper_style, save_figure, solid_marker,
)
from matplotlib import pyplot as plt
from matplotlib.ticker import FuncFormatter, MultipleLocator


RMSE_STEM = "Fig05_TMECH_hole_center_RMSE"
RMSE_WIDTH_MM, RMSE_HEIGHT_MM = 89.0, 49.0
CENTERS_STEM = "Fig06_TMECH_mean_hole_center_offsets"
CENTERS_HEIGHT_MM = 81.0
PANEL_WIDTH_MM, PANEL_HEIGHT_MM = 34., 24.
FIGURE_FONT = "Times New Roman"
TIMES_STYLE = {
    "font.family": FIGURE_FONT,
    "mathtext.fontset": "custom",
    "mathtext.rm": FIGURE_FONT,
    "mathtext.it": f"{FIGURE_FONT}:italic",
    "mathtext.bf": f"{FIGURE_FONT}:bold",
    "mathtext.cal": f"{FIGURE_FONT}:italic",
    "mathtext.fallback": None,
}
# Original B viewports: (left, bottom, width, height) in print mm, X limits, lower Y limit, tick steps.
CENTER_VIEWS = (
    ((15.5, 84.2, 66, 51), (-.038, .312), -.015, (.05, .05)),
    ((93, 84.2, 85, 51), (-.035, 1.065), -.33, (.20, .20)),
    ((15.5, 15, 66, 55), (-.86, .52), -.04, (.20, .20)),
    ((93, 15, 85, 55), (-2.07, .08), -.18, (.50, .25)),
)
POSES = (1, 2, 3, 4)
FEEDS = (200, 400, 600, 800, 1000, 1200)


@plt.rc_context({"font.family": "Times New Roman"})
def rmse_figure(mean_rmse):
    width, height = RMSE_WIDTH_MM, RMSE_HEIGHT_MM
    fig, ax = plt.subplots(figsize=figure_size(height, width))
    fig.subplots_adjust(left=12.8/width, right=1-1.7/width, bottom=6.8/height, top=1-3.1/height)
    centers = np.array([0, 1, 2, 3, 4.27])
    spacing, bar_width = .275, .252
    ax.set(xlim=(-.57, 4.97), ylim=(0, .4))
    ax.set_ylabel("Hole-center prediction RMSE (mm)", fontsize=8.3, ha="center", va="center")
    ax.yaxis.set_label_coords(2.6/width, .5, transform=fig.transFigure)
    ax.set_xticks(centers, labels=[f"V-{p}" for p in POSES] + ["Mean"])
    ax.yaxis.set_major_locator(MultipleLocator(.1))
    ax.tick_params(axis="x", length=0, pad=3, labelsize=8.2)
    ax.tick_params(axis="y", which="both", direction="out", length=2.4, pad=2.1, width=.44, labelsize=8)
    for spine in ax.spines.values():
        spine.set(visible=True, edgecolor=PAPER_INK, linewidth=.50)
    ax.grid(axis="y", which="major", color="#DFDFDF", linewidth=.34, linestyle=(0, (2.4, 3.9)))
    ax.set_axisbelow(True)
    ax.axvline((centers[-2]+centers[-1])/2, ymax=.51, color="#A6A6A6", linewidth=.45,
               linestyle=(0, (2.2, 2.6)), marker="", zorder=0)

    for j, method in enumerate(METHODS):
        values = mean_rmse.loc[[*POSES, 0], method].to_numpy()
        x = centers + (j-1)*spacing
        bars = ax.bar(x, values, width=bar_width, facecolor=METHOD_STYLES[method]["color"],
                      edgecolor=PAPER_INK, linewidth=.30, label=method, zorder=2)
        for pose, bar in zip((*POSES, 0), bars):
            bar.set_gid(f"rmse-{pose}-{method}")
        # The short Mean bars are close in height. Stagger their labels and lead each back to its tip.
        label_offset = ((0, 2.2), (5.4, 7.7), (-1.0, 12.7))[j]
        tip_x = x[-1] + bar_width/2 if method == "M3" else x[-1]
        leader = dict(arrowstyle="-", color="#808080", linewidth=.38, relpos=(.58, 0),
                      shrinkA=.8, shrinkB=.5) if j else None
        ax.annotate(f"{values[-1]:.3f}", (tip_x, values[-1]), xytext=label_offset,
                    textcoords="offset points", ha="center", va="bottom", fontsize=7.8,
                    bbox=dict(boxstyle="square,pad=0.05", facecolor="white", edgecolor="none"),
                    arrowprops=leader, gid=f"mean-value-{method}")

    ax.legend(loc="upper left", bbox_to_anchor=(.035, .966), ncol=3, fontsize=8,
              borderaxespad=0, borderpad=.12, columnspacing=1.15, handlelength=1.23,
              handleheight=.76, handletextpad=.45, frameon=False)
    return fig


def plot_center_tracks(ax, means, prefix, *, scale=1.0):
    for series, size, width, order in (("CMM", 2.9, .75, 5), ("M1", 3.2, .82, 2),
                                       ("M2", 3.2, .80, 3), ("M3", 3.6, .88, 4)):
        style = METHOD_STYLES[series]
        ax.plot(means[f"{series}_x"], means[f"{series}_y"],
                **solid_marker(style["color"], style["marker"]), linestyle=style["linestyle"],
                markersize=size*scale, linewidth=width*scale, zorder=order, label=series,
                gid=f"{prefix}-{series}")


def column_figure(group_means, *, single_column=True):
    """Compose the manuscript grid or the earlier four-panel strip using identical data windows."""
    width, height, columns = ((SINGLE_COLUMN_MM, CENTERS_HEIGHT_MM, 2) if single_column
                              else (DOUBLE_COLUMN_MM, 47., 4))
    left, right, bottom = 11., 2., 14.
    pitch = (width-left-right-PANEL_WIDTH_MM)/(columns-1)
    tick_steps = ((.10, .10), (.25, .20), (.40, .50), (.50, .50))
    endpoint_offsets = (((4, -1), (3, 4)), ((0, -9), (0, -9)),
                        ((-5, -2), (-9, 0)), ((-7, -3), (4, 9)))
    views = []
    for i, (view, steps) in enumerate(zip(CENTER_VIEWS, tick_steps)):
        (_, _, original_w, original_h), (xmin, xmax), ymin, _ = view
        dx = xmax-xmin
        dy = dx*original_h/original_w
        units_per_mm = max(dx/PANEL_WIDTH_MM, dy/PANEL_HEIGHT_MM)
        pad_x = max(0., PANEL_WIDTH_MM*units_per_mm-dx)/2
        pad_y = max(0., PANEL_HEIGHT_MM*units_per_mm-dy)/2
        x = left + (i % columns)*pitch
        y = height-8.-PANEL_HEIGHT_MM if single_column and i < columns else bottom
        box = (x, y, PANEL_WIDTH_MM, PANEL_HEIGHT_MM)
        views.append((box, (xmin-pad_x, xmax+pad_x), ymin-pad_y, steps))
    return centers_at_print_size(group_means, width, height, views, endpoint_offsets,
                                 small_panels=True, show_pose_names=not single_column)


def centers_at_print_size(group_means, width, height, views, endpoint_offsets, *,
                          small_panels=False, show_pose_names=True):
    """Draw the same four condition-mean panels at their specified final print dimensions."""
    fig = plt.figure(figsize=figure_size(height, width))
    line_scale = .85 if small_panels else 1.0
    for i, (pose, (frame, xlim, ymin, steps), offsets) in enumerate(zip(POSES, views, endpoint_offsets)):
        left, bottom, panel_w, panel_h = frame
        ylim = (ymin, ymin + np.ptp(xlim)*panel_h/panel_w)
        ax = fig.add_axes([left/width, bottom/height, panel_w/width, panel_h/height])
        ax.set(xlim=xlim, ylim=ylim, aspect="equal", gid=f"centers-V{pose}")
        ax.xaxis.set_major_locator(MultipleLocator(steps[0]))
        ax.yaxis.set_major_locator(MultipleLocator(steps[1]))
        if small_panels:
            for axis in (ax.xaxis, ax.yaxis):
                axis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:g}".replace("-", "−")))
        ax.spines[:].set_linewidth(.52)
        ax.tick_params(direction="out", length=2.0, width=.48, pad=2.1, labelsize=8)
        for line in (ax.axhline, ax.axvline):
            line(0, color="#ADADAD", linewidth=.45, linestyle=(0, (3, 3)), marker="", zorder=0)
        ax.plot(0, 0, marker="x", markersize=4.7*line_scale, markeredgewidth=.75*line_scale, color=PAPER_INK,
                linestyle="none", label="Nominal center", gid=f"nominal-V{pose}", zorder=6)

        means = group_means.loc[pose].loc[list(FEEDS)]
        for axis, (lo, hi) in (("x", xlim), ("y", ylim)):
            values = means[[f"{m}_{axis}" for m in ("CMM", *METHODS)]].to_numpy()
            if not (lo <= min(0, values.min()) and max(0, values.max()) <= hi):
                raise ValueError(f"V-{pose}: the {axis} limits must contain all mean centers and the nominal origin")
        plot_center_tracks(ax, means, f"feed-V{pose}", scale=line_scale)
        for (name, feed), (dx, dy) in zip((("first", FEEDS[0]), ("last", FEEDS[-1])), offsets):
            center = means.loc[feed, ["CMM_x", "CMM_y"]].to_numpy()
            align = "center" if dx == 0 else ("right" if dx < 0 else "left")
            ax.annotate(str(feed), xy=center, xytext=(dx, dy), textcoords="offset points",
                        ha=align, va="center",
                        fontsize=8, arrowprops=dict(arrowstyle="-", color="#777777", linewidth=.45,
                                                   shrinkA=1.3, shrinkB=1.8), gid=f"{name}-feed-V{pose}")
        label = f"({chr(97+i)})"
        if show_pose_names:
            label += f"  V-{pose}"
        panel_label(fig, (left+panel_w/2)/width, (bottom-7.0)/height, label)

    axis_font = 8.5 if small_panels else 9.3
    fig.text(2.0/width, .51, r"$\Delta y$ (mm)", rotation=90, ha="center", va="center", fontsize=axis_font)
    fig.text(.5, 2.6/height, r"$\Delta x$ (mm)", ha="center", va="center", fontsize=axis_font)
    handles, labels = ax.get_legend_handles_labels()
    right, top = (width-2.0, 3.5) if small_panels else (178.0, 4.7)
    fig.legend(handles, labels, loc="center right", bbox_to_anchor=(right/width, (height-top)/height), ncol=5,
               fontsize=8 if small_panels else 8.3, handlelength=1.45 if small_panels else 1.8,
               handletextpad=.45, columnspacing=1.0,
               borderpad=0, borderaxespad=0)
    return fig
