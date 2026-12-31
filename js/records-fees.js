/* Quoted records fees, beside the records requests on California and every other state page. */
(function (root) {
  'use strict';
  var cached = null;
  function esc(v) {
    return String(v == null ? '' : v).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function forState(data, code) {
    return ((data && data.quotes) || []).filter(function (q) {
      return (q.state === code || (q.also_states || []).indexOf(code) !== -1) &&
        q.agency && q.amount && /^\d{4}-\d{2}-\d{2}$/.test(q.quote_date || '');
    });
  }
  function html(data, code) {
    var list = forState(data, code);
    if (!list.length) return '';
    return '<div class="card" style="border-left:4px solid #37474f"><h2>Records quoted with a fee</h2>' +
      '<ul style="margin:10px 0 0;padding-left:20px;font-size:14px;line-height:1.5">' +
      list.map(function (q) {
        var amount = q.quote_type === 'deposit' ? 'a ' + q.amount + ' deposit' : q.amount;
        return '<li style="margin:0 0 12px">' +
          '<b>' + esc(q.agency) + '</b> quoted ' + esc(amount) + ' to provide these records (quote dated ' + esc(q.quote_date) + ').' +
          (q.reference ? ' Request ' + esc(q.reference) + '.' : '') +
          ' SprayMap did not pay this fee.' +
          ((q.notes || []).length ? ' ' + q.notes.map(esc).join(' ') : '') + '</li>';
      }).join('') + '</ul></div>';
  }
  function mount(doc, anchor, code) {
    if (!anchor || !anchor.parentNode) return Promise.resolve();
    if (doc.getElementById('recordsFees')) return Promise.resolve();
    var el = doc.createElement('section');
    el.id = 'recordsFees';
    el.hidden = true;
    anchor.parentNode.insertBefore(el, anchor);
    if (!cached) {
      cached = root.fetch('/data/records_fees.json').then(function (r) {
        if (!r.ok) throw new Error('records_fees ' + r.status);
        return r.json();
      });
    }
    return cached.then(function (data) {
      var content = html(data, code);
      if (!content) { el.remove(); return; }
      el.innerHTML = content;
      el.hidden = false;
      if (code !== 'CA' && root.collapsifyCards) root.collapsifyCards(el);
    }).catch(function () {
      cached = null;
      el.remove();
    });
  }
  root.RecordsFees = { forState: forState, html: html, mount: mount };
})(typeof window !== 'undefined' ? window : globalThis);
