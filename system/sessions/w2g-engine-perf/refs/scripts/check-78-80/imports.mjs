// Walks the static import graph (relative imports, type-only imports skipped) from each entry and lists every bare
// module and DOM global it reaches. Usage: node imports.mjs <srcRoot> <entry>...
import { readFileSync, existsSync } from 'node:fs';
import { dirname, join, resolve, relative } from 'node:path';
const [root, ...entries] = process.argv.slice(2);
const dom = /\b(window|document|HTMLCanvasElement|navigator|requestAnimationFrame|AudioContext|OffscreenCanvas)\b/;
for (const entry of entries) {
  const seen = new Set(); const bare = new Map(); const domHits = [];
  const stack = [resolve(root, entry)];
  while (stack.length) {
    const file = stack.pop();
    if (seen.has(file)) continue; seen.add(file);
    const text = readFileSync(file, 'utf8');
    const code = text.replace(/\/\*[\s\S]*?\*\//g, '').replace(/^\s*\/\/.*$/gm, '');
    for (const m of code.matchAll(/^\s*(import|export)\s+(type\s+)?([^'"]*?\s+from\s+)?['"]([^'"]+)['"]/gm)) {
      if (m[2]) continue; // type-only
      const spec = m[4];
      if (spec.startsWith('.')) {
        const base = resolve(dirname(file), spec.replace(/\.js$/, ''));
        const cands = [base + '.ts', join(base, 'index.ts'), base];
        const hit = cands.find((c) => existsSync(c) && !c.endsWith('/'));
        if (hit && hit.endsWith('.ts')) stack.push(hit);
      } else bare.set(spec, [...(bare.get(spec) ?? []), relative(root, file)]);
    }
    const dm = code.match(dom); if (dm) domHits.push(`${relative(root, file)}:${dm[0]}`);
  }
  console.log(`== ${entry}: ${seen.size} files; bare: ${[...bare.entries()].map(([k, v]) => `${k} (${v.slice(0, 3).join(', ')})`).join('; ') || 'none'}`);
  console.log(`   DOM words: ${domHits.join(', ') || 'none'}`);
}
