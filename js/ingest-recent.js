/* Recent out-of-state and multi-state loads from data/ingest_log.json.
   Renders on /states/ and on each state page. Does not edit those HTML files
   beyond the gallery placeholder, so daily state-page PRs stay untouched. */
(function () {
  var Log = window.SprayIngestLog;
  var States = window.SprayStates;
  if (!Log) return;

  var KIND = {
    applications: 'Applications',
    names: 'Operator names',
    water: 'Water testing',
    water_tests: 'Water-test results',
    map_layer: 'Map layer',
    state_figures: 'State figures',
    other: 'Other records',
    fix: 'Correction'
  };

  function esc(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function pageState() {
    var path = location.pathname || '';
    if (path === '/states' || path === '/states/' || path === '/states/index.html') return { gallery: true };
    var m = path.match(/^\/states\/([a-z0-9-]+)\/?$/i);
    if (!m || !States) return null;
    var hit = States.resolve(m[1]);
    return hit && hit.code !== 'CA' ? { gallery: false, state: hit } : null;
  }

  function stateLabel(load) {
    var codes = Log.statesOf(load);
    return codes.map(function (code) {
      var hit = States && States.resolve(code);
      return hit ? hit.name : code;
    }).join(' and ');
  }

  function dayLabel(iso) {
    var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso || '');
    if (!m) return iso || '';
    var dt = new Date(+m[1], +m[2] - 1, +m[3]);
    return dt.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
  }

  function countLabel(load) {
    if (load.rows == null) return '';
    var unit = load.unit || (load.kind === 'applications' ? 'applications' : 'records');
    return Number(load.rows).toLocaleString('en-US') + ' ' + unit;
  }

  function ensureCss() {
    if (document.getElementById('spray-ingest-recent-css')) return;
    var css = document.createElement('style');
    css.id = 'spray-ingest-recent-css';
    css.textContent = [
      '.recent-additions{margin:22px 0 0;background:#111a2b;border:1px solid #1f2a3d;border-radius:12px;padding:16px 18px}',
      '.recent-additions h2{font-size:18px;margin:0 0 4px}',
      '.recent-additions .lead{margin:0 0 12px;font-size:14px;color:#9da7b3}',
      '.recent-additions ol{list-style:none;margin:0;padding:0}',
      '.recent-additions li{padding:10px 0;border-top:1px solid #1f2a3d}',
      '.recent-additions li:first-child{border-top:0;padding-top:0}',
      '.recent-additions .when{display:block;font-size:12px;color:#8b949e}',
      '.recent-additions .what{display:block;margin-top:2px}',
      '.recent-additions .meta{display:block;margin-top:2px;font-size:13px;color:#9da7b3}',
      '.recent-additions a{color:#58a6ff}',
      '@media(max-width:600px){.recent-additions{padding:14px 12px}.recent-additions h2{font-size:17px}}'
    ].join('');
    document.head.appendChild(css);
  }

  function hostFor(info) {
    var existing = document.getElementById('recent-additions');
    if (existing) return existing;
    var section = document.createElement('section');
    section.id = 'recent-additions';
    section.className = 'recent-additions';
    section.setAttribute('aria-labelledby', 'recent-additions-title');
    var footer = document.querySelector('footer');
    if (footer && footer.parentNode) footer.parentNode.insertBefore(section, footer);
    else document.body.appendChild(section);
    return section;
  }

  function render(section, loads, info) {
    var title = info.gallery ? 'Recent additions outside California' : 'Recent additions in ' + info.state.name;
    var lead = info.gallery
      ? 'New public records on state pages. Water tests, map layers, state figures, permits, planned areas and annual totals are listed here and are not counted as applications.'
      : 'New public records for this state. Water tests, state figures, permits, planned areas and annual totals are not counted as applications.';
    var h = '<h2 id="recent-additions-title">' + esc(title) + '</h2><p class="lead">' + esc(lead) + '</p>';
    if (!loads.length) {
      h += '<p class="lead">No recent loads logged for this page.</p>';
    } else {
      h += '<ol>';
      loads.forEach(function (load) {
        var href = load.link || (States && Log.statesOf(load)[0] ? States.hrefFor(Log.statesOf(load)[0]) : '');
        var name = href ? '<a href="' + esc(href) + '">' + esc(load.source) + '</a>' : esc(load.source);
        h += '<li><span class="when">' + esc(dayLabel(load.date)) + ' · ' + esc(stateLabel(load)) +
          ' · ' + esc(KIND[load.kind] || load.kind) + '</span>' +
          '<span class="what">' + name + '</span>' +
          '<span class="meta">' + esc(load.summary || countLabel(load)) + '</span></li>';
      });
      h += '</ol>';
    }
    section.innerHTML = h;
    section.hidden = false;
  }

  function boot() {
    if (document.documentElement.classList.contains('embed')) return;
    var info = pageState();
    if (!info) return;
    ensureCss();
    var section = hostFor(info);
    fetch('/data/ingest_log.json', { cache: 'no-store' }).then(function (r) {
      if (!r.ok) throw 0;
      return r.json();
    }).then(function (j) {
      var loads = (j.loads || []).filter(Log.isOutOfStateLoad);
      if (!info.gallery) loads = loads.filter(function (load) { return Log.coversState(load, info.state.code); });
      render(section, loads, info);
    }).catch(function () {
      section.hidden = true;
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
