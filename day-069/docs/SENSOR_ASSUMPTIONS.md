# Sensor assumptions and limitations

The prototype accepts synthetic booleans and confidence scores. It does not integrate a physical laser, photoelectric sensor, inductive switch or machine-vision camera.

Real sensor selection requires verified target material, bracket size and location, background geometry, mounting envelope, sensing range, repeatability, environmental resistance, electrical compatibility and cleaning/maintenance conditions.

Sensors can fail stuck-on, stuck-off, masked or disconnected. The simulation's `sensor_healthy` boolean is supplied externally; it is not an independent health diagnosis.

Collision risk must be controlled through a separately validated safety architecture; ordinary part detection is not a safety-rated protective measure.
