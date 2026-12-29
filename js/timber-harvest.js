/* CAL FIRE timber harvest plan boundaries.
   Plan areas only. These are not confirmed pesticide applications and are
   not added to map totals. Private timber-owner names are grouped.
   County files load as the map moves. Use details load when a plan opens. */
(function (root) {
  var INDEX_URL = 'data/timber_harvest/index.json';
  var LAYER_LABEL = 'Timber harvest plans — CAL FIRE boundaries';
  var indexCache = null;
  var countyCache = {};
  var useCache = {};
  var drawn = '';
  var fillSeq = 0;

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

  function pounds(n) {
    var x = +n;
    if (!isFinite(x)) return '0';
    return x.toLocaleString('en-US', { maximumFractionDigits: 1 });
  }

  function useHtml(use) {
    if (!use) return '<div style="margin-top:8px">Loading overlapping timberland use…</div>';
    if (use.failed) return '<div style="margin-top:8px">Overlapping timberland use could not be loaded.</div>';
    var html = '<div style="margin-top:8px"><b>Timberland use in overlapping sections</b><br>';
    html += esc(use.sections || 0) + ' survey sections overlap this plan.<br>';
    html += esc(use.window || 'Use reported from 2020 through 2025.') + '<br>';
    if (!use.records) {
      html += 'No timberland use records were found in those sections for this window.';
      html += '</div>';
      return html;
    }
    html += esc(use.records) + ' records, ' + pounds(use.pounds) + ' lb active ingredient.<br>';
    if (use.operators && use.operators.length) {
      html += 'Operators:<br>';
      use.operators.forEach(function (row) {
        html += esc(row.name) + (row.matches_owner ? ' (matches the plan owner)' : '') + ': ' + esc(row.records) + ' records, ' + pounds(row.pounds) + ' lb<br>';
      });
    }
    if (use.top_products && use.top_products.length) {
      html += 'Top products: ' + use.top_products.map(function (row) {
        return esc(row.product) + ' (' + pounds(row.pounds) + ' lb)';
      }).join('; ') + '.<br>';
    }
    html += '<details style="margin-top:6px"><summary>Show product and date list</summary>';
    html += '<div style="max-height:180px;overflow:auto;margin-top:4px">';
    html += '<table style="width:100%;border-collapse:collapse;font-size:12px"><thead><tr><th align="left">Date</th><th align="left">Product</th><th align="right">lb</th><th align="left">Operator</th></tr></thead><tbody>';
    (use.rows || []).forEach(function (row) {
      html += '<tr><td>' + esc(row.date) + '</td><td>' + esc(row.product) + '</td><td align="right">' + pounds(row.pounds) + '</td><td>' + esc(row.operator || 'Operator not identified') + '</td></tr>';
    });
    html += '</tbody></table></div></details>';
    html += '</div>';
    return html;
  }

  function popupHtml(props, use) {
    var p = props || {};
    var html = '<div style="font-size:13px;line-height:1.45">';
    html += '<b>' + esc(p.plan || 'Timber harvest plan') + '</b><br>';
    html += 'Units: ' + esc(p.units || 'Not reported') + '<br>';
    html += 'Timber owner: ' + esc(p.timber_owner || 'Unknown') + '<br>';
    html += 'Status: ' + esc(p.status || 'Not reported') + '<br>';
    html += 'Approved: ' + esc(p.approved || 'Not reported') + '<br>';
    html += 'Acres: ' + esc(p.acres == null ? '' : p.acres) + '<br>';
    html += '<div style="margin-top:6px;font-size:11px;color:#666">Use reports carry no plan number and are located only to about a square mile. This is overlap with the plan boundary, not proof that an application happened inside the unit. The same record can appear under several nearby plans.</div>';
    html += useHtml(use);
    html += '<div style="margin-top:8px"><a href="' + deepLink(p.plan) + '">Share this plan</a></div>';
    html += '<div style="margin-top:8px;font-size:11px;color:#666">CAL FIRE timber harvest plan boundary. This is a plan area, not a confirmed pesticide application.</div>';
    html += '</div>';
    return html;
  }

  function loadIndex() {
    if (indexCache) return Promise.resolve(indexCache);
    return fetch(INDEX_URL).then(function (r) {
      if (!r.ok) throw new Error(INDEX_URL);
      return r.json();
    }).then(function (j) { indexCache = j; return j; });
  }

  function loadCounty(county) {
    if (countyCache[county]) return Promise.resolve(countyCache[county]);
    return fetch('data/timber_harvest/plans/' + encodeURIComponent(county) + '.geojson').then(function (r) {
      if (!r.ok) throw new Error(county);
      return r.json();
    }).then(function (j) { countyCache[county] = j; return j; });
  }

  function loadUse(county, plan) {
    var key = county + ':' + plan;
    if (useCache[key]) return Promise.resolve(useCache[key]);
    var pending = useCache[county + ':file'];
    if (!pending) {
      pending = fetch('data/timber_harvest/use/' + encodeURIComponent(county) + '.json').then(function (r) {
        if (!r.ok) throw new Error(county);
        return r.json();
      });
      useCache[county + ':file'] = pending;
    }
    return pending.then(function (all) {
      var use = all[plan] || { failed: true };
      useCache[key] = use;
      return use;
    });
  }

  function countiesInView(index, map) {
    var bounds = map.getBounds();
    var wanted = {};
    Object.keys(index.index || {}).forEach(function (plan) {
      var item = index.index[plan];
      var b = item.bbox;
      if (b[2] < bounds.getWest() || b[0] > bounds.getEast() || b[3] < bounds.getSouth() || b[1] > bounds.getNorth()) return;
      wanted[item.county] = true;
    });
    return Object.keys(wanted);
  }

  function popupOptions(map) {
    var narrow = map && map.getSize && map.getSize().x < 520;
    return {
      maxWidth: narrow ? 280 : 340,
      maxHeight: narrow ? 340 : 380,
      autoPan: true,
      autoPanPaddingTopLeft: [12, narrow ? 120 : 96],
      autoPanPaddingBottomRight: [12, narrow ? 96 : 48]
    };
  }

  function drawCounty(group, map, county, fc, want) {
    var L = root.L;
    var chosen = null;
    L.geoJSON(fc, {
      style: function (feat) {
        var on = want && normalizePlan(feat.properties && feat.properties.plan) === want;
        return { color: on ? '#111111' : '#6b4f2a', weight: on ? 3 : 0.7, fillColor: '#c4a46a', fillOpacity: on ? 0.45 : 0.22 };
      },
      onEachFeature: function (feat, lyr) {
        var p = feat.properties || {};
        lyr.bindPopup(function () { return popupHtml(p, null); }, popupOptions(map));
        lyr.on('popupopen', function (ev) {
          loadUse(county, p.plan).then(function (use) {
            ev.popup.setContent(popupHtml(p, use));
          }).catch(function () {
            ev.popup.setContent(popupHtml(p, { failed: true }));
          });
        });
        if (want && normalizePlan(p.plan) === want) chosen = lyr;
      }
    }).addTo(group);
    return chosen;
  }

  var framedPlan = '';
  var loadedCounties = {};

  function setZoomHint(map, on) {
    var id = 'thpZoomHint';
    var el = document.getElementById(id);
    if (!on) {
      if (el) el.style.display = 'none';
      return;
    }
    if (!el) {
      el = document.createElement('div');
      el.id = id;
      el.textContent = 'Zoom in to see timber harvest plans';
      el.style.cssText = 'position:absolute;left:50%;bottom:78px;transform:translateX(-50%);z-index:650;background:#fff;border:1px solid #6b4f2a;border-radius:4px;padding:4px 8px;font:12px Arial,sans-serif;color:#333;pointer-events:none';
      map.getContainer().appendChild(el);
    }
    el.style.display = 'block';
  }

  function fill(group, map, plan, fit) {
    if (!group || !map) return Promise.resolve(group);
    var want = normalizePlan(plan || '');
    return loadIndex().then(function (index) {
      if (map && !map.hasLayer(group)) return group;
      var zoomedOut = map.getZoom() < 8 && !(fit && want);
      setZoomHint(map, map.hasLayer(group) && map.getZoom() < 8);
      var counties;
      if (fit && want && index.index[want]) counties = [index.index[want].county];
      else if (zoomedOut) counties = [];
      else counties = countiesInView(index, map);
      counties.sort();
      if (zoomedOut) {
        group.clearLayers();
        loadedCounties = {};
        drawn = '';
        return group;
      }
      var missing = counties.filter(function (county) { return !loadedCounties[county]; });
      if (!missing.length && (!fit || framedPlan === want)) return group;
      var seq = ++fillSeq;
      var chosen = null;
      return Promise.all(missing.map(function (county) {
        return loadCounty(county).then(function (fc) {
          if (seq !== fillSeq || !map.hasLayer(group)) return;
          loadedCounties[county] = true;
          var hit = drawCounty(group, map, county, fc, fit ? want : '');
          if (hit) chosen = hit;
        });
      })).then(function () {
        if (seq !== fillSeq) return group;
        if (fit && chosen && chosen.getBounds && framedPlan !== want) {
          framedPlan = want;
          map.fitBounds(chosen.getBounds(), { padding: [28, 28], maxZoom: 13, animate: false });
          chosen.openPopup();
        }
        return group;
      });
    }).catch(function () { return group; });
  }

  function register(map, overlays, reg) {
    if (!map || !reg) return null;
    var group = reg(LAYER_LABEL, function (g) { fill(g, map); }, false);
    group._keep = true;
    var query = parseQuery(root.location && root.location.search);
    var timer = null;
    map.on('moveend', function () {
      if (!map.hasLayer(group)) return;
      clearTimeout(timer);
      timer = setTimeout(function () { fill(group, map); }, 200);
    });
    map.on('overlayremove', function (ev) {
      if (ev.layer === group) setZoomHint(map, false);
    });
    if (query.layer) {
      setTimeout(function () {
        try { map.addLayer(group); fill(group, map, query.plan, true); } catch (e) {}
      }, 400);
    }
    return group;
  }

  root.TimberHarvest = {
    LAYER_LABEL: LAYER_LABEL,
    parseQuery: parseQuery,
    deepLink: deepLink,
    popupHtml: popupHtml,
    loadIndex: loadIndex,
    fill: fill,
    register: register
  };
})(typeof window !== 'undefined' ? window : this);
