# Security and safety

The application binds to 127.0.0.1, does not access the network outside of a local browser, and has no device-control endpoints. Its HTTP API has a declared-body size cap but is not hardened against arbitrary untrusted clients.

There is no authentication, TLS, request throttling, security logging, persistent permissions, or full schema validation. Do not expose this development server publicly.

Do not use the application for machine stop decisions, personnel protection, safety-rated process interlocks, certified dimensional acceptance or equipment commissioning without an appropriate independent industrial engineering process.
