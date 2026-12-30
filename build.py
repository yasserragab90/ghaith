import json, re, os, sys

VER = sys.argv[1] if len(sys.argv) > 1 else 'v2'
SHARP = VER in ('v5', 'v6', 'v7', 'v9', 'v10')
GROUND = 'deep' if VER in ('v6', 'v9', 'v10') else 'ivory'
LAYOUT = 'grid' if VER in ('v3', 'v4', 'v5', 'v6', 'v7', 'v9', 'v10') else 'bands'

D = '/workspace/ghaith'
data = json.load(open(f'{D}/data.json'))
ART = 'art.json' if VER == 'v2' else ('art-v5.json' if SHARP else 'art-v3.json')
art = json.load(open(f'{D}/{ART}'))
HIDDEN = ('linen-shirt', 'heavyweight-tee')
if VER in ('v6', 'v9', 'v10'):
    for _s in HIDDEN:
        art.pop(_s, None)

photos = dict(data['photos'])
photos.setdefault('about-rack', data['photos']['lookbook'])
photos.setdefault('d-yarn', data['photos']['j1'])
photos.setdefault('d-thread', data['photos']['j2'])
photos.setdefault('d-stitch', data['photos']['story'])
photos.setdefault('d-rack', data['photos']['j3'])
if SHARP:
    # the hero gets its own larger file so it stays sharp while the tiles stay light
    photos['hero'] = 'data:image/jpeg;base64,' + __import__('base64').b64encode(
        open(f'{D}/assets/hero-v5.jpg', 'rb').read()).decode()
if VER == 'v4':
    photos['moment'] = 'data:image/jpeg;base64,' + __import__('base64').b64encode(
        open(f'{D}/assets/moment.jpg', 'rb').read()).decode()


SRCSET = {}
if SHARP:
    import shutil
    imgdir = f'{D}/{VER}/img'
    if os.path.isdir(imgdir):
        shutil.rmtree(imgdir)
    os.makedirs(imgdir)
    for fn in os.listdir(f'{D}/img-src/{GROUND}'):
        if VER in ('v6', 'v9', 'v10') and fn.split('-')[0] in ('linen', 'heavyweight'):
            continue
        shutil.copy(f'{D}/img-src/{GROUND}/{fn}', f'{imgdir}/{fn}')
    shutil.copytree(f'{D}/img-src/photos', f'{imgdir}/photos')
    # the page photographs are files of their own now, not inline data
    urimap = {photos[k]: 'img/photos/%s.webp' % k
              for k in ('lookbook', 'story', 'j1', 'j2', 'j3', 'about1', 'about2')}
    for k, v in list(photos.items()):
        if v in urimap:
            photos[k] = urimap[v]
    photos['hero'] = 'img/hero-1000.jpg'
    SRCSET['img/hero-1000.jpg'] = (' srcset="img/hero-700.jpg 700w, img/hero-1000.jpg 1000w"'
                                   ' sizes="(max-width:860px) 100vw, 54vw"')
    # the tiles: 900 for a high-DPR screen, 600 for a 1x one
    for slug in list(art):
        for kind, suf in (('flat', ''), ('alt', '-alt')):
            if art[slug].get(kind):
                base = 'img/%s%s' % (slug, suf)
                art[slug][kind] = base + '-900.jpg'
                SRCSET[base + '-900.jpg'] = (
                    ' srcset="%s-600.jpg 600w, %s-900.jpg 900w"'
                    ' sizes="(max-width:900px) 92vw, 600px"' % (base, base))


def strip_decl(src, name):
    s = src.strip()
    s = re.sub(r'^const\s+' + name + r'\s*=\s*', '', s)
    s = s.rstrip().rstrip(';')
    return s



def _latin_commas(src):
    """an English string that picked up the Arabic comma gets the Latin one"""
    def fix(m):
        body = m.group(1)
        if '\u060c' in body and not re.search(r'[\u0621-\u064A]', body):
            return "'" + body.replace('\u060c', ',') + "'"
        return m.group(0)
    return re.sub(r"'([^']*)'", fix, src)

P = strip_decl(data['P'], 'P')
POSTS = strip_decl(data['POSTS'], 'POSTS')
SIZES = strip_decl(data['SIZES'], 'SIZE_TABLES')
T = strip_decl(data['T'], 'T')
P, POSTS, T = _latin_commas(P), _latin_commas(POSTS), _latin_commas(T)

css_files = ['style.css', 'style2.css', 'style3.css', 'style4.css']
if VER in ('v3', 'v4', 'v5', 'v6', 'v7', 'v9', 'v10'):
    css_files.append('style5.css')
if VER in ('v9', 'v10'):
    css_files.append('style9.css')
if SHARP:
    css_files.append('style7.css')
if VER == 'v10':
    css_files.append('style10.css')
if VER == 'v4':
    css_files.append('style6.css')
css = '\n'.join(open(f'{D}/src/{f}').read() for f in css_files)
if VER == 'v7':
    css += """
/* hairline tile edge: the alternative to a deeper ground */
.card__media,.g-main{position:relative}
.card__media::after,.g-main::after{content:'';position:absolute;inset:0;border:1px solid rgba(43,43,45,.14);pointer-events:none}
"""

css += """
/* header alignment + last touches */
.header-left{display:flex;align-items:center;gap:8px;min-width:0}
@media(max-width:860px){
  .header-in{grid-template-columns:1fr auto}
  .header-left{gap:0}
}
html[dir="rtl"] .wordmark .main{letter-spacing:.06em}
html[dir="rtl"] .hero__wordmark .main{letter-spacing:.04em}
html[dir="rtl"] .lookbook__line,html[dir="rtl"] .hero__line,html[dir="rtl"] .display{line-height:1.35}
"""

if VER in ('v6', 'v9'):
    css += """
/* seven tiles in two columns: the last one sits centred, not hanging on the left */
@media(min-width:901px){
  .grid>.card:last-child:nth-child(odd){grid-column:1/-1;justify-self:center;
    width:calc((100% - clamp(26px,3.2vw,60px))/2)}
}
"""

body = open(f'{D}/src/body9.html' if VER in ('v9', 'v10') else f'{D}/src/body.html').read()
js = '\n'.join(open(f'{D}/src/{f}').read() for f in ('app1.js', 'app2.js', 'app3.js'))
js = "const LAYOUT = '" + LAYOUT + "';\nconst MOMENT = " + ('true' if VER == 'v4' else 'false') + ";\n" + js
if VER in ('v6', 'v9', 'v10'):
    js = js.replace('const P = ', 'const P_ALL = ', 1)
    js = js.replace('  const POSTS = ',
                    "  const P = P_ALL.filter(function (p) { return %s.indexOf(p.slug) < 0; });\n"
                    "  const POSTS = " % (list(HIDDEN),), 1)
js = (js.replace('__PHOTOS__', json.dumps(photos))
        .replace('__ART__', json.dumps(art))
        .replace('__P__', P)
        .replace('__POSTS__', POSTS)
        .replace('__SIZES__', SIZES)
        .replace('__T__', T))
js = ("const SRCSET = " + json.dumps(SRCSET) + ";\n"
      "const HOVER = (typeof matchMedia === 'function') && matchMedia('(hover:hover) and (pointer:fine)').matches;\n"
      "function ss(u){ return SRCSET[u] || ''; }\n"
      "function ssd(u){ return ss(u).replace(' srcset=',' data-srcset='); }\n"
      # tiles below the first row are fetched only when they come near the screen,
      # so the first screen carries the first row and nothing else
      "function _lzLoad(im){ if(im.dataset.srcset) im.srcset=im.dataset.srcset;\n"
      "  if(im.dataset.src) im.src=im.dataset.src;\n"
      "  im.removeAttribute('data-src'); im.removeAttribute('data-srcset'); }\n"
      "var _lzT = 0;\n"
      "function lazyScan(){ if(_lzT) return; _lzT = setTimeout(function(){ _lzT = 0;\n"
      "  var vh = window.innerHeight || 800, ims = document.querySelectorAll('img[data-src]');\n"
      "  for(var i=0;i<ims.length;i++){ var r = ims[i].getBoundingClientRect();\n"
      "    if(r.top < vh + 300 && r.bottom > -300) _lzLoad(ims[i]); } }, 50); }\n"
      "window.addEventListener('scroll', lazyScan, {passive:true});\n"
      "window.addEventListener('resize', lazyScan);\n"
      "window.addEventListener('load', lazyScan);\n"
      "new MutationObserver(lazyScan).observe(document.documentElement,{childList:true,subtree:true});\n") + js

LANG_ATTR = 'lang="ar" dir="rtl"' if VER in ('v3', 'v4', 'v5', 'v6', 'v7', 'v9', 'v10') else 'lang="en" dir="ltr"'

STATIC_MAIN = """<main id="view" tabindex="-1">
  <section class="wrap page-head">
    <span class="eyebrow">المجموعة الأولى</span>
    <h1 class="display h1 mt-12">المجموعة</h1>
    <p class="lede">تسع قطع بالعاجي والفحمي والزيتوني والشامبانيا. كميات صغيرة، تُقص مرة واحدة، وتبقى في الخط ما دام القماش.</p>
  </section>
  <section class="wrap"><h2 class="display h2">وصل حديثًا</h2></section>
  <section class="wrap"><h2 class="display h2">الأكثر مبيعًا</h2></section>
  <section class="wrap"><h2 class="display h2">المجلة</h2></section>
  <section class="wrap"><h2 class="display h2">قصة غيث</h2></section>
</main>"""

ALWAYS = [
    # the hand-finishing claim, removed on his instruction
    ("Each piece is cut in small runs and finished by hand. When a run ends, it ends,",
     "Each piece is cut in small runs. When a run ends, it ends,"),
    ("Seams, buttons and hems are finished by hand in small batches, and checked one piece at a time before they are packed.",
     "Seams, buttons and hems are checked one piece at a time before they are packed."),
    ("كل قطعة تُقص بكميات صغيرة وتُنهى باليد. وحين تنتهي الكمية تنتهي،",
     "كل قطعة تُقص بكميات صغيرة. وحين تنتهي الكمية تنتهي،"),
    ("الحواشي والأزرار والأطراف تُنهى باليد في دفعات صغيرة، وتُراجع قطعة قطعة قبل التغليف.",
     "الحواشي والأزرار والأطراف تُراجع قطعة قطعة قبل التغليف."),
    # Arabic, not a translation: the "kept in the line" clause
    ("وتبقى في الخط ما دام القماش.", "وتبقى حتى ينتهي القماش."),
    ("تبقى في الخط ما دام القماش.", "تبقى حتى ينتهي القماش."),
    ("ونُبقي القطعة في الخط ما دام القماش", "ونُبقي القطعة حتى ينتهي القماش"),
    ("كميات صغيرة، تُقص مرة، وتبقى", "كميات صغيرة، تُقصّ مرة واحدة، وتبقى"),
    # the hero line, rewritten as Arabic rather than a translation
    ("تسع قطع، تُقص مرة، وتبقى في الخط ما دام القماش.",
     "تسع قطع، تُقصّ مرة واحدة، وتبقى حتى ينتهي القماش."),
    ("تسع قطع، تُقص مرة، وتبقى حتى ينتهي القماش.",
     "تسع قطع، تُقصّ مرة واحدة، وتبقى حتى ينتهي القماش."),
    ("تسع قطع، تُقص مرة واحدة، وتبقى في الخط ما دام القماش.",
     "تسع قطع، تُقصّ مرة واحدة، وتبقى حتى ينتهي القماش."),
]

AR_FIXES = [
    # 1. natural Arabic, not translated English
    ('توصيل مجاني للطلبات فوق ٢٠٠٠ ج.م · استبدال خلال ١٤ يوم · تأكيد الطلبات على واتساب',
     'توصيل مجاني فوق 2,000 ج.م · استبدال خلال 14 يومًا · تأكيد الطلب على واتساب'),
    ("about:'عن العلامة'", "about:'عن غيث'"),
    ('قائمة الطلب', 'قائمة طلبك'),
    ("scroll:'انزل'", "scroll:'تابع للأسفل'"),
    ('غيث كلمة عربية للمطر الذي يأتي بعد انتظار: مطر نافع. وتحمل أيضًا معنى الكرم والتجدّد. أخذنا الكلمة تكليفًا، ملابس تُجدّد ولا تُستبدل، مصنوعة بعناية شيء تنوي الاحتفاظ به.',
     'غيث في العربية: المطر الذي يأتي بعد انتظار، مطر ينفع الأرض ولا يغرقها. وفي الكلمة معنى الكرم والتجدد. أخذناها منهجًا لنا: ملابس تتجدد ولا تُستبدل، مصنوعة بعناية شيء تنوي الاحتفاظ به.'),
    ('اقرأ القصة كاملة', 'اقرأ الحكاية كاملة'),
    ("heroCta2:'قصتنا'", "heroCta2:'حكايتنا'"),
    ('تسع قطع، تُقص مرة، وتبقى في الخط ما دام القماش.', 'تسع قطع، تُقص مرة واحدة، وتبقى في الخط ما دام القماش.'),
    ('تسع قطع بالعاجي والفحمي والزيتوني والشامبانيا. كميات صغيرة، تُقص مرة، وتبقى في الخط ما دام القماش.',
     'تسع قطع بالعاجي والفحمي والزيتوني والشامبانيا. كميات صغيرة، تُقص مرة واحدة، وتبقى في الخط ما دام القماش.'),
    ('المجموعة الأولى، مصوّرة على العلّاقة قبل أن يُقص شيء.', 'المجموعة الأولى، مصوّرة على العلّاقة قبل أن يُقص أي شيء.'),
    ('تُقص مرة، وتُلبس سنوات. العلّاقة قبل المتجر.', 'تُقص مرة واحدة، وتُلبس سنوات. العلّاقة قبل المتجر.'),
    ('الإصدارات تأتي بكميات صغيرة. اترك بريدك وسنضيفك إلى القائمة على واتساب حتى لا يفوتك شيء.',
     'كل إصدار يأتي بكمية صغيرة. اترك بريدك وسنضيفك إلى القائمة على واتساب حتى لا يفوتك شيء.'),
    ('© ٢٠٢٦ غيث، جميع الحقوق محفوظة.', '© 2026 غيث. جميع الحقوق محفوظة.'),
    ('استفسر على واتساب', 'اسأل على واتساب'),
    ('تُأكَّد الطلبات على واتساب، ثم تُوصَّل داخل مصر خلال ٣–٦ أيام عمل. التوصيل مجاني فوق ٢٠٠٠ ج.م، وما دون ذلك يُحدَّد حسب المحافظة قبل التأكيد. الشحن الدولي يُحدَّد لكل طلب.',
     'نؤكد الطلب على واتساب، ثم يوصلك داخل مصر خلال 3–6 أيام عمل. التوصيل مجاني فوق 2,000 ج.م، وما دون ذلك يُحدد حسب المحافظة قبل التأكيد. الشحن الدولي يُحدد لكل طلب على حدة.'),
    ('يمكن استبدال القطع غير المستعملة ببطاقاتها خلال ١٤ يومًا. راسلنا على واتساب برقم طلبك ونرتّب الأمر.',
     'يمكن استبدال القطع غير المستعملة ببطاقاتها خلال 14 يومًا. راسلنا على واتساب برقم طلبك ونرتّب الأمر.'),
    ('بدأ غيث من كلمة. في العربية، الغيث هو المطر الذي يأتي بعد انتظار طويل، النوع الذي يُحيي الأرض ولا يُغرقها. تحمل ثلاثة معانٍ نعود إليها دائمًا: التجدّد، والكرم، والصبر الذي تطلبه الأشياء الجيدة.',
     'بدأ غيث من كلمة. الغيث في العربية هو المطر الذي يأتي بعد انتظار طويل، المطر الذي يُحيي الأرض ولا يُغرقها. وفي الكلمة ثلاثة معانٍ نعود إليها: التجدد، والكرم، والصبر الذي تطلبه الأشياء الجيدة.'),
    ('نبني مجموعات صغيرة حول قماش نثق به، بلوحة ألوان لا تَقدم: عاجي، فحمي، زيتوني، شامبانيا. لا شيء صاخب. ولا شيء يطلب الاستبدال في الموسم التالي.',
     'نبني مجموعات صغيرة حول قماش نثق به، بلوحة ألوان لا تَقدم: عاجي، فحمي، زيتوني، شامبانيا. لا شيء صاخب، ولا شيء يطلب أن يُستبدل في الموسم التالي.'),
    ('نبدأ من القماش لا من الرسم. إن لم يكن القماش صحيحًا في اليد، لا تُصنع القطعة.',
     'نبدأ من القماش، لا من الرسم. إن لم يكن القماش صحيحًا في اليد، لا تُصنع القطعة.'),
    ('المقاسات بالسنتيمتر، مأخوذة مسطّحة. إن كنت بين مقاسين فاختر الأكبر، قَصّاتنا واسعة.',
     'المقاسات بالسنتيمتر، مأخوذة والقطعة مفرودة. إن كنت بين مقاسين فاختر الأكبر، فقصّاتنا واسعة.'),
    ('كلّمنا', 'تواصل معنا'),
    ('أسئلة مقاسات، طلب، أو قطعة لا تجدها، اكتب لنا ويجيبك إنسان.',
     'سؤال عن مقاس، أو طلب، أو قطعة لم تجدها؟ اكتب لنا، وسيجيبك إنسان.'),
    ('قَصّة', 'قصة'), ('القَصّة', 'القصة'), ('القصة', 'القصة'),
    ('قِس', 'قس'),
    # product names and colours that read as translations
    ('قميص فيلد، زيتوني', 'قميص ميداني، زيتوني'),
    ('دنيم', 'جينز'),
    ('مضلّع', 'مضلع'),
    ('جاكيت موتو نقي من الجلد الأسود، بلا زخارف معدنية.', 'جاكيت جلد أسود بقصة دراجة، بلا زخارف معدنية.'),
    ('تريكو مضلّع، كامل', 'تريكو مضلّع، جملي'),
    ('تريكو صغير، شوفان', 'تريكو صغير، شوفاني'),
    ("ar:'كامل'", "ar:'جملي'"),
    ("ar:'شوفان'", "ar:'شوفاني'"),
    ('تريكو مضلع، كامل', 'تريكو مضلع، جملي'),
]

BODY = body.replace('<main id="view" tabindex="-1"></main>', STATIC_MAIN) if VER in ('v3', 'v4', 'v5', 'v6', 'v7', 'v9', 'v10') else body

html = f"""<!doctype html>
<html {LANG_ATTR}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="robots" content="noindex,nofollow,noarchive">
<title>GHAITH BY A&amp;Y | Contemporary Fashion</title>
<meta name="description" content="GHAITH BY A&amp;Y | contemporary essentials in ivory, charcoal, olive and champagne.">
<meta name="theme-color" content="#F3EEE2">
<meta property="og:title" content="GHAITH BY A&amp;Y">
<meta property="og:description" content="Contemporary essentials. Ivory, charcoal, olive, champagne.">
<meta property="og:type" content="website">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Crect width='100' height='100' fill='%232B2B2D'/%3E%3Cg fill='none' stroke='%23F3EEE2' stroke-width='7' stroke-linecap='square'%3E%3Cpath d='M79.5 21.5A41 41 0 1 0 79.5 78.5'/%3E%3Cpath d='M70.9 29.8A29 29 0 1 0 70.9 70.2'/%3E%3Cline x1='73' y1='50' x2='46' y2='50'/%3E%3C/g%3E%3C/svg%3E">
<style>
{data['fonts']}
{open(f'{D}/src/arabic.css').read()}
{css}
</style>
</head>
<body>
{BODY}
<script>
{js}
</script>
</body>
</html>
"""

for _o, _n in ALWAYS:
    html = html.replace(_o, _n)

if SHARP:
    # the typefaces are files of their own: inline they were re-downloaded with
    # every page view, and a woff2 does not gzip, so the page carried them whole.
    os.makedirs(f'{D}/{VER}/fonts', exist_ok=True)
    _b64 = __import__('base64')
    _n = [0]

    def _font(m):
        _n[0] += 1
        name = 'f%d.woff2' % _n[0]
        open(f'{D}/{VER}/fonts/{name}', 'wb').write(_b64.b64decode(m.group(1)))
        return 'url(fonts/%s)' % name
    html = re.sub(r'url\(data:font/woff2;base64,([A-Za-z0-9+/=]+)\)', _font, html)

if VER in ('v3', 'v4', 'v5', 'v6', 'v7', 'v9', 'v10'):
    html = html.replace("sessionStorage.getItem('ghaith.lang') || 'en'", "sessionStorage.getItem('ghaith.lang') || 'ar'")
    missed = []
    for old, new in AR_FIXES:
        if old not in html:
            missed.append(old[:40])
        html = html.replace(old, new)
    if missed:
        print('WARNING: fixes not applied:', missed)

if VER in ('v6', 'v9', 'v10'):
    for _a, _b in (
            ('تسع قطع', 'سبع قطع'),
            ('Nine pieces', 'Seven pieces'),
            ('This is a placeholder. Replace it in the BRAND block at the top of the file.', ''),
            ('هذه قيمة مبدئية. استبدلها في كتلة BRAND أعلى الملف.', '')):
        html = html.replace(_a, _b)

for line in ("breakLine2: 'Every seam is finished by hand, in Cairo.'",
             "breakLine2: 'كل خيط يُنهى باليد، في القاهرة.'"):
    html = html.replace(line, "breakLine2: ''")

os.makedirs(f'{D}/{VER}', exist_ok=True)
open(f'{D}/{VER}/index.html', 'w', encoding='utf-8').write(html)
print('built', VER, len(html))
