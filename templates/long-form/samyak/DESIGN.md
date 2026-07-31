# Samyak long-form — design notes

1920×1080, 9-chapter long-form video (not the shorts 4-phase rhythm).
Palette and fonts pulled directly from the real Samyak product repo
(`arkabera2004/samyak`, `frontend/tailwind.config.js` +
`frontend/src/index.css`) — see the Global Constraints section of
`docs/superpowers/plans/2026-07-31-samyak-longform.md` for exact values.

Chapter map (see the same plan doc's Task 7-10 for per-chapter content):

1. Hook — cold open, problem statement
2. Introduction — platform positioning
3. Data Ingestion — source icons, MT940, receipt AI-extraction
4. AI Matching Engine — L1/L2/L3 tiers
5. Exception Intelligence — priority queue + AI reasoning
6. AI Copilot & Workflow — approval routing + copilot chat
7. Audit & Governance — immutable audit log, SOX evidence package
8. Financial Close — live close dashboard
9. Closing — wordmark + tagline hold

Bookend clips (`generic_vids/`) are NOT part of this composition — they're
concatenated onto the rendered output via ffmpeg in Task 11.

## Known, accepted lint warnings

`npx hyperframes lint templates/long-form/samyak` reports 3 warnings, all
known and accepted (not regressions to chase):

1. `duplicate_media_discovery_risk` — `#p2-logo` and `#p9-logo` both load
   `assets/samyak-logo-dark.svg` with identical source/start/duration (the
   Samyak wordmark appears once in the Introduction chapter and once in the
   Closing chapter, which is intentional bookending). Accepted as-is rather
   than forking the asset into a duplicate file.
2. `composition_file_too_large` — `index.html` is a single 9-chapter,
   ~1300-line file rather than split into `compositions/*.html`
   sub-compositions. Acceptable for this one-off long-form video; not worth
   the sub-composition-wiring risk (see
   `.claude/rules/sub-composition-wiring.md`) for a video that won't be
   reused as a template base.
3. `timeline_track_too_dense` — track 1 carries all 9 phase-mount elements.
   Same rationale as #2.

## Implicit font dependency

`--sans: 'Inter'` and `--mono: 'JetBrains Mono'` are declared as CSS custom
properties but are never `@font-face`- or `<link>`-loaded in `index.html`.
This matches the pre-existing convention in the shorts templates (not a
regression introduced here) — the composition implicitly depends on the
HyperFrames render environment providing these fonts (or falling back to a
system sans/mono substitute). Future maintainers: if rendered output shows
an unexpected fallback font, this is why — add explicit font loading if it
becomes a problem.
