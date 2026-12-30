/* Water test results section on state pages. The static spray map stays the
   main map. The water-test map loads only when its section is near view or
   its toggle is turned on. Query ?layer=water-tests scrolls to the section
   and turns the layer on. */
(function (root) {
  var FAIL_TEXT = 'Water test results could not be loaded. Please try again later.';
  var libsReady = null;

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
    var asked = String(q.layer || '').trim().toLowerCase();
    return {
      layer: asked === 'none' ? 'none' : 'water-tests',
      jump: asked === 'water-tests',
      embed: q.embed === '1'
    };
  }

  function siteBounds(features) {
    var s = Infinity, w = Infinity, n = -Infinity, e = -Infinity;
    (features || []).forEach(function (f) {
      var c = f && f.geometry && f.geometry.coordinates;
      if (!c || c.length < 2) return;
      var lon = +c[0], lat = +c[1];
      if (!isFinite(lat) || !isFinite(lon)) return;
      if (lat < s) s = lat;
      if (lat > n) n = lat;
      if (lon < w) w = lon;
      if (lon > e) e = lon;
    });
    return s === Infinity ? null : [[s, w], [n, e]];
  }

  function addScript(src) {
    return new Promise(function (resolve, reject) {
      var tag = document.createElement('script');
      tag.src = src;
      tag.onload = function () { resolve(); };
      tag.onerror = function () { reject(new Error(src)); };
      document.head.appendChild(tag);
    });
  }

  function loadLibs() {
    if (root.L && root.WaterTests) return Promise.resolve();
    if (libsReady) return libsReady;
    if (!root.SprayLeaflet) {
      var css = document.createElement('link');
      css.rel = 'stylesheet';
      css.href = '/vendor/leaflet/leaflet.css';
      document.head.appendChild(css);
    }
    libsReady = Promise.all([
      root.L ? null : (root.SprayLeaflet || addScript('/vendor/leaflet/leaflet.js')),
      root.WaterTests ? null : addScript('/js/water-tests.js')
    ]).catch(function (err) { libsReady = null; throw err; });
    return libsReady;
  }

  function start(opts) {
    if (!opts || !opts.mapId) return null;
    var el = document.getElementById(opts.mapId);
    var section = document.getElementById(opts.sectionId || 'water-tests');
    if (!el || !section) return null;
    var toggle = section.querySelector('.wt-toggle input');
    var frame = section.querySelector('.wt-frame');
    var status = section.querySelector('.wt-status');
    var legend = section.querySelector('.wt-legend');
    if (!toggle || !frame || !status) return null;
    var query = parseQuery(root.location && root.location.search);
    var state = { map: null, group: null, query: query, loading: null, observer: null };

    function say(text) {
      status.textContent = text || '';
      status.hidden = !text;
    }

    function showMap(on) {
      frame.hidden = !on;
      if (legend) legend.hidden = !on;
    }

    function fail() {
      state.loading = null;
      showMap(false);
      if (toggle.checked) say(FAIL_TEXT);
    }

    function load() {
      if (state.loading) return state.loading;
      stopWatching();
      showMap(true);
      say('Loading water test results\u2026');
      state.loading = loadLibs().then(function () {
        return root.WaterTests.load(opts.state);
      }).then(function (data) {
        var bounds = siteBounds(data && data.features);
        if (!bounds) throw new Error('no sites');
        var L = root.L;
        showMap(true);
        var map = L.map(el, { scrollWheelZoom: false });
        state.map = map;
        L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}', {
          maxZoom: 19,
          attribution: 'Tiles &copy; Esri'
        }).addTo(map);
        map.fitBounds(bounds, { padding: [24, 24], maxZoom: 12, animate: false });
        var group = L.layerGroup().addTo(map);
        state.group = group;
        return root.WaterTests.fill(group, map, opts.state).then(function () {
          if (!group._wtData) throw new Error('no data');
          var sourcesReady = root.DrinkingWaterSources
            ? Promise.resolve()
            : addScript('/js/drinking-water-sources.js').catch(function () {});
          return sourcesReady.then(function () {
            if (!root.DrinkingWaterSources || !L.control || !L.control.layers) return;
            var srcGroup = L.layerGroup();
            state.sources = srcGroup;
            L.control.layers(null, { 'Drinking-water sources (service areas, not intakes)': srcGroup }, { collapsed: true }).addTo(map);
            map.on('overlayadd', function (e) {
              if (e.layer === srcGroup) root.DrinkingWaterSources.fill(srcGroup, map, opts.state);
            });
            map.on('overlayremove', function (e) {
              if (e.layer === srcGroup && root.DrinkingWaterSources.hideLegend) root.DrinkingWaterSources.hideLegend(map);
            });
            if (root.document && root.document.createElement) {
              var note = root.document.createElement('p');
              note.className = 'wt-sources-note';
              note.textContent = root.DrinkingWaterSources.NOTE;
              if (legend && legend.parentNode && section.querySelector && !section.querySelector('.wt-sources-note')) {
                legend.parentNode.insertBefore(note, legend.nextSibling);
              }
            }
          }).then(function () {
            if (!group._wtData) throw new Error('no data');
            say('');
            showMap(toggle.checked);
          });
        });
      }).catch(function () {
        if (state.map) { state.map.remove(); state.map = null; state.group = null; }
        fail();
      });
      return state.loading;
    }

    function stopWatching() {
      if (state.observer) { state.observer.disconnect(); state.observer = null; }
      if (state.onScroll) {
        root.removeEventListener('scroll', state.onScroll);
        root.removeEventListener('resize', state.onScroll);
        state.onScroll = null;
      }
    }

    function watch() {
      if (root.IntersectionObserver) {
        state.observer = new root.IntersectionObserver(function (entries) {
          if (entries.some(function (entry) { return entry.isIntersecting; }) && toggle.checked) load();
        }, { rootMargin: '100px 0px' });
        state.observer.observe(section);
        return;
      }
      state.onScroll = function () {
        if (toggle.checked && section.getBoundingClientRect().top < root.innerHeight + 100) load();
      };
      root.addEventListener('scroll', state.onScroll);
      root.addEventListener('resize', state.onScroll);
      state.onScroll();
    }

    toggle.checked = query.layer !== 'none';
    showMap(toggle.checked);
    say('');
    toggle.addEventListener('change', function () {
      say('');
      if (!toggle.checked) {
        stopWatching();
        if (state.map) state.map.closePopup();
        showMap(false);
        return;
      }
      showMap(true);
      if (state.map) state.map.invalidateSize();
      else if (state.loading) say('Loading water test results\u2026');
      load();
    });

    if (query.jump) {
      section.scrollIntoView({ block: 'start' });
      load();
    } else if (toggle.checked) {
      watch();
    }
    state.load = load;
    return state;
  }

  root.StateWaterMap = {
    FAIL_TEXT: FAIL_TEXT,
    parseQuery: parseQuery,
    siteBounds: siteBounds,
    start: start
  };
})(typeof window !== 'undefined' ? window : this);
