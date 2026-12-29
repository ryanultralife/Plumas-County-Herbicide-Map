/* Closed NCDA&CS pesticide cases on the North Carolina state page.
 *
 * <div data-nc-cases></div> is filled from /data/nc/pesticide_cases.json.
 * These are closed cases (investigations and citizen inquiries). A case doesn't
 * necessarily mean a violation was found. They are not counted as applications.
 */
(function (root) {
  'use strict';
  var DATA = '/data/nc/pesticide_cases.json';
  var cache = null;
  var FIELDS = ['total_cases', 'investigations', 'citizen_inquiries', 'herbicide_cases', 'cases_with_civil_penalty', 'civil_penalty_usd'];

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  function load() {
    if (!cache) cache = fetch(DATA).then(function (r) { if (!r.ok) throw new Error('nc cases ' + r.status); return r.json(); })
      .catch(function (e) { cache = null; throw e; });
    return cache;
  }

  function num(n) {
    return String(Math.round(Number(n) || 0)).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
  }

  function money(n) {
    var v = Number(n) || 0;
    var whole = Math.round(v) === v;
    return '$' + (whole ? num(v) : v.toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, ','));
  }

  function countyRows(d) {
    var counties = [];
    var buckets = [];
    (d.by_county || []).forEach(function (row) {
      if (row.bucket_type === 'county') counties.push(row);
      else buckets.push(row);
    });
    counties.sort(function (a, b) { return a.county.localeCompare(b.county); });
    buckets.sort(function (a, b) {
      var order = { multi_county: 0, not_reported: 1 };
      return (order[a.bucket_type] == null ? 9 : order[a.bucket_type]) - (order[b.bucket_type] == null ? 9 : order[b.bucket_type]);
    });
    return counties.concat(buckets);
  }

  function cell(row, key) {
    return key === 'civil_penalty_usd' ? money(row[key]) : num(row[key]);
  }

  function totalsList(t) {
    return '<ul class="nctotals">' +
      '<li><span>Total cases</span><b>' + num(t.total_cases) + '</b></li>' +
      '<li><span>Investigations</span><b>' + num(t.investigations) + '</b></li>' +
      '<li><span>Citizen inquiries</span><b>' + num(t.citizen_inquiries) + '</b></li>' +
      '<li><span>Herbicide cases</span><b>' + num(t.herbicide_cases) + '</b></li>' +
      '<li><span>Cases with civil penalty</span><b>' + num(t.cases_with_civil_penalty) + '</b></li>' +
      '<li><span>Penalty dollars</span><b>' + money(t.civil_penalty_usd) + '</b></li>' +
      '</ul>';
  }

  function table(d) {
    var rows = countyRows(d).map(function (row) {
      var cls = row.bucket_type === 'county' ? '' : ' class="ncbucket"';
      return '<tr' + cls + '><th scope="row">' + esc(row.county) + '</th>' +
        FIELDS.map(function (k) { return '<td>' + cell(row, k) + '</td>'; }).join('') +
        '</tr>';
    }).join('');
    var t = d.totals;
    return '<div class="nctablewrap"><table>' +
      '<thead><tr>' +
      '<th scope="col">County</th>' +
      '<th scope="col">Total</th>' +
      '<th scope="col">Investigations</th>' +
      '<th scope="col">Citizen inquiries</th>' +
      '<th scope="col">Herbicide cases</th>' +
      '<th scope="col">Cases with civil penalty</th>' +
      '<th scope="col">Penalty dollars</th>' +
      '</tr></thead><tbody>' + rows + '</tbody>' +
      '<tfoot><tr><th scope="row">Statewide</th>' +
      FIELDS.map(function (k) { return '<td>' + cell(t, k) + '</td>'; }).join('') +
      '</tr></tfoot></table></div>';
  }

  function html(d) {
    if (!d || !d.totals || !d.by_county) return '';
    var t = d.totals;
    var years = (d.metadata && d.metadata.years) || [2019, 2026];
    var missing = ((d.metadata && d.metadata.counties_without_cases) || []).join(', ');
    return '<style>' +
      '.ncbox{margin-top:22px;background:#111a2b;border:1px solid #1f2a3d;border-radius:12px;padding:0;scroll-margin-top:12px}' +
      '.ncbox>summary{cursor:pointer;list-style:none;padding:16px 18px;font-size:18px;font-weight:700;display:flex;justify-content:space-between;align-items:flex-start;gap:12px}' +
      '.ncbox>summary::-webkit-details-marker{display:none}' +
      '.ncbox>summary:after{content:"Show table";flex:0 0 auto;font-size:13px;font-weight:600;color:#58a6ff;margin-top:3px}' +
      '.ncbox[open]>summary:after{content:"Hide table"}' +
      '.ncbox .ncbody{padding:0 18px 16px}' +
      '.ncbox p{margin:0 0 12px;font-size:14px;color:#9da7b3}' +
      '.nctotals{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,150px),1fr));gap:8px;margin:0 0 14px;padding:0;list-style:none}' +
      '.nctotals li{background:#0d1526;border:1px solid #1f2a3d;border-radius:8px;padding:8px 10px}' +
      '.nctotals span{display:block;font-size:11px;letter-spacing:.04em;text-transform:uppercase;color:#9da7b3}' +
      '.nctotals b{display:block;font-size:18px;margin-top:2px}' +
      '.nctablewrap{overflow-x:auto;-webkit-overflow-scrolling:touch;border:1px solid #1f2a3d;border-radius:8px}' +
      '.ncbox table{width:100%;min-width:640px;border-collapse:collapse;font-size:13px;font-variant-numeric:tabular-nums}' +
      '.ncbox th,.ncbox td{padding:6px 8px;border-bottom:1px solid #1f2a3d;text-align:right;white-space:nowrap}' +
      '.ncbox th:first-child,.ncbox td:first-child,.ncbox tbody th,.ncbox tfoot th{text-align:left;position:sticky;left:0;z-index:1;background:#111a2b}' +
      '.ncbox thead th{color:#9da7b3;font-weight:600;background:#0d1526}' +
      '.ncbox thead th:first-child{z-index:2;background:#0d1526}' +
      '.ncbox tbody tr.ncbucket th,.ncbox tbody tr.ncbucket td{background:#152033;font-weight:600}' +
      '.ncbox tfoot th,.ncbox tfoot td{font-weight:700;border-bottom:0;background:#0d1526}' +
      '.ncbox tfoot th{background:#0d1526}' +
      '.ncbox .ncnote{margin:12px 0 0;font-size:13px}' +
      '@media(max-width:640px){.ncbox>summary{font-size:16px;padding:14px;flex-wrap:wrap}.ncbox .ncbody{padding:0 12px 14px}.ncbox table{font-size:12px}}' +
      '</style>' +
      '<details class="ncbox" id="nc-cases">' +
      '<summary>Closed pesticide cases, ' + years[0] + '\u2013' + years[1] + ' (' + num(t.total_cases) + ')</summary>' +
      '<div class="ncbody">' +
      '<p>These are closed NCDA&amp;CS cases from ' + years[0] + '\u2013' + years[1] +
      '. Of the ' + num(t.total_cases) + ' cases, ' + num(t.investigations) +
      ' are investigations and ' + num(t.citizen_inquiries) +
      ' are citizen inquiries. A case doesn\'t necessarily mean a violation was found. They are not counted as applications.</p>' +
      totalsList(t) +
      table(d) +
      '<p class="ncnote">Herbicide cases are cases whose classification lists herbicide; they are part of the total, not extra cases. ' +
      'Cases reported for two counties are counted once under Multiple counties, and cases with no county are under County not reported. ' +
      (missing ? missing + ' have no cases in this set. ' : '') +
      'Year is the year the case started. Source: NCDA&amp;CS Structural Pest Control and Pesticides Division, closed pesticide cases.</p>' +
      '</div></details>';
  }

  function mount(el) {
    return load().then(function (d) {
      var out = html(d);
      if (out) {
        el.innerHTML = out;
        if (root.location && (root.location.hash === '#nc-cases' || root.location.hash === '#nc-cases-table')) {
          var box = el.querySelector('details');
          if (box) box.open = true;
          el.scrollIntoView();
        }
      }
    }).catch(function () {});
  }

  root.NcCases = { html: html, countyRows: countyRows, num: num, money: money };

  if (typeof document !== 'undefined') {
    var boot = function () {
      Array.prototype.forEach.call(document.querySelectorAll('[data-nc-cases]'), mount);
    };
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
  }
})(typeof window !== 'undefined' ? window : this);
