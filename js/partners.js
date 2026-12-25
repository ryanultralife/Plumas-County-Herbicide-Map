/* Partner list for the homepage logo strip and /partners/.
   Renders only entries with listed === true. Empty lists hide the strip. */
(function (root) {
  var DATA_URL = '/data/partners.json';
  var PAGE_URL = '/partners/';
  var EMAIL = 'spraymapca@gmail.com';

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
      loading: 'lazy',
      decoding: 'async',
    });
    img.addEventListener('load', function () {
      var host = img.closest ? img.closest('.partner-logo, .partner-card') : null;
      if (host) host.setAttribute('data-shape', markShape(img));
    });
    img.addEventListener('error', function () {
      if (box.parentNode) box.replaceChild(fallbackMark(partner.name), picture);
      else if (picture.parentNode) picture.parentNode.replaceChild(fallbackMark(partner.name), picture);
    });
    picture.appendChild(img);
    box.appendChild(picture);
    return box;
  }

  function renderStrip(container, partners) {
    var section = container.closest ? container.closest('[data-partners-strip-wrap]') : container.parentNode;
    container.textContent = '';
    if (!partners.length) {
      if (section) section.hidden = true;
      return;
    }
    partners.forEach(function (partner) {
      var link = el('a', {
        className: 'partner-logo',
        href: partner.url,
        target: '_blank',
        rel: 'noopener',
        title: partner.name,
        'aria-label': partner.name + ' website',
      });
      if (partner.plate_dark) link.setAttribute('data-plate-dark', 'true');
      link.appendChild(logoMark(partner, 'logo', 'partner-logo-img'));
      container.appendChild(link);
    });
    container.appendChild(
      el('a', { className: 'partner-see-all', href: PAGE_URL, text: 'See all partners' })
    );
    if (section) section.hidden = false;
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
    EMAIL: EMAIL,
  };

  if (typeof document !== 'undefined') {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }
})(typeof window !== 'undefined' ? window : globalThis);
