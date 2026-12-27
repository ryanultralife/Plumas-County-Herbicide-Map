/* Farm-use estimates on the state pages: paraquat, atrazine, dicamba and 2,4-D, pounds a year.
 *
 * <div data-farm-use="WA"></div> is filled from /data/farm_use_estimates.json (U.S. Geological Survey, built by
 * build/gen_farm_use_estimates.py). These are federal estimates of use on farms, not spray records, and the text says so.
 * A year the USGS has no figure for shows "no data", never zero. 2018 and 2019 are preliminary and carry a star.
 */
(function (root) {
  'use strict';
  var DATA = '/data/farm_use_estimates.json';
  var ORDER = ['paraquat', 'atrazine', 'dicamba', '2,4-D'];
  var cache = null;

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  function load() {
    if (!cache) cache = fetch(DATA).then(function (r) { if (!r.ok) throw new Error('farm use ' + r.status); return r.json(); })
      .catch(function (e) { cache = null; throw e; });
    return cache;
  }

  function rounded(n) {
    var step = n >= 10000 ? 1000 : n >= 1000 ? 100 : 10;
    return Math.round(n / step) * step;
  }

  function num(n) { return String(rounded(n)).replace(/\B(?=(\d{3})+(?!\d))/g, ','); }

  /* pair = [low, high] in pounds, or undefined when the USGS has no figure */
  function range(pair) {
    if (!pair) return 'no data';
    var a = Math.min(pair[0], pair[1]), b = Math.max(pair[0], pair[1]);
    if (b < 5) return 'under 10';
    if (a < 5) return 'up to ' + num(b);
    return rounded(a) === rounded(b) ? num(b) : num(a) + ' to ' + num(b);
  }

  function total(years) {
    return Object.keys(years).reduce(function (t, y) { return [t[0] + years[y][0], t[1] + years[y][1]]; }, [0, 0]);
  }

  function title(name) { return name.charAt(0).toUpperCase() + name.slice(1); }

  function table(d, heading, sub, years) {
    var have = Object.keys(years).map(Number).sort();
    if (!have.length) return '';
    var top = Math.max.apply(null, have.map(function (y) { return Math.max(years[y][0], years[y][1]); })) || 1;
    var rows = d.years.map(function (y) {
      var p = years[y], star = d.preliminary.indexOf(y) >= 0 ? '*' : '';
      var bar = p ? '<i style="width:' + Math.max(1, Math.round(100 * Math.max(p[0], p[1]) / top)) + '%"></i>' : '';
      return '<tr' + (p ? '' : ' class="none"') + '><th scope="row">' + y + star + '</th><td>' + range(p) + bar + '</td></tr>';
    }).join('');
    var span = have.length === 1 ? have[0] : have[0] + '\u2013' + have[have.length - 1];
    return '<div class="fucard"><h3>' + esc(heading) + '</h3>' + (sub ? '<p>' + esc(sub) + '</p>' : '') +
      '<table><thead><tr><th scope="col">Year</th><th scope="col">Pounds, low to high</th></tr></thead><tbody>' + rows +
      '</tbody><tfoot><tr><th scope="row">' + span + '</th><td>' + range(total(years)) + '</td></tr></tfoot></table></div>';
  }

  function html(d, code, stateName) {
    var st = d.states[code];
    if (!st) return '';
    var where = stateName || code, cards = '';
    ORDER.forEach(function (p) {
      cards += table(d, title(p), 'All of ' + where, st[p] || {});
      d.groups.forEach(function (g) {
        if (g.state === code && g.product === p) cards += table(d, title(p) + ', ' + g.name, g.covers, g.years);
      });
    });
    if (!cards) return '';
    return '<style>' +
      '.fubox{margin-top:22px;background:#111a2b;border:1px solid #1f2a3d;border-radius:12px;padding:16px 18px;scroll-margin-top:12px}' +
      '.fubox h2{font-size:18px;margin:0 0 4px}.fubox p{margin:0 0 12px;font-size:14px;color:#9da7b3}' +
      '.fugrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,265px),1fr));gap:14px}' +
      '.fucard{background:#0d1526;border:1px solid #1f2a3d;border-radius:8px;padding:12px 14px}' +
      '.fucard h3{font-size:15px;margin:0}.fucard p{font-size:12px;margin:0 0 6px}' +
      '.fucard table{width:100%;border-collapse:collapse;font-size:13px;font-variant-numeric:tabular-nums}' +
      '.fucard th{text-align:left;font-weight:600;color:#9da7b3;padding:3px 8px 3px 0;vertical-align:top;white-space:nowrap}' +
      '.fucard td{text-align:right;padding:3px 0}.fucard thead th:last-child{text-align:right;padding-right:0}' +
      '.fucard td i{display:block;height:3px;margin:2px 0 0 auto;background:#e3b341;border-radius:2px}' +
      '.fucard tr.none td{color:#8b949e}.fucard tfoot th,.fucard tfoot td{border-top:1px solid #30363d;padding-top:6px;font-weight:700;color:#e6edf3}' +
      '.fubox .funote{margin:12px 0 0;font-size:13px}' +
      '</style><div class="fubox"><h2>Farm-use estimates: paraquat, atrazine, dicamba and 2,4-D</h2>' +
      '<p><b>Federal estimates, not spray records.</b> The U.S. Geological Survey estimated how many pounds farms used each year.</p>' +
      '<div class="fugrid">' + cards + '</div>' +
      '<p class="funote">* Preliminary: the USGS expects to revise 2018 and 2019. No data means the USGS has no figure for that year, not that none was used. ' +
      'The totals add up only the years shown. Figures are rounded. Source: <a href="' + esc(d.source_url) + '">USGS county estimates, 2013\u20132019</a>.</p></div>';
  }

  function mount(el, doc) {
    var code = el.getAttribute('data-farm-use');
    var h1 = doc.querySelector('h1');
    return load().then(function (d) {
      var out = html(d, code, h1 && h1.textContent.trim());
      if (out) { el.id = el.id || 'farm-use'; el.innerHTML = out; if (root.location && root.location.hash === '#' + el.id) el.scrollIntoView(); }
    }).catch(function () {});
  }

  root.FarmUse = { html: html, range: range, total: total, num: num };

  if (typeof document !== 'undefined') {
    var boot = function () { Array.prototype.forEach.call(document.querySelectorAll('[data-farm-use]'), function (el) { mount(el, document); }); };
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
  }
})(typeof window !== 'undefined' ? window : this);
