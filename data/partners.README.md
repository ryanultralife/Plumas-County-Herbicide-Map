# Partner organizations (`data/partners.json`)

This file drives the homepage partner-logo strip and the `/partners/` page. Both surfaces read the same committed array and show **only** entries with `"listed": true`.

Partners may appear on the site only after the organization has agreed to be referenced. Do not invent partners, and do not set `listed` to `true` until that consent is recorded.

When the array is empty, or every entry has `listed: false`, the homepage strip stays hidden and `/partners/` shows a short note that partner organizations will appear there, with `spraymapca@gmail.com` as the contact for partnering.

The homepage strip is a headless logo wall: transparent marks sit on the page with open spacing, sized by visual weight rather than forced into matching tiles. The partners page uses the same marks as large thumbnails beside the name, area, and one-line description. Leave `plate_dark` unset unless a mark would disappear without a light plate on a dark background.

## Schema

`data/partners.json` is a JSON array. Each object:

| Field | Required | Notes |
|---|---|---|
| `slug` | yes | Stable id, lowercase letters, digits, and hyphens. Used as a fallback logo filename. |
| `name` | yes | Organization name shown on the listing and used in image `alt` text. |
| `url` | yes | Partner website. `http` or `https` only. Opens in a new tab. |
| `logo` | no | Path under `images/partners/`, for example `images/partners/example-org.png` or `.svg`. Prefer a transparent SVG or PNG of the official header mark. Used on the homepage strip. If the file is missing, the page shows a designed name-and-monogram fallback. |
| `logo_dark` | no | Optional light-on-dark version of `logo`. Used on `/partners/` when the page is in dark mode. The homepage strip stays light and always uses `logo`. |
| `thumbnail` | no | Path under `images/partners/` for the `/partners/` listing. Use a larger copy of the same mark, or a composed preview. If omitted, the page uses `logo`. |
| `thumbnail_dark` | no | Optional dark-theme thumbnail. Falls back to `logo_dark`, then `thumbnail`. |
| `plate_dark` | no | Boolean. Set `true` only when the mark needs a light plate for contrast on a dark background. |
| `area` | no | State, county, or region. |
| `blurb` | no | One-line description. |
| `map_url` | no | Optional SprayMap embed or local map (`/states/oregon/` or a full `https` URL). Shown as a secondary link; the listing itself still opens `url`. |
| `listed` | yes | Boolean. Only `true` is rendered. Keep `false` until the partner has agreed to be listed. |
| `consent_note` | no | Internal note of when and how consent was given. Not displayed on the site. |

## Adding a partner

1. Confirm the organization agreed to be named and linked.
2. From the organization's own official site, save a transparent copy of the header logo, apple-touch icon, or other clearly identifiable mark as `images/partners/<slug>.png` or `.svg`. If the site publishes a light-on-dark version, save that as `images/partners/<slug>-on-dark.png`. If the official mark uses dark ink that would fade on the dark partners page, save a lightened copy as `images/partners/<slug>-on-dark.png` instead of putting the mark on a plate. If a larger copy reads better on `/partners/`, save it as `images/partners/<slug>-thumb.png`. Do not hotlink. If there is no usable logo, leave `logo` empty and the page will show a designed name-and-monogram fallback.
3. Append an object to `data/partners.json` with `listed: true` and a `consent_note`. Point `logo` and `thumbnail` at the files from step 2.
4. Commit those files. No HTML edit is required.

Example (keep `listed` false until consent is on file):

```json
{
  "slug": "example-org",
  "name": "Example Organization",
  "url": "https://example.org/",
  "logo": "images/partners/example-org.png",
  "logo_dark": "images/partners/example-org-on-dark.png",
  "thumbnail": "images/partners/example-org-thumb.png",
  "thumbnail_dark": "images/partners/example-org-thumb-on-dark.png",
  "area": "Example County",
  "blurb": "One-line description of the partner.",
  "map_url": "/states/oregon/",
  "listed": false,
  "consent_note": "Not listed: consent not recorded."
}
```
