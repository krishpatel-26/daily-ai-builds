# Safety and software security boundaries

ShiftFlow generates speculative engineering capacity calculations; do not present them as guaranteed factory output or actual machine efficiency.

SensorVote is explicitly **not** a protective function. It must not be used to disable guards, trigger emergency stop, select a welding trajectory, authorize robot motion or implement a safety-rated interlock.

The HTTP server binds to localhost and has only basic request-size handling. It does not implement authentication, RBAC, TLS, rate limiting, fieldbus security or production-grade request schema validation. Do not upload sensitive production data or expose it over the internet.
