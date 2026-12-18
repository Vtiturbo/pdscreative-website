/* Free AI audit pop-up, used on every page with the main menu.
   Any link to /book-a-call opens a short form that starts with the visitor's website.
   Without JavaScript (or without <dialog> support) the links still go to /book-a-call.
   Sends to the same Formspree form as the homepage enquiry form. */
(function () {
  'use strict';
  var FORM_ENDPOINT = 'https://formspree.io/f/mzeewrwl';
  if (typeof HTMLDialogElement !== 'function') return;

  var css = '' +
    '.fc{width:min(580px,calc(100% - 32px));max-height:calc(100dvh - 32px);border:0;border-radius:28px;padding:clamp(24px,4vw,40px);color:var(--fg,#0E1015);background:#fff;box-shadow:0 30px 80px -20px rgba(14,16,21,.45)}' +
    '.fc::backdrop{background:rgba(14,16,21,.45);-webkit-backdrop-filter:blur(4px);backdrop-filter:blur(4px)}' +
    '.fc[open]{animation:fc-in .35s cubic-bezier(.25,.1,.25,1)}' +
    '@keyframes fc-in{from{opacity:0;transform:translateY(12px) scale(.98)}}' +
    '@media (prefers-reduced-motion:reduce){.fc[open]{animation:none}}' +
    '.fc h2{font-size:clamp(1.7rem,4vw,2.2rem);margin:10px 0 8px}' +
    '.fc-sub{color:var(--muted,#5d6479);margin-bottom:22px}' +
    '.fc label{display:grid;gap:6px;font-size:.92rem;font-weight:600}' +
    '.fc .chips label{display:block}' +
    '.fc-web{margin-bottom:16px;font-size:1rem!important}' +
    '.fc-web input{font-size:1.15rem;padding:16px 18px;border-color:var(--blue,#4356E0);box-shadow:0 0 0 4px rgba(67,86,224,.1)}' +
    '.fc-q{display:block;font-size:.92rem;font-weight:600;margin-bottom:10px}' +
    '.fc-go{margin-top:20px}' +
    '.fc-fine{font-size:.8rem;color:var(--dim,#8a90a3);margin-top:12px}' +
    '.fc-x{position:absolute;top:16px;right:16px;width:40px;height:40px;border:0;border-radius:50%;background:var(--alt,#f3f4f9);color:var(--muted,#5d6479);display:grid;place-items:center;cursor:pointer}' +
    '.fc-x:hover{color:var(--fg,#0E1015)}.fc-x svg{width:18px;height:18px}';

  var html = '' +
    '<button class="fc-x" type="button" data-fc-close aria-label="Close"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg></button>' +
    '<div class="fc-body">' +
      '<span class="eyebrow">Free AI audit</span>' +
      '<h2 id="fc-h">Let\'s look at your website</h2>' +
      '<p class="fc-sub">We\'ll check how Google and AI tools like ChatGPT see your site, then send you three quick fixes to get found more often. Free, with no obligation.</p>' +
      '<form novalidate>' +
        '<input type="hidden" name="_subject" value="New free AI audit request">' +
        '<input type="hidden" name="form" value="Free AI audit request (pop-up)">' +
        '<input type="hidden" name="source" value="">' +
        '<input type="hidden" name="page" value="">' +
        '<label class="fc-web">Your website<input name="website" inputmode="url" autocomplete="url" placeholder="e.g. yourbusiness.co.uk" required></label>' +
        '<div class="form-grid">' +
          '<label>Your name<input name="name" autocomplete="name" required></label>' +
          '<label>Email<input name="email" type="email" autocomplete="email" required></label>' +
          '<label class="full">Phone (optional)<input name="phone" type="tel" autocomplete="tel"></label>' +
          '<div class="full"><span class="fc-q">Would you like a quick call to explain how it works?</span>' +
            '<div class="chips">' +
              '<label><input type="radio" name="call" value="Yes, please call me"><span>Yes, please call me</span></label>' +
              '<label><input type="radio" name="call" value="No, just email me the results"><span>No, just email me</span></label>' +
            '</div></div>' +
        '</div>' +
        '<input type="text" name="_gotcha" tabindex="-1" autocomplete="off" style="display:none">' +
        '<div class="btns fc-go"><button class="btn btn-prime" type="submit">Get my free AI audit</button><span class="status" role="status" aria-live="polite"></span></div>' +
        '<p class="fc-fine">We only use your details for this check, and never share them.</p>' +
      '</form>' +
    '</div>';

  function build() {
    var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
    var d = document.createElement('dialog');
    d.className = 'fc'; d.id = 'fc'; d.setAttribute('aria-labelledby', 'fc-h'); d.innerHTML = html;
    document.body.appendChild(d);
    return d;
  }

  var dlg = null, original = '';
  function open(src) {
    if (!dlg) { dlg = build(); original = dlg.innerHTML; wire(); }
    else if (!dlg.querySelector('form')) { dlg.innerHTML = original; wire(); }
    var f = dlg.querySelector('form');
    f.elements.source.value = src;
    f.elements.page.value = location.pathname;
    dlg.showModal();
    f.elements.website.focus();
  }

  function wire() {
    dlg.querySelector('[data-fc-close]').addEventListener('click', function () { dlg.close(); });
    dlg.addEventListener('click', function (e) { if (e.target === dlg) dlg.close(); });
    var f = dlg.querySelector('form'), status = f.querySelector('.status');
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var el = f.elements, web = el.website.value.trim();
      if (!/\S+\.\S+/.test(web) || !el.name.value.trim() || !/^\S+@\S+\.\S+$/.test(el.email.value)) {
        status.className = 'status err'; status.textContent = 'Please add your website, your name and a valid email.'; return;
      }
      if (!/^https?:\/\//i.test(web)) { web = 'https://' + web; el.website.value = web; }
      var btn = f.querySelector('button[type=submit]'); btn.disabled = true;
      status.className = 'status'; status.textContent = 'Sending…';
      var wantsCall = el.call.value === 'Yes, please call me';
      var name = el.name.value.trim();
      fetch(FORM_ENDPOINT, { method: 'POST', headers: { 'Accept': 'application/json' }, body: new FormData(f) })
        .then(function (r) { if (!r.ok) throw new Error(r.status); })
        .then(function () {
          var book = '/book-a-call?src=pop-up&website=' + encodeURIComponent(web) + '&name=' + encodeURIComponent(name) + '&nopop=1';
          dlg.querySelector('.fc-body').innerHTML =
            '<span class="eyebrow">Free AI audit</span><h2 id="fc-h">Thanks, we\'re on it</h2>' +
            '<p class="fc-sub">We\'ll look at your website and be in touch within one working day.' + (wantsCall ? ' Want to pick a time for your call now?' : '') + '</p>' +
            '<div class="btns fc-go">' + (wantsCall ? '<a class="btn btn-prime" href="' + book + '">Pick a time</a>' : '') +
            '<button class="btn" type="button" data-fc-done>Close</button></div>';
          dlg.querySelector('[data-fc-done]').addEventListener('click', function () { dlg.close(); });
        })
        .catch(function () {
          status.className = 'status err'; status.textContent = 'Sorry, that didn\'t send. Please email hello@pdscreative.com.'; btn.disabled = false;
        });
    });
  }

  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href^="/book-a-call"]');
    if (!a || a.href.indexOf('nopop=1') > -1 || e.metaKey || e.ctrlKey || e.shiftKey || e.button > 0) return;
    if (a.closest('#contact aside')) return; /* "book straight into our calendar" link keeps going to the calendar */
    e.preventDefault();
    var src = '';
    try { src = new URL(a.href, location.href).searchParams.get('src') || ''; } catch (err) {}
    if (!src) src = a.classList.contains('nav-cta') ? 'nav' : (a.closest('footer') ? 'footer' : 'page');
    open(src);
  });
})();
