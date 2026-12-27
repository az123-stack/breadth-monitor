# Entries and exits on leaders (Dec 27, 2026)
Card: `research/R-2026-12-27-leader-entries-exits.md`. Rules fixed beforehand: `test-plan.md`. One-off study code; nothing here is used by the dashboard.

Builds on `tools/explosive_study/` (PR 1): copy both folders' scripts into one working folder that holds its `data/` output, then run
`sigs.py` (leader signals), `orb5.py` (5-minute bars from Alpaca), `exits.py disc|val leader|sub`, `entries.py disc|val`.
