// Lists processes, threads and event names (count, total and max ms) of a Chrome trace written by walk.mjs.
// Usage: node inventory.mjs <trace.json> [regex]
import { createReadStream } from 'node:fs';
import { createInterface } from 'node:readline';

const [file, pattern] = process.argv.slice(2);
const re = pattern ? new RegExp(pattern, 'i') : null;
const procs = new Map();
const threads = new Map();
const names = new Map();
const rl = createInterface({ input: createReadStream(file), crlfDelay: Infinity });
for await (let line of rl) {
  if (line === '[' || line === ']' || !line) continue;
  if (line.startsWith(',')) line = line.slice(1);
    if (line.endsWith(',')) line = line.slice(0, -1);
  const ev = JSON.parse(line);
  if (ev.ph === 'M') {
    if (ev.name === 'process_name') procs.set(ev.pid, ev.args?.name);
    if (ev.name === 'thread_name') threads.set(`${ev.pid}:${ev.tid}`, ev.args?.name);
    continue;
  }
  const key = `${ev.cat} | ${ev.name} | ${ev.ph}`;
  if (re && !re.test(key)) continue;
  const n = names.get(key) ?? { count: 0, totalMs: 0, maxMs: 0, threads: new Set() };
  n.count++;
  if (ev.dur) { n.totalMs += ev.dur / 1000; n.maxMs = Math.max(n.maxMs, ev.dur / 1000); }
  n.threads.add(`${ev.pid}:${ev.tid}`);
  names.set(key, n);
}
console.log('processes', JSON.stringify([...procs]));
console.log('threads', JSON.stringify([...threads].filter(([, n]) => /Main|Gpu|Dawn|Worker|Compositor|Viz/i.test(n ?? ''))));
const rows = [...names].sort((a, b) => b[1].totalMs - a[1].totalMs || b[1].count - a[1].count);
for (const [k, v] of rows.slice(0, re ? 200 : 120)) {
  const th = [...v.threads].map((t) => `${procs.get(+t.split(':')[0]) ?? '?'}/${threads.get(t) ?? t}`).slice(0, 3).join(', ');
  console.log(`${v.count}\t${v.totalMs.toFixed(1)}\t${v.maxMs.toFixed(1)}\t${k}\t${th}`);
}
