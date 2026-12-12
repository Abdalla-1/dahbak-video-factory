#!/usr/bin/env python3
"""Build a vertical Egyptian-Arabic Short with per-line TTS, timed captions and illustrated gold scenes."""
import json, math, subprocess, sys, re, asyncio
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
ID_RE=re.compile(r"^[a-zA-Z0-9_-]{1,40}$")
W,H=1080,1920
BG=(12,20,29); GOLD=(239,184,55); PALE=(255,226,151); WHITE=(255,255,255)

def cmd(args):
    subprocess.run(args,check=True)

def probe(path):
    p=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(path)],check=True,text=True,capture_output=True)
    return float(p.stdout.strip())

def font(size, bold=False):
    choices=[
      "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf" if bold else "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
      "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    for p in choices:
        if Path(p).exists(): return ImageFont.truetype(p,size)
    return ImageFont.load_default()

def draw_scene(path, kind, caption, idx):
    im=Image.new("RGB",(W,H),BG); px=im.load()
    # restrained vertical navy-to-charcoal gradient
    for y in range(H):
        t=y/(H-1)
        c=tuple(int(BG[k]*(1-t)+(24,37,49)[k]*t) for k in range(3))
        for x in range(W): px[x,y]=c
    d=ImageDraw.Draw(im,"RGBA")
    # subtle halo and rings
    d.ellipse((160,280,920,1040),fill=(239,184,55,13),outline=(239,184,55,45),width=5)
    d.ellipse((230,350,850,970),outline=(255,226,151,35),width=3)
    if kind=="bar":
        d.polygon([(250,670),(690,590),(850,760),(410,850)],fill=(185,126,25,255),outline=PALE)
        d.polygon([(250,670),(410,850),(410,1030),(250,850)],fill=(132,85,18,255),outline=PALE)
        d.polygon([(410,850),(850,760),(850,940),(410,1030)],fill=(225,166,43,255),outline=PALE)
        d.line((330,720,690,650),fill=(255,226,151,220),width=10)
        d.text((535,865),"24K",font=font(90,True),fill=(255,242,205,255),anchor="mm")
    elif kind=="jewelry":
        # necklace and ring illustration
        d.arc((280,450,800,1050),10,170,fill=GOLD,width=24)
        for a in range(200,341,10):
            x=540+250*math.cos(math.radians(a)); y=750+250*math.sin(math.radians(a))
            d.ellipse((x-9,y-9,x+9,y+9),fill=PALE)
        d.ellipse((455,830,625,1000),outline=GOLD,width=32)
        d.ellipse((495,785,585,875),fill=PALE,outline=WHITE,width=8)
    elif kind=="scale":
        d.line((540,520,540,1050),fill=PALE,width=26)
        d.line((330,650,750,650),fill=GOLD,width=24)
        d.line((400,650,330,920),fill=PALE,width=12); d.line((680,650,750,920),fill=PALE,width=12)
        d.arc((230,820,430,1010),0,180,fill=GOLD,width=22)
        d.arc((650,820,850,1010),0,180,fill=GOLD,width=22)
        d.line((410,1050,670,1050),fill=PALE,width=26)
        d.line((450,1100,630,1100),fill=GOLD,width=18)
    elif kind=="coins":
        for x,y,r in [(400,760,150),(650,700,170),(520,960,180)]:
            d.ellipse((x-r,y-r,x+r,y+r),fill=(180,119,18,255),outline=PALE,width=18)
            d.ellipse((x-r+25,y-r+25,x+r-25,y+r-25),outline=(255,226,151,255),width=10)
            d.text((x,y),"جنيه",font=font(45,True),fill=(255,242,205,255),anchor="mm")
    else:
        # three comparison cards
        for x,label in [(210,"سعر الجرام"),(540,"المصنعية"),(870,"فرق البيع")]:
            d.rounded_rectangle((x-135,690,x+135,1010),radius=35,fill=(239,184,55,28),outline=GOLD,width=8)
            d.ellipse((x-55,745,x+55,855),outline=PALE,width=12)
            d.text((x,925),label,font=font(34,True),fill=WHITE,anchor="mm")
    # bottom caption panel
    d.rounded_rectangle((65,1320,1015,1690),radius=48,fill=(3,8,13,218),outline=(239,184,55,220),width=5)
    f=font( sixty:=62, True)
    # wrap Arabic caption to fit; direction=rtl shapes Arabic on RAQM-enabled Pillow
    words=caption.split(); lines=[]; line=""
    for word in words:
        trial=(line+" "+word).strip()
        box=d.textbbox((0,0),trial,font=f,direction="rtl")
        if box[2]-box[0] > 850 and line:
            lines.append(line); line=word
        else: line=trial
    if line: lines.append(line)
    if len(lines)>3:
        f=font(52,True)
    line_h=95; total=len(lines)*line_h; y=1505-total//2
    for line in lines:
        d.text((540,y),line,font=f,fill=WHITE,anchor="mm",direction="rtl",stroke_width=1,stroke_fill=(0,0,0,180))
        y+=line_h
    d.rounded_rectangle((470,1750,610,1765),radius=8,fill=GOLD)
    im.save(path,quality=95)

async def main(short_id):
    folder=ROOT/"content"/"shorts"/short_id
    cfg=json.loads((folder/"script.json").read_text(encoding="utf-8"))
    segments=cfg.get("segments",[])
    if not segments: raise SystemExit("script.json needs a non-empty segments array.")
    import edge_tts
    voice=cfg.get("voice","ar-EG-ShakirNeural")
    work=ROOT/"dist"/short_id
    work.mkdir(parents=True,exist_ok=True)
    clips=[]; timeline=[]; elapsed=0.0
    for i,seg in enumerate(segments):
        spoken=str(seg["voice"]).strip(); caption=str(seg["caption"]).strip()
        if not spoken or not caption: raise SystemExit(f"Empty voice/caption in segment {i+1}")
        audio=work/f"voice_{i:02}.mp3"
        # Edge TTS may close websocket sessions intermittently or rate-limit bursts.
        # Retry with backoff, then try a second Egyptian Arabic voice before failing.
        voices=[voice]
        if voice != "ar-EG-SalmaNeural":
            voices.append("ar-EG-SalmaNeural")
        last_error=None
        generated=False
        for candidate in voices:
            for attempt in range(4):
                try:
                    await edge_tts.Communicate(spoken,candidate,rate="+2%").save(str(audio))
                    voice=candidate
                    generated=True
                    break
                except Exception as exc:
                    last_error=exc
                    if audio.exists():
                        audio.unlink()
                    await asyncio.sleep(2*(attempt+1))
            if generated:
                break
        if not generated:
            raise RuntimeError(f"TTS failed for segment {i+1} after retries and voice fallback: {last_error}")
        dur=probe(audio)
        still=work/f"scene_{i:02}.png"
        draw_scene(still,seg.get("scene","bar"),caption,i)
        clip=work/f"clip_{i:02}.mp4"
        # Very gentle push-in keeps illustrated scenes alive without distracting from reading.
        vf="scale=1160:2062,crop=1080:1920:x='(in_w-out_w)/2':y='(in_h-out_h)/2',zoompan=z='min(zoom+0.00035,1.035)':d=1:s=1080x1920:fps=30,format=yuv420p"
        cmd(["ffmpeg","-y","-loop","1","-i",str(still),"-i",str(audio),"-vf",vf,"-t",f"{dur:.3f}","-r","30","-c:v","libx264","-preset","veryfast","-crf","22","-c:a","aac","-b:a","160k","-shortest",str(clip)])
        clips.append(clip)
        timeline.append({"start":round(elapsed,3),"end":round(elapsed+dur,3),"caption":caption})
        elapsed+=dur
    listfile=work/"concat.txt"
    listfile.write_text("".join(f"file '{p.as_posix()}'\n" for p in clips),encoding="utf-8")
    out=ROOT/"dist"/f"{short_id}.mp4"
    cmd(["ffmpeg","-y","-f","concat","-safe","0","-i",str(listfile),"-c","copy","-movflags","+faststart",str(out)])
    (ROOT/"dist"/f"{short_id}-timing.json").write_text(json.dumps(timeline,ensure_ascii=False,indent=2),encoding="utf-8")
    print(f"Rendered {out}; {len(segments)} timed scenes; {elapsed:.2f}s; voice={voice}")

if __name__=="__main__":
    if len(sys.argv)!=2 or not ID_RE.fullmatch(sys.argv[1]): raise SystemExit("Usage: python scripts/build_short.py SHORT_ID")
    asyncio.run(main(sys.argv[1]))
