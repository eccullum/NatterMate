// Copies the web app into www/ for the native app. The website (GitHub Pages) still serves the repo root.
import { cpSync, rmSync, mkdirSync, existsSync } from 'node:fs';
const out = 'www';
const files = ['index.html', 'manifest.json', 'icon.svg', 'icon-180.png', 'icon-192.png', 'icon-512.png'];
const dirs = ['sym'];
rmSync(out, { recursive: true, force: true });
mkdirSync(out);
for (const f of files) if (existsSync(f)) cpSync(f, `${out}/${f}`);
for (const d of dirs) if (existsSync(d)) cpSync(d, `${out}/${d}`, { recursive: true });
// sw.js and phone.html are website-only and are deliberately left out.
console.log('Web app copied to www/');
