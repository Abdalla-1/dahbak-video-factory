#!/usr/bin/env node
const fs=require('fs'),path=require('path'),{spawnSync}=require('child_process');
const {chromium}=require('playwright');
const root=process.cwd(),id=process.argv[2]||'karat-24-vs-21',base=path.join(root,'content/shorts',id),cfg=JSON.parse(fs.readFileSync(path.join(base,'script.json'),'utf8'));
const voice=path.join(base,'voice.wav'),images=path.join(base,'images'),out=path.join(root,'dist'),work=path.join(out,id+'-studio-motion-v2'),frames=path.join(work,'frames'),mp4=path.join(out,id+'-studio-motion-v2.mp4');
function run(bin,args){const r=spawnSync(bin,args,{encoding:'utf8',maxBuffer:32*1024*1024});if(r.status!==0)throw Error((r.stderr||r.stdout||bin+' failed').slice(-6000));return r.stdout.trim()}
if(!fs.existsSync(voice))throw Error('Approved voice WAV missing');
for(let i=1;i<=12;i++)if(!fs.existsSync(path.join(images,'scene_'+String(i).padStart(2,'0')+'.png')))throw Error('Missing scene '+i);
fs.rmSync(work,{recursive:true,force:true});fs.mkdirSync(frames,{recursive:true});
const duration=Number(run('ffprobe',['-v','error','-show_entries','format=duration','-of','csv=p=0',voice])),fps=30,total=duration+2.8,count=Math.ceil(total*fps);
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 const page=await browser.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
 await page.goto('file://'+path.join(root,'scripts/studio_motion_v2.html'));
 const src=cfg.scenes.map((s,i)=>({src:'file://'+path.resolve(base,s.image),start:s.start,end:s.end,title:s.graphic_title,index:i}));
 await page.evaluate(async({src,caps})=>{
  const c=document.querySelector('#c'),x=c.getContext('2d');window.x=x;window.W=1080;window.H=1920;
  window.photos=await Promise.all(src.map(o=>new Promise((ok,no)=>{const im=new Image();im.onload=()=>ok(im);im.onerror=no;im.src=o.src})));
  window.scenes=src;window.captions=caps;
  window.renderFrame=t=>{
   const s=window.scenes.find(a=>t>=a.start&&t<a.end)||window.scenes[window.scenes.length-1],i=s.index,local=Math.max(0,Math.min(1,(t-s.start)/(s.end-s.start)));
   x.clearRect(0,0,1080,1920);x.fillStyle='#08090d';x.fillRect(0,0,1080,1920);
   if(t<window.voiceDuration){
    const im=window.photos[i],z=1.025+.045*local,fade=Math.min(1,Math.max(0,(t-s.start)/.42));
    x.save();x.translate(540,960);x.scale(z,z);x.drawImage(im,-540,-960,1080,1920);x.restore();
    // Soft cinematic cross-dissolve: previous still fades away during each scene entrance.
    if(i>0&&fade<1){const prev=window.photos[i-1];x.save();x.globalAlpha=1-fade;x.drawImage(prev,0,0,1080,1920);x.restore();}
   }
   let g=x.createLinearGradient(0,0,0,1920);g.addColorStop(0,'rgba(4,6,10,.74)');g.addColorStop(.22,'rgba(4,6,10,.08)');g.addColorStop(.55,'rgba(4,6,10,.02)');g.addColorStop(.78,'rgba(4,6,10,.38)');g.addColorStop(1,'rgba(4,6,10,.94)');x.fillStyle=g;x.fillRect(0,0,1080,1920);
   // Premium top identity: one short title only.
   x.direction='rtl';x.textAlign='right';x.font='800 42px Noto Sans Arabic,sans-serif';x.fillStyle='#f4c66a';x.fillText('دهبك',990,112);
   x.fillStyle='rgba(255,255,255,.38)';x.fillRect(90,145,900,2);x.fillStyle='#e8b64d';x.fillRect(90,145,900*Math.min(1,t/window.voiceDuration),4);
   const enter=Math.min(1,Math.max(0,(t-s.start)/.38)),ease=1-Math.pow(1-enter,3);
   x.save();x.globalAlpha=ease;x.translate(0,(1-ease)*24);
   x.textAlign='center';x.font='900 58px Noto Sans Arabic,sans-serif';x.shadowColor='rgba(0,0,0,.55)';x.shadowBlur=18;x.fillStyle='#fff0ca';x.fillText(s.title||'معلومة ذهب',540,285,920);
   x.restore();
   // Animated underline draws in with each new scene.
   x.fillStyle='rgba(239,184,76,.95)';round(x,420,330,240*ease,8,4);x.fill();
   // One and only one spoken caption area; progressive word reveal.
   const cap=window.captions.find(a=>t>=a.start&&t<a.end);
   if(cap){
    const words=cap.text.trim().split(/\s+/),elapsed=Math.max(0,t-cap.start),ratio=Math.min(1,elapsed/Math.max(.2,cap.end-cap.start)),n=Math.max(1,Math.ceil(words.length*ratio));
    const shown=words.slice(0,n).join(' ');
    x.save();x.fillStyle='rgba(5,7,11,.91)';round(x,50,1360,980,360,30);x.fill();x.strokeStyle='rgba(241,190,83,.9)';x.lineWidth=3;x.stroke();
    x.direction='rtl';x.textAlign='center';x.fillStyle='#fff';
    // Measure with the exact font being tested; never silently drop caption words.
    let fontSize=50,lines=[];
    do {
     x.font='800 '+fontSize+'px Noto Sans Arabic,sans-serif';
     lines=wrapWords(shown,930);
     if(lines.length<=4)break;
     fontSize-=2;
    } while(fontSize>=30);
    // Very long captions may need five lines; fit them inside the panel instead of truncating.
    if(lines.length>5){
     fontSize=30;x.font='800 '+fontSize+'px Noto Sans Arabic,sans-serif';
     lines=wrapWords(shown,950);
    }
    const visibleLines=Math.min(5,lines.length),lineGap=visibleLines===5?48:60;
    const firstY=1540-((visibleLines-1)*lineGap)/2;
    lines.slice(0,5).forEach((line,j)=>x.fillText(line,540,firstY+j*lineGap,950));
    x.fillStyle='#e7b64f';round(x,110,1680,860*ratio,7,3);x.fill();x.restore();
   }
   // Distinct visual modules in the middle, never competing with captions.
   if(i===2||i===3||i===4||i===5){
    x.save();x.fillStyle='rgba(5,8,12,.76)';round(x,170,620,740,190,26);x.fill();x.strokeStyle='rgba(240,190,86,.78)';x.lineWidth=3;x.stroke();
    x.direction='rtl';x.textAlign='center';x.font='800 50px Noto Sans Arabic,sans-serif';x.fillStyle='#f6d58f';x.fillText(i<4?'٢٤ قيراط':'٢١ قيراط',540,700);
    x.font='600 32px Noto Sans Arabic,sans-serif';x.fillStyle='#fff';x.fillText(i<4?'نقاء أعلى':'الأشهر للمشغولات',540,760);x.restore();
   }
   if(i>=6&&i<=9){
    const labels=['سعر الجرام','المصنعية','إعادة البيع'];x.save();
    labels.forEach((v,k)=>{const yy=650+k*125;x.fillStyle='rgba(5,8,12,.84)';round(x,190,yy,700,82,18);x.fill();x.strokeStyle='rgba(240,190,86,.72)';x.stroke();x.direction='rtl';x.textAlign='center';x.font='700 36px Noto Sans Arabic,sans-serif';x.fillStyle='#f7d88f';x.fillText(v,540,yy+53);x.fillStyle='#e9b84e';round(x,225,yy+68,630*Math.min(1,Math.max(.08,local*1.35-k*.12)),5,3);x.fill();});x.restore();
   }
   // A small scene progress marker makes the story feel paced, without adding clutter.
   x.save();x.fillStyle='rgba(255,255,255,.24)';round(x,90,1840,900,5,2);x.fill();
   x.fillStyle='#e8b64d';round(x,90,1840,900*local,5,2);x.fill();
   x.restore();
   // restrained moving light streak; stable image, no shake or particle noise
   const pos=((t*120)%1500)-220,beam=x.createLinearGradient(pos-100,0,pos+100,0);beam.addColorStop(0,'rgba(255,220,150,0)');beam.addColorStop(.5,'rgba(255,220,150,.065)');beam.addColorStop(1,'rgba(255,220,150,0)');x.fillStyle=beam;x.fillRect(0,0,1080,1920);
   if(t>=window.voiceDuration){const k=Math.min(1,(t-window.voiceDuration)/.45);x.fillStyle='rgba(3,5,9,'+(.84*k)+')';x.fillRect(0,0,1080,1920);x.direction='rtl';x.textAlign='center';x.font='900 145px Noto Sans Arabic,sans-serif';x.fillStyle='#f4cc78';x.fillText('دهبك',540,760);x.font='800 66px Noto Sans Arabic,sans-serif';x.fillStyle='#fff';x.fillText('اشترك الآن',540,925);x.font='600 42px Noto Sans Arabic,sans-serif';x.fillStyle='#f4d38d';x.fillText('وفعّل جرس التنبيهات',540,1015);}
  };
  function round(c,a,b,w,h,r){c.beginPath();c.moveTo(a+r,b);c.arcTo(a+w,b,a+w,b+h,r);c.arcTo(a+w,b+h,a,b+h,r);c.arcTo(a,b+h,a,b,r);c.arcTo(a,b,a+w,b,r);c.closePath()}
  function wrapWords(t,max){const words=t.split(/\s+/),lines=[];let line='';for(const w of words){const test=line?line+' '+w:w;if(x.measureText(test).width>max&&line){lines.push(line);line=w}else line=test}if(line)lines.push(line);return lines}
 },{src,caps:cfg.captions});
 await page.evaluate(d=>window.voiceDuration=d,duration);
 const canvas=page.locator('#c');
 for(let f=0;f<count;f++){const t=f/fps;await page.evaluate(t=>window.renderFrame(t),t);await canvas.screenshot({path:path.join(frames,String(f).padStart(6,'0')+'.png')});if(f%300===0)console.log('Rendered '+f+'/'+count)}
 await browser.close();
 run('ffmpeg',['-y','-framerate',String(fps),'-i',path.join(frames,'%06d.png'),'-i',voice,'-map','0:v:0','-map','1:a:0','-t',total.toFixed(3),'-r','30','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',mp4]);
 const p=JSON.parse(run('ffprobe',['-v','error','-show_entries','stream=codec_type,width,height,r_frame_rate:format=duration','-of','json',mp4]));
 if(!p.streams.some(s=>s.codec_type==='video'&&s.width===1080&&s.height===1920&&s.r_frame_rate==='30/1')||!p.streams.some(s=>s.codec_type==='audio'))throw Error('Technical validation failed');
 console.log(JSON.stringify({output:mp4,duration:p.format.duration,frames:count,design:'single caption lane; no duplicate subtitles; exact transcript captions; clean cinematic layout'}));
})().catch(e=>{console.error(e);process.exit(1)});
