# SprayMap California — Continuation / Handoff

_Snapshot: **2026-12-13**. `main` tip **`2bc6fc4`** (#102). Deploys via Vercel from `main`. Previous snapshots were 2026-10-22 and 2026-11-19; this rewrite replaces them._

## What this is
A single static **`index.html`** (Leaflet + tabs) backed by **Supabase Postgres**, mapping California's reported pesticide use. Spine = **Plumas + the Northern Sierra** (Butte, Tehama, Lassen, Plumas, Sierra); statewide context around it. Run by the **Plumas Grassroots Collective**, a **registered CA nonprofit** (state filing + EIN, July 2026). Transparency is the point: name the operators, show pounds/acres, and publish the org's own spending. The site **deliberately makes no 501(c)(3) / tax-deductible claim**.

## Live
- **Launched 2026-07-10** at **`spraymapca.org`** (canonical; `www` is the production host, apex 308s to it). Vercel project `plumas-county-herbicide-map`. **Since 2026-12-29 a merge to `main` no longer publishes by itself:** the site publishes once each evening, about 5:10 PM Pacific. See `AGENTS.md`.
- **Vercel Web Analytics** is wired (PR #2). It only collects once Analytics is enabled in the Vercel dashboard; verify that.
- Live totals read from the public `rpc/map_totals` on 2026-12-13: **16,714,325** mapped applications, **38,683** map cells, **816,317,045** lb. Operator names cover **87.6%** of 16,719,586 applications statewide (`data/operator_coverage.json`; 29 of 58 counties at 90% or better, 27 below 80%).

## Backend — source of truth is Supabase, NOT git
The database connection string is held outside the repo; it is a secret and is never echoed or committed. Only the public anon key lives in `index.html` (read-only views). Production project ref: `aykhwsermojstiyrfcnv`.

| Object | State |
|---|---|
| `public.applications` | Statewide CDPR PUR **2020-2024** for all counties; Plumas **2025-2026** from the county's own export; Stanislaus **2025-2026** from the county's open-data service (262,379 rows, loaded 2026-12-04); USFS FACTS (refreshed in early December). **CDPR PUR 2025 is not loaded** (see pending loads). `acres` is populated for roughly 80% of 2020-2023 rows. |
| `public.map_agg` | Materialized view, one cell per ~PLSS section (`round(lat/lon,3)`); drives the map. **38,683** cells on 2026-12-13. **It does not yet have the `n_approx` column** (checked 2026-12-13 through the public REST endpoint: "column map_agg.n_approx does not exist"). |
| `public.juris_agg` | Region/county rollups; `top_owners` = `[owner, count, lbs]`. |
| `public.operator_names` | Operator ids named from county rosters (91.5% of mapped applications statewide per `data/operator_coverage.json`, 2026-12-15). |
| `public.network_signups` | Private table behind `/api/network-signup`; its migration (`20261116223232`) is recorded in `supabase/migrations` (#80). |
| `supabase/migrations` | Holds four recorded migrations. It **cannot build the schema from scratch** (some tables predate it), so the Supabase Preview check fails on code PRs. That failure is expected and not a merge blocker; a baseline migration is the open fix. |

**Client cache key.** `index.html` on `main` has **`CELLS_KEY='map_agg:v21-approx:n,lbs,acres,c,ai,src,owners,meth,n_approx'`** (#79). Bump it whenever `map_agg`'s *data* changes, not only its columns (the built-in revalidation compares row **count** only, so a coordinate-only change can slip through). The page asks for `n_approx`; while the live view lacks it the request 400s and the loader falls back to the previous column set (v20), so the map works but draws no "approximate" rings. After the Caltrans D3 load and the `map_agg` swap below, the live view will match the key. Any later application-row load needs a new key.

## Standing rules
- **Publishing (owner's rule, 2026-12-29).** The site publishes once each evening. No automatic test copies. Urgent fixes and on-purpose previews have their own paths, in `AGENTS.md`.
- Never destructively mutate the shared database; never duplicate data (dedup by `app_id`, upsert on `operator_id`). The Transparency page stays honest: every ledger entry ties to a real receipt, and no tax-exempt claim until it exists.
- **Agency records correspondence** (new requests, 10-day follow-ups, clarifications, thank-yous) is sent automatically from the project mailbox without owner review, and the tracker is kept current.
- **Data-only PRs** (normalizers, incoming files, `data/records_requests.json`, README, summaries) are merged when checks are green. Merge only when `mergeStateStatus` is CLEAN and the `Application counts` check is green; recheck right before merging. Vercel no longer reports on PRs or on `main`, so do not wait for it.
- **Code and UI PRs** (`index.html`, `middleware.js`, `api/`, `supabase/`, anything outside `data/` and `records-requests/`) need the repository owner's sign-off.
- **Replies to people** (partners, volunteers, the public, grant funders, decisions) stay drafts for the owner or a named teammate to send.
- Portal filings are completed in a browser; anything needing a signature, money, or a secret goes to the owner.
- The repo is **public**: never commit local or machine paths, credential file names, portal keys or tokenized links, staff names, or personal emails/phones. Name agencies at office level only. Never fabricate data: every date and status must trace to the project mailbox or a committed file.
- Coordination notes live in this repo's issues and PRs. SprayMap is a separate project from any other organization.
- **Water-test results.** New water pesticide sample results go into `staging.water_monitoring_results` (private; loader `data/water-monitoring/load_water_monitoring.py`) **and** into the public map layer. Do not add them to spray totals, `public.applications`, `map_agg`, or `map_totals`. Do not add the California extract to `data/ingest_log.json`. Out-of-state water-test loads may be logged as `water_tests` and do not count as applications. After the staging load, regenerate the committed extract with `python3 data/water-monitoring/build_public_extract.py --out data/water_tests`. The California map reads `data/water_tests/ca.geojson` on the same toggle as the Plumas CEDEN stations; Iowa, Rhode Island, Minnesota, Texas, Alabama, Kansas, Tennessee and Indiana read `<state>.geojson`. The follow-up sets live in `data/water-monitoring/followup_monitoring_results.csv.gz`, built by `normalize_followup_monitoring.py`. The Bay Area and Southern California sets live in `data/water-monitoring/ca_coast_monitoring_results.csv.gz`, built by `normalize_ca_coast_monitoring.py`; `ca.geojson` is index-packed and unpacked by `js/water-tests.js`. The Indiana set lives in `data/water-monitoring/indiana_monitoring_results.csv.gz`, built by `normalize_indiana_monitoring.py`; the map shows one Indiana result per chemical per sample, preferring ng/L, with ug/L fallbacks for held ng/L results and for unquantified ng/L results paired with a ug/L detection. California coverage and attribution text is in `states.json`. Sites within 150 m of another state follow the border rule in `build_public_extract.py`. State bounds are in `data/water_tests/states.json`. On those state pages the static spray map stays the main map, and `js/state-water-map.js` runs a separate "Water test results" section below it that loads only near view or when toggled on. Keep each page's coverage line current when its extract changes. Non-pesticide exclusions are in `data/water-monitoring/non_pesticide_analytes.json`, and the accounting summary is `data/water-monitoring/public_extract_summary.json`. Open the layer with `/?tab=map&layer=water-tests` (that link frames the California water-test sites, including Plumas, on first load only), `/states/iowa/?layer=water-tests`, `/states/rhode-island/?layer=water-tests`, or the same `?layer=water-tests` link on `/states/minnesota/`, `/states/texas/`, `/states/alabama/`, `/states/kansas/`, `/states/tennessee/` and `/states/indiana/` (state links scroll to the water-test section and turn it on). Public drinking-water results without source coordinates are placed like the Plumas public water systems layer, from `data/water_tests/pws_locations.json` (`python3 data/water-monitoring/build_pws_lookup.py`).

## Pending loads (all waiting on the Supabase IO budget; nothing below is in the database)
Normalizers and CSVs are committed under `data/incoming/2026-12/`; each folder README states the load steps. Loads run in a background shell (see gotchas).

| Item | PR | What it is |
|---|---|---|
| **CDPR PUR 2025, statewide** | #84 | 55 counties, 4,005,457 rows, 149,677,212 lb; same layout as PUR 2024. Skips Alameda, Plumas and Stanislaus (see decisions). Load, then `CELLS_KEY` bump. |
| **Caltrans District 3** work orders 2020-2026 | #77, #79 | 10,033 rows. Check PUR overlap first, then the `loc_quality` migrations in `data/incoming/2026-12/caltrans-d3/sql/` (column, load, flag batches, `map_agg_next`, swap). The swap adds `n_approx` to the live view. |
| **Yuba** permit sites 2020-2026 | #74 | 25,686 site rows; roster 421 permits. Permit sites, not use records. |
| **San Benito CWD** 2024 use reports | #75 | Normalizer only. |
| **County rosters / permit data** | #85-#92, #95, #101, later Dec rosters | **Names loaded 2026-12-15 (#157)**: 8,992 operator ids named from 21 December roster files, statewide named share 87.6% -> 91.5%. Roster ids that are not 7 characters (most of Sonoma and Santa Clara) are still held for an owner-id format check. Permit-site and NOI rows are not use records and stay in the repo. |
| **Lahontan R6 SPoT** station schedule 2018-2025 | #93 | Schedule only. |

Largest naming gaps these loads close (`data/operator_coverage.json`): Ventura 4.3% of 569,966 applications, San Benito 11.1%, Solano 22.1%, Kings 37.6% (awaiting the e-signed form), Yuba 36.2%, Colusa 67.3%, Tuolumne 0%. After any load: `gen_operator_coverage.py`, and `build/log_ingest.py` to append `data/ingest_log.json` (latest entry 2026-12-04, 19 loads).

## Decisions open for the repository owner
1. **CDPR 2025 vs county 2025, replace or add** — for Stanislaus (map holds county source `pur-cac-stanislaus`: 139,395 rows, 4,847,318 lb for 2025; CDPR 2025: 155,677 rows, 5,584,558 lb) and Alameda (county source `pur-cac-alameda`: 5,384 rows for 2025; CDPR 2025: 31,432 rows, 254,628 lb). Plumas stays on its county export (event-grain, 481 events for 2025-2026 vs CDPR's 2,064 rows). The two sources use different id systems, so loading both double-counts. Nothing is removed or deduplicated until decided (`data/incoming/2026-12/pur2025-statewide/README.md`).
2. **Sonoma operator-name call** — one entry on the December Sonoma roster was flagged as a name judgment call in the December data handoff. The specific entry is deliberately not repeated in this public file; the roster is `data/incoming/2026-12/sonoma-2017-2028.csv`.
3. Also still open: whether to fix Supabase Preview with a schema-only baseline migration or limit that check (PR #80 description).

## Portal and signature items
- **Los Angeles County Agricultural Commissioner** — the county's request form must be **printed and signed in ink** (county ordinance); a photo or scan is then emailed. One signed form can cover both the earlier operator-name request (`los-angeles`) and the site-detail request (`la-ag-sites`, form-ready text at `records-requests/outbox/2026-12-04-statewide-w1/08-la-ag-sites-form.txt`).
- **Kings County Agricultural Commissioner** — the completed form came back 2026-10-06 asking for an **e-signature and date** (`kings`, awaiting us).
- **CARB #26-332** — second status follow-up is portal-ready at `records-requests/outbox/2026-11-25/01-carb-26-332-followup-2.txt` and must be pasted into the request thread on CARB's NextRequest portal (not yet submitted).
- **Released records still to download before portal links expire:** Washoe County #26-3749 (about 2027-01-07), Colusa and San Bernardino ag sites (about 2027-01-08), CDPR #26-1234, Ventura ag and San Bernardino public works (about 2027-01-09), Ventura PWA, Sonoma ag, Napa flood control and San Bernardino public works second release (about 2027-01-10), Humboldt (2027-01-11). El Dorado Irrigation District (PRR-2026-272) and South Tahoe PUD released records on 2026-12-08/09 with no expiry stated in their notices; the tracker lists both as still to download. Many of these are already normalized in `data/incoming/2026-12/`; check each tracker row (`delivered` vs `ingested`) before re-downloading.
- Other portals need accounts: USDA Forest Service FOIA (Public Access Link, login.gov) and BLM FOIA (DOI Public Access Link).

## Records tracker and weekly routine
`data/records_requests.json` (214 rows on 2026-12-13) is the canonical per-request log; status vocabulary is in the file. It renders on the **Source Data** tab ("Records requests — the paper trail"); `sent`/`acknowledged` rows with no reply after 30 days show as **follow-up due**. Edit by loading the JSON and dumping with `indent=2, ensure_ascii=False` and a trailing newline so diffs stay minimal; tag new notes `[tracker YYYY-MM-DD]`; set `updated`. Never delete rows. A human marks a row `ingested` only after the data is loaded. The 2026-12-04 statewide waves (about 120 requests) all reach their 10-day mark on **2026-12-14**; many agencies have since taken the 14-day extension (determinations around 2026-12-18 to 2026-12-28). Weekday inbox sweeps update the tracker; a monthly data-asks pass drafts new requests. Neither loads data into the database.

## Outlook: what this field looks like in 5, 10, 25 and 50 years, and what we do now
- **5 years (2031):** Agricultural use reports remain the strongest dataset but still lag by about a year, and non-agricultural, roadside, utility and water-district use stays patchy. Counties are moving to portals and open-data services (Stanislaus already publishes one), so more of this becomes self-serve. **Now:** keep the normalizers and tracker so each new county is a repeatable load, and label every layer with its confidence and lag.
- **10 years (2036):** Expect spray logs and monitoring results to be published as open feeds, and herbicide-specific water testing to be more common than in the Plumas records we hold today, where the forestry herbicides were essentially never tested. **Now:** keep source-cited, dated records so later official data can be checked against what was published before, and keep the "tested for these herbicides? not yet" question explicit.
- **25 years (2051):** Records will be judged as long-run baselines for land, water and health studies; agencies and file formats will have changed. **Now:** open formats (CSV/JSON in git), schema notes in each incoming README, and `app_id` rules that survive a re-import.
- **50 years (2076):** Only documented, source-cited, openly licensed data survives hand-offs between people and organizations. **Now:** write handoffs like this one so a successor can rebuild from the repo and the database alone, keep secrets and personal data out of the public repo, and make no claims the records cannot support.

## PR history through #102
Dates are UTC merge dates. Squash-merge SHAs are listed per PR. #4, #18-#22, #62, #72 and #100 were closed without merging (superseded or duplicate).

| PR | Merged (UTC) | SHA | Title |
|---|---|---|---|
| #1 | 2026-06-24 | 0376970 | Source Data tab, per-dot herbicides & dates, Dixie/acres context, and review fixes |
| #2 | 2026-07-10 | 4b1b12b | Install and Configure Vercel Web Analytics |
| #3 | 2026-08-02 | 8ddc62a | Plumas Working Forests program + site tab |
| #5 | 2026-10-21 | 72df36f | New-data bubble, county water pull, Tahoe water asks, network sign-ups to Supabase |
| #6 | 2026-10-21 | 33277f3 | CONTINUATION.md: refresh to 2026-10-20 (public-repo scrub, post-9/23 replies, PR #5 status) |
| #7 | 2026-10-22 | dd744b2 | Inbox intake 2026-10-20: records request status updates |
| #8 | 2026-10-21 | c5e5fae | Oct water intake: CEDEN Plumas + DPR well-kit normalizers |
| #9 | 2026-10-21 | 3893686 | Copy: Water Board herbicide sampling correction |
| #10 | 2026-10-21 | 2c67373 | Rebase of #5 onto main |
| #11 | 2026-10-22 | 5e8ade9 | Supabase RLS lockdown on loose public tables (applied) |
| #12 | 2026-10-22 | c959521 | CONTINUATION.md: refresh to 2026-10-21 |
| #13 | 2026-10-22 | ffbb736 | Records sweep 2026-10-21: three follow-up drafts |
| #14 | 2026-10-22 | efda77a | Copy: mark Benner Creek hexazinone trace as QA-flagged |
| #15 | 2026-11-16 | 5e413cc | Records sweep 2026-10-26: log Oct 24 sends |
| #16 | 2026-11-16 | f0a2acd | Intake 2026-10-26: Region 5 Water Board PRA reply |
| #17 | 2026-11-16 | a96954c | Add hash manifest for R5 FTP posting (held, not ingested) |
| #23 | 2026-11-16 | 42e4175 | Outbox sync 2026-11-05: Nov 4 sends + DPR contact-confirmation draft |
| #24 | 2026-11-11 | c0aad26 | Benner Creek hexazinone: SPI independent research, no confirmed program/permit link |
| #25 | 2026-11-19 | a810fa8 | R5 PRA #633: inventory all 94 files; CEDEN stations + wastewater permits on the map (no map_agg change) |
| #26 | 2026-11-19 | cc8ef2b | Home page proposal: landing view with live stats + map inset (deep links unchanged) |
| #27 | 2026-11-19 | 373411b | Map: fix Streets basemap (CARTO now requires an API key) with keyless Esri World Street Map |
| #28 | 2026-11-28 | e1d3ed8 | Map: spray-section dots clickable again (second canvas was swallowing clicks) + Data/Source links in popups |
| #29 | 2026-11-30 | bcfbdbf | Outbox 2026-11-20: DPR GWPP Well Kit reply and sent thank-yous |
| #30 | 2026-11-30 | 43361a9 | Outbox 2026-11-25: CARB #26-332 second follow-up (unsubmitted) |
| #31 | 2026-11-28 | f708206 | Tracker: six water-monitoring records requests sent 2026-11-28 |
| #32 | 2026-11-28 | 6f182ac | Tracker: Tahoe Water Suppliers and USFS R5 cost-records requests sent 2026-11-28 |
| #33 | 2026-11-30 | 9e22097 | records: move EID to JustFOIA portal queue with portal-ready copy |
| #34 | 2026-12-01 | 899c68c | records: mark Chester PUD Priority 1 results as delivered |
| #35 | 2026-12-02 | f20ff6a | records: mark EID request filed via JustFOIA (PRR-2026-272) |
| #36 | 2026-12-03 | 32d5b2c | Data: PUR 2024 Tahoe counties + Tahoe water monitoring files |
| #37 | 2026-12-03 | f6f81f9 | records: log Tahoe email requests sent 2026-12-01 and add portal copies |
| #38 | 2026-12-04 | 9154b89 | records: log Tahoe portal filings of 2026-12-03 |
| #39 | 2026-12-04 | 833a96c | Repo hygiene: replace personal names with role placeholders |
| #40 | 2026-12-04 | 8f03351 | records: log portal filings of 2026-12-04 |
| #41 | 2026-12-04 | 7890f67 | records: log SLO and Solano county-form emails of 2026-12-04 |
| #42 | 2026-12-04 | 26562cb | records: log 2026-12-04 agency replies and draft reply copies |
| #43 | 2026-12-04 | 739ce79 | records: revise Lahontan PRA 261122 item d) clarification draft |
| #44 | 2026-12-04 | ee7131c | Data: archive SLO permit/site/commodity reports and update tracker |
| #45 | 2026-12-04 | b4ba48e | Add drafted Washoe County Tahoe herbicide records request |
| #46 | 2026-12-04 | cf851aa | Tracker: Washoe County Tahoe request filed (#26-3749) |
| #47 | 2026-12-04 | 137e1f0 | records: draft partner-county gap requests (Orange, Humboldt, Stanislaus, Fresno, Kern) |
| #48 | 2026-12-04 | 64973ad | Tracker: partner-county batch filed and sent (13 requests) |
| #49 | 2026-12-04 | 720842c | records: statewide wave 1 drafts (10 priority counties) + tracker fixes |
| #50 | 2026-12-05 | f805e0e | gen_operator_coverage: stamp the generated date |
| #51 | 2026-12-04 | 493a766 | Tracker: statewide wave 1, 24 requests sent or filed 12/4 |
| #52 | 2026-12-04 | f472057 | records: statewide wave 2 drafts + Caltrans remainder |
| #53 | 2026-12-04 | 209b320 | records: statewide wave 3 drafts |
| #54 | 2026-12-04 | 5907df8 | Data: CDPR PUR 2024 for the remaining 48 counties (+3.88M rows) |
| #55 | 2026-12-04 | 35c90ef | Tracker: statewide wave 2, all 32 requests sent or filed 12/4 |
| #56 | 2026-12-04 | 5483467 | records: statewide wave 4 drafts (final) |
| #57 | 2026-12-04 | b4316a3 | Tracker: statewide wave 3 requests sent 2026-12-04 |
| #58 | 2026-12-04 | cd71a55 | Tracker: statewide wave 4 + BLM sent 2026-12-04 |
| #59 | 2026-12-04 | 846e14c | Data: Stanislaus county PUR 2025-2026 (+262,379 rows) |
| #60 | 2026-12-04 | 71f30a7 | Tracker: Nevada County PW request sent 2026-12-04 |
| #61 | 2026-12-05 | 1117dac | Data: USFS FACTS refresh (+643 Forest Service treatments) |
| #63 | 2026-12-05 | 243bfcc | Data: San Luis Obispo operator names (+2,470) |
| #64 | 2026-12-05 | f10b843 | Tracker: inbox intake 2026-12-04 status updates |
| #65 | 2026-12-05 | f899da3 | Tracker: USFS R5 FOIA resubmitted 2026-12-04; Oakdale Irrigation email bounced |
| #66 | 2026-12-05 | 683f609 | records: USFS R5 (reference) and Oakdale ID outbox copies |
| #67 | 2026-12-05 | 407cf31 | Tracker: Oakdale ID request filed via web form 2026-12-04 |
| #68 | 2026-12-05 | 77dc635 | Data: CDPR PUR 2022 reload (+199,750) and Inyo/Mono 2020-2021 (+3,073) |
| #69 | 2026-12-05 | fd6dc22 | Map: order map_agg paging by (lat, lon) so pages don't overlap or skip |
| #70 | 2026-12-07 | 6d3f085 | records: 2026-12-07 sweep tracker update (4 rows) |
| #71 | 2026-12-07 | 380ea2c | records: Caltrans D4 clarification + postmile tables |
| #73 | 2026-12-07 | 805c438 | Tracker: Dec 7 afternoon agency mail |
| #74 | 2026-12-08 | ec4a638 | Yuba: normalizer for 2020–26 permit sites (load pending) |
| #75 | 2026-12-08 | 76a5e90 | San Benito CWD: normalizer for 2024 permit use reports (load pending) |
| #76 | 2026-12-08 | bc00fd2 | Tracker: Dec 7 evening agency mail |
| #77 | 2026-12-08 | fa1100f | Caltrans D3: normalizer for 2020–26 work-order usage (load pending) |
| #78 | 2026-12-08 | 0995bd9 | SLO: drop Site Name column from permit-site files |
| #79 | 2026-12-10 | f82be4b | Map: show approximate-location roadside rows as dashed rings (loc_quality / n_approx) |
| #80 | 2026-12-10 | 7eaeed7 | Record two production-applied migrations in supabase/migrations |
| #81 | 2026-12-10 | ceb465f | records: 2026-12-08 sweep — Paradise and Contra Costa PW acknowledged; 10-day follow-ups sent (agencies) and drafted (Association) |
| #82 | 2026-12-10 | 73b4467 | Tracker: Dec 8-10 agency mail — 15 deliveries, acknowledgements, no-records replies, one redirect |
| #83 | 2026-12-11 | f02da31 | Tracker: Santa Cruz Public Works #26-1482 closed, no responsive records |
| #84 | 2026-12-11 | 4803957 | PUR 2025: statewide normalizer for CDPR extract #26-1234 (55 counties, not loaded) |
| #85 | 2026-12-11 | 434884b | Placer: Dec 2026 AgPURs, NOIs, monthly summaries + roster (data only, not loaded) |
| #86 | 2026-12-11 | 8d5a39b | El Dorado + Alpine: P010503 use reports, NOIs, monthly summaries + rosters (data only, not loaded) |
| #87 | 2026-12-11 | fc63b28 | Amador: monthly summary + roster (data only, not loaded) |
| #88 | 2026-12-11 | 893147a | Colusa: permit sites, NOIs, monthly summaries + roster (data only, not loaded) |
| #89 | 2026-12-11 | 9be072b | Solano: permit sites, conditions, NOIs 2020-2026 + roster (data only, not loaded) |
| #90 | 2026-12-11 | 4eea8e6 | Sonoma: permit sites and NOIs + roster (data only, not loaded) |
| #91 | 2026-12-11 | 5808ca9 | San Bernardino: RMP/OIN permit sites, AWM monthly summaries + roster (data only, not loaded) |
| #92 | 2026-12-11 | 15e8264 | Ventura: #26-5467 operator-ID / restricted-material permits + roster (data only, not loaded) |
| #93 | 2026-12-11 | 8353855 | Lahontan R6: SPoT station chemistry schedule 2018-2025 (schedule only, data only) |
| #94 | 2026-12-11 | 833c6af | Tracker: Dec 11 sweep - Humboldt delivered, San Diego clarification, three follow-up drafts |
| #95 | 2026-12-11 | 3d5fd60 | Humboldt: normalize permit sites and NOIs (#26-1935) + roster (data only, not loaded) |
| #96 | 2026-12-11 | 50f65dc | Tracker: Dec 11 sweep - follow-ups, Humboldt thank-you and San Diego clarification sent |
| #97 | 2026-12-11 | bbda656 | Tracker: Tahoe City PUD acknowledged source-water request |
| #98 | 2026-12-12 | a2eb5b3 | records: 2026-12-11 TWSA follow-up sent |
| #99 | 2026-12-12 | 2952445 | Tracker: Dec 11 afternoon replies - Tuolumne Ag delivered, Chester PUD permission, five acknowledgements |
| #101 | 2026-12-12 | 67ff03f | Tuolumne: normalize operator-ID and restricted-material permit sites and NOIs; operator roster (not loaded) |
| #102 | 2026-12-14 | 2bc6fc4 | Tracker: Madera flood control reply, Alameda PWA extension (Dec 11-13) |

# Reference notes (kept from earlier snapshots)

## Hard-won gotchas — read before touching anything

**Coordinates / PLSS**
- A PUR `owner` (GROWER_ID) is `[county 2][year 2][county 2][permit 5]`, e.g. `54205410929`. **`right(owner,7)` = the county permit number** published in CAC rosters. This join is the backbone of operator naming.
- `scraper/lib.py::_section_offset` had its **serpentine inverted** (PLSS numbers from the NE corner; EVEN rows mirror). It placed dots a **median 3.7 mi** (max 5.7) off. The serpentine was fixed, and `comtrs_centroid` later also mirrored south townships and west ranges by negating the whole distance from the township SW corner. Loaders now place records with `lib.plss_centroid` / `lib.co_mtrs_centroid` on the CDPR table `scraper/cdpr_plss_centroids.csv.gz` (CO_MTRS → CEN_LAT84/CEN_LONG84). The corrected approximation is only a flagged fallback (`source='approx'`).
- The July 2026 coordinate repair covered **Butte, Tehama, Lassen, Plumas and Sierra through 2024**. **Statewide repair of already-mapped PUR rows is still pending.** Database coordinates outside that Northern Sierra repair are still the old section approximation, not true PLSS centroids.
- Spine coords came from **BLM CadNSDI** (`gis.blm.gov/caarcgis/.../BLM_CA_CADNSDI/FeatureServer/2`, `returnCentroid=true`, FRSTDIVID = `CA210{tt}0{N/S}0{rrr}0{E/W}0SN{ss}0`). BLM **omits land-grant/unsurveyed areas**, so Butte/Tehama valley came from **CDPR's own PLSS** (`calpip.cdpr.ca.gov/content/groundwater/shapefiles/{County}_County_PLSS_NAD83AlbersCA.zip`) which ships **precomputed `CEN_LAT84`/`CEN_LONG84` + `CO_MTRS`** — a pure attribute join, no GIS math.
- `applications` stores **no comtrs** — re-derivation must join `dpr_data.csv` (year, use_no) → app_id.
- Reversal backups: `data/raw/cpra/coord_backup_pre_plss.csv`, `coord_backup_valley_preupgrade.csv`.

**Operator names — the trap**
- County rosters carry **7-digit permit numbers**; `applications.owner` is **11 chars**. `build/ingest_operator_names.py` stores the id **as-is** → rows that never join. **Use `build/enrich_operator_names.py`**, which joins `right(owner,7)=permnum` and inserts the full owner id (one per year). Add new deliveries as CSVs under `data/incoming/<month>/` (auto-picked up by its `incoming_local()` source) and run:
  `DBURL=... python build/enrich_operator_names.py --only incoming_local`
  **Prefer the low-IO path** for new rosters: `DBURL=... python build/enrich_operator_names_scoped.py <roster.csv> ... --dry-run`, then without `--dry-run` and with `--coverage`. It matches one county per statement through `ix_app_county` with a statement timeout instead of scanning the whole `applications` heap. Proposed index for an even cheaper match: `supabase/proposed/20261215_applications_owner_perm_index.sql` (not applied).

**Postgres / tooling**
- The pooler + the 2-minute tool timeout kill long statements → **run loads, refreshes and `select distinct owner` scans in a background shell**.
- `refresh materialized view concurrently public.map_agg` takes **~9 min**. **`juris_agg` cannot refresh CONCURRENTLY** (no unique index) — and it's **county-grouped, so coordinate-only changes don't affect it**.
- Operator-name changes need **no matview refresh** — the client loads `operator_names` directly and revalidates on count+updated.

**Editing `index.html` (≈370 KB, CRLF)**
- The Read tool refuses it; use Grep to locate and Python to patch. Match with `\r\n` in multi-line patterns.
- **`open(path,'w')` truncates before writing — a mid-write exception leaves the file EMPTY** (this happened; recovered via `git checkout`). Always write to `path+".tmp"` then `os.replace`.
- **One canvas only on the main map.** The map uses `preferCanvas:true`, so any `L.circleMarker`/vector added WITHOUT `renderer:canvas` lands on Leaflet's default renderer: a second full-map canvas stacked above the cells' canvas that swallows every click on the spray dots (this shipped in #25 and was fixed 2026-11-19). Use DOM markers (`L.marker` + `divIcon`) for point layers, or pass the shared `canvas` renderer. Check: `document.querySelectorAll('.leaflet-overlay-pane canvas').length` must be 1.
- Don't `print()` non-ASCII on Windows (cp1252 `UnicodeEncodeError`); put emoji in HTML as entities (`&#127794;`) rather than `\uXXXX` escapes in JS.

**Project mailbox (spraymapca@gmail.com)**
- Records and network mail are handled from this one address; confirm the account before acting. Gmail autosave is not proof a draft saved correctly, so re-open a draft and check its To and Subject before calling it done.
- Gmail filters are not applied through automation; `gmail-filters-spraymapca.xml` in the repo is imported manually (Settings, Filters, Import filters).

## What happened since launch (`4b1b12b`..`6362983`, 10 commits)
- **Coordinate rebuild** — 364,732 Northern Sierra coords (Butte, Tehama, Lassen, Plumas, Sierra through 2024) → true PLSS centroids; water-safe placement re-run (only 1 landed in water); `lib.py` serpentine fixed. Statewide rows outside that repair were not moved.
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

## Local files (gitignored — needed for re-loads)
`data/raw/cpra/`: `dpr_data.csv` (108 MB, CDPR extract 2020–2024, 5 NS counties), the DPR #26-637 workbook, `fresno_permits.csv`, `applications_dpr_2023_2024.csv`, `acres_backfill.csv`, the coord backups, `ns_plss_centroids.csv`. `data/incoming/2026-07/` keeps the **normalized CSVs + README + `normalize.py`** in git; the raw `.xlsx`/`.zip` are ignored.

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
  One row per application. Pounds are the sum of every active ingredient (`lbs_chm_used`); the
  named ingredient is the heaviest one, which also sets the chemical class. A known ingredient
  with no weight keeps its name and leaves the amount blank. Adjuvant-only rows stay blank.
  Matching `build/ingest_dpr_pur.py`. Inserts `ON CONFLICT (app_id) DO NOTHING`.
  Plumas county PUR keeps one row per document and section and sums only that row's product.
  Live database pound totals still reflect the earlier largest-ingredient rule until a separate
  production restatement updates them.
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

## New-data bubble (2026-09-23)
- Floating pill above the donate bubble; follows the "Showing:" county/region. Shows the latest load for that area with a **NEW** tag while under 7 days old; tapping it lists recent loads plus the records requests still open for the area.
- Source: **`data/ingest_log.json`** (committed, like `records_requests.json`). Started with the week of Sep 17-23 only; no older backfill by decision.
- **After every load that changes the site, append a row:** `python build/log_ingest.py --county <County> --kind applications|names|water|fix --source "..." --rows N --summary "..." [--request <tracker id>]`. Real numbers only. Out-of-state loads use `--state` (repeat for multi-state), optional `--county`, optional `--link`, and `--staging-source-id` when the load has a staging source. See `docs/counting-rules.md`.

## Water data, county by county (2026-09-23)
- **`build/edt_water.py`** generalizes the Plumas drinking-water pull to any county (`--county X`, repeatable, or `--all`). One pass over the SDWIS zips in `data/raw/edt/`; writes `data/water/<county>.json` + a rollup `data/water/coverage.json` (which tracked herbicides were ever tested, per county). Shares the analyte list with `gen_edt_plumas.py`; verified to reproduce the Plumas summary exactly (15,037 results / 184 systems / same herbicide counts).
- **Run for the Tahoe counties** (`data/water/alpine.json`, `el-dorado.json`, `nevada.json`, `placer.json`, rolled up in `data/water/coverage.json`, updated 2026-12-01): Alpine 43 systems, El Dorado 143, Nevada 88, Placer 138; no herbicide detections in any of them. The rest of the Northern Sierra and `--all` have not been run. Log each run with `build/log_ingest.py --kind water`.
- **Tahoe water requests** (Lahontan R6, Tahoe Water Suppliers Association, Central Valley R5 west slope and Rancho Cordova, PCWA, NID, EID, South Tahoe PUD, North Tahoe PUD, Tahoe City PUD) are tracked in the records tracker; copies are in `records-requests/outbox/`. They ask for surface, lake, source-water and permit monitoring, since treated-water results come from the EDT pull.
- Nothing in index.html reads `data/water/` yet; a statewide "tested for herbicides?" layer or table is the next step.

## Network sign-ups go to Supabase (2026-09-23)
- **Table `public.network_signups`** (private). One row per email (lower-cased), `lists` = `mailing` / `action`, `source` = site / email / event / manual, `unsubscribed_at` instead of deleting. Upserts go through `public.network_signup(...)`, which merges lists, keeps the first sign-up, and never re-adds someone who unsubscribed.
- **Schema:** applied in production (migration `20261116223232`, recorded in `supabase/migrations` by #80). If the endpoint fails, the site form falls back to the pre-filled email, so nobody is lost.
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

## Nevada burn scars: herbicide plans (2026-12-16)
- Map overlay **"Herbicide plans - Nevada burn scars (2026)"**, on by default, from `data/nevada/burn_scars_2026.json`
  (`build/gen_nv_burn_scars.py`; needs `services3.arcgis.com`, shapely, pyproj). Each fire is its NIFC WFIGS perimeter plus a
  **status** saying how solid the herbicide claim is, with its own outline style:
  - `announced` (purple): **Bug Fire** (2026-NVCCD-030683, 93,733 ac; began in Lassen County, CA, about 11,300 ac on the CA side).
    BLM Carson City District release 2026-10-20: aerial pre-emergent on 18,600 ac of BLM land, product not named.
    FOIA filed 2026-12-15 (tracker `blm-nv-bug-fire-foia`).
  - `reported` (orange): **Hawk Fire** (2026-NVTMFX-030739, 15,083 ac). KOLO 2026-10-30 quotes a Theodore Roosevelt Conservation
    Partnership representative: NDOW plans aerial indaziflam by helicopter, likely the whole scar, then seeding. No agency document seen.
  - `no_decision` (gray): **Bull Fire** (2026-NVTMFX-030869, 1,529 ac). Only Protect Nevada's post: no herbicide decision yet, not
    before fall 2027 (they point to the Forest Service's Carson Ranger District).
- No agency has published a treatment boundary, so every popup says the outline is the whole perimeter and that no record confirms
  an application. Not counted in map totals. People are described by role, never by name. Upgrade a fire's status only on an
  agency document; replace a perimeter with treatment polygons when records arrive.
- Outlines are SVG in their own pane (`burnscar`, z 360, pointer-events none) so they never stack a canvas over the dots. The page's
  global `svg{max-width:100%}` collapsed pane SVGs to 0 px; `.leaflet-pane>svg{max-width:none!important}` fixes that.
- Not mapped yet: **Stallion Fire** (2026-NVTMFX-030698, 40,691 ac): KOLO's account says NDOW will use indaziflam there too, and
  Protect Nevada says BLM's 2026-10-05 rehabilitation decision covers up to 81,544 ac across Bug and Stallion. Also BLM's 2023
  aerial treatment of the 2019 Baccarat Fire scar (3,200 ac) and 400 ac on Dry Valley Road (BLM release 2023-10-13).

## Daily map rebuild (2026-12-31)
- **One map rebuild per day** after the daily data writes, before the evening site publish (see `AGENTS.md`).
- **Tool:** `scripts/daily_map_rebuild.py` with its version-controlled exclusions config `scripts/map_rebuild_holds.json`.
  - `exclude_sources` lists sources stored in `public.applications` that must stay off `public.map_agg` (currently `cpra-madera-ag` and `cpra-mariposa-ag-pur`).
  - `frozen_staged_sources` lists sources with unapplied paused-repair edits in `public.applications` (currently `pur` and `cpra-nevada-ag`); the script preserves their current staged cells from `public._map_next_stage` while rebuilding all other sources live from `public.applications`. Once the statewide repair finishes, empty `frozen_staged_sources` and the script switches automatically to a full single-pass rebuild from `public.applications`.
  - `staged_cell_deltas` holds idempotent, anonymized cell-level deletions for frozen sources (tracked in `staging.map_rebuild_applied_deltas` so re-runs never double-apply).
  - Optional `staging.map_held_app_ids` (`app_id text primary key`) is also honored automatically when present.
- **Daily run order:**
  1. Complete the daily data writes to `public.applications`.
  2. Preview the rebuild read-only and verify before/after totals and per-source deltas:
     `DBURL=... python3 scripts/daily_map_rebuild.py --dry-run`
  3. Apply the rebuild (stages `public._map_next_stage`, swaps `public.map_agg` atomically, and keeps `anon` select grant):
     `DBURL=... python3 scripts/daily_map_rebuild.py --apply`
  4. Verify `SELECT * FROM public.map_totals();` matches the dry-run after totals.
  5. Bump `CELLS_KEY` in `index.html` when map data changes so browsers refresh IndexedDB cache, then let the evening publish ship.
