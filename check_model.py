"""Verify the Figure 4 predictions from the archived per-revolution inputs."""
from pathlib import Path

import numpy as np
import pandas as pd

from radial_model import trajectory, terminal

DATA = Path(__file__).resolve().parent / "data"


def main():
    holes = pd.read_csv(DATA / "validation.csv", float_precision="round_trip")
    fits = pd.read_csv(DATA / "figure_fit_parameters.csv").set_index("holdout")
    with np.load(DATA / "validation_inputs.npz", allow_pickle=False) as archive:
        inputs = dict(archive)
    assert len(inputs["offsets"]) == len(holes) + 1
    assert len(inputs["K"]) == len(holes)
    pose_by_turn = np.repeat(holes.pose.to_numpy(), np.diff(inputs["offsets"]))
    forces = np.empty((len(inputs["T"]), 2))
    for pose in sorted(holes.pose.unique()):
        rows = holes.pose.eq(pose).to_numpy()
        turns = pose_by_turn == pose
        fit = fits.loc[pose]
        params = np.array([100 * fit.mu, fit.a, fit.b])
        offsets = np.r_[0, np.cumsum(np.diff(inputs["offsets"])[rows])]
        forces[turns] = trajectory(params, inputs["K"][rows], inputs["b4"][rows],
                                  inputs["C6"][rows], offsets, inputs["T"][turns],
                                  inputs["z"][turns], inputs["T_contact"][rows],
                                  inputs["feed_rev"][rows])
    predicted = terminal(forces, inputs)
    measured = holes[["pred_Fx_N", "pred_Fy_N"]].to_numpy()
    np.testing.assert_allclose(predicted, measured, rtol=0, atol=.01)
    compliance = inputs["C"]
    thrust_only = compliance[:, :2, 2] * holes.T_N.to_numpy()[:, None]
    measured_radial = holes[["observed_Fx_N", "observed_Fy_N"]].to_numpy()
    for method, radial in (("M1", np.zeros_like(predicted)), ("M2", measured_radial),
                           ("M3", predicted)):
        center = thrust_only + np.einsum("nij,nj->ni", compliance[:, :2, :2], radial)
        np.testing.assert_allclose(center, holes[[f"{method}_x", f"{method}_y"]],
                                   rtol=0, atol=1e-8)
    print(f"Verified {len(holes)} force and hole-center predictions for Figures 4–6")


if __name__ == "__main__":
    main()
