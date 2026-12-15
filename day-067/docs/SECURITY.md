# Security notes

The demo runs on 127.0.0.1 only. HTTP POST requests are bounded by the declared Content-Length, capped at 500 KB, and interpreted as JSON. No networking to robot controllers or CNC machines is implemented.

This is not hardened software: it lacks authentication, authorization, TLS, CSRF defenses, API rate limits, schemas for every nested object, persistent logs, and formal threat modeling. Do not expose it to public networks, upload confidential engineering drawings or use it as an approved safety component.
