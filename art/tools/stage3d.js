// Photographs each 3D world's stage, word hidden, at the two sizes design_check.py measures:
// art/previews/stage3d/<world>-1280x800.webp and <world>-phone.webp. A 3D world has no backplate file;
// these pictures are what the word stands in front of, so condition 1 (DESIGN.md) is checked against them.
//
//   node art/tools/stage3d.js [world ...]        (Node 22+ and Google Chrome; run it after changing a 3D world)
//
// It serves the repository itself on a free local port and drives a headless Chrome. Each world is shown
// for a few seconds first, so its models are on, and is photographed at the same moment of its film every time:
// the page's clock is set so the world starts at 20 s and the shot is taken at 24 s.
const http = require('http'), fs = require('fs'), path = require('path'), { spawn } = require('child_process');
const ROOT = path.resolve(__dirname, '..', '..'), OUT = path.join(ROOT, 'art', 'previews', 'stage3d');
const CHROME = process.env.CHROME || ['C:/Program Files/Google/Chrome/Application/chrome.exe', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/usr/bin/google-chrome'].find((p) => fs.existsSync(p));
const WORLDS = process.argv.slice(2).length ? process.argv.slice(2) : ['space3d', 'neon3d', 'blocks3d', 'robots3d', 'dragon3d', 'dino3d', 'reef3d', 'snow3d', 'moon3d', 'unicorn3d', 'garden3d'];
const SIZES = { '1280x800': [1280, 800, false], phone: [390, 844, true] }; /* stages of 833x704 and 686x1076 at the shot's scale */
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.webp': 'image/webp', '.glb': 'model/gltf-binary', '.png': 'image/png', '.json': 'application/json' };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const server = http.createServer((q, s) => {
  const p = path.join(ROOT, decodeURIComponent(q.url.split('?')[0]));
  if (!p.startsWith(ROOT)) { s.writeHead(403); return s.end(); }
  fs.readFile(p, (e, d) => { if (e) { s.writeHead(404); return s.end(); } s.writeHead(200, { 'Content-Type': TYPES[path.extname(p)] || 'application/octet-stream' }); s.end(d); });
});

async function shoot(port, size, worlds, dbg) {
  const [w, h, mobile] = SIZES[size], prof = fs.mkdtempSync(path.join(require('os').tmpdir(), 'stage3d-'));
  const ch = spawn(CHROME, ['--headless=new', '--remote-debugging-port=' + dbg, '--user-data-dir=' + prof, '--no-first-run', 'about:blank'], { stdio: 'ignore' });
  try {
    let t; for (let k = 0; k < 75 && !t; k++) { await sleep(200); try { t = (await (await fetch(`http://127.0.0.1:${dbg}/json`)).json()).find((x) => x.type === 'page'); } catch (e) { /* not up yet */ } }
    const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise((r) => (ws.onopen = r));
    let id = 0; const pend = {}; ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id && pend[d.id]) { pend[d.id](d); delete pend[d.id]; } };
    const send = (method, params = {}) => new Promise((r) => { const i = ++id; pend[i] = r; ws.send(JSON.stringify({ id: i, method, params })); });
    const ev = async (js) => (await send('Runtime.evaluate', { expression: `(async () => { ${js} })()`, awaitPromise: true, returnByValue: true })).result.result.value;
    await send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: mobile ? 2 : 1, mobile });
    await send('Page.enable'); await send('Page.navigate', { url: `http://127.0.0.1:${port}/index.html` }); await sleep(3000);
    for (const world of worlds) {
      const b = await ev(`const real = Performance.prototype.now.bind(performance), r0 = real(); performance.now = () => 20000 + real() - r0;
        FW.setScene('${world}'); await new Promise((r) => setTimeout(r, 6000)); document.querySelector('#host').style.visibility = 'hidden'; performance.now = () => 24000;
        await new Promise((r) => setTimeout(r, 400)); window.__real = real; const b = document.querySelector('#stage').getBoundingClientRect(); return [b.x, b.y, b.width, b.height];`);
      const p = await send('Page.captureScreenshot', { format: 'webp', quality: 90, clip: { x: b[0], y: b[1], width: b[2], height: b[3], scale: 1 } });
      await ev(`document.querySelector('#host').style.visibility = ''; performance.now = window.__real;`);
      fs.writeFileSync(path.join(OUT, `${world}-${size}.webp`), Buffer.from(p.result.data, 'base64'));
      console.log(`${world}-${size}.webp`);
    }
    ws.close();
  } finally { ch.kill(); await sleep(300); try { fs.rmSync(prof, { recursive: true, force: true, maxRetries: 5, retryDelay: 300 }); } catch (e) { /* the browser may hold it a moment longer */ } }
}

fs.mkdirSync(OUT, { recursive: true });
server.listen(0, '127.0.0.1', async () => {
  /* four browsers at once: each size, the worlds in two halves */
  const half = Math.ceil(WORLDS.length / 2), jobs = [];
  Object.keys(SIZES).forEach((s, i) => [WORLDS.slice(0, half), WORLDS.slice(half)].forEach((ws, j) => ws.length && jobs.push(shoot(server.address().port, s, ws, 9300 + i * 2 + j))));
  try { await Promise.all(jobs); } finally { server.close(); }
});
