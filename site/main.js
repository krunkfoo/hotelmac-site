/* The Hotel Mac & Suites: small vanilla JS (nav, tracking, UTM pass-through, lightbox) */
(function () {
  'use strict';
  var d = document, w = window;
  w.dataLayer = w.dataLayer || [];

  // Nav toggle
  var t = d.querySelector('.nav-toggle'), nav = d.getElementById('site-nav');
  if (t && nav) {
    t.addEventListener('click', function () {
      var o = nav.classList.toggle('open');
      t.setAttribute('aria-expanded', o ? 'true' : 'false');
    });
    d.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && nav.classList.contains('open')) { nav.classList.remove('open'); t.setAttribute('aria-expanded', 'false'); t.focus(); }
    });
  }

  // UTM pass-through to booking-engine links (kept for the session)
  var utm = {};
  try {
    var q = new URLSearchParams(w.location.search), has = false;
    q.forEach(function (v, k) { if (/^utm_/i.test(k) || k.toLowerCase() === 'fbclid') { utm[k] = v; has = true; } });
    if (has) { w.sessionStorage.setItem('hm_utm', JSON.stringify(utm)); }
    else { var s = w.sessionStorage.getItem('hm_utm'); if (s) utm = JSON.parse(s) || {}; }
  } catch (e) { /* storage may be blocked; fine */ }
  var keys = Object.keys(utm);
  if (keys.length) {
    d.querySelectorAll('a[href*="onressystems"]').forEach(function (a) {
      try {
        var u = new URL(a.href);
        keys.forEach(function (k) { u.searchParams.set(k, utm[k]); });
        a.href = u.toString();
      } catch (e) { /* ignore */ }
    });
  }

  // Click tracking
  d.addEventListener('click', function (e) {
    var a = e.target.closest ? e.target.closest('a[data-track]') : null;
    if (!a) return;
    w.dataLayer.push({
      event: a.getAttribute('data-track'),
      link_location: a.getAttribute('data-loc') || 'page',
      link_url: a.getAttribute('href')
    });
    if (typeof w.fbq === 'function') {
      var ev = a.getAttribute('data-track'), loc = a.getAttribute('data-loc') || 'page';
      if (ev === 'booking_click') w.fbq('track', 'InitiateCheckout', { content_name: 'Hotel Mac booking engine', link_location: loc });
      else if (ev === 'call_click') w.fbq('track', 'Contact', { method: 'call' });
      else if (ev === 'text_click') w.fbq('track', 'Contact', { method: 'text' });
      else if (ev === 'email_click') w.fbq('track', 'Contact', { method: 'email' });
    }
  });

  // Gallery lightbox
  var lb = d.getElementById('lb');
  if (lb && typeof lb.showModal === 'function') {
    var img = lb.querySelector('img'), cap = lb.querySelector('p');
    d.querySelectorAll('.gal button').forEach(function (b) {
      b.addEventListener('click', function () {
        img.src = b.getAttribute('data-full'); img.alt = b.getAttribute('data-alt') || '';
        cap.textContent = b.getAttribute('data-alt') || '';
        lb.showModal();
      });
    });
    lb.addEventListener('click', function (e) { if (e.target === lb || e.target.hasAttribute('data-close')) lb.close(); });
  }
})();
