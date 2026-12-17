/* PDS AI: the website chatbot widget. Load it with a script tag pointing at /chat.js (defer), just before the closing body tag.
   Talks to /api/chat (functions/api/chat.js). Leads go to Formspree. Everything lives in a shadow root,
   so the site's own CSS can't affect it and it can't affect the site. */
(() => {
  'use strict';
  if (window.__pdsChat || /\/client-login/.test(location.pathname)) return;
  window.__pdsChat = true;

  const API = '/api/chat';
  const FORM = 'https://formspree.io/f/mzeewrwl';
  const STORE = 'pds-chat-v1';
  const PROMPTS = ['Will ChatGPT recommend my business?', 'What does the AI Growth Audit cover?', 'Can AI answer my enquiries at night?', 'How does Growth Autopilot work?', 'Can you fix my slow website?'];
  const CHIPS = ['What do you do?', 'Will AI search find my business?', 'How much does it cost?', 'Book a free AI check'];
  const WELCOME = "Hi, I'm PDS AI. I can tell you how we help businesses get found on Google and ChatGPT, and save hours with automation. What would you like to know?";
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------------- styles ---------------- */
  const CSS = `
  :host{all:initial;--c1:#9DB1FF;--c2:#C9B8FF;--c3:#7FE3FF;--bg:#0A0E19;--fg:#EAF0FA;--mut:#97A3BA;--dim:#5F6B82;--line:rgba(150,180,240,.14);
    font:15px/1.5 "Hanken Grotesk",system-ui,-apple-system,"Segoe UI",sans-serif;color:var(--fg)}
  *{box-sizing:border-box}
  button{font:inherit;color:inherit;cursor:pointer}
  .dock{position:fixed;right:max(20px,env(safe-area-inset-right));bottom:max(20px,env(safe-area-inset-bottom));z-index:2147483000;display:flex;align-items:center;gap:12px;flex-direction:row-reverse}
  .dock.float{animation:bob 6s ease-in-out infinite}
  @keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}
  .orb{position:relative;width:66px;height:66px;border:0;padding:0;border-radius:50%;background:none;flex:none;outline:none;-webkit-tap-highlight-color:transparent}
  .orb canvas{position:absolute;inset:0;width:100%;height:100%;border-radius:50%}
  .orb::before{content:"";position:absolute;inset:-5px;border-radius:50%;padding:2px;background:conic-gradient(from var(--a,0deg),transparent 0 20%,var(--c3) 30%,var(--c1) 45%,var(--c2) 60%,transparent 75% 100%);
    -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude;animation:spin 3.2s linear infinite}
  .orb::after{content:"";position:absolute;inset:-14px;border-radius:50%;background:radial-gradient(circle,rgba(157,177,255,.35),transparent 65%);animation:pulse 3.2s ease-in-out infinite;pointer-events:none;z-index:-1}
  @property --a{syntax:"<angle>";inherits:false;initial-value:0deg}
  @keyframes spin{to{--a:360deg}}
  @keyframes pulse{0%,100%{opacity:.55;transform:scale(.92)}50%{opacity:1;transform:scale(1.08)}}
  .orb:focus-visible{box-shadow:0 0 0 3px rgba(157,177,255,.6)}
  .orb .dot{position:absolute;top:2px;right:2px;width:13px;height:13px;border-radius:50%;background:#7FD3A6;border:2px solid var(--bg);z-index:2}
  .label{position:relative;display:flex;align-items:center;gap:10px;height:46px;padding:0 18px 0 14px;border-radius:999px;border:1px solid var(--line);
    background:rgba(10,14,25,.78);backdrop-filter:blur(14px) saturate(1.4);-webkit-backdrop-filter:blur(14px) saturate(1.4);box-shadow:0 10px 40px rgba(0,0,0,.45),inset 0 1px 0 rgba(255,255,255,.06);
    font-size:.9rem;white-space:nowrap;overflow:hidden;max-width:380px;transition:opacity .4s,transform .4s;border:0}
  .label::before{content:"";position:absolute;inset:0;border-radius:inherit;padding:1px;background:linear-gradient(90deg,rgba(157,177,255,.5),rgba(201,184,255,.15),rgba(127,227,255,.5));
    -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude;pointer-events:none}
  .label .tag{font:600 .66rem/1 "JetBrains Mono",ui-monospace,monospace;letter-spacing:.12em;color:var(--c1);padding:4px 7px;border-radius:6px;background:rgba(157,177,255,.12)}
  .label .txt::after{content:"";display:inline-block;width:2px;height:1em;margin-left:2px;vertical-align:-2px;background:var(--c1);animation:blink 1s steps(1) infinite}
  @keyframes blink{50%{opacity:0}}
  .label.hide{opacity:0;transform:translateX(10px);pointer-events:none}
  .dock.open .label{opacity:0;pointer-events:none;transform:translateX(10px)}

  .panel{position:fixed;right:max(20px,env(safe-area-inset-right));bottom:calc(max(20px,env(safe-area-inset-bottom)) + 84px);z-index:2147483001;width:min(410px,calc(100vw - 40px));height:min(640px,calc(100vh - 140px));
    display:flex;flex-direction:column;border-radius:24px;overflow:hidden;background:rgba(9,13,24,.95);backdrop-filter:blur(22px) saturate(1.5);-webkit-backdrop-filter:blur(22px) saturate(1.5);
    box-shadow:0 30px 90px rgba(0,0,0,.6),0 0 0 1px rgba(150,180,240,.12),0 0 60px rgba(120,140,255,.12);
    transform-origin:bottom right;transform:translateY(16px) scale(.96);opacity:0;pointer-events:none;transition:transform .35s cubic-bezier(.2,.9,.25,1.1),opacity .25s}
  .panel.on{transform:none;opacity:1;pointer-events:auto}
  .panel::before{content:"";position:absolute;inset:0;border-radius:inherit;padding:1px;pointer-events:none;
    background:conic-gradient(from var(--a,0deg),rgba(157,177,255,.05),rgba(157,177,255,.7),rgba(201,184,255,.1),rgba(127,227,255,.6),rgba(157,177,255,.05));
    -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude;animation:spin 8s linear infinite}
  .grid{position:absolute;inset:0;pointer-events:none;opacity:.35;background-image:linear-gradient(rgba(150,180,240,.05) 1px,transparent 1px),linear-gradient(90deg,rgba(150,180,240,.05) 1px,transparent 1px);background-size:28px 28px;
    -webkit-mask:radial-gradient(120% 60% at 50% 0%,#000,transparent 70%);mask:radial-gradient(120% 60% at 50% 0%,#000,transparent 70%)}
  .head{position:relative;display:flex;align-items:center;gap:12px;padding:16px 16px 14px 18px;border-bottom:1px solid var(--line)}
  .head .mini{position:relative;width:40px;height:40px;flex:none}
  .head .mini canvas{width:100%;height:100%;border-radius:50%}
  .head b{display:block;font:600 1.02rem "Instrument Sans",system-ui,sans-serif;letter-spacing:-.01em}
  .head small{display:flex;align-items:center;gap:6px;color:var(--mut);font-size:.78rem}
  .head small i{width:7px;height:7px;border-radius:50%;background:#7FD3A6;box-shadow:0 0 8px #7FD3A6}
  .x{margin-left:auto;width:36px;height:36px;border-radius:10px;border:1px solid var(--line);background:rgba(255,255,255,.03);display:grid;place-items:center}
  .x:hover{border-color:rgba(157,177,255,.5)}
  .x svg{width:16px;height:16px}
  .log{position:relative;flex:1;overflow-y:auto;padding:18px 16px 8px;display:flex;flex-direction:column;gap:14px;scroll-behavior:smooth;overscroll-behavior:contain}
  .log::-webkit-scrollbar{width:6px}.log::-webkit-scrollbar-thumb{background:rgba(150,180,240,.15);border-radius:3px}
  .msg{max-width:88%;animation:rise .35s cubic-bezier(.2,.9,.25,1) both}
  @keyframes rise{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
  .bot{align-self:flex-start;display:grid;grid-template-columns:26px minmax(0,1fr);gap:10px}
  .bot .av{width:26px;height:26px;border-radius:50%;margin-top:2px;background:radial-gradient(circle at 35% 30%,#fff 0,var(--c3) 18%,var(--c1) 45%,#4b3fb5 100%);box-shadow:0 0 12px rgba(157,177,255,.6)}
  .bot .bub{color:#DCE3F2;line-height:1.6;font-size:.94rem;overflow-wrap:anywhere}
  .bot .bub p{margin:0 0 8px}.bot .bub p:last-child{margin:0}
  .bot .bub ul{margin:4px 0 8px;padding-left:18px}.bot .bub li{margin:2px 0}
  .bot .bub a{color:var(--c1);text-decoration:none;border-bottom:1px solid rgba(157,177,255,.4)}
  .bot .bub strong{color:#fff}
  .me{align-self:flex-end;padding:10px 14px;border-radius:16px 16px 4px 16px;background:linear-gradient(135deg,#9DB1FF,#B9A8FF);color:#08102A;font-size:.93rem;font-weight:500;box-shadow:0 6px 22px rgba(130,150,255,.25);overflow-wrap:anywhere}
  .wave{display:inline-flex;gap:3px;align-items:center;height:20px}
  .wave span{width:3px;height:6px;border-radius:2px;background:linear-gradient(var(--c3),var(--c1));animation:wv 1s ease-in-out infinite}
  .wave span:nth-child(2){animation-delay:.1s}.wave span:nth-child(3){animation-delay:.2s}.wave span:nth-child(4){animation-delay:.3s}.wave span:nth-child(5){animation-delay:.4s}
  @keyframes wv{0%,100%{height:5px;opacity:.5}50%{height:18px;opacity:1}}
  .chips{display:flex;flex-wrap:wrap;gap:8px;padding-left:36px}
  .chip{border:1px solid var(--line);background:rgba(157,177,255,.06);border-radius:999px;padding:8px 13px;font-size:.84rem;color:#CBD5EA;transition:border-color .2s,background .2s,transform .2s}
  .chip:hover{border-color:rgba(157,177,255,.55);background:rgba(157,177,255,.12);transform:translateY(-1px)}
  .lead{margin-left:36px;display:grid;gap:8px;padding:14px;border-radius:16px;border:1px solid rgba(157,177,255,.25);background:rgba(157,177,255,.05);animation:rise .35s both}
  .lead b{font-size:.9rem}
  .lead input,.lead textarea{width:100%;border-radius:10px;border:1px solid var(--line);background:rgba(0,0,0,.25);color:var(--fg);padding:10px 12px;font:inherit;font-size:.9rem;outline:none}
  .lead input:focus,.lead textarea:focus{border-color:var(--c1)}
  .lead .go{height:40px;border-radius:999px;border:0;background:linear-gradient(135deg,#9DB1FF,#B9A8FF);color:#08102A;font-weight:600}
  .lead .st{font-size:.82rem;color:var(--mut)}.lead .st.ok{color:#7FD3A6}.lead .st.err{color:#F28B8B}
  .foot{position:relative;padding:10px 12px 12px;border-top:1px solid var(--line)}
  .bar{display:flex;align-items:flex-end;gap:8px;padding:6px 6px 6px 14px;border-radius:16px;border:1px solid var(--line);background:rgba(0,0,0,.25);transition:border-color .2s,box-shadow .2s}
  .bar:focus-within{border-color:rgba(157,177,255,.55);box-shadow:0 0 0 4px rgba(157,177,255,.08)}
  textarea.in{flex:1;resize:none;border:0;background:none;color:var(--fg);font:inherit;font-size:.95rem;line-height:1.45;padding:8px 0;max-height:120px;outline:none}
  textarea.in::placeholder{color:var(--dim)}
  .send{width:40px;height:40px;flex:none;border:0;border-radius:12px;display:grid;place-items:center;background:linear-gradient(135deg,#9DB1FF,#B9A8FF);color:#08102A;transition:transform .2s,opacity .2s}
  .send:disabled{opacity:.35;cursor:default}.send:not(:disabled):hover{transform:translateY(-1px)}
  .send svg{width:18px;height:18px}
  .note{margin-top:8px;text-align:center;font-size:.7rem;color:var(--dim)}
  .note a{color:var(--mut)}
  .demo{margin:0 16px;padding:7px 10px;border-radius:10px;font-size:.74rem;color:#F2B36B;border:1px dashed rgba(242,179,107,.4)}
  @media (max-width:560px){
    .label{max-width:calc(100vw - 120px);height:42px;font-size:.84rem}
    .label .tag{display:none}
    .panel{inset:0;width:100%;height:100%;max-height:none;border-radius:0;bottom:0;right:0;padding-top:env(safe-area-inset-top);padding-bottom:env(safe-area-inset-bottom)}
    .dock.open{display:none}
    textarea.in,.lead input{font-size:16px}
  }
  @media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
  `;

  /* ---------------- DOM ---------------- */
  const host = document.createElement('div');
  host.id = 'pds-ai';
  const root = host.attachShadow({mode: 'open'});
  root.innerHTML = `<style>${CSS}</style>
  <div class="dock${reduce ? '' : ' float'}" part="dock">
    <button class="orb" aria-label="Chat with PDS AI" aria-expanded="false"><canvas width="132" height="132"></canvas><span class="dot"></span></button>
    <button class="label" tabindex="-1" aria-hidden="true"><span class="tag">AI</span><span class="txt"></span></button>
  </div>
  <section class="panel" role="dialog" aria-label="PDS AI chat" aria-modal="false">
    <div class="grid"></div>
    <header class="head"><span class="mini"><canvas width="80" height="80"></canvas></span><div><b>PDS AI</b><small><i></i>Online · replies in seconds</small></div>
      <button class="x" aria-label="Close chat"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg></button></header>
    <div class="log" aria-live="polite"></div>
    <div class="foot">
      <form class="bar"><textarea class="in" rows="1" maxlength="1200" placeholder="Ask PDS AI anything…" aria-label="Your message"></textarea>
        <button class="send" type="submit" aria-label="Send" disabled><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg></button></form>
      <div class="note">AI assistant · it can make mistakes · <a href="mailto:hello@pdscreative.com">talk to Pedro</a></div>
    </div>
  </section>`;
  const $ = s => root.querySelector(s);
  const dock = $('.dock'), orb = $('.orb'), label = $('.label'), txt = $('.txt'), panel = $('.panel'), log = $('.log'), form = $('.bar'), input = $('.in'), send = $('.send');

  /* ---------------- animated orb (canvas) ---------------- */
  function orbRenderer(canvas, n){
    const ctx = canvas.getContext('2d'), W = canvas.width, H = canvas.height, R = W * 0.42;
    const pts = Array.from({length: n}, (_, i) => { const y = 1 - (i / (n - 1)) * 2, r = Math.sqrt(1 - y * y), t = i * 2.39996; return [Math.cos(t) * r, y, Math.sin(t) * r]; });
    let a = 0, b = 0;
    return function draw(dt, energy){
      a += dt * (0.00045 + energy * 0.0025); b += dt * 0.00021;
      ctx.clearRect(0, 0, W, H);
      const g = ctx.createRadialGradient(W * .38, H * .34, W * .02, W / 2, H / 2, W * .5);
      g.addColorStop(0, '#F4F7FF'); g.addColorStop(.18, '#7FE3FF'); g.addColorStop(.48, '#8F9DFF'); g.addColorStop(.8, '#4A3BB0'); g.addColorStop(1, '#130F33');
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(W / 2, H / 2, W * .47, 0, 7); ctx.fill();
      // flowing bands
      ctx.save(); ctx.beginPath(); ctx.arc(W / 2, H / 2, W * .47, 0, 7); ctx.clip();
      ctx.globalCompositeOperation = 'screen';
      for (let k = 0; k < 3; k++){
        ctx.beginPath();
        for (let x = 0; x <= W; x += 3){
          const y = H / 2 + Math.sin(x / W * 6.28 + a * 3 + k * 2.1) * H * (.12 + energy * .06) + (k - 1) * H * .14;
          x ? ctx.lineTo(x, y) : ctx.moveTo(x, y);
        }
        ctx.strokeStyle = ['rgba(127,227,255,.55)', 'rgba(201,184,255,.5)', 'rgba(255,255,255,.35)'][k]; ctx.lineWidth = W * .018; ctx.stroke();
      }
      // rotating particle sphere
      const ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b);
      for (const [x0, y0, z0] of pts){
        let x = x0 * ca - z0 * sa, z = x0 * sa + z0 * ca, y = y0 * cb - z * sb; z = y0 * sb + z * cb;
        const s = (z + 1.6) / 2.6;
        ctx.fillStyle = `rgba(255,255,255,${(0.15 + s * 0.75).toFixed(2)})`;
        ctx.beginPath(); ctx.arc(W / 2 + x * R, H / 2 + y * R, W * .011 * (0.5 + s), 0, 7); ctx.fill();
      }
      ctx.restore();
      // glass highlight
      const h = ctx.createRadialGradient(W * .36, H * .28, 0, W * .36, H * .28, W * .3);
      h.addColorStop(0, 'rgba(255,255,255,.55)'); h.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.fillStyle = h; ctx.beginPath(); ctx.arc(W / 2, H / 2, W * .47, 0, 7); ctx.fill();
    };
  }
  const drawBig = orbRenderer(orb.querySelector('canvas'), 90);
  const drawMini = orbRenderer($('.mini canvas'), 60);
  let energy = 0, target = 0, last = performance.now(), running = true;
  function frame(t){
    if (!running) return;
    const dt = Math.min(64, t - last); last = t;
    energy += (target - energy) * 0.06;
    if (!panel.classList.contains('on')) drawBig(dt, energy); else drawMini(dt, energy);
    requestAnimationFrame(frame);
  }
  if (reduce){ drawBig(0, 0); drawMini(0, 0); } else requestAnimationFrame(frame);
  document.addEventListener('visibilitychange', () => { if (reduce) return; running = !document.hidden; if (running){ last = performance.now(); requestAnimationFrame(frame); } });

  /* ---------------- typing label ---------------- */
  let pi = 0, labelTimer;
  function typeLoop(){
    const s = PROMPTS[pi++ % PROMPTS.length]; let i = 0;
    const step = () => {
      if (panel.classList.contains('on')) return;
      txt.textContent = s.slice(0, ++i);
      if (i < s.length) labelTimer = setTimeout(step, 38 + Math.random() * 40);
      else labelTimer = setTimeout(erase, 2600);
    };
    const erase = () => {
      if (panel.classList.contains('on')) return;
      txt.textContent = txt.textContent.slice(0, -1);
      labelTimer = txt.textContent.length ? setTimeout(erase, 18) : setTimeout(typeLoop, 350);
    };
    step();
  }
  if (reduce) txt.textContent = PROMPTS[0]; else setTimeout(typeLoop, 1200);
  label.addEventListener('click', () => openChat(true));

  /* ---------------- conversation ---------------- */
  let state = {msgs: [], lead: false};
  try { const s = JSON.parse(sessionStorage.getItem(STORE) || 'null'); if (s && Array.isArray(s.msgs)) state = s; } catch (_) {}
  const save = () => { try { sessionStorage.setItem(STORE, JSON.stringify(state)); } catch (_) {} };
  let busy = false, demo = false;

  const esc = s => s.replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  function md(s){
    const lines = esc(s.replace('[[LEAD_FORM]]', '').trim()).split(/\n/);
    let out = '', list = false;
    for (const l of lines){
      const m = l.match(/^\s*[-•*]\s+(.*)/);
      if (m){ if (!list){ out += '<ul>'; list = true; } out += `<li>${inline(m[1])}</li>`; continue; }
      if (list){ out += '</ul>'; list = false; }
      if (l.trim()) out += `<p>${inline(l)}</p>`;
    }
    return out + (list ? '</ul>' : '');
  }
  const inline = s => s.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    .replace(/(^|[\s(])(\/[a-z0-9-]+(?:#[a-z0-9-]+)?)(?=[\s).,!?]|$)/gi, '$1<a href="$2">$2</a>')
    .replace(/([\w.+-]+@pdscreative\.com)/g, '<a href="mailto:$1">$1</a>')
    .replace(/07356 203744/g, '<a href="tel:+447356203744">07356 203744</a>');

  function addBot(text, animate){
    const el = document.createElement('div'); el.className = 'msg bot';
    el.innerHTML = `<span class="av"></span><div class="bub">${text ? md(text) : ''}</div>`;
    if (!animate) el.style.animation = 'none';
    log.appendChild(el); scroll(); return el.querySelector('.bub');
  }
  function addMe(text){ const el = document.createElement('div'); el.className = 'msg me'; el.textContent = text; log.appendChild(el); scroll(); }
  const scroll = () => { log.scrollTop = log.scrollHeight; };
  function chips(){
    const c = document.createElement('div'); c.className = 'chips';
    CHIPS.forEach(t => { const b = document.createElement('button'); b.className = 'chip'; b.type = 'button'; b.textContent = t; b.onclick = () => { c.remove(); ask(t); }; c.appendChild(b); });
    log.appendChild(c); scroll();
  }
  function render(){
    log.innerHTML = '';
    if (demo) log.insertAdjacentHTML('beforeend', '<div class="demo">Preview mode: answers are scripted until the AI key is added.</div>');
    addBot(WELCOME, false);
    state.msgs.forEach(m => m.role === 'user' ? addMe(m.content) : addBot(m.content, false));
    if (!state.msgs.length) chips();
  }

  function leadForm(){
    const f = document.createElement('form'); f.className = 'lead';
    f.innerHTML = `<b>Leave your details and Pedro will be in touch within one working day.</b>
      <input name="name" placeholder="Your name" autocomplete="name" required>
      <input name="email" type="email" placeholder="Email" autocomplete="email" required>
      <input name="business" placeholder="Business name (optional)" autocomplete="organization">
      <button class="go" type="submit">Send to Pedro</button><span class="st" aria-live="polite"></span>`;
    f.onsubmit = async e => {
      e.preventDefault();
      const st = f.querySelector('.st');
      if (!f.name.value.trim() || !/^\S+@\S+\.\S+$/.test(f.email.value.trim())) { st.className = 'st err'; st.textContent = 'Please add your name and a valid email.'; return; }
      const fd = new FormData();
      fd.append('_subject', `Website chat lead: ${f.name.value.trim()}`);
      fd.append('source', 'Website chatbot');
      fd.append('page', location.pathname);
      ['name', 'email', 'business'].forEach(k => fd.append(k, f[k].value.trim()));
      fd.append('conversation', state.msgs.map(m => (m.role === 'user' ? 'Visitor: ' : 'PDS AI: ') + m.content.replace('[[LEAD_FORM]]', '').trim()).join('\n\n'));
      st.className = 'st'; st.textContent = 'Sending…';
      if (demo) { st.className = 'st ok'; st.textContent = 'Preview mode: nothing was sent.'; return; }
      try {
        const r = await fetch(FORM, {method: 'POST', headers: {Accept: 'application/json'}, body: fd});
        if (!r.ok) throw 0;
        f.innerHTML = '<b style="color:#7FD3A6">Thanks! Pedro will reply within one working day.</b>';
      } catch (_) { st.className = 'st err'; st.innerHTML = 'That didn\'t send. Please email <a style="color:#9DB1FF" href="mailto:hello@pdscreative.com">hello@pdscreative.com</a>.'; }
    };
    log.appendChild(f); scroll();
  }

  async function ask(q){
    q = q.trim(); if (!q || busy) return;
    busy = true; send.disabled = true;
    root.querySelectorAll('.chips').forEach(c => c.remove());
    addMe(q); state.msgs.push({role: 'user', content: q}); save();
    const bub = addBot('', true);
    bub.innerHTML = '<span class="wave"><span></span><span></span><span></span><span></span><span></span></span>';
    target = 1;
    let text = '';
    try {
      const res = demo ? null : await fetch(API, {method: 'POST', headers: {'content-type': 'application/json'}, body: JSON.stringify({messages: state.msgs, page: location.pathname})});
      if (!res || !res.ok || !res.body) throw new Error(res ? 'status ' + res.status : 'demo');
      const reader = res.body.getReader(), dec = new TextDecoder();
      for (;;){ const {done, value} = await reader.read(); if (done) break; text += dec.decode(value, {stream: true}); bub.innerHTML = md(text); scroll(); }
      if (!text.trim()) throw new Error('empty');
    } catch (err) {
      if (!text) {
        if (!demo && location.hostname !== 'localhost' && !location.protocol.startsWith('file') && !/preview/.test(err.message)) {
          // live site and the AI is unavailable: be honest, offer the human route
          text = "Sorry, I can't answer right now. You can book a free AI check at /book-a-call, or email hello@pdscreative.com and Pedro will reply within one working day.";
        } else { demo = true; if (!root.querySelector('.demo')) log.insertAdjacentHTML('afterbegin', '<div class="demo">Preview mode: answers are scripted until the AI key is added.</div>'); text = await fake(q, bub); }
      }
    }
    bub.innerHTML = md(text); target = 0;
    state.msgs.push({role: 'assistant', content: text}); save();
    if (text.includes('[[LEAD_FORM]]')) leadForm();
    busy = false; send.disabled = !input.value.trim(); scroll();
  }

  /* Scripted answers so the widget can be previewed before the API key is set. */
  async function fake(q, bub){
    const s = q.toLowerCase();
    const A = [
      [/book|call|check|contact|touch|talk/, "Happy to set that up. The best first step is the free AI Opportunity Check: a 30-minute video call, a snapshot of what ChatGPT and Google say about your business, and three quick wins. Book it at /book-a-call, or leave your details here.\n[[LEAD_FORM]]"],
      [/cost|price|how much|£/, "It depends on what you need:\n- **Free AI check:** free, 30 minutes\n- **AI Growth Audit:** £695 for up to 10 staff, with your money back if it doesn't find 5 hours a week to save\n- **Growth Autopilot:** £295 or £495 a month\n\nBuilds like chatbots and automations are on /pricing."],
      [/chatgpt|ai search|recommend|find|google/, "More customers now ask ChatGPT and Google's AI who to call. We check whether those tools name your business, who they name instead, and fix what's holding you back: your Google profile, reviews, and the pages AI tools read. The free AI check shows where you stand today."],
      [/website|slow|broken/, "We can build a fresh website designed for Google and AI search, or keep the design you like and rebuild the code behind it, so broken links and slow pages go away. Websites are quoted after a short call."],
    ];
    const hit = A.find(([r]) => r.test(s));
    const full = hit ? hit[1] : "We help UK small businesses get found on Google and AI tools like ChatGPT, and save hours with automation: chatbots, workflows and AI assistants. Most people start with a free 30-minute AI check. What does your business do?";
    let out = '';
    await new Promise(r => setTimeout(r, 650));
    for (const w of full.split(/(\s+)/)){ out += w; bub.innerHTML = md(out); scroll(); await new Promise(r => setTimeout(r, 18)); }
    return full;
  }

  /* ---------------- open / close / input ---------------- */
  let rendered = false;
  function openChat(focus){
    if (!rendered){ render(); rendered = true; }
    panel.classList.add('on'); dock.classList.add('open'); orb.setAttribute('aria-expanded', 'true');
    clearTimeout(labelTimer);
    if (focus !== false) setTimeout(() => input.focus({preventScroll: true}), 250);
    scroll();
  }
  function closeChat(){
    panel.classList.remove('on'); dock.classList.remove('open'); orb.setAttribute('aria-expanded', 'false'); orb.focus({preventScroll: true});
    if (!reduce){ txt.textContent = ''; setTimeout(typeLoop, 600); }
  }
  orb.addEventListener('click', () => panel.classList.contains('on') ? closeChat() : openChat());
  $('.x').addEventListener('click', closeChat);
  root.addEventListener('keydown', e => { if (e.key === 'Escape' && panel.classList.contains('on')) closeChat(); });
  input.addEventListener('input', () => { send.disabled = busy || !input.value.trim(); input.style.height = 'auto'; input.style.height = Math.min(120, input.scrollHeight) + 'px'; });
  input.addEventListener('keydown', e => { if (e.key === 'Enter' && !e.shiftKey){ e.preventDefault(); form.requestSubmit(); } });
  form.addEventListener('submit', e => { e.preventDefault(); const q = input.value; input.value = ''; input.style.height = 'auto'; send.disabled = true; ask(q); });

  (document.body || document.documentElement).appendChild(host);
})();
