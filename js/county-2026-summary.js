/* Shared layout for temporary county 2026 pesticide-use summary cards.
   Headline figures count accepted reports only. Unaccepted and rejected reports
   stay outside the total. Remove this file with the county card files when the
   map is rebuilt. */
(function (root) {
  var REASON_LABEL = {
    adjuvant_no_active_ingredient: 'adjuvant or spreader lines with no active ingredient',
    inconsistent_observed_rate: 'rows for products whose state records give conflicting pounds for the same unit',
    no_conversion_available: 'rows whose reported amount could not be converted to pounds',
    withheld_county_zero: 'accepted rows where the county conversion is zero for a nonzero amount used, left as pounds unknown',
    withheld_county_conversion_conflict: 'accepted row where the county conversion differs greatly from state records, left as pounds unknown',
    withheld_implausible_quantity: 'accepted rows whose amounts are left out of the pounds'
  };
  var MONTH_NAME = {
    '01': 'January', '02': 'February', '03': 'March', '04': 'April',
    '05': 'May', '06': 'June', '07': 'July', '08': 'August',
    '09': 'September', '10': 'October', '11': 'November', '12': 'December'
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

  function plainDate(iso) {
    var parts = String(iso || '').split('-');
    if (parts.length !== 3) return String(iso || '');
    var month = MONTH_NAME[parts[1]] || parts[1];
    return month + ' ' + String(+parts[2]) + ', ' + parts[0];
  }

  function dateRange(start, end) {
    if (!start && !end) return '';
    if (!end || start === end) return plainDate(start);
    var a = String(start || '').split('-');
    var b = String(end || '').split('-');
    if (a.length === 3 && b.length === 3 && a[0] === b[0]) {
      return (MONTH_NAME[a[1]] || a[1]) + ' ' + String(+a[2]) + ' to ' +
        (MONTH_NAME[b[1]] || b[1]) + ' ' + String(+b[2]) + ', ' + a[0];
    }
    return plainDate(start) + ' to ' + plainDate(end);
  }

  function monthName(code) {
    var parts = String(code || '').split('-');
    return MONTH_NAME[parts[1]] || code || '';
  }

  function monthsCovered(list) {
    var months = list || [];
    if (!months.length) return '';
    var year = String(months[0] || '').slice(0, 4);
    if (months.length === 1) return monthName(months[0]) + ' ' + year;
    return monthName(months[0]) + ' through ' + monthName(months[months.length - 1]) + ' ' + year;
  }

  function otherLast(list) {
    var rows = (list || []).slice();
    rows.sort(function (a, b) {
      if (!!a.other === !!b.other) return 0;
      return a.other ? 1 : -1;
    });
    return rows;
  }

  function withheldReason(d) {
    var t = d.totals || {};
    var withheld = d.withheld_outliers || {};
    var count = withheld.in_headline ||
      ((t.rows_without_amount_by_reason || {}).withheld_implausible_quantity) || 0;
    if (!count) return '';
    var extra = withheld.outside_headline || 0;
    if (extra) {
      return fmt(count) + ' accepted rows, and ' + fmt(extra) +
        ' more in the rejected rows, are left out of the pounds because they are far above the usual rate for the same product';
    }
    return fmt(count) +
      ' accepted rows are left out of the pounds because they are far above the usual rate for the same product';
  }

  function reasonText(byReason, d) {
    if (!byReason) return '';
    return Object.keys(byReason).filter(function (key) {
      return +byReason[key];
    }).map(function (key) {
      if (key === 'withheld_implausible_quantity') return withheldReason(d);
      var label = REASON_LABEL[key] || 'rows with no pounds shown';
      return fmt(byReason[key]) + ' ' + label;
    }).join('; ');
  }

  function monthTable(rows) {
    return '<table><thead><tr><th>Month</th><th>Accepted use report rows</th><th>Pounds</th><th>Rows with no pounds shown</th></tr></thead><tbody>' +
      (rows || []).map(function (row) {
        return '<tr><td>' + esc(row.label) + '</td><td>' + fmt(row.rows) + '</td><td>' + lbs(row.lbs_ai) +
          '</td><td>' + fmt(row.rows_without_amount) + '</td></tr>';
      }).join('') + '</tbody></table>';
  }

  function hasApplications(block) {
    if (!block) return false;
    if (block.applications_reported != null) return true;
    return (block.by_month || []).some(function (row) {
      return row.applications_reported != null;
    });
  }

  function summaryMonthTable(rows, showApplications) {
    var head = '<table><thead><tr><th>Month</th><th>Summary rows</th><th>Pounds</th>' +
      (showApplications ? '<th>Applications reported</th>' : '') +
      '</tr></thead><tbody>';
    return head + (rows || []).map(function (row) {
      return '<tr><td>' + esc(row.label) + '</td><td>' + fmt(row.rows) + '</td><td>' + lbs(row.lbs_ai) +
        (showApplications ? '</td><td>' + fmt(row.applications_reported) : '') +
        '</td></tr>';
    }).join('') + '</tbody></table>';
  }

  function namedTable(rows, nameHeader) {
    return '<table><thead><tr><th>' + esc(nameHeader) + '</th><th>Pounds</th><th>Share</th></tr></thead><tbody>' +
      otherLast(rows).map(function (row) {
        return '<tr><td>' + esc(displayName(row.name)) + '</td><td>' + lbs(row.lbs_ai) + '</td><td>' +
          esc(share(row.share_pct)) + '</td></tr>';
      }).join('') + '</tbody></table>';
  }

  function outsideLine(label, block) {
    if (!block || !block.rows) return '';
    return '<p class="note">Not counted: ' + fmt(block.rows) + ' ' + esc(label) +
      ' (' + lbs(block.lbs_ai) + ' lb).</p>';
  }

  function html(d, opts) {
    if (!d) return '';
    opts = opts || {};
    var t = d.totals || {};
    var coverage = d.coverage || {};
    var dates = coverage.application_dates || {};
    var start = t.date_start || dates.start;
    var end = t.date_end || dates.end;
    var repeats = d.unsettled_repeat_commodity || {};
    var withheld = d.withheld_outliers || {};
    var withheldCount = withheld.in_headline ||
      ((t.rows_without_amount_by_reason || {}).withheld_implausible_quantity) || 0;
    var pending = d.not_yet_accepted ||
      (d.not_fully_accepted && d.not_fully_accepted.combined) || null;
    var rejected = d.rejected_no_accepted_report ||
      (d.rejected && (d.rejected.combined || d.rejected['REJ/DPR'])) || null;
    var monthly = d.monthly_summaries || {};
    var monthlyAccepted = monthly.accepted || {};
    var cardId = opts.cardId || 'county2026Card';
    var monthlyId = opts.monthlyCardId || 'county2026MonthlyCard';
    var pendingLabel = opts.pendingLabel || 'rows from reports not yet accepted';
    var rejectedLabel = opts.rejectedLabel || 'rows from rejected reports with no accepted replacement';
    var monthlyMissing = (monthly.not_counted && monthly.not_counted.combined) || null;
    var showApplications = hasApplications(monthlyAccepted);
    var h = [];

    h.push('<div class="card" id="' + esc(cardId) + '">');
    h.push('<h2>' + esc(d.title) + '</h2>');
    h.push('<p class="sub">' + esc(d.source) + '.</p>');
    h.push('<p class="sub">All pesticides, not only herbicides. These 2026 reports are not on the map yet.</p>');
    h.push('<div class="datedbanner">' + (opts.banner ||
      ('Accepted reports cover ' + esc(dateRange(start, end)) +
        '. Reported volume drops sharply after July, so the later months are probably incomplete.')) +
      '</div>');
    h.push('<div class="kpis">');
    h.push('<div class="kpi"><div class="n">' + fmt(t.rows) + '</div><div class="l">Accepted use report rows</div></div>');
    h.push('<div class="kpi"><div class="n">' + lbs(t.lbs_ai) + ' lb</div><div class="l">Pounds of active ingredient</div></div>');
    h.push('<div class="kpi"><div class="n">' + esc(dateRange(start, end)) + '</div><div class="l">Dates covered</div></div>');
    h.push('<div class="kpi"><div class="n">' + fmt(t.rows_without_amount) + '</div><div class="l">Rows with no pounds shown</div></div>');
    h.push('</div>');
    if (t.rows_without_amount_by_reason) {
      h.push('<p class="note">' + fmt(t.rows_without_amount) + ' accepted rows have no pounds shown: ' +
        esc(reasonText(t.rows_without_amount_by_reason, d)) + '.</p>');
    }
    h.push(outsideLine(pendingLabel, pending));
    h.push(outsideLine(rejectedLabel, rejected));
    if (d.county === 'Sonoma') {
      h.push(outsideLine('late-filed rows from 2020 to 2024', d.late_filed));
    }
    if (opts.earlierTotalNote) {
      h.push('<p class="note">' + esc(opts.earlierTotalNote) + '</p>');
    }
    if (repeats.rows) {
      h.push('<p class="note">' + fmt(repeats.rows) +
        ' counted rows match another accepted row except for the crop or site, and are counted as reported.</p>');
    }
    if (opts.extraNote) {
      h.push('<p class="note">' + esc(opts.extraNote) + '</p>');
    }
    h.push('<h3>By month</h3>');
    h.push(monthTable(d.by_month));
    if (d.top_ingredients && d.top_ingredients.length) {
      h.push('<h3>Top active ingredients</h3>');
      h.push(namedTable(d.top_ingredients, 'Active ingredient'));
    }
    if (d.top_products && d.top_products.length) {
      h.push('<h3>Top products</h3>');
      h.push(namedTable(d.top_products, 'Product'));
    }
    if (d.top_crops && d.top_crops.length) {
      h.push('<h3>Crops and sites</h3>');
      h.push(namedTable(d.top_crops, 'Crop or site'));
    }
    if (d.method && d.method.pounds) {
      h.push('<p class="note">' + esc(d.method.pounds) + '</p>');
    }
    if (d.source_revision) {
      h.push('<p class="note">' + esc(d.source_revision) + '</p>');
    }
    h.push('</div>');

    if (monthlyAccepted.rows) {
      h.push('<div class="card" id="' + esc(monthlyId) + '">');
      h.push('<h2>Countywide monthly summary reports</h2>');
      h.push('<p class="sub">Accepted monthly summary reports only. They are countywide, never placed as points, and never added to the application total above.</p>');
      h.push('<div class="kpis">');
      h.push('<div class="kpi"><div class="n">' + fmt(monthlyAccepted.rows) + '</div><div class="l">Accepted summary rows</div></div>');
      h.push('<div class="kpi"><div class="n">' + lbs(monthlyAccepted.lbs_ai) + ' lb</div><div class="l">Pounds of active ingredient</div></div>');
      if (showApplications) {
        h.push('<div class="kpi"><div class="n">' + fmt(monthlyAccepted.applications_reported) + '</div><div class="l">Applications reported</div></div>');
      }
      h.push('<div class="kpi"><div class="n">' + esc(monthsCovered(monthlyAccepted.months_covered || monthly.months_covered)) + '</div><div class="l">Months covered</div></div>');
      h.push('</div>');
      h.push('<p class="note">' + fmt(monthlyAccepted.rows_without_amount) +
        ' accepted monthly summary rows have no pounds shown.</p>');
      if (monthlyMissing && monthlyMissing.rows) {
        h.push('<p class="note">' + fmt(monthlyMissing.rows) +
          ' more monthly summary rows were not accepted (' + lbs(monthlyMissing.lbs_ai) +
          ' lb) and are not counted.</p>');
      }
      h.push('<h3>Accepted monthly summaries by month</h3>');
      h.push(summaryMonthTable(monthlyAccepted.by_month, showApplications));
      if (monthlyAccepted.top_products && monthlyAccepted.top_products.length) {
        h.push('<h3>Top products in accepted monthly summaries</h3>');
        h.push(namedTable(monthlyAccepted.top_products, 'Product'));
      }
      h.push('</div>');
    }
    return h.join('');
  }

  root.County2026Summary = {
    esc: esc,
    fmt: fmt,
    lbs: lbs,
    displayName: displayName,
    dateRange: dateRange,
    html: html,
    otherLast: otherLast
  };
})(typeof window !== 'undefined' ? window : globalThis);
