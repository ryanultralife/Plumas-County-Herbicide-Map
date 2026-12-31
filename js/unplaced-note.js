/* Note of records the site holds that are not drawn on the map.
   Counts come from shipped summaries or the state page document. Nothing is estimated.
   Pounds appear only when the source file stores pounds on the unmapped rows. */
(function (root) {
  'use strict';

  var PUR_IDS = { pur: 1, 'pur-cac-alameda': 1, 'pur-cac-stanislaus': 1, 'pur-cac-plumas': 1 };
  var NO_LOCATION_LAND = {
    roadside: 1, municipal: 1, utility: 1, railroad: 1, special_district: 1, other: 1
  };

  function fmtInt(n) {
    var x = Math.round(+n || 0);
    var sign = x < 0 ? '-' : '';
    return sign + String(Math.abs(x)).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
  }

  function fmtLbs(n) {
    if (n == null || n === '' || !isFinite(+n)) return '';
    var x = +n;
    var digits = Math.abs(x) >= 100 ? 0 : (Math.abs(x) >= 10 ? 1 : 2);
    return x.toLocaleString('en-US', { maximumFractionDigits: digits, minimumFractionDigits: 0 }) + ' lb';
  }

  function hideWhenZero(unplaced) {
    return !(+unplaced > 0);
  }

  function unplacedCount(rows, mapped, held) {
    var u = (+rows || 0) - (+mapped || 0) + (+held || 0);
    return u > 0 ? u : 0;
  }

  function lbsFromAmounts(list) {
    if (!list || !list.length) return null;
    var lbs = 0, found = false;
    for (var i = 0; i < list.length; i++) {
      var a = list[i] || {};
      var unit = String(a.unit || '').toLowerCase();
      if (unit === 'lbs' || unit === 'lb') {
        found = true;
        lbs += +a.amount || 0;
      }
    }
    return found ? lbs : null;
  }

  function emptyReasons() {
    return { no_location: 0, unmatched: 0, held: 0 };
  }

  function addReasons(a, b) {
    a.no_location += b.no_location || 0;
    a.unmatched += b.unmatched || 0;
    a.held += b.held || 0;
    return a;
  }

  function classifyCounty(c) {
    var reasons = emptyReasons();
    if (!c) return reasons;
    if (c.unplaced_reasons) {
      reasons.no_location = +c.unplaced_reasons.no_location || 0;
      reasons.unmatched = +c.unplaced_reasons.unmatched || 0;
      reasons.held = +c.unplaced_reasons.held || 0;
      return reasons;
    }
    reasons.held = +c.held_rows || 0;
    var classified = 0;
    (c.sources || []).forEach(function (s) {
      var u = +s.unmapped || 0;
      if (!u) return;
      classified += u;
      if (s.unplaced_reasons) {
        reasons.no_location += +s.unplaced_reasons.no_location || 0;
        reasons.unmatched += +s.unplaced_reasons.unmatched || 0;
        return;
      }
      /* PUR rows without a map point are the ones reported with no field section.
         A source that placed none of its rows also has no field location. */
      if (PUR_IDS[s.id] || !(+s.mapped)) reasons.no_location += u;
      else reasons.unmatched += u;
    });
    var unmapped = +c.unmapped || 0;
    if (classified < unmapped) reasons.unmatched += unmapped - classified;
    return reasons;
  }

  function countyLbs(c) {
    if (!c) return null;
    if (c.unmapped_lbs != null && c.unmapped_lbs !== '') return +c.unmapped_lbs;
    if (c.unmapped_amounts) return lbsFromAmounts(c.unmapped_amounts);
    return null;
  }

  function fromCounty(c, placeName) {
    if (!c) return null;
    var unplaced = unplacedCount(c.rows, c.mapped, c.held_rows);
    if (hideWhenZero(unplaced)) return null;
    return {
      unplaced: unplaced,
      rows: +c.rows || 0,
      mapped: +c.mapped || 0,
      held: +c.held_rows || 0,
      lbs: countyLbs(c),
      place: placeName || '',
      reasons: classifyCounty(c)
    };
  }

  function mergeInfos(list, placeName) {
    var rows = 0, mapped = 0, held = 0, unplaced = 0, lbs = 0, lbsKnown = true, any = false;
    var reasons = emptyReasons();
    (list || []).forEach(function (info) {
      if (!info) return;
      any = true;
      rows += info.rows || 0;
      mapped += info.mapped || 0;
      held += info.held || 0;
      unplaced += info.unplaced || 0;
      addReasons(reasons, info.reasons || emptyReasons());
      if (info.lbs == null) lbsKnown = false;
      else lbs += info.lbs;
    });
    if (!any || hideWhenZero(unplaced)) return null;
    return {
      unplaced: unplaced,
      rows: rows,
      mapped: mapped,
      held: held,
      lbs: lbsKnown ? lbs : null,
      place: placeName || '',
      reasons: reasons
    };
  }

  function fromCountySummary(sum, scope) {
    if (!sum || !sum.counties) return null;
    scope = scope || {};
    if (scope.county) {
      return fromCounty(sum.counties[scope.county], scope.county + ' County');
    }
    var names = Object.keys(sum.counties);
    if (scope.region) {
      names = names.filter(function (n) {
        var c = sum.counties[n];
        return (scope.countyRegion && scope.countyRegion[n] === scope.region) || (c && c.region === scope.region);
      });
    }
    var rows = 0, mapped = 0, held = 0, lbs = 0, lbsKnown = true, anyLbs = false;
    var reasons = emptyReasons();
    names.forEach(function (n) {
      var c = sum.counties[n];
      if (!c) return;
      rows += +c.rows || 0;
      mapped += +c.mapped || 0;
      held += +c.held_rows || 0;
      addReasons(reasons, classifyCounty(c));
      var part = countyLbs(c);
      if (part == null) lbsKnown = false;
      else { lbs += part; anyLbs = true; }
    });
    var unplaced = unplacedCount(rows, mapped, held);
    if (hideWhenZero(unplaced)) return null;
    return {
      unplaced: unplaced,
      rows: rows,
      mapped: mapped,
      held: held,
      lbs: lbsKnown && anyLbs ? lbs : null,
      place: scope.regionLabel || (scope.region ? scope.region : 'California'),
      reasons: reasons
    };
  }

  function classifyStateSources(sources) {
    var reasons = emptyReasons();
    var rows = 0, mapped = 0;
    (sources || []).forEach(function (s) {
      var r = +s.rows || 0, m = +s.mapped || 0;
      rows += r;
      mapped += m;
      var u = r - m;
      if (u <= 0) return;
      if (s.kind === 'summary' || m === 0) reasons.no_location += u;
      else reasons.unmatched += u;
    });
    return { rows: rows, mapped: mapped, reasons: reasons, unplaced: unplacedCount(rows, mapped, 0) };
  }

  function fromStateDoc(doc, opts) {
    opts = opts || {};
    var got = classifyStateSources(doc && doc.sources);
    if (hideWhenZero(got.unplaced)) return null;
    return {
      unplaced: got.unplaced,
      rows: got.rows,
      mapped: got.mapped,
      held: 0,
      lbs: null,
      place: opts.place || '',
      reasons: got.reasons,
      countyNote: opts.countyNote || ''
    };
  }

  function leadText(info) {
    if (!info || hideWhenZero(info.unplaced)) return '';
    var rec = info.unplaced === 1 ? 'record' : 'records';
    var bits = fmtInt(info.unplaced) + ' more ' + rec;
    if (info.lbs != null) bits += ' (' + fmtLbs(info.lbs) + ')';
    bits += ' in ' + (info.place || 'this area') + " aren't on the map.";
    return bits;
  }

  function reasonSentence(info) {
    if (!info) return '';
    var r = info.reasons || emptyReasons();
    if (r.no_location && r.no_location >= (info.unplaced || 0) * 0.5) {
      return "They're mostly reports that come without a field location, such as roadside, landscape, structural and public-agency monthly totals.";
    }
    if (r.held && r.held === info.unplaced) {
      return "These records have been received and are not on the map yet.";
    }
    return "These records are counted in the totals, but they have no map point.";
  }

  function reasonLines(info) {
    var r = (info && info.reasons) || emptyReasons();
    var lines = [];
    if (r.no_location) lines.push(fmtInt(r.no_location) + ' have no field location reported.');
    if (r.unmatched) lines.push(fmtInt(r.unmatched) + ' have a location that is not matched to the map yet.');
    if (r.held) lines.push(fmtInt(r.held) + ' are held and not loaded yet.');
    return lines;
  }

  function esc(v) {
    return String(v == null ? '' : v).replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
    });
  }

  function noteHtml(info, opts) {
    opts = opts || {};
    if (!info || hideWhenZero(info.unplaced)) return '';
    var href = opts.href || '?tab=raw';
    var linkText = opts.linkText || 'See the sources';
    var lines = reasonLines(info);
    var extra = info.countyNote ? '<p class="unplaced-extra">' + esc(info.countyNote) + '</p>' : '';
    return '<p class="unplaced-lead">' + esc(leadText(info)) + '</p>' +
      '<details class="unplaced-more">' +
      '<summary>Why they are not shown</summary>' +
      '<p>' + esc(reasonSentence(info)) + '</p>' +
      (lines.length ? '<ul>' + lines.map(function (x) { return '<li>' + esc(x) + '</li>'; }).join('') + '</ul>' : '') +
      extra +
      '<p><a href="' + esc(href) + '">' + esc(linkText) + '</a></p>' +
      '</details>';
  }

  function ensureHost(mapview) {
    var host = root.document.getElementById('unplacedNote');
    if (host) return host;
    host = root.document.createElement('aside');
    host.id = 'unplacedNote';
    host.className = 'unplaced-note';
    host.hidden = true;
    host.setAttribute('aria-live', 'polite');
    var parent = mapview || root.document.getElementById('mapview') || root.document.body;
    parent.appendChild(host);
    return host;
  }

  function render(info, opts) {
    if (!root.document) return;
    var host = ensureHost(opts && opts.mapview);
    var html = noteHtml(info, opts);
    if (!html) {
      host.hidden = true;
      host.innerHTML = '';
      return;
    }
    host.hidden = false;
    host.innerHTML = html;
    var more = host.querySelector('.unplaced-more');
    if (more && root.matchMedia && root.matchMedia('(min-width:561px)').matches) more.open = true;
  }

  function californiaHref(scope) {
    var q = ['tab=raw'];
    if (scope && scope.county) q.push('county=' + encodeURIComponent(scope.county));
    else if (scope && scope.region) q.push('region=' + encodeURIComponent(scope.region));
    return '?' + q.join('&');
  }

  function mountCalifornia(sum, scope, countyRegion, regionLabel) {
    scope = scope || {};
    var info = fromCountySummary(sum, {
      county: scope.county || null,
      region: scope.county ? null : (scope.region || null),
      countyRegion: countyRegion || {},
      regionLabel: scope.region && regionLabel ? regionLabel(scope.region) : (scope.county ? null : 'California')
    });
    render(info, {
      href: californiaHref(scope),
      linkText: scope.county ? 'See this county in Source Data' : 'See the sources'
    });
  }

  function mountState(doc, opts) {
    opts = opts || {};
    var info = fromStateDoc(doc, opts);
    render(info, {
      href: opts.href || '?tab=raw',
      linkText: opts.linkText || 'See the sources'
    });
  }

  function reasonFromColumns(row) {
    /* Used by the county-summary generator notes and tests. */
    if (row && row.mapped) return 'mapped';
    var lq = String((row && row.loc_quality) || '').toLowerCase();
    var land = String((row && row.land_type) || '').toLowerCase();
    var source = String((row && row.source) || '');
    if (lq === 'unmapped-countywide' || NO_LOCATION_LAND[land] || PUR_IDS[source]) return 'no_location';
    return 'unmatched';
  }

  root.UnplacedNote = {
    fmtInt: fmtInt,
    fmtLbs: fmtLbs,
    hideWhenZero: hideWhenZero,
    unplacedCount: unplacedCount,
    lbsFromAmounts: lbsFromAmounts,
    classifyCounty: classifyCounty,
    fromCounty: fromCounty,
    fromCountySummary: fromCountySummary,
    fromStateDoc: fromStateDoc,
    leadText: leadText,
    reasonSentence: reasonSentence,
    reasonLines: reasonLines,
    noteHtml: noteHtml,
    render: render,
    mountCalifornia: mountCalifornia,
    mountState: mountState,
    reasonFromColumns: reasonFromColumns
  };
})(typeof window !== 'undefined' ? window : globalThis);
