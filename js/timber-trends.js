/* California timberland pesticide-use table.
   Built from PUR site code 30000. Private individuals are grouped as
   Private landowners. Operators with no published name are Unknown. */
(function (root) {
  var cache = null;

  function esc(value) {
    return String(value == null ? '' : value)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }

  function parseCsv(text) {
    var rows = [];
    var i = 0, field = '', row = [], inQ = false;
    while (i < text.length) {
      var ch = text.charAt(i);
      if (inQ) {
        if (ch === '"') {
          if (text.charAt(i + 1) === '"') { field += '"'; i += 2; continue; }
          inQ = false; i++; continue;
        }
        field += ch; i++; continue;
      }
      if (ch === '"') { inQ = true; i++; continue; }
      if (ch === ',') { row.push(field); field = ''; i++; continue; }
      if (ch === '\n' || ch === '\r') {
        if (ch === '\r' && text.charAt(i + 1) === '\n') i++;
        row.push(field); field = '';
        if (row.length > 1 || row[0]) rows.push(row);
        row = []; i++; continue;
      }
      field += ch; i++;
    }
    if (field || row.length) { row.push(field); rows.push(row); }
    if (!rows.length) return [];
    var header = rows[0];
    return rows.slice(1).map(function (cols) {
      var obj = {};
      header.forEach(function (h, idx) { obj[h] = cols[idx]; });
      obj.pounds = +obj.pounds || 0;
      obj.applications = +obj.applications || 0;
      obj.held_out_records = +obj.held_out_records || 0;
      obj.year = +obj.year || obj.year;
      return obj;
    });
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
      view: String(q.view || '').toLowerCase(),
      county: q.county || q.timberCounty || '',
      company: q.company || '',
      watershed: q.watershed || q.huc || '',
      year: q.year || '',
      chemical: q.chemical || ''
    };
  }

  function deepLink(filters) {
    filters = filters || {};
    var params = ['tab=data', 'view=timber'];
    if (filters.county) params.push('county=' + encodeURIComponent(filters.county));
    if (filters.company) params.push('company=' + encodeURIComponent(filters.company));
    if (filters.watershed) params.push('watershed=' + encodeURIComponent(filters.watershed));
    if (filters.year) params.push('year=' + encodeURIComponent(filters.year));
    return '/?' + params.join('&');
  }

  function load() {
    if (cache) return Promise.resolve(cache);
    return Promise.all([
      fetch('data/timberland/trends.csv', { cache: 'force-cache' }).then(function (r) { if (!r.ok) throw new Error('timber'); return r.text(); }),
      fetch('data/timberland/summary.json', { cache: 'force-cache' }).then(function (r) { return r.ok ? r.json() : {}; })
    ]).then(function (pair) {
      cache = { rows: parseCsv(pair[0]), summary: pair[1] || {} };
      return cache;
    });
  }

  function matches(row, filters) {
    if (filters.county && String(row.county).toLowerCase() !== String(filters.county).toLowerCase()) return false;
    if (filters.company && String(row.company).toLowerCase().indexOf(String(filters.company).toLowerCase()) < 0) return false;
    if (filters.year && String(row.year) !== String(filters.year)) return false;
    if (filters.chemical && String(row.chemical).toLowerCase().indexOf(String(filters.chemical).toLowerCase()) < 0) return false;
    if (filters.watershed) {
      var w = String(filters.watershed).toLowerCase();
      var hay = (String(row.huc12) + ' ' + String(row.watershed)).toLowerCase();
      if (hay.indexOf(w) < 0) return false;
    }
    return true;
  }

  function unique(rows, key) {
    var seen = {}, out = [];
    rows.forEach(function (r) {
      var v = r[key];
      if (v && !seen[v]) { seen[v] = 1; out.push(v); }
    });
    return out.sort();
  }

  function toCsv(rows) {
    var header = ['year', 'county', 'company', 'chemical', 'huc12', 'watershed', 'pounds', 'applications'];
    var lines = [header.join(',')];
    rows.forEach(function (r) {
      lines.push(header.map(function (h) {
        var v = r[h] == null ? '' : String(r[h]);
        return /[",\n]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v;
      }).join(','));
    });
    return lines.join('\n');
  }

  function yearSummary(rows) {
    var by = {};
    rows.forEach(function (r) {
      var rec = by[r.year] || { pounds: 0, applications: 0 };
      rec.pounds += r.pounds;
      rec.applications += r.applications;
      by[r.year] = rec;
    });
    var years = Object.keys(by).sort();
    if (!years.length) return '';
    var html = '<table><thead><tr><th>Year</th><th>Pounds</th><th>Chemical uses</th></tr></thead><tbody>';
    years.forEach(function (year) {
      html += '<tr><td>' + esc(year) + '</td><td>' + Math.round(by[year].pounds).toLocaleString() + '</td><td>' + by[year].applications.toLocaleString() + '</td></tr>';
    });
    return html + '</tbody></table><p class="note">Each ingredient is listed on its own row, so a tank mix counts once under each chemical.</p>';
  }

  function render(card, data, filters) {
    var rows = data.rows.filter(function (r) { return matches(r, filters); });
    rows.sort(function (a, b) { return b.pounds - a.pounds; });
    var shown = rows.slice(0, 250);
    var lbs = rows.reduce(function (s, r) { return s + r.pounds; }, 0);
    var summary = data.summary || {};
    var html = '<h2>California timberland pesticide use</h2>';
    html += '<p class="sub">Annual PUR records with site code 30000, Forest, timberland. Placed by survey section into USGS watersheds. Years 2020–2025. 2025 was released on a records request and is not yet in the published annual archive.</p>';
    html += '<p class="note">Private individuals, couples, family trusts, and care-of personal names are grouped as <b>Private landowners</b>. Operators with no published name are <b>Unknown</b>. ';
    if (summary.unknown_share_of_lbs != null) {
      html += 'Unknown operators account for ' + (Math.round(summary.unknown_share_of_lbs * 1000) / 10) + '% of timberland pounds in this table. ';
    }
    html += 'Each ingredient’s pounds are listed under that ingredient. Extreme records are held out of these totals and listed in <a href="data/timberland/flagged_records.json">flagged records</a>.</p>';
    html += '<div class="timber-filters" style="display:flex;flex-wrap:wrap;gap:8px;margin:8px 0">';
    html += select('timberCounty', 'County', unique(data.rows, 'county'), filters.county);
    html += select('timberYear', 'Year', unique(data.rows, 'year'), filters.year);
    html += '<input id="timberCompany" placeholder="Company" value="' + esc(filters.company || '') + '" style="min-width:140px">';
    html += '<input id="timberWatershed" placeholder="Watershed or HUC" value="' + esc(filters.watershed || '') + '" style="min-width:160px">';
    html += '<input id="timberChemical" placeholder="Chemical" value="' + esc(filters.chemical || '') + '" style="min-width:120px">';
    html += '<button type="button" id="timberApply">Filter</button>';
    html += '<button type="button" id="timberDownload">Download CSV</button>';
    html += '</div>';
    html += '<h3>By year for this filter</h3>' + yearSummary(rows);
    html += '<p>' + Math.round(lbs).toLocaleString() + ' lb · ' + rows.length.toLocaleString() + ' rows';
    html += ' · <a href="' + deepLink(filters) + '">Share this filter</a></p>';
    html += '<div style="overflow:auto;max-height:420px"><table><thead><tr><th>Year</th><th>County</th><th>Company</th><th>Chemical</th><th>Watershed</th><th>Pounds</th><th>Chemical uses</th></tr></thead><tbody>';
    shown.forEach(function (r) {
      html += '<tr><td>' + esc(r.year) + '</td><td>' + esc(r.county) + '</td><td>' + esc(r.company) + '</td><td>' + esc(r.chemical) + '</td><td>' + esc(r.watershed) + '<br><span style="color:#666">' + esc(r.huc12) + '</span></td><td>' + (Math.round(r.pounds * 10) / 10).toLocaleString();
      if (r.held_out_records) html += '<br><span style="color:#8a4b08;font-size:11px">Held-out extreme records in this county and year are excluded.</span>';
      html += '</td><td>' + r.applications.toLocaleString() + '</td></tr>';
    });
    html += '</tbody></table></div>';
    if (rows.length > shown.length) html += '<p class="note">Showing the first 250 rows of this filter. Download the CSV for the full set.</p>';
    card.innerHTML = html;
    card.querySelector('#timberApply').onclick = function () {
      var next = {
        county: card.querySelector('#timberCounty').value,
        year: card.querySelector('#timberYear').value,
        company: card.querySelector('#timberCompany').value,
        watershed: card.querySelector('#timberWatershed').value,
        chemical: card.querySelector('#timberChemical').value
      };
      if (root.history && root.history.replaceState) root.history.replaceState(null, '', deepLink(next));
      render(card, data, next);
    };
    card.querySelector('#timberDownload').onclick = function () {
      var blob = new Blob([toCsv(rows)], { type: 'text/csv' });
      var a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = 'timberland-trends.csv';
      a.click();
    };
  }

  function select(id, label, values, current) {
    var html = '<label>' + esc(label) + ' <select id="' + id + '"><option value="">All</option>';
    values.forEach(function (v) {
      html += '<option value="' + esc(v) + '"' + (String(v) === String(current || '') ? ' selected' : '') + '>' + esc(v) + '</option>';
    });
    return html + '</select></label>';
  }

  function mount(wrap) {
    if (!wrap) return Promise.resolve();
    var card = wrap.querySelector('#timberTrendsCard');
    if (!card) {
      card = document.createElement('div');
      card.className = 'card';
      card.id = 'timberTrendsCard';
      wrap.appendChild(card);
    }
    card.innerHTML = '<p style="color:#777">Loading timberland trends…</p>';
    var filters = parseQuery(root.location && root.location.search);
    return load().then(function (data) {
      render(card, data, filters);
      if (filters.view === 'timber') card.scrollIntoView({ block: 'start' });
    }).catch(function () {
      card.innerHTML = '<h2>California timberland pesticide use</h2><p>The timberland table could not be loaded.</p>';
    });
  }

  root.TimberTrends = {
    parseCsv: parseCsv,
    parseQuery: parseQuery,
    deepLink: deepLink,
    matches: matches,
    toCsv: toCsv,
    load: load,
    mount: mount,
    yearSummary: yearSummary
  };
})(typeof window !== 'undefined' ? window : this);
