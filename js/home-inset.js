/* Homepage preview map. Cycles through reported spraying and the site's other
   public layers. Water tests are monitoring results. Planned use is plans.
   Caltrans records are crew work orders. None of those counts are spray totals.
   The homepage reads data/water_tests/preview.json, not the full water-test files. */
(function (root) {
  var CYCLE_MS = 6000;
  var PREVIEW_URL = 'data/water_tests/preview.json';
  var PLANNED_URL = 'data/planned_use/planned_use.geojson';
  var CALTRANS_URL = 'data/caltrans/work_orders.geojson';
  var VIEW_ORDER = ['spray', 'water-ca', 'planned', 'caltrans', 'water-us'];

  function fmt(n) {
    return (+n || 0).toLocaleString('en-US');
  }

  function reducedMotion() {
    try {
      return !!(root.matchMedia && root.matchMedia('(prefers-reduced-motion: reduce)').matches);
    } catch (e) {
      return false;
    }
  }

  function boundsOf(points) {
    var lats = [], lons = [];
    (points || []).forEach(function (p) {
      var lat = Array.isArray(p) ? +p[0] : +p.lat;
      var lon = Array.isArray(p) ? +p[1] : +(p.lon != null ? p.lon : p.lng);
      if (!isFinite(lat) || !isFinite(lon)) return;
      lats.push(lat);
      lons.push(lon);
    });
    if (!lats.length) return null;
    return [[Math.min.apply(null, lats), Math.min.apply(null, lons)],
      [Math.max.apply(null, lats), Math.max.apply(null, lons)]];
  }

  function featurePoints(features) {
    var pts = [];
    (features || []).forEach(function (f) {
      var c = f && f.geometry && f.geometry.coordinates;
      if (c && c.length >= 2 && isFinite(+c[1]) && isFinite(+c[0])) pts.push([+c[1], +c[0]]);
    });
    return pts;
  }

  function sanDiegoRoadside(features) {
    return (features || []).filter(function (f) {
      var p = (f && f.properties) || {};
      return p.county === 'San Diego' && p.activity === 'C21040';
    });
  }

  function previewStates(preview) {
    var states = (preview && preview.states) || {};
    return Object.keys(states).map(function (code) {
      var info = states[code] || {};
      return {
        code: code,
        name: info.name || code,
        sites: +info.sites || 0,
        results: +info.results || 0,
        bounds: info.bounds,
        points: info.points || []
      };
    }).filter(function (s) { return s.sites > 0 && s.points.length; });
  }

  function captions() {
    return {
      spray: function (n) {
        return 'The ' + fmt(n) + ' most-sprayed map sections in California.';
      },
      waterCa: function (sites, results) {
        return fmt(sites) + ' California water-test sites, ' + fmt(results) + ' results. Not spraying.';
      },
      planned: function (n) {
        return fmt(n) + ' forest herbicide plans from timber notices. Not confirmed spraying.';
      },
      caltrans: function (n) {
        return fmt(n) + ' Caltrans roadside work orders in San Diego County. Not confirmed spraying.';
      },
      waterUs: function (states, sites) {
        return fmt(sites) + ' water-test sites in ' + fmt(states) + ' states. Not spraying.';
      }
    };
  }

  function clusterPreviewPoints(points, step) {
    var groups = {};
    (points || []).forEach(function (pt) {
      var lon = +pt[0], lat = +pt[1];
      if (!isFinite(lat) || !isFinite(lon)) return;
      var key = step
        ? (Math.round(lat / step) * step).toFixed(3) + ',' + (Math.round(lon / step) * step).toFixed(3)
        : lon.toFixed(5) + ',' + lat.toFixed(5);
      if (!groups[key]) groups[key] = { lat: 0, lon: 0, n: 0, detected: 0 };
      groups[key].lat += lat;
      groups[key].lon += lon;
      groups[key].n += 1;
      if (+pt[2] > 0) groups[key].detected = 1;
    });
    return Object.keys(groups).map(function (key) {
      var g = groups[key];
      return { lat: g.lat / g.n, lon: g.lon / g.n, n: g.n, detected: g.detected };
    });
  }

  function drawWaterMarkers(group, clusters, renderer) {
    var L = root.L;
    clusters.forEach(function (c) {
      var detected = !!c.detected;
      var radius = c.n > 1 ? 6 : (detected ? 4.5 : 3.5);
      L.circleMarker([c.lat, c.lon], {
        renderer: renderer,
        radius: radius,
        color: detected ? '#e65100' : '#1e63c7',
        weight: 1.8,
        fillColor: '#fff',
        fillOpacity: 0.92,
        interactive: false
      }).addTo(group);
    });
  }

  function hrefFor(id) {
    if (id === 'water-ca') return '?tab=map&layer=water-tests';
    if (id === 'planned') return '?tab=map&layer=planned-use';
    if (id === 'caltrans') return '?tab=map&layer=caltrans';
    if (id === 'water-us') return '/states/';
    return '?tab=map';
  }

  function ctaFor(id) {
    return id === 'water-us' ? 'See the states \u2192' : 'Open the map \u2192';
  }

  var state = {
    started: false,
    map: null,
    groups: {},
    views: {},
    order: [],
    index: 0,
    timer: null,
    userPaused: false,
    hover: false,
    focus: false,
    hidden: false,
    offscreen: false,
    reduced: false,
    shown: false
  };

  function el(id) {
    return root.document ? root.document.getElementById(id) : null;
  }

  function paused() {
    return state.userPaused || state.hover || state.focus || state.hidden || state.offscreen || state.reduced;
  }

  function currentView() {
    return state.views[state.order[state.index]] || null;
  }

  function setCaption(view) {
    var note = el('homeInsetNote');
    var cta = el('homeInsetCta');
    var open = el('homeInsetOpen');
    var live = el('homeInsetLive');
    if (note) note.textContent = view.caption;
    if (cta) cta.textContent = ctaFor(view.id);
    if (open) {
      open.setAttribute('href', view.href);
      open.setAttribute('aria-label', view.caption + ' ' + (view.id === 'water-us' ? 'See every state map.' : 'Open the full map on this view.'));
    }
    if (live) live.textContent = view.caption;
    var picks = root.document ? root.document.querySelectorAll('[data-home-inset-view]') : [];
    for (var i = 0; i < picks.length; i++) {
      var on = picks[i].getAttribute('data-home-inset-view') === view.id;
      picks[i].setAttribute('aria-pressed', on ? 'true' : 'false');
    }
  }

  function showGroup(id) {
    var map = state.map;
    if (!map) return;
    Object.keys(state.groups).forEach(function (key) {
      var g = state.groups[key];
      if (!g) return;
      if (key === id) {
        if (!map.hasLayer(g)) g.addTo(map);
      } else if (map.hasLayer(g)) {
        map.removeLayer(g);
      }
    });
  }

  function frame(view, animate) {
    var map = state.map;
    if (!map || !view || !view.bounds) return;
    var opts = {
      paddingTopLeft: [28, 40],
      paddingBottomRight: [28, 28],
      maxZoom: view.maxZoom || 10,
      animate: !!animate
    };
    if (animate && map.flyToBounds) map.flyToBounds(view.bounds, opts);
    else map.fitBounds(view.bounds, opts);
  }

  function applyView(id, animate) {
    var view = state.views[id];
    if (!view) return;
    var idx = state.order.indexOf(id);
    if (idx >= 0) state.index = idx;
    showGroup(id);
    frame(view, animate && !state.reduced);
    setCaption(view);
    state.shown = true;
  }

  function nextIndex() {
    if (!state.order.length) return 0;
    return (state.index + 1) % state.order.length;
  }

  function stopTimer() {
    if (state.timer) {
      clearTimeout(state.timer);
      state.timer = null;
    }
  }

  function schedule() {
    stopTimer();
    if (paused() || state.order.length < 2) return;
    state.timer = setTimeout(function () {
      state.timer = null;
      var next = state.order[nextIndex()];
      if (next) applyView(next, true);
      schedule();
    }, CYCLE_MS);
  }

  function syncPauseButton() {
    var btn = el('homeInsetPause');
    if (!btn) return;
    btn.setAttribute('aria-pressed', state.userPaused || state.reduced ? 'true' : 'false');
    btn.textContent = (state.userPaused || state.reduced) ? 'Play preview' : 'Pause preview';
    if (state.reduced) {
      btn.disabled = true;
      btn.title = 'Preview stays still because reduced motion is on';
    }
  }

  function addView(view) {
    if (!view || !view.id || state.views[view.id]) return;
    state.views[view.id] = view;
    state.order = VIEW_ORDER.filter(function (id) { return !!state.views[id]; });
    var pick = root.document && root.document.querySelector('[data-home-inset-view="' + view.id + '"]');
    if (pick) pick.hidden = false;
    if (!state.shown && state.order.length) applyView(state.order[0], false);
    schedule();
  }

  function fetchJson(url) {
    return fetch(url, { cache: 'no-store' }).then(function (r) {
      if (!r.ok) throw new Error(url + ' ' + r.status);
      return r.json();
    });
  }

  function drawSpray(rows) {
    var L = root.L;
    var top = (rows || []).filter(function (p) {
      return isFinite(p.lat) && isFinite(p.lon) && +p.lbs > 0;
    }).sort(function (a, b) { return (+b.lbs) - (+a.lbs); }).slice(0, 3000);
    if (!top.length) return null;
    var mx = +top[0].lbs || 1;
    var rnd = L.canvas({ padding: 0.1 });
    var group = L.layerGroup();
    top.slice().reverse().forEach(function (p) {
      var r = 0.9 + 2.6 * Math.sqrt((+p.lbs) / mx);
      L.circleMarker([p.lat, p.lon], {
        renderer: rnd, radius: r, stroke: false, fillColor: '#e8590c', fillOpacity: 0.5, interactive: false
      }).addTo(group);
    });
    return {
      id: 'spray',
      group: group,
      bounds: boundsOf(top.map(function (p) { return [p.lat, p.lon]; })),
      maxZoom: 7,
      caption: captions().spray(top.length),
      href: hrefFor('spray')
    };
  }

  function drawWaterCa(preview) {
    var L = root.L;
    var ca = preview && preview.states && preview.states.CA;
    if (!ca || !ca.points || !ca.points.length) return null;
    var group = L.layerGroup();
    var renderer = L.canvas({ padding: 0.2 });
    drawWaterMarkers(group, clusterPreviewPoints(ca.points, 0.16), renderer);
    var pts = ca.points.map(function (pt) { return [pt[1], pt[0]]; });
    return {
      id: 'water-ca',
      group: group,
      bounds: boundsOf(pts),
      maxZoom: 7,
      caption: captions().waterCa(ca.sites || pts.length, ca.results || 0),
      href: hrefFor('water-ca')
    };
  }

  function drawPlanned(data) {
    var L = root.L;
    var features = (data && data.features) || [];
    var pts = featurePoints(features);
    if (!pts.length) return null;
    var group = L.layerGroup();
    features.forEach(function (f) {
      var c = f && f.geometry && f.geometry.coordinates;
      if (!c || c.length < 2) return;
      L.marker([c[1], c[0]], {
        interactive: false,
        keyboard: false,
        icon: L.divIcon({
          className: 'plannedpin-wrap',
          html: '<span class="plannedpin" style="display:inline-block;box-sizing:border-box;width:10px;height:10px;transform:rotate(45deg);border:2px dashed #6a1b9a;background:transparent"></span>',
          iconSize: [14, 14],
          iconAnchor: [7, 7]
        })
      }).addTo(group);
    });
    return {
      id: 'planned',
      group: group,
      bounds: boundsOf(pts),
      maxZoom: 9,
      caption: captions().planned(pts.length),
      href: hrefFor('planned')
    };
  }

  function drawCaltrans(data) {
    var L = root.L;
    var rows = sanDiegoRoadside((data && data.features) || []);
    var pts = featurePoints(rows);
    if (!pts.length) return null;
    var group = L.layerGroup();
    pts.forEach(function (pt) {
      L.circleMarker(pt, {
        radius: 3.2,
        color: '#0f5f6b',
        weight: 1.5,
        fillColor: '#fff',
        fillOpacity: 0.35,
        interactive: false
      }).addTo(group);
    });
    return {
      id: 'caltrans',
      group: group,
      bounds: boundsOf(pts),
      maxZoom: 10,
      caption: captions().caltrans(pts.length),
      href: hrefFor('caltrans')
    };
  }

  function drawWaterUs(preview) {
    var L = root.L;
    var states = previewStates(preview);
    if (!states.length) return null;
    var group = L.layerGroup();
    var renderer = L.canvas({ padding: 0.2 });
    var pts = [];
    var sites = 0;
    var allPoints = [];
    states.forEach(function (st) {
      sites += st.sites;
      st.points.forEach(function (pt) {
        pts.push([pt[1], pt[0]]);
        allPoints.push(pt);
      });
    });
    drawWaterMarkers(group, clusterPreviewPoints(allPoints, 0.45), renderer);
    return {
      id: 'water-us',
      group: group,
      bounds: [[24.4, -125.0], [49.5, -66.8]],
      maxZoom: 4,
      caption: captions().waterUs(states.length, sites),
      href: hrefFor('water-us')
    };
  }

  function wireControls() {
    var block = el('homeInsetBlock');
    var pause = el('homeInsetPause');
    if (pause) {
      pause.addEventListener('click', function () {
        if (state.reduced) return;
        state.userPaused = !state.userPaused;
        syncPauseButton();
        schedule();
      });
    }
    var picks = root.document.querySelectorAll('[data-home-inset-view]');
    for (var i = 0; i < picks.length; i++) {
      picks[i].addEventListener('click', function (ev) {
        var id = ev.currentTarget.getAttribute('data-home-inset-view');
        if (!state.views[id]) return;
        applyView(id, true);
        schedule();
      });
    }
    if (block) {
      block.addEventListener('mouseenter', function () { state.hover = true; schedule(); });
      block.addEventListener('mouseleave', function () { state.hover = false; schedule(); });
      block.addEventListener('focusin', function (ev) {
        var keyboard = false;
        try { keyboard = !!(ev.target && ev.target.matches && ev.target.matches(':focus-visible')); } catch (e) { keyboard = true; }
        state.focus = keyboard;
        schedule();
      });
      block.addEventListener('focusout', function (ev) {
        if (block.contains(ev.relatedTarget)) return;
        state.focus = false;
        schedule();
      });
    }
    root.document.addEventListener('visibilitychange', function () {
      state.hidden = !!root.document.hidden;
      schedule();
    });
    if (root.IntersectionObserver && block) {
      var io = new IntersectionObserver(function (entries) {
        var vis = entries[0] && entries[0].isIntersecting && entries[0].intersectionRatio > 0.2;
        state.offscreen = !vis;
        schedule();
      }, { threshold: [0, 0.2, 0.6] });
      io.observe(block);
    }
    var open = el('homeInsetOpen');
    var mapEl = el('homeInsetMap');
    if (mapEl && open) {
      mapEl.addEventListener('click', function (ev) {
        if (ev.target && ev.target.closest && ev.target.closest('.leaflet-control-attribution')) return;
        open.click();
      });
    }
  }

  function start() {
    if (state.started) {
      if (state.map) setTimeout(function () { state.map.invalidateSize(); }, 50);
      schedule();
      return;
    }
    if (typeof root.L === 'undefined') return;
    var mapEl = el('homeInsetMap');
    if (!mapEl) return;
    state.started = true;
    state.reduced = reducedMotion();
    state.hidden = !!(root.document && root.document.hidden);
    var map = root.L.map(mapEl, {
      zoomControl: false,
      attributionControl: true,
      dragging: false,
      scrollWheelZoom: false,
      doubleClickZoom: false,
      boxZoom: false,
      keyboard: false,
      touchZoom: false,
      tap: false,
      zoomSnap: 0.25
    });
    mapEl._lf = map;
    state.map = map;
    root.L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}', {
      maxZoom: 10,
      attribution: 'Esri, HERE, Garmin, USGS'
    }).addTo(map);
    map.fitBounds([[32.6, -124.3], [41.9, -114.2]]);
    wireControls();
    syncPauseButton();
    setTimeout(function () { map.invalidateSize(); }, 200);

    function loadOtherViews() {
      fetchJson(PREVIEW_URL).then(function (preview) {
        var ca = drawWaterCa(preview);
        if (ca) {
          state.groups['water-ca'] = ca.group;
          addView(ca);
        }
        var us = drawWaterUs(preview);
        if (us) {
          state.groups['water-us'] = us.group;
          addView(us);
        }
      }).catch(function () {});

      fetchJson(PLANNED_URL).then(function (data) {
        var view = drawPlanned(data);
        if (!view) return;
        state.groups.planned = view.group;
        addView(view);
      }).catch(function () {});

      fetchJson(CALTRANS_URL).then(function (data) {
        var view = drawCaltrans(data);
        if (!view) return;
        state.groups.caltrans = view.group;
        addView(view);
      }).catch(function () {});
    }

    if (typeof root.loadCells === 'function') {
      root.loadCells().then(function (rows) {
        var view = drawSpray(rows);
        if (view) {
          state.groups.spray = view.group;
          addView(view);
        }
        loadOtherViews();
      }).catch(function () { loadOtherViews(); });
    } else {
      loadOtherViews();
    }
  }

  root.HomeInset = {
    start: start,
    boundsOf: boundsOf,
    captions: captions,
    hrefFor: hrefFor,
    sanDiegoRoadside: sanDiegoRoadside,
    previewStates: previewStates,
    featurePoints: featurePoints,
    clusterPreviewPoints: clusterPreviewPoints,
    PREVIEW_URL: PREVIEW_URL,
    VIEW_ORDER: VIEW_ORDER
  };
})(typeof window !== 'undefined' ? window : this);
