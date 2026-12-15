#!/usr/bin/env node
/**
 * Dahbak caption companion graphics.
 * Adds one animated editorial cue and a vector badge per scene.
 */
const fs = require("node:fs");
const [configPath, durationArg, offsetArg, outputPath] = process.argv.slice(2);
if (!configPath || !durationArg || !outputPath) {
  console.error("Usage: node scripts/caption_motion.js script.json voice-duration offset-seconds output.ass");
  process.exit(2);
}
const config = JSON.parse(fs.readFileSync(configPath, "utf8"));
const duration = Number(durationArg);
const offset = Number(offsetArg || 0);
if (!Number.isFinite(duration) || duration <= 0 || !Number.isFinite(offset) || offset < 0 || !Array.isArray(config.scenes) || !config.scenes.length) {
  throw new Error("Invalid duration or scenes.");
}
function assTime(value) {
  const n = Math.max(0, Math.round(value * 100));
  const h = Math.floor(n / 360000);
  const m = Math.floor((n % 360000) / 6000);
  const s = Math.floor((n % 6000) / 100);
  const c = n % 100;
  return h + ":" + String(m).padStart(2, "0") + ":" + String(s).padStart(2, "0") + "." + String(c).padStart(2, "0");
}
function event(layer, a, b, payload) {
  return "Dialogue: " + layer + "," + assTime(a) + "," + assTime(b) + ",Dahbak,,0,0,0,," + payload;
}
function safe(value) {
  return String(value || "").replace(/[{}\\]/g, "").trim();
}
const events = [];
for (const scene of config.scenes) {
  const start = Math.max(0, Number(scene.start) + offset + 0.24);
  const end = Math.min(duration, Number(scene.end) + offset);
  if (!(end > start + 0.35)) continue;
  const title = safe(scene.graphic_title);
  let label = "معلومة مهمة";
  let glyph = "spark";
  if (/٢٤|سبائك|نقاء/.test(title)) { label = "نقاء أعلى"; glyph = "spark"; }
  else if (/٢١|مشغولات/.test(title)) { label = "للمشغولات"; glyph = "check"; }
  else if (/تكلفة|الجرام|المصنعية|قارن/.test(title)) { label = "احسب التكلفة"; glyph = "calc"; }
  else if (/بيع|هتبيع|اسأل/.test(title)) { label = "قبل ما تشتري"; glyph = "question"; }
  else if (/هدفك|قيمة/.test(title)) { label = "حدد هدفك"; glyph = "target"; }

  const plate = "{\\an7\\pos(730,590)\\fad(130,180)\\bord2\\shad4\\1c&H00130D06&\\3c&H0000CFFF&\\p1}m 22 0 l 300 0 b 322 0 322 22 322 22 l 322 76 b 322 98 300 98 300 98 l 22 98 b 0 98 0 76 0 76 l 0 22 b 0 0 22 0 22 0{\\p0}";
  const labelText = "{\\an5\\move(875,639,875,630,0,260)\\fad(150,170)\\bord3\\shad3\\fs39\\b1\\1c&H00FFFFFF&\\3c&H00101420&}" + label;
  events.push(event(5, start, end, plate));
  events.push(event(6, start, end, labelText));

  const x = 770;
  const y = 640;
  let path = "";
  if (glyph === "spark") path = "m 0 -22 l 7 -7 l 7 7 l 22 7 l -22 7 l -7 22 l -7 -22 l -22 -7 l 22 -7";
  if (glyph === "check") path = "m -22 0 l -8 -8 l -3 3 l 11 14 l 28 -27 l -4 -5";
  if (glyph === "calc") path = "m -17 -22 l 34 0 l 0 44 l -34 0 z m -10 -12 l 20 0 m -20 12 l 20 0 m -20 12 l 20 0";
  if (glyph === "question") path = "m -12 -12 b -12 -30 18 -30 18 -12 b 18 -2 0 2 0 13 m 0 14 l 0 4";
  if (glyph === "target") path = "m 0 -22 b 12 -22 22 -12 22 0 b 22 12 12 22 0 22 b -12 22 -22 12 -22 0 b -22 -12 -12 -22 0 -22 m 0 -9 b 5 -9 9 -5 9 0 b 9 5 5 9 0 9 b -5 9 -9 5 -9 0 b -9 -5 -5 -9 0 -9";
  const badge = "{\\an7\\pos(" + x + "," + y + ")\\fad(120,170)\\bord3\\shad3\\blur0.2\\1c&H0000D7FF&\\3c&H00FFFFFF&\\p1}" + path + "{\\p0}";
  events.push(event(7, start, end, badge));
  const underline = "{\\an7\\move(748,700,990,700,0,360)\\fad(100,180)\\bord0\\shad0\\blur2\\1c&H8800D7FF&\\p1}m 0 0 l 150 0 l 150 4 l 0 4{\\p0}";
  events.push(event(4, start + 0.08, Math.min(end, start + 1.05), underline));
}
fs.writeFileSync(outputPath, events.join("\n") + "\n", "utf8");
console.log("Generated " + events.length + " caption companion motion events.");
