// paper/PAPER.md -> paper/paper.pdf. Needs pandoc and Playwright: node scripts/paper_pdf.js
const { chromium } = require('playwright'); const { execFileSync } = require('child_process'); const fs = require('fs'); const path = require('path');
const root = path.join(__dirname, '..'); const REPO = 'https://github.com/blankr3/behavior-benchmarks/blob/main/';
const CSS = `@page { size: A4; margin: 20mm 18mm 20mm 18mm; }
body { font: 10.5pt/1.5 Inter, "Helvetica Neue", Arial, sans-serif; color: #191919; max-width: none; margin: 0; }
h1 { font-size: 20pt; line-height: 1.2; margin: 0 0 6pt; } h2 { font-size: 14pt; margin: 20pt 0 6pt; break-after: avoid; } h3 { font-size: 11.5pt; margin: 14pt 0 4pt; break-after: avoid; }
p, li { orphans: 3; widows: 3; } a { color: #1a5fb4; text-decoration: none; } code { font-size: 9pt; background: #f3f3f3; padding: 0 2pt; border-radius: 2pt; }
table { border-collapse: collapse; width: 100%; font-size: 9pt; line-height: 1.35; margin: 8pt 0 12pt; } th { text-align: left; border-bottom: 1.2pt solid #191919; padding: 4pt 6pt; }
td { border-bottom: 0.5pt solid #d9d9d9; padding: 4pt 6pt; vertical-align: top; } tr { break-inside: avoid; }
img { max-width: 100%; max-height: 232mm; display: block; margin: 10pt auto 2pt; } p:has(> img) { break-inside: avoid; break-after: avoid; margin-bottom: 0; } p:has(> img) + p { color: #555; font-size: 9pt; margin-top: 2pt; }`;
const COVER = `<div style="break-after: page; padding-top: 60mm"><h1 style="font-size: 30pt">Under revision</h1>
<p style="font-size: 13pt">Dec 6, 2026. Two independent reviews of this working paper (a behavioral-science postdoc review run on Claude: major revision; a journal-reviewer review run on Gemini: reject) found serious problems in its claims and methods.</p>
<p style="font-size: 13pt"><b>Do not cite or act on its headline conclusions yet.</b> The data and format are fine to use; the conclusions are not settled. Most of them have since been fixed and the analyses redone on 48 of the 49 datasets; what remains open is listed in the link below.</p>
<p style="font-size: 13pt">The full list of known gaps, what has been fixed and what is planned: <a href="${REPO}docs/GAPS.md">github.com/blankr3/behavior-benchmarks/blob/main/docs/GAPS.md</a></p></div>`;
(async () => {
  let html = execFileSync('pandoc', ['-f', 'gfm', '-t', 'html', path.join(root, 'paper/PAPER.md')]).toString();
  html = html.replace(/src="(fig\d_\w+)\.png"/g, 'src="$1.svg"').replace(/href="(?!https?:|#)([^"]+)"/g, (m, p) => `href="${REPO}${path.posix.normalize('paper/' + p)}"`);
  const tmp = path.join(root, 'paper', '_paper.html');
  fs.writeFileSync(tmp, `<!doctype html><meta charset="utf-8"><title>Closing the gap between intention and action</title><style>${CSS}</style>${COVER}${html}`);
  const b = await chromium.launch(); const page = await b.newPage(); await page.goto('file://' + tmp);
  await page.pdf({ path: path.join(root, 'paper', 'paper.pdf'), format: 'A4', printBackground: true, displayHeaderFooter: true, headerTemplate: '<span></span>',
    footerTemplate: '<div style="font:8pt Arial;color:#888;width:100%;text-align:center"><span class="pageNumber"></span> / <span class="totalPages"></span></div>' });
  await b.close(); fs.unlinkSync(tmp); console.log('paper/paper.pdf');
})();
