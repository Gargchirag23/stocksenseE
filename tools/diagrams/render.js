// Renders docs/diagrams/all_diagrams.html: one PNG per normalization section + one PDF of everything.
// Usage: node tools/diagrams/render.js
const { chromium } = require('playwright');
const path = require('path');
const DIR = path.resolve(__dirname, '..', '..', 'docs', 'diagrams');
const names = { n0_overview: '04_normalization_overview', n1_unf: '05_normalization_unf_anomalies', n2_fd: '06_functional_dependencies',
                n3_1nf: '07_normalization_1nf', n4_2nf: '08_normalization_2nf', n5_3nf: '09_normalization_3nf_bcnf' };
(async () => {
  const b = await chromium.launch();
  const page = await b.newPage({ viewport: { width: 1500, height: 1000 }, deviceScaleFactor: 1.5 });
  await page.goto('file://' + path.join(DIR, 'all_diagrams.html'));
  await page.waitForLoadState('networkidle');
  for (const [id, file] of Object.entries(names)) {
    await page.locator('#' + id).screenshot({ path: path.join(DIR, file + '.png') });
    console.log('png', file);
  }
  // one PDF page per section: page height = tallest section
  const tallest = await page.evaluate(() => Math.max(...[...document.querySelectorAll('.sheet')].map(s => s.getBoundingClientRect().height)));
  console.log('tallest section px', Math.round(tallest));
  await page.addStyleTag({ content: `.sheet{height:${Math.ceil(tallest) + 2}px;overflow:hidden}` });
  await page.pdf({ path: path.join(DIR, 'StockSense_Diagrams.pdf'), width: '1500px', height: `${Math.ceil(tallest) + 4}px`, printBackground: true,
                   margin: { top: '0', bottom: '0', left: '0', right: '0' } });
  console.log('pdf StockSense_Diagrams.pdf');
  await b.close();
})();
