/* Planned herbicide use from timber notices of intent and California Forest Improvement
   Program plans. These records describe plans, not confirmed applications, and are never
   added to map totals. Drawing uses DOM markers (hollow dashed diamonds), never a second
   canvas, so clicks on the round spray dots keep working.
   Data: data/planned_use/planned_use.geojson. A missing file leaves the layer empty. */
(function (root) {
  var DATA_URL = 'data/planned_use/planned_use.geojson';
  var LAYER_LABEL = '&#9671; Planned use &mdash; timber and forest plans';
  var MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  var cached = null;

  var KIND = {
    THP: 'Timber harvest plan',
    emergency_notice: 'Emergency notice',
    NTMP: 'Nonindustrial timber management plan',
    CFIP: 'California Forest Improvement Program plan'
  };
  var BASIS = {
    per_plan_from_spreadsheet_N06: 'Listed for this plan',
    notice_wide_union_of_per_plan_table: 'Notice-wide: every chemical named in that notice, not matched to this plan alone',
    notice_wide_candidates_under_consideration: 'Under consideration: chemicals the notice says may be used',
    district_wide_list: 'District-wide list from the notice, not matched to this plan alone',
    inherited_from_amended_notice_N20: 'Notice-wide list carried over from the earlier notice this addendum amends',
    notice_wide_as_stated: 'Notice-wide, as stated in the notice'
  };
  var HARVEST_STATUS = {
    Approved: 'Approved',
    Completed: 'Completed',
    'Completed Unlogged': 'Completed, unlogged',
    'Completed Withdrawn': 'Completed, withdrawn'
  };

  function esc(value) {
    return String(value == null ? '' : value)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }

  function present(value) {
    if (value == null || value === '') return false;
    if (Array.isArray(value)) return value.length > 0;
    return true;
  }

  function dayText(iso) {
    var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(iso || ''));
    return m && MONTHS[+m[2] - 1] ? MONTHS[+m[2] - 1] + ' ' + (+m[3]) + ', ' + m[1] : '';
  }

  function acresText(n) {
    var x = +n;
    if (!isFinite(x)) return '';
    return x.toLocaleString('en-US', { maximumFractionDigits: 2 });
  }

  function kindLabel(kind) {
    return KIND[kind] || '';
  }

  function listedFromSections(p) {
    return p.plan_kind === 'emergency_notice' || p.plan_kind === 'NTMP' ||
      p.location_method === 'plss_listed_sections_centroid' ||
      p.location_method === 'plss_listed_sections_centroid_coarsened_for_privacy';
  }

  function locationText(p) {
    if (p.plan_kind === 'emergency_notice' || p.plan_kind === 'NTMP') {
      return 'Approximate: centre of the land-survey sections listed in the notice. Located from those listed sections, not from a CAL FIRE timber harvest plan match.';
    }
    if (p.location_method === 'calfire_thp_match') {
      return 'CAL FIRE timber harvest plan match (a point inside the plan area).';
    }
    if (p.location_method === 'source_coordinates') {
      return 'Coordinates stated in the source document.';
    }
    if (p.location_method === 'plss_listed_sections_centroid_coarsened_for_privacy') {
      return 'Approximate: centre of the land-survey sections listed in the plan. The exact spot is withheld for privacy.';
    }
    if (p.location_method === 'plss_listed_sections_centroid') {
      return 'Approximate: centre of the land-survey sections listed in the plan.';
    }
    return present(p.location_note) ? String(p.location_note) : '';
  }

  function noticeStatus(n) {
    var roles = (n.listed_in || []).map(function (x) { return x && x.role; });
    var bits = [];
    if (roles.indexOf('original') >= 0) bits.push('original notice');
    if (roles.indexOf('addendum') >= 0) bits.push('added in an addendum');
    if (roles.indexOf('amendment') >= 0) bits.push('listed in an amendment');
    if (roles.indexOf('revised_spreadsheet_version') >= 0) bits.push('updated in a later spreadsheet version of the notice');
    if (n.amended) bits.push('this notice was amended');
    return bits.join('; ');
  }

  function noticeBlock(n, timber, operators) {
    var bits = [];
    var year = n.year != null && n.year !== '' ? String(n.year) : '';
    var date = dayText(n.letter_date);
    var head = timber ? 'Notice of intent' : 'Plan record';
    if (year) head += ', ' + year;
    if (date) head += ' (letter dated ' + date + ')';
    bits.push('<b>' + esc(head) + '</b>');
    var status = noticeStatus(n);
    if (status) bits.push(esc(status.charAt(0).toUpperCase() + status.slice(1)));
    var sameOperator = present(n.operator) && Array.isArray(operators) && operators.length === 1 && operators[0] === n.operator;
    if (present(n.operator) && !sameOperator) bits.push('Operator on this notice: ' + esc(n.operator));
    if (present(n.chemicals)) {
      bits.push('Chemicals: ' + n.chemicals.map(esc).join(', '));
      var basis = BASIS[n.chemicals_basis];
      if (basis) bits.push('<span style="color:#666">' + esc(basis) + '</span>');
    }
    return bits.join('<br>');
  }

  function popupHtml(feature) {
    var p = (feature && feature.properties) ? feature.properties : (feature || {});
    var timber = p.category === 'timber' || p.plan_kind === 'THP' || p.plan_kind === 'emergency_notice' || p.plan_kind === 'NTMP';
    var html = '<div style="font-size:13px;line-height:1.45">';
    html += '<div style="font-weight:bold;color:#6a1b9a;margin-bottom:6px">Planned use, not a confirmed application</div>';

    var kind = kindLabel(p.plan_kind);
    var title = kind ? esc(kind) : '';
    if (present(p.doc_id)) title += (title ? ' &middot; ' : '') + esc(p.doc_id);
    if (title) html += '<b>' + title + '</b>';
    if (present(p.name)) html += (title ? '<br>' : '') + '<b>' + esc(p.name) + '</b>';
    if (present(p.county)) html += '<br>' + esc(p.county) + ' County';

    if (present(p.operators)) html += '<br>Operator: ' + p.operators.map(esc).join('; ');
    if (present(p.timber_owner)) html += '<br>Timber owner: ' + esc(p.timber_owner);

    var notices = Array.isArray(p.notices) ? p.notices : [];
    if (notices.length) {
      html += '<br><br><b>' + (timber ? 'Notices of intent' : 'Plan records') + '</b>';
      notices.forEach(function (n) { html += '<div style="margin-top:6px">' + noticeBlock(n || {}, timber, p.operators) + '</div>'; });
    }

    if (present(p.practice)) {
      var practice = Array.isArray(p.practice) ? p.practice : [p.practice];
      html += '<div style="margin-top:8px">Practice: ' + practice.map(esc).join('; ') + '</div>';
    }

    if (p.plan_acres != null && p.plan_acres !== '' && present(p.plan_acres_label)) {
      var acres = acresText(p.plan_acres);
      if (acres) html += '<div style="margin-top:8px">' + acres + ' acres &mdash; ' + esc(p.plan_acres_label) + '</div>';
    }

    if (present(p.thp_plan_status)) {
      html += '<br>CAL FIRE harvest plan status: ' + esc(HARVEST_STATUS[p.thp_plan_status] || p.thp_plan_status);
    }

    if (present(p.same_property_plan_id)) {
      html += '<br>Another Forest Improvement Program plan on this map covers the same property.';
    }

    var loc = locationText(p);
    if (loc) {
      html += '<div style="margin-top:8px">' + esc(loc);
      if (present(p.confidence)) html += ' Location confidence: ' + esc(p.confidence) + '.';
      html += '</div>';
    } else if (present(p.confidence)) {
      html += '<div style="margin-top:8px">Location confidence: ' + esc(p.confidence) + '.</div>';
    }

    html += '<div style="margin-top:8px;font-size:11px;color:#666">Source: Central Valley Regional Water Quality Control Board';
    if (p.location_method === 'calfire_thp_match' && p.plan_kind === 'THP') {
      html += '; location from the CAL FIRE timber harvest plan layer';
    }
    html += '. Not counted in the map&rsquo;s application totals.</div></div>';
    return html;
  }

  function swatch(size) {
    var s = size || 14;
    return '<span class="plannedpin" style="display:inline-block;box-sizing:border-box;width:' + s + 'px;height:' + s +
      'px;transform:rotate(45deg);border:2px dashed #6a1b9a;background:transparent;box-shadow:0 0 0 1px #fff,0 0 3px #fff;vertical-align:middle"></span>';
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

  function load() {
    if (cached) return Promise.resolve(cached);
    return fetch(DATA_URL, { cache: 'no-store' })
      .then(function (r) { if (!r.ok) throw new Error('planned_use ' + r.status); return r.json(); })
      .then(function (j) { cached = j; return j; });
  }

  function fill(group, map) {
    var L = root.L;
    if (!L || !group) return Promise.resolve(group);
    return load().then(function (d) {
      if (!d || !d.features || (map && !map.hasLayer(group))) return group;
      group.clearLayers();
      d.features.forEach(function (f) {
        var c = f && f.geometry && f.geometry.coordinates;
        if (!c || c.length < 2) return;
        var p = f.properties || {};
        var title = 'Planned use, not a confirmed application';
        var kind = kindLabel(p.plan_kind);
        if (kind) title += ': ' + kind;
        if (p.name) title += ' — ' + p.name;
        L.marker([c[1], c[0]], {
          title: title,
          alt: title,
          icon: L.divIcon({
            className: 'plannedpin-wrap',
            html: swatch(14),
            iconSize: [20, 20],
            iconAnchor: [10, 10],
            popupAnchor: [0, -10]
          })
        }).bindPopup(popupHtml(f), popupOpts()).addTo(group);
      });
      return group;
    }).catch(function () { return group; });
  }

  root.PlannedUse = {
    DATA_URL: DATA_URL,
    LAYER_LABEL: LAYER_LABEL,
    load: load,
    fill: fill,
    popupHtml: popupHtml,
    swatch: swatch,
    locationText: locationText,
    listedFromSections: listedFromSections
  };
})(typeof window !== 'undefined' ? window : this);
