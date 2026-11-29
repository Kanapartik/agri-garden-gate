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
