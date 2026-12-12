# API reference

Base address: `http://127.0.0.1:4265`.

- `GET /api/health`: status, version, `simulation_only`.
- `GET /api/demo`: evaluated sample stations, a what-if comparison, deliberately blocked handshake, and a sample evidence audit.
- `POST /api/cycle`: station object {name, machining_s, exchange_s, cycles, defects, blocked_s}.
- `POST /api/compare`: {station: {...}, target_exchange_s: 20}.
- `POST /api/handshake`: map of readiness booleans.
- `POST /api/audit`: {expected: [{key,value}], extracted: [{key,value,source}]}.
- `POST /api/claim`: {claim: {source_id,key,value}, sources: [{id,key,value}]}.

Successful responses are JSON, malformed input returns an HTTP 400 where handled. This is a prototype API without authentication; do not expose it on a public interface.
