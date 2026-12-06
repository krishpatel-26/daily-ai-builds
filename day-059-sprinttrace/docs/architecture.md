# Architecture

Browser dashboard → FastAPI → domain functions → SQLite. The dashboard is served by FastAPI at `/`, using same-origin API calls. Business validation belongs in `app/core.py`; SQLite foreign keys are enabled per connection. This is deliberately local and single-user.

## Verification

This describes the Day 059 SprintTrace prototype, unless marked as a proposed enhancement. See the automated tests and README for reproducible local checks.
