import json, subprocess, time, base64, random, os, sys, urllib.request
import websocket

PORT = random.randint(9200, 9800)
ROOT = '/workspace/ghaith'
OUT = ROOT + '/shots'
URLBASE = 'http://127.0.0.1:%d' % PORT


class CDP:
    def __init__(self, ws_url):
        self.ws = websocket.create_connection(ws_url, timeout=60)
        self.n = 0

    def send(self, method, **params):
        self.n += 1
        self.ws.send(json.dumps({'id': self.n, 'method': method, 'params': params}))
        while True:
            m = json.loads(self.ws.recv())
            if m.get('id') == self.n:
                if 'error' in m:
                    raise RuntimeError(method + ': ' + json.dumps(m['error']))
                return m.get('result', {})

    def ev(self, expr, awaitp=False):
        r = self.send('Runtime.evaluate', expression=expr, returnByValue=True,
                      awaitPromise=awaitp, userGesture=True)
        if r.get('exceptionDetails'):
            return {'error': str(r['exceptionDetails'].get('exception', {}).get('description'))[:400]}
        return r.get('result', {}).get('value')


def wait_ready(c, ms=25000):
    t0 = time.time()
    while time.time() - t0 < ms / 1000.0:
        st = c.ev("document.readyState")
        if st == 'complete':
            break
        time.sleep(0.15)
    # load everything the page would load as you scroll, then wait for it
    c.ev("""(function(){
        var ims=document.querySelectorAll('img[data-src]');
        for(var i=0;i<ims.length;i++){ var im=ims[i];
          if(im.dataset.srcset) im.srcset=im.dataset.srcset;
          if(im.dataset.src) im.src=im.dataset.src;
          im.removeAttribute('data-src'); im.removeAttribute('data-srcset'); }
        return ims.length;
    })()""")
    # walk the page so every image is decoded before the capture
    c.ev("""new Promise(function(res){
        var y=0, H=document.documentElement.scrollHeight, step=Math.max(300, window.innerHeight*0.8);
        (function down(){ y+=step; if(y>=H){ res(true); return; }
          window.scrollTo(0,y); setTimeout(down, 60); })();
    })""", awaitp=True)
    time.sleep(0.8)
    c.ev("window.scrollTo(0,0)")
    time.sleep(0.6)
    # let fonts, images and the lazy pass settle
    c.ev("""new Promise(function(res){
        var t=setTimeout(res,4000);
        var ims=[].slice.call(document.images), n=0;
        ims.forEach(function(i){ if(i.complete) n++; else i.addEventListener('load',function(){n++}); });
        (function chk(){ if(n>=ims.length||document.images.length===0) res(true); else setTimeout(chk,100); })();
    })""", awaitp=True)
    time.sleep(0.6)


def fullshot(c, path, w, h, mobile=False, dsf=1):
    c.send('Emulation.setDeviceMetricsOverride', width=w, height=h, deviceScaleFactor=dsf,
           mobile=mobile, screenWidth=w, screenHeight=h)
    time.sleep(0.4)
    c.ev("window.scrollTo(0,0)")
    time.sleep(0.3)
    m = c.send('Page.getLayoutMetrics')
    cs = m.get('cssContentSize') or m.get('contentSize')
    bad = c.ev("(function(){var n=0;document.querySelectorAll('img').forEach(function(i){if(!i.complete||!i.naturalWidth)n++});return n;})()")
    print('   images not ready:', bad)
    clip = {'x': 0, 'y': 0, 'width': cs['width'], 'height': cs['height'], 'scale': 1}
    r = c.send('Page.captureScreenshot', format='png', captureBeyondViewport=True, clip=clip)
    open(path, 'wb').write(base64.b64decode(r['data']))
    print('shot', os.path.basename(path), w, 'x', round(cs['height']), os.path.getsize(path) // 1024, 'KB')


def viewshot(c, path, w, h, mobile=False):
    c.send('Emulation.setDeviceMetricsOverride', width=w, height=h, deviceScaleFactor=1,
           mobile=mobile, screenWidth=w, screenHeight=h)
    time.sleep(0.5)
    c.ev("window.scrollTo(0,0)")
    time.sleep(0.3)
    r = c.send('Page.captureScreenshot', format='png')
    open(path, 'wb').write(base64.b64decode(r['data']))
    print('shot', os.path.basename(path), w, 'x', h)


srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                       cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
ch = subprocess.Popen(['google-chrome-stable', '--headless=new', '--no-sandbox', '--disable-gpu',
                       '--hide-scrollbars', '--remote-debugging-port=%d' % (PORT + 1),
                       '--user-data-dir=/tmp/cdp9prof', 'about:blank'],
                      stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    time.sleep(2.5)
    tabs = json.loads(urllib.request.urlopen('http://127.0.0.1:%d/json/list' % (PORT + 1)).read())
    page = [t for t in tabs if t['type'] == 'page'][0]
    c = CDP(page['webSocketDebuggerUrl'])
    c.send('Page.enable')
    c.send('Runtime.enable')

    # ---- home, 1440
    c.send('Emulation.setDeviceMetricsOverride', width=1440, height=900, deviceScaleFactor=1,
           mobile=False, screenWidth=1440, screenHeight=900)
    c.send('Page.navigate', url=URLBASE + '/v9/#/')
    wait_ready(c)
    fullshot(c, OUT + '/v9-home-1440.png', 1440, 900)
    viewshot(c, OUT + '/v9-top-1440.png', 1440, 900)

    # ---- home, 390
    c.send('Page.navigate', url=URLBASE + '/v9/#/')
    wait_ready(c)
    fullshot(c, OUT + '/v9-home-390.png', 390, 844, mobile=True, dsf=1)
    viewshot(c, OUT + '/v9-top-390.png', 390, 844, mobile=True)

    # ---- product page, 1440 and 390
    c.send('Page.navigate', url=URLBASE + '/v9/#/product/field-shirt')
    wait_ready(c)
    fullshot(c, OUT + '/v9-pdp-1440.png', 1440, 900)
    c.send('Page.navigate', url=URLBASE + '/v9/#/product/field-shirt')
    wait_ready(c)
    fullshot(c, OUT + '/v9-pdp-390.png', 390, 844, mobile=True, dsf=1)

    # ---- drawer open at 390
    c.send('Emulation.setDeviceMetricsOverride', width=390, height=844, deviceScaleFactor=2,
           mobile=True, screenWidth=390, screenHeight=844)
    c.send('Page.navigate', url=URLBASE + '/v9/#/product/field-shirt')
    wait_ready(c)
    print('pick+add', c.ev("""(function(){
        var s=document.querySelectorAll('#sizes .size')[1]; if(s) s.click();
        var a=document.getElementById('addBtn'); if(a) a.click();
        return {count:(document.getElementById('cartCount')||{}).textContent,
                open:(document.getElementById('drawer')||{dataset:{}}).dataset.open};
    })()"""))
    time.sleep(0.8)
    viewshot(c, OUT + '/v9-drawer-390.png', 390, 844, mobile=True)

    # ---- functional checks
    print('qty', c.ev("""(function(){
        var b=document.querySelector('.ci-qty button[data-q="0:1"]'); if(b) b.click();
        var s=document.querySelector('.ci-qty span');
        var p=document.querySelector('.ci-price');
        return {qty:s&&s.textContent, line:p&&p.textContent, total:(document.querySelector('.sum-row.total span:last-child')||{}).textContent};
    })()"""))
    print('remove', c.ev("""(function(){
        var b=document.querySelector('[data-rm="0"]'); if(b) b.click();
        return {empty:!!document.querySelector('.empty-cart'), count:(document.getElementById('cartCount')||{}).textContent};
    })()"""))

    # blocked popup path
    print('blocked', c.ev("""(function(){
        sessionStorage.setItem('ghaith.enquiry','[{"slug":"field-shirt","size":"L","qty":1}]');
        sessionStorage.setItem('ghaith.details','{"name":"Test","phone":"01000000000"}');
        location.hash='#/product/field-shirt';
        return 'staged';
    })()"""))
    time.sleep(1.2)
    print('blocked2', c.ev("""(function(){
        window.__realOpen = window.open;
        window.open = function(){ return null; };
        document.getElementById('cartBtn').click();
        var n=document.getElementById('d-name'), p=document.getElementById('d-phone');
        if(n){ n.value='Test'; n.dispatchEvent(new Event('input')); }
        if(p){ p.value='01000000000'; p.dispatchEvent(new Event('input')); }
        var s=document.getElementById('d-send'); if(s) s.click();
        var f=document.getElementById('d-fail');
        return {failShown:f&&f.dataset.open, failText:f&&f.textContent.slice(0,80),
                items:(JSON.parse(sessionStorage.getItem('ghaith.enquiry')||'[]')).length,
                drawerOpen:document.getElementById('drawer').dataset.open};
    })()"""))
    time.sleep(0.6)
    viewshot(c, OUT + '/v9-fail-390.png', 390, 844, mobile=True)

    # success path
    print('success', c.ev("""(function(){
        var calls=[];
        window.open = function(u){ var o={closed:false,opener:null,location:{replace:function(x){calls.push(x)}}}; window.__w=o; return o; };
        var s=document.getElementById('d-send'); if(s) s.click();
        return {opened:!!window.__w, url:(calls[0]||'').slice(0,60),
                items:(JSON.parse(sessionStorage.getItem('ghaith.enquiry')||'[]')).length,
                drawerOpen:document.getElementById('drawer').dataset.open};
    })()"""))
finally:
    try:
        ch.terminate()
    except Exception:
        pass
    try:
        srv.terminate()
    except Exception:
        pass
