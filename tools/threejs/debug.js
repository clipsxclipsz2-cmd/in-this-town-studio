const http = require('http'), fs = require('fs'), path = require('path');
const { chromium } = require('playwright-core');
const ROOT = __dirname;
const server = http.createServer((req, res) => {
  const p = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
  if (!fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': p.endsWith('.html') ? 'text/html' : p.endsWith('.js') ? 'text/javascript' : 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
});
(async () => {
  await new Promise(r => server.listen(0, '127.0.0.1', r));
  const browser = await chromium.launch({ channel: 'msedge', headless: true });
  const page = await browser.newPage();
  page.on('console', m => console.log(m.text()));
  page.on('requestfailed', r => console.log('FAIL', r.url()));
  page.on('response', r => { if (r.status() >= 400) console.log('404', r.url()); });
  await page.goto(`http://127.0.0.1:${server.address().port}/debug.html`);
  await page.waitForFunction('window.DONE === true', null, { timeout: 120000 });
  await browser.close(); server.close();
})();
