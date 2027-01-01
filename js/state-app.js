/* One page for every state, working like the California page: Home, Map, Data & Trends,
   Herbicides & Science, Source Data, Transparency.
   - Loaded from <head> with data-state="OH". Without it (or without JavaScript) the plain state
     page still shows, so nothing is lost for readers or search engines.
   - The dots come from state_page_data(): one prepared document per state. The records behind a
     dot come from state_page_records(): only tidied fields, never the raw record.
   - A solid dot is a reported treatment. A hollow, dashed dot is a plan, a permit or a standing
     route, and never counts as spraying. Farm-use estimates are never drawn as dots.
   - Styles, the Transparency tab and the science cards are copies of California's, written by
     build/gen_state_app.py. */
(function (root) {
  'use strict';
  var SB = 'https://aykhwsermojstiyrfcnv.supabase.co';
  var KEY = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImF5a2h3c2VybW9qc3RpeXJmY252Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3ODIzNTU3MDIsImV4cCI6MjA5NzkzMTcwMn0.XPBmdHPv0CswsHFynPwhjj3DatzlWIXY2DSPGJOz_WQ';
  var CLASS_COLORS = { herbicide: '#3fae5a', insecticide: '#e0883b', fungicide: '#3f7fe0', fumigant: '#b85cc8', rodenticide: '#c8513f', growth_regulator: '#cac33f', adjuvant: '#6b8276', other: '#9a9a9a', unknown: '#6a6a6a' };
  var CLASS_ORDER = ['herbicide', 'insecticide', 'fungicide', 'fumigant', 'rodenticide', 'growth_regulator', 'adjuvant', 'other', 'unknown'];
  var KINDS = {
    t: { word: 'Reported treatments', one: 'Treatment', color: '#2E5E3A' },
    p: { word: 'Plans and notices, not confirmed', one: 'Planned', color: '#3f7fe0' },
    e: { word: 'Permits', one: 'Permit', color: '#8e6bb8' },
    z: { word: 'Standing routes and zones, no dates', one: 'Standing route or zone', color: '#8a8a8a' },
    s: { word: 'Yearly totals', one: 'Yearly total', color: '#6b8276' }
  };
  var KIND_OF = { treated: 't', planned: 'p', permit: 'e', zone: 'z', summary: 's' };
  var KIND_ORDER = ['t', 'p', 'e', 'z', 's'];
  var METHODS = ['unknown', 'aerial', 'ground'];
  var METHOD_LABEL = { aerial: 'By air', ground: 'From the ground', unknown: 'Not reported' };
  var WATER_STATES = { AL: 1, IA: 1, IN: 1, KS: 1, MN: 1, RI: 1, TN: 1, TX: 1 };
  var MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

  function esc(v) { return String(v == null ? '' : v).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function fmt(n) { return Math.round(+n || 0).toLocaleString('en-US'); }
  function clsLabel(c) { return c === 'unknown' ? 'not reported' : String(c).replace('_', ' '); }
  function span(a, b) { return !a ? '' : (a === b ? String(a) : a + '\u2013' + b); }
  function dateText(d, y) {
    var m = /^(\d{4})-(\d{2})(?:-(\d{2}))?$/.exec(d || '');
    if (m && MONTHS[+m[2] - 1]) return MONTHS[+m[2] - 1] + (m[3] ? ' ' + (+m[3]) + ',' : '') + ' ' + m[1];
    return y ? String(y) : 'Date not given';
  }

  /* ---------- pure helpers, tested without a browser ---------- */
  function parseQuery(search) {
    var out = {};
    String(search || '').replace(/^[?#]/, '').split('&').forEach(function (pair) {
      if (!pair) return;
      var eq = pair.indexOf('='), k = eq < 0 ? pair : pair.slice(0, eq), v = eq < 0 ? '' : pair.slice(eq + 1);
      try { k = decodeURIComponent(k.replace(/\+/g, ' ')); v = decodeURIComponent(v.replace(/\+/g, ' ')); } catch (e) { return; }
      if (k && out[k] == null) out[k] = v;
    });
    return out;
  }
  function inRing(ring, x, y) {
    var inside = false;
    for (var i = 0, j = ring.length - 1; i < ring.length; j = i++) {
      var xi = ring[i][0], yi = ring[i][1], xj = ring[j][0], yj = ring[j][1];
      if (((yi > y) !== (yj > y)) && (x < (xj - xi) * (y - yi) / (yj - yi) + xi)) inside = !inside;
    }
    return inside;
  }
  function inPoly(poly, x, y) {
    if (!inRing(poly[0], x, y)) return false;
    for (var i = 1; i < poly.length; i++) if (inRing(poly[i], x, y)) return false;
    return true;
  }
  function ringDist(ring, x, y) {
    var best = Infinity, kx = Math.cos(y * Math.PI / 180);
    for (var i = 1; i < ring.length; i++) {
      var ax = (ring[i - 1][0] - x) * kx, ay = ring[i - 1][1] - y, bx = (ring[i][0] - x) * kx, by = ring[i][1] - y;
      var dx = bx - ax, dy = by - ay, l = dx * dx + dy * dy, t = l ? Math.max(0, Math.min(1, -(ax * dx + ay * dy) / l)) : 0;
      var px = ax + t * dx, py = ay + t * dy, d = px * px + py * py;
      if (d < best) best = d;
    }
    return Math.sqrt(best);
  }
  function boxCounties(counties) {
    counties.forEach(function (c) {
      var b = [Infinity, Infinity, -Infinity, -Infinity];
      c.p.forEach(function (poly) { poly[0].forEach(function (p) { b[0] = Math.min(b[0], p[0]); b[1] = Math.min(b[1], p[1]); b[2] = Math.max(b[2], p[0]); b[3] = Math.max(b[3], p[1]); }); });
      c.b = b;
    });
    return counties;
  }
  /* County index for a point; within tol degrees of the shore or line counts, further out is outside the state (-1). */
  function countyAt(counties, x, y, tol) {
    var i, k, c, near = -1, best = tol;
    for (i = 0; i < counties.length; i++) {
      c = counties[i];
      if (x < c.b[0] || x > c.b[2] || y < c.b[1] || y > c.b[3]) continue;
      for (k = 0; k < c.p.length; k++) if (inPoly(c.p[k], x, y)) return i;
    }
    for (i = 0; i < counties.length; i++) {
      c = counties[i];
      if (x < c.b[0] - tol * 2 || x > c.b[2] + tol * 2 || y < c.b[1] - tol || y > c.b[3] + tol) continue;
      for (k = 0; k < c.p.length; k++) { var d = ringDist(c.p[k][0], x, y); if (d <= best) { best = d; near = i; } }
    }
    return near;
  }
  function countyName(c, st) {
    if (!c) return '';
    if (/\(city\)$/.test(c.n)) return c.n.replace(' (city)', '') + ' (city)';
    if (st === 'LA') return c.n + ' Parish';
    if (st === 'AK' || +c.f.slice(2) >= 510) return c.n;
    return c.n + ' County';
  }
  /* The same mix can be written in any order or case ("Picloram, 2,4-D" and "2,4-D, Picloram"): count it as one product. */
  function mergeProducts(doc) {
    var at = {}, names = [], to = (doc.products || []).map(function (name) {
      var parts = name.split(', ').sort(function (a, b) { return a.toLowerCase() < b.toLowerCase() ? -1 : 1; }), key = parts.join(', ').toLowerCase();
      if (at[key] == null) { at[key] = names.length; names.push(parts.join(', ')); }
      return at[key];
    });
    doc.products = names;
    if (doc.r && doc.r.p) doc.r.p = doc.r.p.map(function (p) { return p < 0 ? -1 : to[p]; });
  }
  var UNNAMED = /^(Private individual|Unknown operator)/;
  /* Turn the prepared document into cells with a county each. Cells outside the state are kept out of every count. */
  function decode(doc, geo, tol) {
    mergeProducts(doc);
    var n = doc.la ? doc.la.length : 0, r = doc.r || {}, rows = (r.c || []).length, i;
    var D = { doc: doc, n: n, rows: rows, r: r, la: new Float64Array(n), lo: new Float64Array(n), cty: new Int16Array(n), start: new Int32Array(n + 1), outside: 0, outsideRows: 0, filings: false };
    for (i = 0; i < n; i++) { D.la[i] = doc.la[i] / 1e5; D.lo[i] = doc.lo[i] / 1e5; }
    var c = 0;
    for (i = 0; i < rows; i++) { while (c <= r.c[i]) D.start[c++] = i; }
    while (c <= n) D.start[c++] = rows;
    var counties = boxCounties((geo && geo.counties) || []);
    for (i = 0; i < n; i++) {
      D.cty[i] = counties.length ? countyAt(counties, D.lo[i], D.la[i], tol) : 0;
      if (D.cty[i] < 0) { D.outside++; for (c = D.start[i]; c < D.start[i + 1]; c++) D.outsideRows += r.a[c]; }
    }
    D.counties = counties;
    (doc.sources || []).forEach(function (s) { if (s.filings != null) D.filings = true; });
    for (i = 0; i < rows; i++) if (r.d[i] === 'p' && doc.sources[r.s[i]].kind === 'permit') r.d[i] = 'e';   /* plans and permits share a first letter in the document */
    return D;
  }
  function cellKey(D, i) {
    var fine = i < D.doc.fine, q = fine ? 100 : 1000;
    return { lat: Math.floor(D.doc.la[i] / q), lon: Math.floor(D.doc.lo[i] / q), coarse: !fine };
  }
  function rowOk(D, j, s) {
    if (s.year != null && D.r.y[j] !== s.year) return false;
    if (s.method && METHODS[D.r.m[j]] !== s.method) return false;
    if (s.src && !s.src[D.r.s[j]]) return false;
    return true;
  }
  /* Statewide a filing counts once; inside one county every place it covers counts, because the filing may start next door. */
  function measure(s) { return s.county != null ? 'a' : 'n'; }
  function scopedCells(D, s) {
    var out = [], r = D.r;
    for (var i = 0; i < D.n; i++) {
      if (D.cty[i] < 0 || (s.county != null && D.cty[i] !== s.county)) continue;
      var a = 0, t = 0, k = {}, kt = {};
      for (var j = D.start[i]; j < D.start[i + 1]; j++) {
        if (!rowOk(D, j, s)) continue;
        a += r.a[j]; k[r.k[j]] = (k[r.k[j]] || 0) + r.a[j];
        if (r.d[j] === 't') { t += r.a[j]; kt[r.k[j]] = (kt[r.k[j]] || 0) + r.a[j]; }
      }
      if (a) out.push({ i: i, a: a, t: t, k: k, top: topKey(t ? kt : k) });
    }
    return out;
  }
  function topKey(m) { var b = null, v = -1; for (var x in m) if (m[x] > v) { v = m[x]; b = x; } return b; }
  function totals(D, s) {
    var r = D.r, m = r[measure(s)] || [], T = { n: 0, places: 0, acres: 0, y0: 0, y1: 0, noYear: 0, noProduct: 0, year: {}, yearT: {}, cls: {}, kind: {}, method: {}, src: {}, prod: {}, op: {}, county: {} };
    function add(o, key, v) { o[key] = (o[key] || 0) + v; }
    for (var i = 0; i < D.n; i++) {
      if (D.cty[i] < 0 || (s.county != null && D.cty[i] !== s.county)) continue;
      var any = 0;
      for (var j = D.start[i]; j < D.start[i + 1]; j++) {
        if (!rowOk(D, j, s)) continue;
        any = 1;
        var v = m[j], y = r.y[j];
        if (r.d[j] === 't') { T.acres += r.ac[j]; }
        add(T.county, D.cty[i], r.a[j]);
        if (!v) continue;
        T.n += v;
        if (y) { add(T.year, y, v); if (r.d[j] === 't') add(T.yearT, y, v); if (!T.y0 || y < T.y0) T.y0 = y; if (y > T.y1) T.y1 = y; } else T.noYear += v;
        add(T.cls, r.k[j], v); add(T.kind, r.d[j], v); add(T.method, METHODS[r.m[j]], v); add(T.src, r.s[j], v);
        if (r.p[j] >= 0) add(T.prod, r.p[j], v); else T.noProduct += v;
        if (r.o[j] >= 0) add(T.op, r.o[j], v);
      }
      T.places += any;
    }
    return T;
  }
  function topList(m, names, lim) {
    return Object.keys(m).map(function (k) { return [names ? names[k] : k, m[k], k]; }).sort(function (a, b) { return b[1] - a[1]; }).slice(0, lim || 15);
  }
  /* Bigger dots hold more records; zoomed out they shrink, so close neighbours stay apart. */
  function radius(a, zoom) { var f = zoom == null || zoom >= 10 ? 1 : zoom >= 8 ? 0.75 : 0.55; return Math.max(3 + (f > 0.55 ? 0.5 : 0), Math.min(3 + Math.sqrt(a) * 0.9, 18) * f); }
  var STATE_CODES = ' AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY ';
  function requestState(q, names) {
    function known(c) { return c && STATE_CODES.indexOf(' ' + c + ' ') >= 0 ? c : ''; }
    var county = q.county || '', m = /,\s*([A-Z]{2})\b\s*\)?\s*$/.exec(county) || /\(([A-Z]{2})\)/.exec(q.agency || '');
    if (m && known(m[1])) return m[1];
    m = /^([A-Za-z ]+) \(Statewide\)$/.exec(county) || /,\s*([A-Z][a-z]+(?: [A-Z][a-z]+)?)$/.exec(county);
    if (m && names && names[m[1].toLowerCase()]) return names[m[1].toLowerCase()];
    m = /^([a-z]{2})-/.exec(q.id || '');
    if (m && known(m[1].toUpperCase())) return m[1].toUpperCase();
    m = /\b([A-Z]{2})\b/.exec(county);
    return m ? known(m[1]) : '';
  }
  function csvCell(x) {
    x = String(x == null ? '' : x);
    if (/^[=+@\t\r]/.test(x) || (/^-/.test(x) && isNaN(+x))) x = "'" + x;   /* spreadsheet formula guard */
    return /[",\n]/.test(x) ? '"' + x.replace(/"/g, '""') + '"' : x;
  }
  /* Starting base layer from ?base=. Empty means Satellite, the map default. */
  function parseBase(raw) {
    var v = String(raw == null ? '' : raw).trim().toLowerCase();
    if (v === 'topo' || v === 'topographic' || v === 'opentopo' || v === 'opentopomap') return 'topo';
    if (v === 'streets' || v === 'street' || v === 'esri') return 'streets';
    if (v === 'sat' || v === 'satellite' || v === 'imagery') return 'sat';
    return '';
  }
  root.StateApp = { parseQuery: parseQuery, parseBase: parseBase, countyAt: countyAt, boxCounties: boxCounties, countyName: countyName, decode: decode, cellKey: cellKey, scopedCells: scopedCells, totals: totals, requestState: requestState, csvCell: csvCell, dateText: dateText, radius: radius };

  var doc = root.document, me = doc && doc.currentScript, CODE = me && me.getAttribute('data-state');
  if (!CODE) return;

  /* ---------- the page ---------- */
  var html = doc.documentElement, Q = parseQuery(root.location.search), H = parseQuery(root.location.hash.indexOf('=') > 0 ? root.location.hash : '');
  function q(k) { return Q[k] != null ? Q[k] : H[k]; }
  /* Styles come in here, not in the page, so the plain page keeps its own look without this script. */
  function sheet(href) { var l = doc.createElement('link'); l.rel = 'stylesheet'; l.href = href; doc.head.appendChild(l); return l; }
  var hide = doc.createElement('style'); hide.textContent = 'html.sa body{background:#f4f6f4}html.sa body>*:not(#stateApp):not(#donateBubble):not(#donateOverlay):not(#sprayStatesOverlay){display:none!important}'; doc.head.appendChild(hide);
  var sheets = [hide, sheet('/vendor/leaflet/leaflet.css'), sheet('/css/site-tabs.css'), sheet('/css/state-app.css')];
  function plain() { html.classList.remove('sa', 'embed'); sheets.forEach(function (s) { s.remove(); }); var a = $('stateApp'), old = $('saOld');
    spots.forEach(function (x) { if (x[1].parentNode) x[1].parentNode.replaceChild(x[0], x[1]); });   /* what the tabs borrowed goes back where it was */
    if (a) a.remove(); if (ledgerCode) ledgerCode.then(function () { ['donateBubble', 'donateOverlay'].forEach(function (id) { var e = $(id); if (e) e.remove(); }); }); if (old) old.removeAttribute('id'); }   /* back to the plain page */
  var spots = [], kept = {};
  html.classList.add('sa');
  var EMBED = q('embed') === '1';
  if (EMBED) html.classList.add('embed');
  var preview = '';
  try {
    if (q('preview')) root.sessionStorage.setItem('spraymap_preview', q('preview'));
    preview = root.sessionStorage.getItem('spraymap_preview') || '';
  } catch (e) { preview = q('preview') || ''; }

  if (q('preview')) try { root.history.replaceState(null, '', root.location.pathname + root.location.search.replace(/([?&])preview=[^&]*&?/, '$1').replace(/[?&]$/, '')); } catch (e) {}

  function $(id) { return doc.getElementById(id); }
  function script(src) { return new Promise(function (ok, no) { var s = doc.createElement('script'); s.src = src; s.onload = ok; s.onerror = function () { no(new Error(src)); }; doc.head.appendChild(s); }); }
  function json(url) { return fetch(url).then(function (r) { if (!r.ok) throw new Error(url + ' ' + r.status); return r.json(); }); }
  function rpc(fn, args) {
    return fetch(SB + '/rest/v1/rpc/' + fn, { method: 'POST', headers: { apikey: KEY, Authorization: 'Bearer ' + KEY, 'Content-Type': 'application/json' }, body: JSON.stringify(args) })
      .then(function (r) { if (!r.ok) throw new Error(fn + ' ' + r.status); return r.json(); });
  }
  /* Shared by fee-pins.js and state-water-map.js too, so Leaflet is only ever loaded once. */
  var leaflet = root.SprayLeaflet = root.L ? Promise.resolve(root.L) : script('/vendor/leaflet/leaflet.js').then(function () { return root.L; });

  var STATE, D = null, GEO = null, TOWNS = null, SCOPE = { county: null, year: null, method: null, src: null };
  var map = null, all = [], shown = [], layers = {}, popupOpen = false, group, canvas, currentBase = 'sat';

  /* names the copied Transparency code expects */
  root.SB_URL = SB; root.SB_KEY = KEY;
  root.collapsifyCards = function (rootEl) {
    if (!rootEl || root.innerWidth >= 600) return;
    Array.prototype.forEach.call(rootEl.querySelectorAll('.card'), function (card) {
      if (card.getAttribute('data-clps')) return;
      var head = card.querySelector('h2, .ltitle'); if (!head) return;
      card.setAttribute('data-clps', '1');
      var body = doc.createElement('div'), n = head.nextSibling;
      while (n) { var nx = n.nextSibling; body.appendChild(n); n = nx; }
      card.appendChild(body);
      head.style.cursor = 'pointer'; head.setAttribute('role', 'button'); head.setAttribute('tabindex', '0'); head.setAttribute('aria-expanded', 'false');
      var car = doc.createElement('span'); car.className = 'sa-car'; car.textContent = ' \u25b8'; head.appendChild(car);
      body.style.display = 'none';
      function flip() { var open = body.style.display !== 'none'; body.style.display = open ? 'none' : ''; car.textContent = open ? ' \u25b8' : ' \u25be'; head.setAttribute('aria-expanded', open ? 'false' : 'true'); }
      head.addEventListener('click', flip);
      head.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); flip(); } });
    });
  };

  var XICON = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M18.901 1.153h3.68l-8.04 9.19L24 22.846h-7.406l-5.8-7.584-6.638 7.584H.474l8.6-9.83L0 1.154h7.594l5.243 6.932ZM17.61 20.644h2.039L6.486 3.24H4.298Z"/></svg>';
  var TABS = [['home', 'Home'], ['map', 'Map'], ['data', 'Data &amp; Trends'], ['sci', 'Herbicides &amp; Science'], ['raw', 'Source Data'], ['ledger', 'Transparency']];
  var BTN = { home: 'bhome', map: 'bmap', data: 'bdata', sci: 'bsci', raw: 'braw', ledger: 'bled' };

  function shell() {
    var name = esc(STATE.name), old = doc.querySelector('body > .wrap');
    var keep = kept;
    if (old) {
      keep.panel = old.querySelector('aside.panel'); keep.figure = old.querySelector('figure.map'); keep.water = old.querySelector('.wt-section');
      keep.nc = old.querySelector('[data-nc-cases]'); keep.farm = old.querySelector('[data-farm-use]'); keep.fee = old.querySelector('[data-fee-pins]'); keep.chem = old.querySelector('.chem-maps');
      old.id = 'saOld';
      Object.keys(keep).forEach(function (k) { if (keep[k]) { var m = doc.createComment(k); keep[k].parentNode.insertBefore(m, keep[k]); spots.push([keep[k], m]); } });
    }
    var nav = '<div id="nav">' + TABS.map(function (t) { return '<button type="button" id="' + BTN[t[0]] + '" data-tab="' + t[0] + '">' + t[1] + '</button>'; }).join('') +
      '<button type="button" id="bstates" data-state-switcher="open" aria-haspopup="dialog">States</button><a class="navx navpartners" href="/partners/">Partners</a>' +
      '<a class="navx" href="https://x.com/SprayMap" target="_blank" rel="noopener noreferrer" aria-label="@SprayMap on X" title="@SprayMap on X">' + XICON + '<span>@SprayMap</span></a></div>';
    var home = '<div id="homeview" role="region" aria-label="SprayMap ' + name + ' home"><div class="hm"><div class="hm-hero"><div>' +
      '<p class="hm-kick">SprayMap ' + name + ' &middot; Plumas Grassroots Collective</p><h1>See what was sprayed near you, and who sprayed it.</h1>' +
      '<p class="hm-lead" id="saLead">SprayMap puts ' + name + '&rsquo;s public pesticide records on one map: what was used, where, when, and by which agency or company, wherever the record says so.</p>' +
      '<div class="hm-cta"><a class="hm-btn pri" href="?tab=map" data-go="map">Explore the map</a><a class="hm-btn" href="?tab=data" data-go="data">What we found</a>' +
      '<button type="button" class="hm-btn" data-state-switcher="open">Switch state</button><button type="button" class="hm-btn org" id="saJoin">Join the network</button></div></div>' +
      '<div class="hm-inset-block"><div class="hm-inset"><div id="homeInsetMap" aria-hidden="true"></div></div>' +
      '<a class="hm-inset-open" href="?tab=map" data-go="map" aria-label="Open the full interactive map"><span class="hm-ilabel"><span>Preview: places in ' + name + ' with records.</span><b>Open the map &rarr;</b></span></a></div></div>' +
      '<div class="hm-stats" aria-live="polite"><div class="hm-stat"><div class="n" id="hmMapped">&hellip;</div><div class="l">records on the map</div></div>' +
      '<div class="hm-stat"><div class="n" id="hmPlaces">&hellip;</div><div class="l">places on the map you can click</div></div>' +
      '<div class="hm-stat"><div class="n" id="hmAcres">&hellip;</div><div class="l">acres reported treated. Land treated twice counts twice</div></div>' +
      '<div class="hm-stat"><div class="n" id="hmReq">&hellip;</div><div class="l">public-records requests sent to agencies in ' + name + '</div></div></div>' +
      '<p class="hm-asof" id="hmAsOf">Live totals from the map database.</p>' +
      '<div class="hm-cards"><a class="hm-card" href="?tab=map" data-go="map"><h3>The map</h3>Every record we hold with a location. Tap a dot for the product, the date and who did the work, wherever the record gives them.</a>' +
      '<a class="hm-card" href="/states/"><h3>All 50 states</h3>Open any other state&rsquo;s map. Use the States button any time to jump.</a>' +
      '<a class="hm-card" href="/partners/"><h3>Partners</h3>Organizations that work with SprayMap. See who is listed and how to partner.</a>' +
      '<a class="hm-card" href="?tab=sci" data-go="sci"><h3>Herbicides &amp; science</h3>The products named in these records, farm-use maps for common herbicides, and where to read the research.</a>' +
      '<a class="hm-card" href="?tab=data" data-go="data"><h3>Data &amp; trends</h3>Totals by year, county, pesticide class, product and operator, plus federal farm-use estimates.</a>' +
      '<a class="hm-card" href="?tab=raw" data-go="raw"><h3>Source data &amp; records requests</h3>Where every number comes from, the downloads, and what we have asked agencies for.</a>' +
      '<a class="hm-card" href="?tab=ledger" data-go="ledger"><h3>Transparency</h3>Who runs SprayMap and how every dollar is spent.</a>' +
      '<button type="button" class="hm-card" id="saJoin2"><h3>Join, contact or donate</h3>Get updates, send us records, or support the project.</button></div>' +
      '<div id="saChem"></div><section class="hm-partners" data-partners-strip-wrap hidden aria-label="Partner organizations"><div class="hm-partners-head"><h2>Partners</h2></div><div class="hm-partners-track" data-partners-strip></div></section>' +
      '<p class="hm-foot">Records differ by state. Some agencies publish every application, others only permits, plans or standing routes, and many have not answered yet. Each record says which kind it is.</p>' +
      '<p class="hm-social"><a class="xfollow" href="https://x.com/SprayMap" target="_blank" rel="noopener noreferrer">' + XICON + '@SprayMap on X</a> &middot; <a href="/chemicals/">Chemicals</a> &middot; <a href="/partners/">Partners</a> &middot; <a href="/spray-logs/">Spray logs</a></p></div></div>';
    var bar = '<div id="scopebar"><span class="sl">Showing:</span><span class="placewrap"><input id="placeSearch" type="search" placeholder="Town or county" aria-label="Search for a town or county in ' + name + '" autocomplete="off" spellcheck="false" role="combobox" aria-expanded="false" aria-controls="placeResults"><div id="placeResults" role="listbox"></div></span>' +
      '<select id="scopeCounty" aria-label="County"><option value="">All counties</option></select><select id="scopeYear" aria-label="Year"><option value="">All years</option></select>' +
      '<span class="sl">Type:</span><select id="scopeMethod" aria-label="How it was applied"><option value="">All</option><option value="aerial">By air</option><option value="ground">From the ground</option><option value="unknown">Not reported</option></select>' +
      '<button type="button" id="saReset">Statewide</button><button type="button" id="shareBtn" title="Copy a link that opens this exact view">&#128279; Share</button><button type="button" id="embedBtn" title="Copy HTML that puts this map on another site">Embed</button><span id="scopeNote" class="sn"></span></div>';
    var views = '<div id="mapview"><div id="map" role="application" aria-label="Interactive map of pesticide records across ' + name + '. Data &amp; Trends has the same figures as tables."></div>' +
      '<button type="button" id="mapStat">Loading ' + name + '&hellip;</button><a id="embedCredit" href="https://www.spraymapca.org/states/' + STATE.slug + '/" target="_blank" rel="noopener">SprayMap ' + name + '</a></div>' +
      '<div id="dataview"><div class="wrap"><div id="dataWrap"><p class="sa-wait">Loading&hellip;</p></div><div id="dataKeep"></div></div></div>' +
      '<div id="sciview"><div class="wrap"><div id="sciHead"></div><div id="sciCards"><p class="sa-wait">Loading&hellip;</p></div></div></div>' +
      '<div id="rawview"><div class="wrap"><div id="srcWrap"></div><div class="card"><h2>Records on the map</h2><p class="sub" id="rawSub"></p><div class="rawctrls"><input id="rawq" type="search" placeholder="Search product, work, operator, county&hellip;" aria-label="Search records"><select id="rawsrc" aria-label="Source"><option value="">All sources</option></select><button type="button" id="rawcsv">Download CSV</button></div>' +
      '<div id="rawcount" class="note" aria-live="polite"></div><div class="sa-scroll"><table class="rawtbl"><thead><tr id="rawhead"></tr></thead><tbody id="rawbody"></tbody></table></div><button type="button" id="rawmore" class="sa-more" hidden>Show more</button></div><div id="feeKeep"></div><section id="recent-additions" class="recent-additions" aria-labelledby="recent-additions-title" hidden></section><div id="rrWrap"></div></div></div>' +
      '<div id="ledgerview"><div class="wrap" id="ledgerWrap"><p class="sa-wait">Loading ledger&hellip;</p></div></div>';
    var app = doc.createElement('div'); app.id = 'stateApp'; app.innerHTML = nav + home + bar + views;
    doc.body.insertBefore(app, doc.body.firstChild);

    if (keep.panel) {
      var card = doc.createElement('div'); card.className = 'card'; card.innerHTML = '<h2>' + name + ' at a glance</h2><p class="sub">State totals, with the U.S. Geological Survey&rsquo;s estimates of farm use. The estimates are not spray records, so they are never drawn as dots. These figures were worked out separately from the map, so they can count things that it leaves out, such as fertilizer and records with no location.</p>';
      if (keep.figure) card.appendChild(keep.figure);
      card.appendChild(keep.panel); $('dataKeep').appendChild(card);
    }
    [keep.nc, keep.farm, keep.water].forEach(function (el) { if (el) $('dataKeep').appendChild(el); });
    if (keep.fee) $('feeKeep').appendChild(keep.fee);
    if (keep.chem) $('saChem').appendChild(keep.chem);

    app.addEventListener('click', function (e) {
      var t = e.target.closest ? e.target.closest('[data-go],[data-tab]') : null;
      if (!t || e.metaKey || e.ctrlKey) return;
      e.preventDefault(); show(t.getAttribute('data-go') || t.getAttribute('data-tab'));
    });
    $('saJoin').onclick = $('saJoin2').onclick = function () { donate(true); };
    $('mapStat').onclick = function () { this.classList.toggle('msopen'); };
    if (root.innerWidth > 560) $('mapStat').classList.add('msopen');
    if (root.SprayStateSwitcher && !EMBED) root.SprayStateSwitcher.refresh();
    layout();
    if (root.ResizeObserver) new root.ResizeObserver(function () { layout(); if (map) map.invalidateSize(false); }).observe($('scopebar'));
    html.classList.add('sa-ready');
  }

  /* The selector wraps onto more lines on a phone: keep every view starting right below it. */
  function layout() {
    var top = (EMBED ? 0 : 46) + $('scopebar').offsetHeight + 'px';
    ['mapview', 'dataview', 'sciview', 'rawview', 'ledgerview'].forEach(function (id) { $(id).style.top = top; });
  }
  function donate(join) {
    ledgerCode.then(function () { root.openDonate(); if (join) root.setTimeout(function () { var n = $('netName'); if (n) { n.scrollIntoView({ block: 'center' }); n.focus(); } }, 250); });
  }
  var ledgerCode = null, sciLoaded = false, reqLoaded = false, dirty = { data: true, raw: true, sci: true };

  function show(tab) {
    if (!BTN[tab]) tab = 'home';
    root._curTab = tab;
    var views = { home: 'homeview', map: 'mapview', data: 'dataview', sci: 'sciview', raw: 'rawview', ledger: 'ledgerview' };
    Object.keys(views).forEach(function (k) {
      var on = k === tab || (tab === 'home' && k === 'map');   /* Home lies over the map, so the map keeps its size */
      $(views[k]).style.display = on ? 'block' : 'none';
      $(BTN[k]).classList.toggle('active', k === tab);
      if (k === tab) $(BTN[k]).setAttribute('aria-current', 'page'); else $(BTN[k]).removeAttribute('aria-current');
    });
    var v = $(views[tab]); if (v) v.scrollTop = 0;
    if (tab === 'map' && map) root.setTimeout(function () { if (fitLater) { fitScope(); redraw(); } else map.invalidateSize(true); }, 30);
    if (tab === 'ledger') ledgerCode.then(function () { root.loadLedger(); });
    if (tab === 'raw') loadRequests();
    if (tab === 'sci') loadScience();
    render();
  }
  root.show = show;

  function render() {
    if (!D) return;
    var t = root._curTab;
    if (t === 'home') inset();
    if (t === 'data' && dirty.data) { dirty.data = false; $('dataWrap').innerHTML = dataHtml(); root.collapsifyCards($('dataview')); }
    if (t === 'raw' && dirty.raw) { dirty.raw = false; renderSources(); renderRaw(); }
    if (t === 'sci' && dirty.sci) { dirty.sci = false; renderSciScope(); }
  }

  /* ---------- scope ---------- */
  function where() { return SCOPE.county != null ? countyName(D.counties[SCOPE.county], CODE) : STATE.name; }
  function setScope(patch, fit) {
    Object.keys(patch).forEach(function (k) { SCOPE[k] = patch[k]; });
    $('scopeCounty').value = SCOPE.county == null ? '' : SCOPE.county; $('scopeYear').value = SCOPE.year == null ? '' : SCOPE.year; $('scopeMethod').value = SCOPE.method || '';
    dirty.data = dirty.raw = dirty.sci = true;
    if (map) { map.closePopup(); all = scopedCells(D, SCOPE); if (fit) fitScope(); redraw(); }
    mapStat(); render();
  }
  var fitLater = false;   /* a hidden map has no size, so fit it when it is first shown */
  function fitScope() {
    var b = null;
    if (!$('map').offsetWidth) { fitLater = true; return; }
    fitLater = false; map.invalidateSize(false);
    if (SCOPE.county != null) { var c = D.counties[SCOPE.county].b; b = [[c[1], c[0]], [c[3], c[2]]]; }
    else if (STATE.box) b = STATE.box;
    if (b) { map.options.zoomSnap = 0.25; map.fitBounds(b, { padding: [10, 10], animate: false }); map.options.zoomSnap = 1; }   /* fill the screen, then whole steps again */
  }
  function wireScope() {
    $('scopeCounty').innerHTML = '<option value="">All ' + (CODE === 'LA' ? 'parishes' : CODE === 'AK' ? 'areas' : 'counties') + '</option>' + D.counties.map(function (c, i) { return '<option value="' + i + '">' + esc(countyName(c, CODE).replace(/ (County|Parish)$/, '')) + '</option>'; }).join('');
    var ys = {}; D.r.y && D.r.y.forEach(function (y) { if (y) ys[y] = 1; });
    $('scopeYear').innerHTML = '<option value="">All years</option>' + Object.keys(ys).sort().reverse().map(function (y) { return '<option>' + y + '</option>'; }).join('');
    $('scopeCounty').onchange = function () { setScope({ county: this.value === '' ? null : +this.value }, true); };
    $('scopeYear').onchange = function () { setScope({ year: this.value === '' ? null : +this.value }); };
    $('scopeMethod').onchange = function () { setScope({ method: this.value || null }); };
    $('saReset').onclick = function () { setScope({ county: null, year: null, method: null, src: null }, true); };
    $('shareBtn').onclick = function () { copy(root.location.origin + root.location.pathname + viewQuery(false), this, 'Link copied'); };
    $('embedBtn').onclick = function () { copy('<iframe src="' + root.location.origin + root.location.pathname + viewQuery(true).replace(/&/g, '&amp;') + '" title="SprayMap ' + STATE.name + '" style="width:100%;height:560px;border:0;" loading="lazy" referrerpolicy="strict-origin-when-cross-origin"></iframe>', this, 'Embed code copied'); };
    search();
  }
  function viewQuery(embed) {
    var p = [], t = root._curTab, onMap = embed || t === 'map' || t === 'home';
    if (!onMap) p.push('tab=' + t);
    if (SCOPE.county != null) p.push('county=' + encodeURIComponent(D.counties[SCOPE.county].n));
    if (SCOPE.year != null) p.push('year=' + SCOPE.year);
    if (SCOPE.method) p.push('method=' + SCOPE.method);
    if (q('layer') && SCOPE.src) p.push('layer=' + encodeURIComponent(q('layer')));
    if (onMap && map) { var c = map.getCenter(); p.push('ll=' + c.lat.toFixed(4) + ',' + c.lng.toFixed(4), 'z=' + Math.round(map.getZoom())); }
    if (onMap && currentBase && currentBase !== 'sat') p.push('base=' + currentBase);
    if (embed) p.push('embed=1');
    return p.length ? '?' + p.join('&') : '';
  }
  function copy(text, btn, done) {
    var was = btn.innerHTML;
    function ok() { btn.textContent = done; root.setTimeout(function () { btn.innerHTML = was; }, 1700); }
    if (root.navigator.clipboard && root.navigator.clipboard.writeText) root.navigator.clipboard.writeText(text).then(ok, function () { root.prompt('Copy this:', text); });
    else root.prompt('Copy this:', text);
  }
  function search() {
    var box = $('placeSearch'), list = $('placeResults'), hits = [], cur = -1;
    function close() { list.style.display = 'none'; box.setAttribute('aria-expanded', 'false'); cur = -1; }
    function pick(h) {
      close(); box.value = h.label;
      if (h.county != null) { setScope({ county: h.county }, true); if (root._curTab === 'home') show('map'); return; }
      if (SCOPE.county != null) setScope({ county: null });
      show('map'); map.setView([h.lat, h.lon], 13, { animate: false });
    }
    function draw() {
      list.innerHTML = hits.length ? hits.map(function (h, i) { return '<button type="button" role="option" data-i="' + i + '"' + (i === cur ? ' class="on" aria-selected="true"' : '') + '>' + esc(h.label) + '<small>' + esc(h.sub) + '</small></button>'; }).join('') : '<button type="button" disabled>No town or county by that name</button>';
      list.style.display = 'block'; box.setAttribute('aria-expanded', 'true');
    }
    box.addEventListener('focus', function () { if (!TOWNS) TOWNS = json('/data/us/towns/' + CODE.toLowerCase() + '.json').then(function (j) { return j.towns; }).catch(function () { TOWNS = null; return []; }); });
    box.addEventListener('input', function () {
      var s = box.value.trim().toLowerCase(); if (s.length < 2) { close(); return; }
      (TOWNS || Promise.resolve([])).then(function (towns) {
        if (box.value.trim().toLowerCase() !== s) return;
        hits = [];
        D.counties.forEach(function (c, i) { var n = countyName(c, CODE); if (n.toLowerCase().indexOf(s) === 0) hits.push({ label: n, sub: 'County totals and map', county: i }); });
        var a = towns.filter(function (t) { return t[0].toLowerCase().indexOf(s) === 0; }), b = towns.filter(function (t) { return t[0].toLowerCase().indexOf(' ' + s) > 0; });
        a.concat(b).slice(0, 8).forEach(function (t) { var k = countyAt(D.counties, t[2], t[1], 0.05); hits.push({ label: t[0], sub: k >= 0 ? countyName(D.counties[k], CODE) : STATE.name, lat: t[1], lon: t[2] }); });
        cur = -1; draw();
      });
    });
    box.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { close(); return; }
      if (list.style.display !== 'block' || !hits.length) return;
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); cur = (cur + (e.key === 'ArrowDown' ? 1 : hits.length - 1) + (cur < 0 && e.key === 'ArrowUp' ? 1 : 0)) % hits.length; draw(); }
      if (e.key === 'Enter') { e.preventDefault(); pick(hits[Math.max(cur, 0)]); }
    });
    list.addEventListener('mousedown', function (e) { var b = e.target.closest('button[data-i]'); if (b) { e.preventDefault(); pick(hits[+b.getAttribute('data-i')]); } });
    box.addEventListener('blur', function () { root.setTimeout(close, 150); });
  }

  /* ---------- map ---------- */
  function limit() { var small = root.innerWidth < 600, z = map.getZoom(); return z < 7 ? (small ? 2000 : 3000) : (small ? 3500 : 7000); }
  function visible(filter) {
    var cs = filter ? all.filter(filter) : all, lim = limit();
    if (cs.length > lim) {
      var b = map.getBounds().pad(0.15), s = b.getSouth(), n = b.getNorth(), w = b.getWest(), e = b.getEast();
      cs = cs.filter(function (c) { return D.la[c.i] >= s && D.la[c.i] <= n && D.lo[c.i] >= w && D.lo[c.i] <= e; });
      if (cs.length > lim) {   /* too many to draw: keep the fullest dot in each small square of the screen, so no area looks empty */
        var z = map.getZoom(), size = root.innerWidth < 600 ? 8 : 7, best = {};
        cs.forEach(function (c) { var p = map.project([D.la[c.i], D.lo[c.i]], z), k = Math.floor(p.x / size) + '_' + Math.floor(p.y / size); if (!best[k] || c.a > best[k].a) best[k] = c; });
        cs = Object.keys(best).map(function (k) { return best[k]; });
        if (cs.length > lim) cs = cs.sort(function (a, b2) { return b2.a - a.a; }).slice(0, lim);
      }
    }
    return cs;
  }
  function dot(c, color, n, hollow, ring) {
    var L = root.L, o = { renderer: canvas, radius: radius(n, map.getZoom()), weight: 0.7, color: '#ffffff', opacity: 0.9, fillColor: color, fillOpacity: 0.9 };
    if (hollow) { o.color = color; o.weight = 2; o.opacity = 1; o.dashArray = '4 3'; o.fillOpacity = 0.14; }
    if (ring) { o.color = color; o.weight = 2.5; o.fill = false; o.opacity = 0.95; }
    var m = L.circleMarker([D.la[c.i], D.lo[c.i]], o);
    m.on('click', function (e) { L.DomEvent.stopPropagation(e); openDot(c.i); });
    return m;
  }
  var DRAW = {};
  function register(control, label, fn, on) {
    var g = root.L.layerGroup(); g._draw = fn; layers[label] = g; control[label] = g; if (on) g.addTo(map); return g;
  }
  function redraw() {
    if (!map) return;
    Object.keys(layers).forEach(function (k) { var g = layers[k]; if (g._draw && map.hasLayer(g)) { g.clearLayers(); g._draw(g); } });
    mapStat();
  }
  function rowsOf(i, test) { for (var j = D.start[i], n = 0; j < D.start[i + 1]; j++) if (rowOk(D, j, SCOPE) && test(j)) n += D.r.a[j]; return n; }
  function buildMap() {
    var L = root.L;
    var topo = L.tileLayer('https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png', { maxZoom: 17, attribution: '&copy; OpenTopoMap (CC-BY-SA), OpenStreetMap' });
    var streets = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}', { maxZoom: 19, attribution: 'Tiles &copy; Esri &mdash; Esri, HERE, Garmin, USGS, &copy; OpenStreetMap contributors' });
    var sat = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', { maxZoom: 19, attribution: 'Esri' });
    var askedBase = parseBase(q('base'));
    currentBase = askedBase || 'sat';
    var startLayer = currentBase === 'topo' ? topo : currentBase === 'streets' ? streets : sat;
    map = L.map('map', { center: [39, -96], zoom: 6, preferCanvas: true, layers: [startLayer] });
    map.on('baselayerchange', function (e) {
      currentBase = e.layer === topo ? 'topo' : e.layer === streets ? 'streets' : 'sat';
    });
    root._saMap = map;
    try { map.dragging._draggable.options.clickTolerance = 22; } catch (e) {}
    canvas = L.canvas({ padding: 0.5, tolerance: root.innerWidth < 600 ? 14 : 6 });
    map.createPane('hydro'); map.getPane('hydro').style.zIndex = 350; map.getPane('hydro').style.pointerEvents = 'none';
    L.tileLayer('https://basemap.nationalmap.gov/arcgis/rest/services/USGSHydroCached/MapServer/tile/{z}/{y}/{x}', { pane: 'hydro', opacity: 0.9, maxZoom: 16, attribution: 'USGS National Map - Hydrography' }).addTo(map);
    map.createPane('lines'); map.getPane('lines').style.zIndex = 360; map.getPane('lines').style.pointerEvents = 'none';
    var svg = L.svg({ pane: 'lines' });
    function outline(polys, o) { return L.polyline([].concat.apply([], polys.map(function (p) { return p.map(function (ring) { return ring.map(function (c) { return [c[1], c[0]]; }); }); })), Object.assign({ pane: 'lines', renderer: svg, interactive: false }, o)); }
    outline(GEO.outline, { color: '#ffffff', weight: 2, opacity: 0.85 }).addTo(map);
    all = scopedCells(D, SCOPE);

    var over = {}, src = D.doc.sources || [];
    register(over, '\u25c9 All records', function (g) { visible().forEach(function (c) { dot(c, CLASS_COLORS[c.top] || '#8a8a8a', c.a, !c.t).addTo(g); }); }, true);
    var have = {}, haveK = {}; D.r.k.forEach(function (k, j) { have[k] = 1; haveK[D.r.d[j]] = 1; });
    if (Object.keys(have).length > 1) CLASS_ORDER.forEach(function (k) { if (have[k]) register(over, '\u25c9 ' + clsLabel(k), function (g) { visible(function (c) { return c.k[k]; }).forEach(function (c) { dot(c, CLASS_COLORS[k], c.k[k], !rowsOf(c.i, function (j) { return D.r.k[j] === k && D.r.d[j] === 't'; })).addTo(g); }); }); });
    if (Object.keys(haveK).length > 1) KIND_ORDER.forEach(function (d) { if (haveK[d]) register(over, (d === 't' ? '\u25cf ' : '\u25cc ') + KINDS[d].word, function (g) { visible(function (c) { return rowsOf(c.i, function (j) { return D.r.d[j] === d; }); }).forEach(function (c) { dot(c, KINDS[d].color, rowsOf(c.i, function (j) { return D.r.d[j] === d; }), d !== 't').addTo(g); }); }); });
    if (src.filter(function (s) { return s.mapped; }).length > 1) src.forEach(function (s, x) { if (s.mapped) register(over, '\u25a3 ' + esc(s.label), function (g) { visible(function (c) { return rowsOf(c.i, function (j) { return D.r.s[j] === x; }); }).forEach(function (c) { dot(c, '#d6604d', rowsOf(c.i, function (j) { return D.r.s[j] === x; }), false, true).addTo(g); }); }); });
    register(over, '\u25a6 County lines', null).addLayer(outline([].concat.apply([], D.counties.map(function (c) { return c.p; })), { color: '#ffffff', weight: 1, opacity: 0.7 }));
    if (WATER_STATES[CODE]) {
      var wg = L.layerGroup(); over['&#9678; Water test results, not spraying'] = wg;
      var wantWater = q('layer') === 'water-tests', loadWater = function () { loadWater = null;
      script('/js/drinking-water-sources.js').catch(function () {}).then(function () { return script('/js/water-tests.js'); }).then(function () { root.WaterTests.fill(wg, map, CODE); }).catch(function () {}); };
      map.on('overlayadd', function (e) { if (e.layer === wg && loadWater) loadWater(); });
      if (wantWater) { wg.addTo(map); loadWater(); }   /* otherwise off at first, so it does not cover the spray records */
    }
    if (root.FeePins) { var fg = L.layerGroup(); root.FeePins.fill(fg, CODE).then(function () { if (fg.getLayers().length) { ctl.addOverlay(fg, '<b>$</b> Agencies that asked for a fee'); if (!EMBED) fg.addTo(map); } }); }
    var ctl = L.control.layers({ 'Streets (Esri)': streets, Topographic: topo, Satellite: sat }, over, { collapsed: true }).addTo(map);
    var Loc = L.Control.extend({ options: { position: 'topleft' }, onAdd: function () {
      var w = L.DomUtil.create('div', 'leaflet-bar locate-ctl'), b = L.DomUtil.create('button', '', w); b.type = 'button'; b.textContent = 'Locate me';
      L.DomEvent.disableClickPropagation(w);
      b.onclick = function () { map.locate({ setView: true, maxZoom: 12 }); }; return w; } });
    new Loc().addTo(map);
    map.on('locationerror', function () { note('Your location is not available. The map stays where it is.'); });
    legend(have, haveK);
    map.on('overlayadd', function (e) { if (e.layer._draw && !e.layer.getLayers().length) e.layer._draw(e.layer); });
    map.on('overlayremove', function (e) { if (e.layer._draw) e.layer.clearLayers(); });
    var timer = null;
    map.on('popupopen', function () { popupOpen = true; });
    map.on('popupclose', function () { popupOpen = false; if (all.length > limit()) later(); });
    function later() { root.clearTimeout(timer); timer = root.setTimeout(function () { if (!popupOpen) redraw(); }, 250); }
    map.on('moveend', function () { if (!popupOpen && (all.length > limit() || map._saZ !== map.getZoom())) later(); map._saZ = map.getZoom(); });
    map.on('click', function (e) {
      var t = e.originalEvent && e.originalEvent.target; if (popupOpen || (t && t.closest && t.closest('.leaflet-control,.leaflet-popup,.leaflet-marker-icon'))) return;
      var best = null, bd = 1e9, slop = root.matchMedia && root.matchMedia('(pointer:coarse)').matches ? 30 : 12;
      if (!map.hasLayer(layers['\u25c9 All records'])) return;
      visible().forEach(function (c) { var d = map.latLngToContainerPoint([D.la[c.i], D.lo[c.i]]).distanceTo(e.containerPoint); if (d <= radius(c.a, map.getZoom()) + slop && d < bd) { bd = d; best = c; } });
      if (best) openDot(best.i);
    });
    var ll = /^(-?[\d.]+),(-?[\d.]+)$/.exec(q('ll') || ''), z = parseInt(q('z'), 10);
    if (q('region') === 'coast-range' && CODE === 'OR' && !ll) map.setView([44.35, -123.65], 8, { animate: false });
    else if (ll && Math.abs(+ll[1]) <= 90 && Math.abs(+ll[2]) <= 180) map.setView([+ll[1], +ll[2]], z >= 3 && z <= 19 ? z : 11, { animate: false });
    else fitScope();
    if (!map._loaded) map.setView([D.la[0] || 39, D.lo[0] || -96], 6, { animate: false });
    map._saZ = map.getZoom();
    redraw();
    root.addEventListener('resize', function () { map.invalidateSize(true); });
  }
  function note(text) {
    var n = $('saNote') || doc.createElement('div'); n.id = 'saNote'; n.className = 'locate-note on'; n.setAttribute('role', 'status'); n.textContent = text; $('mapview').appendChild(n);
    root.setTimeout(function () { n.remove(); }, 5000);
  }
  function legend(have, haveK) {
    var lg = root.L.control({ position: 'bottomright' });
    lg.onAdd = function () {
      var d = root.L.DomUtil.create('div', 'legend'), rows = CLASS_ORDER.filter(function (k) { return have[k]; }).map(function (k) { return '<span class="ring" style="background:' + CLASS_COLORS[k] + '"></span> ' + clsLabel(k) + (k === 'unknown' ? ' <span class="sa-dim">(record omits the product)</span>' : ''); });
      if (Object.keys(haveK).length > 1 || !haveK.t) rows.push('<span class="ring sa-hollow"></span> dashed: a plan, permit or standing route, not confirmed spraying');
      if (WATER_STATES[CODE]) rows.push('<span class="ring sa-water"></span> water test, not spraying');
      if (root.FeePins) rows.push(root.FeePins.swatch(16) + ' agency that asked for a fee (its home town, not a spray site)');
      d.innerHTML = '<button type="button" class="lgh" aria-expanded="false"><b>Map key</b> <span>\u25b8</span></button><div class="lgbody" hidden><span class="sa-dim">A dot gathers the records within about 100 yards. Bigger dots hold more. Color is the main pesticide class.</span><br>' + rows.join('<br>') + '</div>';
      root.L.DomEvent.disableClickPropagation(d);
      var h = d.querySelector('.lgh'), b = d.querySelector('.lgbody');
      h.onclick = function () { b.hidden = !b.hidden; h.setAttribute('aria-expanded', String(!b.hidden)); h.lastChild.textContent = b.hidden ? '\u25b8' : '\u25be'; };
      return d;
    };
    lg.addTo(map);
  }
  function mapStat() {
    var el = $('mapStat'); if (!el || !D) return;
    var T = totals(D, SCOPE), more = map && all.length > limit() ? ' \u00b7 zoom in to see every dot' : '';
    el.innerHTML = '<span class="msi"></span><span class="msfull"> <b>' + fmt(T.n) + '</b> record' + (T.n === 1 ? '' : 's') + ' \u00b7 <b>' + fmt(T.places) + '</b> places \u00b7 ' + esc(SCOPE.county != null ? where() : 'statewide') + (SCOPE.src ? ' \u00b7 ' + esc(srcNames()) : '') + (SCOPE.method ? ' \u00b7 ' + METHOD_LABEL[SCOPE.method].toLowerCase() : '') + (T.y0 ? ' \u00b7 ' + span(T.y0, T.y1) : '') + more + '</span>';
    $('scopeNote').textContent = where();
  }
  function srcNames() { return D.doc.sources.filter(function (s, i) { return SCOPE.src[i]; }).map(function (s) { return s.label; }).join(', '); }

  /* ---------- the records behind a dot ---------- */
  function list(m, names, lim) { return topList(m, names, lim).map(function (x) { return esc(x[0]) + ' (' + fmt(x[1]) + ')'; }).join('<br>'); }
  function openDot(i) {
    var el = doc.createElement('div'), r = D.r, n = 0, m = { k: {}, d: {}, p: {}, o: {}, s: {}, m: {} }, y0 = 0, y1 = 0, ac = 0, key = cellKey(D, i);
    function add(o, k, v) { o[k] = (o[k] || 0) + v; }
    for (var j = D.start[i]; j < D.start[i + 1]; j++) {
      if (!rowOk(D, j, SCOPE)) continue;
      var a = r.a[j], y = r.y[j]; n += a; add(m.k, r.k[j], a); add(m.d, r.d[j], a); add(m.s, r.s[j], a); if (r.m[j]) add(m.m, METHODS[r.m[j]], a);
      if (r.p[j] >= 0) add(m.p, r.p[j], a); if (r.o[j] >= 0) add(m.o, r.o[j], a);
      if (r.d[j] === 't') ac += r.ac[j];
      if (y) { if (!y0 || y < y0) y0 = y; if (y > y1) y1 = y; }
    }
    var places = {}; Object.keys(m.s).forEach(function (x) { var p = D.doc.sources[x].place; if (p) places[p] = 1; });
    var h = '<b>' + esc(countyName(D.counties[D.cty[i]], CODE)) + '</b><br><b>' + fmt(n) + '</b> record' + (n === 1 ? '' : 's') + (y0 ? ' \u00b7 ' + span(y0, y1) : '') + (ac >= 0.1 ? '<div class="sa-ac"><b>' + (ac < 10 ? ac.toFixed(1) : fmt(ac)) + '</b> acres reported treated</div>' : '');
    h += '<div class="sa-loc">\ud83d\udccd ' + D.la[i].toFixed(key.coarse ? 2 : 4) + ', ' + D.lo[i].toFixed(key.coarse ? 2 : 4) + '</div>';
    if (key.coarse) h += '<div class="sa-warn"><b>Location is approximate.</b> The dot is at the middle of an area about a square mile in size. It does not point to a property.</div>';
    Object.keys(places).forEach(function (p) { h += '<div class="sa-warn">' + esc(p) + '</div>'; });
    h += '<b>What the record is:</b><ul class="sa-ul">' + KIND_ORDER.filter(function (d) { return m.d[d]; }).map(function (d) { return '<li><span style="color:' + KINDS[d].color + '">' + (d === 't' ? '\u25cf' : '\u25cc') + '</span> ' + KINDS[d].word + ': ' + fmt(m.d[d]) + '</li>'; }).join('') + '</ul>';
    h += '<b>By type:</b><ul class="sa-ul">' + CLASS_ORDER.filter(function (k) { return m.k[k]; }).map(function (k) { return '<li><span style="color:' + CLASS_COLORS[k] + '">\u25cf</span> ' + clsLabel(k) + ': ' + fmt(m.k[k]) + '</li>'; }).join('') + '</ul>';
    if (Object.keys(m.p).length) h += '<b>Top products:</b><br><span class="sa-dk">' + list(m.p, D.doc.products, 5) + '</span><br>';
    if (Object.keys(m.m).length) h += '<b>How applied:</b> ' + Object.keys(m.m).map(function (k) { return METHOD_LABEL[k].toLowerCase() + ' ' + fmt(m.m[k]); }).join(' \u00b7 ') + '<br>';
    if (Object.keys(m.o).length) h += '<b>Who did or filed it:</b><br><span class="sa-dk">' + list(m.o, D.doc.operators, 5) + '</span><br>';
    h += '<b>Source:</b> ' + topList(m.s, D.doc.sources.map(function (s) { return s.label; }), 6).map(function (x) { return esc(x[0]) + ' ' + fmt(x[1]); }).join(' \u00b7 ');
    h += '<div class="sa-recs"><b>Each record at this dot</b><div class="sa-list"><span class="sa-dim">Loading the records\u2026</span></div></div>';
    h += '<div class="sa-links">More: <a href="?tab=data" data-go="data">Totals in Data &amp; Trends</a> \u00b7 <a href="?tab=raw" data-go="raw">Source data &amp; downloads</a></div>';
    el.innerHTML = h; el.className = 'sa-pop';
    var pop = root.L.popup({ maxWidth: 330, minWidth: 240, maxHeight: Math.min(400, Math.max(220, root.innerHeight - 220)), autoPanPaddingTopLeft: root.L.point(12, 60) }).setLatLng([D.la[i], D.lo[i]]).setContent(el).openOn(map);
    var at = 0, box = el.querySelector('.sa-list');
    function page() {
      rpc('state_page_records', { p_state: CODE, p_lat: key.lat, p_lon: key.lon, p_coarse: key.coarse, p_key: preview || null, p_limit: 10, p_offset: at }).then(function (j) {
        if (!j.rows) throw 0;
        var ul = box.querySelector('ul'); if (!ul) { box.innerHTML = '<ul class="sa-rows"></ul>'; ul = box.firstChild; }
        ul.insertAdjacentHTML('beforeend', j.rows.map(recordHtml).join(''));
        at += j.rows.length;
        var b = box.querySelector('button'); if (b) b.remove();
        if (at < j.total && j.rows.length) { b = doc.createElement('button'); b.type = 'button'; b.className = 'sa-more'; b.textContent = 'Show more (' + fmt(j.total - at) + ' left)'; b.onclick = function () { b.disabled = true; page(); }; box.appendChild(b); }
        var sc = pop._contentNode, y = sc ? sc.scrollTop : 0; pop.update(); if (sc) sc.scrollTop = y;
      }).catch(function () { box.innerHTML = '<span class="sa-dim">The records could not be loaded. Close this and tap the dot again.</span>'; });
    }
    page();
    return pop;
  }
  function recordHtml(x) {
    var d = KIND_OF[x.k] || 't', what = x.w && !/^chemical$/i.test(x.w) ? x.w : (KINDS[d].one), extra = x.x || {};
    var facts = [x.p, x.ac > 0 ? (+x.ac).toLocaleString('en-US', { maximumFractionDigits: 2 }) + ' acres' : '', x.o].filter(Boolean).map(esc).join(' \u00b7 ');
    var more = Object.keys(extra).map(function (k) { return esc(k) + ': ' + esc(extra[k]); }).join(' \u00b7 ');
    return '<li><b>' + (d === 'p' && x.d ? 'Planned from ' : '') + esc(dateText(x.d, x.y)) + '</b>' + (d === 't' ? '' : ' <span class="sa-tag">' + KINDS[d].one + '</span>') + '<br>' + esc(what) + (facts ? '<br>' + facts : '') + (x.p ? '' : '<br><span class="sa-dim">Product not named in the record</span>') + (more ? '<br><span class="sa-dim">' + more + '</span>' : '') + '</li>';
  }

  /* ---------- Data & Trends ---------- */
  function bars(items) {
    var max = items.reduce(function (m, x) { return Math.max(m, x[1]); }, 0) || 1;
    return '<div class="bars">' + items.map(function (x) { return '<div class="bar"><span class="bl" title="' + x[0] + '">' + x[0] + '</span><span class="bt"><span class="bf" style="width:' + Math.max(1, Math.round(100 * x[1] / max)) + '%;background:' + (x[3] || '#2E5E3A') + '"></span></span><span class="bv">' + fmt(x[1]) + (x[2] ? ' <span class="bsub">' + x[2] + '</span>' : '') + '</span></div>'; }).join('') + '</div>';
  }
  function table(head, rows) { return '<table><thead><tr><th>#</th><th style="text-align:left">' + head + '</th><th>Records</th></tr></thead><tbody>' + rows.map(function (x, i) { return '<tr><td>' + (i + 1) + '</td><td style="text-align:left">' + esc(x[0]) + '</td><td>' + fmt(x[1]) + '</td></tr>'; }).join('') + '</tbody></table>'; }
  function dataHtml() {
    var T = totals(D, SCOPE), w = esc(where()), h = [], src = D.doc.sources;
    h.push('<div class="card"><h2>' + w + ': what the records show</h2><p class="sub">Use the selector above to pick a county, a year or a type.</p><div class="datedbanner"><b>Public records with a location.</b> ' + fmt(T.n) + ' records' + (T.y0 ? ' (' + span(T.y0, T.y1) + ')' : '') + '. These are only the records agencies have published or sent us, so a county with few records may simply not have answered yet.</div></div>');
    h.push('<div class="kpis"><div class="kpi"><div class="n">' + fmt(T.n) + '</div><div class="l">Records on the map</div></div><div class="kpi"><div class="n">' + fmt(T.kind.t || 0) + '</div><div class="l">Of those, reported treatments</div></div><div class="kpi"><div class="n">' + fmt(T.acres) + '</div><div class="l">Acres reported treated. Land treated twice counts twice</div></div><div class="kpi"><div class="n">' + (span(T.y0, T.y1) || '\u2014') + '</div><div class="l">Years covered</div></div></div>');
    if (!T.n) return h.join('') + '<div class="card" style="margin-top:16px"><h2>No records here yet</h2><p>No record on the map matches this choice.</p></div>';
    h.push('<div style="height:16px"></div>');
    var ys = Object.keys(T.year).sort(), showY = ys.length > 16 ? ys.slice(-16) : ys, early = ys.length > 16 ? ys.slice(0, -16).reduce(function (a, y) { return a + T.year[y]; }, 0) : 0;
    if (ys.length) h.push('<div class="card"><h2>Records by year</h2>' + bars((early ? [['before ' + showY[0], early]] : []).concat(showY.map(function (y) { return [y, T.year[y]]; }))) + '<p class="note">' + (T.noYear ? fmt(T.noYear) + ' records give no year. ' : '') + 'Years follow the records we hold, so a rise can mean that more agencies shared their records. Federal records use fiscal years, which start in October.</p></div>');
    var ks = KIND_ORDER.filter(function (d) { return T.kind[d]; });
    h.push('<div class="card"><h2>What the records are</h2>' + bars(ks.map(function (d) { return [KINDS[d].word, T.kind[d], '', KINDS[d].color]; })) + '<p class="note">Only reported treatments say that something was applied. Plans, permits and standing routes do not.</p></div>');
    h.push('<div class="card"><h2>By pesticide class</h2>' + bars(CLASS_ORDER.filter(function (k) { return T.cls[k]; }).sort(function (a, b) { return T.cls[b] - T.cls[a]; }).map(function (k) { return [clsLabel(k), T.cls[k], '', CLASS_COLORS[k]]; })) + '<p class="note">Class comes from the product where it is named, and otherwise from the kind of program.</p></div>');
    h.push('<div class="card"><h2>By data source</h2>' + bars(topList(T.src, src.map(function (s) { return esc(s.label); }), 20).map(function (x) { return [x[0], x[1], '', '#4393c3']; })) + '</div>');
    h.push('<div class="card"><h2>How it was applied</h2>' + bars(Object.keys(T.method).sort(function (a, b) { return T.method[b] - T.method[a]; }).map(function (k) { return [METHOD_LABEL[k], T.method[k], '', '#6b8276']; })) + '</div>');
    var p = topList(T.prod, D.doc.products), priv = 0, o = topList(T.op, D.doc.operators, 60).filter(function (x) { if (/^Private individual/.test(x[0])) priv += x[1]; return !UNNAMED.test(x[0]); }).slice(0, 15);
    h.push('<div class="card"><h2>Top products</h2>' + (p.length ? table('Product, as written in the record', p) : '<p>None of these records names a product.</p>') + (T.noProduct && p.length ? '<p class="note">' + fmt(T.noProduct) + ' of ' + fmt(T.n) + ' records do not name the product.</p>' : '') + '</div>');
    if (o.length) h.push('<div class="card"><h2>Who did or filed the work</h2>' + table('Agency or company', o) + '<p class="note">' + (priv ? fmt(priv) + ' more were filed by or for private people. ' : '') + 'Private people are not named here.</p></div>');
    if (SCOPE.county == null) h.push('<div class="card"><h2>Top counties</h2>' + table(CODE === 'LA' ? 'Parish' : 'County', topList(T.county, D.counties.map(function (c) { return countyName(c, CODE); }))) + (D.filings ? '<p class="note">One filing can cover many places. State totals count it once; county figures count each place, so they add up to more.</p>' : '') + '</div>');
    h.push(missingHtml(T));
    return h.join('');
  }
  function missingHtml(T) {
    var src = D.doc.sources, miss = src.filter(function (s) { return s.rows > s.mapped; }), li = [];
    miss.forEach(function (s) { li.push(fmt(s.rows - s.mapped) + ' from ' + esc(s.label) + ' have no location' + (s.kind === 'summary' ? ' because they are yearly totals' : '') + '.'); });
    if (D.outside) li.push(fmt(D.outsideRows) + ' records sit outside the state line or in the next state, so they are not drawn here.');
    if (T.noProduct && T.noProduct === T.n) li.push('No record names the product used.');
    li.push('Pounds of active ingredient are not part of this page yet, so it counts records and acres.');
    return '<div class="card"><h2>What is missing</h2><ul class="sa-plain">' + li.map(function (x) { return '<li>' + x + '</li>'; }).join('') + '</ul><p class="note">What we have asked agencies for is listed under Source Data.</p></div>';
  }

  /* ---------- Herbicides & Science ---------- */
  function renderSciScope() {
    var T = totals(D, SCOPE), tc = topKey(T.cls), p = topList(T.prod, D.doc.products, 3).map(function (x) { return '<b>' + esc(x[0]) + '</b>'; });
    $('sciHead').innerHTML = '<div class="card" style="border-left:4px solid #2E5E3A"><h2>What this means for ' + esc(where()) + '</h2><p><b>' + fmt(T.n) + '</b> records on the map' + (T.y0 ? ' (' + span(T.y0, T.y1) + ')' : '') + (tc ? '. Most common class: <b>' + clsLabel(tc) + '</b>, ' + Math.round(100 * T.cls[tc] / T.n) + '% of them' : '') + (p.length ? '. Products named most: ' + p.join(', ') : '. The records do not name the products') + '.</p><p class="sub">The figures above follow the selector.</p></div>';
  }
  function loadScience() {
    if (sciLoaded) return; sciLoaded = true;
    var links = kept.chem ? [].slice.call(kept.chem.querySelectorAll('a[href]')).map(function (x) { return '<li><a href="' + esc(x.getAttribute('href')) + '">' + esc(x.textContent) + '</a></li>'; }).join('') : '';
    $('sciCards').innerHTML = (links ? '<div class="card"><h2>Common herbicides in ' + esc(STATE.name) + '</h2><p>Each has its own map of farm use by county. The figures are USGS estimates, not spray records.</p><ul class="sa-plain">' + links + '</ul></div>' : '') +
      '<div class="card"><h2>What the research says</h2><p>The research and water-test cards were written for Plumas County, California, and stay on <a href="/?tab=sci">the California page</a>.</p></div>';
  }

  /* ---------- Source Data ---------- */
  function renderSources() {
    var src = D.doc.sources.slice().sort(function (a, b) { return b.rows - a.rows; });
    $('srcWrap').innerHTML = '<div class="card" style="border-left:4px solid #2E5E3A"><h2>Where ' + esc(STATE.name) + '&rsquo;s records come from</h2><p class="sub">Every source behind this page. Updated ' + esc(dateText(String(D.doc.built).slice(0, 10))) + '.</p><div class="sa-scroll"><table class="rawtbl"><thead><tr><th>Source</th><th>What it is</th><th>Records</th><th>On the map</th><th>Years</th></tr></thead><tbody>' +
      src.map(function (s) { return '<tr><td class="sa-wrap">' + esc(s.label) + '</td><td class="sa-wrap">' + KINDS[KIND_OF[s.kind]].word + '</td><td style="text-align:right">' + fmt(s.rows) + (s.filings != null ? '<br><span class="sa-dim">' + fmt(s.filings) + ' filings</span>' : '') + '</td><td style="text-align:right">' + fmt(s.mapped) + '</td><td>' + (span(s.y0, s.y1) || 'not given') + '</td></tr>'; }).join('') + '</tbody></table></div></div>';
    $('rawsrc').innerHTML = '<option value="">All sources</option>' + D.doc.sources.map(function (s, i) { return s.mapped ? '<option value="' + i + '">' + esc(s.label) + '</option>' : ''; }).join('');
  }
  var COLS = ['Year', 'County', 'What it is', 'Class', 'Product', 'Operator', 'How applied', 'Records', 'Acres', 'Source'], rawSort = [0, -1], rawShown = 200, rawCache = null;
  function rawRows() {
    if (rawCache && rawCache.key === JSON.stringify(SCOPE)) return rawCache.rows;
    var out = [], r = D.r;
    for (var i = 0; i < D.n; i++) {
      if (D.cty[i] < 0 || (SCOPE.county != null && D.cty[i] !== SCOPE.county)) continue;
      for (var j = D.start[i]; j < D.start[i + 1]; j++) if (rowOk(D, j, SCOPE)) out.push([r.y[j] || '', D.cty[i], r.d[j], r.k[j], r.p[j], r.o[j], METHODS[r.m[j]], r.a[j], r.ac[j] || '', r.s[j], i]);
    }
    rawCache = { key: JSON.stringify(SCOPE), rows: out }; return out;
  }
  function rawVals(x) { return [x[0], countyName(D.counties[x[1]], CODE), KINDS[x[2]].one, clsLabel(x[3]), x[4] >= 0 ? D.doc.products[x[4]] : '', x[5] >= 0 ? D.doc.operators[x[5]] : '', METHOD_LABEL[x[6]], x[7], x[8], D.doc.sources[x[9]].label]; }
  function rawFiltered() {
    var s = $('rawq').value.trim().toLowerCase(), f = $('rawsrc').value, rows = rawRows();
    if (f !== '') rows = rows.filter(function (x) { return x[9] === +f; });
    if (s) rows = rows.filter(function (x) { return rawVals(x).join(' ').toLowerCase().indexOf(s) >= 0; });
    var c = rawSort[0], d = rawSort[1], num = c === 0 || c === 7 || c === 8;
    return rows.map(function (x) { return [num ? +x[c] || 0 : String(rawVals(x)[c]).toLowerCase(), x]; }).sort(function (a, b) { return a[0] < b[0] ? -d : a[0] > b[0] ? d : 0; }).map(function (x) { return x[1]; });
  }
  function renderRaw() {
    if (!$('rawhead').innerHTML) {
      $('rawhead').innerHTML = COLS.map(function (c, i) { return '<th><button type="button" data-sort="' + i + '">' + c + ' \u21c5</button></th>'; }).join('') + '<th>Map</th>';
      $('rawhead').onclick = function (e) { var b = e.target.closest('[data-sort]'); if (!b) return; var i = +b.getAttribute('data-sort'); rawSort = [i, rawSort[0] === i ? -rawSort[1] : (i === 0 || i > 6 ? -1 : 1)]; rawShown = 200; renderRaw(); };
      var t = null; $('rawq').oninput = function () { root.clearTimeout(t); t = root.setTimeout(function () { rawShown = 200; renderRaw(); }, 200); };
      $('rawsrc').onchange = function () { rawShown = 200; renderRaw(); };
      $('rawmore').onclick = function () { rawShown += 400; renderRaw(); };
      $('rawcsv').onclick = csv;
      $('rawbody').onclick = function (e) { var b = e.target.closest('[data-cell]'); if (!b) return; var i = +b.getAttribute('data-cell'); show('map'); map.setView([D.la[i], D.lo[i]], 14, { animate: false }); openDot(i); };
    }
    $('rawSub').textContent = 'Each line groups the records at one dot that share a year, product and operator. Open the dot to read each record.';
    var rows = rawFiltered(), n = rows.reduce(function (a, x) { return a + x[7]; }, 0);
    $('rawbody').innerHTML = rows.slice(0, rawShown).map(function (x) { return '<tr>' + rawVals(x).map(function (v, i) { return '<td' + (i === 7 || i === 8 ? ' style="text-align:right"' : i > 3 ? ' class="sa-wrap"' : '') + '>' + (i > 6 && i < 9 && v !== '' ? (+v).toLocaleString('en-US') : esc(v)) + '</td>'; }).join('') + '<td><button type="button" class="sa-open" data-cell="' + x[10] + '">Open</button></td></tr>'; }).join('') || '<tr><td colspan="11" style="padding:16px;color:#777">No records match.</td></tr>';
    $('rawcount').textContent = fmt(n) + ' records for ' + where() + ' in ' + fmt(rows.length) + ' lines' + (rows.length > rawShown ? ', showing the first ' + fmt(rawShown) + '. The download has them all.' : '.');
    $('rawmore').hidden = rows.length <= rawShown;
  }
  function csv() {
    var lines = [COLS.concat(['Latitude', 'Longitude', 'Location']).join(',')];
    rawFiltered().forEach(function (x) { var co = cellKey(D, x[10]).coarse; lines.push(rawVals(x).concat([D.la[x[10]].toFixed(co ? 3 : 4), D.lo[x[10]].toFixed(co ? 3 : 4), co ? 'middle of about a square mile' : 'as recorded']).map(csvCell).join(',')); });
    var a = doc.createElement('a'); a.href = root.URL.createObjectURL(new Blob([lines.join('\n')], { type: 'text/csv;charset=utf-8' }));
    a.download = 'spraymap_' + (where() + '').toLowerCase().replace(/[^a-z0-9]+/g, '_') + '.csv'; doc.body.appendChild(a); a.click(); a.remove();
  }

  var requests = null;
  function requestRows() {
    if (requests) return requests;
    var names = {}; root.SprayStates.STATES.forEach(function (s) { names[s.name.toLowerCase()] = s.code; });
    requests = json('/data/records_requests.json').then(function (j) { return { updated: j.updated, rows: (j.requests || []).filter(function (r) { return requestState(r, names) === CODE; }) }; });
    requests.catch(function () { requests = null; });
    return requests;
  }
  var RR = { drafted: ['Written, not sent', '#9a9a9a'], sent: ['Sent, waiting', '#6b8276'], acknowledged: ['Acknowledged', '#3f7fe0'], awaiting_us: ['Needs our action', '#e0883b'], delivered: ['Records received', '#3fae5a'], ingested: ['On the site', '#2E5E3A'], refused: ['Refused', '#c8513f'], self_serve: ['Public already', '#5a9aa8'], published: ['Published', '#5a9aa8'] };
  function loadRequests() {
    if (reqLoaded) return; reqLoaded = true;
    $('rrWrap').innerHTML = '<div class="card"><p class="sa-wait">Loading records requests&hellip;</p></div>';
    requestRows().then(function (j) {
      var rows = j.rows.slice().sort(function (a, b) { return String(b.sent || '').localeCompare(String(a.sent || '')); }), cnt = {};
      rows.forEach(function (r) { cnt[r.status] = (cnt[r.status] || 0) + 1; });
      $('rrWrap').innerHTML = '<div class="card" style="border-left:4px solid #2E5E3A"><h2>Records requests in ' + esc(STATE.name) + '</h2><p class="sub">Who we asked, when, and what came back. Agencies are named, their staff are not. Updated ' + esc(dateText(j.updated)) + '.</p>' +
        (rows.length ? '<div class="sa-chips">' + Object.keys(RR).filter(function (k) { return cnt[k]; }).map(function (k) { return '<span class="bdg" style="background:' + RR[k][1] + '">' + cnt[k] + ' ' + RR[k][0].toLowerCase() + '</span>'; }).join('') + '</div><div class="sa-scroll"><table class="rawtbl"><thead><tr><th>Agency</th><th>What we asked</th><th>Sent</th><th>Status</th><th>What came back</th></tr></thead><tbody>' +
          rows.map(function (r) { var s = RR[r.status] || [r.status, '#888']; return '<tr><td class="sa-wrap">' + esc(r.agency) + '</td><td class="sa-wrap">' + esc(r.program) + '</td><td>' + (r.sent ? esc(dateText(r.sent)) : '\u2014') + '</td><td><span class="bdg" style="background:' + s[1] + '">' + esc(s[0]) + '</span></td><td class="sa-wrap">' + ([r.outcome, r.effect].filter(Boolean).map(esc).join(' \u00b7 ') || '\u2014') + '</td></tr>'; }).join('') + '</tbody></table></div>' : '<p>No requests are listed for this state yet.</p>') + '</div>';
      root.collapsifyCards($('rrWrap'));
    }).catch(function () { reqLoaded = false; $('rrWrap').innerHTML = '<div class="card"><p>The records requests could not be loaded. Try again in a moment.</p></div>'; });
  }

  /* ---------- Home ---------- */
  function homeStats() {
    var T = totals(D, { county: null, year: null, method: null, src: null });
    $('hmMapped').textContent = fmt(T.n); $('hmPlaces').textContent = fmt(T.places); $('hmAcres').textContent = T.acres ? fmt(T.acres) : 'Not given';
    $('hmAsOf').textContent = 'From the map database, updated ' + dateText(String(D.doc.built).slice(0, 10)) + (T.y0 ? '. Records from ' + span(T.y0, T.y1) + '.' : '.');
    var t = T.kind.t || 0, few = T.n < 500, bits = [];
    var rest = [['p', 'plans or notices'], ['e', 'permits'], ['z', 'standing routes or zones'], ['s', 'yearly totals']].filter(function (x) { return T.kind[x[0]]; }).map(function (x) { return x[1]; });
    rest = rest.length > 1 ? rest.slice(0, -1).join(', ') + ' and ' + rest[rest.length - 1] : rest[0];
    if (t < T.n) bits.push(t ? fmt(t) + ' of the ' + fmt(T.n) + ' records are reported treatments. The rest are ' + rest + '.' : 'None of these records confirms a treatment. They are ' + rest + '.');
    var top = topKey(T.county), sum = 0; Object.keys(T.county).forEach(function (k) { sum += T.county[k]; });
    if (T.n >= 200 && D.counties.length > 4 && T.county[top] / sum >= 0.6) bits.push(Math.floor(100 * T.county[top] / sum) + '% of the records are in ' + countyName(D.counties[top], CODE) + ', so the rest of the state is still thin.');
    if (few) bits.push('Records here are still thin: ' + fmt(T.n) + ' with a location so far. We are asking more agencies.');
    if (bits.length) $('saLead').insertAdjacentHTML('beforeend', ' <b>' + esc(bits.join(' ')) + '</b>');
    requestRows().then(function (j) { $('hmReq').textContent = fmt(j.rows.filter(function (r) { return r.sent; }).length); }).catch(function () { $('hmReq').textContent = '\u2014'; });
    inset();
  }
  var insetDone = false;
  function inset() {   /* drawn the first time Home is on screen, because a hidden map has no size */
    if (EMBED || insetDone || root._curTab !== 'home') return;
    insetDone = true;
    var L = root.L, m = L.map('homeInsetMap', { zoomControl: false, dragging: false, scrollWheelZoom: false, doubleClickZoom: false, boxZoom: false, keyboard: false, touchZoom: false, preferCanvas: true, zoomSnap: 0.25 });
    L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', { attribution: 'Esri' }).addTo(m);
    m.fitBounds(STATE.box, { padding: [6, 6] });
    GEO.outline.forEach(function (p) { L.polyline(p[0].map(function (c) { return [c[1], c[0]]; }), { color: '#fff', weight: 1.5, interactive: false }).addTo(m); });
    var cs = scopedCells(D, { county: null, year: null, method: null, src: null });
    cs.sort(function (a, b) { return b.a - a.a; }).slice(0, 1500).forEach(function (c) { L.circleMarker([D.la[c.i], D.lo[c.i]], { radius: Math.min(7, radius(c.a) * 0.6), weight: c.t ? 0.4 : 1.2, color: c.t ? '#fff' : CLASS_COLORS[c.top], fillColor: CLASS_COLORS[c.top], fillOpacity: c.t ? 0.9 : 0.15, interactive: false }).addTo(m); });
    m.on('click', function () { show('map'); });
  }
  function stateBox() {
    var b = [Infinity, Infinity, -Infinity, -Infinity];
    GEO.outline.forEach(function (p) { p[0].forEach(function (c) { if (CODE === 'AK' && c[0] > 0) return; if (CODE === 'HI' && c[0] < -161) return; b[0] = Math.min(b[0], c[1]); b[1] = Math.min(b[1], c[0]); b[2] = Math.max(b[2], c[1]); b[3] = Math.max(b[3], c[0]); }); });
    return [[b[0], b[1]], [b[2], b[3]]];
  }

  /* ---------- loading ---------- */
  function idb(fn) { return new Promise(function (ok, no) { var r = root.indexedDB.open('spraymap-states', 1); r.onupgradeneeded = function () { r.result.createObjectStore('kv'); }; r.onerror = no; r.onsuccess = function () { fn(r.result, ok, no); }; }); }
  function cached() { return idb(function (db, ok) { var g = db.transaction('kv').objectStore('kv').get(CODE); g.onsuccess = function () { ok(g.result || null); }; g.onerror = function () { ok(null); }; }).catch(function () { return null; }); }
  function keep(d) { return idb(function (db, ok) { var t = db.transaction('kv', 'readwrite'); t.objectStore('kv').put(d, CODE); t.oncomplete = ok; t.onerror = ok; }).catch(function () {}); }
  function loadDoc() {
    return cached().then(function (old) {
      if (old && old.v !== 1) old = null;
      return rpc('state_page_data', { p_state: CODE, p_key: preview || null, p_have: old ? old.built : null }).then(function (d) {
        if (d.same) return old;
        if (!d.la && !d.sources) throw new Error(d.closed ? 'closed' : 'missing');
        keep(d); return d;
      }, function (e) { if (old) return old; throw e; });
    });
  }
  function applyLinks() {
    var c = q('county'), y = +q('year'), m = q('method'), l = String(q('layer') || '').toLowerCase(), i;
    if (c) for (i = 0; i < D.counties.length; i++) if (D.counties[i].n.toLowerCase() === c.toLowerCase().replace(/ (county|parish)$/, '')) SCOPE.county = i;
    if (y > 1900) SCOPE.year = y;
    if (METHOD_LABEL[m]) SCOPE.method = m;
    if (l === 'aerial') { SCOPE.method = 'aerial'; l = CODE === 'OR' ? 'ferns' : l; }
    if (l === 'ferns' || l === 'usfs' || l === 'blm') { SCOPE.src = {}; D.doc.sources.forEach(function (s, x) { if (s.key.indexOf(l) >= 0) SCOPE.src[x] = 1; }); }
  }
  function boot() {
    STATE = Object.assign({}, root.SprayStates.resolve(CODE));
    shell();
    ledgerCode = script('/js/ledger-donate.js').then(function () { if (q('donate') != null) donate(false); });
    if (!root.SprayPartners) script('/js/partners.js').catch(function () {});
    var tab = String(q('tab') || '').toLowerCase(), deep = ['county', 'year', 'method', 'll', 'layer', 'region', 'embed', 'base'].some(function (k) { return q(k) != null; });
    show(BTN[tab] ? tab : deep ? 'map' : 'home');
    Promise.all([loadDoc(), json('/data/us/counties/' + CODE.toLowerCase() + '.json'), leaflet]).then(function (a) {
      GEO = a[1]; D = decode(a[0], GEO, CODE === 'OR' || CODE === 'WA' ? 0.006 : 0.05); STATE.box = stateBox();
      root._saData = D;
      applyLinks(); wireScope(); buildMap(); homeStats();
      setScope({}); render();
    }).catch(function (e) {
      if (root.console) root.console.error(e);
      if (e && e.message === 'closed') { plain(); return; }   /* switched off in the database: show the plain page */
      var t = 'The records could not be loaded right now. Try again in a moment.';
      $('mapStat').textContent = t; $('mapStat').classList.add('msopen'); $('dataWrap').innerHTML = '<div class="card"><p>' + t + '</p></div>'; $('srcWrap').innerHTML = '<div class="card"><p>' + t + '</p></div>';
      ['hmMapped', 'hmPlaces', 'hmAcres', 'hmReq'].forEach(function (id) { $(id).textContent = '\u2014'; }); $('hmAsOf').textContent = t;
    });
  }
  function start() { try { boot(); } catch (e) { if (root.console) root.console.error(e); if (!html.classList.contains('sa-ready')) plain(); } }
  if (doc.readyState === 'loading') doc.addEventListener('DOMContentLoaded', start); else start();
})(typeof window !== 'undefined' ? window : globalThis);
