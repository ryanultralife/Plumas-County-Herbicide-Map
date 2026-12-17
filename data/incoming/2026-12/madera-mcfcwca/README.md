# Madera County Flood Control & Water Conservation Agency: vegetation management release (GovOutreach #64455)

Released by email 2026-12-16 by the county Water and Natural Resources Department (which staffs the
Agency) for items 1, 3 and 4 of tracker row `mcfcwca-veg-herbicide`; the county considers the request
closed. Nothing was produced for item 2 (monthly use reports to the Agricultural Commissioner), though
the contractor's own DPR monthly summaries are in the item 1 files.

Prepared, **not loaded**. The 13 released files (33 MB) are **not in git** (`data/incoming/**/*.pdf`,
`*.xlsx` are ignored); they are held off-repo and identified by SHA256 in `madera-mcfcwca-file-manifest.csv`.
Signature image attachments in the email are not kept.

| File | Rows | What |
|---|---|---|
| `madera-mcfcwca-file-manifest.csv` | 13 | one row per released file: bytes, pages, pages with a text layer, SHA256, role |
| `madera-mcfcwca-ash-slough-spray-use.csv` | 12 | the Ash Slough spray-use workbook, one row per product line (4 spray events) |
| `madera-mcfcwca-mspur-2025-2026.csv` | 15 lines + 7 zero-use months | the contractor's DPR monthly summary reports (MSPUR), Dec 2025 to Oct 2026 |
| `madera-mcfcwca-invoice-materials-2023.csv` | 8 | herbicide/adjuvant/dye lines on three 2023 contractor invoices |
| `normalize_summary.json` | | counts, checks, gallons by product |

Script: `../normalize_madera_mcfcwca.py RAW_DIR` (needs poppler). It rebuilds every file here.

## Item 1: Ash Slough spray records, Dec 2025 to Dec 2026

The applicator is **River Partners** (a nonprofit restoration contractor) under the project "Madera
Flood, Water & Wildlife Corridors": ground spot-spraying of mechanically grubbed Arundo regrowth in
Ash Slough with a tank mix of Roundup Custom for Aquatic & Terrestrial Use (glyphosate, EPA 524-343),
Habitat (imazapyr, EPA 241-426) and Brandt No Foam A (adjuvant).

| Event | Dates | Reach as written | Area as written | Roundup Custom | Habitat | No Foam A |
|---|---|---|---|---|---|---|
| 1 | 2025-12-03 | Westernmost to Ave 21 | 5 acres (spot spraying) | 2.5 gal | 2.5 gal | 1 gal |
| 2 | 2026-03-16, 17, 19 | Westernmost to Road 8 | 10 acres | 5 gal | 5 gal | 2 gal |
| 3 | 2026-05-21, 22, 26-29 | Ave 21 to CA-152 | 30 acres | 15 gal | 15 gal | 6 gal |
| 4 | 2026-09-15 to 18, 22 to 24 | Westernmost to CA-152 | 35 acres | 17.5 gal | 17.5 gal | 7 gal |

Totals 2025-12 to 2026-12: 40 gal Roundup Custom, 40 gal Habitat, 16 gal adjuvant. The workbook states
"No Chemical Use in ANY Slough Prior to 12/2025" and no use in every other month through Dec 2026.

- **Checks:** the MSPUR product totals match the workbook exactly (16 / 40 / 40 gal), and each report's
  applications sum to its printed Total Applications (3, 9, 18, 21). Two MSPUR pages (Feb 2026 zero-use,
  May 2026) are image-only and were hand-keyed from the page images; the rest come from the text layer.
- Values are as written. The workbook gives the Roundup registration as `524-323-ZG` on events 1 and 4
  and `524-343-ZG` on 2 and 3; the MSPURs give `524-343-ZG` throughout (the correct number), and the
  workbook spells "AQAUTIC". Nothing was corrected in the CSV.
- MSPUR reports in the release run Dec 2025 to Oct 2026 (Nov and Dec 2026 reports not included; the
  workbook says no use those months). Dec 2025, Mar, May and Sep 2026 were submitted to DPR; the
  zero-use months show "Submitted to County".
- **Overlap:** the three Dec 2025 MSPUR lines are in the CDPR PUR 2025 extract (#26-1234) under the same
  license (non-ag, rights of way, no location). The 2026 lines are not in any CDPR release yet.
- Not committed: the applicator license number, the operator's street address and phone (on every
  MSPUR page), and signatures on the CDFW forms.
- **CDFW Routine Maintenance Agreement 1600-2018-0160-R4 verification request forms** (two PDFs,
  signed): Ash Slough work windows 2026-09-16 to 2026-12-15 and December 2026 to 2027-02-14. The
  September form describes herbicide application and Arundo eradication within about 15.76 stream miles
  (about 84,000 linear feet, about 300 acres) of Ash Slough between Avenue 24 and Road 19, downstream
  extent 37.0333, -120.4419, upstream extent 37.1586, -120.1249. Not transcribed beyond this summary.

## Item 3: plans and scope

- Treatment overview map (5 pages, map images): Ash Slough treatment sections between Avenue 21 and
  Avenue 23.5 (Road 8 to Hughes Canal), treatments 12-2025 through 11-2026. Not digitized.
- RFQ-MCFCWCA 2022-01 (vegetation management; scanned, 18 pages), an extended text version (25 pages),
  and the vegetation management scope of work (scanned, 6 pages). Not transcribed.

## Item 4: contracts and invoices

- Madera County Contract **MCC 12433-23** with California Reforestation Inc. (dated 2023-03-07; awarded
  under RFQ 2022-01) and **MCC 13042-25** with ArborWorks, LLC (dated 2025-06-10, term to 2027-12-31,
  as-needed vegetation management under a January 2025 RFP). Scanned; not transcribed.
- Three California Reforestation invoices to the county (work 2023-09-27 to 2023-12-08; mostly chainsaw
  crew labor). Their material lines are in `madera-mcfcwca-invoice-materials-2023.csv`: Roundup Custom
  19.09 gal, Polaris (imazapyr) 7.0525 gal, MOC oil 2 gal and Hilight Blue dye 0.5 gal across the
  three. Invoice 5459 has a text layer; 5393 and 5420 are images and were hand-keyed. No site or
  application dates beyond the invoice work dates; the salesperson line is not committed.

## Load

Not loaded. There is no loader for flood-control spray logs; the rows are four multi-day events
described by reach, without coordinates, and the matching MSPUR lines have no location. River Partners
reports under a license with no permit number, so there is no roster for the operator-name loader.
Placing the events on the map would need a reach geometry for Ash Slough (Ave 21 / Road 8 / CA-152)
and a decision on whether the 2026 lines should precede CDPR's 2026 release.
