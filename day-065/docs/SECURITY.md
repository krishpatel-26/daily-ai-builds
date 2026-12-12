# Security notes

The demo intentionally listens on 127.0.0.1, not a network interface. API POST payloads are capped at 500,000 declared bytes, parsed as JSON, and common validation errors produce 400 responses.

The app is not hardened for untrusted multi-user deployment: no authentication, authorization, rate limiting, audit persistence, CSRF safeguards, TLS termination, or production-grade request schema enforcement.

Do not place confidential company documents or credentials in the sample datasets. Never connect this demonstration program to physical CNC, PLC, or robot interfaces. Review the code before using it outside a local development environment.
