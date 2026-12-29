#!/usr/bin/env python3
"""Measure what the page actually pulls.

Serves the built pages over http on 127.0.0.1, loads one in headless Chrome at a
given viewport and device pixel ratio, and reads back every resource the browser
fetched with its encoded size. Two runs per page:

  first   no scrolling: exactly what the first screen costs
  full    scroll to the bottom in steps, so every lazy image is requested

The HTML transfer is reported at its gzip size, because that is what the host
sends; images and woff2 are already compressed and go as-is.
"""
import http.server, socketserver, threading, subprocess, json, sys, os, re, gzip

ROOT = '/workspace/ghaith'
SNIP = """<script>
(function(){
  var q = location.search, scroll = q.indexOf('scroll') >= 0;
  function dump(){
    var nav = performance.getEntriesByType('navigation')[0];
    var out = {dpr: devicePixelRatio, w: innerWidth, h: innerHeight,
      nav: nav ? nav.encodedBodySize : null,
      res: performance.getEntriesByType('resource').map(function(e){
        return [e.name.split('/').slice(-1)[0], e.encodedBodySize, e.initiatorType]; }),
      rects: []};
    document.querySelectorAll('.hero__media img,.card__media,.g-main').forEach(function(el){
      var b = el.getBoundingClientRect();
      out.rects.push([el.className || el.tagName, Math.round(b.width), Math.round(b.height)]); });
    var p = document.createElement('pre'); p.id = 'perfout';
    p.textContent = JSON.stringify(out); document.body.appendChild(p);
  }
  window.addEventListener('load', function(){
    if (!scroll) { setTimeout(dump, 1500); return; }
    var i = 0, iv = setInterval(function(){ window.scrollBy(0, 700);
      if (++i > 30) { clearInterval(iv); setTimeout(dump, 2500); } }, 120);
  });
})();
</script>"""


class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)

    def log_message(self, *a):
        pass

    def do_GET(self):
        path = self.translate_path(self.path)
        if path.endswith('.html') and os.path.isfile(path):
            body = open(path, encoding='utf-8').read().replace('</body>', SNIP + '</body>')
            data = body.encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        super().do_GET()


def run(page, css_w, css_h, dpr, scroll):
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), H)
    srv.daemon_threads = True
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        url = 'http://127.0.0.1:%d/%s' % (port, page) + ('?scroll' if scroll else '')
        cmd = ['google-chrome-stable', '--headless=new', '--no-sandbox', '--disable-gpu',
               '--hide-scrollbars', '--user-data-dir=/tmp/cr-%d' % os.getpid(),
               '--force-device-scale-factor=%s' % dpr,
               '--virtual-time-budget=30000',
               '--window-size=%d,%d' % (int(css_w), int(css_h)),
               '--dump-dom', url]
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=120).stdout
        m = re.search(r'<pre id="perfout">(.*?)</pre>', out, re.S)
        if not m:
            return None
        return json.loads(m.group(1).replace('&quot;', '"').replace('&amp;', '&'))
    finally:
        srv.shutdown()


def report(label, d, gz_html):
    if d is None:
        print('%s: NO DATA' % label)
        return
    res = d['res']
    imgs = [r for r in res if re.search(r'\.(jpg|webp|png)$', r[0])]
    fonts = [r for r in res if r[0].endswith('.woff2')]
    other = [r for r in res if r not in imgs and r not in fonts]
    img_b = sum(r[1] for r in imgs)
    font_b = sum(r[1] for r in fonts)
    oth_b = sum(r[1] for r in other)
    total = gz_html + img_b + font_b + oth_b
    print('%s  dpr=%s viewport=%sx%s' % (label, d['dpr'], d['w'], d['h']))
    print('   html(gzip) %6.1f KB   images %6.1f KB (%d)   fonts %6.1f KB (%d)   other %5.1f KB'
          % (gz_html / 1024, img_b / 1024, len(imgs), font_b / 1024, len(fonts), oth_b / 1024))
    print('   TOTAL %6.1f KB' % (total / 1024))
    print('   images: ' + ', '.join('%s %.0fK' % (r[0], r[1] / 1024) for r in sorted(imgs, key=lambda r: -r[1])))
    if d['rects']:
        print('   boxes: ' + ', '.join('%s %dx%d' % (r[0][:14], r[1], r[2]) for r in d['rects'][:4]))


if __name__ == '__main__':
    page = sys.argv[1]
    gz = len(gzip.compress(open(os.path.join(ROOT, page.split('#')[0]), 'rb').read(), 9))
    for label, w, h, dpr, scroll in (
            ('1440 first', 1440, 900, 1, False),
            ('1440 full ', 1440, 900, 1, True),
            ('390/2.6 first', 390, 844, 2.6, False),
            ('390/2.6 full ', 390, 844, 2.6, True)):
        report('%s %s' % (page.split('/')[0], label), run(page, w, h, dpr, scroll), gz)
