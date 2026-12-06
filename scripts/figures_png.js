// paper/fig*.svg -> paper/fig*.png (for GitHub and phones). Needs Playwright: node scripts/figures_png.js
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => {
  const dir = path.join(__dirname, '..', 'paper'); const b = await chromium.launch();
  const page = await b.newPage({ viewport: { width: 1000, height: 700 }, deviceScaleFactor: 2 });
  for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.svg')).sort()) {
    await page.goto('file://' + path.join(dir, f)); await page.locator('svg').screenshot({ path: path.join(dir, f.replace('.svg', '.png')) }); console.log(f.replace('.svg', '.png'));
  }
  await b.close();
})();
