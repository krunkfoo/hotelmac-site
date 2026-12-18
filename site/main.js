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

  // Date parameters are not confirmed; submit to the existing URL and retain its UTM handoff.
  var dateForm = d.querySelector('[data-booking-form]');
  if (dateForm) {
    var arrival = d.getElementById('home-arrival'), departure = d.getElementById('home-departure');
    var now = new Date(), today = now.getFullYear() + '-' + String(now.getMonth() + 1).padStart(2, '0') + '-' + String(now.getDate()).padStart(2, '0');
    arrival.min = departure.min = today;
    arrival.addEventListener('change', function () {
      departure.min = arrival.value || today;
      if (departure.value && departure.value <= arrival.value) departure.value = '';
    });
    dateForm.addEventListener('submit', function (e) {
      var heroBooking = d.querySelector('.hero a[data-track="booking_click"]');
      if (heroBooking) { e.preventDefault(); w.location.assign(heroBooking.href); }
    });
  }

  // Click tracking
  d.addEventListener('click', function (e) {
    var a = e.target.closest ? e.target.closest('[data-track]') : null;
    if (!a) return;
    w.dataLayer.push({
      event: a.getAttribute('data-track'),
      link_location: a.getAttribute('data-loc') || 'page',
      link_url: a.getAttribute('href') || (a.form && a.form.action) || ''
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

/* Room filters: the complete room list remains readable without JavaScript. */
(function () {
  'use strict';
  var root = document.querySelector('.room-filters');
  if (!root) return;
  var chips = [].slice.call(root.querySelectorAll('[data-room-filter]'));
  var cards = [].slice.call(document.querySelectorAll('.room-card'));
  var clear = root.querySelector('[data-room-clear]');
  var status = root.querySelector('.room-filter-status');
  function update() {
    var active = chips.filter(function (b) { return b.getAttribute('aria-pressed') === 'true'; })
      .map(function (b) { return b.getAttribute('data-room-filter'); });
    var shown = 0;
    cards.forEach(function (card) {
      var tags = (card.getAttribute('data-room-filters') || '').split(' ');
      card.hidden = !active.every(function (key) { return tags.indexOf(key) !== -1; });
      if (!card.hidden) shown++;
    });
    document.querySelectorAll('.room-group').forEach(function (group) {
      group.hidden = !group.querySelector('.room-card:not([hidden])');
    });
    clear.hidden = !active.length;
    status.textContent = active.length ? 'Showing ' + shown + ' of ' + cards.length + ' rooms.' : '';
  }
  chips.forEach(function (button) {
    button.addEventListener('click', function () {
      button.setAttribute('aria-pressed', button.getAttribute('aria-pressed') === 'true' ? 'false' : 'true');
      update();
    });
  });
  clear.addEventListener('click', function () {
    chips.forEach(function (button) { button.setAttribute('aria-pressed', 'false'); });
    update();
  });
})();

/* Approved guest reviews only; no carousel markup is built for an empty feed. */
(function () {
  'use strict';
  var root = document.querySelector('[data-reviews]');
  if (!root) return;
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    root.classList.add('reduced');
    return;
  }
  var items = [].slice.call(root.querySelectorAll('.review-item'));
  var dots = [].slice.call(root.querySelectorAll('[data-review-dot]'));
  var list = root.querySelector('.review-list');
  var pause = root.querySelector('[data-review-pause]');
  var index = 0, paused = false, held = false, liveTimer;
  function show(next, manual) {
    index = (next + items.length) % items.length;
    if (manual) {
      list.setAttribute('aria-live', 'polite');
      window.clearTimeout(liveTimer);
      liveTimer = window.setTimeout(function () { list.setAttribute('aria-live', 'off'); }, 1200);
    }
    items.forEach(function (item, i) { item.classList.toggle('active', i === index); item.setAttribute('aria-hidden', i === index ? 'false' : 'true'); });
    dots.forEach(function (dot, i) { dot.setAttribute('aria-current', i === index ? 'true' : 'false'); });
  }
  root.querySelector('[data-review-prev]').addEventListener('click', function () { show(index - 1, true); });
  root.querySelector('[data-review-next]').addEventListener('click', function () { show(index + 1, true); });
  dots.forEach(function (dot, i) { dot.addEventListener('click', function () { show(i, true); }); });
  pause.addEventListener('click', function () { held = !held; pause.setAttribute('aria-pressed', held ? 'true' : 'false'); pause.textContent = held ? 'Play' : 'Pause'; });
  root.addEventListener('mouseenter', function () { paused = true; });
  root.addEventListener('mouseleave', function () { paused = false; });
  root.addEventListener('focusin', function () { paused = true; });
  root.addEventListener('focusout', function (e) { if (!root.contains(e.relatedTarget)) paused = false; });
  show(0);
  if (items.length > 1) {
    window.setInterval(function () { if (!paused && !held && !document.hidden) show(index + 1, false); }, 7000);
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

/* "Which building is mine?" 3D finder. Ported from the ChatGPT prototype; draws SVG, no libraries. */
(function () {
  'use strict';
  var d = document, w = window, fig = d.getElementById('finder');
  if (!fig || !fig.querySelector('template')) return;
  var sites = JSON.parse(fig.getAttribute('data-sites')), NS = 'http://www.w3.org/2000/svg';
  var sel = d.getElementById('finder-room'), info = fig.querySelector('.finder-info'), ctl = fig.querySelector('.finder-ctl');
  var stage = fig.querySelector('.finder-stage');
  stage.innerHTML = '<svg class="finder-svg" viewBox="0 0 680 490" role="img" aria-label="3D illustrated map of the three Hotel Mac buildings and guest parking" xmlns="' + NS + '"><g class="f-land"></g><g class="f-models"></g></svg>';
  var svg = stage.firstChild, land = svg.querySelector('.f-land'), models = svg.querySelector('.f-models');
  land.innerHTML = fig.querySelector('template').innerHTML;
  ctl.hidden = false;
  var angle = 0, flat = false, z = 1, active = -1;
  var shade = { historic: '#703e35', carriage: '#9b9993', annex: '#666668' };
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function idx(key) { for (var i = 0; i < sites.length; i++) if (sites[i].key === key) return i; return -1; }
  function pick(i, room) {
    active = i;
    var s = sites[i];
    d.querySelectorAll('.bcard').forEach(function (c) { c.classList.toggle('on', c.id === 'bld-' + s.key); });
    var head = room ? 'Room ' + esc(room) + ' is in the ' + esc(s.name) : esc(s.name);
    info.innerHTML = '<p><strong>' + head + '</strong><br>' + esc(s.addr) + ' &middot; ' + (s.key === 'parking' ? 'gated guest lot' : 'rooms ' + esc(s.rooms)) +
      '</p><a class="btn btn-line" href="' + esc(s.maps) + '" rel="noopener" data-track="map_click" data-loc="finder">Open in Google Maps</a>' +
      (s.key !== 'parking' ? '<p class="finder-note">Park in the gated lot at 21 Washington Ave. Your arrival message has the exact door.</p>' : '');
    draw();
  }
  function draw() {
    var c = Math.cos(angle) * z, s = Math.sin(angle) * z, h = flat ? 1 : 0.75, v = flat ? 0 : 0.662;
    var tx = 340 - 306 * c + 267 * s, ty = 245 - h * (306 * s + 267 * c);
    land.setAttribute('transform', 'matrix(' + [c, h * s, -s, h * c, tx, ty].join(' ') + ')');
    function map(x, y, b) { return [tx + x * c - y * s, ty + (x * s + y * c) * h - b * v]; }
    var out = '', tags = [];
    var order = sites.map(function (_, i) { return i; }).sort(function (a, b) { return map(sites[a].geo[0], sites[a].geo[1], 0)[1] - map(sites[b].geo[0], sites[b].geo[1], 0)[1]; });
    order.forEach(function (i) {
      var g = sites[i].geo, x = g[0], y = g[1], W = g[2], D = g[3], H = g[4], a = g[5] * Math.PI / 180, color = g[6], key = sites[i].key;
      function p(u, l, b) { return map(x + u * Math.cos(a) - l * Math.sin(a), y + u * Math.sin(a) + l * Math.cos(a), b); }
      function poly(pts, f, st) { out += '<polygon points="' + pts.map(function (q) { return q[0].toFixed(1) + ',' + q[1].toFixed(1); }).join(' ') + '" fill="' + f + '" stroke="' + (st || 'none') + '" stroke-width="2"/>'; }
      out += '<g class="f-b" data-i="' + i + '">';
      var cr = [[-W / 2, -D / 2], [W / 2, -D / 2], [W / 2, D / 2], [-W / 2, D / 2]];
      if (W) {
        if (!flat) for (var j = 0; j < 4; j++) {
          var u0 = cr[j][0], l0 = cr[j][1], u1 = cr[(j + 1) % 4][0], l1 = cr[(j + 1) % 4][1];
          var r = function (f, b) { return p(u0 + (u1 - u0) * f, l0 + (l1 - l0) * f, b); };
          if (r(0, 0)[0] < r(1, 0)[0]) continue;
          poly([r(0, 0), r(1, 0), r(1, H), r(0, H)], j % 2 ? shade[key] : color);
          if (key === 'carriage') for (var k0 = 3; k0 < H; k0 += 4) poly([r(0, k0), r(1, k0), r(1, k0 + 0.6), r(0, k0 + 0.6)], 'rgba(255,255,255,.4)');
          var count = j % 2 ? (key === 'historic' ? 3 : 2) : (key === 'historic' ? 7 : 5), rows = key === 'historic' ? 3 : key === 'carriage' ? 2 : 1;
          for (var row = 0; row < rows; row++) for (var k = 0; k < count; k++) {
            var m = (k + 0.5) / count, b = row * H / rows + 4, t = b + H / rows * 0.51, uu = 0.24 / count;
            poly([r(m - uu, b), r(m + uu, b), r(m + uu, t), r(m - uu, t)], (k + row + j) % 4 === 1 ? '#465366' : '#ffda88', '#4e3933');
          }
        }
        poly(cr.map(function (q) { return p(q[0], q[1], H); }), color, i === active ? '#ffcb52' : '#fff6de');
      } else if (i === active) {
        var cc = map(x, y, 0); out += '<circle cx="' + cc[0] + '" cy="' + cc[1] + '" r="37" fill="none" stroke="#ad6225" stroke-width="4"/>';
      }
      out += '</g>';
      var tp = map(x, y, H); tags.push([tp[0], tp[1], i]);
    });
    var e = map(60, 282, 0), used = [];
    var lx = Math.min(562, Math.max(119, e[0])), ly = e[1] > 381 ? e[1] - 89 : e[1] + 70;
    used.push([lx, ly], [lx + 28, ly], [lx - 28, ly]);
    out += '<g class="f-entry"><path d="M' + e[0] + ' ' + e[1] + ' L' + lx + ' ' + ly + '" stroke="#845119" stroke-width="3"/><circle cx="' + e[0] + '" cy="' + e[1] + '" r="8" fill="#ffc752" stroke="#422508" stroke-width="3"/>' +
      '<g transform="translate(' + lx + ' ' + ly + ')"><rect x="-111" y="-25" width="222" height="50" rx="10" fill="#ffdf91" stroke="#85501f"/><text font-family="system-ui,sans-serif" text-anchor="middle" fill="#402710"><tspan x="0" y="-4" font-size="14" font-weight="700">HOTEL GUEST ENTRY</tspan><tspan x="0" y="16" font-size="18">10 Cottage Ave</tspan></text></g></g>';
    tags.forEach(function (tg) {
      var X = tg[0], Y = tg[1], i = tg[2], left = Math.min(592, Math.max(88, X)), top = Math.max(20, Math.min(466, Y - 31));
      for (var tries = 0; tries < 12 && used.some(function (q) { return Math.abs(q[0] - left) < 171 && Math.abs(q[1] - top) < 38; }); tries++) top = top > 240 ? top - 40 : top + 40;
      used.push([left, top]);
      out += '<g class="f-b" data-i="' + i + '"><path d="M' + X + ' ' + Y + ' L' + left + ' ' + top + '" stroke="#1d2347" stroke-width="2"/><rect x="' + (left - 83) + '" y="' + (top - 17) + '" width="166" height="34" rx="17" fill="' + (i === active ? '#923e24' : '#1d2347') + '"/><text x="' + left + '" y="' + (top + 6) + '" text-anchor="middle" fill="#fff" font-family="system-ui,sans-serif" font-size="18">' + esc(sites[i].name) + '</text></g>';
    });
    models.innerHTML = out;
  }
  models.addEventListener('click', function (ev) { var g = ev.target.closest('.f-b'); if (g) { sel.value = ''; pick(+g.getAttribute('data-i')); } });
  sel.addEventListener('change', function () {
    var o = sel.options[sel.selectedIndex]; if (!o.value) return;
    pick(idx(o.getAttribute('data-b')), o.value);
    w.dataLayer.push({ event: 'room_finder', room: o.value });
  });
  ctl.addEventListener('click', function (ev) {
    var b = ev.target.closest('button'); if (!b) return;
    var f = b.getAttribute('data-f');
    if (f === 'reset') { z = 1; angle = 0; flat = false; }
    if (f === 'flat') flat = !flat;
    if (f === 'left') angle -= 0.3; if (f === 'right') angle += 0.3;
    if (f === 'in') z = Math.min(1.7, z * 1.15); if (f === 'out') z = Math.max(0.78, z * 0.87);
    var fb = ctl.querySelector('[data-f="flat"]'); fb.setAttribute('aria-pressed', flat ? 'true' : 'false'); fb.textContent = flat ? '3D view' : '2D view';
    draw();
  });
  var start = null;
  svg.addEventListener('pointerdown', function (e) { start = e.clientX; });
  svg.addEventListener('pointermove', function (e) { if (start != null && Math.abs(e.clientX - start) > 4) { angle += (e.clientX - start) * 0.006; start = e.clientX; draw(); } });
  w.addEventListener('pointerup', function () { start = null; });
  w.addEventListener('pointercancel', function () { start = null; });
  var q = /[?&]room=(\d{3})/.exec(w.location.search), pre = q && sel.querySelector('option[value="' + q[1] + '"]');
  if (pre) { sel.value = q[1]; pick(idx(pre.getAttribute('data-b')), q[1]); } else draw();
})();
