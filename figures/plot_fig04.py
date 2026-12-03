"""Figure 4: force parity plots with a per-pose RMSE chart in each panel."""
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
from matplotlib.lines import Line2D
import numpy as np

from figure_style import DOUBLE_COLUMN_MM, TMECH_EQUALITY_LINE, TMECH_POSE_STYLES, figure_size


POSES = (1, 2, 3, 4)
TICKS = {"x": np.arange(-100, 51, 25), "y": np.arange(-160, 81, 40)}
BAR_BOUNDS = (.031, .641, .458, .328)


def bar_panel(ax, component, errors, overall):
    chart = ax.inset_axes(BAR_BOUNDS, zorder=5)
    chart.set(xticks=[], yticks=[], xlim=(-9.55, 31.75), ylim=(3.72, -1.93))
    for spine in chart.spines.values():
        spine.set_visible(False)
    chart.patch.set(facecolor="none", edgecolor="#777B7E", linewidth=.48,
                    joinstyle="miter", gid=f"rmse-frame-{component}")
    # Fixed gutters keep the values in one column and the bar scale identical in both panels.
    left, right = -7.8, 30.0
    chart.text(left, -1.22, "Overall RMSE", ha="left", va="center", fontsize=8.1)
    chart.text(right, -1.22, f"{overall:.2f} N", ha="right", va="center",
               fontsize=8.7, fontweight="bold", gid=f"rmse-total-{component}")
    for index, pose in enumerate(POSES):
        value = errors[pose]
        color = np.array(to_rgb(TMECH_POSE_STYLES[pose]["color"]))
        bar = chart.barh(index, value, height=.37, left=0, color=color*.83+.17,
                         edgecolor="none", align="center", zorder=2).patches[0]
        bar.set_gid(f"rmse-{component}-V{pose}")
        chart.text(left, index, f"V-{pose}", ha="left", va="center", fontsize=7.5)
        chart.text(right, index, f"{value:.2f}", ha="right", va="center",
                   fontsize=7.5, gid=f"rmse-value-{component}-V{pose}")
    return chart


def figure4(holes, rmse):
    height, side, bottom = 94.0, 74.0, 13.2
    fig = plt.figure(figsize=figure_size(height, DOUBLE_COLUMN_MM))
    axes_and_data = []
    for component, letter, left in (("x", "a", 15.0), ("y", "b", 104.3)):
        ax = fig.add_axes([left/DOUBLE_COLUMN_MM, bottom/height,
                           side/DOUBLE_COLUMN_MM, side/height])
        ticks = TICKS[component]
        limits = (ticks[0], ticks[-1])
        ax.set(xlim=limits, ylim=limits, aspect="equal", xticks=ticks, yticks=ticks)
        ax.set_xlabel(rf"Measured $F_{component}$ (N)", labelpad=2.4)
        ax.set_ylabel(rf"Predicted $F_{component}$ (N)", labelpad=2.4)
        ax.tick_params(length=3, pad=2.5)
        ax.plot(limits, limits, **TMECH_EQUALITY_LINE)
        fields = [f"observed_F{component}_N", f"pred_F{component}_N"]
        errors = {}
        for pose in POSES:
            block = holes.loc[holes.pose.eq(pose), fields].to_numpy()
            assert block.shape == (18, 2)
            observed, predicted = block.T
            errors[pose] = np.sqrt(np.mean((predicted-observed)**2))
            ax.plot(observed, predicted, linestyle="none", gid=f"main-{component}-V{pose}",
                    zorder=3, **TMECH_POSE_STYLES[pose])
        np.testing.assert_allclose(np.sqrt(np.mean(np.square(list(errors.values())))),
                                   rmse[component], rtol=1e-12)
        chart = bar_panel(ax, component, errors, rmse[component])
        tag = fig.text((left+side/2)/DOUBLE_COLUMN_MM, 2.0/height, f"({letter})",
                       ha="center", va="center", family="Times New Roman", fontsize=8)
        axes_and_data.append((ax, chart, fields, errors, tag))

    handles = [Line2D([], [], marker="", linestyle="", label="Robot configuration")]
    handles.extend(Line2D([], [], linestyle="none", label=f"V-{p}", **TMECH_POSE_STYLES[p])
                   for p in POSES)
    handles.append(Line2D([], [], **TMECH_EQUALITY_LINE, label="1:1 line"))
    legend = fig.legend(handles=handles, ncol=len(handles), loc="center",
                        bbox_to_anchor=(.513, 90.7/height), fontsize=9, frameon=False,
                        handlelength=1.45, handletextpad=.36, columnspacing=1.15,
                        borderaxespad=0, borderpad=0)
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    legend_box = legend.get_window_extent(renderer)
    assert legend_box.y1 < fig.bbox.y1 and len(fig.legends) == 1
    for (ax, chart, fields, errors, tag), comp in zip(axes_and_data, ("x", "y")):
        assert abs(ax.bbox.width-ax.bbox.height) < 1e-5 and ax.get_xlim() == ax.get_ylim()
        xy = holes[fields].to_numpy()
        assert np.all((xy > ax.get_xlim()[0]) & (xy < ax.get_xlim()[1]))
        # Check marker boundaries, not just centers, against the inset on the final canvas.
        for p, series, bar in zip(POSES, ax.lines[1:], chart.patches):
            group = holes.loc[holes.pose.eq(p), fields].to_numpy()
            np.testing.assert_array_equal(np.column_stack((series.get_xdata(),series.get_ydata())), group)
            np.testing.assert_allclose(bar.get_width(), errors[p], rtol=1e-12)
            radius = renderer.points_to_pixels(series.get_markersize()/2+.4)
            occluded = chart.bbox.padded(radius)
            assert not any(occluded.contains(x, y) for x, y in ax.transData.transform(group))
        boxes = [label.get_window_extent(renderer) for label in chart.texts]
        for box in boxes:
            assert chart.bbox.contains(box.x0,box.y0) and chart.bbox.contains(box.x1,box.y1)
        gap = renderer.points_to_pixels(1.5)
        assert boxes[0].x1 + gap < boxes[1].x0
        for label, value, bar in zip(boxes[2::2], boxes[3::2], chart.patches):
            bar_box = bar.get_window_extent(renderer)
            assert label.x1 + gap < bar_box.x0 and bar_box.x1 + gap < value.x0
        assert ax.get_legend() is None and ax.bbox.y1 < legend_box.y0
        tag_box = tag.get_window_extent(renderer)
        assert 0 <= tag_box.y0 and tag_box.y1 < ax.xaxis.label.get_window_extent(renderer).y0
        print(comp, "72 holes; per-pose RMSE (N)", [round(errors[p],4) for p in POSES])
    return fig
