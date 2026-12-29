/* Partner list for the homepage logo strip and /partners/.
   Renders only entries with listed === true. Empty lists hide the strip. */
(function (root) {
  var DATA_URL = '/data/partners.json';
  var PAGE_URL = '/partners/';
  var EMAIL = 'spraymapca@gmail.com';
  var STRIP_SPEED = 36;
  var stripMotion = { timer: 0, track: null, bound: false };

  function isHttpUrl(value) {
    try {
      var u = new URL(String(value || ''), 'https://www.spraymapca.org');
      return u.protocol === 'http:' || u.protocol === 'https:';
    } catch (e) {
      return false;
    }
  }

  function safeHttpUrl(value) {
    if (!isHttpUrl(value)) return '';
    return new URL(String(value), 'https://www.spraymapca.org').href;
  }

  function safeMapUrl(value) {
    var raw = String(value || '').trim();
    if (!raw) return '';
    if (raw.charAt(0) === '/' && raw.charAt(1) !== '/') return raw;
    return safeHttpUrl(raw);
  }

  function safeLogo(path, slug) {
    var raw = String(path || '').trim().replace(/^\//, '');
    if (!raw) return '';
    if (!/^images\/partners\/[A-Za-z0-9._-]+\.(png|svg|jpe?g|webp)$/i.test(raw)) return '';
    return '/' + raw;
  }

  function initials(name) {
    var parts = String(name || '')
      .replace(/[^A-Za-z0-9\s]/g, ' ')
      .trim()
      .split(/\s+/)
      .filter(Boolean);
    if (!parts.length) return '?';
    if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase();
    return (parts[0].charAt(0) + parts[parts.length - 1].charAt(0)).toUpperCase();
  }

  function listedPartners(data) {
    if (!Array.isArray(data)) return [];
    var out = [];
    for (var i = 0; i < data.length; i++) {
      var p = data[i];
      if (!p || p.listed !== true) continue;
      var name = String(p.name || '').trim();
      var url = safeHttpUrl(p.url);
      if (!name || !url) continue;
      var slug = String(p.slug || '').trim();
      var logo = safeLogo(p.logo, slug);
      var thumbnail = safeLogo(p.thumbnail, slug) || logo;
      out.push({
        slug: slug,
        name: name,
        url: url,
        logo: logo,
        logo_dark: safeLogo(p.logo_dark, slug),
        thumbnail: thumbnail,
        thumbnail_dark: safeLogo(p.thumbnail_dark, slug) || safeLogo(p.logo_dark, slug),
        plate_dark: p.plate_dark === true,
        area: String(p.area || '').trim(),
        blurb: String(p.blurb || '').trim(),
        map_url: safeMapUrl(p.map_url),
      });
    }
    return out;
  }

  function el(tag, attrs, children) {
    var node = document.createElement(tag);
    if (attrs) {
      Object.keys(attrs).forEach(function (k) {
        if (attrs[k] == null || attrs[k] === false) return;
        if (k === 'className') node.className = attrs[k];
        else if (k === 'text') node.textContent = attrs[k];
        else node.setAttribute(k, attrs[k] === true ? '' : String(attrs[k]));
      });
    }
    (children || []).forEach(function (child) {
      if (child) node.appendChild(child);
    });
    return node;
  }

  function fallbackMark(name) {
    var wrap = el('span', { className: 'partner-fallback', title: name });
    wrap.appendChild(el('span', { className: 'partner-fallback-mono', text: initials(name), 'aria-hidden': 'true' }));
    wrap.appendChild(el('span', { className: 'partner-fallback-name', text: name }));
    return wrap;
  }

  function markShape(img) {
    var w = img.naturalWidth || 0;
    var h = img.naturalHeight || 1;
    var ratio = w / h;
    if (ratio >= 1.7) return 'wide';
    if (ratio <= 0.85) return 'tall';
    return 'square';
  }

  function logoMark(partner, kind, imgClass) {
    var light = kind === 'thumb' ? partner.thumbnail : partner.logo;
    var dark = kind === 'thumb' ? partner.thumbnail_dark : partner.logo_dark;
    var box = el('span', {
      className: kind === 'thumb' ? 'partner-thumb' : 'partner-logo-box',
    });
    if (partner.plate_dark) box.setAttribute('data-plate-dark', 'true');
    if (!light) {
      box.appendChild(fallbackMark(partner.name));
      return box;
    }
    var picture = el('picture');
    // Dark logo variants belong on /partners/, which restyles for dark mode.
    // The homepage stays light, so the strip always uses the light-background mark.
    if (dark && kind === 'thumb') {
      picture.appendChild(
        el('source', {
          srcset: dark,
          media: '(prefers-color-scheme: dark)',
        })
      );
    }
    var img = el('img', {
      className: imgClass,
      src: light,
      alt: partner.name + ' logo',
      loading: kind === 'logo' ? 'eager' : 'lazy',
      decoding: 'async',
    });
    img.addEventListener('load', function () {
      var host = img.closest ? img.closest('.partner-logo, .partner-card') : null;
      if (host) host.setAttribute('data-shape', markShape(img));
      if (kind === 'logo') scheduleStripMeasure();
    });
    img.addEventListener('error', function () {
      if (box.parentNode) box.replaceChild(fallbackMark(partner.name), picture);
      else if (picture.parentNode) picture.parentNode.replaceChild(fallbackMark(partner.name), picture);
      if (kind === 'logo') scheduleStripMeasure();
    });
    picture.appendChild(img);
    box.appendChild(picture);
    return box;
  }

  function prefersReducedMotion() {
    try {
      return !!(root.matchMedia && root.matchMedia('(prefers-reduced-motion: reduce)').matches);
    } catch (e) {
      return false;
    }
  }

  function stripNeedsMotion(contentWidth, viewportWidth) {
    return contentWidth > viewportWidth + 1;
  }

  function marqueeDurationMs(distancePx, speed) {
    var px = Math.max(0, Number(distancePx) || 0);
    var rate = Math.max(1, Number(speed) || STRIP_SPEED);
    if (!px) return 0;
    return Math.max(12000, Math.round((px / rate) * 1000));
  }

  function partnerLogoLink(partner, clone) {
    var link = el('a', {
      className: 'partner-logo',
      href: partner.url,
      target: '_blank',
      rel: 'noopener',
      title: partner.name,
      'aria-label': partner.name + ' website',
    });
    if (partner.plate_dark) link.setAttribute('data-plate-dark', 'true');
    if (clone) {
      link.setAttribute('tabindex', '-1');
      link.setAttribute('aria-hidden', 'true');
      link.setAttribute('data-clone', 'true');
    }
    link.appendChild(logoMark(partner, 'logo', 'partner-logo-img'));
    return link;
  }

  function fillMarqueeSet(set, partners, clone) {
    set.textContent = '';
    partners.forEach(function (partner) {
      set.appendChild(partnerLogoLink(partner, clone));
    });
  }

  function stripRow(section, container) {
    if (!section) return null;
    var row = section.querySelector('.hm-partners-row');
    if (!row) {
      row = el('div', { className: 'hm-partners-row' });
      section.insertBefore(row, container);
      row.appendChild(container);
    }
    return row;
  }

  function marqueeTranslateX(marquee) {
    try {
      var t = root.getComputedStyle(marquee).transform;
      if (!t || t === 'none') return 0;
      var m = t.match(/matrix\(([^)]+)\)/);
      if (m) return parseFloat(m[1].split(',')[4]) || 0;
      var m3 = t.match(/matrix3d\(([^)]+)\)/);
      if (m3) return parseFloat(m3[1].split(',')[12]) || 0;
    } catch (e) {}
    return 0;
  }

  function clearMarqueeNudge(track) {
    var marquee = track && track.querySelector('.partner-marquee');
    if (!marquee) return;
    marquee.style.removeProperty('animation');
    marquee.style.removeProperty('transform');
  }

  function revealFocusedLogo(track, node) {
    var link = node && node.closest ? node.closest('.partner-logo') : null;
    if (!track || !link || !track.contains(link) || link.getAttribute('data-clone') === 'true') return;
    if (track.getAttribute('data-manual') === 'true') {
      if (link.scrollIntoView) link.scrollIntoView({ inline: 'nearest', block: 'nearest' });
      return;
    }
    var marquee = track.querySelector('.partner-marquee');
    if (!marquee) return;
    var trackBox = track.getBoundingClientRect();
    var linkBox = link.getBoundingClientRect();
    var dx = 0;
    if (linkBox.left < trackBox.left + 8) dx = trackBox.left + 8 - linkBox.left;
    else if (linkBox.right > trackBox.right - 8) dx = trackBox.right - 8 - linkBox.right;
    if (!dx) return;
    var next = marqueeTranslateX(marquee) + dx;
    marquee.style.animation = 'none';
    marquee.style.transform = 'translateX(' + next + 'px)';
  }

  function setStripPaused(track, paused) {
    if (!track) return;
    if (paused) track.setAttribute('data-paused', 'true');
    else {
      track.removeAttribute('data-paused');
      clearMarqueeNudge(track);
      track.scrollLeft = 0;
    }
  }

  function bindStripControls(track) {
    if (!track || track.getAttribute('data-strip-bound') === 'true') return;
    track.setAttribute('data-strip-bound', 'true');
    track.addEventListener('mouseenter', function () { setStripPaused(track, true); });
    track.addEventListener('mouseleave', function () {
      if (!track.contains(document.activeElement)) setStripPaused(track, false);
    });
    track.addEventListener('focusin', function (ev) {
      setStripPaused(track, true);
      revealFocusedLogo(track, ev.target);
      if (track.getAttribute('data-manual') !== 'true') {
        track.scrollLeft = 0;
        revealFocusedLogo(track, ev.target);
      }
    });
    track.addEventListener('focusout', function () {
      setTimeout(function () {
        if (!track.contains(document.activeElement) && !track.matches(':hover')) setStripPaused(track, false);
      }, 0);
    });
    track.addEventListener('pointerdown', function () { setStripPaused(track, true); });
    track.addEventListener('pointerup', function () {
      setTimeout(function () {
        if (!track.contains(document.activeElement) && !track.matches(':hover')) setStripPaused(track, false);
      }, 400);
    });
    track.addEventListener('pointercancel', function () { setStripPaused(track, false); });
  }

  function clearStripMotion(track) {
    if (!track) return;
    track.removeAttribute('data-moving');
    track.removeAttribute('data-manual');
    track.style.removeProperty('--partner-marquee-duration');
    track.style.removeProperty('--partner-marquee-shift');
    var clone = track.querySelector('[data-clone-set]');
    if (clone && clone.parentNode) clone.parentNode.removeChild(clone);
  }

  function measureStrip(track) {
    if (!track) return;
    var marquee = track.querySelector('.partner-marquee');
    var set = marquee && marquee.querySelector('.partner-marquee-set:not([data-clone-set])');
    if (!marquee || !set) return;
    var viewport = track.clientWidth || 0;
    var content = set.scrollWidth || 0;
    var overflow = stripNeedsMotion(content, viewport);
    var reduced = prefersReducedMotion();
    if (!overflow) {
      clearStripMotion(track);
      track.scrollLeft = 0;
      return;
    }
    if (reduced) {
      clearStripMotion(track);
      track.setAttribute('data-manual', 'true');
      return;
    }
    track.removeAttribute('data-manual');
    var clone = marquee.querySelector('[data-clone-set]');
    if (!clone) {
      clone = set.cloneNode(true);
      clone.setAttribute('data-clone-set', 'true');
      clone.setAttribute('aria-hidden', 'true');
      var links = clone.querySelectorAll('a');
      for (var i = 0; i < links.length; i++) {
        links[i].setAttribute('tabindex', '-1');
        links[i].setAttribute('aria-hidden', 'true');
        links[i].setAttribute('data-clone', 'true');
      }
      marquee.appendChild(clone);
      var cloneImgs = clone.querySelectorAll('img');
      for (var c = 0; c < cloneImgs.length; c++) {
        cloneImgs[c].addEventListener('load', scheduleStripMeasure);
      }
    }
    var gap = 0;
    try {
      gap = parseFloat(root.getComputedStyle(marquee).columnGap || root.getComputedStyle(marquee).gap) || 0;
    } catch (e) {}
    var shift = content + gap;
    track.style.setProperty('--partner-marquee-shift', shift + 'px');
    track.style.setProperty('--partner-marquee-duration', marqueeDurationMs(shift, STRIP_SPEED) + 'ms');
    track.setAttribute('data-moving', 'true');
  }

  function scheduleStripMeasure() {
    if (stripMotion.timer) clearTimeout(stripMotion.timer);
    stripMotion.timer = setTimeout(function () {
      stripMotion.timer = 0;
      measureStrip(stripMotion.track || document.querySelector('[data-partners-strip]'));
    }, 40);
  }

  function bindStripLifecycle(track) {
    stripMotion.track = track;
    bindStripControls(track);
    if (stripMotion.bound || typeof root.addEventListener !== 'function') return;
    stripMotion.bound = true;
    root.addEventListener('resize', scheduleStripMeasure);
    if (root.matchMedia) {
      var mq = root.matchMedia('(prefers-reduced-motion: reduce)');
      if (mq.addEventListener) mq.addEventListener('change', scheduleStripMeasure);
      else if (mq.addListener) mq.addListener(scheduleStripMeasure);
    }
    if (typeof root.ResizeObserver === 'function') {
      var ro = new root.ResizeObserver(scheduleStripMeasure);
      ro.observe(track);
    }
  }

  function renderStrip(container, partners) {
    var section = container.closest ? container.closest('[data-partners-strip-wrap]') : container.parentNode;
    container.textContent = '';
    clearStripMotion(container);
    if (!partners.length) {
      if (section) section.hidden = true;
      return;
    }
    var row = stripRow(section, container);
    var marquee = el('div', { className: 'partner-marquee' });
    var set = el('div', { className: 'partner-marquee-set' });
    fillMarqueeSet(set, partners, false);
    marquee.appendChild(set);
    container.appendChild(marquee);
    var seeAll = (row || section || container.parentNode).querySelector('.partner-see-all');
    if (!seeAll) {
      seeAll = el('a', { className: 'partner-see-all', href: PAGE_URL, text: 'See all partners' });
    }
    (row || section || container).appendChild(seeAll);
    if (section) section.hidden = false;
    bindStripLifecycle(container);
    scheduleStripMeasure();
    if (typeof root.requestAnimationFrame === 'function') {
      root.requestAnimationFrame(function () { scheduleStripMeasure(); });
    }
  }

  function renderPage(container, emptyEl, partners) {
    container.textContent = '';
    if (!partners.length) {
      container.hidden = true;
      if (emptyEl) emptyEl.hidden = false;
      return;
    }
    if (emptyEl) emptyEl.hidden = true;
    container.hidden = false;
    partners.forEach(function (partner) {
      var card = el('article', { className: 'partner-card' });
      var main = el('a', {
        className: 'partner-card-main',
        href: partner.url,
        target: '_blank',
        rel: 'noopener',
        'aria-label': partner.name + ' website',
      });
      main.appendChild(logoMark(partner, 'thumb', 'partner-thumb-img'));
      var body = el('span', { className: 'partner-card-body' });
      body.appendChild(el('strong', { className: 'partner-card-name', text: partner.name }));
      if (partner.area) body.appendChild(el('span', { className: 'partner-card-area', text: partner.area }));
      if (partner.blurb) body.appendChild(el('span', { className: 'partner-card-blurb', text: partner.blurb }));
      main.appendChild(body);
      card.appendChild(main);
      if (partner.map_url) {
        card.appendChild(
          el('a', {
            className: 'partner-card-map',
            href: partner.map_url,
            text: 'Local SprayMap',
          })
        );
      }
      container.appendChild(card);
    });
  }

  function loadPartners() {
    return fetch(DATA_URL, { cache: 'no-store' }).then(function (r) {
      if (!r.ok) throw new Error('partners');
      return r.json();
    }).then(listedPartners);
  }

  function init() {
    var strip = document.querySelector('[data-partners-strip]');
    var page = document.querySelector('[data-partners-page]');
    var emptyEl = document.querySelector('[data-partners-empty]');
    if (!strip && !page) return;
    loadPartners()
      .then(function (partners) {
        if (strip) renderStrip(strip, partners);
        if (page) renderPage(page, emptyEl, partners);
      })
      .catch(function () {
        if (strip) renderStrip(strip, []);
        if (page) renderPage(page, emptyEl, []);
      });
  }

  root.SprayPartners = {
    listedPartners: listedPartners,
    initials: initials,
    safeLogo: safeLogo,
    safeHttpUrl: safeHttpUrl,
    safeMapUrl: safeMapUrl,
    renderStrip: renderStrip,
    renderPage: renderPage,
    stripNeedsMotion: stripNeedsMotion,
    marqueeDurationMs: marqueeDurationMs,
    prefersReducedMotion: prefersReducedMotion,
    measureStrip: measureStrip,
    EMAIL: EMAIL,
  };

  if (typeof document !== 'undefined') {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }
})(typeof window !== 'undefined' ? window : globalThis);
