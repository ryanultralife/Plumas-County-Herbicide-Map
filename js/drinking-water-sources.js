/* Optional drinking-water source overlay.
   Service areas and watershed importance only. Exact intake locations are
   not public and are not shown. */
(function (root) {
  var cache = {};
  var NOTE = 'Exact intake locations are not public. This overlay shows published service areas and watershed importance, not intakes, private sources, or system contacts.';

  function esc(value) {
    return String(value == null ? '' : value)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }

  function dataUrl(state, kind) {
    var code = String(state || 'CA').toLowerCase();
    if (kind === 'f2f') return '/data/drinking_water/f2f_ca.geojson';
    if (code === 'ca') return '/data/drinking_water/ca_service_areas.geojson';
    return '/data/drinking_water/service_areas_' + code + '.geojson';
  }

  function load(url) {
    if (cache[url]) return Promise.resolve(cache[url]);
    return fetch(url, { cache: 'force-cache' }).then(function (r) {
      if (!r.ok) throw new Error(url);
      return r.json();
    }).then(function (j) { cache[url] = j; return j; });
  }

  function color(feature, kind) {
    if (kind === 'f2f') {
      var rank = +(feature.properties && feature.properties.imp_r) || 0;
      if (rank >= 80) return '#08519c';
      if (rank >= 60) return '#3182bd';
      if (rank >= 40) return '#6baed6';
      return '#c6dbef';
    }
    var cls = feature.properties && feature.properties.source_class;
    if (cls === 'surface') return '#2171b5';
    if (cls === 'groundwater') return '#238b45';
    return '#969696';
  }

  function popup(feature, kind) {
    var p = feature.properties || {};
    var html = '<div style="font-size:13px;line-height:1.45">';
    if (kind === 'f2f') {
      html += '<b>' + esc(p.name || p.huc12) + '</b><br>';
      html += 'Forests to Faucets importance for surface drinking water: <b>' + esc(p.imp_r) + '</b> / 100<br>';
      html += '<span style="color:#666">HUC12 ' + esc(p.huc12) + '</span>';
    } else {
      html += '<b>' + esc(p.name || p.pwsid) + '</b><br>';
      html += esc(p.source || 'Source not reported');
      if (p.county) html += '<br>' + esc(p.county) + ' County';
      if (p.population) html += '<br>Population served: ' + (+p.population).toLocaleString();
    }
    html += '<div style="margin-top:8px;font-size:11px;color:#666">' + NOTE + '</div></div>';
    return html;
  }

  function addGeo(map, group, fc, kind) {
    var L = root.L;
    L.geoJSON(fc, {
      style: function (feat) {
        return { color: color(feat, kind), weight: 0.7, fillColor: color(feat, kind), fillOpacity: kind === 'f2f' ? 0.35 : 0.28 };
      },
      onEachFeature: function (feat, lyr) {
        lyr.bindPopup(function () { return popup(feat, kind); }, { maxWidth: 320 });
      }
    }).addTo(group);
  }

  function legendHtml(state) {
    var html = '<div class="drinking-water-legend" style="background:#fff;padding:8px 10px;border-radius:4px;box-shadow:0 1px 4px rgba(0,0,0,.25);font-size:12px;line-height:1.45;max-width:220px">';
    html += '<b>Drinking-water sources</b><br>';
    html += '<span style="display:inline-block;width:10px;height:10px;background:#2171b5;margin-right:6px"></span>Surface water<br>';
    html += '<span style="display:inline-block;width:10px;height:10px;background:#238b45;margin-right:6px"></span>Groundwater<br>';
    html += '<span style="display:inline-block;width:10px;height:10px;background:#969696;margin-right:6px"></span>Source not reported<br>';
    if (String(state || 'CA').toUpperCase() === 'CA') {
      html += '<span style="display:inline-block;width:10px;height:10px;background:#08519c;margin-right:6px"></span>Higher surface-water importance<br>';
      html += '<span style="display:inline-block;width:10px;height:10px;background:#c6dbef;margin-right:6px"></span>Lower surface-water importance<br>';
    }
    html += '<span style="color:#666">Service areas, not intake locations.</span></div>';
    return html;
  }

  function showLegend(map, state) {
    if (!map || !root.L || !root.L.control) return;
    hideLegend(map);
    var narrow = map.getSize && map.getSize().x < 520;
    var control = root.L.control({ position: narrow ? 'topleft' : 'bottomright' });
    control.onAdd = function () { return root.L.DomUtil.create('div'); };
    control.addTo(map);
    var box = control.getContainer();
    if (box) {
      box.innerHTML = legendHtml(state);
      var legend = box.querySelector('.drinking-water-legend');
      if (legend) {
        legend.style.marginTop = narrow ? '78px' : '0';
        legend.style.marginBottom = narrow ? '0' : '88px';
      }
    }
    map._drinkingWaterLegend = control;
  }

  function hideLegend(map) {
    if (map && map._drinkingWaterLegend) {
      map.removeControl(map._drinkingWaterLegend);
      map._drinkingWaterLegend = null;
    }
  }

  function fill(group, map, state) {
    if (!group || !root.L) return Promise.resolve(group);
    group.clearLayers();
    var code = String(state || 'CA').toUpperCase();
    showLegend(map, code);
    if (map && !map._drinkingWaterLegendHook) {
      map._drinkingWaterLegendHook = true;
      map.on('overlayremove', function (e) {
        if (e.layer === group) hideLegend(map);
      });
    }
    var jobs = [load(dataUrl(code, 'areas')).then(function (fc) { addGeo(map, group, fc, 'areas'); }).catch(function () {})];
    if (code === 'CA') {
      jobs.push(load(dataUrl('CA', 'f2f')).then(function (fc) { addGeo(map, group, fc, 'f2f'); }).catch(function () {}));
    }
    return Promise.all(jobs).then(function () { return group; });
  }

  function californiaBounds() {
    return [[32.5, -124.5], [42.1, -114.1]];
  }

  function register(map, reg) {
    if (!map || !reg) return null;
    var group = reg('Drinking-water sources — service areas, not intakes', function (g) {
      fill(g, map, 'CA');
    }, false);
    group._keep = true;
    var layer = '';
    try { layer = String(new URLSearchParams(root.location.search).get('layer') || '').toLowerCase(); } catch (e) {}
    if (layer === 'drinking-water') {
      setTimeout(function () {
        try {
          map.addLayer(group);
          fill(group, map, 'CA').then(function () {
            map.invalidateSize();
            map.fitBounds(californiaBounds(), { padding: [28, 28], maxZoom: 7, animate: false });
          });
        } catch (e) {}
      }, 400);
    }
    return group;
  }

  root.DrinkingWaterSources = {
    register: register,
    NOTE: NOTE,
    dataUrl: dataUrl,
    load: load,
    fill: fill,
    popup: popup,
    legendHtml: legendHtml,
    hideLegend: hideLegend,
    californiaBounds: californiaBounds
  };
})(typeof window !== 'undefined' ? window : this);
