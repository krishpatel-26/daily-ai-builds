# Architecture

Day 070 consists of two independent deterministic Python engines, a localhost HTTP service and a no-build browser dashboard.

VisionGauge accepts pixel/world correspondence pairs and solves a six-parameter planar affine transform through normal equations and Gaussian elimination. It returns fitted parameters, residual RMSE, and distance/tolerance screening.

FaultTrace consumes timestamped event records, normalizes known alarm codes and source labels, clusters them by sliding inter-event window, and ranks observed symptoms by configured severity and frequency.

The Python standard-library HTTP service handles JSON input and serves static web assets. It binds to 127.0.0.1 and does not access any plant, camera, device, cloud service, or database.
