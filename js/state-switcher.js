/* 50-state switcher for the live California map and every state page.
   Explicit choices write a cookie so a later visit to / is not geo-routed
   back to another state. Crawlers never run this file. */
(function () {
  var States = window.SprayStates;
  if (!States) return;

  var OPEN = 'spray-states-open';

  function currentState() {
    var fromPath = States.currentFromPath(location.pathname);
    if (fromPath) return fromPath;
    if (location.pathname === '/states' || location.pathname === '/states/' || location.pathname === '/states/index.html') return null;
    return States.resolve('CA');
  }

  function persistAndGo(code) {
    var chosen = States.writePreference(code, document, window.localStorage, location);
    if (!chosen) return;
    var dest = States.hrefFor(chosen);
    var here = location.pathname.replace(/\/$/, '') || '/';
    var there = dest.split('?')[0].replace(/\/$/, '') || '/';
    if (here === there || (chosen.code === 'CA' && (here === '/' || here === '/index.html'))) {
      close();
      paintButtons();
      if (chosen.code === 'CA' && /[?&]state=/i.test(location.search)) {
        try { history.replaceState(null, '', location.pathname + location.hash); } catch (e) {}
      }
      return;
    }
    location.assign(dest);
  }

  function ensureCss() {
    if (document.getElementById('spray-states-css')) return;
    var css = document.createElement('style');
    css.id = 'spray-states-css';
    css.textContent = [
      '#bstates,.state-switch-btn{flex:0 0 auto;height:46px;border:0;border-left:1px solid rgba(255,255,255,.18);background:transparent;color:#cfe3d2;font:bold 11px/1 Arial,Helvetica,sans-serif;padding:0 11px;cursor:pointer;white-space:nowrap}',
      '#bstates:hover,#bstates:focus-visible,.state-switch-btn:hover,.state-switch-btn:focus-visible{background:#1d3f27;color:#fff}',
      '#bstates:focus-visible,.state-switch-btn:focus-visible{outline:3px solid #fd8d3c;outline-offset:-3px}',
      '.state-switch-btn{height:auto;border:1px solid #30363d;border-radius:8px;background:#111a2b;color:#e6edf3;padding:8px 12px;font:700 13px/1.2 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}',
      '.state-switch-btn:hover,.state-switch-btn:focus-visible{background:#1b2838;color:#fff;outline:3px solid #3fb950;outline-offset:2px}',
      '#sprayStatesOverlay{display:none;position:fixed;inset:0;z-index:4000;background:rgba(12,20,14,.55);align-items:flex-start;justify-content:center;padding:12px;overflow:hidden}',
      '#sprayStatesOverlay.on{display:flex}',
      '#sprayStatesPanel{position:relative;box-sizing:border-box;width:min(720px,100%);max-height:calc(100vh - 24px);display:flex;flex-direction:column;background:#fff;color:#1d3f27;border-radius:14px;box-shadow:0 16px 40px rgba(0,0,0,.35);padding:16px 16px 18px;margin:0}',
      '#sprayStatesPanel h2{margin:0 36px 6px 0;font:bold 20px/1.2 Arial,Helvetica,sans-serif}',
      '#sprayStatesPanel .ss-lead{margin:0 0 12px;color:#555;font:13px/1.45 Arial,Helvetica,sans-serif}',
      '#sprayStatesClose{position:absolute;right:10px;top:8px;border:0;background:transparent;font-size:28px;line-height:1;color:#333;cursor:pointer;width:36px;height:36px}',
      '#sprayStatesSearch{width:100%;box-sizing:border-box;font:15px Arial,Helvetica,sans-serif;padding:10px 12px;border:1px solid #b9c7b9;border-radius:8px;margin:0 0 12px}',
      '#sprayStatesGrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px;overflow:auto;min-height:0;padding-right:2px}',
      '#sprayStatesGrid button{display:block;width:100%;text-align:left;border:1px solid #d5e0d5;background:#f7faf7;color:#1d3f27;border-radius:8px;padding:9px 10px;font:13px Arial,Helvetica,sans-serif;cursor:pointer}',
      '#sprayStatesGrid button:hover,#sprayStatesGrid button:focus-visible{border-color:#2E5E3A;background:#eef6ee;outline:none}',
      '#sprayStatesGrid button[aria-current="true"]{background:#2E5E3A;color:#fff;border-color:#2E5E3A;font-weight:bold}',
      '#sprayStatesGrid button small{display:block;color:#678;font-size:11px;font-weight:normal}',
      '#sprayStatesGrid button[aria-current="true"] small{color:#d7eadb}',
      '#sprayStatesEmpty{display:none;color:#666;font:13px Arial;margin:8px 0 0}',
      '.states-gallery-tools{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:0 0 16px}',
      '.states-gallery-tools input{flex:1 1 220px;min-width:180px;font:15px inherit;padding:10px 12px;border-radius:8px;border:1px solid #30363d;background:#111a2b;color:#e6edf3}',
      '@media(max-width:720px){#bstates{padding:0 8px;font-size:10px}#sprayStatesOverlay{padding:8px}#sprayStatesPanel{max-height:calc(100vh - 16px)}}'
    ].join('');
    document.head.appendChild(css);
  }

  function overlay() {
    return document.getElementById('sprayStatesOverlay');
  }

  function close() {
    var el = overlay();
    if (!el) return;
    el.classList.remove('on');
    el.setAttribute('aria-hidden', 'true');
    document.documentElement.classList.remove(OPEN);
  }

  function open() {
    ensureCss();
    var el = overlay();
    if (!el) {
      el = document.createElement('div');
      el.id = 'sprayStatesOverlay';
      el.setAttribute('role', 'dialog');
      el.setAttribute('aria-modal', 'true');
      el.setAttribute('aria-labelledby', 'sprayStatesTitle');
      el.innerHTML = '<div id="sprayStatesPanel"><button type="button" id="sprayStatesClose" aria-label="Close state list">&times;</button><h2 id="sprayStatesTitle">Choose a state</h2><p class="ss-lead">Every state opens its own live map, built from public records. Your choice is remembered so the site does not bounce you back.</p><input id="sprayStatesSearch" type="search" placeholder="Search states, e.g. Texas or TX" aria-label="Search states" autocomplete="off"><div id="sprayStatesGrid"></div><p id="sprayStatesEmpty">No state matches that search.</p></div>';
      document.body.appendChild(el);
      el.addEventListener('click', function (ev) { if (ev.target === el) close(); });
      el.querySelector('#sprayStatesClose').addEventListener('click', close);
      el.querySelector('#sprayStatesSearch').addEventListener('input', renderGrid);
      document.addEventListener('keydown', function (ev) {
        if (ev.key === 'Escape') close();
      });
    }
    renderGrid();
    el.classList.add('on');
    el.setAttribute('aria-hidden', 'false');
    document.documentElement.classList.add(OPEN);
    var search = document.getElementById('sprayStatesSearch');
    if (search) { search.value = ''; renderGrid(); search.focus(); }
  }

  function renderGrid() {
    var grid = document.getElementById('sprayStatesGrid');
    var empty = document.getElementById('sprayStatesEmpty');
    var search = document.getElementById('sprayStatesSearch');
    if (!grid) return;
    var q = ((search && search.value) || '').trim().toLowerCase();
    var here = currentState();
    var shown = 0;
    grid.innerHTML = States.STATES.map(function (s) {
      var hay = (s.name + ' ' + s.code + ' ' + s.slug).toLowerCase();
      if (q && hay.indexOf(q) === -1) return '';
      shown++;
      var current = here && here.code === s.code;
      var note = s.code === 'CA' ? 'Live map' : s.code;
      return '<button type="button" data-code="' + s.code + '"' + (current ? ' aria-current="true"' : '') + '><span>' + s.name + '</span><small>' + note + '</small></button>';
    }).join('');
    Array.prototype.forEach.call(grid.querySelectorAll('button'), function (btn) {
      btn.addEventListener('click', function () { persistAndGo(btn.getAttribute('data-code')); });
    });
    if (empty) empty.style.display = shown ? 'none' : 'block';
  }

  function paintButtons() {
    var here = currentState();
    var current = here ? here.name : 'all states';
    Array.prototype.forEach.call(document.querySelectorAll('[data-state-switcher]'), function (btn) {
      btn.setAttribute('aria-haspopup', 'dialog');
      btn.setAttribute('aria-label', 'Switch state, currently ' + current);
      if (btn.id === 'bstates') btn.textContent = 'States';
      else if (btn.classList.contains('hm-btn')) btn.textContent = 'Switch state';
      else if (btn.classList.contains('state-switch-btn')) btn.textContent = here ? (here.name + ' ▾') : 'Switch state';
    });
  }

  function wireButtons() {
    Array.prototype.forEach.call(document.querySelectorAll('[data-state-switcher]'), function (btn) {
      if (btn._sprayWired) return;
      btn._sprayWired = true;
      btn.addEventListener('click', function (ev) {
        ev.preventDefault();
        open();
      });
    });
  }

  function injectHomeButton() {
    var nav = document.getElementById('nav');
    if (!nav || document.getElementById('bstates')) return;
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.id = 'bstates';
    btn.setAttribute('data-state-switcher', 'open');
    btn.textContent = 'States';
    var x = nav.querySelector('a.navx');
    if (x) nav.insertBefore(btn, x);
    else nav.appendChild(btn);
  }

  function injectDarkButton() {
    var nav = document.querySelector('header.top nav');
    if (!nav || nav.querySelector('[data-state-switcher]')) return;
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'state-switch-btn';
    btn.setAttribute('data-state-switcher', 'open');
    nav.insertBefore(btn, nav.firstChild);
  }

  function wireCaliforniaLinks() {
    Array.prototype.forEach.call(document.querySelectorAll('a[href="/"],a[href="/?state=ca"]'), function (a) {
      if (a._sprayCa) return;
      a._sprayCa = true;
      a.addEventListener('click', function () {
        States.writePreference('CA', document, window.localStorage, location);
      });
    });
    Array.prototype.forEach.call(document.querySelectorAll('a[href^="/states/"]'), function (a) {
      if (a._spraySt) return;
      var m = (a.getAttribute('href') || '').match(/^\/states\/([a-z0-9-]+)\/?$/i);
      if (!m) return;
      a._spraySt = true;
      a.addEventListener('click', function () {
        States.writePreference(m[1], document, window.localStorage, location);
      });
    });
  }

  function galleryTools() {
    var grid = document.querySelector('.grid');
    if (!grid) return;
    if (!document.querySelector('a.card[href="/?state=ca"], a.card[href="/"]')) {
      var ca = document.createElement('a');
      ca.className = 'card';
      ca.href = '/?state=ca';
      ca.innerHTML = '<img src="/og.png" width="1200" height="630" loading="lazy" alt="California live pesticide spray map"><div class="t"><strong>California</strong><span>Live interactive map of reported applications</span></div>';
      grid.insertBefore(ca, grid.firstChild);
    }
    var input = document.getElementById('statesGallerySearch');
    if (!input) {
      var tools = document.createElement('div');
      tools.className = 'states-gallery-tools';
      tools.innerHTML = '<input id="statesGallerySearch" type="search" placeholder="Find a state" aria-label="Find a state" autocomplete="off">';
      grid.parentNode.insertBefore(tools, grid);
      input = document.getElementById('statesGallerySearch');
    }
    if (!input || input._sprayWired) return;
    input._sprayWired = true;
    input.addEventListener('input', function () {
      var q = this.value.trim().toLowerCase();
      Array.prototype.forEach.call(grid.querySelectorAll('a.card'), function (card) {
        var text = (card.textContent || '').toLowerCase();
        card.style.display = !q || text.indexOf(q) !== -1 ? '' : 'none';
      });
    });
  }

  function applyQueryChoice() {
    var q;
    try { q = new URLSearchParams(location.search); } catch (e) { return false; }
    if (!q.has('state')) return false;
    var chosen = States.resolve(q.get('state'));
    if (!chosen) return false;
    States.writePreference(chosen.code, document, window.localStorage, location);
    if (chosen.code !== 'CA' && (location.pathname === '/' || location.pathname === '/index.html')) {
      location.replace(States.hrefFor(chosen));
      return true;
    }
    return false;
  }

  function maybeGeoRoute() {
    if (location.pathname !== '/' && location.pathname !== '/index.html') return;
    if (document.documentElement.classList.contains('embed')) return;
    if (States.hasCaliforniaDeepLink(location.search)) return;
    if (!States.isBareHome(location.search)) return;
    if (States.readPreference(document, window.localStorage)) return;
    if (!window.fetch) return;
    fetch('/api/geo', { cache: 'no-store' }).then(function (r) {
      if (!r.ok) throw 0;
      return r.json();
    }).then(function (geo) {
      if (States.readPreference(document, window.localStorage)) return;
      var country = String(geo && geo.country || '').toUpperCase();
      var region = States.resolve(geo && geo.region);
      if (country !== 'US' || !region || region.code === 'CA') return;
      location.replace(States.hrefFor(region));
    }).catch(function () {});
  }

  /* For pages that add their own buttons after load (js/state-app.js). */
  window.SprayStateSwitcher = { refresh: function () { ensureCss(); wireButtons(); paintButtons(); wireCaliforniaLinks(); } };

  function boot() {
    if (document.documentElement.classList.contains('embed')) return;
    ensureCss();
    injectHomeButton();
    injectDarkButton();
    wireButtons();
    paintButtons();
    wireCaliforniaLinks();
    galleryTools();
    loadRecentAdditions();
    if (applyQueryChoice()) return;
    maybeGeoRoute();
  }

  function loadRecentAdditions() {
    var path = location.pathname || '';
    var onStatePage = /^\/states\/[a-z0-9-]+\/?$/i.test(path);
    if (!onStatePage) return;
    if (document.getElementById('spray-ingest-recent')) return;
    var helper = document.createElement('script');
    helper.src = '/js/ingest-log.js';
    helper.onload = function () {
      var recent = document.createElement('script');
      recent.id = 'spray-ingest-recent';
      recent.src = '/js/ingest-recent.js';
      document.head.appendChild(recent);
    };
    document.head.appendChild(helper);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
