/* Agencies that asked for a fee before releasing spray records.
   One pin per agency at its home town (never a spray site), from data/fee_requests.json.
   Used three ways: a layer on the California map, a layer on the Oregon map, and a small
   map plus list on the other state pages (any element with data-fee-pins="VT" or "all"). */
(function (root) {
  var DATA_URL = '/data/fee_requests.json';
  var LEAFLET = '/vendor/leaflet/leaflet';
  var MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  var cached = null;

  function esc(value) {
    return String(value == null ? '' : value)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }

  function monthYear(iso) {
    var m = /^(\d{4})-(\d{2})/.exec(String(iso || ''));
    return m && MONTHS[+m[2] - 1] ? MONTHS[+m[2] - 1] + ' ' + m[1] : '';
  }

  function dayText(iso) {
    var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(iso || ''));
    return m && MONTHS[+m[2] - 1] ? MONTHS[+m[2] - 1] + ' ' + (+m[3]) + ', ' + m[1] : '';
  }

  function forState(data, code) {
    var list = (data && data.agencies) || [];
    if (!code || code === 'all') return list.slice();
    return list.filter(function (a) { return a.state === code; });
  }

  /* "Records requested December 2026: park spray records. The District estimated $125 ..." */
  function noteText(a) {
    return 'Records requested ' + monthYear(a.requested) + ': ' + a.records + '. ' + a.note + (a.followup ? ' ' + a.followup : '');
  }

  function popupHtml(a) {
    return '<div style="font-size:13px;line-height:1.45"><b style="font-size:14px">' + esc(a.agency) + '</b><br>' +
      esc(a.city + ', ' + a.state) + '<br><b>Asked for a fee: ' + esc(a.figure) + '</b>' +
      '<div style="margin-top:6px">' + esc(noteText(a)) + '</div>' +
      '<div style="margin-top:6px;font-size:11px;opacity:.75">Fee stated by the agency on ' + esc(dayText(a.quoted)) +
      '. The pin marks its home town, not a spray site.</div></div>';
  }

  /* Slate square with a dollar sign: spray records are always round, coloured dots. */
  function swatch(size) {
    var s = size || 22;
    return '<span class="feepin" style="display:inline-block;box-sizing:border-box;width:' + s + 'px;height:' + s + 'px;border-radius:4px;border:2px solid #fff;background:#37474f;color:#fff;font:bold ' +
      Math.round(s * 0.6) + 'px/' + (s - 4) + 'px Arial,sans-serif;text-align:center;box-shadow:0 1px 4px rgba(0,0,0,.6);vertical-align:middle">$</span>';
  }

  function load() {
    if (cached) return Promise.resolve(cached);
    return fetch(DATA_URL, { cache: 'no-store' })
      .then(function (r) { if (!r.ok) throw new Error('fee_requests ' + r.status); return r.json(); })
      .then(function (j) { cached = j; return j; });
  }

  function draw(group, list, padTop) {
    var L = root.L;
    group.clearLayers();
    list.forEach(function (a) {
      L.marker([a.lat, a.lon], {
        title: a.agency + ': asked for a fee',
        alt: a.agency + ': asked for a fee',
        zIndexOffset: 500,
        icon: L.divIcon({ className: 'feepin-wrap', html: swatch(22), iconSize: [22, 22], iconAnchor: [11, 11], popupAnchor: [0, -10] })
      }).bindPopup(popupHtml(a), { maxWidth: 300, autoPanPaddingTopLeft: L.point(12, padTop == null ? 90 : padTop) }).addTo(group);
    });
    return group;
  }

  function fill(group, code) {
    return load().then(function (d) { draw(group, forState(d, code)); return group; }).catch(function () { return group; });
  }

  function ensureLeaflet(doc) {
    if (root.L) return Promise.resolve(root.L);
    if (root.SprayLeaflet) return root.SprayLeaflet;   /* js/state-app.js is already loading it */
    return new Promise(function (resolve, reject) {
      var css = doc.createElement('link');
      css.rel = 'stylesheet'; css.href = LEAFLET + '.css';
      doc.head.appendChild(css);
      var js = doc.createElement('script');
      js.src = LEAFLET + '.js';
      js.onload = function () { resolve(root.L); };
      js.onerror = reject;
      doc.head.appendChild(js);
    });
  }

  function listHtml(list, showState) {
    return '<ul class="feelist">' + list.map(function (a) {
      return '<li><b>' + esc(a.agency) + (showState ? ', ' + esc(a.state) : '') + ':</b> ' + esc(noteText(a)) + '</li>';
    }).join('') + '</ul>';
  }

  function mount(el, doc) {
    var code = el.getAttribute('data-fee-pins') || 'all';
    return load().then(function (d) {
      var list = forState(d, code);
      if (!list.length) return;
      el.id = el.id || 'fee-requests';
      el.innerHTML = '<style>' +
        '.feebox{margin-top:22px;background:#111a2b;border:1px solid #1f2a3d;border-radius:12px;padding:16px 18px;scroll-margin-top:12px}' +
        '.feebox h2{font-size:18px;margin:0 0 4px}.feebox p{margin:0 0 12px;font-size:14px;color:#9da7b3}' +
        '.feemap{height:360px;border-radius:8px;overflow:hidden;background:#0d1526;position:relative;z-index:0}' +
        '.feelist{margin:14px 0 0;padding-left:18px;font-size:14px}.feelist li{margin:0 0 8px}' +
        '.feemap .leaflet-popup-content-wrapper,.feemap .leaflet-popup-tip{background:#111a2b;color:#e6edf3}' +
        '</style><div class="feebox"><h2>Records with a fee, not on the map</h2>' +
        '<p>' + swatch(18) + ' These agencies asked for a fee before releasing their spray records. Each pin marks the agency\u2019s home town, not a spray site.</p>' +
        '<div class="feemap" role="application" aria-label="Map of agencies that asked for a fee"></div>' + listHtml(list, code === 'all') + '</div>';
      if (doc.documentElement && doc.documentElement.classList && doc.documentElement.classList.contains('sa')) {   /* state pages show the pins on their own map */
        el.querySelector('.feemap').remove();
        return;
      }
      return ensureLeaflet(doc).then(function (L) {
        var map = L.map(el.querySelector('.feemap'), { scrollWheelZoom: false, zoomSnap: 0.5, attributionControl: true });
        L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}', { maxZoom: 16, attribution: 'Tiles &copy; Esri' }).addTo(map);
        L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Reference/MapServer/tile/{z}/{y}/{x}', { maxZoom: 16 }).addTo(map);
        map.fitBounds(L.latLngBounds(list.map(function (a) { return [a.lat, a.lon]; })), { maxZoom: list.length > 1 ? 9 : 7, padding: code === 'all' ? [16, 16] : [40, 40] });
        draw(L.layerGroup().addTo(map), list, 8);
      }).catch(function () { var m = el.querySelector('.feemap'); if (m) m.style.display = 'none'; });
    }).catch(function () {});
  }

  function boot(doc) {
    Array.prototype.forEach.call(doc.querySelectorAll('[data-fee-pins]'), function (el) { mount(el, doc); });
  }

  root.FeePins = { load: load, fill: fill, forState: forState, noteText: noteText, popupHtml: popupHtml, listHtml: listHtml, monthYear: monthYear, dayText: dayText, swatch: swatch };

  if (typeof document !== 'undefined') {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { boot(document); });
    else boot(document);
  }
})(typeof window !== 'undefined' ? window : this);
