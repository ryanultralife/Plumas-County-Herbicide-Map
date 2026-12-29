/* Water pesticide test results. These are monitoring results, not spraying,
   and they are never added to map totals. DOM ring markers, never a second
   canvas, matching the Plumas water-test layers. Nearby sites group at low
   zoom so thousands of results stay usable. A missing file leaves the layer empty.
   Data: data/water_tests/<state>.geojson, one file per state in states.json */
(function (root) {
  var LAYER_LABEL = '&#9678; Water test results &mdash; pesticide samples, not spraying';
  var MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  var caches = {};
  var MAX_LISTED = 150;
  var MAX_NAMES = 40;
  var MAX_GROUP = 60;

  function esc(value) {
    return String(value == null ? '' : value)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }

  function present(value) {
    return !(value == null || value === '');
  }

  function dayText(iso) {
    var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(iso || ''));
    return m && MONTHS[+m[2] - 1] ? MONTHS[+m[2] - 1] + ' ' + (+m[3]) + ', ' + m[1] : (iso ? String(iso) : '');
  }

  function dataUrl(state) {
    var code = String(state || 'CA').toLowerCase();
    return (code === 'ca' ? 'data/water_tests/ca.geojson' : '/data/water_tests/' + code + '.geojson');
  }

  function resultLine(row) {
    var date = dayText(row[0]);
    var analyte = esc(row[1] || 'Analyte');
    var status = row[2];
    var value = row[3];
    var unit = row[4] ? ' ' + esc(row[4]) : '';
    var media = row[5] ? ' <span style="color:#666">(' + esc(mediaLabel(row[5])) + ')</span>' : '';
    var shown;
    if (status === 'non_detect') shown = '<b>not detected</b>';
    else if (status === 'estimated_detect') shown = '<b>detected below the reporting limit</b>' + (present(value) ? ' ' + esc(value) + unit : ', no amount given');
    else if (status === 'estimated') shown = '<b>detected, estimated value</b>' + (present(value) ? ' ' + esc(value) + unit : '');
    else if (status === 'reported_zero') shown = '<b>reported as 0</b>' + unit;
    else if (status === 'detect') {
      var num = parseFloat(value);
      if (isFinite(num) && num < 0) shown = '<b>reported</b> ' + esc(value) + unit;
      else shown = '<b>detected</b>' + (present(value) ? ' ' + esc(value) + unit : '');
    }
    else shown = '<b>not reported</b>';
    var count = +row[6] || 0;
    var stands = count ? ' <span style="color:#666">[represents ' + count.toLocaleString() + ' result' + (count === 1 ? '' : 's') + ']</span>' : '';
    return analyte + (date ? ' (' + esc(date) + ')' : '') + ': ' + shown + media + stands;
  }

  function mediaLabel(media) {
    var key = String(media || '').toLowerCase();
    if (key === 'sediment') return 'sediment sample';
    if (key === 'runoff') return 'runoff sample';
    if (key === 'untreated well water') return 'untreated well water';
    if (key === 'untreated spring water') return 'untreated spring water';
    if (key === 'untreated source water') return 'untreated source water';
    if (key === 'monitoring site water') return 'monitoring site water';
    if (key === 'water system sample') return 'water system sample (treatment not stated)';
    if (key === 'tissue') return 'tissue sample';
    if (key === 'rainwater') return 'rainwater';
    if (key === 'spring water') return 'spring water';
    if (key === 'groundwater') return 'groundwater';
    if (key.indexOf('well') >= 0 || key === 'wl') return 'well water';
    if (key === 'treated') return 'treated drinking water';
    if (key === 'raw' || key.indexOf('raw source') >= 0) return 'raw source water';
    return 'water sample';
  }

  function uniqueMedia(list) {
    var seen = {}, out = [];
    (list || []).forEach(function (m) {
      var label = mediaLabel(m);
      if (!seen[label]) { seen[label] = 1; out.push(label); }
    });
    return out;
  }

  function siteHtml(feature) {
    var p = (feature && feature.properties) ? feature.properties : (feature || {});
    var results = Array.isArray(p.results) ? p.results : [];
    var detects = results.filter(function (r) { return r[2] === 'detect' || r[2] === 'estimated_detect' || r[2] === 'estimated'; })
      .sort(function (a, b) { return String(b[0] || '').localeCompare(String(a[0] || '')); });
    var zeros = results.filter(function (r) { return r[2] === 'reported_zero'; });
    var nondetects = results.filter(function (r) { return r[2] === 'non_detect'; });
    var html = '<div style="font-size:13px;line-height:1.45">';
    html += '<div style="font-weight:bold;color:#1e63c7;margin-bottom:6px">Water test results, not spraying</div>';
    html += '<b>' + esc(p.name || 'Monitoring site') + '</b>';
    if (present(p.agency)) html += '<br><span style="color:#666">' + esc(p.agency) + '</span>';
    html += '<br>' + (+p.n || results.length).toLocaleString() + ' pesticide sample result' + ((+p.n || results.length) === 1 ? '' : 's');
    if (p.first) html += ', ' + esc(dayText(p.first) || p.first) + (p.last && p.last !== p.first ? ' to ' + esc(dayText(p.last) || p.last) : '');
    html += '.';
    var media = uniqueMedia(p.media);
    if (media.length) {
      html += '<br><span style="color:#666">Sampled: ' + media.map(esc).join(', ') + '.</span>';
    }
    if (present(p.summary_note)) html += '<div style="margin-top:6px">' + esc(p.location_note) + ' ' + esc(p.summary_note) + '</div>';
    html += '<br><br>';
    if (detects.length) {
      html += '<b>Detected:</b><ul style="margin:4px 0 0 16px;padding:0;max-height:160px;overflow:auto">';
      detects.slice(0, MAX_LISTED).forEach(function (r) { html += '<li>' + resultLine(r) + '</li>'; });
      html += '</ul>';
      if (detects.length > MAX_LISTED) {
        html += '<div style="color:#666">Newest ' + MAX_LISTED + ' of ' + detects.length.toLocaleString() + ' detections listed.</div>';
      }
    } else {
      html += '<b>No pesticide detection</b> in these sample results.';
    }
    if (zeros.length) {
      html += '<div style="margin-top:8px"><b>Reported as 0:</b> ' + zeros.length.toLocaleString() + ' result' + (zeros.length === 1 ? '' : 's') + '. The source wrote 0 and did not say not detected.</div>';
      if (results.length <= 40) {
        html += '<ul style="margin:4px 0 0 16px;padding:0;max-height:140px;overflow:auto">';
        zeros.forEach(function (r) { html += '<li>' + resultLine(r) + '</li>'; });
        html += '</ul>';
      }
    }
    if (nondetects.length) {
      html += '<div style="margin-top:8px"><b>Not detected:</b> ' + nondetects.length.toLocaleString() + ' result' + (nondetects.length === 1 ? '' : 's') + '. A non-detect is not a zero.</div>';
      if (results.length <= 40 || present(p.summary_note)) {
        html += '<ul style="margin:4px 0 0 16px;padding:0;max-height:140px;overflow:auto">';
        nondetects.forEach(function (r) { html += '<li>' + resultLine(r) + '</li>'; });
        html += '</ul>';
      } else {
        var detectedNames = {};
        detects.forEach(function (r) { detectedNames[r[1] || 'Analyte'] = 1; });
        var names = [];
        var seen = {};
        nondetects.forEach(function (r) {
          var name = r[1] || 'Analyte';
          if (!seen[name] && !detectedNames[name]) { seen[name] = 1; names.push(name); }
        });
        if (names.length) {
          var more = names.length - MAX_NAMES;
          html += '<div style="margin-top:4px">Pesticides not detected: ' + names.slice(0, MAX_NAMES).map(esc).join(', ') +
            (more > 0 ? ', and ' + more.toLocaleString() + ' more' : '') + '.</div>';
        }
      }
    }
    if (present(p.location_note) && !present(p.summary_note)) html += '<div style="margin-top:8px;color:#666">' + esc(p.location_note) + '</div>';
    html += aboutHtml(p.state);
    html += '<div style="margin-top:8px;font-size:11px;color:#666">Units as reported. These are water test results, not spray records, and they are not counted in the map&rsquo;s application totals.</div></div>';
    return html;
  }

  function aboutHtml(state) {
    var data = state ? caches[dataUrl(state)] : null;
    var meta = (data && data.metadata) || {};
    if (!meta.coverage && !meta.attribution) return '';
    return '<div style="margin-top:8px;font-size:11px;color:#666">' +
      [meta.coverage, meta.attribution].filter(present).map(esc).join(' ') + '</div>';
  }

  function unpack(data) {
    var tables = data && data.metadata && data.metadata.result_tables;
    if (!tables || !data.features) return data;
    var cols = Object.keys(tables).map(function (k) { return [+k, tables[k]]; });
    data.features.forEach(function (f) {
      var rows = (f.properties && f.properties.results) || [];
      for (var i = 0; i < rows.length; i++) {
        for (var j = 0; j < cols.length; j++) rows[i][cols[j][0]] = cols[j][1][rows[i][cols[j][0]]];
      }
    });
    delete data.metadata.result_tables;
    return data;
  }

  function popupHtml(featureOrGroup) {
    var features = Array.isArray(featureOrGroup) ? featureOrGroup : [featureOrGroup];
    features = features.filter(Boolean);
    if (features.length === 1) return siteHtml(features[0]);
    var html = '<div style="font-size:13px;line-height:1.45">';
    html += '<div style="font-weight:bold;color:#1e63c7;margin-bottom:6px">Water test results, not spraying</div>';
    html += features.length + ' monitoring sites grouped at this zoom. Each site is listed separately; results are not added.';
    if (features.length <= 2) {
      features.forEach(function (f) {
        html += '<div style="margin-top:8px;border-top:1px solid #ddd;padding-top:6px">' + siteHtml(f) + '</div>';
      });
      return html + '</div>';
    }
    var props = function (f) { return (f && f.properties) || f || {}; };
    var ordered = features.slice().sort(function (a, b) {
      var pa = props(a), pb = props(b);
      return (+pb.n_detected || 0) - (+pa.n_detected || 0) || String(pa.name || '').localeCompare(String(pb.name || ''));
    });
    html += ' Open a site to see its results, or zoom in to separate the sites.';
    ordered.slice(0, MAX_GROUP).forEach(function (f) {
      var p = props(f);
      var n = +p.n || 0, d = +p.n_detected || 0;
      html += '<details style="margin-top:6px;border-top:1px solid #ddd;padding-top:4px"><summary style="cursor:pointer"><b>' +
        esc(p.name || 'Monitoring site') + '</b><br><span style="color:#666">' + n.toLocaleString() + ' result' + (n === 1 ? '' : 's') + ', ' +
        (d ? d.toLocaleString() + ' detected' : 'none detected') + '</span></summary>' +
        '<div style="margin-top:6px">' + siteHtml(f) + '</div></details>';
    });
    if (ordered.length > MAX_GROUP) {
      html += '<div style="margin-top:8px;color:#666">' + (ordered.length - MAX_GROUP) + ' more sites. Zoom in to see them.</div>';
    }
    html += '<div style="margin-top:8px;font-size:11px;color:#666">These are water test results, not spray records, and they are not counted in the map&rsquo;s application totals.</div>';
    html += '</div>';
    return html;
  }

  function swatch(size, detected) {
    var s = size || 12;
    var col = detected ? '#e65100' : '#1e63c7';
    return '<span class="wqicon" style="display:inline-block;box-sizing:border-box;width:' + s + 'px;height:' + s +
      'px;border-radius:50%;border:2.5px solid ' + col + ';background:rgba(255,255,255,.9);vertical-align:middle"></span>';
  }

  function markerHtml(features) {
    var detected = features.some(function (f) { return +(f.properties && f.properties.n_detected) > 0; });
    var size = features.length > 1 ? 14 : (detected ? 14 : 10);
    var html = swatch(size, detected);
    if (features.length > 1) {
      html = '<div style="position:relative;width:20px;height:20px">' + html +
        '<span style="position:absolute;right:-6px;top:-6px;min-width:14px;padding:0 3px;border-radius:7px;background:#1e63c7;color:#fff;font:bold 10px/14px Arial;text-align:center">' +
        features.length + '</span></div>';
    }
    return html;
  }

  function locKey(feature, step) {
    var c = feature.geometry && feature.geometry.coordinates;
    if (!c || c.length < 2) return '';
    if (!step) return c[0].toFixed(5) + ',' + c[1].toFixed(5);
    return (Math.round(c[1] / step) * step).toFixed(3) + ',' + (Math.round(c[0] / step) * step).toFixed(3);
  }

  function clusterStep(zoom, count) {
    // Dense layers group more widely so the map stays responsive.
    if (count > 600) {
      if (zoom <= 7) return 0.3;
      if (zoom <= 9) return 0.08;
      if (zoom <= 10) return 0.03;
      if (zoom <= 11) return 0.012;
      return 0;
    }
    if (zoom <= 7) return 0.12;
    if (zoom <= 9) return 0.035;
    return 0;
  }

  function groupFeatures(features, step) {
    var groups = {};
    (features || []).forEach(function (f) {
      var key = locKey(f, step);
      if (!key) return;
      if (!groups[key]) groups[key] = [];
      groups[key].push(f);
    });
    return Object.keys(groups).map(function (key) {
      var list = groups[key];
      var lat = 0, lon = 0;
      list.forEach(function (f) { lon += f.geometry.coordinates[0]; lat += f.geometry.coordinates[1]; });
      return { lat: lat / list.length, lon: lon / list.length, features: list };
    });
  }

  function load(state) {
    var url = dataUrl(state);
    if (caches[url]) return Promise.resolve(caches[url]);
    return fetch(url, { cache: 'no-store' })
      .then(function (r) { if (!r.ok) throw new Error('water_tests ' + r.status); return r.json(); })
      .then(function (j) { caches[url] = unpack(j); return j; });
  }

  function popupOpts() {
    var L = root.L;
    var mobile = typeof window !== 'undefined' && window.innerWidth < 600;
    return {
      maxWidth: mobile ? Math.min(300, Math.max(220, window.innerWidth - 56)) : 340,
      maxHeight: mobile ? Math.min(340, Math.max(220, window.innerHeight - 280)) : 380,
      autoPanPaddingTopLeft: L.point(12, mobile ? 128 : 90),
      autoPanPaddingBottomRight: L.point(mobile ? 16 : 12, mobile ? 88 : 40)
    };
  }

  function drawVisible(group, map) {
    var L = root.L;
    var data = group._wtData;
    if (!L || !data || !data.features) return group;
    var stale = [];
    group.eachLayer(function (layer) { if (layer._wtMarker) stale.push(layer); });
    stale.forEach(function (layer) { group.removeLayer(layer); });
    var zoom = map ? map.getZoom() : 10;
    var bounds = map ? map.getBounds().pad(0.35) : null;
    var groups = groupFeatures(data.features, clusterStep(zoom, data.features.length));
    groups.forEach(function (g) {
      if (bounds && !bounds.contains([g.lat, g.lon])) return;
      var title = g.features.length > 1
        ? g.features.length + ' water test sites, not spraying'
        : 'Water test results, not spraying: ' + ((g.features[0].properties || {}).name || '');
      var marker = L.marker([g.lat, g.lon], {
        title: title,
        alt: title,
        icon: L.divIcon({
          className: 'wqicon',
          html: markerHtml(g.features),
          iconSize: [22, 22],
          iconAnchor: [11, 11],
          popupAnchor: [0, -10]
        })
      }).bindPopup(function () { return popupHtml(g.features.length === 1 ? g.features[0] : g.features); }, popupOpts());
      marker._wtMarker = true;
      marker.addTo(group);
    });
    return group;
  }

  function fill(group, map, state) {
    if (!group) return Promise.resolve(group);
    return load(state || 'CA').then(function (d) {
      if (!d || !d.features) return group;
      group._wtData = d;
      if (map && !group._wtMove) {
        group._wtMove = function () {
          if (group._wtPopupOpen) return;
          if (map.hasLayer(group)) drawVisible(group, map);
        };
        map.on('moveend', group._wtMove);
        map.on('popupopen', function () { group._wtPopupOpen = true; });
        map.on('overlayadd', function (e) {
          if (e.layer === group) {
            group._wtOff = false;
            drawVisible(group, map);
          }
        });
        map.on('overlayremove', function (e) {
          if (e.layer === group) {
            group._wtOff = true;
            group._wtPopupOpen = false;
            var gone = [];
            group.eachLayer(function (layer) { if (layer._wtMarker) gone.push(layer); });
            gone.forEach(function (layer) { group.removeLayer(layer); });
          }
        });
        map.on('popupclose', function () {
          group._wtPopupOpen = false;
          if (!group._wtOff && map.hasLayer(group)) drawVisible(group, map);
        });
      }
      if (!map || map.hasLayer(group)) drawVisible(group, map);
      return group;
    }).catch(function () { return group; });
  }

  function fillSources(group, map, state) {
    if (!root.DrinkingWaterSources) return Promise.resolve(group);
    return root.DrinkingWaterSources.fill(group, map, state || 'CA');
  }

  root.WaterTests = {
    LAYER_LABEL: LAYER_LABEL,
    fillSources: fillSources,
    dataUrl: dataUrl,
    load: load,
    unpack: unpack,
    fill: fill,
    popupHtml: popupHtml,
    swatch: swatch,
    groupFeatures: groupFeatures,
    clusterStep: clusterStep,
    resultLine: resultLine,
    mediaLabel: mediaLabel
  };
})(typeof window !== 'undefined' ? window : this);
