// Builds assets/{dark,light}/stats.svg from the GitHub API.
// Run: GITHUB_TOKEN=... USERNAME=Ashu-1104 node scripts/stats.mjs   (token optional)
import { writeFileSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const USER = process.env.USERNAME || 'Ashu-1104';
const TOKEN = process.env.GITHUB_TOKEN;
const SKIP = new Set([USER]); // the profile repo itself
const SANS = "'Segoe UI', Ubuntu, 'Helvetica Neue', Arial, sans-serif";
const MONO = "'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace";
const LANG_COLORS = { JavaScript: '#f1e05a', TypeScript: '#3178c6', PHP: '#777bb4', Perl: '#0298c3', Python: '#3572a5', HTML: '#e34c26', CSS: '#663399', Shell: '#89e051' };

const headers = { 'User-Agent': 'profile-stats', Accept: 'application/vnd.github+json', ...(TOKEN && { Authorization: `Bearer ${TOKEN}` }) };
const get = async (url) => {
  const r = await fetch(url, { headers });
  if (!r.ok) throw new Error(`${url}: ${r.status}`);
  return r.json();
};

async function contributions() {
  if (TOKEN) {
    const r = await fetch('https://api.github.com/graphql', {
      method: 'POST', headers,
      body: JSON.stringify({ query: `query { user(login: "${USER}") { contributionsCollection { contributionCalendar { totalContributions } } } }` }),
    });
    const j = await r.json();
    const n = j?.data?.user?.contributionsCollection?.contributionCalendar?.totalContributions;
    if (Number.isInteger(n)) return n;
  }
  const page = await (await fetch(`https://github.com/users/${USER}/contributions`, { headers: { 'User-Agent': 'profile-stats' } })).text();
  const m = page.match(/([\d,]+)\s+contributions?\s+in the last year/);
  return m ? Number(m[1].replace(/,/g, '')) : 0;
}

const repos = (await get(`https://api.github.com/users/${USER}/repos?per_page=100&type=owner`)).filter((r) => !r.fork && !SKIP.has(r.name));
const bytes = {};
for (const r of repos) {
  for (const [lang, n] of Object.entries(await get(r.languages_url))) bytes[lang] = (bytes[lang] || 0) + n;
}
const total = Object.values(bytes).reduce((a, b) => a + b, 0) || 1;
const langs = Object.entries(bytes).sort((a, b) => b[1] - a[1]).slice(0, 5).map(([name, n]) => ({ name, pct: (n / total) * 100 }));
const contrib = await contributions();

const THEMES = {
  dark: { bg: ['#0b1220', '#05080f'], edge: '#1e293b', title: '#e2e8f0', sub: '#94a3b8', num: '#f8fafc', track: '#1e293b', a: ['#38bdf8', '#818cf8'] },
  light: { bg: ['#ffffff', '#f1f5f9'], edge: '#e2e8f0', title: '#0f172a', sub: '#64748b', num: '#0f172a', track: '#e2e8f0', a: ['#0284c7', '#4f46e5'] },
};
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);

function card(t) {
  const W = 600, H = 360;
  const metrics = [['Contributions (last year)', contrib], ['Public repos', repos.length]];
  const m = metrics.map(([label, v], i) => {
    const x = 28, y = 112 + i * 120;
    return `<g opacity="0"><animate attributeName="opacity" values="0;1" begin="${0.2 + i * 0.15}s" dur="0.5s" fill="freeze"/>
<text x="${x}" y="${y}" class="n">${esc(v.toLocaleString('en-IN'))}</text>
<text x="${x}" y="${y + 26}" class="l">${esc(label.split(' (')[0])}</text>${label.includes('(') ? `<text x="${x}" y="${y + 45}" class="l">(last year)</text>` : ''}</g>`;
  }).join('');
  const BX = 310, BW = 262;
  const bars = langs.map((l, i) => {
    const y = 100 + i * 50, w = Math.max(4, (BW * l.pct) / 100);
    const c = LANG_COLORS[l.name] || t.a[0];
    return `<text x="${BX}" y="${y}" class="lang">${esc(l.name)}</text><text x="${BX + BW}" y="${y}" text-anchor="end" class="pct">${l.pct.toFixed(1)}%</text>
<rect x="${BX}" y="${y + 10}" width="${BW}" height="10" rx="5" fill="${t.track}"/>
<rect x="${BX}" y="${y + 10}" width="0" height="10" rx="5" fill="${c}"><animate attributeName="width" values="0;${w.toFixed(1)}" begin="${0.3 + i * 0.15}s" dur="1s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.2 0.8 0.2 1"/></rect>`;
  }).join('');
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="GitHub stats for ${esc(USER)}"><title>GitHub stats for ${esc(USER)}</title>
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="${t.bg[0]}"/><stop offset="1" stop-color="${t.bg[1]}"/></linearGradient>
<linearGradient id="g" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="${t.a[0]}"/><stop offset="1" stop-color="${t.a[1]}"/></linearGradient>
<style>.h { font: 700 22px ${SANS}; } .n { font: 800 52px ${SANS}; fill: ${t.num}; } .l { font: 500 16px ${SANS}; fill: ${t.sub}; } .lang { font: 600 17px ${SANS}; fill: ${t.title}; } .pct { font: 600 14px ${MONO}; fill: ${t.sub}; } .u { font: 500 12px ${MONO}; fill: ${t.sub}; }</style></defs>
<rect x="1" y="1" width="${W - 2}" height="${H - 2}" rx="14" fill="url(#bg)" stroke="${t.edge}" stroke-width="2"/>
<text x="28" y="44" class="h" fill="url(#g)">GitHub stats</text><text x="${BX}" y="44" class="h" fill="url(#g)">Top languages</text>
<line x1="290" y1="70" x2="290" y2="${H - 40}" stroke="${t.edge}"/>
${m}${bars}
<text x="${W - 24}" y="${H - 16}" text-anchor="end" class="u">updated ${new Date().toISOString().slice(0, 10)}</text>
</svg>
`;
}

for (const [name, t] of Object.entries(THEMES)) {
  const dir = join(ROOT, 'assets', name);
  mkdirSync(dir, { recursive: true });
  writeFileSync(join(dir, 'stats.svg'), card(t));
}
console.log({ contrib, repos: repos.length, langs: langs.map((l) => `${l.name} ${l.pct.toFixed(1)}%`) });
