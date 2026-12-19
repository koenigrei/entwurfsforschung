// Baut kremlas/moebel.js (IIFE + module.exports) aus eintrag.ts und der furnisher-engine.
//   node werkzeuge/moebel/bauen.mjs [Pfad zum SpatialTimber-Furnisher]
// esbuild aus dem engine-cli des Furnishers (npm install dort). Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 10.12.2026
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
const hier = dirname(fileURLToPath(import.meta.url));
const F = resolve(process.argv[2] || process.env.FURNISHER || "C:/LocalOnlyData/GitHub/Planungsgrundlagen/Grundrisse/sammlung/daten/SpatialTimber-Furnisher");
// node_modules aus einem zweiten Ordner, wenn der Furnisher ein Worktree ohne eigene ist: FURNISHER_MODULE
const N = resolve(process.env.FURNISHER_MODULE || F);
const { build } = createRequire(resolve(N, "furnisher-for-rhino/engine-cli/package.json"))("esbuild");
const roh = { name: "roh", setup(b) {
  b.onResolve({ filter: /\.md\?raw$/ }, a => ({ path: resolve(a.resolveDir, a.path.replace(/\?raw$/, "")), namespace: "roh" }));
  b.onLoad({ filter: /.*/, namespace: "roh" }, a => ({ contents: readFileSync(a.path, "utf8"), loader: "text" }));
  b.onResolve({ filter: /^FURNISHER\// }, a => ({ path: resolve(F, a.path.slice(10)) + ".ts" }));
} };
await build({ entryPoints: [resolve(hier, "eintrag.ts")], bundle: true, platform: "neutral", mainFields: ["module", "main"], format: "iife", globalName: "KremlasMoebel",
  target: "es2019", minify: true, legalComments: "inline", outfile: resolve(hier, "..", "..", "moebel.js"), plugins: [roh], loader: { ".json": "json" },
  nodePaths: [resolve(F, "furnisher-engine/node_modules"), resolve(N, "furnisher-engine/node_modules")],
  banner: { js: "/* KREMLAS · Möblierung: SpatialTimber-Furnisher (Bauhaus-InfAU, github.com/Bauhaus-InfAU/SpatialTimber-Furnisher) als Bündel; Quelle und Stand in QUELLE.md. */" },
  footer: { js: "if(typeof module==='object'&&module.exports)module.exports=KremlasMoebel;" }, logLevel: "info" });
