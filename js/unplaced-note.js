/* Map badge for records the site holds that are not drawn.
   Figures come from data/county_summary.json and data/state_unplaced.json.
   Nothing is estimated. A missing pound figure is shown as pounds not reported. */
(function (root) {
  'use strict';

  function fmtInt(n) {
    var x = Math.round(+n || 0);
    var sign = x < 0 ? '-' : '';
    return sign + String(Math.abs(x)).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
  }

  function fmtLbs(n) {
    if (n == null || n === '' || !isFinite(+n)) return 'pounds not reported';
    return (+n).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + ' lb';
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

  function bucket(rows, lbs) {
    return { rows: +rows || 0, lbs: lbs == null || lbs === '' ? null : +lbs };
  }

  function reasonBucket(src, key) {
    var b = src && src[key];
    if (!b) return bucket(0, null);
    if (typeof b === 'number') return bucket(b, null);
    return bucket(b.rows, b.lbs);
  }

  function detailFromCounty(c) {
    if (!c) return null;
    var d = c.unplaced_detail;
    if (d) {
      return {
        total: bucket(d.total && d.total.rows, d.total && d.total.lbs),
        placed: bucket(d.placed && d.placed.rows, d.placed && d.placed.lbs),
        unplaced: bucket(d.unplaced && d.unplaced.rows, d.unplaced && d.unplaced.lbs),
        held_rows: +d.held_rows || +c.held_rows || 0,
        reasons: {
          no_location: reasonBucket(d.unplaced_by_reason, 'no_location'),
          unmatched: reasonBucket(d.unplaced_by_reason, 'unmatched'),
          held: reasonBucket(d.unplaced_by_reason, 'held')
        },
        useTypes: (d.unplaced_by_use_type || []).map(function (u) {
          return { label: u.label || u.use_type, rows: +u.rows || 0, lbs: u.lbs == null ? null : +u.lbs };
        }),
        publicOperators: (d.unplaced_public_operators || []).map(function (o) {
          return { name: o.name, rows: +o.rows || 0, lbs: o.lbs == null ? null : +o.lbs };
        }),
        privateOperators: d.unplaced_operator_groups && d.unplaced_operator_groups.private_operators
          ? +d.unplaced_operator_groups.private_operators.rows || 0 : 0
      };
    }
    var unplaced = unplacedCount(c.rows, c.mapped, c.held_rows);
    var lbs = c.unmapped_lbs != null ? +c.unmapped_lbs : lbsFromAmounts(c.unmapped_amounts);
    return {
      total: bucket(c.rows, null),
      placed: bucket(c.mapped, null),
      unplaced: bucket(unplaced, lbs),
      held_rows: +c.held_rows || 0,
      reasons: {
        no_location: reasonBucket(c.unplaced_reasons, 'no_location'),
        unmatched: reasonBucket(c.unplaced_reasons, 'unmatched'),
        held: bucket(c.held_rows, null)
      },
      useTypes: [],
      publicOperators: [],
      privateOperators: 0
    };
  }

  function addBucket(a, b) {
    a.rows += b.rows || 0;
    if (a.lbs == null || b.lbs == null) a.lbs = (a.rows && b.rows && (a.lbs == null || b.lbs == null) && a._missing) ? null : a.lbs;
    return a;
  }

  function mergeDetails(list) {
    var total = { rows: 0, lbs: 0, missing: false };
    var placed = { rows: 0, lbs: 0, missing: false };
    var unplaced = { rows: 0, lbs: 0, missing: false };
    var reasons = {
      no_location: { rows: 0, lbs: 0, missing: false },
      unmatched: { rows: 0, lbs: 0, missing: false },
      held: { rows: 0, lbs: 0, missing: false }
    };
    var use = {}, ops = {}, priv = 0, held = 0;
    function add(dst, src) {
      dst.rows += src.rows || 0;
      if (src.lbs == null) dst.missing = true;
      else dst.lbs += src.lbs;
    }
    (list || []).forEach(function (d) {
      if (!d) return;
      add(total, d.total);
      add(placed, d.placed);
      add(unplaced, d.unplaced);
      add(reasons.no_location, d.reasons.no_location);
      add(reasons.unmatched, d.reasons.unmatched);
      add(reasons.held, d.reasons.held);
      held += d.held_rows || 0;
      priv += d.privateOperators || 0;
      (d.useTypes || []).forEach(function (u) {
        var cur = use[u.label] || { label: u.label, rows: 0, lbs: 0, missing: false };
        cur.rows += u.rows || 0;
        if (u.lbs == null) cur.missing = true;
        else cur.lbs += u.lbs;
        use[u.label] = cur;
      });
      (d.publicOperators || []).forEach(function (o) {
        var cur = ops[o.name] || { name: o.name, rows: 0, lbs: 0, missing: false };
        cur.rows += o.rows || 0;
        if (o.lbs == null) cur.missing = true;
        else cur.lbs += o.lbs;
        ops[o.name] = cur;
      });
    });
    function fin(x) { return { rows: x.rows, lbs: x.missing ? null : x.lbs }; }
    return {
      total: fin(total),
      placed: fin(placed),
      unplaced: fin(unplaced),
      held_rows: held,
      reasons: {
        no_location: fin(reasons.no_location),
        unmatched: fin(reasons.unmatched),
        held: fin(reasons.held)
      },
      useTypes: Object.keys(use).map(function (k) {
        return { label: k, rows: use[k].rows, lbs: use[k].missing ? null : use[k].lbs };
      }).sort(function (a, b) { return b.rows - a.rows; }),
      publicOperators: Object.keys(ops).map(function (k) {
        return { name: k, rows: ops[k].rows, lbs: ops[k].missing ? null : ops[k].lbs };
      }).sort(function (a, b) { return b.rows - a.rows; }),
      privateOperators: priv
    };
  }

  function fromCounty(c, placeName) {
    var d = detailFromCounty(c);
    if (!d || hideWhenZero((d.unplaced.rows || 0) + (d.held_rows || 0))) return null;
    d.place = placeName || '';
    d.unplacedRows = (d.unplaced.rows || 0) + (d.held_rows || 0);
    return d;
  }

  function fromCountySummary(sum, scope) {
    if (!sum || !sum.counties) return null;
    scope = scope || {};
    if (scope.county) return fromCounty(sum.counties[scope.county], scope.county + ' County');
    if (!scope.region && sum.unplaced_detail_statewide) {
      var fake = { unplaced_detail: sum.unplaced_detail_statewide, held_rows: sum.unplaced_detail_statewide.held_rows };
      return fromCounty(fake, 'California');
    }
    var names = Object.keys(sum.counties);
    if (scope.region) {
      names = names.filter(function (n) {
        var c = sum.counties[n];
        return (scope.countyRegion && scope.countyRegion[n] === scope.region) || (c && c.region === scope.region);
      });
    }
    var merged = mergeDetails(names.map(function (n) { return detailFromCounty(sum.counties[n]); }));
    if (hideWhenZero((merged.unplaced.rows || 0) + (merged.held_rows || 0))) return null;
    merged.place = scope.regionLabel || scope.region || 'California';
    merged.unplacedRows = (merged.unplaced.rows || 0) + (merged.held_rows || 0);
    return merged;
  }

  function fromStateDetail(doc, opts) {
    opts = opts || {};
    if (!doc) return null;
    var unplacedRows = doc.unplaced && doc.unplaced.rows != null ? +doc.unplaced.rows : unplacedCount(doc.rows, doc.mapped || doc.placed, 0);
    if (hideWhenZero(unplacedRows)) return null;
    var reasons = doc.unplaced_by_reason || {};
    return {
      place: opts.place || '',
      total: bucket(doc.total && doc.total.rows, doc.total && doc.total.lbs),
      placed: bucket(doc.placed && doc.placed.rows, doc.placed && doc.placed.lbs),
      unplaced: bucket(unplacedRows, doc.unplaced && doc.unplaced.lbs),
      unplacedRows: unplacedRows,
      held_rows: 0,
      reasons: {
        no_location: reasonBucket(reasons, 'no_location'),
        unmatched: reasonBucket(reasons, 'unmatched'),
        held: bucket(0, null)
      },
      useTypes: (doc.unplaced_by_use_type || []).map(function (u) {
        return { label: u.label || u.use_type, rows: +u.rows || 0, lbs: u.lbs == null ? null : +u.lbs };
      }),
      publicOperators: (doc.unplaced_public_operators || []).map(function (o) {
        return { name: o.name, rows: +o.rows || 0, lbs: o.lbs == null ? null : +o.lbs };
      }),
      privateOperators: doc.unplaced_operator_groups && doc.unplaced_operator_groups.private_operators
        ? +doc.unplaced_operator_groups.private_operators.rows || 0 : 0,
      countyNote: opts.countyNote || ''
    };
  }

  function fromStateDoc(doc, opts) {
    opts = opts || {};
    var rows = 0, mapped = 0;
    ((doc && doc.sources) || []).forEach(function (s) {
      rows += +s.rows || 0;
      mapped += +s.mapped || 0;
    });
    var unplaced = unplacedCount(rows, mapped, 0);
    if (hideWhenZero(unplaced)) return null;
    return {
      place: opts.place || '',
      total: bucket(rows, null),
      placed: bucket(mapped, null),
      unplaced: bucket(unplaced, null),
      unplacedRows: unplaced,
      held_rows: 0,
      reasons: { no_location: bucket(0, null), unmatched: bucket(unplaced, null), held: bucket(0, null) },
      useTypes: [],
      publicOperators: [],
      privateOperators: 0,
      countyNote: opts.countyNote || ''
    };
  }

  function leadText(info) {
    if (!info || hideWhenZero(info.unplacedRows || (info.unplaced && info.unplaced.rows))) return '';
    var n = info.unplacedRows || info.unplaced.rows;
    return fmtInt(n) + ' not on the map';
  }

  function line(label, rows, lbs) {
    return label + ': ' + fmtInt(rows) + ' records, ' + fmtLbs(lbs);
  }

  function esc(v) {
    return String(v == null ? '' : v).replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
    });
  }

  function popoverHtml(info, opts) {
    opts = opts || {};
    if (!info) return '';
    var href = opts.href || '?tab=raw';
    var linkText = opts.linkText || 'See the sources';
    var h = '<div class="unplaced-pop" role="dialog" aria-label="Records not on the map">';
    h += '<p class="unplaced-pop-title">' + esc(info.place || 'This area') + '</p>';
    h += '<p>' + esc(line('Total', info.total.rows, info.total.lbs)) + '</p>';
    h += '<p>' + esc(line('Placed on the map', info.placed.rows, info.placed.lbs)) + '</p>';
    h += '<p>' + esc(line('Not placed', info.unplaced.rows, info.unplaced.lbs)) + '</p>';
    h += '<p class="unplaced-pop-h">Why records are not placed</p><ul>';
    if (info.reasons.no_location.rows) h += '<li>' + esc(line('No field location reported', info.reasons.no_location.rows, info.reasons.no_location.lbs)) + '</li>';
    if (info.reasons.unmatched.rows) h += '<li>' + esc(line('Location not matched yet', info.reasons.unmatched.rows, info.reasons.unmatched.lbs)) + '</li>';
    if (info.reasons.held.rows || info.held_rows) h += '<li>' + esc(line('Held', info.reasons.held.rows || info.held_rows, info.reasons.held.lbs)) + '</li>';
    h += '</ul>';
    if (info.useTypes && info.useTypes.length) {
      h += '<p class="unplaced-pop-h">Not placed, by use type</p><ul>';
      info.useTypes.forEach(function (u) {
        h += '<li>' + esc(line(u.label, u.rows, u.lbs)) + '</li>';
      });
      h += '</ul>';
    }
    if ((info.publicOperators && info.publicOperators.length) || info.privateOperators) {
      h += '<p class="unplaced-pop-h">Public operators on records that are not placed</p><ul>';
      (info.publicOperators || []).slice(0, 12).forEach(function (o) {
        h += '<li>' + esc(o.name) + ': ' + esc(fmtInt(o.rows)) + ' records, ' + esc(fmtLbs(o.lbs)) + '</li>';
      });
      if (info.privateOperators) h += '<li>' + esc(fmtInt(info.privateOperators)) + ' records from private operators, not named here.</li>';
      h += '</ul>';
    }
    if (info.countyNote) h += '<p class="unplaced-extra">' + esc(info.countyNote) + '</p>';
    h += '<p><a href="' + esc(href) + '">' + esc(linkText) + '</a></p></div>';
    return h;
  }

  function noteHtml(info, opts) {
    if (!info || hideWhenZero(info.unplacedRows || (info.unplaced && info.unplaced.rows))) return '';
    return '<button type="button" class="unplaced-badge" aria-expanded="false" aria-haspopup="dialog">' +
      esc(leadText(info)) + '</button>' + popoverHtml(info, opts);
  }

  var openHost = null;

  function closePopover(host) {
    if (!host) return;
    var pop = host.querySelector('.unplaced-pop');
    var btn = host.querySelector('.unplaced-badge');
    if (pop) pop.hidden = true;
    if (btn) btn.setAttribute('aria-expanded', 'false');
    if (openHost === host) openHost = null;
  }

  function openPopover(host) {
    if (!host) return;
    if (openHost && openHost !== host) closePopover(openHost);
    var pop = host.querySelector('.unplaced-pop');
    var btn = host.querySelector('.unplaced-badge');
    if (pop) pop.hidden = false;
    if (btn) btn.setAttribute('aria-expanded', 'true');
    openHost = host;
  }

  function bindHost(host) {
    if (!host || host._unplacedBound) return;
    host._unplacedBound = true;
    host.addEventListener('click', function (e) {
      var btn = e.target.closest && e.target.closest('.unplaced-badge');
      if (!btn) return;
      var pop = host.querySelector('.unplaced-pop');
      if (pop && !pop.hidden) closePopover(host);
      else openPopover(host);
    });
    host.addEventListener('mouseenter', function () {
      if (root.matchMedia && root.matchMedia('(hover:hover)').matches) openPopover(host);
    });
    host.addEventListener('mouseleave', function () {
      if (root.matchMedia && root.matchMedia('(hover:hover)').matches) closePopover(host);
    });
    host.addEventListener('focusin', function (e) {
      if (e.target && e.target.matches && e.target.matches(':focus-visible')) openPopover(host);
    });
    host.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') {
        closePopover(host);
        var btn = host.querySelector('.unplaced-badge');
        if (btn) btn.focus();
      }
    });
  }

  if (root.document) {
    root.document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && openHost) closePopover(openHost);
    });
  }

  function ensureHost(mapview) {
    var host = root.document.getElementById('unplacedNote');
    if (host) return host;
    host = root.document.createElement('aside');
    host.id = 'unplacedNote';
    host.className = 'unplaced-note';
    host.hidden = true;
    var parent = mapview || root.document.getElementById('mapview') || root.document.body;
    parent.appendChild(host);
    return host;
  }

  function render(info, opts) {
    if (!root.document) return;
    var host = ensureHost(opts && opts.mapview);
    var html = noteHtml(info, opts);
    closePopover(host);
    if (!html) {
      host.hidden = true;
      host.innerHTML = '';
      return;
    }
    host.hidden = false;
    host.innerHTML = html;
    var pop = host.querySelector('.unplaced-pop');
    if (pop) pop.hidden = true;
    bindHost(host);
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

  function mountState(detail, opts) {
    opts = opts || {};
    var info = detail && detail.unplaced && detail.unplaced.rows != null
      ? fromStateDetail(detail, opts)
      : fromStateDoc(detail, opts);
    render(info, {
      href: opts.href || '?tab=raw',
      linkText: opts.linkText || 'See the sources'
    });
  }

  root.UnplacedNote = {
    fmtInt: fmtInt,
    fmtLbs: fmtLbs,
    hideWhenZero: hideWhenZero,
    unplacedCount: unplacedCount,
    lbsFromAmounts: lbsFromAmounts,
    fromCounty: fromCounty,
    fromCountySummary: fromCountySummary,
    fromStateDetail: fromStateDetail,
    fromStateDoc: fromStateDoc,
    leadText: leadText,
    noteHtml: noteHtml,
    popoverHtml: popoverHtml,
    render: render,
    mountCalifornia: mountCalifornia,
    mountState: mountState
  };
})(typeof window !== 'undefined' ? window : globalThis);
