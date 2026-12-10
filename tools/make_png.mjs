// Renders a product's SVGs to PNG at fixed sizes, into its png/ folder.
//   node tools/make_png.mjs <neodesk|neopbx|neostack|neostack-id> [out dir]
// Needs Playwright with Chromium: `npm install` in tools/, then `npx playwright install chromium`.
// PLAYWRIGHT=<path to a playwright package> uses an installed one instead.
// Run the product's make_logo.py first when the SVGs change, and make_icons.py afterwards.
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';

const { chromium } = createRequire(import.meta.url)(process.env.PLAYWRIGHT || 'playwright');

const product = process.argv[2];
const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const svgDir = path.join(root, product || '', 'svg');
if (!product || !fs.existsSync(path.join(svgDir, 'logo-on-dark.svg'))) {
	console.error('usage: node tools/make_png.mjs <neodesk|neopbx|neostack|neostack-id> [out dir]');
	process.exit(2);
}
const out = process.argv[3] || path.join(root, product, 'png');
const has = (name) => fs.existsSync(path.join(svgDir, name));
const ratio = (name) => {
	const box = fs.readFileSync(path.join(svgDir, name), 'utf8').match(/viewBox="([^"]+)"/)[1].split(' ').map(Number);
	return box[2] / box[3];
};
const logoRatio = ratio('logo-on-dark.svg');

// [source svg, output name, width, height, canvas width, canvas height]. The background is
// transparent. The drawing is centred on the canvas, which defaults to the drawing's own size.
const JOBS = [];
for (const n of [16, 24, 32, 48, 64, 128, 180, 192, 256, 512, 1024]) JOBS.push(['app-icon.svg', `app-icon-${n}.png`, n, n]);
// A phone app's icon, where a product has one: the disc at Android's five launcher sizes and
// for a store listing, and the tile without rounded corners for iOS (make_icons.py takes the
// alpha channel out of that one)
if (has('app-icon-round.svg')) for (const n of [48, 72, 96, 144, 192, 512]) JOBS.push(['app-icon-round.svg', `app-icon-round-${n}.png`, n, n]);
if (has('app-icon-square.svg')) JOBS.push(['app-icon-square.svg', 'app-icon-square-1024.png', 1024, 1024]);
// A desktop app's icon, where a product has one: the mark alone on a transparent ground, for the
// window, the taskbar, the Dock and Linux's hicolor theme (make_icons.py packs the .ico and .icns)
const DESKTOP_ICON = { neopbx: 'mark-on-dark.svg' }[product];
if (DESKTOP_ICON) for (const n of [16, 24, 32, 48, 64, 128, 256, 512, 1024]) JOBS.push([DESKTOP_ICON, `desktop-icon-${n}.png`, n, n]);
for (const mode of ['dark', 'light']) {
	// The one-colour versions, where a product has them
	for (const kind of ['', '-mono']) {
		if (!has(`mark${kind}-on-${mode}.svg`)) continue;
		for (const n of [64, 128, 256, 512]) JOBS.push([`mark${kind}-on-${mode}.svg`, `mark${kind}-on-${mode}-${n}.png`, n, n]);
		for (const h of [64, 128, 256]) JOBS.push([`logo${kind}-on-${mode}.svg`, `logo${kind}-on-${mode}-${h}h.png`, Math.round(h * logoRatio), h]);
	}
	// The "Powered by" badge: 48 px is its smallest size, 96 and 144 are that for sharp screens and mails
	if (has(`powered-by-on-${mode}.svg`)) {
		const r = ratio(`powered-by-on-${mode}.svg`);
		for (const h of [48, 96, 144]) JOBS.push([`powered-by-on-${mode}.svg`, `powered-by-on-${mode}-${h}h.png`, Math.round(h * r), h]);
	}
	// NeoDesk's logo with room around it, for a README header
	if (product === 'neodesk') JOBS.push([`logo-on-${mode}.svg`, `logo-on-${mode}-914x542.png`, 814, Math.round(814 / logoRatio), 914, 542]);
}

fs.mkdirSync(out, { recursive: true });
const browser = await chromium.launch();
const tmp = path.join(out, '.tmp-png.html');
for (const [src, name, w, h, cw = w, ch = h] of JOBS) {
	const page = await browser.newPage({ viewport: { width: cw, height: ch } });
	fs.writeFileSync(tmp, `<!doctype html><style>*{margin:0}html,body{background:transparent}
		img{display:block;width:${w}px;height:${h}px;margin:${(ch - h) / 2}px ${(cw - w) / 2}px}</style><img src="${pathToFileURL(path.join(svgDir, src)).href}">`);
	await page.goto(pathToFileURL(tmp).href);
	await page.evaluate(() => document.images[0].decode());
	await page.screenshot({ path: path.join(out, name), omitBackground: true });
	await page.close();
	console.log(name, cw, 'x', ch);
}
fs.unlinkSync(tmp);
await browser.close();
