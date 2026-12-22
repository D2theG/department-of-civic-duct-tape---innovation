// Render SVG masters to PNG with headless Chromium (Playwright).
// usage: node render_svg.js jobs.json   (jobs: [{src, out, w, h, bg?}])
const { chromium } = require('playwright');
const fs = require('fs'); const path = require('path');
(async () => {
  const jobs = JSON.parse(fs.readFileSync(process.argv[2]));
  const b = await chromium.launch(); const p = await b.newPage();
  for (const j of jobs) {
    await p.setViewportSize({ width: j.w, height: j.h });
    const svg = fs.readFileSync(j.src, 'utf8').replace(/<svg ([^>]*?)width="[^"]*" height="[^"]*"/, `<svg $1width="${j.w}" height="${j.h}"`);
    await p.setContent(`<html><body style="margin:0;background:${j.bg||'transparent'}">${svg}</body></html>`);
    await p.screenshot({ path: j.out, omitBackground: !j.bg, clip: {x:0,y:0,width:j.w,height:j.h} });
  }
  await b.close();
})();
