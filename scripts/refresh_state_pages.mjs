#!/usr/bin/env node
/* Once a day: ask the database to rebuild each state page's prepared document, so records loaded since
   yesterday show. The database refuses to rebuild a state twice within 16 hours, one at a time, and keeps
   the old document when a rebuild would lose more than 30% of a state's records. Uses the same public
   key every page uses. */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const app = fs.readFileSync(path.join(root, 'js/state-app.js'), 'utf8');
const SB = app.match(/var SB = '([^']+)'/)[1];
const KEY = app.match(/var KEY = '([^']+)'/)[1];
export const STATES = 'AL AK AZ AR CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY'.split(' ');

async function refresh(state) {
  const r = await fetch(SB + '/rest/v1/rpc/state_page_refresh', {
    method: 'POST',
    headers: { apikey: KEY, Authorization: 'Bearer ' + KEY, 'Content-Type': 'application/json' },
    body: JSON.stringify({ p_state: state }),
  });
  const text = await r.text();
  if (!r.ok) throw new Error('HTTP ' + r.status + ' ' + text.slice(0, 300));
  const j = JSON.parse(text);
  if (j.did !== 'rebuilt' && j.did !== 'fresh') throw new Error(j.did);
  return j;
}

export async function run(log = console.log) {
  const failed = [];
  for (const s of STATES) {
    let last;
    for (let i = 0; i < 2; i++) {
      try { last = null; const j = await refresh(s); log(s, j.did, j.records, j.before == null ? '' : '(was ' + j.before + ')'); break; }
      catch (e) { last = e; if (i === 0) await new Promise((ok) => setTimeout(ok, 5000)); }
    }
    if (last) { failed.push(s); log(s, 'FAILED', last.message); }
  }
  return failed;
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const failed = await run();
  if (failed.length) { console.error('Not refreshed: ' + failed.join(', ')); process.exit(1); }
  console.log('All ' + STATES.length + ' states are current.');
}
