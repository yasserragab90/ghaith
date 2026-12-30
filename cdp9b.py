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


def ready(c):
    t0 = time.time()
    while time.time() - t0 < 20:
        if c.ev("document.readyState") == 'complete':
            break
        time.sleep(0.15)
    time.sleep(1.0)


def viewshot(c, path, w, h, mobile=False, dsf=2):
    c.send('Emulation.setDeviceMetricsOverride', width=w, height=h, deviceScaleFactor=dsf,
           mobile=mobile, screenWidth=w, screenHeight=h)
    time.sleep(0.4)
    r = c.send('Page.captureScreenshot', format='png')
    open(path, 'wb').write(base64.b64decode(r['data']))
    print('shot', os.path.basename(path))


srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                       cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
ch = subprocess.Popen(['google-chrome-stable', '--headless=new', '--no-sandbox', '--disable-gpu',
                       '--hide-scrollbars', '--remote-debugging-port=%d' % (PORT + 1),
                       '--user-data-dir=/tmp/cdp9bprof', 'about:blank'],
                      stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    time.sleep(2.5)
    tabs = json.loads(urllib.request.urlopen('http://127.0.0.1:%d/json/list' % (PORT + 1)).read())
    page = [t for t in tabs if t['type'] == 'page'][0]
    c = CDP(page['webSocketDebuggerUrl'])
    c.send('Page.enable'); c.send('Runtime.enable')
    c.send('Emulation.setDeviceMetricsOverride', width=390, height=844, deviceScaleFactor=2,
           mobile=True, screenWidth=390, screenHeight=844)

    def stage():
        c.send('Page.navigate', url=URLBASE + '/v9/#/product/field-shirt')
        ready(c)
        c.ev("""(function(){ sessionStorage.setItem('ghaith.enquiry','[{"slug":"field-shirt","size":"L","qty":1}]');
                  sessionStorage.setItem('ghaith.details','{"name":"Test","phone":"01000000000"}'); })()""")
        c.send('Page.reload')
        ready(c)

    # ---- blocked popup
    stage()
    print('BLOCKED', c.ev("""(function(){
        window.open = function(){ return null; };
        document.getElementById('cartBtn').click();
        var s=document.getElementById('d-send'); if(!s) return {err:'no send button'};
        s.click();
        var f=document.getElementById('d-fail');
        return {failShown:f&&f.dataset.open, failText:f&&f.textContent.slice(0,90),
                hasLink:!!(f&&f.querySelector('a')),
                items:JSON.parse(sessionStorage.getItem('ghaith.enquiry')||'[]').length,
                drawerOpen:document.getElementById('drawer').dataset.open,
                total:(document.querySelector('.sum-row.total span:last-child')||{}).textContent};
    })()"""))
    time.sleep(0.5)
    viewshot(c, OUT + '/v9-fail-390.png', 390, 844, mobile=True)

    # ---- success path
    print('SUCCESS', c.ev("""(function(){
        var got=[];
        window.open = function(u){ got.push(u); return {closed:false,opener:null,location:{replace:function(x){got.push('nav:'+x)}}}; };
        document.getElementById('d-send').click();
        return {url:(got[0]||'').slice(0,40), navTo:got[1]?'yes':'no',
                items:JSON.parse(sessionStorage.getItem('ghaith.enquiry')||'[]').length,
                drawerOpen:document.getElementById('drawer').dataset.open,
                count:(document.getElementById('cartCount')||{}).textContent};
    })()"""))
    time.sleep(0.4)
    print('WA TEXT', c.ev("""(function(){
        var m=decodeURIComponent((window.__last||'')); return m.slice(0,200);
    })()"""))
finally:
    try: ch.terminate()
    except Exception: pass
    try: srv.terminate()
    except Exception: pass
