# Engineering safety and security boundaries

AMR MissionLab is a numerical feasibility worksheet, not a navigation controller. Its outputs cannot be used to certify payload, braking, safe speed, collision avoidance, protective separation or pedestrian safety.

InterlockProof is explicitly **not safety-related control software**. It does not implement protective interlocks, certified stop functions, watchdogs, safety PLC logic or machinery emergency stop.

Both tools use synthetic inputs and run as an unauthenticated localhost demo. Do not expose the service to public networks, upload confidential client files, or connect any outputs to physical actuators or machinery.
