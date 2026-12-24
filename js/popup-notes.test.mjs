import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const html = fs.readFileSync(new URL('../index.html', import.meta.url), 'utf8');

function extractFn(name) {
  const start = html.indexOf('function ' + name + '(');
  assert.notEqual(start, -1, 'missing function ' + name);
  let i = html.indexOf('{', start);
  let depth = 0;
  for (; i < html.length; i++) {
    const ch = html[i];
    if (ch === '{') depth++;
    else if (ch === '}') {
      depth--;
      if (depth === 0) return html.slice(start, i + 1);
    }
  }
  throw new Error('unclosed function ' + name);
}

const context = {
  SRC_META: {
    pur: { label: 'Private - CA PUR' },
    facts: { label: 'Federal - USFS FACTS' },
  },
  CA_COUNTY: { '47': 'Siskiyou', '32': 'Plumas' },
  OWNER_NAMES: { '32213200530': 'SIERRA PACIFIC INDUSTRIES STIRLING CITY' },
  OWNER_AGENTS: {},
};
vm.createContext(context);
vm.runInContext(
  [
    extractFn('decodeGrowerId'),
    extractFn('applicatorInfo'),
    extractFn('cellHasPur'),
    extractFn('srcPopupLabel'),
    extractFn('ownersAreUnnamedIds'),
    extractFn('sectionLocationHtml'),
  ].join('\n'),
  context,
);

const siskiyou = {
  lat: 41.367,
  lon: -122.407,
  src: { pur: [4, 286.9] },
  owners: [['4722474563R', 4]],
};

test('Siskiyou PUR cell is treated as a section-level PUR record', () => {
  assert.equal(context.cellHasPur(siskiyou), true);
  assert.equal(context.cellHasPur({ src: { 'pur-cac-plumas': [3, 95.1] } }), true);
  assert.equal(context.cellHasPur({ src: { facts: [1, 0] } }), false);
  assert.equal(context.srcPopupLabel('pur'), 'CA PUR');
  assert.equal(context.srcPopupLabel('facts'), 'Federal');
  assert.equal(context.ownersAreUnnamedIds(siskiyou.owners), true);
  assert.equal(context.ownersAreUnnamedIds([['32213200530', 8]]), false);
});

test('PUR section popup says the dot is the section center and not a property or landowner', () => {
  const note = context.sectionLocationHtml(siskiyou);
  assert.match(note, /41\.367, -122\.407/);
  assert.match(note, /Location is approximate/);
  assert.match(note, /DPR reports this only to a ~1 sq-mi survey section/);
  assert.match(note, /plotted at the section center/);
  assert.match(note, /does not identify the property or landowner/);
  assert.doesNotMatch(note, /Terrain under the dot/);
});

test('FACTS-only cells keep the existing survey-section line', () => {
  const note = context.sectionLocationHtml({ lat: 39.815, lon: -120.425, src: { facts: [1, 0] } });
  assert.match(note, /marks the reported ~1 sq-mi survey section/);
  assert.doesNotMatch(note, /DPR reports this only/);
});

test('popup builder uses the new source and unnamed-operator labels', () => {
  assert.match(html, /srcPopupLabel\(k\)/);
  assert.match(html, /Operator \/ permit:/);
  assert.match(html, /ownersAreUnnamedIds\(p\.owners\)/);
  assert.doesNotMatch(html, /41\.367/);
  assert.doesNotMatch(html, /-122\.407/);
});
