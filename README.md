# Migration-Induced Radial Forces in Robotic Drilling

This repository contains the code accompanying the paper *Migration-Induced Radial Forces in Robotic Drilling*. The study examines how lateral drill-tip migration generates radial forces and shifts the hole center during robotic drilling.

The model in `radial_model.py` computes radial forces revolution by revolution from the axial thrust history, feed, and robot compliance. The repository also includes processed experimental data and scripts for reproducing the analysis.

## Usage

Use Python 3.11.

```sh
python -m pip install -r requirements.txt
python check_model.py
python reproduce.py
```

`check_model.py` verifies the predicted forces and hole centers. `reproduce.py` writes the plots to `generated/`.

## Experimental setup

| Robotic drilling and force acquisition | Hole-center measurement |
| --- | --- |
| <img src="experimental_setup/drilling.jpg" width="320" alt="Robot, spindle, workpiece fixture, and dynamometer"> | <img src="experimental_setup/cmm.jpg" width="320" alt="Coordinate measuring machine measuring a drilled hole"> |
