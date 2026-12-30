  /* ---------------- chrome ---------------- */
  const HEADLINKS = [['women', '#/collection/women'], ['men', '#/collection/men'], ['kids', '#/collection/kids']];
  const MENULINKS = HEADLINKS.concat([
    ['collection', '#/collection'], ['journal', '#/journal'], ['about', '#/about']
  ]);

  function paintChrome() {
    const nl = T[state.lang];
    $('#nav').innerHTML = HEADLINKS.map(([k, href]) =>
      '<a href="' + href + '">' + esc(nl.nav[k]) + '</a>').join('');
    $('#mmenuBody').innerHTML =
      MENULINKS.map(([k, href]) =>
        '<a class="mlink" href="' + href + '">' + esc(nl.nav[k]) + '<span>→</span></a>').join('') +
      '<a class="mlink" href="#/sizes">' + esc(nl.helpLinks.sizes) + '<span>→</span></a>' +
      '<a class="mlink" href="#/contact">' + esc(nl.helpLinks.contact) + '<span>→</span></a>' +
      '<div class="mmenu-foot">' +
      '<a class="btn btn--solid btn--wide" href="' + waLink(state.lang === 'ar' ? 'مرحبًا غيث، عندي استفسار.' : 'Hello GHAITH, I have a question.') + '" target="_blank" rel="noopener">WhatsApp</a>' +
      '<div class="row"><span class="small">' + esc(nl.contactWa) + '</span><span class="small" dir="ltr">' + BRAND.whatsappDisplay + '</span></div>' +
      '<div class="row"><span class="small">' + esc(nl.contactPhone) + '</span><span class="small" dir="ltr">' + BRAND.phoneDisplay + '</span></div>' +
      '<div class="row"><span class="small">' + esc(nl.langLabel) + '</span>' +
      '<span class="lang" role="group"><button data-lang="en" aria-pressed="' + (state.lang === 'en') + '">EN</button>' +
      '<button data-lang="ar" aria-pressed="' + (state.lang === 'ar') + '">ع</button></span></div>' +
      '</div>';

    $('#footTagline').textContent = nl.fTagline;
    $('#fShop').textContent = nl.fShop; $('#fHelp').textContent = nl.fHelp; $('#fInfo').textContent = nl.fInfo;
    $('#fShopList').innerHTML = [['women', '#/collection/women'], ['men', '#/collection/men'], ['kids', '#/collection/kids'],
      ['collection', '#/collection']].map(([k, h]) =>
      '<li><a href="' + h + '">' + esc(nl.shopLinks[k]) + '</a></li>').join('');
    $('#fHelpList').innerHTML = [['sizes', '#/sizes'], ['delivery', '#/policies'], ['contact', '#/contact'], ['journal', '#/journal']].map(([k, h]) =>
      '<li><a href="' + h + '">' + esc(nl.helpLinks[k]) + '</a></li>').join('');
    $('#fInfoList').innerHTML = [['about', '#/about'], ['policies', '#/policies'], ['enquiry', '#/contact']].map(([k, h]) =>
      '<li><a href="' + h + '">' + esc(nl.infoLinks[k]) + '</a></li>').join('');
    $('#fCopy').textContent = nl.fCopy;
    $('#fCurrency').textContent = nl.currency;
    $('#fContact').innerHTML = esc(nl.contactWa) + ' <span dir="ltr">' + BRAND.whatsappDisplay + '</span><br>' + esc(nl.contactPhone) + ' <span dir="ltr">' + BRAND.phoneDisplay + '</span>';
    $('#footIg').href = BRAND.instagramUrl; $('#footFb').href = BRAND.facebookUrl;
    $('#footWa').href = waLink(state.lang === 'ar' ? 'مرحبًا غيث' : 'Hello GHAITH');
    $('#waFloat').href = waLink(state.lang === 'ar' ? 'مرحبًا غيث، عندي استفسار.' : 'Hello GHAITH, I have a question.');
    $$('.lang button').forEach(b => {
      b.setAttribute('aria-pressed', b.dataset.lang === state.lang);
      if (!b.dataset.bound) {
        b.dataset.bound = '1';
        b.addEventListener('click', () => setLang(b.dataset.lang));
      }
    });
    document.documentElement.lang = state.lang;
    document.documentElement.dir = state.lang === 'ar' ? 'rtl' : 'ltr';
    paintCount();
  }

  /* ---------------- product interactions ---------------- */
  function bindProduct(p) {
    let size = null, qty = 1;
    const qVal = $('#qVal'), addBtn = $('#addBtn'), waBtn = $('#waBtn');
    const waText = () => {
      const base = state.lang === 'ar' ? 'مرحبًا غيث، أستفسر عن ' : 'Hello GHAITH, I am asking about ';
      return base + L(p.name) + (size ? (state.lang === 'ar' ? '، مقاس ' : ' | size ') + size : '') +
        (qty > 1 ? ' × ' + qty : '') + ' (' + money(p.price) + ')';
    };
    const sync = () => { if (waBtn) waBtn.href = waLink(waText()); };
    sync();
    $$('#sizes .size').forEach(b => b.addEventListener('click', () => {
      $$('#sizes .size').forEach(x => x.setAttribute('aria-pressed', 'false'));
      b.setAttribute('aria-pressed', 'true');
      size = b.dataset.size; sync();
    }));
    if ($('#qMinus')) $('#qMinus').addEventListener('click', () => { qty = Math.max(1, qty - 1); qVal.textContent = qty; sync(); });
    if ($('#qPlus')) $('#qPlus').addEventListener('click', () => { qty = Math.min(20, qty + 1); qVal.textContent = qty; sync(); });
    if (addBtn) addBtn.addEventListener('click', () => {
      if (!size) { toast(t('selectSize')); const s = $('#sizes .size'); if (s) s.focus(); return; }
      addItem(p.slug, size, qty);
      toast(t('added'));
      openDrawer();
    });
    const main = $('#gMain');
    $$('.g-thumbs button').forEach(b => b.addEventListener('click', () => {
      const i = Number(b.dataset.i);
      const src = b.querySelector('img').src;
      if (main) main.src = src;
      $$('.g-thumbs button').forEach(x => x.setAttribute('aria-current', 'false'));
      b.setAttribute('aria-current', 'true');
    }));
  }

  /* ---------------- router ---------------- */
  function render() {
    const parts = location.hash.replace(/^#\/?/, '').split('/').filter(Boolean);
    const view = $('#view');
    let html = '', title = 'GHAITH BY A&Y';
    switch (parts[0]) {
      case undefined: case '': html = viewHome(); title = 'GHAITH BY A&Y, Contemporary Fashion'; break;
      case 'collection':
        html = viewCollection(parts[1] || 'all', parts[2] || 'new');
        title = T[state.lang].collectionTitle + ' | GHAITH'; break;
      case 'product': {
        const p = bySlug(parts[1]);
        html = viewProduct(parts[1]);
        if (p) title = L(p.name) + ' | GHAITH'; break;
      }
      case 'about': html = viewAbout(); title = T[state.lang].nav.about + ' | GHAITH'; break;
      case 'sizes': html = viewSizes(); title = T[state.lang].sizesTitle + ' | GHAITH'; break;
      case 'journal': {
        const post = parts[1] ? POSTS.filter(x => x.slug === parts[1])[0] : null;
        html = parts[1] ? viewPost(parts[1]) : viewJournal();
        title = (post ? L(post.title) : T[state.lang].nav.journal) + ' | GHAITH';
        break;
      }
      case 'contact': html = viewContact(); title = T[state.lang].contactTitle + ' | GHAITH'; break;
      case 'policies': html = viewPolicies(); title = T[state.lang].policiesTitle + ' | GHAITH'; break;
      default: html = viewHome();
    }
    view.innerHTML = html;
    document.title = title;
    paintCount();

    $$('.chip[data-cat]').forEach(b => b.addEventListener('click', () => {
      const cat = b.dataset.cat;
      location.hash = '#/collection' + (cat === 'all' ? '' : '/' + cat);
    }));
    const sortSel = $('#sortSel');
    if (sortSel) sortSel.addEventListener('change', () => {
      const cat = parts[1] || 'all';
      location.hash = '#/collection/' + cat + '/' + sortSel.value;
    });

    if (parts[0] === 'product') { const p = bySlug(parts[1]); if (p) bindProduct(p); }

    const nf = $('#newsForm');
    if (nf) nf.addEventListener('submit', e => {
      e.preventDefault();
      const email = nf.querySelector('input').value.trim();
      const msg = state.lang === 'ar'
        ? 'مرحبًا غيث، أضفني إلى قائمة العلامة. بريدي: ' + email
        : 'Hello GHAITH, please add me to the list. My email: ' + email;
      if (!openWa(waLink(msg))) toast(waBlockedMsg());
    });

    const cf = $('#contactForm');
    if (cf) cf.addEventListener('submit', e => {
      e.preventDefault();
      const name = $('#cf-name').value.trim(), contact = $('#cf-contact').value.trim(), msg = $('#cf-msg').value.trim();
      if (!name || !contact) { toast(t('formErr')); return; }
      const body = state.lang === 'ar'
        ? 'مرحبًا غيث،\nالاسم: ' + name + '\nللتواصل: ' + contact + '\n\n' + msg
        : 'Hello GHAITH,\nName: ' + name + '\nContact: ' + contact + '\n\n' + msg;
      if (!openWa(waLink(body))) toast(waBlockedMsg());
    });

    const path = location.hash || '#/';
    $$('#nav a').forEach(a => {
      const href = a.getAttribute('href');
      const on = path === href || (href.indexOf('#/collection/') === 0 && path.indexOf(href) === 0);
      if (on) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current');
    });

    window.scrollTo({ top: 0, behavior: 'auto' });
  }

  /* ---------------- language + global events ---------------- */
  function setLang(lang) {
    state.lang = lang; save();
    paintChrome(); render();
    if ($('#drawer').dataset.open === 'true') renderDrawer();
    closeMenu();
  }

  $('#cartBtn').addEventListener('click', openDrawer);
  $('#drawerClose').addEventListener('click', closeDrawer);
  $('#scrim').addEventListener('click', closeDrawer);

  const mmenu = $('#mmenu');
  function openMenu() {
    mmenu.dataset.open = 'true'; document.body.classList.add('lock');
    $('#menuBtn').setAttribute('aria-expanded', 'true');
    setTimeout(() => $('#menuClose').focus(), 60);
  }
  function closeMenu() {
    mmenu.dataset.open = 'false'; document.body.classList.remove('lock');
    $('#menuBtn').setAttribute('aria-expanded', 'false');
  }
  $('#menuBtn').addEventListener('click', openMenu);
  $('#menuClose').addEventListener('click', closeMenu);
  mmenu.addEventListener('click', e => { if (e.target.closest('a')) closeMenu(); });

  document.addEventListener('keydown', e => {
    if (e.key !== 'Escape') return;
    if ($('#drawer').dataset.open === 'true') closeDrawer();
    if (mmenu.dataset.open === 'true') closeMenu();
  });

  window.addEventListener('hashchange', () => { closeMenu(); render(); });

  paintChrome();
  render();
})();
