# Partner organizations (`data/partners.json`)

This file drives the homepage partner-logo strip and the `/partners/` page. Both surfaces read the same committed array and show **only** entries with `"listed": true`.

Partners may appear on the site only after the organization has agreed to be referenced. Do not invent partners, and do not set `listed` to `true` until that consent is recorded.

When the array is empty, or every entry has `listed: false`, the homepage strip stays hidden and `/partners/` shows a short note that partner organizations will appear there, with `spraymapca@gmail.com` as the contact for partnering.

## Schema

`data/partners.json` is a JSON array. Each object:

| Field | Required | Notes |
|---|---|---|
| `slug` | yes | Stable id, lowercase letters, digits, and hyphens. Used as a fallback logo filename. |
| `name` | yes | Organization name shown on the card and used as image `alt` text. |
| `url` | yes | Partner website. `http` or `https` only. Opens in a new tab. |
| `logo` | no | Path under `images/partners/`, for example `images/partners/example-org.png` or `.svg`. If the file is missing, the page shows a text tile with the name or initials. |
| `area` | no | State, county, or region. |
| `blurb` | no | One-line description. |
| `map_url` | no | Optional SprayMap embed or local map (`/states/oregon/` or a full `https` URL). Shown as a secondary link; the card itself still opens `url`. |
| `listed` | yes | Boolean. Only `true` is rendered. Keep `false` until the partner has agreed to be listed. |
| `consent_note` | no | Internal note of when and how consent was given. Not displayed on the site. |

## Adding a partner

1. Confirm the organization agreed to be named and linked.
2. If the organization has a clearly identifiable logo on its own official site, save a small copy as `images/partners/<slug>.png` or `.svg`. Do not use logos from third-party sites. If there is no usable logo, leave `logo` empty and the page will show a text tile.
3. Append an object to `data/partners.json` with `listed: true` and a `consent_note`.
4. Commit those files. No HTML edit is required.

Example (keep `listed` false until consent is on file):

```json
{
  "slug": "example-org",
  "name": "Example Organization",
  "url": "https://example.org/",
  "logo": "images/partners/example-org.png",
  "area": "Example County",
  "blurb": "One-line description of the partner.",
  "map_url": "/states/oregon/",
  "listed": false,
  "consent_note": "Not listed: consent not recorded."
}
```
