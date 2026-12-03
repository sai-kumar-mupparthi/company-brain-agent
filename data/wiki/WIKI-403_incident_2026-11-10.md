# Incident 2026-11-10: Care-plan service outage (WIKI-403)
- Impact: 503 errors on the care-plan service for 47 minutes, affecting Cedar Valley Hospital (TKT-2007).
- Root cause: database connection pool exhausted after a config change.
- Fix: rolled back config; added a pool-size alert.
- Follow-up: load test before any connection-pool change.
