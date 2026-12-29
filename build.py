import json, re, os, sys

VER = sys.argv[1] if len(sys.argv) > 1 else 'v2'
LAYOUT = 'grid' if VER == 'v3' else 'bands'

D = '/workspace/ghaith'
data = json.load(open(f'{D}/data.json'))
art = json.load(open(f'{D}/art.json'))

photos = dict(data['photos'])
photos.setdefault('about-rack', data['photos']['lookbook'])
photos.setdefault('d-yarn', data['photos']['j1'])
photos.setdefault('d-thread', data['photos']['j2'])
photos.setdefault('d-stitch', data['photos']['story'])
photos.setdefault('d-rack', data['photos']['j3'])


def strip_decl(src, name):
    s = src.strip()
    s = re.sub(r'^const\s+' + name + r'\s*=\s*', '', s)
    s = s.rstrip().rstrip(';')
    return s


P = strip_decl(data['P'], 'P')
POSTS = strip_decl(data['POSTS'], 'POSTS')
SIZES = strip_decl(data['SIZES'], 'SIZE_TABLES')
T = strip_decl(data['T'], 'T')

css = '\n'.join(open(f'{D}/src/{f}').read() for f in ('style.css', 'style2.css', 'style3.css', 'style4.css'))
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

body = open(f'{D}/src/body.html').read()
js = '\n'.join(open(f'{D}/src/{f}').read() for f in ('app1.js', 'app2.js', 'app3.js'))
js = "const LAYOUT = '" + LAYOUT + "';\n" + js
js = (js.replace('__PHOTOS__', json.dumps(photos))
        .replace('__ART__', json.dumps(art))
        .replace('__P__', P)
        .replace('__POSTS__', POSTS)
        .replace('__SIZES__', SIZES)
        .replace('__T__', T))

html = f"""<!doctype html>
<html lang="en" dir="ltr">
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
{body}
<script>
{js}
</script>
</body>
</html>
"""

os.makedirs(f'{D}/{VER}', exist_ok=True)
open(f'{D}/{VER}/index.html', 'w', encoding='utf-8').write(html)
print('built', VER, len(html))
