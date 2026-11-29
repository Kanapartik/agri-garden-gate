# Leadership economic assessment

Protected web view: `/fieldwork/assessment.html`, also linked from the Leadership fieldwork menu. Existing survey instruments and collection records are unchanged.

## Source and definitions

The supplied `JAIP_Jigawa_Livelihood_Mapping_Economic_Assessment_Workbook.xlsx` contains a purposive collection received through 26 November 2026, from Kobo exports dated 27 November. It is a dated assessment snapshot, separate from live app submissions. Counts are 2,667 households, 256 enterprises, 634 key informants and 80 focus-group sessions; only 78 FGD sessions have an LGA. No population inference or causal programme impact is established.

`D1 HH Analysis Data` and `D2 ENT Analysis Data` supply de-identified interview-level analytic values. Ward is omitted from the dashboard payload. Medians and percentages are recomputed, missing/invalid income and loss remain unavailable, and financial bands are never converted into exact monetary amounts. Statewide medians are calculated from individual records rather than subgroup medians. Household respondent gender never substitutes for household headship or enterprise ownership.

The 540 tables from `D4 Thematic Evidence` contain individual LGA rows **and an All LGAs total**. The importer keeps those separately and verifies reconciliation. Statewide charts use the All LGAs total once, while LGA views use that LGA's own counts. Instruments retain their separate household/enterprise/informant/session denominators. The statewide FGD Additional comments question has base 75 versus 68 summed across LGAs; that exceeds two known missing-LGA sessions, so its statewide percentage chart is withheld and the source discrepancy appears in Data quality. Other source totals reconcile, allowing up to two missing-LGA FGD responses where relevant.

`D3 LGA Profile Data` contains supplied narrative summaries; these are labeled as workbook narratives, with recommendations separated from observations. `28 Development Opportunities` and `10e CFC Clusters` supply analytical proposals for feasibility assessment, never funding approval. Cluster geographical claims are attributed to the workbook, not independently certified. Income below ₦30,000 and post-harvest loss ≥20% are descriptive workbook thresholds, not poverty lines or eligibility criteria. Enterprise LGA samples are indicative (5–12).

## Privacy and workflow

The private snapshot is stored only in `fieldwork_economic_snapshots`, with RLS and direct table access revoked. It is gzip/base64 encoded for transfer size, **not for security**. The dispatcher requires an active phone session, changed initial password and active admin/leadership membership of the exact State of Jigawa client. A global Studio administrator, a survey creator, another client's leader or a Jigawa collector receives no implicit access. No new access grants or accounts are created. API responses are private/no-store; the snapshot is not included in static assets, the service worker, browser storage or Git.

Follow-ups have an accountable client leadership owner, a review date, status and required notes. Updates use optimistic revisions, and append actor/time/status/note audit events. No money is authorised and no messages are sent. The app's refresh retrieves the stored snapshot and latest team actions; it does not import new Kobo responses. Assessment design and reviewed imports require a separate authorised release; no recurring refresh is configured.

## Reproduction and checks

The read-only importer uses bundled Python/openpyxl:

```
python3 scripts/extract-economic-assessment.py /absolute/source.xlsx /private/tmp/snapshot.json
node tests/economic-dashboard/metrics.mjs /private/tmp/snapshot.json
NODE_PATH=/tmp/jaip-leadership-test/node_modules node tests/economic-dashboard/access.cjs
```

Install local test dependencies outside the app: `npm install --prefix /tmp/jaip-leadership-test @electric-sql/pglite jsdom`.

Importer checks source counts/identifiers, unique question/LGA/option combinations, numerator ≤ denominator, and statewide/LGA reconciliation. Metric tests independently reconcile 27 LGA interview counts, median income ₦70,000 (2,593 valid), household credit 264/2,667, enterprise registration 69/256, loans 19/256, and median loss 15% (2,314 valid). Missing/empty scopes and CSV injection handling are checked. Access tests run against actual legacy + Studio migrations in a local PGlite database and exercise role/client/session boundaries, action revisions, owner eligibility, notes and audit history. Existing HTTP tests cover assessment routing, CSRF, sign-in denial and no-store behavior.

Browser checks use `preview.cjs` bound to localhost only, showing an explicit test-data/workflow banner; follow-ups remain in memory. It is test infrastructure and must never be deployed. Browser checks covered phone and desktop layouts, LGA scope, household gender scope, household/agriculture/enterprise views, source-denominator reconciliation, withheld FGD chart and saving a test follow-up with owner/date/notes. The production build was also checked.

Private import output and the source workbook must never be added under `public/` or committed. A future workbook import must update and review the source controls and dated snapshot identity before release.

## Interactive Jigawa map

`assessment.html?view=map` opens the geographic view. Boundaries are public GRID3/geoBoundaries gbOpen ADM2 geometry, representing 2022, licensed CC BY 4.0. The pinned download URL, boundary ID, source SHA-256, projection and modifications are retained in `jigawa-boundaries.js`. All 27 named LGAs match the private assessment coverage exactly; source geometry bounds were checked against Jigawa's extent. No respondent coordinates or survey values are embedded in the geometry asset. Boundary geometry is simplified by the source, projected locally and rounded for screen display. Interior anchors label regions only; they are not survey or facility locations.

Map layers include median household income, household credit, valid-answer loss prevalence, enterprise registration, instrument interview counts, crop selections, household support requests, the current evidence-explorer question, and candidate CFC belts. The map preserves all 27 LGAs for comparison while the selected outline scopes other dashboard views and the action register. Colour domains remain fixed across the visible state when a region is selected. Zero is a valid reported value; unusable or zero-denominator values are hatched separately. Candidate-belt membership is supplied analytical geography, not an approved site or facility count. Unreconciled questions remain withheld.

Zoom, pan, fit-state, focus-LGA, labels, pointer and keyboard selection, hover/focus values, source inspection and matching CSV export are supported. Current map values and sample bases are only computed after the existing client-leadership access check. No new permissions, database records or third-party map tile requests are introduced.

`node tests/economic-dashboard/map.mjs` verifies all 27 geographic joins and path integrity; numerator/denominator mapping; Paddy responses; CFC membership; missing/zero/uniform colour behavior; and accessible region markup. Browser checks covered pointer and keyboard selection, zoom/focus/reset, LGA scope carrying into actions, commodity and CFC layers, evidence-to-map navigation, and desktop/phone layouts. The actual geometry builder is reproducible with `python3 scripts/build-jigawa-map.py /private/source.geojson public/fieldwork/jigawa-boundaries.js` using the pinned public source URL in that module.
