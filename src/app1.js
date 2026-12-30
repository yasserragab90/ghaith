(function () {
  'use strict';

  /* ---------------- brand + data ---------------- */
  const BRAND = {
    whatsapp: '201066989850',
    whatsappDisplay: '01066989850',
    phone: '20111772719',
    phoneDisplay: '01111772719',
    email: 'hello@ghaithbyay.example',
    instagram: '@ghaithbyay',
    instagramUrl: 'https://instagram.com/',
    facebookUrl: 'https://facebook.com/',
    address: 'Cairo, Egypt',
    placeholder: true
  };
  const IMG = __PHOTOS__;
  const ART = __ART__;
  const P = __P__;
  const POSTS = __POSTS__;
  const SIZE_TABLES = __SIZES__;
  const T = __T__;

  /* v2 copy that did not exist in the first draft */
  Object.assign(T.en, {
    heroLine: 'Nine pieces, cut once, kept in the line while the cloth lasts.',
    heroNote: 'Free delivery over EGP 2,000 · Orders confirmed on WhatsApp',
    lookbookLine: 'Collection 01, photographed on the rail before anything was cut.',
    collectionNote: 'Product images are indicative; the studio set is in production.',
    storyShort: 'GHAITH is the Arabic word for the rain that comes when the ground has waited for it. Everything here starts from that word.',
    catCount: 'pieces',
    currency: 'Egypt · EGP',
    studyNote: 'Studio photography is in production; images are indicative.',
    navHome: 'Home',
    viewCollection: 'View the collection',
    stockIn: 'In stock',
    stockLow: 'Low stock',
    stockLast: 'Last piece',
    selectSize: 'Select size',
    breakLine1: 'Cut once, worn for years. The rail before the shop.',
    breakLine2: 'Every seam is finished by hand, in Cairo.'
  });
  Object.assign(T.ar, {
    heroLine: 'تسع قطع، تُقص مرة، وتبقى في الخط ما دام القماش.',
    heroNote: 'توصيل مجاني فوق ٢٠٠٠ ج.م · تأكيد الطلبات على واتساب',
    lookbookLine: 'المجموعة الأولى، مصوّرة على العلّاقة قبل أن يُقص شيء.',
    collectionNote: 'صور المنتجات استرشادية حتى يكتمل تصوير الاستوديو.',
    storyShort: 'غيث كلمة عربية للمطر الذي يأتي حين تكون الأرض قد انتظرته. كل شيء هنا يبدأ من هذه الكلمة.',
    catCount: 'قطعة',
    currency: 'مصر · ج.م',
    studyNote: 'تصوير الاستوديو قيد التنفيذ؛ الصور استرشادية.',
    navHome: 'الرئيسية',
    viewCollection: 'شاهد المجموعة',
    stockIn: 'متوفر',
    stockLow: 'الكمية محدودة',
    stockLast: 'آخر قطعة',
    selectSize: 'اختر المقاس',
    breakLine1: 'تُقص مرة، وتُلبس سنوات. العلّاقة قبل المتجر.',
    breakLine2: 'كل خيط يُنهى باليد، في القاهرة.'
  });

  /* ---------------- state + helpers ---------------- */
  const state = {
    lang: sessionStorage.getItem('ghaith.lang') || 'en',
    items: JSON.parse(sessionStorage.getItem('ghaith.enquiry') || '[]'),
    details: JSON.parse(sessionStorage.getItem('ghaith.details') || '{}')
  };
  const $ = (s, r) => (r || document).querySelector(s);
  const $$ = (s, r) => Array.from((r || document).querySelectorAll(s));
  const t = k => T[state.lang][k];
  const L = o => (o && o[state.lang]) || '';
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const money = n => state.lang === 'ar' ? n.toLocaleString('en-US') + ' ج.م' : 'EGP ' + n.toLocaleString('en-US');
  const bySlug = s => P.find(p => p.slug === s);
  const ph = () => BRAND.placeholder ? ' <span class="ph">' + t('placeholderTag') + '</span>' : '';
  const art = (slug, kind) => (ART[slug] || {})[kind || 'flat'] || '';

  const MATERIAL = {
    'heavyweight-tee': { en: 'Cotton jersey', ar: 'قطن جيرسي' },
    'linen-shirt': { en: 'Washed linen', ar: 'كتان مغسول' },
    'denim-shirt': { en: 'Cotton denim', ar: 'دنيم قطني' },
    'field-shirt': { en: 'Cotton twill', ar: 'تويل قطني' },
    'wool-knit': { en: 'Merino wool', ar: 'صوف ميرينو' },
    'rib-knit': { en: 'Merino rib', ar: 'صوف مضلّع' },
    'straight-denim': { en: 'Rigid denim', ar: 'دنيم خشن' },
    'leather-jacket': { en: 'Lambskin', ar: 'جلد غنم' },
    'little-knit': { en: 'Cotton knit', ar: 'تريكو قطني' }
  };
  const STOCK = { 'field-shirt': 'low', 'leather-jacket': 'last', 'little-knit': 'low' };

  function save() {
    try {
      sessionStorage.setItem('ghaith.enquiry', JSON.stringify(state.items));
      sessionStorage.setItem('ghaith.details', JSON.stringify(state.details));
      sessionStorage.setItem('ghaith.lang', state.lang);
    } catch (e) {}
  }

  let toastTimer;
  function toast(msg) {
    const el = $('#toast');
    el.textContent = msg;
    el.dataset.open = 'true';
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { el.dataset.open = 'false'; }, 2600);
  }

  /* ---------------- enquiry list ---------------- */
  function addItem(slug, size, qty) {
    const line = state.items.find(i => i.slug === slug && i.size === size);
    if (line) line.qty += qty; else state.items.push({ slug, size, qty });
    save(); paintCount(); renderDrawer();
  }
  function setQty(idx, q) {
    if (q <= 0) state.items.splice(idx, 1); else state.items[idx].qty = q;
    save(); paintCount(); renderDrawer();
  }
  const total = () => state.items.reduce((s, i) => s + (bySlug(i.slug).price * i.qty), 0);
  const count = () => state.items.reduce((s, i) => s + i.qty, 0);

  function paintCount() {
    const c = $('#cartCount'); const n = count();
    c.textContent = n; c.hidden = n === 0;
    $('#cartBtn').setAttribute('aria-label', t('enquiry') + (n ? ' (' + n + ')' : ''));
  }

  const waLink = text => 'https://wa.me/' + BRAND.whatsapp + '?text=' + encodeURIComponent(text);

  /* a blocked window used to lose the order silently: open one first, and
     count it as opened only if the browser actually handed us a window */
  function openWa(url) {
    let w = null;
    try { w = window.open('about:blank', '_blank'); } catch (e) { w = null; }
    if (!w) return false;
    try { w.opener = null; } catch (e) {}
    try { w.location.replace(url); } catch (e) { return false; }
    return true;
  }

  function orderMessage() {
    const lines = [];
    const ar = state.lang === 'ar';
    lines.push(ar ? 'غيث: طلب جديد' : 'GHAITH BY A&Y, new enquiry');
    lines.push('');
    state.items.forEach((i, n) => {
      const p = bySlug(i.slug);
      lines.push((n + 1) + '. ' + L(p.name) + (ar ? '، مقاس ' : ', size ') + i.size + ', ' +
        i.qty + ' × ' + money(p.price) + ' = ' + money(p.price * i.qty));
    });
    lines.push('');
    lines.push((ar ? 'الإجمالي: ' : 'Subtotal: ') + money(total()));
    if (state.details.name) lines.push((ar ? 'الاسم: ' : 'Name: ') + state.details.name);
    if (state.details.phone) lines.push((ar ? 'الهاتف: ' : 'Phone: ') + state.details.phone);
    if (state.details.city) lines.push((ar ? 'المدينة: ' : 'City: ') + state.details.city);
    if (state.details.note) lines.push((ar ? 'ملاحظة: ' : 'Note: ') + state.details.note);
    return lines.join('\n');
  }

  function waBlockedMsg() {
    return state.lang === 'ar'
      ? 'لم يفتح واتساب. راسلنا على ' + BRAND.whatsappDisplay + ' أو اضغط زر واتساب بالأسفل.'
      : 'WhatsApp did not open. Write to us on ' + BRAND.whatsappDisplay + ' or use the WhatsApp button below.';
  }

  /* ---------------- drawer ---------------- */
  let lastFocus = null;
  function openDrawer() {
    lastFocus = document.activeElement;
    renderDrawer();
    $('#drawer').dataset.open = 'true';
    $('#scrim').dataset.open = 'true';
    document.body.classList.add('lock');
    setTimeout(() => $('#drawerClose').focus(), 60);
  }
  function closeDrawer() {
    $('#drawer').dataset.open = 'false';
    $('#scrim').dataset.open = 'false';
    document.body.classList.remove('lock');
    if (lastFocus) lastFocus.focus();
  }

  function renderDrawer() {
    const body = $('#drawerBody'), foot = $('#drawerFoot');
    $('#drawerTitle').textContent = t('enquiry');
    if (!state.items.length) {
      body.innerHTML = '<div class="empty-cart"><p>' + t('enquiryEmpty') + '</p>' +
        '<a class="btn mt-24" href="#/collection" data-close-drawer>' + t('enquiryEmptyCta') + '</a></div>';
      foot.innerHTML = '';
      const b = body.querySelector('[data-close-drawer]');
      if (b) b.addEventListener('click', closeDrawer);
      return;
    }
    body.innerHTML = state.items.map((i, idx) => {
      const p = bySlug(i.slug);
      return '<div class="ci">' +
        '<div class="ci-img"><img src="' + art(p.slug) + '"' + ss(art(p.slug)) + ' alt="' + esc(L(p.name)) + '"></div>' +
        '<div><div class="ci-name">' + esc(L(p.name)) + '</div>' +
        '<div class="ci-meta">' + t('sizeLabel') + ' ' + i.size + '</div>' +
        '<div class="ci-line"><div class="ci-qty">' +
        '<button data-q="' + idx + ':-1" aria-label="-">−</button><span>' + i.qty + '</span>' +
        '<button data-q="' + idx + ':1" aria-label="+">+</button></div>' +
        '<button class="ci-rm" data-rm="' + idx + '">' + (state.lang === 'ar' ? 'إزالة' : 'Remove') + '</button>' +
        '</div></div>' +
        '<div class="ci-price">' + money(p.price * i.qty) + '</div></div>';
    }).join('');

    foot.innerHTML =
      '<div class="sum-row total"><span>' + t('subtotal') + '</span><span>' + money(total()) + '</span></div>' +
      '<div class="fields-2">' +
      '<div class="field"><label for="d-name">' + t('nameF') + '</label><input id="d-name" value="' + esc(state.details.name || '') + '" autocomplete="name"></div>' +
      '<div class="field"><label for="d-phone">' + t('phoneF') + '</label><input id="d-phone" inputmode="tel" value="' + esc(state.details.phone || '') + '" autocomplete="tel"></div>' +
      '</div>' +
      '<div class="field"><label for="d-city">' + t('cityF') + '</label><input id="d-city" value="' + esc(state.details.city || '') + '" autocomplete="address-level2"></div>' +
      '<div class="field"><label for="d-note">' + t('noteF') + '</label><textarea id="d-note">' + esc(state.details.note || '') + '</textarea></div>' +
      '<button class="btn btn--solid btn--wide" id="d-send">' + t('sendWa') + '</button>' +
      '<div class="wa-fail" id="d-fail" data-open="false"></div>' +
      '<div class="wa-note">' + t('waNote') + ' ' + BRAND.whatsappDisplay + '</div>' +
      '<details class="preview"><summary>' + t('previewLabel') + '</summary><pre id="d-prev"></pre></details>';

    body.querySelectorAll('[data-q]').forEach(b => b.addEventListener('click', () => {
      const [idx, d] = b.dataset.q.split(':').map(Number);
      setQty(idx, state.items[idx].qty + d);
    }));
    body.querySelectorAll('[data-rm]').forEach(b => b.addEventListener('click', () => {
      setQty(Number(b.dataset.rm), 0); toast(t('removed'));
    }));

    const fields = { name: $('#d-name'), phone: $('#d-phone'), city: $('#d-city'), note: $('#d-note') };
    Object.keys(fields).forEach(k => fields[k].addEventListener('input', () => {
      state.details[k] = fields[k].value; save();
      $('#d-prev').textContent = orderMessage();
    }));
    $('#d-prev').textContent = orderMessage();
    $('#d-send').addEventListener('click', () => {
      state.details = {
        name: fields.name.value.trim(), phone: fields.phone.value.trim(),
        city: fields.city.value.trim(), note: fields.note.value.trim()
      };
      save();
      if (!state.details.name || !state.details.phone) { toast(t('errName')); fields.name.focus(); return; }
      const url = waLink(orderMessage());
      const ar = state.lang === 'ar';
      const fail = $('#d-fail');
      if (!openWa(url)) {
        /* the order is not lost: the list stays as it is and the customer gets
           a link to tap instead of a window the browser refused to open */
        fail.innerHTML = esc(ar ? 'واتساب لم يفتح. قائمتك كما هي، ولم يُفقد شيء.'
          : 'WhatsApp did not open. Your list is unchanged, and nothing was lost.') +
          '<a href="' + esc(url) + '" target="_blank" rel="noopener">' +
          esc(ar ? 'اضغط هنا لفتح المحادثة' : 'Tap here to open the chat') + '</a>';
        fail.dataset.open = 'true';
        return;
      }
      fail.dataset.open = 'false';
      state.items = [];
      save(); paintCount(); renderDrawer(); closeDrawer();
      toast(ar ? 'أرسل الرسالة في واتساب' : 'Send the message in WhatsApp');
    });
  }
