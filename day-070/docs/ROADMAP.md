# Roadmap (not yet implemented)

VisionGauge:
- Read real images and extract features with documented detection confidence.
- Add full camera intrinsics and lens distortion calibration.
- Support planar homographies and fixture pose verification.
- Benchmark metrology repeatability with physically traceable targets.

FaultTrace:
- Parse actual exported PLC and robot logs.
- Align multiple controller clocks and deduplicate log retransmissions.
- Build fault trees with explicit assumptions and annotated evidence.
- Compare hypotheses against known-resolved incidents.

Platform:
- Access control, persistent project history, downloadable reports, unit metadata, and CI.
