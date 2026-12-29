/* Caltrans IMMS work-order activity for District 10 (Stanislaus SR-99) and District 11
   (San Diego and Imperial), 2020-2026. These are crew work orders, not confirmed
   applications with measured amounts, and they are never added to map totals.
   DOM square markers, never a second canvas. Co-located orders share one marker.
   At low zoom, nearby orders are grouped so thousands of points stay usable.
   Data: data/caltrans/work_orders.geojson. A missing file leaves the layer empty. */
(function (root) {
  var DATA_URL = 'data/caltrans/work_orders.geojson';
  var LAYER_LABEL = '&#9633; Caltrans work orders &mdash; crew activity (D10, D11)';
  var MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  var cached = null;

  var DISTRICT = { D10: 'District 10', D11: 'District 11' };
  var ACTIVITY = {
    C21040: 'Chemical control, roadside',
    E12040: 'Chemical control, landscape'
  };
  var KIND = {
    chemical_control: 'Chemical-control work order',
    maintenance_or_yard: 'Maintenance, yard, inventory or support work mentioned in the comment',
    no_spray: 'Comment mentions no spraying; not shown as spraying'
  };
  var PLACEMENT = {
    'approx-segment-midpoint': 'Approximate: midpoint of a postmile range of 5 miles or less',
    'low-long-range-midpoint': 'Low: midpoint of a postmile range longer than 5 miles',
    'low-mixed-prefix': 'Low: the two postmile ends use different prefixes',
    'low-gap-endpoint-average': 'Low: midpoint falls in a gap of the postmile layer; average of the two ends',
    'low-snapped': 'Low: snapped to the nearest postmile',
    'low-one-end-only': 'Low: only one end has a postmile; placed there'
  };

  function esc(value) {
    return String(value == null ? '' : value)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }

  function present(value) {
    return !(value == null || value === '');
  }

  function dayText(iso) {
    var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(iso || ''));
    return m && MONTHS[+m[2] - 1] ? MONTHS[+m[2] - 1] + ' ' + (+m[3]) + ', ' + m[1] : '';
  }

  function flagText(value, yes, no) {
    if (value === true) return yes;
    if (value === false) return no;
    return 'Unknown';
  }

  function districtLabel(code) {
    return DISTRICT[code] || (present(code) ? String(code) : '');
  }

  function activityLabel(code) {
    return ACTIVITY[code] || (present(code) ? String(code) : '');
  }

  function kindLabel(kind) {
    return KIND[kind] || '';
  }

  function placementLabel(code, fallback) {
    return PLACEMENT[code] || (present(fallback) ? String(fallback) : '');
  }

  function dateLine(p) {
    var dates = Array.isArray(p.dates) && p.dates.length ? p.dates : (p.date ? [p.date] : []);
    var shown = dates.map(dayText).filter(Boolean);
    if (!shown.length) return present(p.date_note) ? String(p.date_note) : '';
    var line = shown.length === 1 ? shown[0] : shown.join('; ');
    if (present(p.date_note)) line += ' (' + p.date_note + ')';
    return line;
  }

  function routeLine(p) {
    if (!present(p.route) && !present(p.from_pm) && !present(p.to_pm)) return '';
    var bits = [];
    if (present(p.route)) bits.push('State Route ' + p.route);
    if (present(p.from_pm) || present(p.to_pm)) {
      if (present(p.from_pm) && present(p.to_pm) && String(p.from_pm) !== String(p.to_pm)) {
        bits.push('postmiles ' + p.from_pm + ' to ' + p.to_pm);
      } else {
        bits.push('postmile ' + (p.from_pm || p.to_pm));
      }
    }
    return bits.join(', ');
  }

  function banner(kind) {
    if (kind === 'no_spray') return 'Caltrans work order, not a confirmed application. Comment mentions no spraying.';
    if (kind === 'maintenance_or_yard') return 'Caltrans work order, not a confirmed application. Comment mentions maintenance or yard work.';
    return 'Caltrans work order / crew activity, not a confirmed application with a measured amount';
  }

  function orderHtml(feature, meta) {
    var p = (feature && feature.properties) ? feature.properties : (feature || {});
    var html = '<div class="caltrans-order" style="margin-top:8px">';
    html += '<b>Work order ' + esc(p.work_order || '') + '</b>';
    var kind = kindLabel(p.kind);
    if (kind) html += '<br>' + esc(kind);
    var date = dateLine(p);
    if (date) html += '<br>Date' + ((p.dates && p.dates.length > 1) ? 's' : '') + ': ' + esc(date);
    var activity = activityLabel(p.activity);
    if (activity) html += '<br>Activity: ' + esc(activity);
    if (present(p.county)) html += '<br>' + esc(p.county) + ' County';
    var route = routeLine(p);
    if (route) html += '<br>' + esc(route);
    var place = placementLabel(p.placement, meta && meta.placement && meta.placement[p.placement] && meta.placement[p.placement].text);
    if (place) html += '<br>Placement: ' + esc(place);
    if (present(p.confidence)) html += '<br>Location confidence: ' + esc(p.confidence);
    html += '<br>Product named in a comment: ' + esc(flagText(p.product_named_in_comment, 'Yes', 'No'));
    html += '<br>Quantity mentioned in a comment: ' + esc(flagText(p.quantity_in_comment, 'Yes', 'No'));
    if (p.kind === 'no_spray' || p.no_spray_flag === true) {
      html += '<br>No-spray comment: Yes. This order is not shown as spraying.';
    } else if (p.no_spray_flag == null) {
      html += '<br>No-spray comment: Unknown';
    }
    html += '</div>';
    return html;
  }

  function popupHtml(featureOrGroup, meta) {
    var features = Array.isArray(featureOrGroup) ? featureOrGroup : [featureOrGroup];
    features = features.filter(Boolean);
    var first = features[0] || {};
    var p0 = first.properties || first;
    var kinds = {};
    features.forEach(function (f) { kinds[(f.properties || f).kind] = 1; });
    var kindKeys = Object.keys(kinds);
    var html = '<div style="font-size:13px;line-height:1.45">';
    html += '<div style="font-weight:bold;color:#0f5f6b;margin-bottom:6px">' + esc(banner(kindKeys.length === 1 ? kindKeys[0] : '')) + '</div>';
    if (present(p0.district)) html += '<b>' + esc(districtLabel(p0.district)) + '</b>';
    if (features.length > 1) {
      html += (p0.district ? '<br>' : '') + features.length + ' work orders at this location. Each is listed separately; amounts are not added.';
    }
    features.forEach(function (f) { html += orderHtml(f, meta); });
    html += '<div style="margin-top:8px;font-size:11px;color:#666">Source: Caltrans IMMS work-order lists for District 10 and District 11. Coverage on this map is only Stanislaus (District 10) and San Diego and Imperial (District 11), 2020&ndash;2026. Not counted in the map&rsquo;s application totals.</div></div>';
    return html;
  }

  function swatch(size, opts) {
    var s = size || 14;
    opts = opts || {};
    var dash = opts.low ? 'dashed' : 'solid';
    var color = opts.kind === 'no_spray' ? '#616161' : (opts.kind === 'maintenance_or_yard' ? '#6d4c41' : '#0f5f6b');
    var extra = opts.kind === 'no_spray'
      ? 'background:linear-gradient(135deg,transparent 44%,#616161 44%,#616161 56%,transparent 56%);'
      : 'background:rgba(255,255,255,.15);';
    return '<span class="caltranspin" style="display:inline-block;box-sizing:border-box;width:' + s + 'px;height:' + s +
      'px;border:2px ' + dash + ' ' + color + ';' + extra + 'box-shadow:0 0 0 1px #fff;vertical-align:middle"></span>';
  }

  function markerStyle(features) {
    var kinds = {}, low = false;
    features.forEach(function (f) {
      var p = f.properties || {};
      kinds[p.kind] = 1;
      if (p.confidence === 'Low') low = true;
    });
    var keys = Object.keys(kinds);
    var kind = keys.length === 1 ? keys[0] : 'mixed';
    return { kind: kind, low: low, count: features.length };
  }

  function markerHtml(style) {
    var size = style.count > 1 ? 18 : 14;
    var html = swatch(size, style);
    if (style.count > 1) {
      html = '<div style="position:relative;width:20px;height:20px">' + html +
        '<span style="position:absolute;right:-5px;top:-6px;min-width:14px;padding:0 3px;border-radius:7px;background:#0f5f6b;color:#fff;font:bold 10px/14px Arial;text-align:center">' +
        style.count + '</span></div>';
    }
    return html;
  }

  function locKey(feature, step) {
    var c = feature.geometry && feature.geometry.coordinates;
    if (!c || c.length < 2) return '';
    if (!step) return c[0].toFixed(5) + ',' + c[1].toFixed(5);
    return (Math.round(c[1] / step) * step).toFixed(3) + ',' + (Math.round(c[0] / step) * step).toFixed(3);
  }

  function clusterStep(zoom) {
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

  function load() {
    if (cached) return Promise.resolve(cached);
    return fetch(DATA_URL, { cache: 'no-store' })
      .then(function (r) { if (!r.ok) throw new Error('caltrans_work_orders ' + r.status); return r.json(); })
      .then(function (j) { cached = j; return j; });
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
    var data = group._woData;
    if (!L || !data || !data.features) return group;
    group.clearLayers();
    var zoom = map ? map.getZoom() : 10;
    var bounds = map ? map.getBounds().pad(0.35) : null;
    var groups = groupFeatures(data.features, clusterStep(zoom));
    groups.forEach(function (g) {
      if (bounds && !bounds.contains([g.lat, g.lon])) return;
      var style = markerStyle(g.features);
      var title = g.features.length > 1
        ? g.features.length + ' Caltrans work orders, not confirmed applications'
        : banner((g.features[0].properties || {}).kind);
      L.marker([g.lat, g.lon], {
        title: title,
        alt: title,
        icon: L.divIcon({
          className: 'caltranspin-wrap',
          html: markerHtml(style),
          iconSize: [22, 22],
          iconAnchor: [11, 11],
          popupAnchor: [0, -10]
        })
      }).bindPopup(function () { return popupHtml(g.features, data.metadata); }, popupOpts()).addTo(group);
    });
    return group;
  }

  function fill(group, map) {
    if (!group) return Promise.resolve(group);
    return load().then(function (d) {
      if (!d || !d.features) return group;
      group._woData = d;
      if (map && !group._woMove) {
        /* Popup autoPan fires moveend. Redrawing then would destroy the open marker. */
        group._woMove = function () {
          if (group._woPopupOpen) return;
          if (map.hasLayer(group)) drawVisible(group, map);
        };
        map.on('moveend', group._woMove);
        map.on('popupopen', function () { group._woPopupOpen = true; });
        map.on('popupclose', function () {
          group._woPopupOpen = false;
          if (map.hasLayer(group)) drawVisible(group, map);
        });
      }
      if (!map || map.hasLayer(group)) drawVisible(group, map);
      return group;
    }).catch(function () { return group; });
  }

  root.CaltransWorkOrders = {
    DATA_URL: DATA_URL,
    LAYER_LABEL: LAYER_LABEL,
    load: load,
    fill: fill,
    popupHtml: popupHtml,
    swatch: swatch,
    groupFeatures: groupFeatures,
    clusterStep: clusterStep,
    flagText: flagText
  };
})(typeof window !== 'undefined' ? window : this);
