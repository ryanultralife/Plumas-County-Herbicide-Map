/* Temporary static summary of Madera County 2026 pesticide use reports.
   Headline figures count accepted reports only. These figures stay out of map
   totals, charts, and the new-data log. Remove this file, data/madera-2026.json,
   js/county-2026-summary.js, and the index.html hooks when the map is rebuilt. */
(function (root) {
  var DATA_URL = 'data/madera-2026.json';
  var cached = null;
  var pending = null;
  var pendingReveal = false;
  var renderGen = 0;

  function summary() {
    return root.County2026Summary;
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

  function html(d) {
    var shared = summary();
    if (!shared || !d) return '';
    var t = d.totals || {};
    return shared.html(d, {
      cardId: 'madera2026Card',
      monthlyCardId: 'madera2026MonthlyCard',
      county: 'Madera',
      pendingLabel: 'individual-use rows not fully accepted',
      rejectedLabel: 'individual-use rows from rejected reports with no accepted replacement',
      banner: 'Accepted reports cover ' + shared.esc(shared.dateRange(t.date_start, t.date_end)) +
        '. The most recent months may be incomplete.',
      earlierTotalNote: 'The total shown earlier on this card, 100,431 rows and 6,574,599.22 lb, included the reports that were not accepted and the monthly summaries.',
      extraNote: 'These pounds use a corrected method, so they aren\'t directly comparable with earlier years on the map.'
    });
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
    expandCard(root.document.getElementById('madera2026MonthlyCard'));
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
    html: html,
    load: load,
    mount: mount,
    shouldShow: shouldShow,
    syncLink: syncLink,
    openSummary: openSummary,
    openFromCounty: openFromCounty,
    countyPanelHtml: countyPanelHtml,
    afterRender: afterRender,
    otherLast: function (list) {
      return summary() ? summary().otherLast(list) : list;
    }
  };
})(typeof window !== 'undefined' ? window : globalThis);
