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

// Editorial framing: slim animated gold corner strokes bracket each scene title.
scenes.forEach((scene, index) => {
  const start = Math.max(0, Number(scene.start));
  const end = Math.min(duration, Number(scene.end));
  const leftX = 112;
  const rightX = 968;
  const topY = 270;
  const lineColor = index % 2 === 0 ? "&H0000CFFF&" : "&H0000BFFF&";
  const leftStroke = `{\\an7\\move(${leftX-18},${topY},${leftX},${topY},0,360)\\fad(160,220)\\bord0\\shad0\\blur0.5\\1c${lineColor}\\p1}m 0 0 l 5 0 l 5 170 l 0 170{\\p0}`;
  const rightStroke = `{\\an7\\move(${rightX+18},${topY},${rightX},${topY},0,360)\\fad(160,220)\\bord0\\shad0\\blur0.5\\1c${lineColor}\\p1}m 0 0 l 5 0 l 5 170 l 0 170{\\p0}`;
  events.push(event(1, start, Math.min(end, start + 1.45), leftStroke));
  events.push(event(1, start, Math.min(end, start + 1.45), rightStroke));

  // Small moving highlight glides beneath the headline; photography stays still.
  const sweep = `{\\an7\\move(290,510,790,510,0,1050)\\fad(260,260)\\bord0\\shad0\\blur6\\1c&H99D7FF&\\p1}m 0 0 l 54 0 l 54 4 l 0 4{\\p0}`;
  events.push(event(3, start + 0.18, Math.min(end, start + 1.45), sweep));
});

// A quiet end-of-scene sparkle gives each cut a visual punctuation.
scenes.forEach((scene, index) => {
  const start = Math.max(0, Number(scene.start));
  const end = Math.min(duration, Number(scene.end));
  const sparkleX = 830 - (index % 3) * 170;
  const sparkleY = 610 + (index % 2) * 45;
  const sparkle = `{\\an7\\move(${sparkleX},${sparkleY},${sparkleX+32},${sparkleY-22},0,500)\\fad(120,180)\\bord0\\shad0\\blur3\\1c&H66FFFFFF&\\p1}m 0 0 l 8 -8 l 8 0 l 0 8 l -8 0{\\p0}`;
  events.push(event(2, Math.max(start, end - 0.72), end, sparkle));
});


// Scene-specific editorial callouts: animated chips and comparison rails.
const addText = (layer, from, to, x, y, label, size = 34, color = "H00FFFFFF") => {
  const safe = label.replace(/[{}\\]/g, "");
  const line = \`{\\\\an5\\\\pos(\${x},\${y})\\\\fad(220,180)\\\\bord4\\\\shad4\\\\fs\${size}\\\\b1\\\\1c&\${color}&\\\\3c&H00101420&\\\\fscx82\\\\fscy82\\\\t(0,360,\\\\fscx100\\\\fscy100)}\${safe}\`;
  events.push(event(layer, from, to, line));
};
const addRail = (from, to, y, label, delay = 0) => {
  const x = 250, w = 580;
  const back = \`{\\\\an7\\\\pos(\${x},\${y})\\\\fad(180,150)\\\\bord1\\\\shad4\\\\1c&HAA151B24&\\\\3c&H7700BFFF&\\\\p1}m 18 0 l \${w-18} 0 b \${w} 0 \${w} 58 \${w-18} 58 l 18 58 b 0 58 0 0 18 0{\\\\p0}\`;
  const fill = \`{\\\\an7\\\\move(\${x+w-22},\${y+25},\${x+18},\${y+25},0,560)\\\\fad(220,150)\\\\bord0\\\\shad0\\\\blur1\\\\1c&H0000BFFF&\\\\p1}m 0 0 l \${w-40} 0 l \${w-40} 8 l 0 8{\\\\p0}\`;
  events.push(event(1, Math.min(to, from+delay), to, back));
  events.push(event(2, Math.min(to, from+delay+0.08), Math.min(to, from+delay+0.85), fill));
  addText(3, Math.min(to, from+delay+0.1), to, 540, y+29, label, 32);
};
scenes.forEach((scene) => {
  const from = Math.max(0, Number(scene.start));
  const to = Math.min(duration, Number(scene.end));
  const title = String(scene.graphic_title || "");
  if (title.includes("عيار ٢٤ أنقى")) {
    addText(3, from+0.25, to, 540, 700, "أنقى • مناسب للسبائك والادخار", 34, "H0000D7FF");
  } else if (title.includes("عيار ٢١")) {
    addText(3, from+0.25, to, 540, 700, "أصلب نسبيًا • للمشغولات", 34, "H0000D7FF");
  } else if (title.includes("هدفك حفظ قيمة")) {
    addText(3, from+0.2, to, 540, 660, "احسب تكلفة الشراء والبيع", 36, "H0000D7FF");
    addRail(from, to, 790, "سعر الجرام", 0.35);
    addRail(from, to, 875, "المصنعية", 0.62);
    addRail(from, to, 960, "إعادة البيع", 0.89);
  } else if (title.includes("قارن قبل")) {
    addRail(from, to, 700, "سعر الجرام", 0.15);
    addRail(from, to, 805, "المصنعية", 0.38);
    addRail(from, to, 910, "سعر إعادة البيع", 0.61);
  } else if (title.includes("قبل ما تدفع")) {
    addText(3, from+0.18, to, 540, 700, "السؤال الأهم قبل الشراء", 34);
    const question = \`{\\\\an5\\\\pos(540,860)\\\\fad(180,160)\\\\bord8\\\\shad7\\\\blur1\\\\fs66\\\\b1\\\\1c&H0000D7FF&\\\\3c&H00101420&\\\\fscx78\\\\fscy78\\\\t(0,480,\\\\fscx100\\\\fscy100)}هتبيع بكام؟\`;
    events.push(event(4, from+0.38, to, question));
  }
});

fs.writeFileSync(outputPath, events.join("\n") + "\n", "utf8");
console.log(`Generated ${events.length} kinetic overlay events for ${total} scenes.`);
