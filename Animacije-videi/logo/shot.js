const { chromium } = require('playwright'); const http = require('http'), fs = require('fs'), path = require('path');
const root = process.argv[2];
const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); } else { r.end(d); } }); }).listen(8765);
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 2048, height: 2048 } });
  for (const [q, o] of [["", "geo_balkan_logo.png"], ["?bg=0", "geo_balkan_logo_providno.png"]]) {
    await p.goto('http://localhost:8765/logo.html' + q); await p.waitForFunction(() => document.title === 'ok', null, { timeout: 60000 });
    await p.locator('#c').screenshot({ path: path.join(root, o), omitBackground: true }); }
  await b.close(); srv.close(); })();
