const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const { pathToFileURL } = require('url');
const { chromium } = require('C:/Users/luyua/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const root = path.resolve(__dirname, '..');
const action = path.join(root, 'animations/hero-01/front3q/attack');
const out = path.join(root, 'qa/hero01-browser');
fs.mkdirSync(out, { recursive: true });
const hash = file => crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
const rel = file => path.relative(root, file).split(path.sep).join('/');
function writeJson(file, data) { fs.writeFileSync(file, JSON.stringify(data, null, 2)); }
async function capture(page, name, source) {
  const target = path.join(out, name + '.png');
  await page.screenshot({path:target});
  writeJson(target + '.processing.json', {file:rel(target),sha256:hash(target),operation:'actual_headless_browser_art_preview_capture',
    derivedFrom:[{path:rel(source),sha256:hash(source)}],newModelGeneration:false,formalAsset:false});
  return {file:rel(target),sha256:hash(target)};
}
(async()=>{
  const browser = await chromium.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless:true});
  try {
    const page = await browser.newPage({viewport:{width:760,height:800},deviceScaleFactor:1});
    const errors=[]; page.on('pageerror', error=>errors.push(error.message));
    const player = path.join(action,'previews/player.html');
    await page.goto(pathToFileURL(player).href);
    await page.evaluate(()=>window.ready);
    await page.evaluate(()=>window.preview.play());
    await page.waitForFunction(()=>!window.preview.state.playing,{timeout:5000});
    const state=await page.evaluate(()=>window.preview.state);
    const visited=[...new Set(state.samples.map(s=>s.frame))];
    const checks={allSixFramesObserved:visited.join(',')==='0,1,2,3,4,5',
      nonLoopStoppedOnLastFrame:state.frame===5&&!state.playing,
      durationWithinOneBrowserFrame:state.finishTime>=650&&state.finishTime<700,
      impactWithinOneBrowserFrame:state.events.length===1&&state.events[0].elapsedMs>=290&&state.events[0].elapsedMs<340,
      noScriptErrors:errors.length===0};
    const screenshots=[];
    for(const i of [0,3,5]) {
      await page.evaluate(i=>window.preview.show(i),i);
      await page.locator('#frame').evaluate(im=>im.decode());
      screenshots.push(await capture(page,'png-player-frame-'+i,path.join(action,'frames','frame-'+String(i).padStart(2,'0')+'.png')));
    }
    const gif=path.join(action,'previews/attack-light-512.gif');
    await page.goto(pathToFileURL(gif).href);
    await page.waitForSelector('img');
    await page.locator('img').evaluate(im=>im.decode());
    for(let i=0;i<3;i++){
      await page.waitForTimeout(i===0?30:(i===1?150:210));
      screenshots.push(await capture(page,'actual-gif-playback-'+i,gif));
    }
    checks.actualGifDisplayedDifferentPoses=new Set(screenshots.slice(-3).map(s=>s.sha256)).size>1;
    const report={status:Object.values(checks).every(Boolean)?'passed_browser_timing_and_preview_render_checks':'needs_review',
      checks,observedFrames:visited,measuredFinishMs:state.finishTime,impactEvents:state.events,errors,screenshots,
      scope:'Actual browser playback of the PNG keyframes and actual GIF image; not Unity runtime validation',
      recordedAt:new Date().toISOString()};
    writeJson(path.join(root,'qa/hero01-attack-browser-playback.json'),report);
    console.log(JSON.stringify(report,null,2));
    if(report.status!=='passed_browser_timing_and_preview_render_checks') process.exitCode=1;
  } finally { await browser.close(); }
})().catch(error=>{console.error(error);process.exitCode=1;});
