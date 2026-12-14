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


// Scene-specific editorial callouts: animated chips and comparison graphics.
const addChip = (start, end, x, y, label, delay = 0, accent = false) => {
  const width = Math.max(190, Math.min(430, 54 + [...label].length * 29));
  const left = x - width / 2;
  const bg = \`{\\\\an7\\\\pos(\${left},\${y-34})\\\\fad(180,160)\\\\bord2\\\\shad5\\\\blur0.6\\\\1c&HCC151B24&\\\\3c&H0000BFFF&\\\\p1}m 22 0 l \${width-22} 0 b \${width} 0 \${width} 68 \${width-22} 68 l 22 68 b 0 68 0 0 22 0{\\\\p0}\`;
  const txt = \`{\\\\an5\\\\pos(\${x},\${y})\\\\fad(220,150)\\\\bord3\\\\shad3\\\\fs36\\\\b1\\\\1c&\${accent ? "H0000D7FF" : "H00FFFFFF"}&\\\\3c&H00101420&\\\\fscx82\\\\fscy82\\\\t(0,360,\\\\fscx100\\\\fscy100)}\\\\u200f\${label}\`;
  events.push(event(2, Math.min(end, start + delay), end, bg));
  events.push(event(3, Math.min(end, start + delay), end, txt));
};
const addPulse = (start, end, x, y) => {
  const ring = \`{\\\\an5\\\\pos(\${x},\${y})\\\\fad(120,220)\\\\bord5\\\\shad0\\\\blur5\\\\1a&HFF&\\\\3c&H6600D7FF&\\\\p1}m 0 -42 b 24 -42 42 -24 42 0 b 42 24 24 42 0 42 b -24 42 -42 24 -42 0 b -42 -24 -24 -42 0 -42{\\\\p0}\`;
  events.push(event(1, start, Math.min(end, start + 1.1), ring));
};
scenes.forEach((scene) => {
  const start = Math.max(0, Number(scene.start));
  const end = Math.min(duration, Number(scene.end));
  const title = String(scene.graphic_title || "");
  if (title.includes("٢٤")) {
    addChip(start, end, 540, 690, "نقاء أعلى • للسبائك والادخار", 0.24, true);
    addPulse(start + 0.18, end, 540, 565);
  } else if (title.includes("٢١")) {
    addChip(start, end, 540, 690, "أصلب نسبيًا • للمشغولات", 0.22, true);
    addPulse(start + 0.18, end, 540, 565);
  } else if (title.includes("حفظ قيمة")) {
    addChip(start, end, 540, 690, "هدفك يحدد اختيارك", 0.18, true);
    addChip(start, end, 270, 815, "سعر الجرام", 0.48, false);
    addChip(start, end, 540, 815, "المصنعية", 0.76, false);
    addChip(start, end, 810, 815, "إعادة البيع", 1.04, false);
  } else if (title.includes("قارن")) {
    const rows = [
      { y: 690, label: "سعر الجرام", w: 520 },
      { y: 790, label: "المصنعية", w: 430 },
      { y: 890, label: "سعر إعادة البيع", w: 560 }
    ];
    rows.forEach((row, i) => {
      const x = 540 - row.w / 2;
      const rail = \`{\\\\an7\\\\pos(\${x},\${row.y})\\\\fad(180,140)\\\\bord1\\\\shad4\\\\1c&HAA151B24&\\\\3c&H7700BFFF&\\\\p1}m 18 0 l \${row.w-18} 0 b \${row.w} 0 \${row.w} 58 \${row.w-18} 58 l 18 58 b 0 58 0 0 18 0{\\\\p0}\`;
      const fill = \`{\\\\an7\\\\move(\${x+row.w-18},\${row.y+25},\${x+14},\${row.y+25},0,520)\\\\fad(220,160)\\\\bord0\\\\shad0\\\\blur1\\\\1c&H0000BFFF&\\\\p1}m 0 0 l \${row.w-34} 0 l \${row.w-34} 8 l 0 8{\\\\p0}\`;
      const labelText = \`{\\\\an5\\\\pos(540,\${row.y+29})\\\\fad(240,150)\\\\bord3\\\\shad3\\\\fs34\\\\b1\\\\1c&H00FFFFFF&\\\\3c&H00101420&}\\\\u200f\${row.label}\`;
      events.push(event(1, Math.min(end, start + 0.2 + i*0.22), end, rail));
      events.push(event(2, Math.min(end, start + 0.28 + i*0.22), Math.min(end, start + 1.05 + i*0.22), fill));
      events.push(event(3, Math.min(end, start + 0.25 + i*0.22), end, labelText));
    });
  } else if (title.includes("قبل ما تدفع")) {
    addChip(start, end, 540, 700, "السؤال الأهم قبل الشراء", 0.16, false);
    const question = \`{\\\\an5\\\\pos(540,850)\\\\fad(180,160)\\\\bord8\\\\shad7\\\\blur1\\\\fs66\\\\b1\\\\1c&H0000D7FF&\\\\3c&H00101420&\\\\fscx78\\\\fscy78\\\\t(0,480,\\\\fscx100\\\\fscy100)}\\\\u200fهتبيع بكام؟\`;
    events.push(event(4, Math.min(end, start + 0.38), end, question));
    addPulse(start + 0.35, end, 540, 850);
  }
});

fs.writeFileSync(outputPath, events.join("\n") + "\n", "utf8");
console.log(`Generated ${events.length} kinetic overlay events for ${total} scenes.`);
