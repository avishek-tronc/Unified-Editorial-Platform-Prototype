/*
 * Editorial Assistant: conversational chatbot on the MSC Dashboard.
 * Editors only. The script does nothing for Authors, Reviewers or the
 * Integrity Office, and the server refuses /api/assistant/* for them too.
 *
 * Answers come from POST /api/assistant/ask (live dashboard data + the
 * knowledge base in src/assistant-kb.js). Actions in an answer drive the
 * dashboard through window.UEPDashboard.applyView (filters / MSC lists).
 */
(async () => {
  let me;
  try { me = await UEP.api('/api/me'); } catch (e) { return; }
  if (!me || me.role !== 'Editor') return;

  const { api, esc } = UEP;
  const KEY = 'uep.assistant.v1';
  const TZ = new Date().getTimezoneOffset();

  // ----- icons (original inline SVG) -----
  const BOT = (size = 40) => `<svg class="ea-bot" viewBox="0 0 64 64" width="${size}" height="${size}" aria-hidden="true">
    <defs><linearGradient id="eaG${size}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3361b8"/><stop offset="1" stop-color="#002c80"/></linearGradient></defs>
    <circle cx="32" cy="32" r="31" fill="url(#eaG${size})"/>
    <path d="M32 9 V15" stroke="#fdc82f" stroke-width="2.6" stroke-linecap="round"/><circle cx="32" cy="8" r="3.4" fill="#fdc82f"/>
    <rect x="14" y="16" width="36" height="29" rx="10" fill="#fff"/>
    <rect x="10.5" y="25" width="4" height="11" rx="2" fill="#cfdcf5"/><rect x="49.5" y="25" width="4" height="11" rx="2" fill="#cfdcf5"/>
    <rect x="19" y="22" width="26" height="15" rx="7" fill="#e6ebf6"/>
    <circle class="ea-eye" cx="26.5" cy="29.5" r="3" fill="#0039a6"/><circle class="ea-eye" cx="37.5" cy="29.5" r="3" fill="#0039a6"/>
    <path d="M27 40 Q32 43.5 37 40" fill="none" stroke="#0039a6" stroke-width="2.2" stroke-linecap="round"/>
    <path d="M20 50 H44 a4 4 0 0 1 4 4 V57 H16 V54 a4 4 0 0 1 4 -4 Z" fill="#fff" opacity=".92"/>
    <path d="M27 50.5 H37 V55 H27 Z" fill="#fdc82f"/><path d="M29 52.7 H35" stroke="#0039a6" stroke-width="1.2"/>
  </svg>`;
  const I = {
    send: '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M3.4 20.4 21 12 3.4 3.6 3.4 10.2 15.6 12 3.4 13.8Z" fill="currentColor"/></svg>',
    mic: '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><rect x="9" y="3" width="6" height="11" rx="3" fill="currentColor"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21M8.5 21h7" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>',
    book: '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M4 4.5A2.5 2.5 0 0 1 6.5 2H20v16H6.5A2.5 2.5 0 0 0 4 20.5Z M4 20.5A2.5 2.5 0 0 0 6.5 23H20v-5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M8 7h8M8 10.5h6" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>',
    chat: '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M4 5h16v11H9l-5 4Z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>',
    reset: '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M4 12a8 8 0 1 0 2.4-5.7M4 4v4.5h4.5" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    expand: '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M14 4h6v6M10 20H4v-6M20 4l-7 7M4 20l7-7" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/></svg>',
    close: '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
    compass: '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><circle cx="12" cy="12" r="9.5" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M15.8 8.2 13.4 13.4 8.2 15.8 10.6 10.6Z" fill="currentColor"/></svg>',
    search: '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M15.5 15.5 20 20" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>'
  };

  // ----- markup -----
  const root = document.createElement('div');
  root.className = 'ea-root';
  root.innerHTML = `
    <button type="button" class="ea-fab" id="eaFab" aria-label="Open the Editorial Assistant" aria-expanded="false">
      <span class="ea-fab-ring"></span>${BOT(58)}<span class="ea-fab-dot" id="eaDot"></span>
      <span class="ea-fab-tip">Ask the Editorial Assistant</span>
    </button>
    <section class="ea-panel" id="eaPanel" role="dialog" aria-label="Editorial Assistant" aria-hidden="true">
      <header class="ea-head">
        <div class="ea-head-av">${BOT(42)}<span class="ea-online" title="Online"></span></div>
        <div class="ea-head-txt"><b>Editorial Assistant</b><small>Live dashboard data · Editors only</small></div>
        <div class="ea-head-btns">
          <button type="button" id="eaKbBtn" title="Knowledge base" aria-label="Knowledge base">${I.book}</button>
          <button type="button" id="eaReset" title="New conversation" aria-label="New conversation">${I.reset}</button>
          <button type="button" id="eaExpand" title="Expand" aria-label="Expand">${I.expand}</button>
          <button type="button" id="eaClose" title="Close (Esc)" aria-label="Close">${I.close}</button>
        </div>
      </header>
      <div class="ea-views">
        <div class="ea-log" id="eaLog" aria-live="polite"></div>
        <div class="ea-kb hidden" id="eaKb">
          <div class="ea-kb-search">${I.search}<input type="search" id="eaKbQ" placeholder="Search the knowledge base…" aria-label="Search the knowledge base"></div>
          <div id="eaKbList"></div>
        </div>
      </div>
      <div class="ea-suggest hidden" id="eaSuggest" role="listbox"></div>
      <form class="ea-input" id="eaForm" autocomplete="off">
        <textarea id="eaQ" rows="1" maxlength="400" placeholder="Ask about MSCs, editors, throughput, delays…" aria-label="Your question"></textarea>
        <button type="button" class="ea-mic hidden" id="eaMic" title="Speak your question" aria-label="Speak your question">${I.mic}</button>
        <button type="submit" class="ea-send" id="eaSend" title="Send (Enter)" aria-label="Send">${I.send}</button>
      </form>
    </section>`;
  document.body.appendChild(root);
  document.body.classList.add('ea-on');
  const $ = id => document.getElementById(id);
  const panel = $('eaPanel'); const log = $('eaLog'); const input = $('eaQ');

  let kb = { categories: [], entries: [], samples: [] };
  try { kb = await api('/api/assistant/kb'); } catch (e) { /* chat still works */ }

  // ----- state (kept for the browser tab) -----
  let state = { open: false, big: false, msgs: [] };
  try { state = { ...state, ...JSON.parse(sessionStorage.getItem(KEY) || '{}') }; } catch (e) { /* ignore */ }
  const save = () => { state.msgs = state.msgs.slice(-40); sessionStorage.setItem(KEY, JSON.stringify(state)); };
  const asked = state.msgs.filter(m => m.from === 'me').map(m => m.text);
  let hIdx = asked.length;

  // ----- rendering -----
  const md = s => esc(s || '').replace(/\*\*(.+?)\*\*/g, '<b>$1</b>');
  const time = iso => new Date(iso).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  const meAvatar = () => UEP.avatar('Admin', 'Editor', 30);

  function chips(list, cls = '') {
    return `<div class="ea-chips ${cls}">${list.map(f => `<button type="button" class="ea-chip" data-q="${esc(f.question)}">${f.icon ? `<span>${f.icon}</span>` : ''}${esc(f.question)}</button>`).join('')}</div>`;
  }

  function welcomeHtml() {
    const hour = new Date().getHours();
    const hi = hour < 12 ? 'Good morning' : hour < 18 ? 'Good afternoon' : 'Good evening';
    return `<div class="ea-welcome">
      <div class="ea-welcome-av">${BOT(64)}</div>
      <h3>${hi}! I'm your Editorial Assistant.</h3>
      <p>I read the live MSC Dashboard and tell you what needs attention next. Try one of these:</p>
      <div class="ea-samples">${kb.samples.map(s => `<button type="button" class="ea-sample" data-q="${esc(s.question)}"><span class="ea-sample-ico">${s.icon}</span><span>${esc(s.question)}</span></button>`).join('')}</div>
      <p class="ea-hint">Tip: you can also ask about one MSC (e.g. “status of 1105”), an editor by name, or a journal (“delayed MSCs in JACS”).</p>
    </div>`;
  }

  function bars(list) {
    if (!list || !list.length) return '';
    return `<div class="ea-bars">${list.map(b => `<div class="ea-bar">
      <div class="ea-bar-lbl">${b.avatar ? UEP.avatar(b.avatar, b.role || 'Editor', 22) : ''}<span class="ea-bar-name" title="${esc(b.label)}">${esc(b.label)}</span><b>${esc(String(b.value))}</b></div>
      <div class="ea-bar-track"><i class="tone-${b.tone || 'blue'}" style="width:${Math.max(3, Math.round((b.value / (b.max || 1)) * 100))}%"></i></div>
      ${b.sub ? `<div class="ea-bar-sub">${esc(b.sub)}</div>` : ''}</div>`).join('')}</div>`;
  }

  function answerHtml(a) {
    const actions = (a.actions || []).map((x, i) => x.kind === 'link'
      ? `<a class="ea-act" href="${esc(x.href)}">${x.icon ? `<span>${x.icon}</span>` : ''}${esc(x.label)}</a>`
      : `<button type="button" class="ea-act" data-act="${i}">${x.kind === 'ask' ? '<span>💬</span>' : '<span>▦</span>'}${esc(x.label)}</button>`).join('');
    return `<div class="ea-ans">
      <div class="ea-ans-title">${a.icon ? `<span class="ea-ans-ico">${a.icon}</span>` : ''}<span>${esc(a.title || '')}</span>${a.scope ? `<span class="ea-scope">${esc(a.scope)}</span>` : ''}</div>
      ${a.text ? `<p>${md(a.text)}</p>` : ''}
      ${a.stats && a.stats.length ? `<div class="ea-stats">${a.stats.map(s => `<div class="ea-stat tone-${s.tone || 'blue'}"><span class="ea-stat-ico">${s.icon || ''}</span><b>${esc(String(s.value))}</b><small>${esc(s.label)}</small></div>`).join('')}</div>` : ''}
      ${bars(a.bars)}
      ${a.bullets && a.bullets.length ? `<ul class="ea-bullets">${a.bullets.map(b => `<li>${md(b)}</li>`).join('')}</ul>` : ''}
      ${a.items && a.items.length ? `<ul class="ea-items">${a.items.map(it => `<li><a href="${esc(it.href)}"><span class="ea-band band-${it.band || 'grey'}"></span><span class="ea-item-t">${esc(it.text)}</span></a>${it.sub ? `<small>${esc(it.sub)}</small>` : ''}</li>`).join('')}</ul>` : ''}
      ${a.direction ? `<div class="ea-dir"><span class="ea-dir-ico">${I.compass}</span><div><b>Direction</b><p>${md(a.direction)}</p></div></div>` : ''}
      ${actions ? `<div class="ea-acts">${actions}</div>` : ''}
      ${a.followUps && a.followUps.length ? `<div class="ea-follow"><small>Related questions</small>${chips(a.followUps)}</div>` : ''}
    </div>`;
  }

  function msgHtml(m, idx) {
    if (m.from === 'me') {
      return `<div class="ea-msg me"><div class="ea-bubble">${esc(m.text)}</div>${meAvatar()}<span class="ea-time">${time(m.at)}</span></div>`;
    }
    return `<div class="ea-msg bot" data-idx="${idx}"><div class="ea-msg-av">${BOT(30)}</div><div class="ea-bubble">${m.error ? `<p class="ea-err">${esc(m.error)}</p>` : answerHtml(m.answer)}</div><span class="ea-time">Editorial Assistant · ${time(m.at)}</span></div>`;
  }

  function renderLog() {
    log.innerHTML = welcomeHtml() + state.msgs.map(msgHtml).join('');
    log.scrollTop = log.scrollHeight;
  }

  function appendMsg(m) {
    state.msgs.push(m); save();
    log.insertAdjacentHTML('beforeend', msgHtml(m, state.msgs.length - 1));
    const last = log.lastElementChild;
    if (m.from === 'bot') last.scrollIntoView({ block: 'start', behavior: 'smooth' }); else log.scrollTop = log.scrollHeight;
  }

  // ----- asking -----
  let busy = false;
  async function ask(q) {
    q = String(q || '').trim();
    if (!q || busy) return;
    busy = true;
    showKb(false); hideSuggest();
    input.value = ''; autosize();
    asked.push(q); hIdx = asked.length;
    appendMsg({ from: 'me', text: q, at: new Date().toISOString() });
    log.insertAdjacentHTML('beforeend', `<div class="ea-msg bot ea-typing" id="eaTyping"><div class="ea-msg-av">${BOT(30)}</div><div class="ea-bubble"><i></i><i></i><i></i></div></div>`);
    log.scrollTop = log.scrollHeight;
    const started = Date.now();
    let msg;
    try {
      const answer = await api('/api/assistant/ask', { method: 'POST', body: { q, tzOffset: TZ } });
      msg = { from: 'bot', answer, at: new Date().toISOString() };
    } catch (e) {
      msg = { from: 'bot', error: e.message || 'Something went wrong. Please try again.', at: new Date().toISOString() };
    }
    await new Promise(r => setTimeout(r, Math.max(0, 450 - (Date.now() - started))));
    const t = $('eaTyping'); if (t) t.remove();
    appendMsg(msg);
    busy = false;
    input.focus();
  }

  log.addEventListener('click', e => {
    const chip = e.target.closest('[data-q]');
    if (chip) { ask(chip.dataset.q); return; }
    const act = e.target.closest('[data-act]');
    if (act) {
      const idx = Number(act.closest('.ea-msg').dataset.idx);
      const a = state.msgs[idx] && state.msgs[idx].answer;
      const x = a && a.actions[Number(act.dataset.act)];
      if (!x) return;
      if (x.kind === 'ask') ask(x.q);
      else if (x.kind === 'view' && window.UEPDashboard) {
        window.UEPDashboard.applyView(x.view);
        // Close the chat so the filtered table is visible; the conversation is kept.
        setOpen(false);
        UEP.toast(`Dashboard: ${x.view.label}`);
      }
    }
  });

  // ----- knowledge base view -----
  function renderKb() {
    const q = $('eaKbQ').value.trim().toLowerCase();
    const match = e => !q || `${e.question} ${e.answer} ${(e.examples || []).join(' ')}`.toLowerCase().includes(q);
    const html = kb.categories.map(c => {
      const list = kb.entries.filter(e => e.category === c.id && match(e) && !['greeting', 'thanks'].includes(e.id));
      if (!list.length) return '';
      return `<div class="ea-kb-cat"><h4><span>${c.icon}</span>${esc(c.label)} <small>${list.length}</small></h4>
        ${list.map(e => `<div class="ea-kb-item">
          <div class="ea-kb-q"><span class="ea-kb-ico">${e.icon}</span><b>${esc(e.question)}</b>${e.sample ? '<span class="ea-kb-tag">Sample</span>' : ''}</div>
          <p>${esc(e.answer)}</p>
          ${e.examples && e.examples.length ? `<details><summary>Also understands ${e.examples.length} other phrasings</summary><ul>${e.examples.map(x => `<li>“${esc(x)}”</li>`).join('')}</ul></details>` : ''}
          <button type="button" class="ea-act" data-q="${esc(e.question)}"><span>💬</span>Ask this</button>
        </div>`).join('')}</div>`;
    }).join('');
    $('eaKbList').innerHTML = `<div class="ea-kb-intro">${kb.entries.length} entries, built from the editorial office's sample questions. Answers are computed live from the dashboard data.</div>` + (html || '<p class="muted small">No entry matches. Ask in the chat anyway.</p>');
  }
  function showKb(on) {
    $('eaKb').classList.toggle('hidden', !on);
    log.classList.toggle('hidden', on);
    $('eaKbBtn').innerHTML = on ? I.chat : I.book;
    $('eaKbBtn').title = on ? 'Back to chat' : 'Knowledge base';
    $('eaKbBtn').setAttribute('aria-pressed', on);
    if (on) { renderKb(); $('eaKbQ').focus(); }
  }
  $('eaKbBtn').addEventListener('click', () => showKb($('eaKb').classList.contains('hidden')));
  $('eaKbQ').addEventListener('input', renderKb);
  $('eaKb').addEventListener('click', e => { const b = e.target.closest('[data-q]'); if (b) ask(b.dataset.q); });

  // ----- type-ahead suggestions from the knowledge base -----
  function hideSuggest() { $('eaSuggest').classList.add('hidden'); }
  function suggest() {
    const q = input.value.trim().toLowerCase();
    if (q.length < 3) return hideSuggest();
    const words = q.split(/\s+/).filter(w => w.length > 2);
    const scored = kb.entries.filter(e => !['greeting', 'thanks'].includes(e.id)).map(e => {
      const hay = `${e.question} ${(e.examples || []).join(' ')}`.toLowerCase();
      return { e, s: words.filter(w => hay.includes(w)).length + (e.question.toLowerCase().includes(q) ? 3 : 0) };
    }).filter(x => x.s > 0).sort((a, b) => b.s - a.s).slice(0, 3);
    if (!scored.length) return hideSuggest();
    $('eaSuggest').innerHTML = scored.map(x => `<button type="button" role="option" data-q="${esc(x.e.question)}"><span>${x.e.icon}</span>${esc(x.e.question)}</button>`).join('');
    $('eaSuggest').classList.remove('hidden');
  }
  $('eaSuggest').addEventListener('click', e => { const b = e.target.closest('[data-q]'); if (b) ask(b.dataset.q); });

  // ----- input -----
  function autosize() { input.style.height = 'auto'; input.style.height = `${Math.min(input.scrollHeight, 110)}px`; }
  input.addEventListener('input', () => { autosize(); suggest(); });
  input.addEventListener('keydown', e => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); ask(input.value); }
    else if (e.key === 'ArrowUp' && !input.value && asked.length) { e.preventDefault(); hIdx = Math.max(0, hIdx - 1); input.value = asked[hIdx] || ''; }
    else if (e.key === 'Escape') hideSuggest();
  });
  $('eaForm').addEventListener('submit', e => { e.preventDefault(); ask(input.value); });

  // Voice input where the browser supports it.
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (SR) {
    const mic = $('eaMic'); mic.classList.remove('hidden');
    let rec = null;
    mic.addEventListener('click', () => {
      if (rec) { rec.stop(); return; }
      rec = new SR(); rec.lang = 'en-US'; rec.interimResults = true;
      mic.classList.add('on');
      rec.onresult = ev => { input.value = [...ev.results].map(r => r[0].transcript).join(' '); autosize(); if (ev.results[ev.results.length - 1].isFinal) ask(input.value); };
      rec.onend = () => { mic.classList.remove('on'); rec = null; };
      rec.onerror = () => { mic.classList.remove('on'); rec = null; };
      rec.start();
    });
  }

  // ----- open / close -----
  function setOpen(on) {
    state.open = on; save();
    panel.classList.toggle('open', on);
    panel.setAttribute('aria-hidden', !on);
    $('eaFab').setAttribute('aria-expanded', on);
    $('eaFab').classList.toggle('active', on);
    if (on) { $('eaDot').classList.add('hidden'); localStorage.setItem('uep.assistant.seen', '1'); setTimeout(() => input.focus(), 150); }
  }
  function setBig(on) { state.big = on; save(); panel.classList.toggle('big', on); $('eaExpand').title = on ? 'Shrink' : 'Expand'; }
  $('eaFab').addEventListener('click', () => setOpen(!state.open));
  $('eaClose').addEventListener('click', () => setOpen(false));
  $('eaExpand').addEventListener('click', () => setBig(!state.big));
  $('eaReset').addEventListener('click', () => { state.msgs = []; save(); showKb(false); renderLog(); input.focus(); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && state.open && !document.querySelector('.modal-back:not(.hidden)')) setOpen(false); });

  if (localStorage.getItem('uep.assistant.seen')) $('eaDot').classList.add('hidden');
  renderLog();
  setBig(!!state.big);
  setOpen(!!state.open);
})();
