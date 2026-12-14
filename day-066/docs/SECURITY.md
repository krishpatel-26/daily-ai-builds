# Security and operational boundaries

The HTTP server binds to 127.0.0.1 and is intended for a single developer workstation. POST requests have a 500 KB declared-size cap, but this is not sufficient hardening for external or multi-user access.

There is no authentication, authorization, TLS, rate limiting, persistent audit log, sandbox, resource quota, or hardened request schema. Do not expose the server to the internet or upload secrets.

QueuePilot outputs are advisory plans and must not be connected to live actuators. CitationGuard's content patterns do not secure an LLM against prompt injection; treat all source documents as untrusted data.
