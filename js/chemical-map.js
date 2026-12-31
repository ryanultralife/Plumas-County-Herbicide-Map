/* County lookup and optional ?county= highlight for chemical map pages.
 * Figures come from /data/chemical_links_index.json. Blank USGS low estimates
 * are missing, not zero. Pages with newer state-published figures load only
 * their own file named in data-state-figures. */
(function (root) {
  'use strict';

  var selectedCounty = '';
  var stateFigures = null;

  function qs(name) {
    try { return new URLSearchParams(root.location.search).get(name); }
    catch (e) { return null; }
  }

  function norm(s) {
    return String(s || '').toLowerCase().replace(/[^a-z0-9]+/g, '');
  }

  function fmt(n) {
    if (n == null || n === '') return 'missing';
    var x = Math.round(Number(n));
    return String(x).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
  }

  function range(lo, hi, missingLow) {
    if (hi == null) return 'no estimate';
    if (lo == null || missingLow) {
      if (lo == null) return 'low missing; high ' + fmt(hi) + ' lb';
      return fmt(lo) + ' to ' + fmt(hi) + ' lb (some years missing a low estimate)';
    }
    if (Math.round(lo) === Math.round(hi)) return fmt(hi) + ' lb';
    return fmt(lo) + ' to ' + fmt(hi) + ' lb';
  }

  function pageMeta() {
    var el = document.getElementById('chem-page');
    if (!el) return null;
    return {
      chem: el.getAttribute('data-chem'),
      scope: el.getAttribute('data-scope'),
      state: el.getAttribute('data-state') || '',
      source: el.getAttribute('data-source')
    };
  }

  function countyEntries(index, meta) {
    var out = [];
    if (meta.scope === 'california') {
      var ca = ((index.california || {})[meta.chem]) || {};
      Object.keys(ca).forEach(function (fips) {
        var rec = ca[fips];
        out.push({ fips: fips, name: rec.n, state: 'CA', rec: rec, pur: true });
      });
    } else if (meta.scope === 'state') {
      var st = ((index.counties || {})[meta.state] || {});
      var names = st.names || {};
      var chem = st[meta.chem] || {};
      Object.keys(names).forEach(function (fips) {
        out.push({ fips: meta.stateFips + fips, name: names[fips], state: meta.state, rec: chem[fips] || null, pur: false });
      });
    } else {
      Object.keys(index.counties || {}).forEach(function (abbr) {
        if (abbr === 'CA' && index.california && index.california[meta.chem]) {
          /* National pages stay on the USGS series, including California USGS estimates. */
        }
        var st = index.counties[abbr] || {};
        var names = st.names || {};
        var chem = st[meta.chem] || {};
        Object.keys(names).forEach(function (fips) {
          out.push({
            fips: (st.fips || '') + fips,
            name: names[fips],
            state: abbr,
            rec: chem[fips] || null,
            pur: false
          });
        });
      });
    }
    out.sort(function (a, b) {
      return (a.state + a.name).localeCompare(b.state + b.name);
    });
    return out;
  }

  function findCounty(entries, query, stateHint) {
    if (!query) return null;
    var q = String(query).trim();
    var nq = norm(q.replace(/county$/i, ''));
    var digits = q.replace(/\D/g, '');
    var hits = entries.filter(function (e) {
      if (digits && (e.fips === digits || e.fips.slice(-3) === digits && digits.length <= 3)) return true;
      return norm(e.name.replace(/county$/i, '')) === nq || norm(e.name) === nq;
    });
    if (stateHint) {
      var st = String(stateHint).toUpperCase();
      var narrowed = hits.filter(function (e) { return e.state === st; });
      if (narrowed.length) hits = narrowed;
    }
    return hits[0] || null;
  }

  function describe(entry, meta) {
    if (!entry) return '';
    var rec = entry.rec;
    var place = entry.name + (entry.state && meta.scope === 'national' ? ', ' + entry.state : '');
    if (!rec) return '<strong>' + place + '</strong><div>No estimate for this county. Missing is not zero.</div>';
    if (entry.pur) {
      return '<strong>' + place + '</strong><div>Reported use ' + fmt(rec.lb) + ' lb, ' + rec.y0 + '\u2013' + rec.y1 +
        '. Latest year ' + rec.y1 + ': ' + fmt(rec.latest) + ' lb.</div>';
    }
    return '<strong>' + place + '</strong><div>USGS farm-use estimate ' + range(rec[0], rec[1], rec[4]) +
      ', ' + rec[2] + '\u2013' + rec[3] + '. Latest year high estimate: ' +
      (rec[5] == null ? 'no estimate' : fmt(rec[5]) + ' lb') + '.</div>';
  }

  function highlight(fips) {
    var svg = document.querySelector('.map svg');
    if (!svg) return;
    Array.prototype.forEach.call(svg.querySelectorAll('.hi'), function (n) { n.classList.remove('hi'); });
    if (!fips) return;
    var node = svg.querySelector('[data-fips="' + fips + '"]');
    if (node) node.classList.add('hi');
  }

  function setBanner(html) {
    var el = document.getElementById('county-banner');
    if (!el) return;
    if (!html) { el.hidden = true; el.innerHTML = ''; return; }
    el.hidden = false;
    el.innerHTML = html;
  }

  function apply(entries, meta, query, stateHint, push) {
    var hit = findCounty(entries, query, stateHint);
    var box = document.getElementById('county-hit');
    if (!query) {
      highlight(null);
      setBanner('');
      if (box) box.innerHTML = '';
      selectedCounty = '';
      renderStateFigures();
      showUnplacedNote();
      return;
    }
    if (!hit) {
      highlight(null);
      setBanner('');
      if (box) box.innerHTML = '<p class="miss">No county matched that name. Missing is not zero.</p>';
      selectedCounty = '';
      renderStateFigures();
      showUnplacedNote();
      return;
    }
    highlight(hit.fips);
    var html = describe(hit, meta);
    setBanner(html);
    if (box) box.innerHTML = '<div class="hit">' + html + '</div>';
    var select = document.getElementById('county-select');
    if (select) select.value = hit.fips;
    selectedCounty = hit.name.replace(/ County$/i, '');
    renderStateFigures();
    showUnplacedNote();
    if (push && root.history && root.history.replaceState) {
      var url = new URL(root.location.href);
      url.searchParams.set('county', selectedCounty);
      if (meta.scope === 'national') url.searchParams.set('state', hit.state);
      root.history.replaceState({}, '', url.pathname + url.search);
    }
  }

  function fillSelect(entries, select) {
    if (!select) return;
    var html = '<option value="">Look up a county</option>';
    entries.forEach(function (e) {
      var label = e.name + (e.state && document.getElementById('chem-page').getAttribute('data-scope') === 'national' ? ' (' + e.state + ')' : '');
      html += '<option value="' + e.fips + '">' + label + '</option>';
    });
    select.innerHTML = html;
  }

  function start(index) {
    var meta = pageMeta();
    if (!meta) return;
    meta.stateFips = (index.states && index.states[meta.state] && index.states[meta.state].fips) || '';
    var entries = countyEntries(index, meta);
    var select = document.getElementById('county-select');
    var input = document.getElementById('county-input');
    fillSelect(entries, select);
    var initial = qs('county');
    var stateHint = qs('state') || meta.state;
    selectedCounty = initial ? String(initial).replace(/ County$/i, '') : '';
    if (initial) {
      if (input) input.value = initial;
      apply(entries, meta, initial, stateHint, false);
      if (select) {
        var hit = findCounty(entries, initial, stateHint);
        if (hit) select.value = hit.fips;
      }
    }
    if (select) select.addEventListener('change', function () {
      var fips = select.value;
      var entry = entries.filter(function (e) { return e.fips === fips; })[0];
      if (input) input.value = entry ? entry.name.replace(/ County$/i, '') : '';
      apply(entries, meta, entry ? entry.name : '', entry ? entry.state : stateHint, true);
    });
    var form = document.getElementById('county-form');
    if (form) form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      apply(entries, meta, input && input.value, stateHint, true);
    });
    var svg = document.querySelector('.map svg');
    if (svg) svg.addEventListener('click', function (ev) {
      var t = ev.target.closest('[data-fips]');
      if (!t) return;
      var fips = t.getAttribute('data-fips');
      var entry = entries.filter(function (e) { return e.fips === fips; })[0];
      if (!entry) return;
      if (select) select.value = fips;
      if (input) input.value = entry.name.replace(/ County$/i, '');
      apply(entries, meta, entry.name, entry.state, true);
    });
    showUnplacedNote();
  }

  var MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  var SENT = { sent: 1, acknowledged: 1, awaiting_us: 1, delivered: 1, ingested: 1, refused: 1, filed: 1 };

  function monthAsked(sent) {
    var m = String(sent || '').slice(0, 7).split('-');
    if (m.length < 2 || !MONTHS[Number(m[1]) - 1]) return '';
    return MONTHS[Number(m[1]) - 1] + ' ' + m[0];
  }

  function covers2020(r) {
    var program = String(r.program || '');
    var years = program.match(/20\d{2}/g) || [];
    if (years.some(function (y) { return Number(y) >= 2020; })) return true;
    return /2020-present|2020 onward|present/i.test(program);
  }

  function requestState(r) {
    var county = String(r.county || '');
    var m = county.match(/,\s*([A-Z]{2})\b/);
    if (m) return m[1];
    return '';
  }

  function chemicalNeedles(chem) {
    if (chem === '2-4-d') return ['2,4-d', '2,4 d'];
    return chem ? [String(chem).toLowerCase()] : [];
  }

  function namesChemical(r, chem) {
    var program = String(r.program || '').toLowerCase();
    return chemicalNeedles(chem).some(function (needle) { return program.indexOf(needle) >= 0; });
  }

  function isStatewide(r) {
    return /statewide/i.test(String(r.county || ''));
  }

  function isFarmUseOrSales(r) {
    return /farm-use|farm use|sales/i.test(String(r.program || ''));
  }

  function isStateRegulator(r) {
    if (!isStatewide(r)) return false;
    return /department of agriculture|pesticide/i.test(String(r.agency || ''));
  }

  function requestRank(r, chem) {
    if (namesChemical(r, chem) || isFarmUseOrSales(r)) return 0;
    if (isStateRegulator(r)) return 1;
    return 2;
  }

  function compareRequests(a, b, chem) {
    var ra = requestRank(a, chem);
    var rb = requestRank(b, chem);
    if (ra !== rb) return ra - rb;
    return String(a.agency || '').localeCompare(String(b.agency || ''));
  }

  function pickAgencies(rows, chem, picked, seen) {
    rows.slice().sort(function (a, b) { return compareRequests(a, b, chem); }).forEach(function (r) {
      var name = String(r.agency || '').split(',')[0].trim();
      if (!name || seen[name] || picked.length >= 3) return;
      seen[name] = 1;
      picked.push(name + ' (' + monthAsked(r.sent) + ')');
    });
  }

  function newerRecordsLine(requests, state, chem) {
    var rows = (requests || []).filter(function (r) {
      return SENT[r.status] && r.sent && covers2020(r) && requestState(r) === state;
    });
    var picked = [];
    var seen = {};
    pickAgencies(rows.filter(isStatewide), chem, picked, seen);
    if (picked.length < 3) pickAgencies(rows.filter(function (r) { return !isStatewide(r); }), chem, picked, seen);
    if (!picked.length) return 'No newer county-level figures are published.';
    return 'SprayMap has asked these agencies for newer pesticide records: ' + picked.join('; ') + '.';
  }

  function fillNewerRecords(meta) {
    var slot = document.querySelector('[data-newer-records]');
    if (!slot || meta.source !== 'usgs') return;
    if (meta.scope === 'national') {
      slot.textContent = 'SprayMap is seeking newer records.';
      return;
    }
    var page = document.getElementById('chem-page');
    var hasStateFigures = !!(page && page.getAttribute('data-state-figures'));
    fetch('/data/records_requests.json').then(function (r) {
      if (!r.ok) throw new Error('requests ' + r.status);
      return r.json();
    }).then(function (data) {
      var line = newerRecordsLine(data.requests || [], meta.state, meta.chem);
      if (hasStateFigures && line === 'No newer county-level figures are published.') return;
      slot.textContent = line;
    }).catch(function () {
      if (!hasStateFigures) slot.textContent = 'No newer county-level figures are published.';
    });
  }

  function htmlEscape(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function fmtAmount(n) {
    var x = Number(n);
    if (!isFinite(x)) return '';
    if (x > 0 && x < 1) return 'less than 1';
    return Math.round(x).toLocaleString('en-US');
  }

  function amountText(entry) {
    var amount = fmtAmount(entry.amount);
    var basis = basisLabel(entry);
    if (amount === 'less than 1') return 'less than 1 ' + basis;
    return amount + ' ' + basis;
  }

  function hasAmount(entry) {
    return entry && entry.amount != null && entry.amount !== '';
  }

  function countyKeyMatch(counties, query) {
    if (!query || !counties) return null;
    var nq = norm(String(query).replace(/county$/i, ''));
    var keys = Object.keys(counties);
    for (var i = 0; i < keys.length; i++) {
      if (norm(keys[i]) === nq) return keys[i];
    }
    return null;
  }

  function countyPlaceName(query) {
    var q = String(query || '').trim();
    if (!q) return '';
    if (/county$/i.test(q) || /city$/i.test(q) || /parish$/i.test(q) || /borough$/i.test(q)) return q;
    return q + ' County';
  }

  function kindHasCountyFigures(kind) {
    return !!(kind && kind.counties && Object.keys(kind.counties).length);
  }

  function groupEntries(entries) {
    var groups = [];
    var index = {};
    (entries || []).forEach(function (entry) {
      var key = String(entry.unit || '') + '|' + String(entry.basis || '');
      if (!index[key]) {
        index[key] = { unit: entry.unit || '', basis: entry.basis || '', entries: [] };
        groups.push(index[key]);
      }
      index[key].entries.push(entry);
    });
    groups.forEach(function (group) {
      group.entries.sort(function (a, b) { return Number(b.year) - Number(a.year); });
    });
    groups.sort(function (a, b) {
      var ay = a.entries.length ? Number(a.entries[0].year) : 0;
      var by = b.entries.length ? Number(b.entries[0].year) : 0;
      return by - ay;
    });
    return groups;
  }

  function newestAmountEntry(entries) {
    var best = null;
    (entries || []).forEach(function (entry) {
      if (!hasAmount(entry)) return;
      if (!best || Number(entry.year) > Number(best.year)) best = entry;
    });
    return best;
  }

  function uniqueCaveats(entries) {
    var seen = {};
    var out = [];
    (entries || []).forEach(function (entry) {
      (entry.caveats || []).forEach(function (caveat) {
        if (!caveat || seen[caveat]) return;
        seen[caveat] = 1;
        out.push(caveat);
      });
    });
    return out;
  }

  function sharedCaveats(entries) {
    if (!entries || !entries.length) return [];
    var shared = (entries[0].caveats || []).slice();
    entries.forEach(function (entry) {
      var have = entry.caveats || [];
      shared = shared.filter(function (caveat) { return have.indexOf(caveat) >= 0; });
    });
    return shared;
  }

  function extraCaveats(entry, shared) {
    return (entry && entry.caveats || []).filter(function (caveat) {
      return shared.indexOf(caveat) < 0;
    });
  }

  function caveatList(caveats) {
    if (!caveats.length) return '';
    var html = '<ul class="caveats">';
    caveats.forEach(function (caveat) { html += '<li>' + htmlEscape(caveat) + '</li>'; });
    return html + '</ul>';
  }

  function sourceHtml(entry) {
    if (!entry) return '';
    var name = htmlEscape(entry.source_name || 'State source');
    if (entry.source_url) {
      return '<a href="' + htmlEscape(entry.source_url) + '">' + name + '</a>';
    }
    return name;
  }

  function basisLabel(entry) {
    var unit = entry.unit || '';
    var basis = entry.basis || '';
    if (unit && basis) return unit + ' of ' + basis;
    return unit || basis;
  }

  function figureLine(entry, placeLabel) {
    var year = htmlEscape(entry.year);
    var place = placeLabel ? ' · ' + htmlEscape(placeLabel) : '';
    if (!hasAmount(entry)) {
      var note = entry.note || 'This figure was not published. It is missing, not zero.';
      return '<li><strong>' + year + place + ':</strong> ' + htmlEscape(note) + '</li>';
    }
    return '<li><strong>' + year + place + ':</strong> ' + htmlEscape(amountText(entry)) + '</li>';
  }

  function figureLineWithCaveats(entry, placeLabel, shared) {
    var html = figureLine(entry, placeLabel);
    var extra = extraCaveats(entry, shared);
    if (extra.length) html += '<li class="year-caveats">' + htmlEscape(extra.join(' ')) + '</li>';
    return html;
  }

  function renderGroup(group, placeLabel) {
    var lead = newestAmountEntry(group.entries);
    var html = '<div class="figure-group">';
    html += '<p class="unit-basis">' + htmlEscape(basisLabel(group.entries[0] || group)) + '</p>';
    var shared = sharedCaveats(group.entries);
    if (lead) {
      html += '<p class="figure-lead"><strong>' + htmlEscape(lead.year) +
        (placeLabel ? ' · ' + htmlEscape(placeLabel) : '') + ':</strong> ' +
        htmlEscape(amountText(lead)) + '</p>';
      html += '<p class="figure-source">Source: ' + sourceHtml(lead) + '</p>';
      html += caveatList(shared.concat(extraCaveats(lead, shared)));
    } else if (group.entries.length) {
      html += '<p class="figure-lead">' + htmlEscape(group.entries[0].note || 'This figure was not published. It is missing, not zero.') + '</p>';
      html += '<p class="figure-source">Source: ' + sourceHtml(group.entries[0]) + '</p>';
      html += caveatList(shared.concat(extraCaveats(group.entries[0], shared)));
    }
    var newerNotes = [];
    var earlier = [];
    group.entries.forEach(function (entry) {
      if (lead && entry === lead) return;
      if (lead && !hasAmount(entry) && Number(entry.year) > Number(lead.year)) newerNotes.push(entry);
      else earlier.push(entry);
    });
    if (newerNotes.length) {
      html += '<ul class="newer-notes">';
      newerNotes.forEach(function (entry) { html += figureLineWithCaveats(entry, placeLabel, shared); });
      html += '</ul>';
    }
    if (earlier.length) {
      html += '<details class="earlier-years"><summary>Earlier years</summary><ul>';
      earlier.forEach(function (entry) {
        html += figureLineWithCaveats(entry, placeLabel, shared);
        if (lead && entry.source_url && entry.source_url !== lead.source_url) {
          html += '<li class="figure-source">Source: ' + sourceHtml(entry) + '</li>';
        }
      });
      html += '</ul></details>';
    }
    html += '</div>';
    return html;
  }

  function renderKind(kindKey, kind, countyQuery) {
    var label = (kind && kind.kind_label) || kindKey;
    var html = '<div class="kind"><h3>' + htmlEscape(label) + '</h3>';
    var statewide = (kind && kind.statewide) || [];
    var counties = (kind && kind.counties) || {};
    var hasCounties = kindHasCountyFigures(kind);
    var countyName = countyQuery ? countyKeyMatch(counties, countyQuery) : null;
    var countyEntries = countyName ? counties[countyName] : null;

    if (!countyQuery) {
      html += '<p class="place-label">Statewide figures</p>';
      groupEntries(statewide).forEach(function (group) {
        html += renderGroup(group, 'Statewide');
      });
      html += '</div>';
      return html;
    }

    if (!hasCounties) {
      html += '<p class="place-label">These figures are published for the whole state only, not by county. The statewide figure is shown below.</p>';
      groupEntries(statewide).forEach(function (group) {
        html += renderGroup(group, 'Statewide');
      });
      html += '</div>';
      return html;
    }

    if (!countyEntries || !countyEntries.length) {
      html += '<p class="place-label">No published figure for ' + htmlEscape(countyPlaceName(countyQuery)) +
        '. A missing figure is not zero.</p>';
      if (statewide.length) {
        html += '<p class="place-label">Statewide figures</p>';
        groupEntries(statewide).forEach(function (group) {
          html += renderGroup(group, 'Statewide');
        });
      }
      html += '</div>';
      return html;
    }

    html += '<p class="place-label">' + htmlEscape(countyName) + ' County</p>';
    groupEntries(countyEntries).forEach(function (group) {
      html += renderGroup(group, countyName + ' County');
    });

    var countyLead = newestAmountEntry(countyEntries);
    var stateLead = newestAmountEntry(statewide);
    if (stateLead && (!countyLead || Number(stateLead.year) > Number(countyLead.year))) {
      html += '<p class="place-label">Newer figures for this source are published for the whole state only. The statewide figures are shown below.</p>';
      groupEntries(statewide).forEach(function (group) {
        html += renderGroup(group, 'Statewide');
      });
    }
    html += '</div>';
    return html;
  }

  function stateFiguresHtml(data, countyQuery) {
    if (!data || !data.kinds) return '<p class="note">The state figures could not be read.</p>';
    var html = '';
    var order = ['sales', 'reported_use', 'survey'];
    var seen = {};
    order.forEach(function (key) {
      if (!data.kinds[key]) return;
      seen[key] = 1;
      html += renderKind(key, data.kinds[key], countyQuery);
    });
    Object.keys(data.kinds).forEach(function (key) {
      if (seen[key]) return;
      html += renderKind(key, data.kinds[key], countyQuery);
    });
    return html || '<p class="note">No state figures are listed for this page.</p>';
  }

  function renderStateFigures() {
    var body = document.getElementById('state-figures-body');
    if (!body || !stateFigures) return;
    body.innerHTML = stateFiguresHtml(stateFigures, selectedCounty);
  }

  function figureCountyNames(data) {
    var names = {};
    Object.keys((data && data.kinds) || {}).forEach(function (kind) {
      Object.keys((data.kinds[kind].counties) || {}).forEach(function (name) { names[name] = 1; });
    });
    return Object.keys(names).sort();
  }

  function applyFiguresCounty(query, push) {
    var box = document.getElementById('county-hit');
    var input = document.getElementById('county-input');
    var select = document.getElementById('county-select');
    if (!query) {
      selectedCounty = '';
      if (box) box.innerHTML = '';
      renderStateFigures();
      return;
    }
    var names = figureCountyNames(stateFigures);
    var match = countyKeyMatch(names.reduce(function (acc, name) { acc[name] = 1; return acc; }, {}), query);
    selectedCounty = match || String(query).replace(/ County$/i, '');
    if (input) input.value = selectedCounty;
    if (select && match) select.value = match;
    if (box) {
      box.innerHTML = match
        ? '<div class="hit"><strong>' + htmlEscape(countyPlaceName(match)) + '</strong><div>Figures for this county are in the section below.</div></div>'
        : '<p class="miss">No county matched that name. Missing is not zero.</p>';
    }
    renderStateFigures();
    if (push && root.history && root.history.replaceState) {
      var url = new URL(root.location.href);
      url.searchParams.set('county', selectedCounty);
      root.history.replaceState({}, '', url.pathname + url.search);
    }
  }

  function startFiguresOnly() {
    var select = document.getElementById('county-select');
    var input = document.getElementById('county-input');
    var names = figureCountyNames(stateFigures);
    if (select) {
      var html = '<option value="">Look up a county</option>';
      names.forEach(function (name) {
        html += '<option value="' + htmlEscape(name) + '">' + htmlEscape(countyPlaceName(name)) + '</option>';
      });
      select.innerHTML = html;
      select.addEventListener('change', function () {
        applyFiguresCounty(select.value, true);
      });
    }
    var form = document.getElementById('county-form');
    if (form) form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      applyFiguresCounty(input && input.value, true);
    });
    var initial = qs('county');
    if (initial) applyFiguresCounty(initial, false);
    else renderStateFigures();
    showUnplacedNote();
  }

  function loadStateFigures() {
    var page = document.getElementById('chem-page');
    var path = page && page.getAttribute('data-state-figures');
    var body = document.getElementById('state-figures-body');
    if (!path) return;
    if (!selectedCounty) {
      var initial = qs('county');
      selectedCounty = initial ? String(initial).replace(/ County$/i, '') : '';
    }
    fetch(path).then(function (r) {
      if (!r.ok) throw new Error('figures ' + r.status);
      return r.json();
    }).then(function (data) {
      stateFigures = data;
      if (page.getAttribute('data-source') === 'state-figures') startFiguresOnly();
      else renderStateFigures();
    }).catch(function () {
      if (body) body.innerHTML = '<p class="note">The state figures could not be loaded.</p>';
    });
  }

  var countySummary = null;
  function showUnplacedNote() {
    var meta = pageMeta();
    if (!meta || meta.source !== 'cdpr' || meta.scope !== 'california') return;
    function paint(sum) {
      if (!root.UnplacedNote || !sum) return;
      var host = document.getElementById('unplacedNote');
      if (!host) {
        host = document.createElement('aside');
        host.id = 'unplacedNote';
        host.className = 'unplaced-note';
        host.setAttribute('aria-live', 'polite');
        var banner = document.getElementById('county-banner');
        if (banner && banner.parentNode) banner.parentNode.insertBefore(host, banner.nextSibling);
        else document.body.insertBefore(host, document.body.firstChild);
      }
      var county = selectedCounty || '';
      var info = root.UnplacedNote.fromCountySummary(sum, county ? { county: county } : {});
      if (info && !county) {
        info.countyNote = 'This chemical page counts reported use, including records with no field location. The live map draws only the records that have a location.';
      } else if (info) {
        info.countyNote = 'These figures are for every recorded use in the county, not only this chemical. The live map draws only the records that have a location.';
      }
      var html = root.UnplacedNote.noteHtml(info, {
        href: county ? '/?tab=map&county=' + encodeURIComponent(county) : '/?tab=map',
        linkText: county ? 'Open this county on the live map' : 'Open the California live map'
      });
      host.hidden = !html;
      host.innerHTML = html || '';
      var more = host.querySelector('.unplaced-more');
      if (more && root.matchMedia && root.matchMedia('(min-width:561px)').matches) more.open = true;
    }
    function ready() {
      if (countySummary) { paint(countySummary); return; }
      fetch('/data/county_summary.json').then(function (r) { return r.ok ? r.json() : null; }).then(function (sum) {
        countySummary = sum;
        paint(sum);
      }).catch(function () {});
    }
    if (root.UnplacedNote) ready();
    else {
      var s = document.createElement('script');
      s.src = '/js/unplaced-note.js';
      s.onload = ready;
      document.head.appendChild(s);
    }
  }

  function boot() {
    if (!document.getElementById('chem-page')) return;
    loadStateFigures();
    var meta = pageMeta();
    if (meta && meta.source === 'state-figures') return;
    fetch('/data/chemical_links_index.json').then(function (r) {
      if (!r.ok) throw new Error('index ' + r.status);
      return r.json();
    }).then(function (index) {
      start(index);
      fillNewerRecords(pageMeta());
    }).catch(function () {
      var box = document.getElementById('county-hit');
      if (box) box.innerHTML = '<p class="miss">County figures could not be loaded.</p>';
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();

  root.ChemicalMap = {
    norm: norm,
    range: range,
    findCounty: findCounty,
    covers2020: covers2020,
    newerRecordsLine: newerRecordsLine,
    stateFiguresHtml: stateFiguresHtml,
    countyKeyMatch: countyKeyMatch,
    fmtAmount: fmtAmount
  };
})(typeof window !== 'undefined' ? window : this);
