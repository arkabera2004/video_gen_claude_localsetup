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
