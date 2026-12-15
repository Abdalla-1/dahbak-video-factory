#!/usr/bin/env node
// Reusable Dahbak motion-template pack (ASS/FFmpeg, zero paid services).
// Each scene selects a template by its semantic title; all elements animate in.
const fs = require("node:fs");
const [configPath, durationArg, outputPath] = process.argv.slice(2);
if (!configPath || !durationArg || !outputPath) process.exit(2);
const config = JSON.parse(fs.readFileSync(configPath, "utf8"));
const duration = Number(durationArg), scenes = config.scenes || [];
if (!Number.isFinite(duration) || duration <= 0 || !scenes.length) throw new Error("Invalid scene config.");
const ts = v => {
  const n=Math.max(0,Math.round(v*100)), h=Math.floor(n/360000), m=Math.floor((n%360000)/6000);
  return h+":"+String(m).padStart(2,"0")+":"+String(Math.floor((n%6000)/100)).padStart(2,"0")+"."+String(n%100).padStart(2,"0");
};
const ev=(layer,a,b,p)=>"Dialogue: "+layer+","+ts(a)+","+ts(b)+",Dahbak,,0,0,0,,"+p;
const GOLD="&H0000CFFF&", LIGHT="&H88D7FF&"; // transparent amber comparison plates; avoid opaque black blocks
const rect=(x,y,w,h,color=GOLD)=>"{\\an7\\pos("+x+","+y+")\\fad(180,180)\\bord0\\shad0\\1c"+color+"\\p1}m 0 0 l "+w+" 0 l "+w+" "+h+" l 0 "+h+"{\\p0}";
const dot=(x,y)=>"{\\an7\\move("+x+","+y+","+(x+24)+","+(y-16)+",0,520)\\fad(180,240)\\bord0\\shad0\\blur1.4\\1c"+LIGHT+"\\p1}m 0 0 b 18 -12 30 12 12 22 b -8 30 -18 10 0 0{\\p0}";
const pill=(x,y,w,h)=>"{\\an7\\pos("+x+","+y+")\\fad(180,180)\\bord2\\shad3\\1c&H66321A00&\\3c"+GOLD+"\\p1}m 18 0 l "+(w-18)+" 0 b "+w+" 0 "+w+" "+h+" "+(w-18)+" "+h+" l 18 "+h+" b 0 "+h+" 0 0 18 0{\\p0}";
const line=(x,y,w,color=LIGHT)=>rect(x,y,w,5,color);
const templates = {
  compare(a,b) {
    return [ev(1,a,b,pill(165,770,335,92)),ev(1,a,b,pill(580,770,335,92)),
      ev(2,a+.15,b,line(240,890,600)),ev(2,a+.32,b,rect(532,744,16,140,GOLD))];
  },
  purity(a,b) {
    const bars=[0,1,2,3].map((n)=>ev(1,a+n*.08,b,rect(245+n*150,890,95,18,n===3?GOLD:LIGHT)));
    bars.push(ev(2,a+.2,b,rect(245,940,590,6,LIGHT)));
    return bars;
  },
  jewelry(a,b) {
    const ring=(x)=>"{\\an7\\pos("+x+",900)\\fad(180,180)\\bord5\\shad0\\blur.5\\1c&H00000000&\\3c"+GOLD+"\\p1}m 0 -62 b 34 -62 62 -34 62 0 b 62 34 34 62 0 62 b -34 62 -62 34 -62 0 b -62 -34 -34 -62 0 -62{\\p0}";
    return [ev(1,a,b,ring(430)),ev(1,a,b,ring(650)),ev(2,a+.2,b,line(300,1010,480,GOLD))];
  },
  cost(a,b) {
    return [0,1,2].map((n)=>ev(1,a+n*.12,b,pill(270,820+n*72,[470,340,540][n],26)))
      .concat([0,1,2].map((n)=>ev(2,a+.18+n*.12,b,rect(270,820+n*72,[130,220,370][n],26,GOLD))));
  },
  resale(a,b) {
    return [ev(1,a,b,rect(275,805,6,190,LIGHT)),ev(1,a,b,rect(800,805,6,190,LIGHT)),
      ev(2,a+.15,b,line(280,900,520,GOLD)),ev(2,a+.38,b,line(280,955,520,LIGHT))];
  },
  accent(a,b,x,y) { return [ev(1,a,b,dot(x,y)),ev(2,a+.12,b,line(310,1100,460,LIGHT))]; }
};
const E=[];
for(let i=0;i<scenes.length;i++){
  const s=scenes[i], a=Math.max(0,Number(s.start)), b=Math.min(duration,Number(s.end));
  const title=String(s.graphic_title||"");
  const span=Math.min(b,a+Math.max(.8,Math.min(1.6,b-a)));
  let name="accent";
  if(/٢٤|٢١|عيار/.test(title)) name="compare";
  if(/أنقى|سبائك|ادخار/.test(title)) name="purity";
  if(/مشغول|حلي|مصوغات/.test(title)) name="jewelry";
  if(/تكلف|مصنعي|الجرام|قارن/.test(title)) name="cost";
  if(/بيع|هتبيع|إعادة/.test(title)) name="resale";
  const x=160+(i*157)%720, y=520+(i%3)*145;
  E.push(...templates[name](a+.12,span,x,y));
  E.push(...templates.accent(a+.25,Math.min(b,a+1.0),x,y));
}
fs.writeFileSync(outputPath,E.join("\n")+"\n","utf8");
console.log("Dahbak reusable motion templates:",E.length,"animated elements across",scenes.length,"scenes.");
