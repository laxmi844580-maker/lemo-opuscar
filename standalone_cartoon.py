import os, json, urllib.request, urllib.error, subprocess, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
out=Path("output")
out.mkdir(exist_ok=True)
tmp=Path("render_tmp")
tmp.mkdir(exist_ok=True)
key=os.environ["GEMINI_API_KEY"]
prompt="Write six short English narration sentences for a child-friendly cartoon featuring a baby elephant and lion cub. Each sentence maximum 10 words. Return only a JSON array of six strings. Topic: "+os.environ["TOPIC"][:500]
payload={"contents":[{"parts":[{"text":prompt}]}],"generationConfig":{"responseMimeType":"application/json","maxOutputTokens":1024}}
req=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-lite-latest:generateContent",data=json.dumps(payload).encode(),headers={"x-goog-api-key":key,"Content-Type":"application/json"})
try:
    with urllib.request.urlopen(req,timeout=90) as res: data=json.load(res)
except urllib.error.HTTPError as e:
    raise SystemExit(f"API stopped: HTTP {e.code}; no fallback")
parts=data["candidates"][0]["content"]["parts"]
lines=json.loads("".join(p.get("text","") for p in parts if not p.get("thought")))
if not isinstance(lines,list) or len(lines)!=6 or not all(isinstance(s,str) and 0<len(s)<=150 for s in lines):
    raise SystemExit("Invalid story")
(out/"story.json").write_text(json.dumps(lines,indent=2),encoding="utf-8")
def run(*args): subprocess.run(args,check=True)
font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",24)
def animal(d,x,y,elephant):
    c="#8aaecb" if elephant else "#f4b64e"
    if not elephant: d.ellipse((x-69,y-83,x+69,y+55),fill="#a65c29")
    d.ellipse((x-50,y+5,x+50,y+100),fill=c)
    if elephant:
        for a in [-58,28]: d.ellipse((x+a,y-65,x+a+40,y+15),fill="#a9c4dd")
    d.ellipse((x-48,y-65,x+48,y+30),fill=c)
    for a in [-19,19]: d.ellipse((x+a-5,y-31,x+a+5,y-20),fill="#202638")
    if elephant: d.rounded_rectangle((x-12,y-10,x+12,y+49),radius=12,fill=c)
    else: d.ellipse((x-10,y-12,x+10,y+1),fill="#69432b")
    for a in [-34,13]: d.rounded_rectangle((x+a,y+65,x+a+23,y+110),radius=10,fill=c)
for i,line in enumerate(lines):
    wav=tmp/f"{i}.wav"
    run("espeak-ng","-v","en-us","-s","165","-w",str(wav),"--",line)
    clip=tmp/f"{i}.mp4"
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pixel_format","rgb24","-video_size","540x960","-framerate","24","-i","-","-i",str(wav),"-vf","scale=1080:1920","-af","apad","-t","5","-c:v","libx264","-preset","fast","-pix_fmt","yuv420p","-c:a","aac",str(clip)],stdin=subprocess.PIPE)
    try:
        for f in range(120):
            im=Image.new("RGB",(540,960),"#bde6ef")
            d=ImageDraw.Draw(im)
            d.ellipse((390,65,480,155),fill="#ffe29a")
            d.rectangle((0,530,540,960),fill="#8bc879")
            for x in range(-20,570,110):
                d.rectangle((x+40,270,x+57,590),fill="#896448")
                d.ellipse((x,180,x+100,350),fill="#459e68")
            t=f/24
            animal(d,150+int(18*math.sin(t+i)),540+int(8*math.sin(t*4)),True)
            animal(d,380+int(18*math.cos(t+i)),550+int(8*math.cos(t*4)),False)
            d.rounded_rectangle((20,760,520,925),radius=18,fill="#233c36")
            words=line.split(); rows=[]; row=""
            for w in words:
                if d.textlength(row+" "+w,font=font)>460 and row: rows.append(row); row=w
                else: row=(row+" "+w).strip()
            if row: rows.append(row)
            for j,s in enumerate(rows[:5]): d.text((270,785+j*28),s,font=font,fill="white",anchor="mt")
            p.stdin.write(im.tobytes())
    finally:
        p.stdin.close()
        if p.wait()!=0: raise SystemExit("Render failed")
(tmp/"concat.txt").write_text("".join(f"file '{i}.mp4'\n" for i in range(6)))
run("ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",str(tmp/"concat.txt"),"-c","copy",str(out/"cartoon.mp4"))
run("ffprobe","-v","error","-show_format",str(out/"cartoon.mp4"))
