#!/usr/bin/env node
/**
 * Dahbak kinetic overlay generator.
 * Produces lightweight ASS motion-graphics events; FFmpeg/libass renders them
 * on top of the approved still-photo edit, keeping the camera locked.
 */
const fs = require("node:fs");

const [configPath, durationArg, outputPath] = process.argv.slice(2);
if (!configPath || !durationArg || !outputPath) {
  console.error("Usage: node scripts/motion_graphics.js script.json voice-duration output.ass");
  process.exit(2);
}
const config = JSON.parse(fs.readFileSync(configPath, "utf8"));
const duration = Number(durationArg);
const scenes = config.scenes || [];
if (!Number.isFinite(duration) || duration <= 0 || !scenes.length) {
  throw new Error("Invalid voice duration or empty scene list.");
}
const centis = (seconds) => {
  const n = Math.max(0, Math.round(seconds * 100));
  const h = Math.floor(n / 360000);
  const m = Math.floor((n % 360000) / 6000);
  const s = Math.floor((n % 6000) / 100);
  const c = n % 100;
  return `${h}:${String(m).padStart(2,"0")}:${String(s).padStart(2,"0")}.${String(c).padStart(2,"0")}`;
};
const event = (layer, start, end, text) =>
  `Dialogue: ${layer},${centis(start)},${centis(end)},Dahbak,,0,0,0,,${text}`;
const events = [];
const total = scenes.length;
const barX = 118, barY = 112, barW = 126, barH = 9, gap = 14;

// Six-part editorial progress rail, with the active segment glowing in gold.
scenes.forEach((scene, index) => {
  const start = Math.max(0, Number(scene.start));
  const end = Math.min(duration, Number(scene.end));
  const x = barX + index * (barW + gap);
  const active = `{\\an7\\pos(${x},${barY})\\bord0\\shad0\\blur2\\1c&H003D3020&\\p1}m 0 0 l ${barW} 0 l ${barW} ${barH} l 0 ${barH}{\\p0}`;
  const fill = `{\\an7\\pos(${x},${barY})\\bord0\\shad0\\blur1.4\\1c&H0000CFFF&\\p1}m 0 0 l ${barW} 0 l ${barW} ${barH} l 0 ${barH}{\\p0}`;
  events.push(event(1, start, end, active));
  events.push(event(2, start, end, fill));
  const shine = `{\\an7\\move(${x-22},${barY+4},${x+barW+22},${barY+4},0,1050)\\fad(180,250)\\bord0\\shad0\\blur5\\1c&H88FFFFFF&\\p1}m 0 0 l 34 0 l 34 3 l 0 3{\\p0}`;
  events.push(event(3, start, Math.min(end, start + 1.12), shine));
});

// A restrained corner counter reinforces sequence without competing with captions.
scenes.forEach((scene, index) => {
  const start = Math.max(0, Number(scene.start));
  const end = Math.min(duration, Number(scene.end));
  const counter = `{\\an9\\pos(958,158)\\fad(150,100)\\bord3\\shad2\\fs27\\1c&H00FFFFFF&\\3c&H00101420&}${String(index+1).padStart(2,"0")} / ${String(total).padStart(2,"0")}`;
  events.push(event(2, start, end, counter));
});

// Kinetic purity markers appear only when the narration discusses each karat.
scenes.forEach((scene) => {
  const start = Math.max(0, Number(scene.start));
  const end = Math.min(duration, Number(scene.end));
  const title = String(scene.graphic_title || "");
  const marker = title.includes("٢٤") ? "24K" : title.includes("٢١") ? "21K" : "";
  if (!marker) return;
  const pill = `{\\an5\\pos(540,565)\\fad(180,140)\\bord2\\shad3\\blur0.3\\fs44\\b1\\1c&H0000D7FF&\\3c&H00101420&\\fscx72\\fscy72\\t(0,360,\\fscx100\\fscy100)}${marker}`;
  const halo = `{\\an5\\pos(540,565)\\fad(180,140)\\bord8\\shad0\\blur10\\fs44\\1c&H0000D7FF&\\3c&H6600D7FF&}${marker}`;
  events.push(event(1, start, end, halo));
  events.push(event(2, start, end, pill));
});

// Tiny warm glints drift around the title area; all motion stays in the graphics.
scenes.forEach((scene, index) => {
  const start = Math.max(0, Number(scene.start));
  const end = Math.min(duration, Number(scene.end));
  const x = 230 + (index % 3) * 250;
  const y = 300 + (index % 2) * 190;
  const spark = `{\\an7\\move(${x},${y},${x+70},${y-28},0,900)\\fad(260,320)\\bord0\\shad0\\blur5\\1c&H99D7FF&\\p1}m 0 0 b 8 -5 13 -5 18 0 b -5 5 -10 5 -18 0{\\p0}`;
  events.push(event(1, start + 0.12, Math.min(end, start + 1.25), spark));
});

fs.writeFileSync(outputPath, events.join("\n") + "\n", "utf8");
console.log(`Generated ${events.length} kinetic overlay events for ${total} scenes.`);
