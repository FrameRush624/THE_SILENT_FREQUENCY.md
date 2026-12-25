#!/usr/bin/env python3
"""Build zero-cost, procedural analog-horror Shorts on GitHub Actions.

No AI API, local PC, GPU, account, or paid asset is required. Visuals are
original Pillow drawings; speech uses the free eSpeak NG system package.
"""
from __future__ import annotations
import math, os, subprocess, wave
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 720, 1280
OUT = Path("dist")
FRAMES = OUT / "frames"
FPS = 24
FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

SHORTS = [
    {
        "id":"camera_09", "title":"CAMERA 09", "duration":20,
        "scenes":[
            ("BLACKWOOD RESEARCH FACILITY", "SECURITY SYSTEM // LIVE FEED", "CAM 09  |  03:16:52", "corridor"),
            ("MOTION DETECTED", "NO PERSONNEL AUTHORIZED", "CAM 09  |  03:17:00", "corridor_alert"),
            ("SUBJECT DETECTED", "FRAME COMPARISON: 1 SECOND", "CAM 09  |  03:17:01", "figure_far"),
            ("SUBJECT CLOSER", "NO DOOR OPENINGS RECORDED", "CAM 09  |  03:17:02", "figure_near"),
            ("YOU WERE NOT SUPPOSED TO SEE ME.", "SIGNAL LOST", "ARCHIVE CORRUPTED", "static"),
        ],
        "voice":"Do not look away. I can see you."
    },
    {
        "id":"the_voice", "title":"THE VOICE", "duration":20,
        "scenes":[
            ("INCOMING TRANSMISSION", "UNKNOWN FREQUENCY // 04.7 MHz", "REC 001  |  03:17", "radio"),
            ("SIGNAL FOUND", "SOURCE: BLACKWOOD FACILITY", "AUDIO RECOVERY  |  01%", "wave"),
            ("DANIEL COLE", "VOICE MATCH: 98.2%", "ARCHIVE 1998", "radio"),
            (""DON'T LET ETHAN COME HERE."", "REPEAT DETECTED", "AUDIO RECOVERY  |  02%", "wave"),
            ("THEN WHO JUST SAID HIS NAME?", "TRANSMISSION ENDED", "NO RETURN SIGNAL", "static"),
        ],
        "voice":"Don't let Ethan come here. He's listening."
    },
    {
        "id":"subject_017", "title":"SUBJECT 017", "duration":20,
        "scenes":[
            ("BLACKWOOD // CLASSIFIED", "PATIENT ARCHIVE", "BOX 17  |  1974", "file"),
            ("SUBJECT NUMBER: 017", "STATUS: SEALED", "ACCESS LEVEL: DIRECTOR", "file"),
            ("NAME: ETHAN COLE", "DATE OF BIRTH: 1997", "FILE CREATED: 1974", "file_alert"),
            ("THIS FILE IS 23 YEARS OLDER THAN HIM.", "PHOTO DATA: MISSING", "ARCHIVE ERROR", "static"),
            ("WHO WAS SUBJECT ZERO?", "DO NOT DUPLICATE", "END OF RECORD", "file"),
        ],
        "voice":"This file was created before he was born."
    },
]

def font(size, bold=False):
    path = BOLD_PATH if bold else FONT_PATH
    try: return ImageFont.truetype(path, size)
    except OSError: return ImageFont.load_default()

def centered(draw, text, y, f, fill=(220,225,225)):
    box=draw.textbbox((0,0), text, font=f)
    draw.text(((W-(box[2]-box[0]))//2,y), text, font=f, fill=fill)

def draw_scene(item, index, total):
    headline, sub, stamp, kind = item
    im=Image.new("RGB",(W,H),(5,8,10)); d=ImageDraw.Draw(im)
    # dark analog monitor background and vignette-like scanlines
    for y in range(0,H,4): d.line((0,y,W,y), fill=(9,13,15), width=1)
    d.rectangle((26,26,W-26,H-26), outline=(72,95,91), width=2)
    d.text((48,45),"BLACKWOOD // SECURITY DIVISION",font=font(18,True),fill=(119,170,153))
    d.text((48,76),stamp,font=font(16),fill=(145,160,154))
    if kind.startswith("corridor") or kind.startswith("figure"):
        # perspective corridor
        d.polygon([(190,210),(530,210),(680,1040),(40,1040)], fill=(13,19,20), outline=(75,96,87))
        d.line((190,210,40,1040),fill=(76,93,83),width=3); d.line((530,210,680,1040),fill=(76,93,83),width=3)
        d.line((360,210,360,1040),fill=(34,49,44),width=2)
        for yy in [350,520,730,970]:
            d.line((190-(yy-210)//4,yy,530+(yy-210)//4,yy),fill=(35,49,43),width=2)
        d.rectangle((305,150,415,260),outline=(75,93,83),width=3)
        d.ellipse((337,178,383,224),fill=(110,130,113))
        if kind in ("figure_far","figure_near"):
            scale=0.55 if kind=="figure_far" else 1.0
            cx=360; base=720
            rw=int(48*scale); rh=int(170*scale)
            d.ellipse((cx-rw//2,base-rh-48*scale,cx+rw//2,base-rh+5),fill=(1,2,3))
            d.polygon([(cx-rw//2,base-rh),(cx+rw//2,base-rh),(cx+int(65*scale),base),(cx-int(65*scale),base)],fill=(1,2,3))
            d.text((48,300),"UNIDENTIFIED FIGURE",font=font(17,True),fill=(200,80,70))
    elif kind.startswith("radio") or kind=="wave":
        d.rounded_rectangle((70,310,650,900),radius=18,outline=(102,137,123),width=4,fill=(9,18,17))
        centered(d,"FREQUENCY 04.7 MHz",370,font(25,True),(150,205,176))
        # waveform
        pts=[]
        for x in range(95,626,4):
            amp=45+22*math.sin(x*.035+index)
            y=610+math.sin(x*.11)*amp
            pts.append((x,int(y)))
        d.line(pts,fill=(116,221,173),width=4)
        centered(d,"SIGNAL / RECOVERED AUDIO",760,font(18),(125,158,143))
    elif kind.startswith("file"):
        d.rectangle((82,270,638,980),fill=(194,184,151),outline=(230,218,180),width=4)
        ink=(30,32,27)
        d.text((120,320),"BLACKWOOD RESEARCH",font=font(25,True),fill=ink)
        d.line((120,365,600,365),fill=ink,width=2)
        d.text((120,410),"SUBJECT RECORD / 017",font=font(22,True),fill=ink)
        d.text((120,490),"NAME: ETHAN COLE",font=font(22),fill=ink)
        d.text((120,540),"DOB: 1997",font=font(22),fill=ink)
        d.text((120,590),"CREATED: 1974",font=font(22,True),fill=(130,30,20))
        d.rectangle((120,670,390,870),outline=ink,width=3)
        d.text((145,745),"PHOTO MISSING",font=font(20),fill=ink)
        if kind=="file_alert": d.rectangle((105,395,610,635),outline=(150,25,20),width=5)
    else:
        for _ in range(120):
            import random
            random.seed(index*1000+_)
            x=random.randrange(35,W-35); y=random.randrange(120,H-80)
            c=random.randrange(45,145)
            d.line((x,y,x+random.randrange(5,80),y),fill=(c,c,c),width=2)
    # warning labels and subtitles
    if "DETECTED" in headline or "ETHAN COLE" in headline:
        d.rectangle((40,1010,W-40,1080),outline=(180,45,38),width=3)
    centered(d,headline,1100,font(27,True),(232,235,222))
    centered(d,sub,1150,font(17),(140,165,151))
    centered(d,"THE SILENT FREQUENCY",1210,font(14,True),(105,132,119))
    return im

def run(cmd):
    subprocess.run(cmd,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)

def make_ambience(path, seconds):
    rate=44100
    with wave.open(str(path),"wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
        import random
        rng=random.Random(1703)
        frames=bytearray()
        for i in range(rate*seconds):
            t=i/rate
            val=0.12*math.sin(2*math.pi*48*t)+0.035*math.sin(2*math.pi*91*t)
            val += rng.uniform(-0.025,0.025)
            if int(t*2)%7==0: val += 0.012*math.sin(2*math.pi*1100*t)
            n=max(-32767,min(32767,int(val*32767)))
            frames += int(n).to_bytes(2,"little",signed=True)
        w.writeframes(frames)

def build(short):
    name=short["id"]; folder=FRAMES/name; folder.mkdir(parents=True,exist_ok=True)
    pngs=[]
    for i,scene in enumerate(short["scenes"]):
        p=folder/f"{i:02d}.png"; draw_scene(scene,i,len(short["scenes"])).save(p); pngs.append(p)
    # 4 seconds per scene, slow digital push-in per shot
    clips=[]
    for i,p in enumerate(pngs):
        clip=folder/f"{i:02d}.mp4"
        vf=f"scale=720:1280,zoompan=z='min(zoom+0.0007,1.035)':d=96:s=720x1280:fps={FPS},format=yuv420p"
        run(["ffmpeg","-y","-loop","1","-i",str(p),"-t","4","-vf",vf,"-r",str(FPS),"-an","-c:v","libx264","-preset","ultrafast","-crf","25",str(clip)])
        clips.append(clip)
    listing=folder/"concat.txt"
    listing.write_text("".join(f"file '{p.resolve()}'\n" for p in clips),encoding="utf-8")
    silent=OUT/f"{name}_silent.mp4"
    run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(listing),"-c","copy",str(silent)])
    voice=OUT/f"{name}_voice.wav"
    subprocess.run(["espeak-ng","-s","128","-p","38","-v","en-us+m2","-w",str(voice),short["voice"]],check=True)
    ambience=OUT/f"{name}_ambience.wav"; make_ambience(ambience,short["duration"])
    final=OUT/f"{name}.mp4"
    run(["ffmpeg","-y","-i",str(silent),"-i",str(ambience),"-i",str(voice),"-filter_complex",
         "[1:a]volume=0.42[amb];[2:a]adelay=1200|1200,volume=1.8[vox];[amb][vox]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.9[a]",
         "-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","128k","-shortest","-movflags","+faststart",str(final)])
    silent.unlink(missing_ok=True); ambience.unlink(missing_ok=True); voice.unlink(missing_ok=True)
    print(f"Created {final}")

def main():
    OUT.mkdir(exist_ok=True); FRAMES.mkdir(exist_ok=True)
    for s in SHORTS: build(s)

if __name__=="__main__": main()
