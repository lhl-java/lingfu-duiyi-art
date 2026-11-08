const fs = require('node:fs/promises');
const path = require('node:path');
const { createHash } = require('node:crypto');
const { pathToFileURL } = require('node:url');
const { chromium } = require('C:/Users/luyua/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');

const root = path.resolve(__dirname, '..');
const hurt = process.argv[2] === 'hurt';
const preview = hurt ? 'delivery/animations/hero-01/front3q/hurt/previews/index.html' : 'previews/fx/index.html';
const report = hurt ? 'qa/resumed-art/hero01-hurt-browser-playback.json' : 'qa/resumed-art/fx-browser-playback.json';
const hash = bytes => createHash('sha256').update(bytes).digest('hex');

async function main() {
  const browser = await chromium.launch({
    executablePath: 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
    headless: true
  });
  try {
    const page = await browser.newPage({ viewport: { width: 960, height: 950 } });
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    await page.goto(pathToFileURL(path.join(root, preview)).href);
    const sprites = page.locator('main img');
    await sprites.evaluateAll(images => Promise.all(images.map(image => image.decode())));
    const observations = [];
    for (const sprite of await sprites.all()) {
      const source = await sprite.getAttribute('src');
      const samples = new Set();
      for (let sample = 0; sample < 8; sample++) {
        await page.waitForTimeout(43);
        samples.add(hash(await sprite.screenshot({ animations: 'allow' })));
      }
      const file = path.posix.join(path.posix.dirname(preview), source);
      observations.push({
        file,
        gifSha256: hash(await fs.readFile(path.join(root, file))),
        distinctRenderedSamples: samples.size
      });
    }
    const pass = observations.length === (hurt ? 2 : 4) && observations.every(item => item.distinctRenderedSamples >= 3) && !errors.length;
    const capture = hurt ? 'qa/resumed-art/hero01-hurt-browser-preview.png' : 'qa/resumed-art/fx-browser-preview.png';
    await page.screenshot({ path: path.join(root, capture) });
    await fs.writeFile(path.join(root, report), JSON.stringify({
      checkedAt: new Date().toISOString(), preview, capture,
      status: pass ? 'passed_actual_browser_gif_playback' : 'needs_review',
      observations, errors, unityValidation: 'not_started'
    }, null, 2));
    console.log(JSON.stringify({ pass, observations, errors }));
    if (!pass) process.exitCode = 1;
  } finally {
    await browser.close();
  }
}

main().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
