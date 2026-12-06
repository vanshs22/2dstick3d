import { createRequire } from "node:module"; import http from "node:http"; import fs from "node:fs"; import path from "node:path";
const { chromium } = createRequire(import.meta.url)("playwright"); const root = process.cwd(); const T = { ".js": "text/javascript", ".html": "text/html", ".json": "application/json" };
const srv = http.createServer((q, r) => { const f = path.join(root, new URL(q.url, "http://x").pathname === "/" ? "office.html" : new URL(q.url, "http://x").pathname); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { "content-type": T[path.extname(f)] || "application/octet-stream" }); fs.createReadStream(f).pipe(r); }).listen(8321);
const b = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist", "--use-gl=angle"] }); const p = await b.newPage({ viewport: { width: 540, height: 960 } });
p.on("pageerror", (e) => console.log("[pageerror]", e.message.slice(0, 300))); p.on("console", (m) => m.type() === "error" && console.log("[err]", m.text().slice(0, 200)));
await p.goto("http://localhost:8321/"); await p.waitForFunction(() => window.__ready, null, { timeout: 120000 }); fs.mkdirSync("out", { recursive: true });
for (let i = 0; i < 5; i++) { await p.evaluate((i) => window.shot(i), i); await p.screenshot({ path: `out/s3d_${i}.png` }); console.log("shot", i); }
await b.close(); srv.close();
