# Spray logs with acres and gallons of mix

Some public records list acres treated and gallons of spray mix, and do not list product amounts. Those logs are published on [/spray-logs/](https://www.spraymapca.org/spray-logs/). They stay out of application totals and spray totals.

Gallons of mix are diluted spray. They are not product amounts and not active-ingredient amounts.

## Format

`sources.json` lists each source. Each source names an input CSV and a column map.

Required input columns, after mapping:

| Field | Meaning |
|---|---|
| `date` | Day of the log entry, `YYYY-MM-DD` |
| `line` | Subdivision or other location group named in the source |
| `acres` | Acres on that entry. Totals add every entry, so ground treated more than once is counted each time. |
| `mix_gallons` | Gallons of diluted spray mix on that entry |

Optional: `campaign`, a short id such as `2026-pre`. If it is missing, the generator groups the source as one campaign.

`sources.json` also holds the public campaign labels, the line-column heading (`Line` unless a source uses another location group), and any campaign note.

The generator writes:

- `entries.csv` — one public row per log entry: source, campaign, date, line, acres, gallons of mix
- `summary.json` — totals by source, campaign, and line
- `spray-logs/index.html` — the public table

Do not map mileposts. Do not add these gallons or acres to spray totals.

## Add a source

1. Put the log CSV in the repo.
2. Add a source object to `sources.json` with `id`, `title`, `agency`, `input`, `columns`, and campaign labels.
3. Run `python3 build/gen_spray_logs.py`, then `python3 build/gen_search_files.py`.
4. Run `python3 build/test_spray_logs.py` and `node --test js/spray-logs.test.mjs`.

The first source is Metrolink right-of-way spray logs for 2022–2026.
