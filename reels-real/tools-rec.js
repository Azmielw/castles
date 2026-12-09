// يسجّل شاشة جوال للمواقع الحقيقية: node tools-rec.js <name>
const { chromium, devices } = require('playwright');
const fs = require('fs'), path = require('path');
const P = process.env.HTTPS_PROXY || process.env.https_proxy;
const W = 390, H = 844;
const sleep = ms => new Promise(r => setTimeout(r, ms));
async function scroll(p, px, ms) { const steps = Math.round(ms / 40); for (let i = 0; i < steps; i++) { await p.mouse.wheel(0, px / steps); await sleep(40); } }
const JOBS = {
  nabda: async p => {
    await p.goto('https://nabda.nawahcore.org/demo2', { waitUntil: 'networkidle' }); await sleep(1500);
    await p.locator('#dd').click(); await p.keyboard.type('14', { delay: 260 }); await p.locator('#mm').click(); await p.keyboard.type('2', { delay: 260 });
    await sleep(500); await p.locator('#unlock').click(); await sleep(20000);
    for (let i = 0; i < 12; i++) { await scroll(p, 520, 1300); await sleep(1700); }
  },
  nabdasite: async p => { await p.goto('https://nabda.nawahcore.org/', { waitUntil: 'networkidle' }); await sleep(2000); for (let i = 0; i < 9; i++) { await scroll(p, 600, 1200); await sleep(1300); } },
  nabta: async p => { await p.goto('https://nabta.nawahcore.org/', { waitUntil: 'networkidle' }); await sleep(4000); for (let i = 0; i < 8; i++) { await scroll(p, 600, 1200); await sleep(1500); } },
  nabtaplay: async p => {
    await p.goto('https://nabta.nawahcore.org/play/', { waitUntil: 'networkidle' }); await sleep(2500);
    await p.getByText('هَيَّا نَلْعَب').first().click(); await sleep(900);
    await p.getByText('صغير').first().click(); await sleep(1200);
    await p.locator('input:visible').first().fill('ليان'); await p.getByRole('button', { name: /تمام/ }).first().click(); await sleep(1500);
    await p.getByRole('button', { name: /الحروف العربية/ }).first().click(); await sleep(1500);
    await p.evaluate(() => document.querySelector('button[data-stage="0"]').click());
    for (let round = 0; round < 3; round++) {
      await p.getByText('لفظها صح').first().waitFor({ state: 'visible', timeout: 40000 }).catch(() => {});
      await sleep(2200);
      await p.getByText('لفظها صح').first().click({ force: true }).catch(() => {});
      await sleep(round < 2 ? 1500 : 5000);
    }
  },
  urturn: async p => { await p.goto('https://urturn.nawahcore.org/', { waitUntil: 'networkidle' }); await sleep(3000); for (let i = 0; i < 8; i++) { await scroll(p, 600, 1200); await sleep(1500); } },
  nawah: async p => { await p.goto('https://nawahcore.org/', { waitUntil: 'networkidle' }); await sleep(2500); for (let i = 0; i < 10; i++) { await scroll(p, 650, 1200); await sleep(1300); } },
};
(async () => {
  const name = process.argv[2];
  const b = await chromium.launch({ ...(P ? { proxy: { server: P } } : {}), args: ['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream'] });
  const dir = path.join('rec', name + '-raw'); fs.rmSync(dir, { recursive: true, force: true });
  const land = name === 'nabtaplay'; const dev = land ? devices['iPhone 13 landscape'] : devices['iPhone 13'];
  const ctx = await b.newContext({ ...dev, permissions: ['microphone'], ignoreHTTPSErrors: true, recordVideo: { dir, size: land ? { width: H * 2, height: W * 2 } : { width: W * 2, height: H * 2 } } });
  const p = await ctx.newPage();
  try { await JOBS[name](p); } catch (e) { console.error('ERR', e.message); }
  await ctx.close(); await b.close();
  const f = fs.readdirSync(dir).find(x => x.endsWith('.webm'));
  fs.renameSync(path.join(dir, f), path.join('rec', name + '.webm')); fs.rmSync(dir, { recursive: true, force: true });
  console.log('saved rec/' + name + '.webm');
})();
