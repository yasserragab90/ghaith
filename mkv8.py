import shutil, os
from PIL import Image
if os.path.isdir('v8'): shutil.rmtree('v8')
shutil.copytree('v6','v8',dirs_exist_ok=True)
for src,dst in (('shots/tile-maroon-mark.png','set-maroon'),('shots/tile-black-mark.png','set-black'),
                ('v8img-grey.jpg','set-grey'),('v8img-rack.jpg','set-rack')):
    Image.open(src).convert('RGB').save('v8/img/%s-900.jpg'%dst,quality=88,subsampling=0)
h=open('v8/index.html',encoding='utf-8').read()
art=('const ART = {"set-grey":{"flat":"img/set-grey-900.jpg","alt":"img/set-grey-900.jpg"},'
     '"set-black":{"flat":"img/set-black-900.jpg","alt":"img/set-black-900.jpg"},'
     '"set-maroon":{"flat":"img/set-maroon-900.jpg","alt":"img/set-maroon-900.jpg"},'
     '"set-rack":{"flat":"img/set-rack-900.jpg","alt":"img/set-rack-900.jpg"},')
h=h.replace('const ART = {',art,1)
prods="""const P_ALL = [
  { slug:'set-grey', cat:'men', badge:'new', price:1000, hex:'#B9B9B6',
    name:{en:'Grey Tracksuit', ar:'طقم رياضي رمادي'}, colour:{en:'Grey', ar:'رمادي'},
    sizes:[], imgs:[], short:{en:'', ar:''}, fabric:{en:'', ar:''},
    care:{en:[], ar:[]}, fit:{en:'', ar:''} },
  { slug:'set-black', cat:'men', badge:'new', price:1000, hex:'#33322F',
    name:{en:'Black Tracksuit', ar:'طقم رياضي أسود'}, colour:{en:'Black', ar:'أسود'},
    sizes:[], imgs:[], short:{en:'', ar:''}, fabric:{en:'', ar:''},
    care:{en:[], ar:[]}, fit:{en:'', ar:''} },
  { slug:'set-maroon', cat:'men', badge:'new', price:1000, hex:'#5A2A2E',
    name:{en:'Maroon Tracksuit', ar:'طقم رياضي عنابي'}, colour:{en:'Maroon', ar:'عنابي'},
    sizes:[], imgs:[], short:{en:'', ar:''}, fabric:{en:'', ar:''},
    care:{en:[], ar:[]}, fit:{en:'', ar:''} },
  { slug:'set-rack', cat:'men', badge:'new', price:1000, hex:'#2F3A4A',
    name:{en:'Hooded Sets', ar:'أطقم هودي'}, colour:{en:'Eight colourways', ar:'ثمانية ألوان'},
    sizes:[], imgs:[], short:{en:'', ar:''}, fabric:{en:'', ar:''},
    care:{en:[], ar:[]}, fit:{en:'', ar:''} },
"""
h=h.replace('const P_ALL = [\n',prods,1)
# no size row where there is no sizing, and no empty description paragraph
old_size = """      '<div class="pd-group"><div class="pd-lbl"><span>' + esc(nl.sizeLabel) + '</span>' +
      '<a href="#/sizes">' + esc(nl.sizeGuide) + '</a></div>' +
      '<div class="sizes" id="sizes">' + p.sizes.map(s =>"""
new_size = """      (p.sizes && p.sizes.length ? '<div class="pd-group"><div class="pd-lbl"><span>' + esc(nl.sizeLabel) + '</span>' +
      '<a href="#/sizes">' + esc(nl.sizeGuide) + '</a></div>' +
      '<div class="sizes" id="sizes">' + p.sizes.map(s =>"""
assert h.count(old_size)==1
h=h.replace(old_size,new_size,1)
old_end = """'<button class="size" data-size="' + s + '" aria-pressed="false">' + s + '</button>').join('') + '</div></div>' +"""
new_end = """'<button class="size" data-size="' + s + '" aria-pressed="false">' + s + '</button>').join('') + '</div></div>' : '') +"""
assert h.count(old_end)==1
h=h.replace(old_end,new_end,1)
old_desc = """'<p class="pd-desc">' + esc(L(p.short)) + '</p>' +"""
new_desc = """(L(p.short) ? '<p class="pd-desc">' + esc(L(p.short)) + '</p>' : '') +"""
assert h.count(old_desc)==1
h=h.replace(old_desc,new_desc,1)
open('v8/index.html','w',encoding='utf-8').write(h)
print('v8 built', len(h), 'noindex', 'noindex' in h)
