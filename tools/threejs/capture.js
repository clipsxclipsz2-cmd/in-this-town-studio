// Serves this folder, opens render.html in headless Edge, and saves every frame of a segment as PNG.
//   node capture.js <seg> <outdir> [look]
const http = require('http'), fs = require('fs'), path = require('path');
const { chromium } = require('playwright-core');
const [seg, outdir, look = 'winter_night'] = process.argv.slice(2);
const ROOT = __dirname;
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.glb': 'model/gltf-binary' };
const server = http.createServer((req, res) => {
  const p = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
  if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': TYPES[path.extname(p)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
});
(async () => {
  await new Promise(r => server.listen(0, '127.0.0.1', r));
  const port = server.address().port;
  const browser = await chromium.launch({ channel: 'msedge', headless: true, args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  page.on('console', m => { if (m.type() === 'error') console.error('page:', m.text()); });
  page.on('pageerror', e => console.error('pageerror:', e.message));
  const t0 = Date.now();
  await page.goto(`http://127.0.0.1:${port}/render.html?seg=${seg}&look=${look}`);
  await page.waitForFunction('window.READY === true', null, { timeout: 120000 });
  const n = await page.evaluate('window.FRAMES');
  fs.mkdirSync(outdir, { recursive: true });
  const t1 = Date.now();
  for (let i = 0; i < n; i++) {
    await page.evaluate(i => window.renderFrame(i), i);
    const b64 = await page.evaluate(() => document.querySelector('canvas').toDataURL('image/png').split(',')[1]);
    fs.writeFileSync(path.join(outdir, String(i + 1).padStart(4, '0') + '.png'), Buffer.from(b64, 'base64'));
  }
  console.log(`seg ${seg}: ${n} frames, load ${(t1 - t0) / 1000}s, render ${(Date.now() - t1) / 1000}s`);
  await browser.close(); server.close();
})().catch(e => { console.error(e); process.exit(1); });
