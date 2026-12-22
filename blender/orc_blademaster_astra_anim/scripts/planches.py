"""Compose contact sheets with the system Python and Pillow, not Blender's Python."""
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
BLENDER = "/Applications/Blender.app/Contents/MacOS/Blender"
TITLES = {"rig":"Tests de l’armature", "walk":"Marche", "run":"Course",
          "light_01":"Taille montante", "light_02":"Tour et taille horizontale",
          "heavy":"Saut et frappe verticale", "combo":"Enchaînement des trois coups"}
PASSES = {"curves":"Courbes et appuis", "secondary":"Mouvements secondaires", "final":"Finitions"}
WINE, INK, PAPER = "#63242b", "#33272b", "#f2e9df"


def font(size):
    return ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf",size)


def board(key, frames, folder, regular=False):
    tests = key=="rig"
    cols = len(frames) if regular else (4 if tests else (6 if key=="combo" else 5))
    w,h = (364,364) if tests else (350,236)
    row = h*(1 if tests else 2)+44
    sheet = Image.new("RGB", (cols*w, 76+row*math.ceil(len(frames)/cols)), PAPER)
    pen = ImageDraw.Draw(sheet)
    pen.rectangle((0,0,sheet.width,75), fill=WINE)
    pen.text((22,36),TITLES[key],font=font(32),fill=PAPER,anchor="lm")
    title = PASSES[sys.argv[1]] if regular else "MAÎTRE DES LAMES"
    pen.text((sheet.width-22,36),f"ASTRA    /    {title}    +    30 I/S",font=font(21),fill=PAPER,anchor="rm")
    for i,(frame,label) in enumerate(frames):
        x,y = (i%cols)*w,76+(i//cols)*row
        pen.rectangle((x,y,x+w-1,y+row-1),fill="#fff9f1" if i%2==0 else PAPER)
        pen.rectangle((x,y,x+w-1,y+43), fill="#e2d1c4")
        caption = f"Image {frame:02d}" if regular else (label if tests else f"{frame:02d}    /    {label}")
        pen.text((x+15,y+21),caption,font=font(19),fill=INK,anchor="lm")
        for j,suffix in enumerate([""] if tests else ["_F","_P"]):
            im = Image.open(folder / f"{key}_{frame}{suffix}.png").convert("RGBA")
            box = im.getbbox()
            assert box, (key,frame,suffix)
            if not tests and (0 in box or box[2]==im.width or box[3]==im.height):
                raise ValueError(f"Cadrage coupé : {key} {frame} {suffix} {box}")
            top = y+44+j*h
            if not tests:
                pen.text((x+10,top+12), "FACE" if not j else "PROFIL",font=font(11),fill="#90665b")
                ground = top+round(.95*h)
                pen.line((x+12,ground,x+w-12,ground),fill="#c9b7a9")
                pen.line((x,top+h-1,x+w-1,top+h-1),fill="#dccbbf")
            im.thumbnail((w,h),Image.Resampling.LANCZOS)
            sheet.paste(im,(x+(w-im.width)//2,top),im)
    if regular:
        return sheet
    path = BASE/"planches"/f"{key}.png"
    sheet.save(path)
    print(path.name,sheet.size)


with tempfile.TemporaryDirectory() as temp:
    mode = sys.argv[1]
    blend = mode if mode in ("curves","secondary") else "Maitre_des_Lames_anim"
    args = [BLENDER, "-b", "--factory-startup", "--disable-autoexec", str(BASE/(blend+".blend")),
            "--python-exit-code","1","--python",str(HERE/"shoot.py"),"--",sys.argv[1],temp]
    run = subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    if run.returncode:
        raise SystemExit(run.stdout[-1800:])
    folder = Path(temp)
    rows = json.loads((folder/"poses.json").read_text())
    if mode in PASSES:
        sheets = [board(key,frames,folder,True) for key,frames in rows.items()]
        w,h = sheets[0].size
        page = Image.new("RGB",(w,h*len(sheets)),PAPER)
        for i,sheet in enumerate(sheets):
            page.paste(sheet,(0,h*i))
        page.thumbnail((2430,3000),Image.Resampling.LANCZOS)
        page.save(BASE/"planches"/(mode+".png"))
        print(mode,page.size)
    else:
        for key, frames in rows.items():
            board(key,frames,folder)
