/* USGS watershed boundaries and pesticide-use totals.
   California pounds come from precomputed CDPR PUR files, not from the live
   applications table. County-level-only records are left out. */
(function (root) {
  var LAYER_LABEL = 'Watersheds — pesticide use by drainage';
  var cache = {};
  var state = { map: null, group: null, scale: 'huc8', selected: null, control: null };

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
      region: String(q.region || '').replace(/\D/g, ''),
      tab: String(q.tab || '').toLowerCase()
    };
  }

  function deepLink(huc, scale) {
    var params = ['tab=map', 'layer=watersheds'];
    if (scale) params.push('scale=' + encodeURIComponent(scale));
    if (huc) params.push('huc=' + encodeURIComponent(huc));
    return '/?' + params.join('&');
  }

  function rankingLink(region) {
    var params = ['tab=data', 'view=watersheds'];
    if (region) params.push('region=' + encodeURIComponent(region));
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

  function displayName(props, scale) {
    var huc = (props && (props.huc || props.huc12 || props.huc10 || props.huc8 || props.huc4 || props.huc2)) || '';
    var name = String((props && props.name) || '').trim();
    if (name && !/^\d+$/.test(name)) return name;
    var parent = (props && (props.parent_name || props.parent)) || '';
    if (parent && !/^\d+$/.test(String(parent))) return 'Unnamed watershed in ' + parent;
    return 'Unnamed watershed ' + huc;
  }

  function popupHtml(props, scale) {
    var huc = props.huc || props.huc12 || props.huc10 || props.huc8 || props.huc4 || props.huc2 || '';
    var html = '<div style="font-size:13px;line-height:1.45">';
    html += '<b>' + esc(displayName(props, scale)) + '</b><br>';
    html += '<span style="color:#666">' + esc(scale.toUpperCase()) + ' ' + esc(huc) + '</span><br>';
    if (props.years) html += '<span style="color:#666">Years covered: ' + esc(props.years) + '</span><br>';
    html += '<br><b>' + fmt(props.lbs) + ' lb</b> pesticide active ingredient<br>';
    html += '<b>' + fmt(props.herb_lbs) + ' lb</b> herbicide<br>';
    html += fmt(props.applications) + ' placed applications';
    if (+props.held_out_lbs > 0) {
      html += '<div style="margin-top:8px;font-size:12px">Held-out extreme timberland records: ' + fmt(props.held_out_lbs) + ' lb. Those pounds are not included in the totals above. <a href="data/timberland/flagged_records.json">Flagged records</a></div>';
    }
    html += '<div style="margin-top:8px"><a href="' + deepLink(huc, scale) + '">Share this watershed</a></div>';
    html += '<div style="margin-top:6px;font-size:11px;color:#666">County-level-only records are left out.</div>';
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
    var chosen = null;
    var layer = L.geoJSON(fc, {
      style: function (feat) {
        var p = feat.properties || {};
        var huc = p.huc || '';
        var on = selected && huc === selected;
        return {
          color: on ? '#111111' : '#4d6b52',
          weight: on ? 4 : 0.8,
          fillColor: colorFor(+p.lbs || 0, peak),
          fillOpacity: p.lbs ? 0.3 : 0.12
        };
      },
      onEachFeature: function (feat, lyr) {
        var p = feat.properties || {};
        var narrow = map && map.getSize && map.getSize().x < 520;
        lyr.bindPopup(function () { return popupHtml(p, scale); }, { maxWidth: narrow ? 230 : 280, autoPan: !narrow, autoPanPaddingTopLeft: [12, 72], autoPanPaddingBottomRight: [12, 130] });
        lyr.on('click', function () {
          state.selected = p.huc;
          if (root.history && root.history.replaceState) {
            root.history.replaceState(null, '', deepLink(p.huc, scale));
          }
          fill(group, map, { scale: scale, huc: p.huc });
        });
        if (selected && p.huc === selected) chosen = lyr;
      }
    });
    layer.addTo(group);
    if (chosen) {
      if (chosen.bringToFront) chosen.bringToFront();
      if (chosen.setStyle) chosen.setStyle({ color: '#111111', weight: 4 });
      if (chosen.getBounds) map.fitBounds(chosen.getBounds(), { padding: [24, 24], maxZoom: 11, animate: false });
      chosen.openPopup();
      if (map.getSize && map.getSize().x < 520 && chosen.getPopup && map.panBy) {
        var popupEl = chosen.getPopup() && chosen.getPopup().getElement();
        var mapBox = map.getContainer && map.getContainer().getBoundingClientRect();
        if (popupEl && mapBox) {
          var popupBox = popupEl.getBoundingClientRect();
          var shift = (mapBox.top + 230) - popupBox.top;
          if (shift > 0) map.panBy([0, -shift], { animate: false });
        }
      }
    }
    return layer;
  }

  function ensureScaleControl(map, group) {
    if (!map || !root.L || !root.L.control || state.control) return;
    var control = root.L.control({ position: 'bottomleft' });
    control.onAdd = function () {
      var div = root.L.DomUtil.create('div', 'watershed-scale-control');
      div.style.cssText = 'background:#fff;padding:4px 6px;border-radius:4px;box-shadow:0 1px 4px rgba(0,0,0,.25);font-size:12px;margin:0 0 118px 0';
      div.innerHTML = '';
      ['huc4', 'huc8', 'huc10', 'huc12'].forEach(function (scale) {
        var btn = root.document.createElement('button');
        btn.type = 'button';
        btn.textContent = scale.toUpperCase();
        btn.setAttribute('data-scale', scale);
        btn.style.cssText = 'margin:2px;padding:2px 6px';
        btn.onclick = function () {
          var selected = state.selected || '';
          if (selected && scale === 'huc8') selected = selected.slice(0, 8);
          if (selected && scale === 'huc4') selected = selected.slice(0, 4);
          if (selected && scale === 'huc10') selected = selected.slice(0, 10);
          if (root.history && root.history.replaceState) {
            root.history.replaceState(null, '', deepLink(selected, scale));
          }
          fill(group, map, { scale: scale, huc: selected });
        };
        div.appendChild(btn);
      });
      var key = root.document.createElement('div');
      key.className = 'watershed-color-key';
      key.style.cssText = 'max-width:230px;margin:4px 2px;line-height:1.35';
      key.innerHTML = '<details><summary style="cursor:pointer"><b>What the watershed shading means</b></summary>' +
        'Total pounds of all pesticide active ingredients, on a logarithmic scale.' +
        '<div style="height:12px;margin-top:4px;background:linear-gradient(to right,rgb(255,230,140),rgb(185,50,30))"></div>' +
        '<div style="display:flex;justify-content:space-between"><span>Fewer pounds</span><span>More pounds</span></div></details>';
      key.querySelector('details').open = !map || map.getSize().x >= 520;
      div.appendChild(key);
      root.L.DomEvent.disableClickPropagation(div);
      return div;
    };
    state.control = control;
    control.addTo(map);
    map.on('overlayremove', function (e) {
      if (e.layer === group && state.control) {
        map.removeControl(state.control);
        state.control = null;
      }
    });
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
    if (map && map.hasLayer(group)) ensureScaleControl(map, group);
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
      html += '<tr><td>' + row.rank + '</td><td><a href="' + esc(row.deep_link || deepLink(row.huc, scale)) + '">' + esc(displayName(row, scale)) + '</a><br><span style="color:#666">' + esc(row.huc) + '</span></td><td>' + esc(row.main_county || '') + '</td><td>' + fmt(row.pounds != null ? row.pounds : row.lbs) + '</td><td>' + fmt(row.applications) + '</td><td style="text-align:left">' + chemText(row.top_chemicals) + '</td></tr>';
    });
    return html + '</tbody></table>';
  }

  function regionBlock(rankings, region) {
    var regions = rankings.regions || [];
    var chosen = null;
    regions.forEach(function (row) { if (String(row.huc4) === String(region)) chosen = row; });
    var html = '<label>Region <select id="watershedRegion"><option value="">California statewide</option>';
    regions.forEach(function (row) {
      html += '<option value="' + esc(row.huc4) + '"' + (String(row.huc4) === String(region || '') ? ' selected' : '') + '>' + esc(row.name) + ' (' + esc(row.huc4) + ')</option>';
    });
    html += '</select></label>';
    if (!chosen) return html;
    html += '<p style="font-size:13px"><a href="' + esc(chosen.deep_link || rankingLink(chosen.huc4)) + '">Link to this region</a></p>';
    html += '<h3>Top HUC8 watersheds in ' + esc(chosen.name) + '</h3><div style="overflow-x:auto">' + rankTable(chosen.top_huc8_herbicides, 'huc8') + '</div>';
    html += '<h3>Top HUC10 watersheds in ' + esc(chosen.name) + '</h3><div style="overflow-x:auto">' + rankTable(chosen.top_huc10_herbicides, 'huc10') + '</div>';
    return html;
  }

  function rankingHtml(rankings, region) {
    var html = '<div class="card" id="watershedRankCard"><h2>Most-sprayed California watersheds</h2>';
    html += '<p class="sub">Herbicide and pesticide rankings for ' + esc(rankings.year || '') + ', from CDPR Pesticide Use Reports placed by survey section. County-level-only records are left out.</p>';
    if (rankings.year_note) html += '<p class="note">' + esc(rankings.year_note) + '</p>';
    if (rankings.herbicide_classification) {
      html += '<p class="note">' + esc(rankings.why_two_rankings || '') + ' Herbicide class: ' + esc(rankings.herbicide_classification.source || '') + '.</p>';
    }
    html += '<p style="font-size:13px"><a href="' + esc(rankings.ranking_deep_link || '/?tab=data&amp;view=watersheds') + '">Link to this ranking</a> · <a href="data/watersheds/rankings.json">Machine-readable rankings</a> · <a href="/?tab=map&amp;layer=watersheds&amp;scale=huc8">Open the watershed map</a> · <a href="data/timberland/flagged_records.json">Held-out records</a></p>';
    html += '<div id="watershedRegionWrap" style="margin:8px 0">' + regionBlock(rankings, region) + '</div>';
    if (!region) {
      html += '<h3>Herbicides only, HUC8</h3><div style="overflow-x:auto">' + rankTable(rankings.california_huc8_top10_herbicides, 'huc8') + '</div>';
      html += '<h3>All pesticides, HUC8</h3><div style="overflow-x:auto">' + rankTable(rankings.california_huc8_top10_all_pesticides, 'huc8') + '</div>';
      html += '<h3>Herbicide regions, HUC4</h3><div style="overflow-x:auto"><table><thead><tr><th>#</th><th>Region</th><th>Main county</th><th>Herbicide pounds</th></tr></thead><tbody>';
      (rankings.california_huc4_herbicides || []).forEach(function (row) {
        html += '<tr><td>' + row.rank + '</td><td><a href="' + esc(row.deep_link || rankingLink(row.huc)) + '">' + esc(row.name) + '</a><br><span style="color:#666">' + esc(row.huc) + '</span></td><td>' + esc(row.main_county || '') + '</td><td>' + fmt(row.pounds) + '</td></tr>';
      });
      html += '</tbody></table></div>';
      if (rankings.california_huc8_2024_herbicides) {
        html += '<h3>2024 herbicides, HUC8, for comparison</h3><div style="overflow-x:auto">' + rankTable(rankings.california_huc8_2024_herbicides, 'huc8') + '</div>';
      }
    }
    if (rankings.oregon_huc8 && rankings.oregon_huc8.length) {
      html += '<h3>Oregon, counts and acres</h3><p class="note">' + esc(rankings.oregon_note || '') + '</p><div style="overflow-x:auto"><table><thead><tr><th>#</th><th>Watershed</th><th>Applications</th><th>Acres</th></tr></thead><tbody>';
      rankings.oregon_huc8.forEach(function (row) {
        html += '<tr><td>' + row.rank + '</td><td>' + esc(row.name) + '<br><span style="color:#666">' + esc(row.huc) + '</span></td><td>' + fmt(row.applications) + '</td><td>' + fmt(row.acres) + '</td></tr>';
      });
      html += '</tbody></table></div>';
    }
    html += '<p class="note"><b>Only California has comparable pound data on this site.</b> These rankings are not a national census.</p></div>';
    return html;
  }

  function mountData(wrap) {
    if (!wrap || wrap.querySelector('#watershedRankCard')) return Promise.resolve();
    return load('data/watersheds/rankings.json').then(function (rankings) {
      var q = parseQuery(root.location && root.location.search);
      wrap.insertAdjacentHTML('beforeend', rankingHtml(rankings, q.region));
      var select = wrap.querySelector('#watershedRegion');
      if (select) {
        select.onchange = function () {
          var region = select.value;
          if (root.history && root.history.replaceState) root.history.replaceState(null, '', rankingLink(region));
          var card = wrap.querySelector('#watershedRankCard');
          if (card) card.outerHTML = rankingHtml(rankings, region);
          var again = wrap.querySelector('#watershedRegion');
          if (again) again.onchange = select.onchange;
        };
      }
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
    rankingLink: rankingLink,
    popupHtml: popupHtml,
    displayName: displayName,
    dataUrl: dataUrl,
    fill: fill,
    mountData: mountData,
    register: register,
    rankingHtml: rankingHtml
  };
})(typeof window !== 'undefined' ? window : this);
