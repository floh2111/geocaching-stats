# Geocaching Stats for Home Assistant

Open-source custom integration (work in progress, untested). Read-only access to your own
Geocaching account via the official Geocaching API (OAuth2).

**Status:** Skeleton only. Requires approved Geocaching API partner access
(application submitted 2026-12-07). Endpoints and field names must be verified against the real API.

## Planned
- Account sensors: finds, hides, favorite points, awarded favorite points, souvenirs
- Per own cache: favorite points, finds, DNFs, latest log
- Notifications for new logs/DNFs
- Long-term statistics (finds per month/year) for dashboards
- Low load: hourly polling, own data only

## Install (later, via HACS custom repository)
Copy `custom_components/geocaching_stats` to your Home Assistant config, add application
credentials (client ID/secret from the Geocaching API program) and set up the integration.

Not affiliated with Geocaching / Groundspeak.
