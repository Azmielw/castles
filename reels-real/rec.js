// rec.js — يسجّل شاشة جوال للمواقع الحقيقية بدقة مضاعفة، مع علامة زمنية لكل حركة
// التشغيل: node rec.js <job>   ← بيكتب rec/<job>.webm و rec/<job>.json
// ملاحظة: ما بنضغط «إرسال» بأي نموذج حقيقي؛ بنعبّي الخانات بس.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const PROXY = process.env.HTTPS_PROXY || process.env.https_proxy;
const UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1';
const sleep = ms => new Promise(r => setTimeout(r, ms));
let T0 = 0, P = null; const MARKS = {};
const mark = n => { MARKS[n] = +((Date.now() - T0) / 1000).toFixed(2); };

// ضغطة مع دائرة ظاهرة مكان الإصبع (كله جوّا الصفحة المسجّلة)
const tap = (f, sel, nth = 0) => f.evaluate(([s, n]) => new Promise(res => {
  const el = document.querySelectorAll(s)[n]; if (!el) return res(false);
  const r = el.getBoundingClientRect(); window.__tap(r.left + r.width / 2, r.top + r.height / 2);
  setTimeout(() => { el.click(); res(true); }, 170);
}), [sel, nth]);
const tapText = (f, re, tag = 'button') => f.evaluate(([src, tag]) => new Promise(res => {
  const rx = new RegExp(src), el = [...document.querySelectorAll(tag)].find(x => x.offsetParent !== null && rx.test(x.innerText || ''));
  if (!el) return res(false);
  const r = el.getBoundingClientRect(); window.__tap(r.left + r.width / 2, r.top + r.height / 2);
  setTimeout(() => { el.click(); res(true); }, 170);
}), [re.source, tag]);
const visible = (f, re, tag = 'button') => f.evaluate(([src, tag]) => { const rx = new RegExp(src); return [...document.querySelectorAll(tag)].some(x => x.offsetParent !== null && rx.test(x.innerText || '')); }, [re.source, tag]);
// نزول ناعم لموضع y (بيتجاوز scroll-behavior:smooth تبع الصفحة)
const glide = (f, y, ms) => f.evaluate(([y, ms]) => new Promise(res => {
  const max = document.documentElement.scrollHeight - innerHeight; y = Math.max(0, Math.min(y, max));
  const y0 = scrollY, t0 = performance.now();
  const step = t => { const k = Math.min(1, (t - t0) / ms), e = k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2; scrollTo({ top: y0 + (y - y0) * e, behavior: 'instant' }); k < 1 ? requestAnimationFrame(step) : res(); };
  requestAnimationFrame(step);
}), [y, ms]);
const yOf = (f, sel, off = 0, nth = 0, sec = false) => f.evaluate(([s, o, n, sec]) => { let el = document.querySelectorAll(s)[n]; if (sec) el = el.closest('section') || el; return el.getBoundingClientRect().top + scrollY - o; }, [sel, off, nth, sec]);
const to = async (f, sel, ms = 900, off = 70, nth = 0) => glide(f, await yOf(f, sel, off, nth), ms);
const toSec = async (f, sel, ms = 900) => glide(f, await yOf(f, sel, 0, 0, true), ms);
async function type(f, sel, text, delay = 95) { await tap(f, sel); await f.locator(sel).first().focus(); await P.keyboard.type(text, { delay }); }

// موقع هدية نبضة (المحرّك v1): قفل ← مقدمة ← الاسم ← كروت ← رسالة ← وعود ← قلب
async function gift(f, d, m, o = {}) {
  await sleep(700); mark('start'); await sleep(1500);
  mark('type');
  await tap(f, '#dd'); await f.locator('#dd').focus(); await P.keyboard.type(String(d), { delay: 230 });
  await sleep(150); await tap(f, '#mm'); await f.locator('#mm').focus(); await P.keyboard.type(String(m), { delay: 230 });
  await sleep(500); await tap(f, '#unlock');
  await sleep(2600); mark('intro'); await sleep(o.intro || 2500);
  await tap(f, '#skip'); mark('hero'); await sleep(o.hero || 3900);
  if (o.cards !== false) {
    await toSec(f, '#cards', 1000); mark('cards'); await sleep(800);
    for (const i of [0, 1, 2, 3]) { await tap(f, '#cards .card', i); await sleep(650); }
    await sleep(700);
  }
  if (o.letter !== false) {
    await toSec(f, '#envelope', 1000); mark('letter'); await sleep(800);
    await tap(f, '#envelope'); await sleep(1300);
    await to(f, '#letter', 900, 70); await sleep(o.letterHold || 2700);
  }
  if (o.promises) { await toSec(f, '#promises', 1000); mark('promises'); await sleep(2900); }
  await toSec(f, '#bigHeart', 1000); mark('heart'); await sleep(800);
  for (let i = 0; i < 3; i++) { await tap(f, '#bigHeart'); await sleep(950); }
  await sleep(700); mark('end');
}

const JOBS = {
  'nabda-love': { url: 'https://nabda.nawahcore.org/demo', run: f => gift(f, 14, 2) },
  'nabda-sorry': { url: 'https://nabda.nawahcore.org/try/?p=sorry-f', hide: '#pv', run: f => gift(f, 1, 1, { intro: 6300, letter: false, promises: true }) },
  'nabda-mom': { url: 'https://nabda.nawahcore.org/try/?p=mom', hide: '#pv', run: f => gift(f, 1, 1, { hero: 4300, letterHold: 3600 }) },
  'nabda-order': { url: 'https://nabda.nawahcore.org/', run: async f => {
    await sleep(700); mark('start'); await sleep(2300);
    await to(f, '#pricing', 1100, 20); mark('pricing'); await sleep(1500);
    await to(f, 'a[data-pkg="نبضتين"]', 1000, 430); await sleep(1100);
    await tap(f, 'a[data-pkg="نبضتين"]'); await sleep(1500);
    await to(f, '#her', 700, 150); mark('form');
    await type(f, '#her', 'سارة'); await sleep(200); await type(f, '#nick', 'سوسو'); await sleep(200);
    await type(f, '#day', '14', 200); await type(f, '#month', '2', 200); await sleep(500);
    await to(f, '#reasons', 800, 130); mark('reasons');
    await type(f, '#reasons', 'لأنك بتضحكي من قلبك', 55); await sleep(600);
    await to(f, '#letter', 800, 150); await sleep(300);
    await tap(f, '#writeForMe'); mark('write'); await sleep(1700);
    await to(f, '#f button[type=submit]', 1000, 400); mark('send'); await sleep(2300); mark('end');
  } },
  'nawah': { url: 'https://nawahcore.org/', run: async f => {
    await sleep(700); mark('start'); await sleep(2600);
    await to(f, '#how', 1000, 60); mark('how'); await sleep(700);
    await glide(f, (await yOf(f, '#model')) - 560, 3000); await sleep(300);
    await to(f, '.tiers', 1100, 110); mark('model'); await sleep(600);
    await glide(f, (await yOf(f, '#trust')) - 600, 2400); await sleep(300);
    await to(f, '#trust', 1000, 60); mark('trust'); await sleep(700);
    await glide(f, (await yOf(f, '#projects')) - 560, 2400); await sleep(200);
    await to(f, '#projects', 1000, 60); mark('projects'); await sleep(900);
    await glide(f, (await yOf(f, '#submit')) - 600, 4300); await sleep(300);
    await to(f, '#ideaForm', 1000, 90); mark('form'); await sleep(500);
    await type(f, '#name', 'أحمد'); await sleep(200);
    await to(f, '#title', 600, 200); await type(f, '#title', 'تطبيق بيخدم أهل الحي', 60); await sleep(1500); mark('end');
  } },
  'urturn': { url: 'https://urturn.nawahcore.org/', run: async f => {
    await sleep(900); mark('start'); await sleep(2600);
    for (let i = 1; i <= 5; i++) { await to(f, `.ss[data-step="${i}"]`, 1000, 430); mark('st' + i); await sleep(i === 1 ? 2300 : 2500); }
    await to(f, '#price', 1100, 30); mark('price'); await sleep(2600); mark('end');
  } },
  'nabta-game': { url: 'https://nabta.nawahcore.org/play/', land: true, run: async f => {
    await sleep(900); mark('start'); await sleep(2200);
    await tapText(f, /هَيَّا نَلْعَب/); await sleep(1000);
    await tapText(f, /صغير/); await sleep(1100);
    await f.locator('input:visible').first().fill('ليان'); await sleep(350);
    await tapText(f, /تمام/); await sleep(1400);
    mark('map'); await tapText(f, /الحروف العربية/); await sleep(1400);
    await tap(f, 'button[data-stage="0"]'); mark('run');
    // تنقّل بين المسارات لحد ما يطلع الحرف
    const lanes = async (ms, stop) => { const t = Date.now(); const seq = ['▲', '▲', '▼', '▼']; let k = 0;
      while (Date.now() - t < ms) { if (await visible(f, stop, '*')) return true; await tapText(f, new RegExp('^\\s*' + seq[k++ % 4] + '\\s*$')); await sleep(620); } return false; };
    await lanes(22000, /لفظها صح/);
    mark('letter'); await sleep(2700);
    await tapText(f, /لفظها صح/); mark('said'); await sleep(2300);
    mark('harakat'); await sleep(2500);
    await tapText(f, /كَمِّل|كمّل|كمل/); await sleep(500);
    mark('world2'); await lanes(7000, /لفظها صح/); await sleep(1500); mark('end');
  } },
};

(async () => {
  const name = process.argv[2], job = JOBS[name];
  const vw = job.land ? 750 : 390, vh = job.land ? 342 : 664, dsf = job.land ? 2 : 1;
  const b = await chromium.launch({ ...(PROXY ? { proxy: { server: PROXY } } : {}), args: ['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream'] });
  const dir = path.join('rec', name + '-raw'); fs.rmSync(dir, { recursive: true, force: true });
  // الصفحة بتنفتح بإطار عرضه عرض جوال ومكبّر مرتين، عشان التسجيل يطلع بدقة مضاعفة
  const ctx = await b.newContext({ viewport: { width: vw * 2, height: vh * 2 }, deviceScaleFactor: dsf, isMobile: true, hasTouch: true, userAgent: UA, locale: 'ar', ignoreHTTPSErrors: true,
    permissions: ['microphone'], recordVideo: { dir, size: { width: vw * 2, height: vh * 2 } } });
  await ctx.addInitScript(() => {
    window.__tap = (x, y) => { const d = document.createElement('div');
      d.style.cssText = `position:fixed;left:${x - 21}px;top:${y - 21}px;width:42px;height:42px;border-radius:50%;background:rgba(255,255,255,.6);border:3px solid rgba(40,40,40,.45);z-index:2147483647;pointer-events:none;transition:transform .4s ease-out,opacity .4s ease-out`;
      (document.body || document.documentElement).appendChild(d); requestAnimationFrame(() => requestAnimationFrame(() => { d.style.transform = 'scale(1.9)'; d.style.opacity = '0'; })); setTimeout(() => d.remove(), 520); };
  });
  P = await ctx.newPage(); T0 = Date.now();
  await P.route('https://rec.wrapper/', r => r.fulfill({ contentType: 'text/html', body:
    `<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1"><style>html{overflow:hidden}body{margin:0;background:#000;width:100vw;height:100vh;overflow:hidden}iframe{border:0;width:${vw}px;height:${vh}px;transform:scale(2);transform-origin:0 0;display:block}</style><iframe src="${job.url}" allow="microphone; autoplay; fullscreen"></iframe>` }));
  await P.goto('https://rec.wrapper/');
  const f = P.frames().find(x => x !== P.mainFrame());
  await f.waitForLoadState('networkidle').catch(() => {});
  if (job.hide) await f.addStyleTag({ content: job.hide + '{display:none!important}' });
  try { await job.run(f); } catch (e) { console.error('ERR', name, e.message.split('\n')[0]); MARKS.error = e.message.split('\n')[0]; }
  if (!MARKS.end) mark('end');
  await ctx.close(); await b.close();
  const v = fs.readdirSync(dir).find(x => x.endsWith('.webm'));
  fs.renameSync(path.join(dir, v), path.join('rec', name + '.webm')); fs.rmSync(dir, { recursive: true, force: true });
  fs.writeFileSync(path.join('rec', name + '.json'), JSON.stringify(MARKS));
  console.log(name, JSON.stringify(MARKS));
})();
