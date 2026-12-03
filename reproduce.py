import argparse
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
sys.path.insert(0, str(ROOT / "figures"))

from figure_style import METHODS, paper_style
from plot_fig04 import figure4
from plot_fig05_06 import column_figure, rmse_figure, TIMES_STYLE

CELL = ["pose", "feed_mm_min"]
XY = [f"{name}_{axis}" for name in ("CMM", *METHODS) for axis in ("x", "y")]


def validation():
    holes = pd.read_csv(DATA / "validation.csv", float_precision="round_trip")
    expected = pd.MultiIndex.from_product([range(1, 5), range(200, 1201, 200)], names=CELL)
    counts = holes.groupby(CELL).size()
    assert counts.index.equals(expected) and counts.eq(3).all()
    force = {}
    for axis in ("x", "y"):
        error = holes[f"pred_F{axis}_N"] - holes[f"observed_F{axis}_N"]
        force[axis] = np.sqrt(np.square(error).mean())
    np.testing.assert_allclose([force["x"], force["y"], np.hypot(*force.values())],
                               [13.34, 14.39, 19.63], rtol=0, atol=.005)
    squared = pd.DataFrame(index=holes.index)
    cmm = holes[["CMM_x", "CMM_y"]].to_numpy()
    for method in METHODS:
        prediction = holes[[f"{method}_x", f"{method}_y"]].to_numpy()
        squared[method] = np.square(prediction - cmm).sum(axis=1)
    condition_rmse = np.sqrt(squared.groupby([holes[c] for c in CELL]).mean())
    centers = holes.groupby(CELL)[XY].mean()
    mean_rmse = condition_rmse.groupby(level="pose").mean()
    mean_rmse.loc[0] = condition_rmse.mean()
    np.testing.assert_allclose(mean_rmse.loc[0], [.214, .124, .143], rtol=0, atol=.0005)
    return holes, force, mean_rmse, centers


def save(figure, output, stem):
    figure.savefig(output / f"{stem}.pdf")
    plt.close(figure)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "generated")
    args = parser.parse_args()
    output = args.output
    output.mkdir(parents=True, exist_ok=True)
    holes, force, rmse, centers = validation()
    with paper_style(tmech=True), plt.rc_context({"font.family": "Times New Roman"}):
        save(figure4(holes, force), output, "Fig04_radial_force")
        save(rmse_figure(rmse), output, "Fig05_hole_center_RMSE")
        with plt.rc_context(TIMES_STYLE):
            save(column_figure(centers), output, "Fig06_hole_center_offsets")
    print(f"Figures 4–6: {output}")


if __name__ == "__main__":
    main()
