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

// Removed scene counter and top progress rail for a cleaner mobile-first frame.

// Consistent, discreet Dahbak brand signature in the safe upper-left area.
scenes.forEach((scene) => {
  const start = Math.max(0, Number(scene.start) + 1.0);
  const end = Math.min(duration, Number(scene.end));
  const brandPlate = "{\\an7\\pos(72,150)\\fad(180,180)\\bord1\\shad3\\1c&H66120D08&\\3c&H7700CFFF&\\p1}m 14 0 l 118 0 b 132 0 132 42 118 42 l 14 42 b 0 42 0 0 14 0{\\p0}";
  const brandText = "{\\an5\\pos(138,171)\\fad(200,180)\\bord3\\shad3\\fs25\\b1\\1c&H0000D7FF&\\3c&H00101420&}دهبك";
  events.push(event(1, start, end, brandPlate));
  events.push(event(2, start, end, brandText));
});

// Opening comparison beat: two premium gold-edged karat plates enter and settle.
// This is a visual hook only; the approved narration and timing remain untouched.
if (scenes.length && Number(scenes[0].start) === 0) {
  const from = 0.22, to = Math.min(duration, 2.65);
  const plate = (x, y) => "{\\an7\\move(" + (x+24) + "," + y + "," + x + "," + y + ",0,420)\\fad(120,180)\\bord3\\shad5\\blur0.4\\1c&H00140E08&\\3c&H0000CFFF&\\p1}m 22 0 l 178 0 b 200 0 200 76 178 76 l 22 76 b 0 76 0 0 22 0{\\p0}";
  const leftPlate = plate(300, 675);
  const rightPlate = plate(580, 675);
  const leftLabel = "{\\an5\\move(424,713,400,713,0,420)\\fad(180,160)\\bord4\\shad4\\fs48\\b1\\1c&H0000D7FF&\\3c&H00101420&}24K";
  const rightLabel = "{\\an5\\move(656,713,680,713,0,420)\\fad(180,160)\\bord4\\shad4\\fs48\\b1\\1c&H00FFFFFF&\\3c&H00101420&}21K";
  const versus = "{\\an5\\pos(540,713)\\fad(240,180)\\bord3\\shad3\\fs28\\b1\\1c&H0000CFFF&\\3c&H00101420&}VS";
  events.push(event(1, from, to, leftPlate));
  events.push(event(1, from, to, rightPlate));
  events.push(event(3, from+0.12, to, leftLabel));
  events.push(event(3, from+0.12, to, rightLabel));
  events.push(event(4, from+0.3, to, versus));
}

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


// Paragraph-specific editorial callouts: every spoken beat gets a purposeful graphic.
const addText = (layer, from, to, x, y, label, size = 44, color = "H0000D7FF") => {
  const safe = label.replace(/[{}\\]/g, "");
  const line = `{\\an5\\pos(${x},${y})\\fad(220,180)\\bord4\\shad4\\fs${size}\\b1\\1c&${color}&\\3c&H00101420&\\fscx82\\fscy82\\t(0,360,\\fscx100\\fscy100)}${safe}`;
  events.push(event(layer, from, to, line));
};
const addRail = (from, to, y, label, delay = 0) => {
  const x = 250, w = 580, h = 58;
  const back = "{\\an7\\pos(" + x + "," + y + ")\\fad(180,150)\\bord2\\shad5\\1c&H00120D08&\\3c&H0000CFFF&\\p1}m 18 0 l " + (w-18) + " 0 b " + w + " 0 " + w + " " + h + " " + (w-18) + " " + h + " l 18 " + h + " b 0 " + h + " 0 0 18 0{\\p0}";
  events.push(event(1, Math.min(to,from+delay), to, back));
  addText(3, Math.min(to,from+delay+0.1), to, 540, y+29, label, 43, "H00FFFFFF");
};
scenes.forEach((scene) => {
  const from = Math.max(0, Number(scene.start));
  const to = Math.min(duration, Number(scene.end));
  const title = String(scene.graphic_title || "");
  if (title.includes("مش كل الحالات") || title.includes("الاختيار حسب")) {
    addText(3, from+0.12, to, 540, 660, "مش كل رقم أعلى = اختيار أفضل", 43);
    addRail(from,to,790,"24K | نقاء أعلى",0.22); addRail(from,to,875,"21K | استخدام مختلف",0.48);
  } else if (title.includes("عيار ٢٤ أنقى") || title.includes("سبائك وادخار")) {
    addText(3,from+0.12,to,540,660,"نقاء الذهب الخالص",48);
    addRail(from,to,790,"سبائك 24 قيراط",0.22); addRail(from,to,875,"للاحتفاظ والادخار",0.48);
    addText(4,from+0.55,to,540,1010,"999.9",82);
  } else if (title.includes("عيار ٢١ الأشهر") || title.includes("المشغولات المصرية")) {
    addText(3,from+0.12,to,540,660,"اختيار شائع للمشغولات",46);
    addRail(from,to,790,"عيار 21 قيراط",0.22); addRail(from,to,875,"صلابة نسبية أعلى",0.48);
    addText(4,from+0.62,to,540,1010,"للاستخدام اليومي",48,"H00FFFFFF");
  } else if (title.includes("هدفك حفظ قيمة") || title.includes("احسب التكلفة")) {
    addText(3,from+0.12,to,540,660,"احسب تكلفة الشراء والبيع",48);
    addRail(from,to,790,"سعر الجرام",0.2); addRail(from,to,875,"المصنعية",0.44); addRail(from,to,960,"إعادة البيع",0.68);
  } else if (title.includes("قارن قبل") || title.includes("سعر الجرام")) {
    addText(3,from+0.12,to,540,660,"٣ عناصر لازم تقارنها",46);
    addRail(from,to,790,"سعر الجرام",0.2); addRail(from,to,875,"المصنعية أو تكلفة الشراء",0.44); addRail(from,to,960,"سعر إعادة البيع",0.68);
  } else if (title.includes("قبل ما تدفع") || title.includes("هتبيع بكام")) {
    addText(3,from+0.12,to,540,700,"السؤال الأهم قبل الشراء",44);
    addText(4,from+0.32,to,540,870,"هتبيع بكام؟",80);
  }
});

// Premium end card: a distinct 2.15-second subscribe moment after the approved narration.
// Full-screen dark-gold plate, animated CTA button, bell glyph and controlled particles.
{
  const from = Math.max(0, duration - 0.04);
  const to = duration + 3.2;
  const dim = "{\\an7\\pos(0,0)\\fad(90,120)\\bord0\\shad0\\1a&H20&\\1c&H00060402&\\p1}m 0 0 l 1080 0 l 1080 1920 l 0 1920{\\p0}";
  const frame = "{\\an7\\pos(78,390)\\fad(140,130)\\bord5\\shad8\\blur0.4\\1c&H00100A04&\\3c&H0000CFFF&\\p1}m 34 0 l 866 0 b 900 0 900 34 900 34 l 900 1090 b 900 1124 866 1124 866 1124 l 34 1124 b 0 1124 0 1090 0 1090 l 0 34 b 0 0 34 0 34 0{\\p0}";
  events.push(event(8, from, to, dim));
  events.push(event(9, from+0.05, to, frame));
  const logoGlow = "{\\an5\\pos(540,625)\\fad(180,160)\\bord12\\shad0\\blur12\\fs104\\b1\\1c&H0000BFFF&\\3c&H0000BFFF&}دهبك";
  const logo = "{\\an5\\pos(540,625)\\fad(180,160)\\bord5\\shad5\\fs104\\b1\\1c&H0000D7FF&\\3c&H00101420&}دهبك";
  const sub = "{\\an5\\pos(540,790)\\fad(220,150)\\bord4\\shad4\\fs54\\b1\\1c&H00FFFFFF&\\3c&H00101420&}خليك فاهم قبل ما تشتري";
  const button = "{\\an7\\pos(270,930)\\fad(170,140)\\bord3\\shad7\\1c&H0000BFFF&\\3c&H0000D7FF&\\p1}m 36 0 l 504 0 b 540 0 540 36 540 36 l 540 154 b 540 190 504 190 504 190 l 36 190 b 0 190 0 154 0 154 l 0 36 b 0 0 36 0 36 0{\\p0}";
  const buttonText = "{\\an5\\pos(540,1026)\\fad(220,120)\\bord5\\shad5\\fs86\\b1\\1c&H0000D7FF&\\3c&H00FFFFFF&}اشترك الآن";
  const bell = "{\\an5\\pos(540,1215)\\fad(220,140)\\bord3\\shad4\\fs43\\b1\\1c&H00FFFFFF&\\3c&H00101420&}وفعّل جرس التنبيهات";
  const footer = "{\\an5\\pos(540,1425)\\fad(240,160)\\bord4\\shad4\\fs42\\b1\\1c&H0000D7FF&\\3c&H00101420&}معلومة صح… وقرار أذكى";
  events.push(event(10, from+0.12, to, logoGlow));
  events.push(event(11, from+0.12, to, logo));
  events.push(event(10, from+0.25, to, sub));
  events.push(event(10, from+0.34, to, button));
  events.push(event(12, from+0.48, to, buttonText));
  events.push(event(11, from+0.64, to, bell));
  events.push(event(10, from+0.82, to, footer));
  // Gold dust rises behind the CTA; deterministic positions keep every render reproducible.
  for (let i=0; i<18; i++) {
    const x = 115 + ((i*137) % 850);
    const y = 1530 - ((i*83) % 820);
    const size = 5 + (i % 4) * 2;
    const particle = `{\\an7\\move(${x},${y},${x+((i%3)-1)*22},${y-100-(i%4)*24},0,1750)\\fad(260,260)\\bord0\\shad0\\blur2\\1c&H88D7FF&\\p1}m 0 0 l ${size} 0 l ${size} ${size} l 0 ${size}{\\p0}`;
    events.push(event(7, from+0.08+(i%5)*0.07, to, particle));
  }
  const shine = "{\\an7\\move(245,925,840,925,0,1250)\\fad(240,240)\\bord0\\shad0\\blur2\\1c&H55FFFFFF&\\p1}m 0 0 l 90 0 l 90 5 l 0 5{\\p0}";
  events.push(event(13, from+0.55, to, shine));
}

fs.writeFileSync(outputPath, events.join("\n") + "\n", "utf8");
console.log(`Generated ${events.length} kinetic overlay events for ${total} scenes.`);
