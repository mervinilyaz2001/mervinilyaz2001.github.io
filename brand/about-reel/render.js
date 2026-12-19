// usage: node render.js <html> <outdir> [t1,t2,...]   (no times = every frame at 24fps)
const { chromium } = require('playwright');
const [,, html, out, times] = process.argv;
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1440, height: 1080 }, deviceScaleFactor: 1 });
  const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto('file://' + html, { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  const fonts = await p.evaluate(() => ['850 100px Archivo', '700 100px Caveat', '600 30px "IBM Plex Mono"', '700 30px "Schibsted Grotesk"'].map(f => f + ': ' + document.fonts.check(f)));
  console.log(fonts.join(' | '), errs.length ? 'ERRORS ' + errs.join('; ') : '');
  const list = times ? times.split(',').map(Number) : Array.from({ length: 360 }, (_, i) => i / 24);
  for (let i = 0; i < list.length; i++) {
    await p.evaluate(s => window.seek(s), list[i]);
    const name = times ? `t${list[i].toFixed(2)}.png` : `f${String(i).padStart(4, '0')}.png`;
    await p.screenshot({ path: `${out}/${name}` });
  }
  console.log('rendered', list.length, 'frames');
  await b.close();
})();
