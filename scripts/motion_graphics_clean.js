#!/usr/bin/env node
const fs = require("node:fs");
const [configPath, durationArg, outputPath] = process.argv.slice(2);
if (!configPath || !durationArg || !outputPath) process.exit(2);
const config = JSON.parse(fs.readFileSync(configPath, "utf8"));
const duration = Number(durationArg), scenes = config.scenes || [];
if (!Number.isFinite(duration) || duration <= 0 || !scenes.length) throw new Error("Invalid scene config.");
const ts = (v) => {
  const n=Math.max(0,Math.round(v*100)), h=Math.floor(n/360000), m=Math.floor((n%360000)/6000);
  const s=Math.floor((n%6000)/100), c=n%100;
  return h+":"+String(m).padStart(2,"0")+":"+String(s).padStart(2,"0")+"."+String(c).padStart(2,"0");
};
const ev=(layer,a,b,p)=>"Dialogue: "+layer+","+ts(a)+","+ts(b)+",Dahbak,,0,0,0,,"+p;
const E=[], gold="&H0000CFFF&", pale="&H66D7FF&";
const shape=(x,y,w,h,color)=>"{\\an7\\pos("+x+","+y+")\\fad(150,180)\\bord0\\shad0\\1c"+color+"\\p1}m 0 0 l "+w+" 0 l "+w+" "+h+" l 0 "+h+"{\\p0}";
const line=(x1,y1,x2,y2,color)=>"{\\an7\\move("+x1+","+y1+","+x2+","+y2+",0,420)\\fad(130,180)\\bord0\\shad0\\blur0.4\\1c"+color+"\\p1}m 0 0 l 5 0 l 5 5 l 0 5{\\p0}";
const pill=(x,y,w,h)=>"{\\an7\\pos("+x+","+y+")\\fad(160,160)\\bord2\\shad2\\1c&H00100B05&\\3c"+gold+"\\p1}m 18 0 l "+(w-18)+" 0 b "+w+" 0 "+w+" "+h+" "+(w-18)+" "+h+" l 18 "+h+" b 0 "+h+" 0 0 18 0{\\p0}";
if (scenes.length) {
  const a=0.18,b=Math.min(duration,2.75);
  E.push(ev(1,a,b,pill(210,650,300,92)),ev(1,a,b,pill(570,650,300,92)));
  E.push(ev(2,a+0.12,b,line(245,770,835,770,pale)),ev(2,a+0.25,b,shape(520,678,40,5,pale)));
}
for (let i=0;i<scenes.length;i++) {
  const s=scenes[i], a=Math.max(0,Number(s.start)), b=Math.min(duration,Number(s.end));
  const t=String(s.graphic_title||""), span=Math.max(0.5,Math.min(1.45,b-a));
  if (/عيار ٢٤ أنقى|سبائك|ادخار/.test(t)) {
    E.push(ev(2,a+0.12,Math.min(b,a+span),shape(260,865,560,12,pale)));
    E.push(ev(2,a+0.2,Math.min(b,a+span),"{\\an7\\move(260,865,790,865,0,900)\\fad(180,180)\\bord0\\shad0\\1c"+gold+"\\p1}m 0 0 l 90 0 l 90 12 l 0 12{\\p0}"));
  } else if (/عيار ٢١|المشغولات/.test(t)) {
    const ring=(x,y)=>"{\\an7\\pos("+x+","+y+")\\fad(180,180)\\bord4\\shad0\\blur0.5\\1c&H00000000&\\3c"+gold+"\\p1}m 0 -54 b 30 -54 54 -30 54 0 b 54 30 30 54 0 54 b -30 54 -54 30 -54 0 b -54 -30 -30 -54 0 -54{\\p0}";
    E.push(ev(1,a+0.15,Math.min(b,a+span),ring(440,900)),ev(1,a+0.15,Math.min(b,a+span),ring(540,900)));
  } else if (/هدفك|احسب التكلفة|قارن|سعر الجرام|المصنعية/.test(t)) {
    [0,1,2].forEach(k=>{
      const y=850+k*74,x=300,w=[420,300,500][k];
      E.push(ev(1,a+0.12+k*0.18,Math.min(b,a+span),pill(x,y,w,22)));
      E.push(ev(2,a+0.22+k*0.18,Math.min(b,a+span),"{\\an7\\move("+x+","+y+","+(x+w-18)+","+y+",0,620)\\fad(100,160)\\bord0\\shad0\\1c"+gold+"\\p1}m 0 0 l 18 0 l 18 22 l 0 22{\\p0}"));
    });
  } else if (/بيع|هتبيع|قبل ما تدفع/.test(t)) {
    E.push(ev(2,a+0.12,Math.min(b,a+span),line(280,900,800,900,gold)),ev(2,a+0.25,Math.min(b,a+span),line(800,900,280,900,pale)));
    E.push(ev(1,a+0.12,Math.min(b,a+span),shape(270,820,5,170,pale)),ev(1,a+0.12,Math.min(b,a+span),shape(805,820,5,170,pale)));
  } else E.push(ev(1,a+0.12,Math.min(b,a+span),line(300,1030,780,1030,pale)));
  const x=190+(i*173)%700,y=540+(i%3)*150;
  E.push(ev(1,a+0.3,Math.min(b,a+0.95),"{\\an7\\move("+x+","+y+","+(x+32)+","+(y-18)+",0,650)\\fad(180,220)\\bord0\\shad0\\blur2\\1c"+pale+"\\p1}m 0 0 l 9 -4 l 9 4 l -9 4{\\p0}"));
}
fs.writeFileSync(outputPath,E.join("\n")+"\n","utf8");
console.log("Clean motion layer: "+E.length+" visual events across "+scenes.length+" scenes.");
