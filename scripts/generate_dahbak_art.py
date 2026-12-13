#!/usr/bin/env python3
"""Create six original, scene-specific vertical gold-market illustrations."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, random

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"content/shorts/karat-24-vs-21/images"
W,H=1080,1920
GOLD=(231,183,78); PALE=(255,224,145); DARK=(12,18,28)
SCENES=[
 ("عيار ٢٤ مش دايمًا الأفضل","24","bar"),
 ("أنقى ومناسب للسبائك","٢٤","bars"),
 ("عيار ٢١ للمشغولات","٢١","jewelry"),
 ("احسب تكلفة الشراء","جنيه","scale"),
 ("واسأل هتبيع بكام","بيع","resale"),
 ("اختار حسب هدفك","دهبك","brand"),
]
def font(size,bold=False):
    candidates=[
      "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf" if bold else "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
      "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    for p in candidates:
        if Path(p).exists(): return ImageFont.truetype(p,size)
    return ImageFont.load_default()
def centered(draw,xy,text,f,fill,anchor="mm"):
    draw.text(xy,text,font=f,fill=fill,anchor=anchor,direction="rtl",language="ar")
def gold_bar(d,cx,cy,w,h,tilt=0):
    pts=[(cx-w//2,cy-h//2),(cx+w//2-28,cy-h//2),(cx+w//2,cy+h//2-22),(cx-w//2+28,cy+h//2)]
    d.polygon(pts,fill=(151,103,28),outline=PALE,width=7)
    d.polygon([(cx-w//2+18,cy-h//2+12),(cx+w//2-36,cy-h//2+12),(cx+w//2-12,cy+h//2-35),(cx-w//2+38,cy+h//2-12)],fill=(218,164,54))
    d.line((cx-w//2+55,cy-h//2+45,cx+w//2-65,cy-h//2+45),fill=(255,226,147),width=8)
    centered(d,(cx,cy+8),"FINE GOLD",font(30,True),(90,57,13))
    centered(d,(cx,cy+58),"999.9",font(27,True),(90,57,13))
def coin(d,cx,cy,r):
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(150,99,24),outline=PALE,width=12)
    d.ellipse((cx-r+18,cy-r+18,cx+r-18,cy+r-18),fill=(225,174,65),outline=(255,229,159),width=6)
    d.ellipse((cx-r+38,cy-r+38,cx+r-38,cy+r-38),outline=(174,120,34),width=5)
    centered(d,(cx,cy),"٢٤",font(max(24,r//2),True),(105,66,16))
def ring(d,cx,cy):
    d.ellipse((cx-180,cy-105,cx+180,cy+150),outline=(213,158,54),width=58)
    d.polygon([(cx-65,cy-130),(cx,cy-230),(cx+65,cy-130),(cx,cy-85)],fill=(255,221,135),outline=PALE)
    d.ellipse((cx-55,cy-210,cx+55,cy-100),fill=(255,236,185),outline=(180,127,45),width=8)
def necklace(d,cx,cy):
    pts=[]
    for i in range(61):
      a=math.pi*i/60
      pts.append((cx+280*math.cos(a),cy-100+360*math.sin(a)))
    d.line(pts,fill=(224,172,64),width=22,joint="curve")
    for x,y in pts[::4]: d.ellipse((x-9,y-9,x+9,y+9),fill=PALE)
    d.polygon([(cx-55,cy+250),(cx,cy+345),(cx+55,cy+250),(cx,cy+195)],fill=GOLD,outline=PALE)
def make(i):
    title,mark,kind=SCENES[i]
    im=Image.new("RGB",(W,H))
    pix=im.load()
    for y in range(H):
      t=y/H
      col=tuple(int(DARK[k]*(1-t)+ (31,39,51)[k]*t) for k in range(3))
      for x in range(W): pix[x,y]=col
    # layered glow, fine grain-like gold dust and a premium editorial frame
    halo=Image.new("RGBA",(W,H),(0,0,0,0)); hd=ImageDraw.Draw(halo)
    hd.ellipse((80,300,1000,1370),fill=(204,145,42,62))
    halo=halo.filter(ImageFilter.GaussianBlur(115)); im=Image.alpha_composite(im.convert("RGBA"),halo)
    d=ImageDraw.Draw(im)
    random.seed(120+i)
    for _ in range(95):
      x=random.randint(70,W-70); y=random.randint(220,H-220); r=random.choice((2,3,4,5))
      d.ellipse((x-r,y-r,x+r,y+r),fill=(218,174,91,random.randint(45,135)))
    d.rounded_rectangle((38,38,W-38,H-38),radius=44,outline=(143,111,62,190),width=3)
    d.line((100,215,W-100,215),fill=(145,111,59,125),width=2)
    centered(d,(W//2,145),"D A H B A K  •  دهبك",font(34,True),PALE)
    # visual centerpiece
    if kind=="bar": gold_bar(d,540,850,560,330)
    elif kind=="bars":
      gold_bar(d,540,760,470,270); gold_bar(d,540,1090,560,310)
    elif kind=="jewelry":
      necklace(d,540,780); ring(d,540,1110)
    elif kind=="scale":
      d.line((540,520,540,1120),fill=PALE,width=28)
      d.line((300,700,780,700),fill=GOLD,width=22)
      for x in (340,740):
        d.line((x,700,x-100,980),fill=PALE,width=9); d.line((x,700,x+100,980),fill=PALE,width=9)
        d.arc((x-110,900,x+110,1040),0,180,fill=GOLD,width=18)
      d.rounded_rectangle((360,1120,720,1185),radius=22,fill=GOLD)
      coin(d,540,890,95)
    elif kind=="resale":
      coin(d,540,790,210); d.arc((220,520,860,1160),200,335,fill=PALE,width=28)
      d.polygon([(790,1015),(880,1040),(825,950)],fill=PALE)
      centered(d,(540,1190),"سعر إعادة البيع",font(48,True),PALE)
    else:
      gold_bar(d,540,790,440,260); coin(d,330,1110,105); coin(d,750,1110,105)
    # compact scene identifier at the top; keep the lower safe area clear for timed subtitles
    d.rounded_rectangle((130,285,950,445),radius=38,fill=(10,16,26,225),outline=(210,164,75,210),width=3)
    centered(d,(540,365),title,font(47,True),(255,239,201))
    centered(d,(540,1785),"معلومة قبل ما تشتري  •  دهبك",font(28), (194,199,207))
    im.convert("RGB").save(OUT/f"scene_{i+1:02}.png",optimize=True)
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    for i in range(6): make(i)
    print("Generated six original 1080x1920 Dahbak scene illustrations.")
if __name__=="__main__": main()

