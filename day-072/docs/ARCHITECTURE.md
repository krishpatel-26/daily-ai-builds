# Architecture

Two separate deterministic Python engines are served through the standard-library ThreadingHTTPServer on localhost.

AMR MissionLab models a mission as an ordered list of 2D waypoints and a set of battery/payload/speed assumptions. InterlockProof processes an offline list of timestamped signal values and audits a separate, structured I/O mapping.

The browser interface requests JSON from GET /api/demo and POST endpoints. No robot middleware, CAN bus, Modbus, ROS 2 bridge, navigation stack, PLC driver, camera driver, database, cloud API, or actuator command exists. The system is a research demonstration.
