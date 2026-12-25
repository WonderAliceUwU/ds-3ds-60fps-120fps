// Runs the page's own code with a real game file and writes the zips it makes.
//   node games3ds/ie123/notes/test_page.mjs <game file> <output folder>
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
const here = path.dirname(fileURLToPath(import.meta.url));
const html = fs.readFileSync(path.join(here, "../release/inazuma-mod-maker.html"), "utf8");
const code = html.slice(html.indexOf("const DATA"), html.indexOf("// --- end of core"));
const make = new Function(code + "; return make;")();
const [rom, out] = process.argv.slice(2), file = await fs.openAsBlob(rom);
for (const kind of ["120", "60"]) {
  const t = Date.now(), blob = await make(file, kind);
  fs.writeFileSync(path.join(out, `inazuma-mod-${kind}.zip`), Buffer.from(await blob.arrayBuffer()));
  console.log(kind, blob.size, "bytes", (Date.now() - t) / 1000, "s");
}
try { await make(new Blob([new Uint8Array(4096)]), "120"); } catch (e) { console.log("wrong file:", e.message); }
