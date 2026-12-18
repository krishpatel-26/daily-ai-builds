# Measurement accuracy and uncertainty

VisionGauge reports in-sample residual RMSE from supplied pixel/world correspondences. An excellent fit on those points does not prove accuracy on unseen parts.

The endpoint transforms two pixel points into the workspace and reports Euclidean distance and deviation relative to a user-supplied target value. A boolean tolerance check indicates only whether this mathematical distance is within the specified band.

Actual measurement qualification needs traceable reference artefacts, an independent calibration set, camera stabilization, fixed lighting, proper optics, repeatability/reproducibility studies, resolution limits, lens distortion and temperature assessment.

Never treat this proof of concept as evidence of industrial inspection acceptance or calibrated metrology capability.
