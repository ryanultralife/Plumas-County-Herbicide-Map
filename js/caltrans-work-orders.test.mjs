import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const read = p => fs.readFileSync(new URL(p, import.meta.url), 'utf8');
const context = { window: {} };
context.window = context;
vm.createContext(context);
vm.runInContext(read('./caltrans-work-orders.js'), context);
const Caltrans = context.CaltransWorkOrders;
const data = JSON.parse(read('../data/caltrans/work_orders.geojson'));
const html = read('../index.html');

function feature(pred) {
  const hit = data.features.find(pred);
  assert.ok(hit, 'expected a matching work-order feature');
  return hit;
}

test('display file is work-order activity and is not an application total', () => {
  assert.equal(data.features.length, 4366);
  assert.equal(data.metadata.record_type, 'caltrans_work_order_activity_not_application');
  assert.match(data.metadata.coverage, /Stanislaus/);
  assert.match(data.metadata.coverage, /San Diego and Imperial/);
  assert.match(data.metadata.flags_note, /null for District 10/);
});

test('popups name work orders, coverage, and source, and never add amounts or totals', () => {
  const popup = Caltrans.popupHtml(feature(f => f.properties.kind === 'chemical_control' && f.properties.district === 'D11'), data.metadata);
  assert.match(popup, /Caltrans work order \/ crew activity, not a confirmed application with a measured amount/);
  assert.match(popup, /District 11/);
  assert.match(popup, /Work order /);
  assert.match(popup, /Stanislaus \(District 10\) and San Diego and Imperial \(District 11\), 2020/);
  assert.match(popup, /Not counted in the map/);
  assert.doesNotMatch(popup, /acres total|total acres|pounds applied|confirmed application occurred/i);
});

test('District 10 null flags read as unknown, and no-spray orders are not shown as spraying', () => {
  const d10 = Caltrans.popupHtml(feature(f => f.properties.district === 'D10' && f.properties.quantity_in_comment == null), data.metadata);
  assert.match(d10, /Quantity mentioned in a comment: Unknown/);
  assert.match(d10, /No-spray comment: Unknown/);

  const none = Caltrans.popupHtml(feature(f => f.properties.kind === 'no_spray'), data.metadata);
  assert.match(none, /Comment mentions no spraying/);
  assert.match(none, /not shown as spraying/);
  assert.doesNotMatch(none, /crew activity, not a confirmed application with a measured amount/);
});

test('low-confidence placement and yard orders stay readable and escaped', () => {
  const low = Caltrans.popupHtml(feature(f => f.properties.confidence === 'Low'), data.metadata);
  assert.match(low, /Location confidence: Low/);
  assert.match(low, /Placement:/);

  const dirty = Caltrans.popupHtml({
    properties: {
      district: 'D11',
      work_order: '<img src=x>',
      date: '2020-01-14',
      activity: 'C21040',
      kind: 'chemical_control',
      county: 'San Diego',
      route: '15',
      from_pm: 'R9.8',
      to_pm: 'R10',
      placement: 'approx-segment-midpoint',
      confidence: 'Moderate',
      product_named_in_comment: false,
      quantity_in_comment: false,
      no_spray_flag: false
    }
  }, data.metadata);
  assert.doesNotMatch(dirty, /<img/);
  assert.match(dirty, /Work order /);
});

test('co-located work orders collapse to one marker group', () => {
  const groups = Caltrans.groupFeatures(data.features, 0);
  assert.ok(groups.length < data.features.length);
  assert.ok(groups.some(g => g.features.length > 1));
  const stacked = groups.find(g => g.features.length > 1);
  const popup = Caltrans.popupHtml(stacked.features, data.metadata);
  assert.match(popup, /work orders at this location/);
  assert.match(popup, /amounts are not added/);
});

test('map wires an off-by-default lazy work-order layer and does not pin CELLS_KEY', () => {
  assert.match(html, /js\/caltrans-work-orders\.js/);
  assert.match(html, /CaltransWorkOrders\.LAYER_LABEL/);
  assert.match(html, /caltransG\._keep=true/);
  assert.match(html, /if\(g\._keep\) continue/);
  assert.match(html, /Caltrans work orders/);
  const layerCall = html.match(/reg\(CaltransWorkOrders\.LAYER_LABEL[\s\S]{0,180}/);
  assert.ok(layerCall, 'work-order layer is registered');
  assert.match(layerCall[0], /,\s*false\)/);
  assert.match(html, /layer==='caltrans'/);
  assert.match(html, /fitCaltransPreview/);
});
