# Current scope and limitations

VisionGauge: planar linear affine transformation, no raw camera acquisition, no object segmentation, no image-based point detection, no lens distortion parameters, no 3D extrinsics, no propagated measurement uncertainty.

FaultTrace: manually supplied synthetic alarm stream, hardcoded small severity dictionary, basic grouping by timestamps, no live PLC access, no automatically inferred physical causation, no probabilistic failure analysis.

Both engines are deterministic examples without trained machine learning or paid APIs. All provided data are illustrative.
