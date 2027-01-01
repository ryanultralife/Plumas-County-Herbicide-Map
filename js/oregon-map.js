/* Oregon map query, layer, popup, and embed helpers.
   Used by /states/oregon/ and unit-tested without a browser. */
(function (root) {
  var LAYERS = { all: 1, aerial: 1, ferns: 1, usfs: 1, blm: 1 };
  var STATEWIDE = { lat: 44.0, lon: -120.5, z: 7, region: '' };
  var COAST_RANGE = { lat: 44.35, lon: -123.65, z: 8, region: 'coast-range' };
  var PAGE_URL = 'https://www.spraymapca.org/states/oregon/';
  var SRC_FERNS = 'ODF FERNS';
  var SRC_USFS = 'USFS FACTS';
  var SRC_BLM = 'BLM';

  function finiteNumber(value) {
    var n = typeof value === 'number' ? value : parseFloat(value);
    return isFinite(n) ? n : null;
  }

  function clampZoom(value, fallback) {
    var z = parseInt(value, 10);
    if (!isFinite(z) || z < 3 || z > 17) return fallback;
    return z;
  }

  function parseLl(raw) {
    if (raw == null) return null;
    var parts = String(raw).split(',');
    if (parts.length !== 2) return null;
    var lat = finiteNumber(parts[0]);
    var lon = finiteNumber(parts[1]);
    if (lat == null || lon == null) return null;
    if (lat < -90 || lat > 90 || lon < -180 || lon > 180) return null;
    return { lat: lat, lon: lon };
  }

  function parseSearch(search) {
    var out = {};
    var raw = String(search || '').replace(/^\?/, '');
    if (!raw) return out;
    raw.split('&').forEach(function (pair) {
      if (!pair) return;
      var eq = pair.indexOf('=');
      var key = eq === -1 ? pair : pair.slice(0, eq);
      var val = eq === -1 ? '' : pair.slice(eq + 1);
      try { key = decodeURIComponent(key.replace(/\+/g, ' ')); } catch (e) {}
      try { val = decodeURIComponent(val.replace(/\+/g, ' ')); } catch (e) {}
      if (key && out[key] == null) out[key] = val;
    });
    return out;
  }

  function parseBase(raw) {
    var v = String(raw == null ? '' : raw).trim().toLowerCase();
    if (v === 'topo' || v === 'topographic' || v === 'opentopo' || v === 'opentopomap') return 'topo';
    if (v === 'streets' || v === 'street' || v === 'esri') return 'streets';
    if (v === 'sat' || v === 'satellite' || v === 'imagery') return 'sat';
    return '';
  }

  function parseQuery(search) {
    var q = parseSearch(search);
    var layer = String(q.layer || 'all').trim().toLowerCase();
    if (!LAYERS[layer]) layer = 'all';
    var region = String(q.region || '').trim().toLowerCase();
    if (region !== 'coast-range') region = '';
    var ll = parseLl(q.ll);
    var preset = region === 'coast-range' ? COAST_RANGE : STATEWIDE;
    var view = {
      lat: preset.lat,
      lon: preset.lon,
      z: preset.z,
    };
    if (ll) {
      view.lat = ll.lat;
      view.lon = ll.lon;
      view.z = clampZoom(q.z, preset.z);
    }
    return {
      embed: q.embed === '1',
      region: region,
      layer: layer,
      base: parseBase(q.base),
      ll: ll,
      view: view,
    };
  }

  function matchesLayer(cell, layer) {
    if (!cell) return false;
    var key = LAYERS[layer] ? layer : 'all';
    if (key === 'all') return true;
    if (key === 'aerial') return (+cell.aerial_n || 0) > 0;
    if (key === 'ferns') return cell.src === SRC_FERNS;
    if (key === 'usfs') return cell.src === SRC_USFS;
    if (key === 'blm') return cell.src === SRC_BLM;
    return true;
  }

  function radiusFor(n) {
    var count = Math.max(1, +n || 1);
    return Math.max(3.5, Math.min(16, 3 + Math.sqrt(count) * 1.55));
  }

  function isAerial(cell) {
    return (+(cell && cell.aerial_n) || 0) > 0;
  }

  function fillColor(cell) {
    if (isAerial(cell)) return '#ff5a1f';
    if (cell && cell.src === SRC_FERNS) return '#58a6ff';
    if (cell && cell.src === SRC_USFS) return '#3fb950';
    if (cell && cell.src === SRC_BLM) return '#c084fc';
    return '#9da7b3';
  }

  function styleFor(cell) {
    var aerial = isAerial(cell);
    return {
      radius: radiusFor(cell && cell.n),
      fillColor: fillColor(cell),
      fillOpacity: aerial ? 0.92 : 0.82,
      color: aerial ? '#ffe08a' : '#0b1220',
      weight: aerial ? 1.6 : 0.7,
      opacity: 0.95,
    };
  }

  function esc(value) {
    return String(value == null ? '' : value)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function validYear(value) {
    var y = parseInt(value, 10);
    return isFinite(y) && y >= 1900 && y <= 2100 ? y : null;
  }

  function yearSpan(minYr, maxYr) {
    var a = validYear(minYr);
    var b = validYear(maxYr);
    if (a && b) return a === b ? String(a) : a + '–' + b;
    if (a) return String(a);
    if (b) return String(b);
    return '';
  }

  function srcLabel(src) {
    if (src === SRC_FERNS || src === SRC_USFS || src === SRC_BLM) return src;
    return src ? String(src) : 'Unknown source';
  }

  function fmtInt(n) {
    return Math.round(+n || 0).toLocaleString('en-US');
  }

  function fmtAcres(n) {
    var v = +n || 0;
    if (v >= 100) return Math.round(v).toLocaleString('en-US');
    if (v >= 10) return (Math.round(v * 10) / 10).toLocaleString('en-US');
    return (Math.round(v * 10) / 10).toLocaleString('en-US');
  }

  function popupHtml(cell) {
    cell = cell || {};
    var bits = [];
    bits.push('<b>' + esc(srcLabel(cell.src)) + '</b>');
    // One forestry notification can cover many work areas, and each work area is a row.
    bits.push((cell.src === SRC_FERNS ? 'Planned work areas (not confirmed spraying): ' : 'Records: ') + fmtInt(cell.n));
    if ((+cell.aerial_n || 0) > 0) bits.push('Planned by helicopter: ' + fmtInt(cell.aerial_n));
    bits.push('Acres: ' + fmtAcres(cell.acres));
    var years = yearSpan(cell.min_yr, cell.max_yr);
    if (years) bits.push('Years: ' + esc(years));
    if (cell.county) bits.push('County: ' + esc(cell.county));
    if (cell.top_operator) bits.push('Top operator / forest: ' + esc(cell.top_operator));
    if (cell.top_chemical) bits.push('Top chemical / activity: ' + esc(cell.top_chemical));
    return bits.join('<br>');
  }

  function summarize(cells, layer) {
    var records = 0;
    var aerial = 0;
    var acres = 0;
    var list = cells || [];
    for (var i = 0; i < list.length; i++) {
      var cell = list[i];
      if (!matchesLayer(cell, layer)) continue;
      var n = +cell.n || 0;
      var a = +cell.aerial_n || 0;
      records += layer === 'aerial' ? a : n;
      aerial += a;
      acres += +cell.acres || 0;
    }
    return { records: records, aerial: aerial, acres: acres };
  }

  function formatStats(summary, layer, totals) {
    summary = summary || { records: 0, aerial: 0, acres: 0 };
    var acres = ' · ' + fmtAcres(summary.acres) + ' acres';
    // Acres are only known for the whole cell, so the aerial view leaves them out.
    // Work areas are map units. Notification counts come from distinct noap_id, never from summing cells.
    if (layer === 'aerial') {
      if (totals && totals.aerial_notifications_mapped != null) {
        return fmtInt(totals.aerial_notifications_mapped) + ' aerial notifications · ' + fmtInt(summary.aerial) + ' planned aerial work areas in view';
      }
      return fmtInt(summary.aerial) + ' planned aerial work areas';
    }
    if (layer === 'ferns') {
      if (totals && totals.notifications_mapped != null) {
        return fmtInt(totals.notifications_mapped) + ' notifications · ' + fmtInt(summary.records) + ' planned work areas in view · ' + fmtInt(summary.aerial) + ' aerial' + acres;
      }
      return fmtInt(summary.records) + ' planned work areas · ' + fmtInt(summary.aerial) + ' aerial' + acres;
    }
    if (totals && totals.notifications_mapped != null) {
      return fmtInt(totals.notifications_mapped) + ' notifications · ' + fmtInt(summary.records) + ' mapped work areas and treatments in view · ' + fmtInt(summary.aerial) + ' planned aerial work areas' + acres;
    }
    return fmtInt(summary.records) + ' mapped work areas and treatments · ' + fmtInt(summary.aerial) + ' planned aerial work areas' + acres;
  }

  function buildQuery(opts) {
    opts = opts || {};
    var ps = [];
    if (opts.region === 'coast-range') ps.push('region=coast-range');
    if (opts.layer && opts.layer !== 'all' && LAYERS[opts.layer]) {
      ps.push('layer=' + encodeURIComponent(opts.layer));
    }
    if (opts.ll && isFinite(opts.ll.lat) && isFinite(opts.ll.lon)) {
      ps.push('ll=' + Number(opts.ll.lat).toFixed(4) + ',' + Number(opts.ll.lon).toFixed(4));
      ps.push('z=' + clampZoom(opts.z, 7));
    }
    var base = parseBase(opts.base);
    if (base && base !== 'sat') ps.push('base=' + base);
    if (opts.embed) ps.push('embed=1');
    return ps.length ? '?' + ps.join('&') : '';
  }

  function embedSnippet(opts) {
    opts = opts || {};
    var origin = String(opts.origin || 'https://www.spraymapca.org').replace(/\/$/, '');
    var path = opts.pathname || '/states/oregon/';
    var src = origin + path + buildQuery({
      region: opts.region,
      layer: opts.layer,
      ll: opts.ll,
      z: opts.z,
      base: opts.base,
      embed: true,
    });
    var title = opts.region === 'coast-range'
      ? 'SprayMap Oregon Coast Range'
      : 'SprayMap Oregon';
    return '<iframe src="' + src + '" title="' + title.replace(/"/g, '') +
      '" style="width:100%;height:560px;border:0;" loading="lazy" referrerpolicy="strict-origin-when-cross-origin"></iframe>';
  }

  function inBounds(cell, bounds) {
    if (!cell || !bounds) return true;
    var lat = +cell.lat;
    var lon = +cell.lon;
    if (!isFinite(lat) || !isFinite(lon)) return false;
    return lat >= bounds.south && lat <= bounds.north && lon >= bounds.west && lon <= bounds.east;
  }

  root.OregonMap = {
    LAYERS: LAYERS,
    STATEWIDE: STATEWIDE,
    COAST_RANGE: COAST_RANGE,
    PAGE_URL: PAGE_URL,
    SRC_FERNS: SRC_FERNS,
    SRC_USFS: SRC_USFS,
    SRC_BLM: SRC_BLM,
    parseQuery: parseQuery,
    parseBase: parseBase,
    parseLl: parseLl,
    matchesLayer: matchesLayer,
    radiusFor: radiusFor,
    isAerial: isAerial,
    fillColor: fillColor,
    styleFor: styleFor,
    esc: esc,
    yearSpan: yearSpan,
    srcLabel: srcLabel,
    popupHtml: popupHtml,
    summarize: summarize,
    formatStats: formatStats,
    buildQuery: buildQuery,
    embedSnippet: embedSnippet,
    inBounds: inBounds,
  };
})(typeof window !== 'undefined' ? window : this);
