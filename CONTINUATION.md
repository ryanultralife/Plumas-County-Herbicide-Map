# SprayMap California — Continuation / Handoff

_Snapshot: **2026-10-22**. `main` tip **`ffbb736`** (merge of #13; #12 itself lands on top). Deploys via Vercel from `main`._

## What this is
A single static **`index.html`** (Leaflet + 5 tabs) backed by **Supabase Postgres**, mapping California's reported pesticide use. Spine = **Plumas + the Northern Sierra** (Butte, Tehama, Lassen, Plumas, Sierra); statewide context around it. Run by the **Plumas Grassroots Collective** — a **registered CA nonprofit** (state filing + EIN, July 2026). Transparency is the point: name the operators, show pounds/acres, and publish the org's own spending.

## Live
- **LAUNCHED 2026-07-10** at **`spraymapca.org`** (canonical; `www` is the production host, apex 308s to it). Vercel project `plumas-county-herbicide-map`, team `ryan-vukichs-projects`, auto-deploys from `main`.
- **Vercel Web Analytics** is wired (first-party `<script defer src="/_vercel/insights/script.js">` + `window.va` stub, PR #2 → `4b1b12b`). ⚠️ It only collects once **Analytics is Enabled in the Vercel dashboard** — verify that.

## Backend — source of truth is Supabase, NOT git
Connect with the DB connection string (held outside the repo; **secret — never echo/commit**), e.g. `psql "$DBURL"`. Only the public anon key lives in `index.html` (read-only views).

| Object | State |
|---|---|
| `public.applications` | **12,012,484** rows (pur 12,001,289 · pur-cac-plumas 481 · facts 10,714). Statewide PUR **2020–2022**; **2023–2024 for the 5 NS counties**; **Plumas 2025–2026** from the county's own PUR export. `acres` populated for NS only. |
| `public.map_agg` | **29,418** cells, one per ~PLSS section (`round(lat/lon,3)`). Drives the map. |
| `public.juris_agg` | region/county rollups; `top_owners` = `[owner, count, lbs]`. |
| `public.operator_names` | **37,664** ids named. Statewide **76.0%** of mapped applications (Imperial 0.6%->100% via the Aug county roster). |
| `public.section_ownership` (JSON, not a table) | `data/section_ownership.json` — 940 USFS / 228 inholding sections. |

**Client cache key is `CELLS_KEY='map_agg:v10-adjuvants:...'`** — bump it in `index.html` whenever `map_agg`'s *data* changes, not just its columns (the built-in revalidation only compares row **count**, so a coordinate-only change can slip through).

## ⚠️ Hard-won gotchas — read before touching anything

**Coordinates / PLSS**
- A PUR `owner` (GROWER_ID) is `[county 2][year 2][county 2][permit 5]`, e.g. `54205410929`. **`right(owner,7)` = the county permit number** published in CAC rosters. This join is the backbone of operator naming.
- `scraper/lib.py::_section_offset` had its **serpentine inverted** (PLSS numbers from the NE corner; EVEN rows mirror). It placed dots a **median 3.7 mi** (max 5.7) off. Fixed — but coordinates in the DB are now **true PLSS centroids**, so the approximation is only a fallback.
- Spine coords came from **BLM CadNSDI** (`gis.blm.gov/caarcgis/.../BLM_CA_CADNSDI/FeatureServer/2`, `returnCentroid=true`, FRSTDIVID = `CA210{tt}0{N/S}0{rrr}0{E/W}0SN{ss}0`). BLM **omits land-grant/unsurveyed areas**, so Butte/Tehama valley came from **CDPR's own PLSS** (`calpip.cdpr.ca.gov/content/groundwater/shapefiles/{County}_County_PLSS_NAD83AlbersCA.zip`) which ships **precomputed `CEN_LAT84`/`CEN_LONG84` + `CO_MTRS`** — a pure attribute join, no GIS math.
- `applications` stores **no comtrs** — re-derivation must join `dpr_data.csv` (year, use_no) → app_id.
- Reversal backups: `data/raw/cpra/coord_backup_pre_plss.csv`, `coord_backup_valley_preupgrade.csv`.

**Operator names — the trap**
- County rosters carry **7-digit permit numbers**; `applications.owner` is **11 chars**. `build/ingest_operator_names.py` stores the id **as-is** → rows that never join. **Use `build/enrich_operator_names.py`**, which joins `right(owner,7)=permnum` and inserts the full owner id (one per year). Add new deliveries as CSVs under `data/incoming/<month>/` (auto-picked up by its `incoming_local()` source) and run:
  `DBURL=... python build/enrich_operator_names.py --only incoming_local`

**Postgres / tooling**
- The pooler + the 2-minute tool timeout kill long statements → **run loads, refreshes and `select distinct owner` scans in a background shell**.
- `refresh materialized view concurrently public.map_agg` takes **~9 min**. **`juris_agg` cannot refresh CONCURRENTLY** (no unique index) — and it's **county-grouped, so coordinate-only changes don't affect it**.
- Operator-name changes need **no matview refresh** — the client loads `operator_names` directly and revalidates on count+updated.

**Editing `index.html` (≈370 KB, CRLF)**
- The Read tool refuses it; use Grep to locate and Python to patch. Match with `\r\n` in multi-line patterns.
- **`open(path,'w')` truncates before writing — a mid-write exception leaves the file EMPTY** (this happened; recovered via `git checkout`). Always write to `path+".tmp"` then `os.replace`.
- **One canvas only on the main map.** The map uses `preferCanvas:true`, so any `L.circleMarker`/vector added WITHOUT `renderer:canvas` lands on Leaflet's default renderer: a second full-map canvas stacked above the cells' canvas that swallows every click on the spray dots (this shipped in #25 and was fixed 2026-11-19). Use DOM markers (`L.marker` + `divIcon`) for point layers, or pass the shared `canvas` renderer. Check: `document.querySelectorAll('.leaflet-overlay-pane canvas').length` must be 1.
- Don't `print()` non-ASCII on Windows (cp1252 `UnicodeEncodeError`); put emoji in HTML as entities (`&#127794;`) rather than `\uXXXX` escapes in JS.

**Gmail (spraymapca@gmail.com)**
- The Gmail connector now reaches **spraymapca@gmail.com** directly (2026-10-20); the old "connector bound to the wrong account, Chrome only" blocker is resolved. Still confirm the account before acting.
- The Gmail tab **freezes under automation** (screenshots time out, submit clicks get eaten). Reload before each compose, use the **inline** Compose (not `?view=cm`), and re-open a draft to confirm it saved.
- `file_upload` only accepts files **the user shared** — an agent-generated file can't be uploaded (this blocked automating the Gmail filter import; `gmail-filters-spraymapca.xml` is in the main repo for manual import via Settings → Filters → Import filters).

## What happened since launch (`4b1b12b`..`6362983`, 10 commits)
- **Coordinate rebuild** — 364,732 NS coords → true PLSS centroids; water-safe placement re-run (only 1 landed in water); `lib.py` serpentine fixed.
- **Valley upgrade** — 148,938 Butte/Tehama coords → CDPR PLSS centroids (from ~1 mi approximation to exact).
- **Statewide map fix** — dots no longer flash out on scope change (fit view first, build once, suppress the redundant `moveend` rebuild); zoom<7 capped at the busiest **2,500** sections. Also **popups no longer vanish on click** statewide - the `moveend` LOD rebuild clears every marker, so a popup's own autoPan was killing the marker it was attached to; the rebuild is now held while a popup is open and runs on `popupclose`.
- **Landowner + ownership** — popups relabeled **"Landowner / permittee"** with conservative ownership-class chips (Private timberland / Federal-USFS / Golf / Gov / Ranch / Farm), plus **spatial** USFS point-in-polygon tagging + a soft mismatch note.
- **Non-ag surfaced** — `data/nonag_coverage.json`: 66,412 county-level-only records (structural PC / ROW / landscape) that have no section and can't be mapped, now disclosed in Source Data with named Plumas applicators.
- **Dates unified** — map stat shows the **actual** scoped year span (clamped to 2024 so FACTS *planned* years don't masquerade as reported use); coverage framed as living.
- **Mobile parity** — class-colored dots, all 8 per-class layers, full collapsible legend; map-stat opens on load, static ▸ arrow, reliable tap-to-close (hover scoped to `@media (hover:hover)`); layers control has its own ▸ collapse arrow.
- **July roster ingest** — Tulare/Madera/San Joaquin: **Tulare 3.2% → 90.3%** named (+778k apps), Madera 16.3% → 92.3%; statewide **63.1% → 73.3%**.
- **Plumas 2025–2026** — county PRA PUR export ([Deputy Ag Commissioner], Plumas-Sierra Ag Dept, 2026-07-22) loaded as source `pur-cac-plumas`: **481 application events, 105,513 lb, 30,293 ac** (glyphosate + hexazinone; 458 forestry / 18 ag / 5 federal). Only **2025–2026** loaded — the DPR extract already holds Plumas ≤2024, so loading the file's 2024 would double-count (different id systems). Pounds derived from **DPR's own per-product AI rates** (`build/ingest_plumas_cac_pur.py` + committed `_regmap.json`/`_plumas_centroids.json`); coords from CDPR Plumas PLSS. The year label now shows **reported** use through 2026 (FACTS planned years, which carry acres not lbs, stay excluded).
- **Aug 2026 audit + deliveries** (commits 394d2b4/71ff22f/7045041) - (a) **Imperial roster** ingested: 8 CalAgPermits exports (2019-2027), 406 permits -> Imperial **0.6%->100% named**, statewide **73.3%->76.0%**; fixed a case-sensitive permit join in `enrich_operator_names.py` (`upper(right(owner,7))=permit`, for lowercase permit suffixes like Imperial `...131488n`). (b) **13 CPRA drafts staged** (unsent) in the spraymapca Drafts for the biggest un-requested naming gaps (Butte, Tehama, Ventura, LA, San Bernardino, Santa Clara, Alameda, Sonoma, SLO, San Benito, Sacramento, Glenn, Solano); letters committed at `records-requests/letters/14-25`. (c) **Water-monitoring gap surfaced**: Central Valley RWQCB (R5) records for the Dixie Fire/Greenville watershed show 3 stations monitored for post-fire recovery (sediment/metals/nutrients/bacteria) but no herbicide analytes at those Dixie stations; county-wide, CEDEN Plumas 2018-2026 shows **one herbicide sampling event** (Benner Creek above Lake Almanor, 2022-10-03, research done independently by Sierra Pacific Industries; the Region 5 Water Board cannot confirm a link to any program or permit (Region 5 Water Board PRA reply, 2026-11-10, logged in PR #23): glyphosate/imazapyr/aminopyralid ND, hexazinone trace 0.0013 ug/L below RL 0.005, QA-flagged low-confidence - lab batch NCL_SPI_41918_W_PEST spike recoveries out of range, batch comment "QAO: MS/MSD and LCS %R out"; triclopyr and 2,4-D never tested; corrected Oct 2026 and Nov 2026) - new Science card "Is the water tested for these herbicides? Not yet." (`data/water_monitoring.json`).
- **Org rename** — Plumas Grassroots **Collective**; site says "a registered California nonprofit" and **deliberately makes no 501(c)(3) / tax-deductible claim**.

## Automation
**`spraymap-data-asks-monthly`** (task definition held locally, not in repo) runs the **1st of each month, 9am**. It finds coverage gaps, scans the spraymapca inbox via **Chrome** (verifying the account), and **DRAFTS** the next CPRA asks + a summary — **never sends, never mutates the DB, never ingests**. Falls back to `records-requests/outbox/`. Its July run produced the Tulare/Madera/San Joaquin deliveries. (The 4 older `scrape-*` tasks are unrelated grocery scrapers, disabled since April.)

## Local files (gitignored — needed for re-loads)
`data/raw/cpra/`: `dpr_data.csv` (108 MB, CDPR extract 2020–2024, 5 NS counties), `dpr_vukich_spraymap_26-637.xlsx`, `fresno_permits.csv`, `applications_dpr_2023_2024.csv`, `acres_backfill.csv`, the coord backups, `ns_plss_centroids.csv`. `data/incoming/2026-07/` keeps the **normalized CSVs + README + `normalize.py`** in git; the raw `.xlsx`/`.zip` are ignored.

## Open / pending (refreshed 2026-09-14)
1. **Enable Web Analytics** in the Vercel dashboard (script is live; no data until then).
2. **Donations** are LIVE (PayPal, three hosted buttons, real-time IPN + daily reconcile). Still open, all user-side:
   set `PAYPAL_CLIENT_ID`/`PAYPAL_CLIENT_SECRET` in Vercel to enable the daily API backfill; CT-1 charitable
   registration; the 501(c)(3) application. **No tax-deductible wording until the IRS letter.**
3. **Gmail filters** - import `gmail-filters-spraymapca.xml` manually (agent upload is sandbox-blocked).
4. **Records requests** - 47 rows in `data/records_requests.json`. User-side actions:
   - SEND the CARB draft (in spraymapca Drafts) and the Tehama receipt reply (also in Drafts).
   - PORTALS, text ready in `records-requests/outbox/`: CAL FIRE Forest Health grant records (GovQA), BLM
     California FOIA (FOIA.gov), San Benito / San Luis Obispo / Ventura operator names.
   - Email Solano's filled PRA form; Los Angeles needs a signed form.
   - Sign in to Alameda's NextRequest portal (#26-763): PUR 2020-present, Sites 2020-present, RMP/OPIDs 2026
     are uploaded and waiting. The PUR file may feed `applications`, not only operator_names.
   - Kings and Yuba operator-name letters still need verified recipients.
   - Follow up DPR's Groundwater Protection Program referral if nothing arrives by early October.
5. **Statewide acres** - 2023 carries acres for every county. 2020-2022 backfill from the CDPR archives
   (`build/backfill_pur_acres.py`) run 2026-09-14; see the section at the bottom for the result.
6. **CDPR PUR 2024** - not published (`pur2024.zip` 404s as of 2026-09-14). Check monthly.
7. **FRAP/parcel ownership** - only USFS point-in-polygon is done; CAL FIRE FRAP + assessor-parcel owner names
   are unbuilt (parcel owner names are **PII** - the project's stance is class-not-name).
8. **Ledger bookkeeping** - founder-paid domain as expense vs in-kind; whether to list shared Vercel hosting.
9. **Held cleanup (needs confirm)** - `build/process.py`, `build/facts.py`, old sync scripts, stub PDFs in
   `data/receipts/`, stale `data/agg/` offline fallback.
10. **Carbon angle** - internal memo `program/carbon-angle-first-take.md`. The central accounting claim was
    verified cell-by-cell in CARB's own calculator on 2026-09-14 (understory debit keyed to site-prep acres
    only). Not site copy; publish only as an accounting-transparency piece, never a tonnage or dollar figure.

## Constraints (persist)
DB connection string (held outside the repo) — never commit or echo. Only the anon key in client HTML. **Never destructively mutate the shared DB; never duplicate data** (dedup by `app_id` / upsert on `operator_id`). The Transparency page stays honest — no fabricated figures, every ledger entry ties to a real receipt, and **no claim of tax-exempt status until it exists**. Sending email, submitting portals, and downloading files are **permission-gated** — prepare and ask.

## Plumas Working Forests (2026-08-02)
- **Program docs:** `program/` (README, full program, prescription standard, economics with pass/fail tests, stakeholders, pilot, policy asks, sources).
- **Stance:** case for industry to evaluate; implementation is owners' timber/business/land; volume parity **unproven** until CalTREES/mill data; publish FAIL if numbers don't work.
- **Site:** 6th nav tab **Working Forests** (`#workview`, `show('work')`). No DB changes.
- **Tool:** `python program/tools/volume_sketch.py` (illustrative T1 MBF sketch only).

## Cost ledger (same branch, 2026-08-02)
- `data/working_forests_costs.json` — absolute Plumas harvest (BBER A), CDTFA IHV (A), thin/fuels cost ranges (B), explicit D gaps for logging/release/plant/owner net.
- Site Working Forests tab section **Costs & losses** loads that JSON (`loadWfCosts`).
- Concurrent fills: `program/data/INTAKE.md`; validate with `python program/tools/cost_ledger.py --json-check`.
- Do not invent dollars; other instances may be filling PUR/operator data in parallel — stay off their lanes.

## Wholesale chain fill (2026-08-02 cont.)
- Filled stump-to-truck, delivered log, haul, biomass, residual stumpage worked examples from TCSI/MB&G Sierra study (B) + Chang thinning synthesis.
- Still D: plant, chemical release, manual release, full owner net, live 2026 mill quotes, lumber wholesale.
- Gaps closed: 5 A/B lines -> 12 A/B lines in cost ledger.
## Full gap-close pass (2026-08-02)
- Mill-gate proxies (Inland 2025 + coast DF ref), Plumas haul-to-Quincy/Lincoln, plant+chem vs manual practice bands, lumber futures + conversion band, modeled owner net/ac cases.
- Cost line items: 0 D remaining (13 A/B + 5 C). Upgrade C with SPI quotes / sealed release bids when available.

## Done-for-v1 (2026-08-02)
- WA DNR Eastside Mar 2026 mill-gate prices; USFS Plumas PTSAR FY2026 Q1; FOIA drafts in records-requests/letters/14-working-forests-unit-costs.md; program_complete_for_v1=true.

## Working Forests tab — HIDDEN (2026-09-05)
Hidden at the user's request, code intact. To re-enable: (1) remove `style="display:none"` from `#bwork` in the nav;
(2) in the `DEEPLINK` parser restore `forests:'work'` in `ALIAS` and `work:1` in the tab whitelist;
(3) delete the `if(v==='work')v='map';` guard at the top of `show()`. The goat-grazing card lives on that tab, so it is hidden too.

## Map class labels
`clsLabel(cl)` is the single display helper — `unknown` renders as **"not reported"** (record omits product/AI;
mostly federal FACTS rows). The map key now lists a "not reported" row so gray dots are explained.

## Records-request tracker (2026-09-05)
`data/records_requests.json` is the canonical per-request log (agency, county, program, channel, ref, sent, status, received, outcome, effect, notes; status vocabulary in the file). Rendered on the **Source Data** tab as "Records requests — the paper trail" (`renderRecordsRequests()`); rows `sent`/`acknowledged` with no reply >30 days show as **follow-up due**. The monthly `spraymap-data-asks-monthly` task reads/updates it (never deletes rows; never marks `ingested` — a human does after loading). Office-level agency names only — never staff names/emails. Also fixed: `?tab=` deep links now apply after DOMContentLoaded (tab renderers live in later script blocks, so an early `show()` used to leave the tab empty on arrival).

## Records requests — Sept 2026 batch (2026-09-06/07)
Tracker is now **44 rows**. Five new agencies added and drafted (`records-requests/outbox/new-agencies-2026-09/`):
Sierra Valley GMD (Sierra County named it as the agency that actually holds the basin's wells), Caltrans D2 and
Plumas County Public Works (roadside spraying by route/postmile and road name — county PUR totals never say *where*
along a highway), BLM California PUPs, and Mendocino AgComm operator names.
**16 letters sit unsent in the spraymapca Drafts folder**; the user sends. BLM is portal-only (no draft).

**Draft-verification gotcha:** Gmail autosave is not proof the fields landed. Two drafts were found damaged —
one had lost its To *and* Subject, another had a stray second recipient. Re-open every draft and read back
`[data-hovercard-id]` and `input[name=subjectbox]` before calling a drafting session done.

## DPR Well Kit analyte list (2026-09-07)
`data/dpr_well_kit_analytes.json` — the 94 compounds DPR's Groundwater Protection Program screens for in its
statewide domestic-well sampling, verbatim from the spreadsheet DPR emailed us on Aug 7.
**It covers hexazinone, and triclopyr marked "(marginal)". It does not cover glyphosate, AMPA, imazapyr,
aminopyralid, clopyralid or sulfometuron-methyl.** That is the state pesticide regulator's own screen missing
the herbicides being applied across the Plumas National Forest footprint. It is a third independent confirmation
of the Science tab's "the water isn't tested for these" finding, alongside the Central Valley Water Board and
Sierra County. **Not yet surfaced on the site** — it belongs on the Science tab beside the two county answers.
Reading it required unzipping the xlsx inside the Gmail tab (`DecompressionStream('deflate-raw')` over the ZIP
local headers, then the `<t>` nodes of `sharedStrings.xml`); the preview pane virtualizes to ~50 rows and looks
complete when it is not, and the JS bridge blocks base64 payloads.

## Statewide PUR 2023 loaded (2026-09-07)
The table is **15,854,861 rows**, not 12.0M. Every county now has **2020-2023**; 2024 is still
Northern-Sierra-only because CDPR has not published `pur2024.zip` yet (it 404s - check monthly).

- **Where the raw data actually lives:** `files.cdpr.ca.gov/pub/outgoing/**pur_archives**/pur2023.zip`
  (260 MB). The path `pub/outgoing/pur/data/2023_pur_report_textfiles*` holds only summary reports,
  not application records. Do not go looking there.
- **Loader:** `build/ingest_pur_statewide.py <year> [--load]`. Takes a whole year for all 58 counties.
  One row per application, keeping the largest-pounds active ingredient (never a sum), matching
  `build/ingest_dpr_pur.py`. Inserts `ON CONFLICT (app_id) DO NOTHING`.
- **The dedup trap:** the Northern Sierra already held 2023 from the CPRA extract, and both sources
  key `pur:{year}:{use_no}` in the same integer space. **Verify overlap by set intersection against a
  dump of the existing app_ids before inserting.** A psql `IN (...)` spot check reported 1/200 when
  the truth was 200/200. Actual result: 79,441 of 80,164 NS rows already present and skipped, 723 new,
  0 collisions among 3,841,654 non-NS rows, 0 duplicate app_ids after the load.
- **Always do these three in the same sitting**, or the site publishes a false regression:
  1. plain `refresh materialized view` (NOT concurrently) for map_agg, juris_agg, app_samples;
  2. water-safe placement for the new rows (94 sections were in lakes; 22 fully-water kept at centre,
     72 moved within-section, 5,686 rows updated; map cells in water back to 0);
  3. `enrich_operator_names.py` then `gen_operator_coverage.py` - coverage read 63.2% right after the
     load purely because the denominator grew, and came back to **79.5%** (up from 77.8%) once the
     2023 GROWER_IDs were matched.
- Site copy: six places that said the statewide data stops at 2022 now say 2023, the "years covered"
  note explains 2024 is the Northern-Sierra year, and `CELLS_KEY` is **v11-pur2023**.
- Partially closes open item 5 (statewide acres): 2023 carries `acre_treated` for 79.6% of rows.
  2020-2022 still have acres only for the Northern Sierra.

## Statewide acres backfilled for 2020-2022 (2026-09-14)
`build/backfill_pur_acres.py 2020 2021 2022 --load` filled `acres` from the CDPR year archives
(`pur_archives/pur{YEAR}.zip`, 160-190 MB each, kept under `data/raw/pur/`, gitignored). Only
`acre_treated` rows with `unit_treated = 'A'` count; only NULLs are filled, so the Northern-Sierra
rows that already had acres are untouched and a re-run is a no-op.

| year | rows with acres | share |
|---|---|---|
| 2020 | 3,435,033 of 4,204,326 | 81.7% |
| 2021 | 3,189,667 of 3,968,669 | 80.4% |
| 2022 | 2,929,752 of 3,660,707 | 80.0% |
| 2023 | 3,122,920 of 3,922,636 | 79.6% (from the Sept 7 load) |

Each year ran as one UPDATE (about 25 minutes per year through the pooler; a county-by-county retry
exists if the connection drops). `map_agg` refreshed afterwards - it is the only view that carries
acres. Open item 5 is closed; the remaining ~20% per year are applications the state reports in
square feet, cubic feet, pounds or units rather than acres.

## Map "Type" filter (aerial / ground / fumigation / other) - 2026-09-22
The scopebar above the map has a **Type** select (`#scopeMethod`, `onScopeMethod`, deep link `?method=aerial`).
It filters on `map_agg.meth`, a per-cell jsonb of application type -> [count, lbs] built from
`applications.method` (canonical labels from CDPR `AER_GND_IND`, backfilled by `build/backfill_pur_method.py`).

**Why it looked broken:** the page code shipped (commit 60d49e2) before the database view was rebuilt.
The client requests `map_agg?select=...,meth`; when that column is missing PostgREST answers 400 and the
page *silently* falls back to the old column set, so the map renders, the Type menu shows, and choosing
Aerial does nothing (the map stat says "application type is still loading" forever). Nothing in the
console makes this obvious. **Any change to `supabase/map_aggregate.sql` must be followed by a rebuild:**

    DBURL=... python build/backfill_pur_method.py --refresh-map

That builds `map_agg_next`, then swaps it in inside one transaction (drop old, rename, rename index,
re-grant select to anon), so the public map never goes dark. A plain `refresh materialized view` is NOT
enough when columns change. Verify from the public side, not just psql:

    curl "$SB_URL/rest/v1/map_agg?select=lat,lon,meth&limit=1" -H "apikey: $SB_KEY" -H "Authorization: Bearer $SB_KEY"

A 200 with a `meth` object means the Type filter is live; a 400 "column map_agg.meth does not exist"
means the page is on its fallback. `CELLS_KEY` is already `v14-method`; browsers that cached the
fallback under the v13 key pick up the real data on their next load without a key bump.


## State drinking-water compliance records for Plumas (2026-09-22)
DDW answered PRA #638 by pointing to its public EDT Library bulk files instead of producing a county
extract, so we pulled them: `SDWIS3.zip` (2019-2022), `SDWIS4.zip` (2023-2025), `SDWIS5.zip` (2026-),
about 800 MB, under `data/raw/edt/` (git-ignored; re-download from the EDT Library page). A streaming
filter on "Principal County Served" = PLUMAS or system number `CA32*` gives 15,037 rows
(`data/incoming/2026-09/edt-plumas/plumas_sdwis_2019_2026.tsv`, committed); `build/gen_edt_plumas.py`
writes `summary.json`. Findings on the Science tab: 184 systems, 174 analytes, glyphosate tested 14 times
at one system (Plumas Eureka CSD, all below the 25 ppb reporting level), no other forestry herbicide
ever tested in the county. Re-run when SDWIS5 is refreshed (roughly quarterly).

## Plumas public water systems on the map (2026-09-22)
Layer "Public water systems - state test records (Plumas)", on by default, built from
`data/water_systems_plumas.json` (loader `loadWaterSystems()`, builder registered next to the
Water Board station layer in `buildMap()`). One entry per system in the state compliance pull
(175 of 184 located): **42 at the centroid of the state's mapped service area** (SWRCB "California
Drinking Water System Area Boundaries" FeatureServer, `service_area_centroid`, with area_km2) and
**133 with no public boundary grouped into one marker per town** (`town_centroid_approx`, OSM place
centroid via Nominatim). Nine systems had no public address at all and are listed under `unlocated`
in the JSON, deliberately not placed. Popups carry each system's test record from
`data/incoming/2026-09/edt-plumas/systems.json` (results, analytes, date span, herbicide tests).
The builder is async-from-cache and idempotent, so `rebuildLayers()` is safe. Regenerate by
re-running the EDT summary, then re-merging stats into the JSON (see the 2026-09-22 session notes).

## Live share-preview count (2026-09-23)
`middleware.js` (Vercel middleware, matcher `/` only) rewrites the `description` and `og:description`
meta tags with the live mapped-application total for link-preview and search bots only (UA regex);
humans get the static file. The number comes from `public.map_totals()` (see `supabase/map_totals.sql`),
a read-only function over `map_agg` that anon may call: `POST /rest/v1/rpc/map_totals` -> `{mapped, cells,
lbs, as_of}`. Cached in the edge instance for an hour; any failure falls open to the static page. The
static tags keep a rounded fallback ("13 million") - do not hand-edit it to a precise figure again.
Test: `curl -A facebookexternalhit/1.1 https://www.spraymapca.org/ -D -` and look for
`X-Spraymap-Live-Count`. Facebook and X cache previews: after a data load, re-scrape the URL in the
Facebook Sharing Debugger / X Card Validator to refresh what they show.

## Inbox pass, roster loads and the follow-up draft set (2026-09-23)
Mailbox rule: records and network mail are handled from **spraymapca@gmail.com (Gmail u/1 in Chrome)**.
(As of 2026-10-20 the Gmail connector reaches spraymapca directly; the Chrome notes below are a fallback.) Gmail's list DOM keeps stale views in
the page, so filter `tr.zA` rows by `getBoundingClientRect().height>0`; after `navigate` to a `#all/<id>`
hash wait 4-5 s before reading; if screenshots start timing out the tab is wedged - close it and open a
fresh one (`tabs_create_mcp`). GovQA / mycusthelp "attachments" are SendGrid links in the body, not Gmail
attachments: strip `target` from the anchor and `click()` it and the file lands in the local downloads folder.

Delivered and loaded: **Nevada** (C008183-092226, 447 permits) and **El Dorado + Alpine** (P010066-092126,
784 + 9 permits), both CalAgPermits "Permits, Sites and Commodities" exports, normalized by
`data/incoming/2026-09/normalize_nevada_eldorado.py` (same reduction as the Mendocino script) and loaded
with `enrich_operator_names.py --only incoming_local`. Named IDs: El Dorado 793/794, Nevada 334/339,
Alpine 12/13; statewide coverage 84.8% (`gen_operator_coverage.py` re-run). CARB's portal had logged the
carbon PRA as **#26-332** on Sep 15 (10-day due Sep 25).

Drafts (all unsent, mirrored in `records-requests/outbox/2026-09-23/`): 10-day follow-ups to Plumas
Public Works, Sierra Valley GMD, Plumas Environmental Health, Central Valley Water Board R5, Indian Valley
CSD and Caltrans D2 (all sent Sep 13, none answered); new Kings PRA (email verified) and Yuba PRA (portal
note - Yuba routes PRAs to yubacountyca.nextrequest.com); a Region-wide USFS R5 FOIA for FS-2100-2
proposals, annual pesticide-use reports and FACTS chemical records FY2023-2026; a second status request
on 2026-FS-R5-05799-F; replies to Friends of Plumas Wilderness and the Agricultural Commissioner
(reply-all adding [UCANR staff]); close-out thanks to Nevada and El Dorado.

Network contact list: a private CSV held outside the repo on
purpose (everything under `data/` is served by the site). Columns added, name, email, organization, role,
lists, source, notes. The site's Join form is a mailto to spraymapca with subject "Add me to the SprayMap
network"; each such email is appended here (first entry 2026-09-23). Meeting-notice contacts from the
Community Perspective series are kept in the same file.

## Coordination (2026-10-20)
Coordination notes live in this repo's issues and PRs; the repository owner signs all merges and outgoing email.

## Since 9/23 (not yet in records_requests.json)
Agency replies received after the last tracker update (`data/records_requests.json`, `updated: 2026-09-23`);
**inbox triage pending**, so the tracker rows have not been changed yet:

| Agency | Reply received |
|---|---|
| Kings County Agricultural Commissioner | 2026-09-24 |
| USDA Forest Service R5 (FOIA) | 2026-09-24 |
| Indian Valley Community Services District | 2026-09-25 |
| California Air Resources Board (#26-332) | 2026-09-27 |
| Placer County Agricultural Commissioner | 2026-09-28 |
| State Water Board (PRA) | 2026-10-07 |

Unconfirmed: whether the 9/23 follow-up drafts were actually sent. `records-requests/outbox/2026-09-23/_drafts.json`
still marks them unsent; check the spraymapca Sent folder before updating the tracker.

## PR queue (2026-10-22)
- **#5 is done.** Rebased as #10 and merged to `main` (`2c67373`), along with #8 (October CEDEN + DPR well-kit
  normalizers) and #9 (Water Board herbicide sampling copy correction). `data/ingest_log.json` is now on `main`.
- **Merged 2026-10-22** (the repository owner signed all): **#14** Benner Creek hexazinone trace marked QA-flagged (`efda77a`),
  **#7** inbox intake 2026-10-20, 10 tracker rows updated (`dd744b2`), **#11** Supabase RLS lockdown (`5e8ade9`),
  **#13** records sweep 2026-10-21, three follow-up drafts (`ffbb736`), then this refresh (#12).
  #7 supersedes the "Since 9/23" table above. Still watch: Kings needs an e-signed form, and the Central Valley R5
  partial delivery link expires **2026-11-12**.

### Outstanding
- **`public.spatial_ref_sys` is still anon-writable** (owned by `supabase_admin`, so the #11 lockdown could not
  cover it). Needs a Supabase support ticket.
- **Network sign-ups schema is NOT applied.** `public.network_signups` and `public.network_signup(...)` do not exist,
  so `/api/network-signup` fails and the form falls back to the pre-filled email. Apply
  `build/network_signups_schema.sql` (the DB connection is held outside the repo), then load held sign-ups with
  `build/network_signup.py --csv`.
- **Spam / rate limit still open:** the endpoint accepts any `*.vercel.app` origin or a missing Origin header, with
  only a honeypot and no rate limit. Tighten before announcing the form.
- **FTP files are held** (not loaded or committed) pending review.
- The repository owner signs every merge.

## New-data bubble (2026-09-23)
- Floating pill above the donate bubble; follows the "Showing:" county/region. Shows the latest load for that area with a **NEW** tag while under 7 days old; tapping it lists recent loads plus the records requests still open for the area.
- Source: **`data/ingest_log.json`** (committed, like `records_requests.json`). Started with the week of Sep 17-23 only; no older backfill by decision.
- **After every load that changes the site, append a row:** `python build/log_ingest.py --county <County> --kind applications|names|water|fix --source "..." --rows N --summary "..." [--request <tracker id>]`. Real numbers only.

## Water data, county by county (2026-09-23)
- **`build/edt_water.py`** generalizes the Plumas drinking-water pull to any county (`--county X`, repeatable, or `--all`). One pass over the SDWIS zips in `data/raw/edt/`; writes `data/water/<county>.json` + a rollup `data/water/coverage.json` (which tracked herbicides were ever tested, per county). Shares the analyte list with `gen_edt_plumas.py`; verified to reproduce the Plumas summary exactly (15,037 results / 184 systems / same herbicide counts).
- **Not run yet on real Tahoe data**: the cloud session cannot reach waterboards.ca.gov. Run locally: `python build/edt_water.py --county Placer --county Nevada --county "El Dorado" --county Alpine`, then the rest of the Northern Sierra (Butte, Tehama, Lassen, Sierra), then `--all`. Log each run with `build/log_ingest.py --kind water`.
- **Tahoe water letters** (7) drafted in `records-requests/outbox/2026-09-23-tahoe-water/`: Lahontan R6, Tahoe Water Suppliers Association, Central Valley R5 west slope, PCWA, NID, EID, South Tahoe PUD; tracker rows `drafted`. `compose.html` there opens each as a filled Gmail compose in spraymapca (u/1). They ask for surface/lake/source-water and permit monitoring, since treated-water results come from the EDT pull.
- Not on the site yet: nothing in index.html reads `data/water/`. Next step once real county files exist is a statewide "tested for herbicides?" layer or table.

## Network sign-ups go to Supabase (2026-09-23)
- **Table `public.network_signups`** (private). One row per email (lower-cased), `lists` = `mailing` / `action`, `source` = site / email / event / manual, `unsubscribed_at` instead of deleting. Upserts go through `public.network_signup(...)`, which merges lists, keeps the first sign-up, and never re-adds someone who unsubscribed.
- **Apply once:** `psql "$DBURL" -f build/network_signups_schema.sql`. Until then the site form falls back to the old pre-filled email, so nobody is lost.
- **Site form** (Donate / Contact / Network modal) POSTs to **`/api/network-signup`** (Edge, uses the existing `SUPABASE_SERVICE_ROLE_KEY`; origin check + honeypot). On any server failure it opens the pre-filled email to spraymapca@gmail.com as before.
- **People who email in, sign up at events, or sent the old "Add me to the SprayMap network" emails:** `DBURL=... python build/network_signup.py --email x@y --name "..." --list mailing --list action --source email`, or `--csv file.csv` (email,name,lists,source,note). The monthly inbox pass should search spraymapca for subject "Add me to the SprayMap network" and import any not yet added. `--unsubscribe x@y`, `--export network.csv` for the mailing tool.

## Region 5 PRA #633 production on the map (2026-11-19)
- A request was made to "load all to map". All 94 held FTP files were inventoried (`build/gen_r5_ftp_records.py`, `SRC_DIR=` the held folder;
  needs poppler, tesseract, pandoc, openpyxl). Only the CEDEN export has pesticide/herbicide rows (Benner Creek 2022; paraquat ND x2 2021).
  WDR files = wastewater monitoring for Plumas Eureka CSD and Whitehawk Ranch; NPS lab PDFs = metals. **No `map_agg` change, no CELLS_KEY bump.**
- New map layers (both on by default, async-from-cache like the water-systems layer): **"Water Board sampling stations - CEDEN (Plumas)"**
  from `data/water/ceden_plumas.json` (47 stations; DF-1..3 skipped there because they have their own layer) and
  **"Wastewater permits - Water Board records (Plumas)"** from `data/water/r5_wdr_facilities.json`.
- `gen_ceden_water.py` now also writes `other_pesticide_results` (paraquat) per station; the published `herbicide_*` counts are unchanged.
- Dixie DF-1..3 now use the Board's own coordinates (DRAFT sheet) instead of road-description estimates.
- Raw files stay off-repo. Keep the hashed file name redacted (`REDACT_SHA` in the generator).

## Home page (2026-11-19, proposal PR)
- New first nav tab **Home** (`#homeview`, `show('home')`). Bare visits to `/` land on it; any deep link (`?tab=`, `?county=`,
  `?region=`, `?ll=`, `?method=`, `?donate=`) skips it, and `?tab=home` opens it. Home is an **overlay above `#mapview`**
  (z-index 1950, under the nav), so the map still builds at full size underneath and `CELLS_KEY` caching is untouched.
- Stats are live: `rpc/map_totals` (mapped, lbs, cells, as_of), the count of `sent` rows in `data/records_requests.json`,
  and the water finding from `data/water/ceden_plumas.json` (`summary` + the Benner note). Nothing is hard-coded; a failed
  source shows a dash.
- The inset is a non-interactive Leaflet map (Esri light-gray tiles) with the 3,000 highest-pound cells from `loadCells()`
  (shared promise, no extra request). Clicking it opens the map.
- Carto `light_all` tiles now return an "API KEY REQUIRED" image (checked 2026-11-19). The main map's Streets basemap was switched to Esri World Street Map (keyless, same server as Satellite).

