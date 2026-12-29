/* CAL FIRE timber harvest plan boundaries.
   Plan areas only. These are not confirmed pesticide applications and are
   not added to map totals. Private timber-owner names are grouped. */
(function (root) {
  var DATA_URL = 'data/timber_harvest/plans.geojson';
  var LAYER_LABEL = 'Timber harvest plans — CAL FIRE boundaries';
  var cache = null;

  function esc(value) {
    return String(value == null ? '' : value)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }

  function normalizePlan(value) {
    return String(value || '').trim().toUpperCase();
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
    return {
      layer: String(q.layer || '').toLowerCase() === 'timber-harvest',
      plan: normalizePlan(q.plan || q.thp || '')
    };
  }

  function deepLink(plan) {
    var params = ['tab=map', 'layer=timber-harvest'];
    if (plan) params.push('plan=' + encodeURIComponent(plan));
    return '/?' + params.join('&');
  }

  function popupHtml(props) {
    var p = props || {};
    var html = '<div style="font-size:13px;line-height:1.45">';
    html += '<b>' + esc(p.plan || 'Timber harvest plan') + '</b><br>';
    html += 'Units: ' + esc(p.units || 'Not reported') + '<br>';
    html += 'Timber owner: ' + esc(p.timber_owner || 'Unknown') + '<br>';
    html += 'Status: ' + esc(p.status || 'Not reported') + '<br>';
    html += 'Approved: ' + esc(p.approved || 'Not reported') + '<br>';
    html += 'Acres: ' + esc(p.acres == null ? '' : p.acres) + '<br>';
    html += '<div style="margin-top:8px"><a href="' + deepLink(p.plan) + '">Share this plan</a></div>';
    html += '<div style="margin-top:8px;font-size:11px;color:#666">CAL FIRE timber harvest plan boundary. This is a plan area, not a confirmed pesticide application.</div>';
    html += '</div>';
    return html;
  }

  function load() {
    if (cache) return Promise.resolve(cache);
    return fetch(DATA_URL, { cache: 'force-cache' }).then(function (r) {
      if (!r.ok) throw new Error(DATA_URL);
      return r.json();
    }).then(function (j) { cache = j; return j; });
  }

  function fill(group, map, plan) {
    var L = root.L;
    if (!L || !group) return Promise.resolve(group);
    var query = parseQuery(root.location && root.location.search);
    var want = normalizePlan(plan || query.plan);
    return load().then(function (fc) {
      if (map && !map.hasLayer(group)) return group;
      group.clearLayers();
      var chosen = null;
      L.geoJSON(fc, {
        style: function (feat) {
          var on = want && normalizePlan(feat.properties && feat.properties.plan) === want;
          return { color: on ? '#111111' : '#6b4f2a', weight: on ? 3 : 0.7, fillColor: '#c4a46a', fillOpacity: on ? 0.45 : 0.22 };
        },
        onEachFeature: function (feat, lyr) {
          var p = feat.properties || {};
          lyr.bindPopup(function () { return popupHtml(p); }, { maxWidth: 320 });
          if (want && normalizePlan(p.plan) === want) chosen = lyr;
        }
      }).addTo(group);
      if (chosen && chosen.getBounds) {
        map.fitBounds(chosen.getBounds(), { padding: [28, 28], maxZoom: 13, animate: false });
        chosen.openPopup();
      }
      return group;
    }).catch(function () { return group; });
  }

  function register(map, overlays, reg) {
    if (!map || !reg) return null;
    var group = reg(LAYER_LABEL, function (g) { fill(g, map); }, false);
    group._keep = true;
    var query = parseQuery(root.location && root.location.search);
    if (query.layer) {
      setTimeout(function () {
        try { map.addLayer(group); fill(group, map, query.plan); } catch (e) {}
      }, 400);
    }
    return group;
  }

  root.TimberHarvest = {
    LAYER_LABEL: LAYER_LABEL,
    parseQuery: parseQuery,
    deepLink: deepLink,
    popupHtml: popupHtml,
    load: load,
    fill: fill,
    register: register
  };
})(typeof window !== 'undefined' ? window : this);
