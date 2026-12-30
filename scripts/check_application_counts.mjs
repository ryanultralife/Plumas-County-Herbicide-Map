#!/usr/bin/env node
/* Fail when a published count is a section, work-area, or town-row total,
   or when live database totals do not match the published pages. */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const read = (rel) => fs.readFileSync(path.join(root, rel), 'utf8');

const SB_URL = process.env.SUPABASE_URL || 'https://aykhwsermojstiyrfcnv.supabase.co';
const SB_KEY = process.env.SUPABASE_ANON_KEY ||
  'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImF5a2h3c2VybW9qc3RpeXJmY252Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3ODIzNTU3MDIsImV4cCI6MjA5NzkzMTcwMn0.XPBmdHPv0CswsHFynPwhjj3DatzlWIXY2DSPGJOz_WQ';

const failures = [];
function check(ok, message) {
  if (!ok) failures.push(message);
}

function pageLead(html) {
  const m = html.match(/State \/ local public records<\/div><div class="v">([^<]+)<\/div>/) ||
    html.match(/State public records<\/div><div class="v">([^<]+)<\/div>/);
  return m ? m[1] : '';
}

const oregon = read('states/oregon/index.html');
const washington = read('states/washington/index.html');
const vermont = read('states/vermont/index.html');
const oregonMap = read('js/oregon-map.js');
const counting = read('docs/counting-rules.md');

check(pageLead(oregon).startsWith('32,112 notifications'), 'Oregon page must lead with 32,112 notifications');
check(!/77,423 notifications/.test(oregon), 'Oregon page must not call 77,423 work areas notifications');
check(!/the map counts each work area as a record/.test(oregon), 'Oregon note must not count work areas as records');
check(/Statewide a filing counts once/.test(read('js/state-app.js')), 'State pages must count each filing once');
check(oregonMap.includes('notifications_mapped'), 'Oregon map stats must be able to show distinct notifications');

check(pageLead(washington).startsWith('2,035 applications'), 'Washington page must lead with 2,035 applications');
check(!pageLead(washington).includes('14,957'), 'Washington page must not lead with 14,957 section rows');

check(pageLead(vermont).startsWith('211 permits'), 'Vermont page must lead with 211 permits and program entries');
check(!pageLead(vermont).includes('1,543'), 'Vermont page must not lead with 1,543 town rows');

check(/Count applications by distinct application/.test(counting), 'Counting rules doc is missing');
check(/Never count by map section, work area/.test(counting), 'Counting rules doc must forbid section and work-area counts');
check(/sum of every active-ingredient weight/.test(counting), 'Counting rules doc must state the all-ingredient PUR pound sum');
check(/heaviest one/.test(counting), 'Counting rules doc must say the named ingredient is the heaviest one');

async function rpc(name) {
  const r = await fetch(SB_URL + '/rest/v1/rpc/' + name, {
    method: 'POST',
    headers: { apikey: SB_KEY, Authorization: 'Bearer ' + SB_KEY, 'Content-Type': 'application/json' },
    body: '{}',
  });
  if (!r.ok) throw new Error(name + ' HTTP ' + r.status);
  return r.json();
}

const live = process.argv.includes('--live');
if (live) {
  const guard = await rpc('application_count_guard');
  const totals = await rpc('map_totals');
  check(guard.oregon_notifications_mapped === 32112, 'Live Oregon mapped notifications must be 32112, got ' + guard.oregon_notifications_mapped);
  check(guard.oregon_work_areas_mapped === 77423, 'Live Oregon mapped work areas must be 77423, got ' + guard.oregon_work_areas_mapped);
  check(guard.oregon_notifications_mapped < guard.oregon_work_areas_mapped, 'Oregon notification count must stay below the work-area row count');
  check(guard.oregon_source_overlap === 0, 'Oregon FERNS sources must not share notification IDs');
  check(guard.washington_applications === 2035, 'Live Washington applications must be 2035, got ' + guard.washington_applications);
  check(guard.washington_section_rows === 14957, 'Live Washington section rows must be 14957, got ' + guard.washington_section_rows);
  check(guard.washington_applications < guard.washington_section_rows, 'Washington application count must stay below the section-row count');
  check(guard.vermont_row_permits === 149, 'Live Vermont ROW permits must be 149, got ' + guard.vermont_row_permits);
  check(guard.vermont_row_town_rows === 1481, 'Live Vermont town rows must be 1481, got ' + guard.vermont_row_town_rows);
  check(guard.vermont_row_permits < guard.vermont_row_town_rows, 'Vermont permit count must stay below the town-row count');
  check(guard.map_totals_mapped === guard.map_agg_mapped, 'map_totals mapped must equal sum(map_agg.n)');
  check(guard.map_totals_cells === guard.map_agg_cells, 'map_totals cells must equal map_agg row count');
  check(Number(totals.mapped) === guard.map_agg_mapped, 'public map_totals must reconcile with map_agg');
  check(oregon.includes(String(guard.oregon_notifications_mapped).replace(/\B(?=(\d{3})+(?!\d))/g, ',')), 'Oregon page must publish the live notification count');
  check(washington.includes(String(guard.washington_applications).replace(/\B(?=(\d{3})+(?!\d))/g, ',')), 'Washington page must publish the live application count');
}

if (failures.length) {
  console.error('Application count check failed:');
  for (const f of failures) console.error(' - ' + f);
  process.exit(1);
}
console.log(live ? 'Application count check passed (pages and live totals).' : 'Application count check passed (pages).');
