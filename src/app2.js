  /* ---------------- shared markup ---------------- */
  const NEW = ['field-shirt', 'little-knit', 'heavyweight-tee'];
  const BEST = ['leather-jacket', 'wool-knit', 'straight-denim'];

  function card(slug, opts) {
    opts = opts || {};
    const p = bySlug(slug);
    const nl = T[state.lang];
    const badge = p.badge === 'sale' ? '<span class="card__badge card__badge--sale">' + (state.lang === 'ar' ? 'عرض' : 'Sale') + '</span>'
      : p.badge === 'new' ? '<span class="card__badge">' + (state.lang === 'ar' ? 'جديد' : 'New') + '</span>' : '';
    const alt = art(p.slug, 'alt');
    const mat = (MATERIAL[p.slug] || {})[state.lang] || '';
    const stock = STOCK[p.slug] || 'in';
    const stockTxt = stock === 'last' ? nl.stockLast : stock === 'low' ? nl.stockLow : nl.stockIn;
    const altText = L(p.name) + ', ' + L(p.colour) + (mat ? ', ' + mat : '');
    return '<a class="card' + (opts.lead ? ' card--lead' : '') + '" href="#/product/' + p.slug + '">' +
      '<div class="card__media">' + badge +
        (opts.eager
          ? '<img class="card__flat" src="' + art(p.slug) + '"' + ss(art(p.slug)) + ' alt="' + esc(altText) + '" loading="eager" decoding="async">'
          : '<img class="card__flat" data-src="' + art(p.slug) + '"' + ssd(art(p.slug)) + ' alt="' + esc(altText) + '" decoding="async">') +
        (alt && HOVER ? '<img class="card__alt" src="' + alt + '"' + ss(alt) + ' alt="" aria-hidden="true" loading="lazy" decoding="async">' : '') +
        '<span class="card__size">' + esc(nl.selectSize) + '</span>' +
      '</div>' +
      '<div class="card__name">' + esc(L(p.name)) + '</div>' +
      '<div class="card__meta">' + esc(T[state.lang].nav[p.cat]) + ' · ' + esc(L(p.colour)) + (mat ? ' · ' + esc(mat) : '') + '</div>' +
      '<div class="card__price"><span class="now latin">' + money(p.price) + '</span>' +
      (p.old ? '<span class="old latin">' + money(p.old) + '</span>' : '') + '</div>' +
      '<div class="card__swatches"><span class="sw" style="background:' + p.hex + '" title="' + esc(L(p.colour)) + '"></span></div>' +
      '<div class="card__stock' + (stock === 'in' ? '' : ' card__stock--low') + '">' + esc(stockTxt) + '</div>' +
      '</a>';
  }

  function collectionBands(nl) {
    if (typeof LAYOUT !== 'undefined' && LAYOUT === 'grid') {
      return '<div class="wrap"><div class="grid">' +
        P.map(function (p, i) { return card(p.slug, { eager: i < 2 }); }).join('') + '</div></div>';
    }
    const band = (lead, rest, flip) => '<div class="band' + (flip ? ' band--flip' : '') + '">' +
      card(lead, { lead: true, eager: true }) + rest.map(s => card(s)).join('') + '</div>';
    const brk = (img, line) => '<div class="break"><img src="' + img + '" alt="" loading="lazy" decoding="async">' +
      (line ? '<div class="break__in"><p>' + esc(line) + '</p></div>' : '') + '</div>';
    const wrap = h => '<div class="wrap">' + h + '</div>';
    return wrap(band('heavyweight-tee', ['linen-shirt', 'denim-shirt'])) +
      brk(IMG.lookbook, nl.breakLine1) +
      wrap(band('leather-jacket', ['field-shirt', 'wool-knit'], true)) +
      brk(IMG['d-stitch'] || IMG.story, nl.breakLine2) +
      wrap(band('rib-knit', ['straight-denim', 'little-knit']));
  }

  function postCard(post) {
    return '<a class="post" href="#/journal/' + post.slug + '">' +
      '<div class="media"><img src="' + (IMG[post.img] || IMG.j2) + '" alt="" loading="lazy" decoding="async"></div>' +
      '<time>' + L(post.date) + '</time>' +
      '<h3>' + esc(L(post.title)) + '</h3>' +
      '<p>' + esc(L(post.excerpt)) + '</p></a>';
  }

  function pageHead(eyebrow, title, lede, crumbs) {
    return '<div class="wrap page-head">' +
      (crumbs ? '<div class="crumbs" style="padding-top:0">' + crumbs + '</div>' : '') +
      '<span class="eyebrow">' + esc(eyebrow) + '</span>' +
      '<h1 class="display h1 mt-12">' + esc(title) + '</h1>' +
      (lede ? '<p class="lede mt-24">' + esc(lede) + '</p>' : '') + '</div>';
  }

  /* the one loud beat: full-bleed cloth, one line */
  function moment() {
    if (typeof MOMENT === 'undefined' || !MOMENT) return '';
    const ar = state.lang === 'ar';
    return '<section class="moment" aria-label="' + (ar ? 'القماش' : 'The cloth') + '">' +
      '<img class="moment__img" src="' + IMG.moment + '" alt="" loading="lazy" decoding="async">' +
      '<div class="moment__scrim"></div>' +
      '<div class="moment__in">' +
      '<span class="moment__kick">' + (ar ? 'من داخل القماش' : 'From inside the cloth') + '</span>' +
      '<h2 class="display moment__line">' + (ar ? 'اقترب أكثر.' : 'Come closer.') + '</h2>' +
      '<span class="moment__rule"></span>' +
      '</div></section>';
  }

  /* ---------------- views ---------------- */
  function viewHome() {
    const nl = T[state.lang];
    const counts = c => P.filter(p => p.cat === c).length;
    return '' +
      '<section class="hero">' +
      '<div class="hero__type">' +
      '<span class="eyebrow">' + esc(nl.collectionEyebrow) + '</span>' +
      '<div class="hero__wordmark"><span class="main">GHAITH</span><span class="sub">BY A&amp;Y</span></div>' +
      '<p class="hero__line">' + esc(nl.heroLine) + '</p>' +
      '<div class="hero__cta">' +
      '<a class="btn" href="#/collection">' + esc(nl.viewCollection) + '</a>' +
      '<a class="link-more" href="#/about">' + esc(nl.heroCta2) + '</a>' +
      '</div>' +
      '<p class="hero__note">' + esc(nl.heroNote) + '</p>' +
      '</div>' +
      '<div class="hero__media"><img src="' + IMG.hero + '"' + ss(IMG.hero) + ' alt="" fetchpriority="high" decoding="async"></div>' +
      '</section>' +
      moment() +

      '<section class="lookbook">' +
      '<img src="' + IMG.lookbook + '" alt="" loading="lazy" decoding="async">' +
      '<div class="lookbook__in"><p class="lookbook__line">' + esc(nl.lookbookLine) + '</p></div>' +
      '</section>' +

      '<section class="section" id="collection">' +
      '<div class="wrap">' +
      '<div class="sec-head"><div><span class="eyebrow">' + esc(nl.collectionEyebrow) + '</span>' +
      '<h2 class="display h2">' + esc(nl.collectionTitle) + '</h2></div>' +
      '<a class="link-more" href="#/collection">' + esc(nl.viewCollection) + '</a></div>' +
      '</div>' +
      collectionBands(nl) +
      '<div class="wrap"><p class="catalog-note">' + esc(nl.collectionNote) + '</p></div>' +
      '</section>' +

      '<section class="section section--tight"><div class="wrap">' +
      '<div class="cats">' +
      ['women', 'men', 'kids'].map(c => '<a class="cat cat--' + c + '" href="#/collection/' + c + '">' +
        '<h3>' + esc(nl.nav[c]) + '</h3><span>' + counts(c) + ' ' + esc(nl.catCount) + '</span></a>').join('') +
      '</div></div></section>' +

      '<section class="story"><div class="wrap story-in">' +
      '<div><span class="eyebrow" style="color:rgba(243,238,226,.5)">' + esc(nl.storyEyebrow) + '</span>' +
      '<h2 class="display h2">' + esc(nl.storyTitle) + '</h2>' +
      '<p>' + esc(nl.storyShort) + '</p>' +
      '<a class="link-more" style="color:var(--ivory);border-color:rgba(243,238,226,.5)" href="#/about">' + esc(nl.storyCta) + '</a></div>' +
      '<div class="story-img"><img src="' + IMG.story + '" alt="" loading="lazy" decoding="async"></div>' +
      '</div></section>' +

      '<section class="section"><div class="wrap">' +
      '<div class="sec-head"><div><span class="eyebrow">' + esc(nl.journalEyebrow) + '</span>' +
      '<h2 class="display h2">' + esc(nl.journalTitle) + '</h2></div>' +
      '<a class="link-more" href="#/journal">' + esc(nl.journalAll) + '</a></div>' +
      '<div class="journal">' + POSTS.map(postCard).join('') + '</div>' +
      '</div></section>' +

      '<section class="news"><span class="eyebrow" style="color:rgba(243,238,226,.55)">' + esc(nl.newsEyebrow) + '</span>' +
      '<h2 class="display h2">' + esc(nl.newsTitle) + '</h2>' +
      '<p>' + esc(nl.newsBody) + '</p>' +
      '<form class="news-form" id="newsForm"><input type="email" required placeholder="' + esc(nl.newsPlaceholder) + '" aria-label="' + esc(nl.newsPlaceholder) + '">' +
      '<button type="submit">' + esc(nl.newsBtn) + '</button></form>' +
      '<div class="note">' + esc(nl.newsNote) + '</div></section>';
  }

  function viewCollection(cat, sort) {
    const nl = T[state.lang];
    let list = P.slice();
    if (cat && cat !== 'all') list = list.filter(p => p.cat === cat);
    if (sort === 'low') list.sort((a, b) => a.price - b.price);
    else if (sort === 'high') list.sort((a, b) => b.price - a.price);
    const chips = [['all', nl.filterAll], ['women', nl.nav.women], ['men', nl.nav.men], ['kids', nl.nav.kids]];
    return pageHead(nl.collectionEyebrow, nl.collectionTitle, nl.collectionLede,
      '<a href="#/">' + esc(nl.navHome || 'Home') + '</a> / <span>' + esc(nl.collectionTitle) + '</span>') +
      '<div class="wrap">' +
      '<div class="filters">' +
      '<div class="chips" role="group">' + chips.map(([k, l]) =>
        '<button class="chip" data-cat="' + k + '" aria-pressed="' + ((cat || 'all') === k) + '">' + esc(l) + '</button>').join('') + '</div>' +
      '<div class="sort"><label for="sortSel">' + esc(nl.sortLabel) + '</label>' +
      '<select id="sortSel"><option value="new">' + esc(nl.sortNew) + '</option>' +
      '<option value="low"' + (sort === 'low' ? ' selected' : '') + '>' + esc(nl.sortLow) + '</option>' +
      '<option value="high"' + (sort === 'high' ? ' selected' : '') + '>' + esc(nl.sortHigh) + '</option></select></div>' +
      '</div>' +
      (function () {
        const isFull = list.length === P.length && (!cat || cat === 'all') && (!sort || sort === 'new');
        const useBands = isFull && typeof LAYOUT !== 'undefined' && LAYOUT === 'bands';
        const cards = list.length
          ? (useBands
              ? collectionBands(nl) + '<div class="wrap"><p class="small mt-24">' + list.length + ' ' + (list.length === 1 ? nl.resultsOne : nl.resultsMany) + ' · ' + esc(nl.collectionNote) + '</p></div>'
              : '<div class="grid">' + list.map(p => card(p.slug)).join('') + '</div>' +
                '<p class="small mt-24">' + list.length + ' ' + (list.length === 1 ? nl.resultsOne : nl.resultsMany) + ' · ' + esc(nl.collectionNote) + '</p>')
          : '<div class="empty"><h3 class="display h3">' + esc(nl.emptyTitle) + '</h3><p class="mt-12">' + esc(nl.emptyBody) + '</p></div>';
        return useBands ? '</div>' + cards : cards + '</div>';
      })();
  }

  function viewProduct(slug) {
    const p = bySlug(slug);
    const nl = T[state.lang];
    if (!p) return viewCollection('all');
    const crumb = '<a href="#/">' + (state.lang === 'ar' ? 'الرئيسية' : 'Home') + '</a><span>/</span>' +
      '<a href="#/collection">' + esc(nl.nav.collection) + '</a><span>/</span><span>' + esc(L(p.name)) + '</span>';
    const related = P.filter(x => x.slug !== p.slug && x.cat === p.cat).slice(0, 3);
    const rel = related.length ? related : P.filter(x => x.slug !== p.slug).slice(0, 3);
    const shots = [{ src: art(p.slug), label: 'flat' }, { src: art(p.slug, 'alt') || art(p.slug, 'swatch'), label: 'detail' }];

    return '<div class="wrap">' + '<div class="crumbs">' + crumb + '</div>' + '</div>' +
      '<div class="wrap pdp">' +
      '<div class="gallery">' +
      '<div class="g-main"><img id="gMain" src="' + shots[0].src + '"' + ss(shots[0].src) + ' alt="' + esc(L(p.name)) + '"></div>' +
      '<div class="g-thumbs">' + shots.map((s, i) =>
        '<button data-i="' + i + '" aria-current="' + (i === 0) + '" aria-label="' + esc(L(p.name)) + ' ' + (i + 1) + '">' +
        '<img src="' + s.src + '"' + ss(s.src) + ' alt="" loading="lazy"></button>').join('') + '</div>' +
      '<div class="g-strip">' + shots.map(s =>
        '<figure><img src="' + s.src + '"' + ss(s.src) + ' alt="' + esc(L(p.name)) + '" loading="lazy" decoding="async"></figure>').join('') + '</div>' +
      '<p class="small" style="margin-top:12px">' + esc(nl.studyNote) + '</p>' +
      '</div>' +
      '<div class="pd-info">' +
      '<span class="eyebrow">' + esc(nl.nav[p.cat]) + '</span>' +
      '<h1>' + esc(L(p.name)) + '</h1>' +
      '<div class="pd-price"><span>' + money(p.price) + '</span>' + (p.old ? '<span class="old">' + money(p.old) + '</span>' : '') + '</div>' +
      '<p class="pd-desc">' + esc(L(p.short)) + '</p>' +
      '<div class="pd-group"><div class="pd-lbl"><span>' + esc(nl.colourLabel) + '</span></div>' +
      '<div class="swatches"><span class="sw" style="background:' + p.hex + '" aria-hidden="true"></span>' +
      '<span class="sw-name">' + esc(L(p.colour)) + '</span></div></div>' +
      '<div class="pd-group"><div class="pd-lbl"><span>' + esc(nl.sizeLabel) + '</span>' +
      '<a href="#/sizes">' + esc(nl.sizeGuide) + '</a></div>' +
      '<div class="sizes" id="sizes">' + p.sizes.map(s =>
        '<button class="size" data-size="' + s + '" aria-pressed="false">' + s + '</button>').join('') + '</div></div>' +
      '<div class="pd-group"><div class="pd-lbl"><span>' + esc(nl.qtyLabel) + '</span></div>' +
      '<div class="qty"><button id="qMinus" aria-label="-">−</button><span id="qVal">1</span><button id="qPlus" aria-label="+">+</button></div></div>' +
      '<div class="pd-buy">' +
      '<button class="btn btn--solid btn--wide" id="addBtn">' + esc(nl.addToEnquiry) + '</button>' +
      '<a class="btn btn--wide" id="waBtn" href="#" target="_blank" rel="noopener">' + esc(nl.orderWa) + '</a>' +
      '</div>' +
      '<p class="pd-note">' + esc(nl.deliveryBody) + '</p>' +
      '<div class="pd-meta">' +
      '<details class="acc" open><summary>' + esc(nl.accFabric) + '</summary><div class="acc-body">' +
      '<p style="margin-bottom:12px">' + esc(L(p.fabric)) + '</p>' +
      '<p style="font-size:10px;letter-spacing:.16em;text-transform:uppercase;color:var(--muted);margin-bottom:8px">' + esc(nl.careTitle) + '</p>' +
      '<ul>' + L(p.care).map(c => '<li>' + esc(c) + '</li>').join('') + '</ul></div></details>' +
      '<details class="acc"><summary>' + esc(nl.accFit) + '</summary><div class="acc-body"><p>' + esc(L(p.fit)) + '</p></div></details>' +
      '<details class="acc"><summary>' + esc(nl.accDelivery) + '</summary><div class="acc-body">' +
      '<p style="margin-bottom:10px">' + esc(nl.deliveryBody) + '</p><p>' + esc(nl.returnsBody) + '</p></div></details>' +
      '</div>' +
      '</div>' +
      '</div>' +
      '<section class="section section--tight"><div class="wrap">' +
      '<div class="sec-head"><h2 class="display h2">' + esc(nl.alsoLike) + '</h2></div>' +
      '<div class="grid">' + rel.map(x => card(x.slug)).join('') + '</div></div></section>';
  }

  function viewAbout() {
    const nl = T[state.lang];
    return pageHead(nl.aboutEyebrow, nl.aboutTitle) +
      '<div class="wrap">' +
      '<div class="ed-grid">' +
      '<div><p class="lede">' + esc(nl.aboutP1) + '</p>' +
      '<p class="lede mt-24">' + esc(nl.aboutP2) + '</p>' +
      '<p class="lede mt-24">' + esc(nl.aboutP3) + '</p></div>' +
      '<div class="ed-img"><img src="' + IMG.about1 + '" alt="" loading="lazy"></div>' +
      '</div>' +
      '<blockquote class="pull">' + esc(nl.aboutPull) + '</blockquote>' +
      '<div class="ed-grid">' +
      '<div class="ed-img"><img src="' + IMG.about2 + '" alt="" loading="lazy"></div>' +
      '<div><span class="eyebrow">' + esc(nl.aboutHowTitle) + '</span>' +
      '<div class="three mt-24" style="grid-template-columns:1fr">' +
      [[nl.aboutC1, nl.aboutC1b], [nl.aboutC2, nl.aboutC2b], [nl.aboutC3, nl.aboutC3b]].map(([h, b]) =>
        '<div><h3>' + esc(h) + '</h3><p>' + esc(b) + '</p></div>').join('') +
      '</div>' +
      '<a class="btn mt-24" href="#/collection">' + esc(nl.aboutCta) + '</a></div>' +
      '</div>' +
      '</div>';
  }

  function sizeTable(key, title) {
    const tb = SIZE_TABLES[key];
    return '<h2 class="display h3 mt-40">' + esc(title) + '</h2>' +
      '<div class="table-wrap"><table class="size"><thead><tr>' +
      tb.head.map(h => '<th>' + esc(h) + '</th>').join('') + '</tr></thead><tbody>' +
      tb.rows.map(r => '<tr>' + r.map(c => '<td>' + esc(c) + '</td>').join('') + '</tr>').join('') +
      '</tbody></table></div>';
  }

  function viewSizes() {
    const nl = T[state.lang];
    return pageHead(nl.sizesEyebrow, nl.sizesTitle, nl.sizesLede) +
      '<div class="wrap">' +
      sizeTable('men', nl.sizesMen) + sizeTable('women', nl.sizesWomen) +
      sizeTable('denim', nl.sizesDenim) + sizeTable('kids', nl.sizesKids) +
      '<h2 class="display h3 mt-40">' + esc(nl.sizesHowTitle) + '</h2>' +
      '<div class="three mt-24">' +
      [nl.sizesHow1, nl.sizesHow2, nl.sizesHow3].map(x => '<p>' + esc(x) + '</p>').join('') + '</div>' +
      '<div class="note-box">' + esc(nl.sizesNote) + '</div>' +
      '</div>';
  }

  function viewJournal() {
    const nl = T[state.lang];
    return pageHead(nl.journalEyebrow, nl.journalTitle, nl.journalLede) +
      '<div class="wrap"><div class="journal">' + POSTS.map(postCard).join('') + '</div></div>';
  }

  function viewPost(slug) {
    const post = POSTS.find(p => p.slug === slug);
    const nl = T[state.lang];
    if (!post) return viewJournal();
    const crumb = '<a href="#/">' + (state.lang === 'ar' ? 'الرئيسية' : 'Home') + '</a><span>/</span>' +
      '<a href="#/journal">' + esc(nl.nav.journal) + '</a><span>/</span><span>' + esc(L(post.title)) + '</span>';
    return '<div class="wrap" style="padding-top:26px"><div class="crumbs" style="padding-top:0">' + crumb + '</div></div>' +
      '<div class="wrap"><article class="article">' +
      '<div class="meta">' + esc(L(post.date)) + '</div>' +
      '<h1>' + esc(L(post.title)) + '</h1>' +
      '<figure><img src="' + (IMG[post.img] || IMG.j2) + '" alt=""><figcaption>GHAITH BY A&amp;Y</figcaption></figure>' +
      L(post.body).map(par => '<p>' + esc(par) + '</p>').join('') +
      '<a class="link-more" href="#/journal">' + esc(nl.journalAll) + '</a>' +
      '</article></div>';
  }

  function viewContact() {
    const nl = T[state.lang];
    const rows = [
      [nl.contactWa, '<a dir="ltr" href="' + waLink(state.lang === 'ar' ? 'مرحبًا غيث، عندي استفسار.' : 'Hello GHAITH, I have a question.') + '" target="_blank" rel="noopener">' + BRAND.whatsappDisplay + '</a>'],
      [nl.contactPhone, '<a dir="ltr" href="tel:+' + BRAND.phone + '">' + BRAND.phoneDisplay + '</a>'],
      [nl.contactEmail, '<a href="mailto:' + BRAND.email + '">' + BRAND.email + '</a>' + ph()],
      [nl.contactIg, '<a href="' + BRAND.instagramUrl + '" target="_blank" rel="noopener">' + BRAND.instagram + '</a>' + ph()],
      [nl.contactAddress, BRAND.address + ph()]
    ];
    return pageHead(nl.contactEyebrow, nl.contactTitle, nl.contactLede) +
      '<div class="wrap contact-grid">' +
      '<div><div class="c-list">' + rows.map(([k, v]) =>
        '<div class="c-item"><span class="k">' + esc(k) + '</span><span class="v">' + v + '</span></div>').join('') + '</div>' +
      '<p class="small mt-24">' + esc(nl.placeholderNote) + '</p></div>' +
      '<div class="form-card"><h2 class="display h3" style="font-size:22px">' + esc(nl.contactFormTitle) + '</h2>' +
      '<form id="contactForm" class="mt-24">' +
      '<div class="field"><label for="cf-name">' + esc(nl.formName) + '</label><input id="cf-name" required autocomplete="name"></div>' +
      '<div class="field"><label for="cf-contact">' + esc(nl.formContact) + '</label><input id="cf-contact" required autocomplete="tel"></div>' +
      '<div class="field"><label for="cf-msg">' + esc(nl.formMsg) + '</label><textarea id="cf-msg" required></textarea></div>' +
      '<button class="btn btn--solid btn--wide" type="submit">' + esc(nl.formSend) + '</button>' +
      '<div class="wa-note">' + t('waNote') + ' ' + BRAND.whatsappDisplay + '</div>' +
      '</form></div>' +
      '</div>';
  }

  function viewPolicies() {
    const en = state.lang === 'en';
    const crumb = '<a href="#/">' + (en ? 'Home' : 'الرئيسية') + '</a><span>/</span><span>' + (en ? 'Information' : 'معلومات') + '</span>';
    const blocks = en ? [
      ['Delivery', 'Orders are confirmed on WhatsApp before anything is cut or packed. Delivery inside Egypt takes 3–6 working days. Delivery is free over EGP 2,000; below that it is quoted by governorate before you confirm. International delivery is quoted per order.'],
      ['Returns & exchange', 'Unworn pieces with their tags can be exchanged within 14 days of delivery. Write to us on WhatsApp with your order number and we will arrange the exchange. Pieces made to order cannot be returned unless they are faulty.'],
      ['Privacy', 'We collect only what we need to answer you and deliver your order: your name, phone number, city and any note you send. Your enquiry goes to our WhatsApp, not to a database on this website. This page stores nothing about you.'],
      ['Terms', 'Prices are in Egyptian pounds and may change without notice. Colours can differ slightly between screens and cloth. Nothing on this site is a binding offer until we confirm your order on WhatsApp.']
    ] : [
      ['التوصيل', 'تُأكَّد الطلبات على واتساب قبل القص أو التغليف. التوصيل داخل مصر من ٣ إلى ٦ أيام عمل. التوصيل مجاني فوق ٢٠٠٠ ج.م، وما دون ذلك يُحدَّد حسب المحافظة قبل التأكيد. الشحن الدولي يُحدَّد لكل طلب.'],
      ['الاستبدال', 'يمكن استبدال القطع غير المستعملة ببطاقاتها خلال ١٤ يومًا من الاستلام. راسلنا على واتساب برقم طلبك ونرتّب الاستبدال. القطع المصنوعة خصيصًا لا تُرد إلا إن كان بها عيب.'],
      ['الخصوصية', 'نجمع فقط ما نحتاجه للرد عليك وتوصيل طلبك: اسمك، ورقم هاتفك، ومدينتك، وأي ملاحظة ترسلها. طلبك يذهب إلى واتساب، لا إلى قاعدة بيانات على هذا الموقع. هذه الصفحة لا تحفظ شيئًا عنك.'],
      ['الشروط', 'الأسعار بالجنيه المصري وقد تتغير دون إشعار. قد تختلف الألوان قليلًا بين الشاشة والقماش. لا شيء في هذا الموقع يُعد عرضًا ملزمًا حتى نؤكد طلبك على واتساب.']
    ];
    return pageHead(en ? 'Information' : 'معلومات', t('policiesTitle'), null, crumb) +
      '<div class="wrap"><article class="article">' +
      blocks.map(([h, b]) => '<h2 class="display h3 mt-40">' + esc(h) + '</h2><p class="mt-12">' + esc(b) + '</p>').join('') +
      '</article></div>';
  }
