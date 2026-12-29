# Hancock County, IA 2026 Weed Commissioner's Report (2026-12-29)

Tracker id: ia-hancock-county-roadside-herbicide.

Hancock County released its 2026 Weed Commissioner's Report, a five-page PDF form. The county said a contractor does the roadside spraying and that it keeps no spray logs. Most of the form is blank, including the county name and signatures. The filled fields are the contract spraying answers and the herbicide usage table.

## Staged records

Staging source 180, `ia_hancock_county_weed_commissioner_annual_2026`, holds one unmapped annual usage summary for 2026. It is not a dated application. The Iowa page is unchanged.

| Product as written | Rate | Quantity | To control | In totals |
|---|---|---|---|---|
| Terraview | 3 OZ/AC | 117.03 gallons | Roadside | no, TerraVue is a dry granule |
| Freelexx | 32 OZ/AC | 149.40 gallons | Roadside | yes |
| Premier 90 | 8 OZ/AC | 106.70 gallons | Roadside & Brush | no, a nonionic surfactant |
| Method 240 | 12 OZ/AC | 7.99 gallons | Brush | yes |
| Vastlan | 2 QT/AC | 42.60 gallons | Brush | yes |
| MSM 60 | 1 OZ/AC | 85.2 gallons | Brush | no, a dry product |

## Reference, outside totals

`hancock-ia-program-reference.csv`: 100% of the spray program was contracted at $83.92 per mile, for a total contract cost of $84,926. The county spent $1,870 on herbicide purchases.

## Overlap

No staged Iowa source covers county roadside spraying in Hancock County. The one nearby staged record is a 2025 U.S. Fish and Wildlife Service fuels treatment.

## Questions for the source

1. TerraVue and MSM 60 are dry products. What are the correct quantities and units for the 117.03 and 85.2 listed as gallons?
2. Is the Premier 90 line the nonionic surfactant?

## Build

`python3 normalize_hancock_ia.py "2026 County WC Annual Report.pdf"`
