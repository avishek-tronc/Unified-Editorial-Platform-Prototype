/* Shared helpers for all pages */

// ----- global "processing" spinner: shown while any request to the server is in flight -----
const UEPBusy = (() => {
  let count = 0; let showTimer = null; let shownAt = 0; let el = null;
  const QUIET = /\/api\/track\//; // background usage tracking never shows the spinner
  function node() {
    if (el) return el;
    el = document.createElement('div');
    el.className = 'busy-indicator';
    el.setAttribute('role', 'status');
    el.setAttribute('aria-live', 'polite');
    el.innerHTML = '<span class="busy-spinner" aria-hidden="true"></span><span class="busy-label">Processing…</span>';
    document.body.appendChild(el);
    return el;
  }
  function start(label) {
    count += 1;
    if (count === 1) {
      clearTimeout(showTimer);
      showTimer = setTimeout(() => {
        if (!count) return;
        const n = node();
        n.querySelector('.busy-label').textContent = label || 'Processing…';
        n.classList.add('show');
        document.documentElement.classList.add('is-busy');
        shownAt = Date.now();
      }, 150); // skip the spinner for very fast requests
    }
  }
  function stop() {
    count = Math.max(0, count - 1);
    if (count) return;
    clearTimeout(showTimer);
    const wait = shownAt ? Math.max(0, 350 - (Date.now() - shownAt)) : 0; // no flicker
    setTimeout(() => {
      if (count) return;
      if (el) el.classList.remove('show');
      document.documentElement.classList.remove('is-busy');
      shownAt = 0;
    }, wait);
  }
  /** Wraps any promise (or async function) so the spinner shows while it runs. */
  async function wrap(work, label) {
    start(label);
    try { return await (typeof work === 'function' ? work() : work); } finally { stop(); }
  }
  if (window.fetch && !window.fetch.__uepBusy) {
    const orig = window.fetch.bind(window);
    const patched = (input, init) => {
      const url = typeof input === 'string' ? input : (input && input.url) || '';
      if (QUIET.test(url)) return orig(input, init);
      const method = ((init && init.method) || 'GET').toUpperCase();
      const label = init && init.body instanceof FormData ? 'Uploading and processing…' : method === 'GET' ? 'Loading…' : 'Processing…';
      return wrap(() => orig(input, init), label);
    };
    patched.__uepBusy = true;
    window.fetch = patched;
  }
  return { start, stop, wrap };
})();

if (window.Chart) { Chart.defaults.font.family = 'Roboto, Helvetica, Arial, sans-serif'; Chart.defaults.color = '#4a4a52'; }
const UEP = (() => {
  // IA-02: a device ID per browser, a UUID v4 like S1 uses, sent with every API call so the
  // Integrity Office can correlate devices with activity (and with known paper-mill devices).
  function deviceId() {
    const KEY = 'uep.device.v1';
    try {
      let id = localStorage.getItem(KEY);
      if (!/^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i.test(id || '')) {
        id = crypto.randomUUID ? crypto.randomUUID() : 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, c => {
          const r = crypto.getRandomValues(new Uint8Array(1))[0] & 15;
          return (c === 'x' ? r : (r & 3) | 8).toString(16);
        });
        localStorage.setItem(KEY, id);
      }
      return id;
    } catch (e) { return ''; }
  }

  async function api(url, opts = {}) {
    const o = { credentials: 'same-origin', ...opts };
    const dev = deviceId();
    if (dev) o.headers = { 'X-UEP-Device': dev, ...(o.headers || {}) };
    if (o.body && !(o.body instanceof FormData)) {
      o.headers = { 'Content-Type': 'application/json', ...(o.headers || {}) };
      o.body = JSON.stringify(o.body);
    }
    const res = await fetch(url, o);
    if (res.status === 401) { location.href = '/login'; throw new Error('Not logged in'); }
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || `Request failed (${res.status})`);
    return data;
  }

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  }

  function fmtDate(iso, withTime = true) {
    if (!iso) return '—';
    const d = new Date(iso);
    const opts = withTime ? { day: '2-digit', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit' } : { day: '2-digit', month: 'short', year: 'numeric' };
    return d.toLocaleString(undefined, opts);
  }

  function fmtElapsed(hours) {
    if (hours < 1) return `${Math.max(1, Math.round(hours * 60))} min`;
    if (hours < 24) return `${hours.toFixed(1)} h`;
    const d = Math.floor(hours / 24);
    const h = Math.round(hours - d * 24);
    return `${d} d ${h} h`;
  }

  function scoreColor(score) {
    return score > 6 ? 'var(--green)' : score > 4 ? 'var(--amber)' : 'var(--red)';
  }

  function toast(msg, ms = 2600) {
    const t = document.createElement('div');
    t.className = 'toast';
    t.textContent = msg;
    document.body.appendChild(t);
    setTimeout(() => t.remove(), ms);
  }

  // ----- person logo beside "Signed in as": one look per role -----
  const ROLE_BADGE = {
    // pen nib: the author writes and submits the MSC
    Author: { color: '#12805c', glyph: '<path d="M-3.2 3.2 L1.6 -1.6 L3.2 0 L-1.6 4.8 Z M2.2 -2.2 L3 -3 L4.6 -1.4 L3.8 -0.6 Z" fill="#fff"/>' },
    // clipboard tick: the editor manages and decides
    Editor: { color: '#0039a6', glyph: '<rect x="-3.2" y="-3.4" width="6.4" height="7.6" rx="1" fill="none" stroke="#fff" stroke-width="1.2"/><path d="M-1.7 0.6 L-0.4 1.9 L1.9 -0.8" fill="none" stroke="#fff" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>' },
    // magnifier: the reviewer examines the MSC
    Reviewer: { color: '#6d3fc0', glyph: '<circle cx="-0.8" cy="-0.8" r="2.6" fill="none" stroke="#fff" stroke-width="1.3"/><path d="M1.2 1.2 L3.6 3.6" stroke="#fff" stroke-width="1.6" stroke-linecap="round"/>' },
    // shield: the Publishing Integrity Office screens and protects the record (IA-01)
    PIO: { color: '#9a3412', glyph: '<path d="M0 -4.2 L3.6 -2.8 V0.4 C3.6 2.6 2 4 0 4.8 C-2 4 -3.6 2.6 -3.6 0.4 V-2.8 Z" fill="none" stroke="#fff" stroke-width="1.2" stroke-linejoin="round"/><path d="M-1.5 0.2 L-0.3 1.4 L1.7 -0.9" fill="none" stroke="#fff" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"/>' }
  };
  function personIcon(role) {
    const b = ROLE_BADGE[role] || ROLE_BADGE.Author;
    return `<span class="person-logo role-${esc(String(role).toLowerCase())}" title="${esc(role)}" aria-label="${esc(role)}" role="img">
      <svg viewBox="0 0 32 32" width="26" height="26" aria-hidden="true">
        <circle cx="16" cy="16" r="15" fill="#fff"/>
        <circle cx="16" cy="12.2" r="5.2" fill="${b.color}"/>
        <path d="M6.2 26.4 C7.4 20.6 11.2 18.6 16 18.6 C20.8 18.6 24.6 20.6 25.8 26.4 C23.2 28.8 19.8 30 16 30 C12.2 30 8.8 28.8 6.2 26.4 Z" fill="${b.color}"/>
        <g transform="translate(25.4 24.6)"><circle r="6" fill="${b.color}" stroke="#fff" stroke-width="1.4"/>${b.glyph}</g>
      </svg></span>`;
  }

  // ----- illustrated avatars: one stable face per person, with the role's logo as a badge -----
  // Look (skin, hair, clothes, glasses) is picked from a hash of the name only, so the same person
  // always gets the same avatar on every page. Role decides the ring, background tint and badge.
  const ROLE_TINT = { Author: '#e3f6ee', Editor: '#e6ebf6', Reviewer: '#efe8fb', PIO: '#fbeee6' };
  const SKIN = ['#f6d5b8', '#eec39a', '#d9a273', '#b97d4e', '#8d5a36', '#6a4226'];
  const HAIR = ['#2b1d14', '#4a2f1d', '#7a4b26', '#b8863b', '#8e8e8e', '#1c1c24', '#a0522d'];
  const CLOTH = ['#0039a6', '#12805c', '#6d3fc0', '#0e6a7d', '#b45309', '#3361b8', '#8e2f8a', '#2d3e50'];
  let avatarSeq = 0;
  function nameHash(str) {
    let h = 2166136261;
    for (const c of String(str || '').toLowerCase()) { h ^= c.codePointAt(0); h = Math.imul(h, 16777619); }
    return h >>> 0;
  }
  const plainName = n => String(n || '').replace(/^(prof|dr|mr|mrs|ms)\.?\s+/i, '').replace(/\s*\((author|editor|reviewer|publishing integrity office)\)\s*$/i, '').trim();
  function avatarSvg(name, role, size) {
    const h = nameHash(plainName(name));
    const pick = (arr, shift) => arr[(h >>> shift) % arr.length];
    const skin = pick(SKIN, 0); const hair = pick(HAIR, 4); const cloth = pick(CLOTH, 8);
    const style = (h >>> 12) % 6; const glasses = ((h >>> 16) % 10) < 3;
    const b = ROLE_BADGE[role] || ROLE_BADGE.Author;
    const id = `uepav${++avatarSeq}`;
    const back = style === 1 ? `<path d="M19 26 C18 40 19 50 22 54 H42 C45 50 46 40 45 26 Z" fill="${hair}"/>` : '';
    const top = [
      `<path d="M20.5 28 C20 15 44 15 43.5 28 C41 21.5 27 20 20.5 28 Z" fill="${hair}"/>`,
      `<path d="M20.5 29 C19.5 14 44.5 14 43.5 29 C42 22 34 19.5 28 21 C25 22 22 25 20.5 29 Z" fill="${hair}"/>`,
      `<circle cx="32" cy="12.5" r="5" fill="${hair}"/><path d="M20.5 28 C20 16 44 16 43.5 28 C41 22 23 22 20.5 28 Z" fill="${hair}"/>`,
      [[23, 20], [27, 16.5], [32, 15.5], [37, 16.5], [41, 20], [21.5, 25], [42.5, 25]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="4.2" fill="${hair}"/>`).join(''),
      `<path d="M20.6 27 C20.6 23 22 21 23.5 20.5 L23.5 27 Z M43.4 27 C43.4 23 42 21 40.5 20.5 L40.5 27 Z" fill="${hair}"/>`,
      `<path d="M20.5 28 C20 15 44 15 43.5 28 C42 23 38 19 30 20.5 C26 21.5 23 24 20.5 28 Z" fill="${hair}"/><path d="M30 20.5 C35 20 40 22 43.5 27" fill="none" stroke="rgba(0,0,0,.18)" stroke-width="1"/>`
    ][style];
    const specs = glasses ? '<g fill="none" stroke="#2b2b33" stroke-width="1.2"><circle cx="27.5" cy="29.5" r="3.4"/><circle cx="36.5" cy="29.5" r="3.4"/><path d="M30.9 29.5 H33.1"/></g>' : '';
    return `<svg viewBox="0 0 64 64" width="${size}" height="${size}" aria-hidden="true" style="overflow:visible">
      <defs><clipPath id="${id}"><circle cx="32" cy="32" r="30"/></clipPath></defs>
      <circle cx="32" cy="32" r="30" fill="${ROLE_TINT[role] || '#eef0f4'}"/>
      <g clip-path="url(#${id})">${back}
        <path d="M10 64 C11 50 20 44 32 44 C44 44 53 50 54 64 Z" fill="${cloth}"/>
        <path d="M28 40 H36 V46 C34 48 30 48 28 46 Z" fill="${skin}"/>
        <path d="M28.5 44 L32 48 L35.5 44" fill="none" stroke="#fff" stroke-width="1.4" stroke-linejoin="round"/>
        <ellipse cx="32" cy="29" rx="11.5" ry="13" fill="${skin}"/>
        <ellipse cx="20.6" cy="30" rx="1.8" ry="2.6" fill="${skin}"/><ellipse cx="43.4" cy="30" rx="1.8" ry="2.6" fill="${skin}"/>
        ${top}
        <circle cx="27.5" cy="29.5" r="1.35" fill="#2b2b33"/><circle cx="36.5" cy="29.5" r="1.35" fill="#2b2b33"/>
        ${specs}
        <path d="M28.6 35.4 Q32 38.2 35.4 35.4" fill="none" stroke="#8a4a3a" stroke-width="1.4" stroke-linecap="round"/>
      </g>
      <circle cx="32" cy="32" r="30" fill="none" stroke="${b.color}" stroke-width="2.4"/>
      <g transform="translate(53 53) scale(1.55)"><circle r="6" fill="${b.color}" stroke="#fff" stroke-width="1.3"/>${b.glyph}</g>
    </svg>`;
  }
  /** Illustrated avatar for a person, with their role's logo as a badge. size in px. */
  function avatar(name, role, size = 32) {
    const label = `${plainName(name) || role}${role ? ` (${role})` : ''}`;
    return `<span class="uep-avatar" style="width:${size}px;height:${size}px" title="${esc(label)}" role="img" aria-label="${esc(label)}">${avatarSvg(name, role, size)}</span>`;
  }
  /** Avatar + name, for table cells and lists. */
  function personChip(name, role, sub) {
    if (!name) return '<span class="muted">—</span>';
    return `<span class="person-chip">${avatar(name, role, 26)}<span class="person-chip-text"><span class="person-chip-name">${esc(name)}</span>${sub ? `<span class="person-chip-sub">${sub}</span>` : ''}</span></span>`;
  }
  /** Small legend of the three role logos. */
  function roleLegend() {
    const what = { Author: 'writes & submits MSCs', Editor: 'assigns & decides', Reviewer: 'reviews & annotates' };
    return `<span class="role-legend">${Object.keys(what).map(r => `<span class="role-legend-item">${personIcon(r)}<b>${r}</b><small>${what[r]}</small></span>`).join('')}</span>`;
  }

  async function initTopbar(active) {
    const me = await api('/api/me');
    UEP.me = me;
    const bar = document.querySelector('.topbar');
    if (!bar) return me;
    const nav = me.role === 'Author'
      ? `<a href="/author" class="${active === 'author' ? 'active' : ''}">MSC Upload</a>`
      // Integrity Office: Publishing Integrity Office staff only (IA-01).
      : me.role === 'PIO' ? `<a href="/integrity" class="${active === 'integrity' ? 'active' : ''}" title="Quarantine queue, Restricted Accept, tools and communications">Integrity Office</a>`
      : `<a href="/dashboard" class="${active === 'dashboard' ? 'active' : ''}">${me.role === 'Reviewer' ? 'My assigned MSCs' : 'MSC Dashboard'}</a>`
        // Outline Tool: the reviewer's private notes. Reviewers only, never shown to Author or Editor.
        + (me.role === 'Reviewer' ? `<a href="/outline" class="${active === 'outline' ? 'active' : ''}" title="Your private review notes">Outline Tool</a>` : '')
        // Editorial Team: directory of editors and their MSCs. Editors only, never shown to Author or Reviewer.
        + (me.role === 'Editor' ? `<a href="/editors" class="${active === 'editors' ? 'active' : ''}" title="All editors, their assigned MSCs and decisions">Editorial Team</a>` : '');
    // Documentation: requirements and release notes, the far-right tab for every role.
    const docsNav = `<a href="/documentation" class="docs-link ${active === 'documentation' ? 'active' : ''}" title="Requirements (use cases, flows) and release notes">Documentation</a>`;
    bar.innerHTML = `
      <div class="utility">
        <span class="site active">Unified Editorial Platform</span>
        <span class="spacer"></span>
        <span class="user">${me.role === 'Reviewer' ? avatar(me.displayName, me.role, 28) : personIcon(me.role)}Signed in as&nbsp;<b>${esc(me.displayName)}</b></span>
        <span class="sep"></span>
        <a href="/metrics" class="metrics-link ${active === 'metrics' ? 'active' : ''}" title="Usage analytics &amp; audit trail">Usage Metrics</a>
        <span class="sep"></span>
        <button class="small" id="logoutBtn">Log out</button>
      </div>
      <div class="mainbar">
        <div class="logo"><span class="name">Unified Editorial Platform</span><span class="tagline">ACS Publications · Editorial Office</span></div>
        <span class="role">${esc(me.role === 'PIO' ? 'Publishing Integrity Office' : me.role)} view</span>
        <span class="spacer"></span>
        <nav>${nav}${docsNav}</nav>
      </div>`;
    document.getElementById('logoutBtn').onclick = async () => {
      stopTracking();
      await api('/api/logout', { method: 'POST' });
      location.href = '/login';
    };
    startTracking();
    return me;
  }

  // ----- usage tracking: page view, heartbeat while visible, beacon on leave -----
  let hbTimer = null; let tracking = false;
  function post(url, body) {
    return fetch(url, { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body || {}) }).catch(() => {});
  }
  function beat() { if (document.visibilityState === 'visible') post('/api/track/heartbeat'); }
  function startTracking() {
    if (tracking) return;
    tracking = true;
    post('/api/track/page', { path: location.pathname + location.search, title: document.title });
    hbTimer = setInterval(beat, 20000);
    document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible') beat(); });
    window.addEventListener('pagehide', () => {
      if (!tracking) return;
      if (navigator.sendBeacon) navigator.sendBeacon('/api/track/leave', new Blob(['{}'], { type: 'text/plain' }));
      else post('/api/track/leave');
    });
  }
  function stopTracking() { tracking = false; clearInterval(hbTimer); }

  // ----- journal cover thumbnails (current issue cover from pubs.acs.org) -----
  function journalCover(j, size = 'md') {
    if (!j) return '';
    const label = `${j.name} — current issue cover`;
    return `<a class="jcover jcover-${size}" href="${esc(j.homepage || '#')}" target="_blank" rel="noopener" title="${esc(label)}">
      <img src="${esc(j.cover || '')}" alt="${esc(label)}" loading="lazy" referrerpolicy="no-referrer"
        data-short="${esc(j.shortName)}" data-name="${esc(j.name)}" onerror="UEP.coverFallback(this)"></a>`;
  }
  // If the cover can't be loaded (offline, CDN blocked), draw a plain journal-style cover instead.
  function coverFallback(img) {
    img.onerror = null;
    const words = img.dataset.short.length > 12 ? img.dataset.short.split(' ') : [img.dataset.short];
    const lines = words.map((w, i) => `<text x="130" y="${170 + i * 34}" font-size="30" font-weight="700" text-anchor="middle" fill="#fff" font-family="Roboto,Arial,sans-serif">${esc(w)}</text>`).join('');
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 260 345"><rect width="260" height="345" fill="#0039a6"/><rect y="0" width="260" height="10" fill="#fdc82f"/>
      <circle cx="210" cy="290" r="90" fill="#412bfd" opacity=".55"/><circle cx="40" cy="70" r="60" fill="#3361b8" opacity=".5"/>${lines}
      <text x="130" y="320" font-size="13" text-anchor="middle" fill="#e6ebf6" font-family="Roboto,Arial,sans-serif">ACS Publications</text></svg>`;
    img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
    img.closest('.jcover').classList.add('fallback');
  }


  // ---- Final decisions: one colour + icon per decision, used on every page ----
  const DEC_SVG = {
    Accept: '<path d="M5 12.5l4.2 4.2L19 7" fill="none" stroke="currentColor" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>',
    Reject: '<path d="M7 7l10 10M17 7L7 17" fill="none" stroke="currentColor" stroke-width="2.8" stroke-linecap="round"/>',
    Revise: '<path d="M4 20h4.5L19 9.5 14.5 5 4 15.5V20z" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round"/><path d="M12.5 7l4.5 4.5" stroke="currentColor" stroke-width="2.2"/>',
    'Assign to PE': '<circle cx="9" cy="8" r="3.4" fill="none" stroke="currentColor" stroke-width="2.2"/><path d="M3 19.5c.6-3.4 3-5.3 6-5.3 1.4 0 2.6.4 3.6 1.1" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/><path d="M14.5 17.5h6.5M18.2 14.6l2.9 2.9-2.9 2.9" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>',
    Transfer: '<path d="M4 8h13M14 4.8L17.2 8 14 11.2M20 16H7M10 12.8L6.8 16l3.2 3.2" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>',
    Pending: '<circle cx="12" cy="12" r="8" fill="none" stroke="currentColor" stroke-width="2.2"/><path d="M12 7.5V12l3 2" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/>',
    'Transfer-Rejected': '<path d="M3.5 8h11M11.5 4.8L14.7 8l-3.2 3.2" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/><path d="M14 14l6 6M20 14l-6 6" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/>'
  };
  const DECISION_META = {
    Accept: { cls: 'accept', label: 'Accept', color: '#12805c' },
    Reject: { cls: 'reject', label: 'Reject', color: '#c0392b' },
    Revise: { cls: 'revise', label: 'Revise', color: '#b45309' },
    'Assign to PE': { cls: 'pe', label: 'Assign to PE', color: '#0e6a7d' },
    Transfer: { cls: 'transfer', label: 'Transfer', color: '#6d3fc0' },
    Pending: { cls: 'pending', label: 'Pending', color: '#7b8496' },
    'Transfer-Rejected': { cls: 'transfer-rejected', label: 'Transfer-Rejected', color: '#5b3f8f' }
  };
  /** Inline SVG icon for a decision (inherits the text colour). */
  function decisionIcon(type, size = 14) {
    const svg = DEC_SVG[type] || DEC_SVG.Pending;
    return `<svg class="dec-ico" width="${size}" height="${size}" viewBox="0 0 24 24" aria-hidden="true">${svg}</svg>`;
  }
  /** Coloured decision badge with icon, e.g. decisionBadge('Revise', ' (Minor)'). */
  function decisionBadge(type, extra = '', opts = {}) {
    const meta = DECISION_META[type] || DECISION_META.Pending;
    const text = opts.label || meta.label;
    return `<span class="dec-badge dec-${meta.cls}" title="${esc(opts.title || `Final decision: ${text}${extra}`)}">${decisionIcon(type, 13)}<span>${esc(text)}${esc(extra)}</span></span>`;
  }
  /** Inner HTML for a decision choice button / radio label. */
  function decisionChoice(type, label, suffix = '') {
    return `<span class="dec-choice-ico">${decisionIcon(type, 18)}</span><span>${label || esc((DECISION_META[type] || {}).label || type).toUpperCase()}${suffix}</span>`;
  }
  /** Journal acronym (e.g. JACS) for compact tables; full name stays in tooltips. */
  function journalAcronym(j) { return j ? (j.acronym || j.shortName || j.id) : ''; }

  return { me: null, deviceId, api, esc, fmtDate, fmtElapsed, scoreColor, toast, initTopbar, personIcon, avatar, personChip, roleLegend, journalCover, coverFallback, decisionIcon, decisionBadge, decisionChoice, journalAcronym, DECISION_META, busy: UEPBusy.wrap };
})();
