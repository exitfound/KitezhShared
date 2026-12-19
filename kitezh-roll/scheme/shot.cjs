// Both PNGs of scheme.svg. PW is the path of playwright, CHROME a browser to use instead of playwright's own
const { chromium } = require(process.env.PW); const path = require('path');
(async () => {
  const b = await chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  for (const s of [1, 2]) {
    const p = await b.newPage({ viewport: { width: 1800, height: 2400 }, deviceScaleFactor: s });
    await p.goto('file://' + path.join(__dirname, 'scheme.svg')); await p.waitForTimeout(3000 * s);
    await p.screenshot({ path: path.join(__dirname, `scheme-${1800 * s}x${2400 * s}.png`) }); await p.close();
  }
  await b.close();
})().catch(e => { console.error(e); process.exit(1); });
