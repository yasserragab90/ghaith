"""v8 only: one photograph means one photograph, and the four get a page that reads right."""
p = '/workspace/ghaith/v8/index.html'
h = open(p, encoding='utf-8').read()

old_shots = """    const shots = [{ src: art(p.slug), label: 'flat' }, { src: art(p.slug, 'alt') || art(p.slug, 'swatch'), label: 'detail' }];"""
new_shots = """    const _srcs = [art(p.slug), art(p.slug, 'alt') || art(p.slug, 'swatch')].filter((s, i, a) => s && a.indexOf(s) === i);
    const shots = _srcs.map((s, i) => ({ src: s, label: i ? 'detail' : 'flat' }));"""
assert h.count(old_shots) == 1, 'shots line'
h = h.replace(old_shots, new_shots, 1)

start = h.find("""'<div class="g-thumbs">'""")
end_marker = """decoding="async"></figure>').join('') + '</div>' +"""
end = h.find(end_marker)
assert start > 0 and end > start, 'gallery block'
end += len(end_marker)
block = h[start:end]

thumbs_at = block.find("""'<div class="g-strip">'""")
assert thumbs_at > 0
thumbs = block[:thumbs_at].rstrip().rstrip('+').rstrip()
strip = block[thumbs_at:].rstrip().rstrip('+').rstrip()
new_block = ("(shots.length > 1 ? " + thumbs + " : '') + "
             "(shots.length > 1 ? " + strip + " : '') +")
h = h[:start] + new_block + h[end:]

# the gallery wrapper tells the CSS when there is only one photograph
old_g = """'<div class="gallery">' +"""
new_g = """'<div class="gallery' + (shots.length > 1 ? '' : ' gallery--single') + '">' +"""
assert h.count(old_g) == 1, 'gallery wrapper'
h = h.replace(old_g, new_g, 1)

# on a phone the main image is hidden and the strip is the gallery, so a single
# photograph has to bring the main image back
css = """<style>
/* one photograph: show it, on the phone too, instead of an empty carousel */
.gallery--single .g-main{display:block}
.gallery--single .g-main img{width:100%;height:100%;object-fit:cover}
</style>
</head>"""
assert h.count('</head>') == 1
h = h.replace('</head>', css, 1)

open(p, 'w', encoding='utf-8').write(h)
print('v8 gallery patched')
