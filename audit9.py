import json, subprocess, time, random, os, sys, urllib.request
import websocket

PORT = random.randint(9200, 9800)
ROOT = '/workspace/ghaith'
URL = 'http://127.0.0.1:%d' % PORT
BUILD = sys.argv[1] if len(sys.argv) > 1 else 'v9'

srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                       cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
ch = subprocess.Popen(['google-chrome-stable', '--headless=new', '--no-sandbox', '--disable-gpu',
                       '--hide-scrollbars', '--remote-debugging-port=%d' % (PORT + 1),
                       '--user-data-dir=/tmp/aud%d' % random.randint(1000, 9999), 'about:blank'],
                      stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


class CDP:
    def __init__(self, ws):
        self.ws = ws; self.n = 0; self.errors = []

    def pump(self, t=0.0):
        end = time.time() + t
        self.ws.settimeout(0.25)
        while time.time() < end:
            try:
                m = json.loads(self.ws.recv())
            except Exception:
                continue
            if m.get('method') == 'Runtime.exceptionThrown':
                d = m['params']['exceptionDetails']
                self.errors.append((d.get('text'), (d.get('exception') or {}).get('description', '')[:160]))
            elif m.get('method') == 'Runtime.consoleAPICalled' and m['params']['type'] in ('error', 'warning'):
                args = m['params'].get('args') or []
                self.errors.append(('console.' + m['params']['type'],
                                    ' '.join(str(a.get('value', ''))[:120] for a in args)))
        self.ws.settimeout(60)

    def send(self, m, **p):
        self.n += 1
        self.ws.send(json.dumps({'id': self.n, 'method': m, 'params': p}))
        while True:
            r = json.loads(self.ws.recv())
            if r.get('id') == self.n:
                return r.get('result', {})

    def ev(self, e):
        r = self.send('Runtime.evaluate', expression=e, returnByValue=True, userGesture=True)
        if r.get('exceptionDetails'):
            return {'JSERROR': str(r['exceptionDetails'].get('exception', {}).get('description'))[:200]}
        return r.get('result', {}).get('value')


ROUTES = ['#/', '#/collection', '#/collection/women', '#/collection/men', '#/collection/kids',
          '#/about', '#/sizes', '#/journal', '#/journal/the-name', '#/contact', '#/policies',
          '#/product/field-shirt', '#/product/denim-shirt', '#/product/wool-knit',
          '#/product/rib-knit', '#/product/straight-denim', '#/product/leather-jacket',
          '#/product/little-knit']

PAGE_CHECK = """(function(){
  var imgs=[].slice.call(document.images);
  var txt=document.body.innerText;
  var bad=[];
  ['placeholder','Placeholder','تحت التأكيد','مبدئي','undefined','null','NaN','[object'].forEach(function(w){
    if(txt.indexOf(w)>=0) bad.push(w); });
  var dead=[].slice.call(document.querySelectorAll('a')).filter(function(a){
    var h=a.getAttribute('href'); return !h || h==='#' || h==='javascript:void(0)'; }).length;
  var empty=[].slice.call(document.querySelectorAll('a[href^="#"]')).filter(function(a){
    var h=a.getAttribute('href'); return h!=='#' && h.length>2 && !document.querySelector('main').innerHTML; }).length;
  return {
    title: document.title,
    h1: (document.querySelector('main h1')||document.querySelector('h1')||{}).innerText,
    lang: document.documentElement.lang,
    dir: document.documentElement.dir,
    imgs: imgs.length,
    broken: imgs.filter(function(i){return !i.naturalWidth}).length,
    brokenSrc: imgs.filter(function(i){return !i.naturalWidth}).slice(0,4).map(function(i){return (i.currentSrc||i.src).split('/').slice(-2).join('/')}),
    overflow: document.documentElement.scrollWidth - window.innerWidth,
    badWords: bad,
    deadLinks: dead,
    height: document.body.scrollHeight
  };
})()"""

try:
    time.sleep(2.5)
    tabs = json.loads(urllib.request.urlopen('http://127.0.0.1:%d/json/list' % (PORT + 1)).read())
    c = CDP(websocket.create_connection([t for t in tabs if t['type'] == 'page'][0]['webSocketDebuggerUrl'], timeout=60))
    c.send('Page.enable'); c.send('Runtime.enable'); c.send('Network.enable')
    c.send('Emulation.setDeviceMetricsOverride', width=390, height=844, deviceScaleFactor=1,
           mobile=True, screenWidth=390, screenHeight=844)
    c.send('Page.navigate', url='%s/%s/' % (URL, BUILD))
    time.sleep(3)
    c.pump(1)

    for r in ROUTES:
        c.ev("location.hash='%s'" % r)
        time.sleep(1.1)
        c.ev("""(function(){var ims=document.querySelectorAll('img[data-src]');
             for(var i=0;i<ims.length;i++){var im=ims[i];
               if(im.dataset.srcset) im.srcset=im.dataset.srcset;
               if(im.dataset.src) im.src=im.dataset.src;
               im.removeAttribute('data-src'); im.removeAttribute('data-srcset');}})()""")
        time.sleep(0.8)
        c.pump(0.2)
        res = c.ev(PAGE_CHECK)
        print('%-30s %s' % (r, json.dumps(res, ensure_ascii=False)[:420]))

    print('--- console errors so far:', json.dumps(c.errors[:6], ensure_ascii=False)[:600])

    # language switch
    c.ev("location.hash='#/'")
    time.sleep(1)
    print('EN switch', c.ev("""(function(){
        var b=document.querySelector('.header .lang button[data-lang="en"]'); if(b) b.click();
        return {lang:document.documentElement.lang, dir:document.documentElement.dir,
                nav:[].slice.call(document.querySelectorAll('#nav a')).map(function(a){return a.innerText}).join('|'),
                hero:(document.querySelector('.hero__line')||{}).innerText};
    })()"""))
    for r in ['#/collection', '#/product/field-shirt', '#/contact', '#/policies', '#/sizes', '#/about', '#/journal']:
        c.ev("location.hash='%s'" % r); time.sleep(0.9)
        print('  EN %-22s %s' % (r, c.ev("(function(){return {h1:(document.querySelector('main h1')||{}).innerText, ar:/[\\u0600-\\u06FF]/.test(document.querySelector('main').innerText)}})()")))

    # english product data
    print('EN products', c.ev("""(function(){
        return P_ALL.filter(function(p){return ['linen-shirt','heavyweight-tee'].indexOf(p.slug)<0}).map(function(p){
          return [p.slug, p.name.en, p.name.ar, p.price, p.sizes.join(',')];
        });
    })()"""))

    # assets and weight
    print('resources', c.ev("""(function(){
        var e=performance.getEntriesByType('resource');
        var by={}; e.forEach(function(r){ var k=r.name.split('.').pop().split('?')[0]; by[k]=(by[k]||0)+ (r.transferSize||0); });
        return {count:e.length, byExt:by};
    })()"""))
finally:
    try: ch.terminate()
    except Exception: pass
    try: srv.terminate()
    except Exception: pass
