# Hole Position Error Prediction and Offline Compensation in Robotic Drilling via Migration-Induced Radial Force Modeling

This repository contains the code accompanying the paper *Hole Position Error Prediction and Offline Compensation in Robotic Drilling via Migration-Induced Radial Force Modeling*. The study examines how lateral drill-tip migration generates radial forces and shifts the hole center during robotic drilling.

The model in `radial_model.py` computes radial forces revolution by revolution from the axial thrust history, feed, and robot compliance. The repository also includes processed experimental data and scripts for reproducing the analysis.

## Usage

Use Python 3.11.

```sh
python -m pip install -r requirements.txt
python reproduce.py
```

`reproduce.py` writes the plots to `generated/`. To run `check_model.py`, also provide `data/figure_fit_parameters.csv` and `data/validation_inputs.npz`.

## Experimental setup

| Robotic drilling and force acquisition | Hole-center measurement |
| --- | --- |
| <img src="experimental_setup/drilling.jpg" width="320" alt="Robot, spindle, workpiece fixture, and dynamometer"> | <img src="experimental_setup/cmm.jpg" width="320" alt="Coordinate measuring machine measuring a drilled hole"> |
