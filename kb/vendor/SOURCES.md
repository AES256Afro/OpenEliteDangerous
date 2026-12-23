# Vendored data

Fetched 2026-12-17 by curl from GitHub at pinned commits.

- EDCD/coriolis-data @ 0db9234b5b9ce8c939ea84133d7ce336eea88e27 (modifications/*.json). Code is MIT; the game data is Frontier Developments IP used under Frontier's non-commercial rules.
- EDCD/FDevIDs @ 87e3d7922bf335ac20006fa4c30717937a359033 (CSV lookup tables of Frontier's internal IDs).

Refresh: tools/vendor_update.py (to be written) re-fetches at the newest commit and records the SHA here.

## coriolis-data module and ship files

`coriolis/modules/standard/*.json`, `coriolis/modules/internal/*.json`, `coriolis/modules/hardpoints/*.json` (94 files: every ship module with its journal symbol, group, class, rating, mass, power, cost and stats) and `coriolis/ships/*.json` (50 hulls with slots, defaults and base stats). Fetched 2026-12-23 from Brighter-Applications/coriolis-data, branch `live`, at `0b667af7ec9126344ec767cf639ca8ed7f52e8f3` (2026-11-25). That fork is where the data is maintained and it opens the pull requests to EDCD; EDCD `master` stopped at April 2026, without the Anaconda Mk II, the Lynx Highliner and the October 2026 hull changes. Its `ships/ship-slots.json` is left out. No Copperhead yet. The blueprint files above stay at the EDCD commit. Read by `openelite.kb.modules`. The `kw` group (Kill Warrant Scanner) is dead content since 4.5 and is kept only so old loadouts still resolve.

## EDDN schemas

`eddn/schemas/*.json` (15 files): the live message schemas of the Elite Dangerous Data Network, fetched 2026-12-17 from EDCD/EDDN branch `live` at `4ad669bb7bbe1eae080e4c354e786dca4db91f35` (raw.githubusercontent.com). BSD-3-Clause. Used by the tests to check every message `openelite.sources.eddn` builds; the sender itself never reads them. When EDDN publishes a new schema version, refresh these, bump the version in the sender and raise `softwareVersion`.

## edcas-client exobiology habitats and values

`edcas/exobiology.json` (117 species: per atmosphere and body class the gravity, temperature and pressure ranges a species was found at, its volcanism and sulphur dioxide needs, and star rules) and `edcas/exobio_values.csv` (Vista Genomics base value per species symbol, from observed sales, newest sale 2026-12-07), fetched 2026-12-17 from arne-fuchs/edcas-client at `c6f1972bfd2a16a946dde4386669bebf7fce2516` (raw.githubusercontent.com, `crates/common/data/`). Apache License 2.0, copy in `edcas/LICENSE`; the files are unmodified. The habitats were derived by its authors from the biological codex finds commanders shared through EDCAS and EDDN, joined to the bodies' scans; its own check over 802,809 bodies gives 99.55% recall and 69% precision (it lists more species than grow, rarely misses one). Read by `openelite.advisor.exobiology`; corrections (names a localised client sent, colony ranges, rank thresholds) live in `kb/exobiology.yaml`. Cross-checked the same day: all 96 species in Canonn Bioforge's `samples.json` (BSD-3, generated 2026-10-18) carry the same reward.
