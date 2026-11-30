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

/* Around Town planner: filters places by chip and by the days of the stay (approximate rules) */
(function () {
  'use strict';
  var d = document, root = d.getElementById('planner');
  if (!root) return;
  var DOW = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
  var MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  var arrive = d.getElementById('pl-arrive'), leave = d.getElementById('pl-leave');
  var grid = d.getElementById('pl-grid'), status = d.getElementById('pl-status'), empty = d.getElementById('pl-empty');
  var clearDates = d.getElementById('pl-cleardates'), clearChips = d.getElementById('pl-clearchips');
  var chips = [].slice.call(root.querySelectorAll('.chip'));
  var cards = [].slice.call(grid.querySelectorAll('.place')).map(function (el, i) {
    return { el: el, i: i, tags: el.getAttribute('data-tags').split(' '), rule: JSON.parse(el.getAttribute('data-rule')), badge: el.querySelector('[data-badge]') };
  });

  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function parse(s) { var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(s || ''); return m ? Date.UTC(+m[1], +m[2] - 1, +m[3]) : null; }
  function iso(ts) { var t = new Date(ts); return t.getUTCFullYear() + '-' + pad(t.getUTCMonth() + 1) + '-' + pad(t.getUTCDate()); }
  function label(ts) { var t = new Date(ts); return DOW[t.getUTCDay()] + ' ' + MON[t.getUTCMonth()] + ' ' + t.getUTCDate(); }
  function laToday() {
    var parts = new Intl.DateTimeFormat('en-US', { timeZone: 'America/Los_Angeles', year: 'numeric', month: '2-digit', day: '2-digit' }).formatToParts(new Date()), o = {};
    parts.forEach(function (p) { o[p.type] = p.value; });
    return Date.UTC(+o.year, +o.month - 1, +o.day);
  }
  var DAY = 86400000;

  // Returns null (not on) or {q: qualifier} for one day
  function dayMatch(r, ts) {
    var t = new Date(ts), dow = t.getUTCDay(), mo = t.getUTCMonth() + 1, dom = t.getUTCDate();
    var inMonths = !r.months || (mo >= r.months[0] && mo <= r.months[1]);
    if (r.type === 'days') {
      if (inMonths && r.days.indexOf(dow) > -1) return { q: '' };
      if (r.maybe && r.maybe.indexOf(dow) > -1) return { q: r.maybeq || '' };
      return null;
    }
    if (r.type === 'nth') {
      return (inMonths && dow === r.dow && Math.floor((dom - 1) / 7) + 1 === r.nth) ? { q: '' } : null;
    }
    if (r.type === 'check' && r.hl && r.hl.days.indexOf(dow) > -1) return { q: r.hl.note };
    return null;
  }

  function evaluate(c, start, end) {
    var r = c.rule;
    if (r.type === 'daily') return { s: 'daily', text: 'Open daily' };
    if (r.type === 'other') return { s: 'other', text: r.badge };
    var plain = [], byQ = {}, qs = [];
    for (var ts = start; ts <= end; ts += DAY) {
      var m = dayMatch(r, ts);
      if (!m) continue;
      if (!m.q) plain.push(label(ts));
      else { if (!byQ[m.q]) { byQ[m.q] = []; qs.push(m.q); } byQ[m.q].push(label(ts)); }
    }
    if (!plain.length && !qs.length) {
      return r.type === 'check' ? { s: 'check', text: r.badge } : { s: 'off', text: 'Not on your dates' };
    }
    var parts = [];
    if (plain.length) parts.push(cap(plain));
    qs.forEach(function (q) { parts.push(cap(byQ[q]) + ' (' + q + ')'); });
    var txt = 'On during your stay: ' + parts.join('; ');
    if (r.type === 'check') txt += '. ' + r.badge + '.';
    return { s: 'on', text: txt };
  }
  function cap(a) { return a.length > 5 ? a.slice(0, 5).join(', ') + ' and ' + (a.length - 5) + ' more' : a.join(', '); }

  function range() {
    var a = parse(arrive.value), l = parse(leave.value);
    if (a === null && l === null) return null;
    if (a === null) a = l;
    if (l === null || l < a) l = a;
    if (l - a > 120 * DAY) l = a + 120 * DAY;
    return { a: a, l: l };
  }

  var ORDER = { on: 0, daily: 1, check: 2, off: 3, other: 4 };
  function update() {
    var rg = range();
    var active = chips.filter(function (b) { return b.getAttribute('aria-pressed') === 'true'; }).map(function (b) { return b.getAttribute('data-chip'); });
    clearChips.hidden = !active.length;
    clearDates.hidden = !(arrive.value || leave.value);
    var shown = [];
    cards.forEach(function (c) {
      var ok = active.every(function (t) { return c.tags.indexOf(t) > -1; });
      c.el.hidden = !ok;
      c.res = rg ? evaluate(c, rg.a, rg.l) : null;
      if (ok) shown.push(c);
      var s = c.res ? c.res.s : (c.rule.type === 'daily' ? 'daily' : '');
      c.el.classList.toggle('is-off', s === 'off');
      if (c.res) { c.badge.textContent = c.res.text; c.badge.hidden = false; c.badge.className = 'plb ' + c.res.s; }
      else if (c.rule.type === 'daily') { c.badge.textContent = 'Open daily'; c.badge.hidden = false; c.badge.className = 'plb daily'; }
      else { c.badge.textContent = ''; c.badge.hidden = true; }
    });
    var sorted = cards.slice().sort(function (x, y) {
      var ox = x.res ? ORDER[x.res.s] : 0, oy = y.res ? ORDER[y.res.s] : 0;
      return ox - oy || x.i - y.i;
    });
    sorted.forEach(function (c) { grid.appendChild(c.el); });
    empty.hidden = shown.length > 0;
    var msg = 'Showing ' + (shown.length === cards.length ? 'all ' : shown.length + ' of ') + cards.length + ' places';
    if (rg) {
      var onN = shown.filter(function (c) { return c.res.s === 'on' || c.res.s === 'daily'; }).length;
      msg += ' for ' + (rg.a === rg.l ? label(rg.a) : label(rg.a) + ' to ' + label(rg.l)) + '. ' + onN + ' open or on during your stay';
    }
    status.textContent = msg + '.';
  }

  var today = laToday();
  arrive.min = leave.min = iso(today);
  arrive.addEventListener('change', function () {
    if (parse(arrive.value) !== null) { leave.min = arrive.value; if (parse(leave.value) !== null && parse(leave.value) < parse(arrive.value)) leave.value = arrive.value; }
    update();
  });
  leave.addEventListener('change', function () {
    if (parse(leave.value) !== null && parse(arrive.value) !== null && parse(leave.value) < parse(arrive.value)) arrive.value = leave.value;
    update();
  });
  d.getElementById('pl-weekend').addEventListener('click', function () {
    var dow = new Date(today).getUTCDay();
    var add = (5 - dow + 7) % 7; // next Friday, or today if it is Friday
    var fri = today + add * DAY;
    arrive.value = iso(fri); leave.min = arrive.value; leave.value = iso(fri + 2 * DAY);
    update();
  });
  clearDates.addEventListener('click', function () { arrive.value = ''; leave.value = ''; leave.min = iso(today); update(); arrive.focus(); });
  chips.forEach(function (b) {
    b.addEventListener('click', function () {
      b.setAttribute('aria-pressed', b.getAttribute('aria-pressed') === 'true' ? 'false' : 'true');
      update();
    });
  });
  clearChips.addEventListener('click', function () {
    chips.forEach(function (b) { b.setAttribute('aria-pressed', 'false'); });
    update(); chips[0].focus();
  });
  update();
})();
