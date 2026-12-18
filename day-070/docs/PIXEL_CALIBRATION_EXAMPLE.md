# Synthetic calibration example

Example point correspondences:
pixel (100,100) → world (10,20) mm;
pixel (300,100) → world (30,20) mm;
pixel (100,300) → world (10,40) mm;
pixel (300,300) → world (30,40) mm;
pixel (200,200) → world (20,30) mm.

The ideal mapping is x=0.1*u, y=0.1*v + 10 mm, which represents a 0.1 mm/pixel linear scale with a vertical translation in world coordinates.

The distance between pixels (100,100) and (300,100) is 20 mm in the example coordinate mapping. A 20 mm target and ±0.25 mm tolerance therefore passes in the model.

No real optical image or part dimensions were measured.
