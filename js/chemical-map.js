/* County lookup and optional ?county= highlight for chemical map pages.
 * Figures come from /data/chemical_links_index.json. Blank USGS low estimates
 * are missing, not zero. */
(function (root) {
  'use strict';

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
      return;
    }
    if (!hit) {
      highlight(null);
      setBanner('');
      if (box) box.innerHTML = '<p class="miss">No county matched that name. Missing is not zero.</p>';
      return;
    }
    highlight(hit.fips);
    var html = describe(hit, meta);
    setBanner(html);
    if (box) box.innerHTML = '<div class="hit">' + html + '</div>';
    var select = document.getElementById('county-select');
    if (select) select.value = hit.fips;
    if (push && root.history && root.history.replaceState) {
      var url = new URL(root.location.href);
      url.searchParams.set('county', hit.name.replace(/ County$/i, ''));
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
  }

  function boot() {
    if (!document.getElementById('chem-page')) return;
    fetch('/data/chemical_links_index.json').then(function (r) {
      if (!r.ok) throw new Error('index ' + r.status);
      return r.json();
    }).then(start).catch(function () {
      var box = document.getElementById('county-hit');
      if (box) box.innerHTML = '<p class="miss">County figures could not be loaded.</p>';
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();

  root.ChemicalMap = { norm: norm, range: range, findCounty: findCounty };
})(typeof window !== 'undefined' ? window : this);
