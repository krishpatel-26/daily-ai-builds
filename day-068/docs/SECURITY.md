# Security considerations

This research application binds to 127.0.0.1 only. It has a 500 KB request-size cap based on Content-Length and accepts JSON payloads for API operations.

It is not hardened for internet exposure. No authentication, RBAC, TLS, audit persistence, schema validation of every field, request throttling or malicious-payload isolation is implemented.

Do not connect BufferSim to physical actuators or production controls. Do not send confidential industrial documents or secrets to this local demo without an appropriate security assessment.
