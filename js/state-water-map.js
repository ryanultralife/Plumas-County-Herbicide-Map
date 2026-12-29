/* Lightweight interactive state map for pages that previously showed a static
   image. Reusable: pass the state code, map element id, and default view.
   Water test results use the same toggle, default-on state, and popup as the
   California map. Query ?layer=water-tests opens the map with that layer on. */
(function (root) {
  var STATES = {};
  var statesReady = null;

  function loadStates() {
    if (statesReady) return statesReady;
    statesReady = fetch('/data/water_tests/states.json', { cache: 'no-store' })
      .then(function (r) { if (!r.ok) throw new Error('states'); return r.json(); })
      .then(function (data) {
        Object.keys(data || {}).forEach(function (code) {
          var info = data[code] || {};
          var view = info.map || {};
          STATES[code] = { lat: view.lat, lon: view.lon, z: view.z, name: info.name || code, bounds: info.bounds };
        });
        return STATES;
      })
      .catch(function () { return STATES; });
    return statesReady;
  }

  function parseQuery(search) {
    var q = {};
    String(search || '').replace(/^\?/, '').split('&').forEach(function (pair) {
      if (!pair) return;
      var eq = pair.indexOf('=');
      var key = eq === -1 ? pair : pair.slice(0, eq);
      var val = eq === -1 ? '' : pair.slice(eq + 1);
      try { key = decodeURIComponent(key.replace(/\+/g, ' ')); } catch (e) {}
      try { val = decodeURIComponent(val.replace(/\+/g, ' ')); } catch (e) {}
      if (key && q[key] == null) q[key] = val;
    });
    var layer = String(q.layer || 'water-tests').trim().toLowerCase();
    if (layer !== 'water-tests' && layer !== 'none') layer = 'water-tests';
    return { layer: layer, embed: q.embed === '1' };
  }

  function start(opts) {
    var L = root.L;
    var WaterTests = root.WaterTests;
    if (!L || !opts || !opts.mapId) return null;
    var query = parseQuery(root.location && root.location.search);
    var el = document.getElementById(opts.mapId);
    if (!el) return null;
    var live = document.querySelector('.map-live');
    var still = document.querySelector('figure.map-static');
    if (live) live.style.display = 'block';
    if (still) still.style.display = 'none';

    var started = { map: null, group: null, query: query };
    loadStates().then(function () {
      var preset = STATES[opts.state] || { lat: 39.8, lon: -98.5, z: 4, name: opts.state };
      var streets = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}', {
        maxZoom: 19,
        attribution: 'Tiles &copy; Esri'
      });
      var map = L.map(opts.mapId, {
        center: [preset.lat, preset.lon],
        zoom: preset.z,
        layers: [streets]
      });
      var group = L.layerGroup();
      var overlays = {};
      overlays[WaterTests ? WaterTests.LAYER_LABEL : 'Water test results'] = group;
      if (query.layer !== 'none') {
        group.addTo(map);
        if (WaterTests) WaterTests.fill(group, map, opts.state);
      }
      L.control.layers({ Streets: streets }, overlays, { collapsed: true }).addTo(map);
      setTimeout(function () { map.invalidateSize(); }, 50);
      started.map = map;
      started.group = group;
    });
    return started;
  }

  root.StateWaterMap = {
    STATES: STATES,
    loadStates: loadStates,
    parseQuery: parseQuery,
    start: start
  };
})(typeof window !== 'undefined' ? window : this);
