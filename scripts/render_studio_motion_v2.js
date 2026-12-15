#!/usr/bin/env node
const fs=require('fs'),path=require('path'),{spawnSync}=require('child_process');
const {chromium}=require('playwright');
const {gsap}=require('gsap');
const root=process.cwd(),id=process.argv[2]||'karat-24-vs-21',base=path.join(root,'content/shorts',id),cfg=JSON.parse(fs.readFileSync(path.join(base,'script.json'),'utf8'));
const voice=path.join(base,'voice.wav'),images=path.join(base,'images'),out=path.join(root,'dist'),work=path.join(out,id+'-studio-motion-v2'),frames=path.join(work,'frames'),mp4=path.join(out,id+'-studio-motion-v2.mp4');
function run(bin,args){const r=spawnSync(bin,args,{encoding:'utf8',maxBuffer:32*1024*1024});if(r.status!==0)throw Error((r.stderr||r.stdout||bin+' failed').slice(-6000));return r.stdout.trim()}
if(!fs.existsSync(voice))throw Error('Approved voice WAV missing');for(let i=1;i<=12;i++)if(!fs.existsSync(path.join(images,'scene_'+String(i).padStart(2,'0')+'.png')))throw Error('Missing scene '+i);
fs.rmSync(work,{recursive:true,force:true});fs.mkdirSync(frames,{recursive:true});
const duration=Number(run('ffprobe',['-v','error','-show_entries','format=duration','-of','csv=p=0',voice]));
const total=duration+2.8, fps=30, count=Math.ceil(total*fps);
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 const page=await browser.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
 await page.goto('file://'+path.join(root,'scripts/studio_motion_v2.html'));
 await page.addScriptTag({path:require.resolve('gsap/dist/gsap.min.js')});
 const src=cfg.scenes.map((s,i)=>({src:'file://'+path.resolve(base,s.image),start:s.start,end:s.end,title:s.graphic_title,sub:s.graphic_subtitle,index:i}));
 const caps=cfg.captions;
 await page.evaluate(async ({src,caps,duration})=>{
  const canvas=document.querySelector('#c'),ctx=canvas.getContext('2d');window.ctx=ctx;window.W=1080;window.H=1920;
  window.photos=await Promise.all(src.map(o=>new Promise((res,rej)=>{const im=new Image();im.onload=()=>res(im);im.onerror=rej;im.src=o.src;})));
  window.scenes=src;window.captions=caps;window.voiceDuration=duration;
  window.motion={intro:0,headline:0,bar:0,caption:0,glow:0,zoom:1,card:0,cta:0,progress:0};
  window.tl=gsap.timeline({paused:true});
  window.tl.fromTo(window.motion,{intro:0,headline:0,bar:0,caption:0,glow:0,zoom:1,card:0,cta:0},{intro:1,headline:1,bar:1,caption:1,glow:1,zoom:1.055,card:1,cta:1,duration:1,ease:'power3.out'},0);
  window.renderFrame=(t)=>{
   const {intro,headline,bar,caption,glow,zoom,card,cta}=window.motion;const s=window.scenes.find(x=>t>=x.start&&t<x.end)||window.scenes[window.scenes.length-1];const i=s.index,local=Math.max(0,Math.min(1,(t-s.start)/(s.end-s.start)));
   ctx.clearRect(0,0,1080,1920);ctx.fillStyle='#08090d';ctx.fillRect(0,0,1080,1920);
   if(t<duration){const im=window.photos[i],z=1.04+0.035*Math.sin(local*Math.PI/2),sw=1080/z,sh=1920/z;ctx.save();ctx.translate(540,960);ctx.scale(z,z);ctx.drawImage(im,-540,-960,1080,1920);ctx.restore();}
   // cinematic dark gradient and controlled gold light, no camera shake
   let g=ctx.createLinearGradient(0,0,0,1920);g.addColorStop(0,'rgba(3,5,9,.70)');g.addColorStop(.28,'rgba(3,5,9,.04)');g.addColorStop(.62,'rgba(3,5,9,.04)');g.addColorStop(1,'rgba(3,5,9,.86)');ctx.fillStyle=g;ctx.fillRect(0,0,1080,1920);
   const pulse=.5+.5*Math.sin(t*1.7);const glowG=ctx.createRadialGradient(850,360,10,850,360,650);glowG.addColorStop(0,'rgba(255,190,60,'+(.18*pulse)+')');glowG.addColorStop(1,'rgba(255,190,60,0)');ctx.fillStyle=glowG;ctx.fillRect(0,0,1080,1200);
   // top brand rail
   ctx.textAlign='right';ctx.direction='rtl';ctx.font='700 42px NotoArabic, sans-serif';ctx.fillStyle='#f4c66a';ctx.fillText('دهبك',990,115);
   ctx.fillStyle='rgba(255,255,255,.45)';ctx.fillRect(90,145,900,2);ctx.fillStyle='#e6b84f';ctx.fillRect(90,145,900*Math.min(1,t/duration),4);
   // headline panel, animated entry
   const title=s.title||'معلومة عن الذهب';ctx.save();ctx.globalAlpha=Math.min(1,local*5+.12)*Math.max(.0,Math.min(1,window.motion.headline));ctx.translate(0,(1-Math.min(1,local*5))*34-(1-window.motion.headline)*24);ctx.fillStyle='rgba(5,8,13,.70)';roundRect(ctx,70,270,940,205,28);ctx.fill();ctx.strokeStyle='rgba(245,194,91,.78)';ctx.lineWidth=3;ctx.stroke();
   ctx.textAlign='center';ctx.direction='rtl';ctx.font='800 66px NotoArabic, sans-serif';ctx.shadowColor='rgba(255,190,60,.45)';ctx.shadowBlur=18;ctx.fillStyle='#fff2d1';fitText(ctx,title,540,395,850,66);ctx.restore();ctx.shadowBlur=0;
   // kinetic lower-third captions, synced to configured time ranges
   const c=window.captions.find(x=>t>=x.start&&t<x.end);if(c){ctx.save();ctx.globalAlpha=Math.min(1,(t-c.start)*8+.1, (c.end-t)*7+.1);ctx.fillStyle='rgba(3,5,9,.82)';roundRect(ctx,70,1400,940,210,30);ctx.fill();ctx.strokeStyle='rgba(243,190,80,.75)';ctx.lineWidth=3;ctx.stroke();ctx.textAlign='center';ctx.direction='rtl';ctx.font='800 62px NotoArabic,sans-serif';ctx.fillStyle='#fff';fitText(ctx,c.text,540,1525,850,62);ctx.restore();}
   // supporting context label
   if(s.sub){ctx.save();ctx.globalAlpha=Math.min(1,local*5+.1);ctx.textAlign='center';ctx.direction='rtl';ctx.font='600 34px NotoArabic,sans-serif';ctx.fillStyle='rgba(255,232,185,.92)';ctx.fillText(s.sub,540,520);ctx.restore();}
   // scene-specific motion graphic: purity bars / comparison / price math
   const is24=/٢٤|24/.test(title),is21=/٢١|21/.test(title);
   if(i===2||i===4){ctx.save();ctx.globalAlpha=.95;const y=650;drawPill(ctx,130,y,350,105,'عيار ٢٤',is24?'#f4c66a':'#f9e6bc');drawPill(ctx,600,y,350,105,'عيار ٢١','#e7b34c');ctx.fillStyle='rgba(255,255,255,.7)';ctx.font='600 28px NotoArabic,sans-serif';ctx.textAlign='center';ctx.fillText('مقارنة سريعة',540,y+160);ctx.restore();}
   if(i===6||i===7||i===8||i===9){ctx.save();ctx.globalAlpha=.95;const labels=['سعر الجرام','المصنعية','إعادة البيع'];labels.forEach((v,k)=>{const yy=720+k*118;ctx.fillStyle='rgba(5,8,13,.78)';roundRect(ctx,160,yy,760,82,18);ctx.fill();ctx.strokeStyle='rgba(239,187,81,.55)';ctx.stroke();ctx.textAlign='center';ctx.direction='rtl';ctx.font='700 38px NotoArabic,sans-serif';ctx.fillStyle='#f8d88f';ctx.fillText(v,540,yy+54);ctx.fillStyle='#e9b84e';ctx.fillRect(190,yy+72,Math.max(0,Math.min(700,(local*900)-k*130)),5);});ctx.restore();}
   // controlled animated light sweep, subtle premium studio look
   const sweep=((t*105)%1500)-250;const beam=ctx.createLinearGradient(sweep-130,0,sweep+130,0);beam.addColorStop(0,'rgba(255,220,140,0)');beam.addColorStop(.5,'rgba(255,220,140,.075)');beam.addColorStop(1,'rgba(255,220,140,0)');ctx.fillStyle=beam;ctx.fillRect(0,0,1080,1920);
   // fine gold particles move deterministically, subtle not noisy
   for(let p=0;p<18;p++){const x=(p*173+t*23)%1080,y=(p*317+t*37)%1920;ctx.globalAlpha=.12+.12*Math.sin(t+p);ctx.fillStyle='#ffd77a';ctx.beginPath();ctx.arc(x,y,1.5+(p%3),0,Math.PI*2);ctx.fill();}ctx.globalAlpha=1;
   if(t>=duration){const k=Math.min(1,(t-duration)/.55);ctx.fillStyle='rgba(3,5,9,'+(.76*k)+')';ctx.fillRect(0,0,1080,1920);ctx.textAlign='center';ctx.direction='rtl';ctx.font='900 140px NotoArabic,sans-serif';ctx.shadowColor='#e8b64d';ctx.shadowBlur=38;ctx.fillStyle='#f5ce78';ctx.fillText('دهبك',540,780);ctx.shadowBlur=0;ctx.font='800 66px NotoArabic,sans-serif';ctx.fillStyle='#fff';ctx.fillText('اشترك الآن',540,930);ctx.font='600 42px NotoArabic,sans-serif';ctx.fillStyle='#f4d38d';ctx.fillText('وفعّل جرس التنبيهات',540,1020);ctx.strokeStyle='#e9b84e';ctx.lineWidth=5;ctx.beginPath();ctx.arc(540,1130,48,0,Math.PI*2);ctx.stroke();ctx.font='54px sans-serif';ctx.fillText('♢',540,1149);}
  };
  function roundRect(c,x,y,w,h,r){c.beginPath();c.moveTo(x+r,y);c.arcTo(x+w,y,x+w,y+h,r);c.arcTo(x+w,y+h,x,y+h,r);c.arcTo(x,y+h,x,y,r);c.arcTo(x,y,x+w,y,r);c.closePath();}
  function fitText(c,txt,x,y,max,base){let z=base;c.font='800 '+z+'px NotoArabic,sans-serif';while(c.measureText(txt).width>max&&z>32){z-=2;c.font='800 '+z+'px NotoArabic,sans-serif';}c.fillText(txt,x,y);}
  function drawPill(c,x,y,w,h,txt,col){c.fillStyle='rgba(8,10,14,.86)';roundRect(c,x,y,w,h,22);c.fill();c.strokeStyle=col;c.lineWidth=4;c.stroke();c.textAlign='center';c.direction='rtl';c.font='800 44px NotoArabic,sans-serif';c.fillStyle=col;c.fillText(txt,x+w/2,y+67);}
 },{src,caps,duration});
 const canvas=page.locator('#c');
 for(let f=0;f<count;f++){const t=f/fps;await page.evaluate(t=>{const s=window.scenes.find(x=>t>=x.start&&t<x.end)||window.scenes[window.scenes.length-1];const local=Math.max(0,Math.min(1,(t-s.start)/(s.end-s.start)));window.tl.seek(Math.min(1,local*3));window.renderFrame(t)},t);await canvas.screenshot({path:path.join(frames,String(f).padStart(6,'0')+'.png')});if(f%300===0)console.log('Rendered '+f+'/'+count);}
 await browser.close();
 run('ffmpeg',['-y','-framerate',String(fps),'-i',path.join(frames,'%06d.png'),'-i',voice,'-map','0:v:0','-map','1:a:0','-t',total.toFixed(3),'-r','30','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',mp4]);
 const probe=JSON.parse(run('ffprobe',['-v','error','-show_entries','stream=codec_type,width,height,r_frame_rate:format=duration','-of','json',mp4]));
 if(!probe.streams.some(x=>x.codec_type==='video'&&x.width===1080&&x.height===1920&&x.r_frame_rate==='30/1')||!probe.streams.some(x=>x.codec_type==='audio'))throw Error('Final technical validation failed');
 console.log(JSON.stringify({output:mp4,duration:probe.format.duration,frames:count,renderer:'GSAP + Chromium Canvas + Playwright + FFmpeg',audio:'original approved WAV unchanged',scenes:src.length},null,2));
})().catch(e=>{console.error(e);process.exit(1)});
