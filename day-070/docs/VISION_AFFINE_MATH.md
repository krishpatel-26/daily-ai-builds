# Affine calibration method

For input pixel coordinates (u,v), output workspace coordinates (x,y) are modeled by:
x = a*u + b*v + c
y = d*u + e*v + f

There are six unknown coefficients. Each measured correspondence supplies two linear equations. At least three non-collinear correspondences are required.

The least-squares fit solves (AᵀA)β=Aᵀy using Gaussian elimination and partial pivoting. It refuses degenerate calibration matrices rather than fabricating an answer.

The model can represent scale, rotation, translation and shear. It does **not** correct optical distortion, perspective depth variation, nonplanarity, or lens-calibration errors.

Input points are assumed correctly matched and their world coordinates are in millimetres. Poorly distributed points or unverified references will degrade measurement reliability.
