# UnitGuard conversion method

Every supported unit has an associated dimension, canonical base unit and multiplicative conversion factor. To convert from A to B, calculate input × A_factor / B_factor, using Decimal arithmetic.

Supported dimensions include length, mass, time, force, moment and pressure. Example: 500 mm = 0.5 m; 5 bar = 0.5 MPa; 6000 g = 6 kg.

Temperature, energy, flow, angular velocity, tool acceleration and compound expressions are intentionally absent. These may need affine transforms or separate dimensional parsing and should not be approximated with the current factor-only algorithm.
