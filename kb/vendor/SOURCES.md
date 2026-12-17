# Vendored data

Fetched 2026-12-17 by curl from GitHub at pinned commits.

- EDCD/coriolis-data @ 0db9234b5b9ce8c939ea84133d7ce336eea88e27 (modifications/*.json). Code is MIT; the game data is Frontier Developments IP used under Frontier's non-commercial rules.
- EDCD/FDevIDs @ 87e3d7922bf335ac20006fa4c30717937a359033 (CSV lookup tables of Frontier's internal IDs).

Refresh: tools/vendor_update.py (to be written) re-fetches at the newest commit and records the SHA here.

## coriolis-data module and ship files (same commit)

`coriolis/modules/standard/*.json`, `coriolis/modules/internal/*.json`, `coriolis/modules/hardpoints/*.json` (89 files: every ship module with its journal symbol, group, class, rating, mass, power, cost and stats) and `coriolis/ships/*.json` (48 hulls with slots, defaults and base stats). Fetched 2026-12-17 from EDCD/coriolis-data at `0db9234b5b9ce8c939ea84133d7ce336eea88e27` through the GitHub contents API. Read by `openelite.kb.modules`. The `kw` group (Kill Warrant Scanner) is dead content since 4.5 and is kept only so old loadouts still resolve.

## EDDN schemas

`eddn/schemas/*.json` (15 files): the live message schemas of the Elite Dangerous Data Network, fetched 2026-12-17 from EDCD/EDDN branch `live` at `4ad669bb7bbe1eae080e4c354e786dca4db91f35` (raw.githubusercontent.com). BSD-3-Clause. Used by the tests to check every message `openelite.sources.eddn` builds; the sender itself never reads them. When EDDN publishes a new schema version, refresh these, bump the version in the sender and raise `softwareVersion`.
