/* USGS watershed boundaries and pesticide-use totals.
   California pounds come from precomputed CDPR PUR files, not from the live
   applications table. County-level-only records are left out. */
(function (root) {
  var LAYER_LABEL = 'Watersheds — pesticide use by drainage';
  var cache = {};
  var state = { map: null, group: null, scale: 'huc8', selected: null };

  function esc(value) {
    return String(value == null ? '' : value)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }

  function fmt(n) {
    var x = +n;
    if (!isFinite(x)) return '0';
    return x.toLocaleString('en-US', { maximumFractionDigits: x >= 100 ? 0 : 1 });
  }

  function dataUrl(scale) {
    if (scale === 'huc2') return 'data/watersheds/huc2.geojson';
    if (scale === 'huc4') return 'data/watersheds/huc4.geojson';
    if (scale === 'huc10') return 'data/watersheds/huc10_ca.geojson';
    if (scale === 'huc12') return 'data/watersheds/huc12_ca.geojson';
    return 'data/watersheds/huc8.geojson';
  }

  function load(url) {
    if (cache[url]) return Promise.resolve(cache[url]);
    return fetch(url, { cache: 'force-cache' }).then(function (r) {
      if (!r.ok) throw new Error(url);
      return r.json();
    }).then(function (j) { cache[url] = j; return j; });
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
    var huc = String(q.huc || '').replace(/\D/g, '');
    var scale = String(q.scale || '').toLowerCase();
    if (!{ huc2: 1, huc4: 1, huc8: 1, huc10: 1, huc12: 1 }[scale]) {
      if (huc.length === 2) scale = 'huc2';
      else if (huc.length === 4) scale = 'huc4';
      else if (huc.length === 8) scale = 'huc8';
      else if (huc.length === 10) scale = 'huc10';
      else if (huc.length === 12) scale = 'huc12';
      else scale = 'huc8';
    }
    return {
      layer: String(q.layer || '').toLowerCase() === 'watersheds',
      huc: huc,
      scale: scale,
      tab: String(q.tab || '').toLowerCase()
    };
  }

  function deepLink(huc, scale) {
    var params = ['tab=map', 'layer=watersheds'];
    if (scale) params.push('scale=' + encodeURIComponent(scale));
    if (huc) params.push('huc=' + encodeURIComponent(huc));
    return '/?' + params.join('&');
  }

  function colorFor(lbs, maxLbs) {
    if (!lbs) return '#d9e2d4';
    var t = Math.max(0, Math.min(1, Math.log(lbs + 1) / Math.log((maxLbs || 1) + 1)));
    var r = Math.round(255 - t * 70);
    var g = Math.round(230 - t * 180);
    var b = Math.round(140 - t * 110);
    return 'rgb(' + r + ',' + g + ',' + b + ')';
  }

  function popupHtml(props, scale) {
    var huc = props.huc || props.huc12 || props.huc10 || props.huc8 || props.huc4 || props.huc2 || '';
    var html = '<div style="font-size:13px;line-height:1.45">';
    html += '<b>' + esc(props.name || huc) + '</b><br>';
    html += '<span style="color:#666">' + esc(scale.toUpperCase()) + ' ' + esc(huc) + '</span><br><br>';
    html += '<b>' + fmt(props.lbs) + ' lb</b> pesticide active ingredient<br>';
    html += fmt(props.applications) + ' placed applications';
    html += '<div style="margin-top:8px"><a href="' + deepLink(huc, scale) + '">Share this watershed</a></div>';
    html += '<div style="margin-top:8px;font-size:11px;color:#666">California totals use official CDPR PUR archives placed at section centroids. County-level-only records are not included. Coverage differs by state, so rankings reflect what has been reported and collected.</div>';
    html += '</div>';
    return html;
  }

  function maxLbs(fc) {
    var m = 0;
    (fc.features || []).forEach(function (f) {
      var lbs = +(f.properties && f.properties.lbs) || 0;
      if (lbs > m) m = lbs;
    });
    return m;
  }

  function draw(group, map, fc, scale, selected) {
    var L = root.L;
    group.clearLayers();
    var peak = maxLbs(fc);
    var layer = L.geoJSON(fc, {
      style: function (feat) {
        var p = feat.properties || {};
        var huc = p.huc || '';
        var on = selected && huc === selected;
        return {
          color: on ? '#1d3f27' : '#4d6b52',
          weight: on ? 2.4 : 0.8,
          fillColor: colorFor(+p.lbs || 0, peak),
          fillOpacity: p.lbs ? 0.55 : 0.12
        };
      },
      onEachFeature: function (feat, lyr) {
        var p = feat.properties || {};
        lyr.bindPopup(function () { return popupHtml(p, scale); }, { maxWidth: 320 });
        lyr.on('click', function () {
          state.selected = p.huc;
          if (root.history && root.history.replaceState) {
            root.history.replaceState(null, '', deepLink(p.huc, scale));
          }
        });
      }
    });
    layer.addTo(group);
    if (selected) {
      layer.eachLayer(function (lyr) {
        var p = lyr.feature && lyr.feature.properties;
        if (p && p.huc === selected && lyr.getBounds) {
          map.fitBounds(lyr.getBounds(), { padding: [24, 24], maxZoom: 11 });
          lyr.openPopup();
        }
      });
    }
    return layer;
  }

  function fill(group, map, opts) {
    opts = opts || {};
    var query = parseQuery(root.location && root.location.search);
    var scale = opts.scale || query.scale || 'huc8';
    var selected = opts.huc || query.huc || '';
    state.map = map;
    state.group = group;
    state.scale = scale;
    state.selected = selected;
    return load(dataUrl(scale)).then(function (fc) {
      if (map && !map.hasLayer(group)) return group;
      draw(group, map, fc, scale, selected);
      return group;
    }).catch(function () { return group; });
  }

  function chemText(list) {
    return (list || []).map(function (c) { return esc(c.chemical) + ' (' + fmt(c.lbs) + ' lb)'; }).join(', ');
  }

  function rankTable(rows, scale) {
    var html = '<table><thead><tr><th>#</th><th>Watershed</th><th>Main county</th><th>Pounds</th><th>Applications</th><th>Top chemicals</th></tr></thead><tbody>';
    (rows || []).forEach(function (row) {
      html += '<tr><td>' + row.rank + '</td><td><a href="' + esc(row.deep_link || deepLink(row.huc, scale)) + '">' + esc(row.name) + '</a><br><span style="color:#666">' + esc(row.huc) + '</span></td><td>' + esc(row.main_county || '') + '</td><td>' + fmt(row.pounds != null ? row.pounds : row.lbs) + '</td><td>' + fmt(row.applications) + '</td><td style="text-align:left">' + chemText(row.top_chemicals) + '</td></tr>';
    });
    return html + '</tbody></table>';
  }

  function rankingHtml(rankings) {
    var html = '<div class="card" id="watershedRankCard"><h2>Most-sprayed California watersheds</h2>';
    html += '<p class="sub">HUC8 subbasins for ' + esc(rankings.year || '') + ', from official CDPR Pesticide Use Reports placed by survey section. County-level-only records are left out.</p>';
    if (rankings.herbicide_classification) {
      html += '<p class="note">' + esc(rankings.why_two_rankings || '') + ' Herbicide class: ' + esc(rankings.herbicide_classification.source || '') + '.</p>';
    }
    html += '<p style="font-size:13px"><a href="' + esc(rankings.ranking_deep_link || '/?tab=data&amp;view=watersheds') + '">Link to this ranking</a> · <a href="data/watersheds/rankings.json">Machine-readable rankings</a> · <a href="/?tab=map&amp;layer=watersheds&amp;scale=huc8">Open the watershed map</a></p>';
    html += '<h3>Herbicides only</h3><div style="overflow-x:auto">' + rankTable(rankings.california_huc8_top10_herbicides, 'huc8') + '</div>';
    html += '<h3>All pesticides</h3><div style="overflow-x:auto">' + rankTable(rankings.california_huc8_top10_all_pesticides, 'huc8') + '</div>';
    html += '<p class="note"><b>Coverage differs a lot between states.</b> These California rankings are not a national census.</p></div>';
    return html;
  }

  function mountData(wrap) {
    if (!wrap || wrap.querySelector('#watershedRankCard')) return Promise.resolve();
    return load('data/watersheds/rankings.json').then(function (rankings) {
      wrap.insertAdjacentHTML('beforeend', rankingHtml(rankings));
      var q = parseQuery(root.location && root.location.search);
      if (String((root.location && root.location.search) || '').indexOf('view=watersheds') >= 0) {
        var card = wrap.querySelector('#watershedRankCard');
        if (card) card.scrollIntoView({ block: 'start' });
      }
      return q;
    }).catch(function () {});
  }

  function register(map, overlays, reg) {
    if (!map || !reg) return null;
    var group = reg(LAYER_LABEL, function (g) { fill(g, map); }, false);
    group._keep = true;
    var query = parseQuery(root.location && root.location.search);
    if (query.layer) {
      setTimeout(function () {
        try { map.addLayer(group); fill(group, map, query); } catch (e) {}
      }, 400);
    }
    return group;
  }

  root.Watersheds = {
    LAYER_LABEL: LAYER_LABEL,
    parseQuery: parseQuery,
    deepLink: deepLink,
    popupHtml: popupHtml,
    dataUrl: dataUrl,
    fill: fill,
    mountData: mountData,
    register: register,
    rankingHtml: rankingHtml
  };
})(typeof window !== 'undefined' ? window : this);
