/* Temporary static summary of Sonoma County 2026 pesticide use reports.
   These figures stay out of map totals, charts, and the new-data log.
   Remove this file, data/sonoma-2026.json, and the index.html hooks when the map is rebuilt. */
(function (root) {
  var DATA_URL = 'data/sonoma-2026.json';
  var cached = null;
  var pending = null;
  var pendingReveal = false;
  var renderGen = 0;
  var REASON_LABEL = {
    adjuvant_no_active_ingredient: 'adjuvant or spreader lines with no active ingredient',
    inconsistent_observed_rate: 'rows for products whose state records give conflicting pounds for the same unit',
    no_conversion_available: 'rows whose reported amount could not be converted to pounds',
    withheld_implausible_quantity: 'rows whose amount was left out of the pounds because it was far above the county\'s usual rate for the same product and is being checked'
  };
  var MONTH_NAME = {
    '2026-01': 'January',
    '2026-02': 'February',
    '2026-03': 'March',
    '2026-04': 'April',
    '2026-05': 'May',
    '2026-06': 'June',
    '2026-07': 'July',
    '2026-08': 'August',
    '2026-09': 'September',
    '2026-10': 'October',
    '2026-11': 'November',
    '2026-12': 'December'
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

  function lbs(n) {
    var x = +n;
    if (!isFinite(x)) return '0.00';
    return x.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  }

  function share(n) {
    var x = +n;
    if (!isFinite(x)) return '';
    return x.toLocaleString('en-US', { maximumFractionDigits: 1 }) + '%';
  }

  function displayName(name) {
    return String(name == null ? '' : name).replace(/\s+/g, ' ').trim();
  }

  function monthName(code) {
    return MONTH_NAME[code] || code || '';
  }

  function monthsCovered(list) {
    var months = list || [];
    if (!months.length) return '';
    if (months.length === 1) return monthName(months[0]) + ' 2026';
    return monthName(months[0]) + ' through ' + monthName(months[months.length - 1]) + ' 2026';
  }

  function scope() {
    return root.SCOPE || (typeof SCOPE !== 'undefined' ? SCOPE : null);
  }

  function shouldShow() {
    var s = scope();
    return !!(s && s.county === 'Sonoma' && !s.place);
  }

  function isEmbed() {
    try {
      return !!(root.document && root.document.documentElement &&
        root.document.documentElement.classList.contains('embed'));
    } catch (e) {
      return false;
    }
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
      var label = REASON_LABEL[key] || 'rows with no pounds shown';
      return fmt(byReason[key]) + ' ' + label;
    }).join('; ');
  }

  function monthTable(rows) {
    return '<table><thead><tr><th>Month</th><th>Reported use rows</th><th>Pounds</th><th>Rows with no pounds shown</th></tr></thead><tbody>' +
      (rows || []).map(function (row) {
        return '<tr><td>' + esc(row.label) + '</td><td>' + fmt(row.rows) + '</td><td>' + lbs(row.lbs_ai) +
          '</td><td>' + fmt(row.rows_without_amount) + '</td></tr>';
      }).join('') + '</tbody></table>';
  }

  function summaryMonthTable(rows) {
    return '<table><thead><tr><th>Month</th><th>Summary rows</th><th>Pounds</th><th>Applications reported</th></tr></thead><tbody>' +
      (rows || []).map(function (row) {
        return '<tr><td>' + esc(row.label) + '</td><td>' + fmt(row.rows) + '</td><td>' + lbs(row.lbs_ai) +
          '</td><td>' + fmt(row.applications_reported) + '</td></tr>';
      }).join('') + '</tbody></table>';
  }

  function namedTable(rows, nameHeader) {
    return '<table><thead><tr><th>' + esc(nameHeader) + '</th><th>Pounds</th><th>Share</th></tr></thead><tbody>' +
      (rows || []).map(function (row) {
        return '<tr><td>' + esc(displayName(row.name)) + '</td><td>' + lbs(row.lbs_ai) + '</td><td>' +
          esc(share(row.share_pct)) + '</td></tr>';
      }).join('') + '</tbody></table>';
  }

  function html(d) {
    if (!d) return '';
    var t = d.totals || {};
    var status = d.totals_by_status || {};
    var accepted = status.load_accepted || {};
    var pendingAccept = status.load_not_yet_accepted || {};
    var rejected = status.load_rejected_no_accepted_report || {};
    var repeats = d.unsettled_repeat_commodity || status.load_unsettled_repeat_commodity || {};
    var withheld = (t.rows_without_amount_by_reason || {}).withheld_implausible_quantity;
    var monthly = d.monthly_summaries || {};
    var monthlyAccepted = monthly.accepted || {};
    var monthlyPending = monthly.not_yet_accepted_not_in_summary || {};
    var h = [];

    h.push('<div class="card" id="sonoma2026Card">');
    h.push('<h2>' + esc(d.title) + '</h2>');
    h.push('<p class="sub">' + esc(d.source) + '. ' + esc(d.status) + '.</p>');
    h.push('<p class="sub">These are reports from the county. This summary covers all pesticides reported in Sonoma County in 2026, not only herbicides, including insecticides, fungicides, fumigants, and other pesticides. These 2026 reports are not on the map yet.</p>');
    h.push('<div class="datedbanner">Permit use reports cover January 1 to December 23, 2026. Reported volume drops sharply after July, so the later months are probably incomplete. These rows will be replaced when the state publishes 2026 pesticide use.</div>');
    h.push('<div class="kpis">');
    h.push('<div class="kpi"><div class="n">' + fmt(t.rows) + '</div><div class="l">Reported use rows</div></div>');
    h.push('<div class="kpi"><div class="n">' + lbs(t.lbs_ai) + ' lb</div><div class="l">Pounds of active ingredient</div></div>');
    h.push('<div class="kpi"><div class="n">January 1 to December 23, 2026</div><div class="l">Dates covered</div></div>');
    h.push('<div class="kpi"><div class="n">' + fmt(t.rows_without_amount) + '</div><div class="l">Rows with no pounds shown</div></div>');
    h.push('</div>');
    if (t.rows_without_amount_by_reason) {
      h.push('<p class="note">' + fmt(t.rows_without_amount) + ' reported use rows have no pounds shown: ' +
        esc(reasonText(t.rows_without_amount_by_reason)) + '.</p>');
    }
    h.push('<p class="note">The total includes reports the county has accepted (' + fmt(accepted.rows) +
      ' rows, ' + lbs(accepted.lbs_ai) + ' pounds), reports the county has not yet accepted (' +
      fmt(pendingAccept.rows) + ' rows, ' + lbs(pendingAccept.lbs_ai) +
      ' pounds), and rejected reports with no accepted replacement (' + fmt(rejected.rows) +
      ' rows, ' + lbs(rejected.lbs_ai) + ' pounds).</p>');
    if (repeats.rows) {
      h.push('<p class="note">The total also includes ' + fmt(repeats.rows) +
        ' accepted reports that repeat another accepted report except for the crop or site named (' +
        lbs(repeats.lbs_ai) + ' pounds). They are kept until the county says whether they are separate uses.</p>');
    }
    if (withheld) {
      h.push('<p class="note">' + fmt(withheld) +
        ' reported amounts are left out of the pounds because they are far above the county\'s usual rate for the same product and are being checked. Those rows stay in the row count.</p>');
    }
    h.push('<p class="note">This summary always shows all of Sonoma County\'s 2026 reports. The application-type filter above does not change it. These figures are not added to the mapped totals.</p>');
    h.push('<h3>By month</h3>');
    h.push(monthTable(d.by_month));
    h.push('<h3>Top active ingredients</h3>');
    h.push(namedTable(d.top_ingredients, 'Active ingredient'));
    h.push('<p class="note">Each reported use row names the heaviest active ingredient in that product. Pounds add up every active ingredient in the product.</p>');
    h.push('<h3>Top products</h3>');
    h.push(namedTable(d.top_products, 'Product'));
    h.push('<p class="note">Each row is one product line on a county use report. Pounds add up every active ingredient in each product, using standard product rates first and, where those have no rate, the median rate state records show for the same product and unit in Sonoma County.</p>');
    h.push('</div>');

    h.push('<div class="card" id="sonoma2026MonthlyCard">');
    h.push('<h2>Countywide monthly summary reports</h2>');
    h.push('<p class="sub">These monthly summary reports are countywide only. They are never placed as points on the map, and they are never added to the application total above.</p>');
    h.push('<div class="datedbanner">The figures below use only the monthly summary reports the county has accepted. Those accepted reports cover ' +
      esc(monthsCovered(monthlyAccepted.months_covered || monthly.months_covered)) + '.</div>');
    h.push('<div class="kpis">');
    h.push('<div class="kpi"><div class="n">' + fmt(monthlyAccepted.rows) + '</div><div class="l">Accepted summary rows</div></div>');
    h.push('<div class="kpi"><div class="n">' + lbs(monthlyAccepted.lbs_ai) + ' lb</div><div class="l">Pounds of active ingredient</div></div>');
    h.push('<div class="kpi"><div class="n">' + fmt(monthlyAccepted.applications_reported) + '</div><div class="l">Applications reported</div></div>');
    h.push('<div class="kpi"><div class="n">' + esc(monthsCovered(monthlyAccepted.months_covered || monthly.months_covered)) + '</div><div class="l">Months covered</div></div>');
    h.push('</div>');
    h.push('<p class="note">' + fmt(monthlyAccepted.rows_without_amount) +
      ' accepted monthly summary rows have no pounds shown.</p>');
    if (monthlyPending.rows) {
      h.push('<p class="note">' + fmt(monthlyPending.rows) +
        ' monthly summary reports have not yet been accepted (' + lbs(monthlyPending.lbs_ai) +
        ' pounds, ' + fmt(monthlyPending.applications_reported) +
        ' applications reported). They cover ' +
        esc(monthsCovered(monthlyPending.months_covered)) +
        ' and are not included in the monthly summary figures above.</p>');
    }
    h.push('<h3>Accepted monthly summaries by month</h3>');
    h.push(summaryMonthTable(monthlyAccepted.by_month));
    if (monthlyAccepted.top_products && monthlyAccepted.top_products.length) {
      h.push('<h3>Top products in accepted monthly summaries</h3>');
      h.push(namedTable(monthlyAccepted.top_products, 'Product'));
    }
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
    var card = root.document && root.document.getElementById('sonoma2026Card');
    var view = root.document && root.document.getElementById('dataview');
    if (!card || !view) return false;
    expandCard(card);
    expandCard(root.document.getElementById('sonoma2026MonthlyCard'));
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
    var region = (root.COUNTY_REGION && root.COUNTY_REGION.Sonoma) ||
      (typeof COUNTY_REGION !== 'undefined' ? COUNTY_REGION.Sonoma : null);
    if (typeof root.setScope === 'function') root.setScope(region, 'Sonoma');
    else if (typeof setScope === 'function') setScope(region, 'Sonoma');
    openSummary();
  }

  function countyPanelHtml() {
    return '<div style="margin-top:6px"><a href="/?county=Sonoma&amp;tab=data" onclick="Sonoma2026.openFromCounty();return false;">See 2026 Sonoma summary</a></div>';
  }

  function fillSlot(d, wrap) {
    var slot = root.document && root.document.getElementById('sonoma2026Slot');
    if (!slot || !shouldShow()) return;
    slot.innerHTML = d ? html(d) : '';
    if (d && typeof root.collapsifyCards === 'function') root.collapsifyCards(wrap || slot.parentNode);
    else if (d && typeof collapsifyCards === 'function') collapsifyCards(wrap || slot.parentNode);
    afterRender();
  }

  function mount(wrap) {
    if (!shouldShow()) return Promise.resolve(null);
    var slot = root.document && root.document.getElementById('sonoma2026Slot');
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
    var link = doc.getElementById('sonoma2026Link');
    var visible = shouldShow() && !isEmbed();
    if (visible) {
      if (!link) {
        link = doc.createElement('button');
        link.type = 'button';
        link.id = 'sonoma2026Link';
        link.textContent = 'See 2026 Sonoma summary';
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

  root.Sonoma2026 = {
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
    displayName: displayName,
    lbs: lbs
  };
})(typeof window !== 'undefined' ? window : globalThis);
