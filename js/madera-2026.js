/* Temporary static summary of Madera County 2026 pesticide use reports.
   These figures stay out of map totals, charts, and the new-data log.
   Remove this file, data/madera-2026.json, and the index.html hooks when the map is rebuilt. */
(function (root) {
  var DATA_URL = 'data/madera-2026.json';
  var cached = null;
  var pending = null;
  var pendingReveal = false;
  var renderGen = 0;
  var REASON_LABEL = {
    adjuvant_no_active_ingredient: 'adjuvant or spreader lines with no active ingredient',
    no_conversion_available: 'rows with no conversion to pounds',
    withheld_implausible_quantity: 'rows whose amount was withheld because the quantity looked implausible'
  };

  function esc(value) {
    return String(value == null ? '' : value)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }

  function fmt(n) {
    var x = +n;
    if (!isFinite(x)) return '0';
    return x.toLocaleString('en-US');
  }

  function wholeLbs(n) {
    return Math.round(+n || 0).toLocaleString('en-US');
  }

  function share(n) {
    var x = +n;
    if (!isFinite(x)) return '';
    return x.toLocaleString('en-US', { maximumFractionDigits: 1 }) + '%';
  }

  function scope() {
    return root.SCOPE || (typeof SCOPE !== 'undefined' ? SCOPE : null);
  }

  function shouldShow() {
    var s = scope();
    return !!(s && s.county === 'Madera' && !s.place);
  }

  function isEmbed() {
    try {
      return !!(root.document && root.document.documentElement &&
        root.document.documentElement.classList.contains('embed'));
    } catch (e) {
      return false;
    }
  }

  function otherLast(list) {
    var rows = (list || []).slice();
    rows.sort(function (a, b) {
      if (!!a.other === !!b.other) return 0;
      return a.other ? 1 : -1;
    });
    return rows;
  }

  function load() {
    if (cached) return Promise.resolve(cached);
    if (pending) return pending;
    pending = fetch(DATA_URL, { cache: 'force-cache' }).then(function (r) {
      if (!r.ok) throw new Error(DATA_URL);
      return r.json();
    }).then(function (j) {
      cached = j;
      pending = null;
      return j;
    }).catch(function () {
      pending = null;
      return null;
    });
    return pending;
  }

  function reasonText(byReason) {
    if (!byReason) return '';
    return Object.keys(byReason).map(function (key) {
      var label = REASON_LABEL[key] || key.replace(/_/g, ' ');
      return fmt(byReason[key]) + ' ' + label;
    }).join('; ');
  }

  function monthTable(rows) {
    return '<table><thead><tr><th>Month</th><th>Reported use rows</th><th>Pounds</th></tr></thead><tbody>' +
      (rows || []).map(function (row) {
        return '<tr><td>' + esc(row.label) + '</td><td>' + fmt(row.rows) + '</td><td>' + wholeLbs(row.lbs_ai) + '</td></tr>';
      }).join('') + '</tbody></table>';
  }

  function namedTable(rows, nameHeader) {
    return '<table><thead><tr><th>' + esc(nameHeader) + '</th><th>Pounds</th><th>Share</th></tr></thead><tbody>' +
      otherLast(rows).map(function (row) {
        return '<tr><td>' + esc(row.name) + '</td><td>' + wholeLbs(row.lbs_ai) + '</td><td>' + esc(share(row.share_pct)) + '</td></tr>';
      }).join('') + '</tbody></table>';
  }

  function html(d) {
    if (!d) return '';
    var t = d.totals || {};
    var method = d.method || {};
    var caveats = d.caveats || [];
    var h = [];
    h.push('<div class="card" id="madera2026Card">');
    h.push('<h2>' + esc(d.title) + '</h2>');
    h.push('<p class="sub">' + esc(d.source) + '. ' + esc(d.status) + '.</p>');
    h.push('<p class="sub">This summary covers all pesticides reported in Madera County in 2026, including herbicides, insecticides, fungicides, fumigants, and other pesticides.</p>');
    if (caveats.length) {
      h.push('<div class="datedbanner">' + caveats.map(function (c) { return esc(c); }).join(' ') + '</div>');
    }
    h.push('<div class="kpis">');
    h.push('<div class="kpi"><div class="n">' + fmt(t.rows) + '</div><div class="l">Reported use rows</div></div>');
    h.push('<div class="kpi"><div class="n">' + wholeLbs(t.lbs_ai) + ' lb</div><div class="l">Pounds of active ingredient</div></div>');
    h.push('<div class="kpi"><div class="n">' + esc(t.date_start) + ' to ' + esc(t.date_end) + '</div><div class="l">Dates covered</div></div>');
    h.push('<div class="kpi"><div class="n">' + fmt(t.rows_without_amount) + '</div><div class="l">Rows with no amount</div></div>');
    h.push('</div>');
    if (t.rows_without_amount_by_reason) {
      h.push('<p class="note">' + fmt(t.rows_without_amount) + ' reported use rows have no pound amount: ' +
        esc(reasonText(t.rows_without_amount_by_reason)) + '.</p>');
    }
    h.push('<p class="note">This summary always shows all of Madera County\'s 2026 reports. The application-type filter above does not change it. These figures are not added to the mapped totals.</p>');
    h.push('<h3>By month</h3>');
    h.push(monthTable(d.by_month));
    h.push('<h3>Top active ingredients</h3>');
    h.push(namedTable(d.top_ingredients, 'Active ingredient'));
    h.push('<p class="note">A reported use row with more than one active ingredient is counted once under each ingredient, so ingredient row counts overlap and should not be added up.</p>');
    h.push('<h3>Crops and sites</h3>');
    h.push(namedTable(d.top_crops, 'Crop or site'));
    var notes = [];
    if (method.rows) notes.push(method.rows);
    if (method.pounds) notes.push(method.pounds);
    if (method.ingredients) notes.push(method.ingredients);
    if (method.crops) notes.push(method.crops);
    if (method.other) notes.push(method.other);
    if (notes.length) h.push('<p class="note">' + notes.map(esc).join(' ') + '</p>');
    h.push('</div>');
    return h.join('');
  }

  function expandCard(card) {
    if (!card || card.getAttribute('data-clps') !== '1') return;
    var kids = card.children, body = null, head = null, i;
    for (i = 0; i < kids.length; i++) {
      if (kids[i].tagName === 'H2') head = kids[i];
      else if (!body) body = kids[i];
    }
    if (body && body.style.display === 'none') {
      body.style.display = '';
      if (head) {
        var car = head.lastElementChild;
        if (car && car.tagName === 'SPAN') car.textContent = ' \u25BE';
      }
    }
  }

  function revealCard() {
    var card = root.document && root.document.getElementById('madera2026Card');
    var view = root.document && root.document.getElementById('dataview');
    if (!card || !view) return false;
    expandCard(card);
    var top = card.getBoundingClientRect().top - view.getBoundingClientRect().top + view.scrollTop - 8;
    view.scrollTop = top > 0 ? top : 0;
    pendingReveal = false;
    return true;
  }

  function afterRender() {
    renderGen += 1;
    if (pendingReveal) revealCard();
  }

  function scrollToCard(startGen) {
    var tries = 0;
    function go() {
      if (!pendingReveal) return;
      if (renderGen > startGen && revealCard()) return;
      if (tries++ < 50) setTimeout(go, 100);
    }
    setTimeout(go, 100);
  }

  function openSummary() {
    pendingReveal = true;
    var startGen = renderGen;
    if (typeof root.show === 'function') root.show('data');
    else if (typeof show === 'function') show('data');
    scrollToCard(startGen);
  }

  function openFromCounty() {
    var region = (root.COUNTY_REGION && root.COUNTY_REGION.Madera) ||
      (typeof COUNTY_REGION !== 'undefined' ? COUNTY_REGION.Madera : null);
    if (typeof root.setScope === 'function') root.setScope(region, 'Madera');
    else if (typeof setScope === 'function') setScope(region, 'Madera');
    openSummary();
  }

  function countyPanelHtml() {
    return '<div style="margin-top:6px"><a href="/?county=Madera&amp;tab=data" onclick="Madera2026.openFromCounty();return false;">See 2026 Madera summary</a></div>';
  }

  function fillSlot(d, wrap) {
    var slot = root.document && root.document.getElementById('madera2026Slot');
    if (!slot || !shouldShow()) return;
    slot.innerHTML = d ? html(d) : '';
    if (d && typeof root.collapsifyCards === 'function') root.collapsifyCards(wrap || slot.parentNode);
    else if (d && typeof collapsifyCards === 'function') collapsifyCards(wrap || slot.parentNode);
    afterRender();
  }

  function mount(wrap) {
    if (!shouldShow()) return Promise.resolve(null);
    var slot = root.document && root.document.getElementById('madera2026Slot');
    if (!slot) return Promise.resolve(null);
    if (cached) {
      fillSlot(cached, wrap);
      return Promise.resolve(cached);
    }
    return load().then(function (d) {
      fillSlot(d, wrap);
      return d;
    });
  }

  function syncLink() {
    var doc = root.document;
    if (!doc) return;
    var bar = doc.getElementById('scopebar');
    var note = doc.getElementById('scopeNote');
    if (!bar || !note) return;
    var link = doc.getElementById('madera2026Link');
    var visible = shouldShow() && !isEmbed();
    if (visible) {
      if (!link) {
        link = doc.createElement('button');
        link.type = 'button';
        link.id = 'madera2026Link';
        link.textContent = 'See 2026 Madera summary';
        link.addEventListener('click', function () { openSummary(); });
        if (note.nextSibling) bar.insertBefore(link, note.nextSibling);
        else bar.appendChild(link);
      }
      link.style.display = '';
    } else if (link) {
      link.style.display = 'none';
    }
    if (typeof root.syncChromeTop === 'function') root.syncChromeTop();
    else if (typeof syncChromeTop === 'function') syncChromeTop();
  }

  root.Madera2026 = {
    DATA_URL: DATA_URL,
    esc: esc,
    html: html,
    load: load,
    mount: mount,
    shouldShow: shouldShow,
    syncLink: syncLink,
    openSummary: openSummary,
    openFromCounty: openFromCounty,
    countyPanelHtml: countyPanelHtml,
    afterRender: afterRender,
    otherLast: otherLast,
    wholeLbs: wholeLbs
  };
})(typeof window !== 'undefined' ? window : globalThis);
