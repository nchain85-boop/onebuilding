// npm run build: tests, wording fonts, then one bundled app.js. Everything the page needs stays in this folder.
import { build } from 'esbuild'; import { existsSync, readFileSync, statSync } from 'node:fs'; import { execSync } from 'node:child_process';
execSync('node --test tests/rules.test.mjs', { stdio: 'inherit' });
const r = await build({ entryPoints: ['js/app.js'], bundle: true, minify: true, format: 'esm', target: 'es2021', outfile: 'app.js', metafile: true }); if (r.warnings.length) process.exit(1);
const need = ['data/surfaces.webp', 'fonts/op-900.woff2', 'fonts/op-600.woff2', 'fonts/sc-600.woff2', 'fonts/sc-900.woff2', 'img/still.jpg', 'img/share.jpg', 'icon.svg', ...['landing', 'leafL', 'leafR', 'car', 'load', 'gate', 'roof', 'sheave', 'ground', 'thingsL', 'thingsR', ...[1, 2, 3, 4, 5].map(n => 'no' + n)].map(n => `data/${n}.bin.gz`)]; for (let n = 1; n <= 10; n++) need.push(`data/flat${n}.bin.gz`, `data/shell${n}.bin.gz`, `data/light${n}-empty.webp`, `data/light${n}-full.webp`);
const gone = need.filter(f => !existsSync(f)); if (gone.length) { console.error('Missing: ' + gone.join(', ')); process.exit(1); }
console.log('Built. Page weight', (need.concat('app.js', 'css/app.css').filter(f => !/share|still/.test(f)).reduce((a, f) => a + statSync(f).size, 0) / 1e6).toFixed(1), 'MB');
