# Software and deployment security

The Python HTTP service binds to 127.0.0.1 and is intended for one local developer. Its request size cap and basic exception handling are not production hardening.

There is no authentication, user permissions, persistent event log, API rate limiting, secure controller protocol, input schema enforcement for all nested objects or TLS.

Use only synthetic or approved nonconfidential data for demonstration. Industrial controller access must be designed and reviewed separately.
