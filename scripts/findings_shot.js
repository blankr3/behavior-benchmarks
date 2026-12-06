// Refresh visuals/findings/board.png after running scripts/findings.py:  node scripts/findings_shot.js
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const root = path.join(__dirname, '..');
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1, colorScheme: 'light' });
  await p.goto('file://' + path.join(root, 'visuals/findings/index.html'));
  await p.screenshot({ path: path.join(root, 'visuals/findings/board.png'), fullPage: true });
  await b.close();
})();
