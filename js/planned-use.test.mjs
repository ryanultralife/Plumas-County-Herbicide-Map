import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const read = p => fs.readFileSync(new URL(p, import.meta.url), 'utf8');
const context = { window: {} };
context.window = context;
vm.createContext(context);
vm.runInContext(read('./planned-use.js'), context);
const Planned = context.PlannedUse;
const data = JSON.parse(read('../data/planned_use/planned_use.geojson'));
const html = read('../index.html');

function feature(pred) {
  const hit = data.features.find(pred);
  assert.ok(hit, 'expected a matching planned-use feature');
  return hit;
}

test('display file is planned use and is not an application total', () => {
  assert.equal(data.features.length, 202);
  assert.equal(data.metadata.application_status, 'planned_use_not_confirmed_application');
  assert.match(data.metadata.label, /Planned use, not a confirmed application/);
  assert.match(data.metadata.acres_note, /Do not sum plan_acres/);
});

test('every popup says planned use and never claims a confirmed application or a summed acreage', () => {
  for (const f of data.features) {
    const popup = Planned.popupHtml(f);
    assert.match(popup, /Planned use, not a confirmed application/);
    assert.match(popup, /Not counted in the map/);
    assert.doesNotMatch(popup, /confirmed application occurred|spraying occurred|was sprayed|acres total|total acres/i);
    if (f.properties.plan_acres == null) assert.doesNotMatch(popup, / acres /);
    else {
      assert.match(popup, / acres /);
      assert.match(popup, new RegExp(f.properties.plan_acres_label.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')));
    }
  }
});

test('timber harvest plans name the CAL FIRE match; emergency notices and NTMPs do not', () => {
  const thp = Planned.popupHtml(feature(f => f.properties.plan_kind === 'THP'));
  assert.match(thp, /Timber harvest plan/);
  assert.match(thp, /CAL FIRE timber harvest plan match/);
  assert.match(thp, /CAL FIRE timber harvest plan layer/);

  const emergency = Planned.popupHtml(feature(f => f.properties.plan_kind === 'emergency_notice'));
  assert.match(emergency, /Emergency notice/);
  assert.match(emergency, /listed in the notice/);
  assert.match(emergency, /not from a CAL FIRE timber harvest plan match/);
  assert.doesNotMatch(emergency, /CAL FIRE timber harvest plan layer/);

  const ntmp = Planned.popupHtml(feature(f => f.properties.plan_kind === 'NTMP'));
  assert.match(ntmp, /Nonindustrial timber management plan/);
  assert.match(ntmp, /not from a CAL FIRE timber harvest plan match/);
  assert.doesNotMatch(ntmp, /CAL FIRE timber harvest plan layer/);
});

test('chemical lists say whether they are plan-specific, notice-wide, or under consideration', () => {
  const planSpecific = Planned.popupHtml(feature(f => (f.properties.notices || []).some(n => n.chemicals_basis === 'per_plan_from_spreadsheet_N06')));
  assert.match(planSpecific, /Listed for this plan/);

  const noticeWide = Planned.popupHtml(feature(f => (f.properties.notices || []).some(n => n.chemicals_basis === 'notice_wide_union_of_per_plan_table')));
  assert.match(noticeWide, /Notice-wide/);

  const considering = Planned.popupHtml(feature(f => (f.properties.notices || []).some(n => n.chemicals_basis === 'notice_wide_candidates_under_consideration')));
  assert.match(considering, /Under consideration/);
});

test('empty fields stay hidden and data is escaped', () => {
  const withheld = Planned.popupHtml(feature(f => f.properties.plan_id === 'timber:withheld-01'));
  assert.doesNotMatch(withheld, /Timber owner:/);
  assert.doesNotMatch(withheld, / acres /);
  assert.match(withheld, /Private landowner \(withheld\)/);

  const dirty = Planned.popupHtml({
    properties: {
      plan_kind: 'THP',
      category: 'timber',
      doc_id: '<img src=x>',
      name: 'A & B <script>',
      county: 'Yuba',
      operators: ['"><svg>'],
      timber_owner: 'Owner',
      notices: [{ year: 2020, letter_date: '2020-02-11', chemicals: ['<b>glyphosate</b>'], chemicals_basis: 'notice_wide_as_stated' }],
      location_method: 'calfire_thp_match',
      confidence: 'medium',
      plan_acres: 12,
      plan_acres_label: 'Harvest plan area, not treated acres'
    }
  });
  assert.doesNotMatch(dirty, /<img|<script|<svg|<b>glyphosate/);
  assert.match(dirty, /A &amp; B &lt;script&gt;/);
  assert.match(dirty, /12 acres/);
  assert.match(dirty, /Harvest plan area, not treated acres/);
});

test('acres without a label are omitted', () => {
  const popup = Planned.popupHtml({
    properties: {
      plan_kind: 'CFIP',
      category: 'cfip_vmp',
      county: 'El Dorado',
      plan_acres: 40,
      location_method: 'source_coordinates',
      confidence: 'medium'
    }
  });
  assert.doesNotMatch(popup, /40 acres/);
});

test('map wires a toggleable planned-use layer that survives a missing file and leaves the cells cache key alone', () => {
  assert.match(html, /js\/planned-use\.js/);
  assert.match(html, /PlannedUse\.LAYER_LABEL/);
  assert.match(html, /plannedG\._keep=true/);
  assert.match(html, /if\(g\._keep\) continue/);
  assert.match(html, /Planned use/);
  assert.match(html, /var CELLS_KEY=/);
  assert.doesNotMatch(html, /planned_use[\s\S]{0,200}map_agg/);
  assert.match(html, /layer==='planned-use'/);
  assert.match(html, /fitPlannedUse/);
});
