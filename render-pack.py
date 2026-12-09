"""Render the 189 public Glance banners from original, deterministic vector recipes.

Run with Pillow in a fresh output directory. System font files are not copied.
"""
import argparse
import hashlib
import json
import math
import random
import unicodedata
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# The indices refer to the original sorted public manifest, guarded below by its digest.
SCENES = {
    "coast": (36,66,72,73,94,144),
    "car": (16,74,114,119,141,181),
    "sky": (2,17,78,103,125,146,182,183),
    "city": (0,19,31,32,35,39,46,47,81,83,100,101,126,127,140,153,174,178,179,188),
    "noir": (3,4,25,37,93,104,135,136,137,152,155,168,169),
    "wild": (9,18,26,49,50,55,56,60,63,67,68,69,70,86,91,92,105,108,109,110,112,123,131,149,150,170,171,173,176,177,184,185,186),
    "fort": (1,12,20,38,43,44,48,59,61,76,77,84,87,88,95,142,148,164,165,175,180),
    "void": (5,27,29,34,40,41,42,45,62,79,82,99,132,134,138,145,147,158,159,160,161,162),
    "arcade": (6,11,13,28,57,65,85,89,90,96,113,139,157,167),
    "field": (30,51,52,53,58,64,97,106,107,128,129),
    "arena": (54,75,111,115,116,117,118,120,121,122,143,151,163,166,172,187),
    "ops": (7,8,14,15,21,22,23,24,80,98,102,124,130,133,156),
    "sea": (33,71,154),
    "robot": (10,),
}
PALETTES = {
    "coast": ("172638","f4a788"), "car": ("16273a","53bff1"), "sky": ("343f56","eacd9a"),
    "city": ("151731","d285af"), "noir": ("242634","c26f67"), "wild": ("28342e","e0ae6c"),
    "fort": ("382a35","d88d64"), "void": ("151f39","8fc7ea"), "arcade": ("252043","a4ebfb"),
    "field": ("12333c","a9e19a"), "arena": ("252740","ecaa7d"), "ops": ("322c31","da9c6a"),
    "sea": ("122f48","69cfde"), "robot": ("153751","86e4fc"),
}
OVERRIDES = {
    2:("24364d","ffc47a"),10:("17355b","a1f2ff"),12:("472839","e7a55d"),18:("343131","e3af65"),
    31:("1c3553","eddf53"),32:("312c42","ff8669"),33:("1a4361","85e2b8"),
    55:("243a32","f4ce75"),56:("17322c","c2e79f"),67:("3b3238","f6ba91"),
    68:("253c48","aceaeb"),69:("213749","b4deeb"),70:("443251","ee9e7a"),
    71:("173441","9cfff0"),72:("1b3a36","e4be73"),73:("2f2455","ffab80"),
    74:("22394e","bff3f8"),76:("33253c","ff8956"),77:("233449","9ef3d4"),
    85:("36243d","f5a6a4"),93:("29263a","e4ac6e"),100:("2e2745","fe8265"),
    101:("273149","ff6b72"),105:("263d31","d2df9b"),110:("3d3b32","e8b282"),
    119:("33304e","a8fa99"),146:("1c3d51","a4f3d6"),152:("312838","e995a4"),
    170:("283c36","ccb98d"),171:("29363a","9bcdc1"),188:("322b43","ff9798"),
}
RENDERED_AT = (192, 32)
S = 3

def rgb(hexval):
    return tuple(bytes.fromhex(hexval))

def blend(a,b,t):
    t=max(0,min(1,t))
    return tuple(round(x+(y-x)*t) for x,y in zip(a,b))

def render(title, idx, kind, fonts):
    r=random.Random(int.from_bytes(hashlib.sha256(title.encode()).digest()[:8],"big"))
    sky, flare=map(rgb,OVERRIDES.get(idx,PALETTES[kind]))
    if idx not in OVERRIDES:
        sky=blend(sky,(r.randrange(15,100),r.randrange(17,81),r.randrange(24,100)),.31)
        flare=blend(flare,(r.randrange(140,255),r.randrange(103,239),r.randrange(106,255)),.28)
    noir=blend(sky,(5,8,15),.84)
    far=blend(sky,flare,.24)
    rim=blend(sky,flare,.61)
    ivory=blend(flare,(255,252,246),.86)
    center=r.uniform(137,171)
    floor=r.uniform(22,27)
    w,h=192*S,32*S
    im=Image.new('RGB',(w,h))
    ap=[]
    for yy in range(h):
        y=yy/S
        for xx in range(w):
            x=xx/S
            haze=math.exp(-((x-center)/53)**2-((y-(floor-6))/15)**2)
            hot=math.exp(-((x-center)/19)**2-((y-(floor-10))/10)**2)
            drift=.03*math.sin(x*.12+y*.3)+.018*math.sin(x*.33-y*.51)
            c=blend(noir,sky,.37+(.60*haze)+drift)
            c=blend(c,flare,.49*haze+.18*hot)
            ap.append(c)
    im.putdata(ap)
    d=ImageDraw.Draw(im)
    def xy(p): return tuple(round(v*S) for v in p)
    def poly(coords,c): d.polygon([xy(p) for p in coords],fill=c)
    def line(coords,c,width=.5): d.line([xy(p) for p in coords],fill=c,width=max(1,round(width*S)),joint='curve')
    def rect(a,c): d.rectangle(xy(a),fill=c)
    def oval(a,c): d.ellipse(xy(a),fill=c)
    def arc(a,start,end,c,width=.5): d.arc(xy(a),start,end,fill=c,width=max(1,round(width*S)))
    def ridge(floor, amp, col, jagged=False):
        phase=r.random()*4
        points=[]
        for x in range(74,195,3):
            a=math.sin(x*.048+phase)*.44+math.sin(x*.093+phase*2)*.44
            z=math.sin(x*.21+phase)*.22 + r.uniform(-.26,.26)*(1 if jagged else .3)
            points.append((x,floor-amp*(a+z+.53)))
        poly(points+[(195,36),(74,36)],col)
    def spine(x, y, s, c):
        line([(x,y),(x+s*.07,y-s*.73),(x-s*.02,y-s)],c,s*.075)
        for i in range(1,5):
            rise=i*s*.155
            spread=s*(.45-i*.066)
            for sign in (-1,1):
                line([(x,y-s*.79+rise*.6),(x+sign*spread,y-s*.83+rise),(x+sign*spread*1.23,y-s*.76+rise)],c,s*.045)
    def figure(x,y,s,variant='plain'):
        c=blend(noir,sky,.11)
        if variant=='cape':
            poly([(x-1,y-8*s),(x-11*s,y+4*s),(x-6*s,y+13*s),(x+13*s,y+12*s),(x+7*s,y)],c)
        body=[(x-6*s,y-6*s),(x-3*s,y-9*s),(x+3*s,y-9*s),(x+7*s,y-6*s),(x+9*s,y+3*s),(x+5*s,y+15*s),(x-7*s,y+15*s),(x-9*s,y+3*s)]
        poly(body,c)
        line(body[:5],blend(rim,sky,.37),.52)
        oval((x-4*s,y-15*s,x+4*s,y-7*s),c)
        arc((x-4*s,y-15*s,x+4*s,y-7*s),190,356,rim,.54)
        if variant in ('helm','visor'):
            line([(x-2.8*s,y-11.9*s),(x+2.8*s,y-11.3*s)],flare,.56)
            line([(x-6*s,y-5*s),(x-4*s,y+.9*s),(x+5*s,y+2*s)],far,.72)
        if variant=='blade':
            line([(x-8*s,y+7*s),(x+14*s,y-13*s)],noir,2*s)
            line([(x-4*s,y+3*s),(x+14*s,y-13*s)],ivory,.7*s)
            line([(x-6*s,y-1*s),(x-1*s,y+4*s)],rim,1*s)
    def car(x,y,s):
        prof=[(-25,4),(-23,-1),(-17,-3),(-10,-7),(8,-8),(16,-4),(25,-2),(29,2),(28,5),(23,7),(-19,7)]
        sh=lambda p:[(x+a*s,y+b*s) for a,b in p]
        poly(sh(prof),noir); line(sh(prof[:8]),rim,.75)
        poly(sh([(-15,-3),(-9,-6),(7,-6),(15,-3),(12,-2),(-13,-2)]),far)
        line(sh([(-23,1),(-13,1),(7,0),(24,-1)]),blend(sky,flare,.53),.8)
        line(sh([(21,1),(27,2)]),ivory,1.0)
        line(sh([(-24,1),(-20,1)]),(255,108,91),.92)
        for t in (-15,18):
            oval((x+(t-4)*s,y+3*s,x+(t+4)*s,y+10*s),noir)
            oval((x+(t-1.8)*s,y+5*s,x+(t+1.8)*s,y+8.5*s),far)
    def skyline(first=98,last=195,flo=24,old=False):
        for i in range(2):
            x=first
            while x<last:
                bw=r.uniform(3,9) if old else r.uniform(2.2,6.5)
                y=flo-r.uniform(2,13+i*4)
                col=blend(sky,noir,.24+i*.48)
                rect((x,y,x+bw,flo+2),col)
                if old:
                    poly([(x-.7,y),(x+bw*.49,y-r.uniform(2,8)),(x+bw+.8,y)],col)
                elif i==1 and r.random()<.25: line([(x+bw*.47,y),(x+bw*.47,y-3)],rim,.33)
                for yy in range(round(y+1.5),round(flo),2):
                    for xx in range(round(x+1),round(x+bw),2):
                        if r.random()<(.28 if i else .16):
                            rect((xx,yy,xx+.3,yy+.35),blend(col,flare,r.uniform(.32,.77)))
                x+=bw+r.uniform(.2,2.3)
    def sun(x,y,radius,moon=False):
        oval((x-radius,y-radius,x+radius,y+radius),blend(flare,ivory,.29))
        if moon:
            oval((x-radius*.5,y-radius*1.15,x+radius*1.13,y+radius*.52),blend(sky,flare,.26))
        elif kind=='coast':
            for yy in range(round(y+1),round(y+radius)+1,2):
                b=math.sqrt(max(0,radius**2-(yy-y)**2))
                line([(x-b,yy),(x+b,yy)],blend(sky,flare,.5),.48)
    # atmospheric flecks and soft, layered terrain
    for _ in range(82 if kind in ('void','arcade') else 33):
        x=r.uniform(82,192); y=r.uniform(0,31)
        c=blend(sky,flare,r.uniform(.19,.7))
        oval((x,y,x+r.uniform(.18,.70),y+.32),c)
    if kind in ('wild','fort','sky','car','coast','ops','sea','noir','robot'):
        if kind not in ('noir','ops'):
            sun(center+r.uniform(-4,13),floor-r.uniform(12,19),r.uniform(4,8),kind in ('wild','fort'))
        ridge(floor,7,blend(sky,flare,.25),kind in ('wild','sky'))
        ridge(floor+5,10,blend(noir,sky,.72),kind in ('wild','sky','ops'))
    if kind=='coast':
        for j in range(90):
            y=floor+r.random()*12; x=r.uniform(86,196)
            line([(x,y),(x+r.uniform(.6,9),y)],blend(sky,flare,r.uniform(.21,.65)*(1-abs(center-x)/140)),.31)
        if idx in (72,73,94):
            skyline(114,190,floor)
            for x,sy in ((129,17),(179,22),(190,27)):
                c=noir
                line([(x,32),(x-1,32-sy*.44),(x+3,32-sy)],c,1.25)
                for f in (-1,1):
                    for j in range(4):
                        xx=x+3+f*(3+j*2); y=32-sy
                        line([(x+3,y),(xx,y-2.6+j*.1),(xx+f*2.1,y-1+j*.65)],c,1 if j<2 else .67)
            if idx==73:
                figure(158,26,.69,'plain'); figure(169,28,.61,'plain')
        elif idx in (66,144): car(155,22,.83 if idx==66 else .68)
        else: figure(160,25,.82,'cape')
    elif kind=='wild':
        if idx==105:
            for x in range(113,195,8):
                yy=r.randrange(14,27)
                poly([(x-3,yy),(x+2,yy-2),(x+8,yy),(x+3,yy+2)],rim)
                poly([(x-3,yy),(x+3,yy+2),(x+3,32),(x-3,32)],far)
                rect((x+3,yy+2,x+8,32),noir)
        for x in (107,121,137,183,190): spine(x,32,r.uniform(10,25),blend(noir,sky,.25))
        if idx==105:
            for x,y,sz in [(144,14,8),(155,8,11),(168,18,5)]:
                poly([(x,y),(x+sz,y-4),(x+2*sz,y),(x+sz,y+4)],blend(rim,(77,153,78),.55))
                poly([(x,y),(x+sz,y+4),(x+sz,y+12),(x,y+8)],blend(far,(112,74,43),.6))
                poly([(x+sz,y+4),(x+2*sz,y),(x+2*sz,y+8),(x+sz,y+12)],noir)
        elif idx in (55,56):
            arc((145,3,172,29),0,359,flare,.65)
            arc((150,9,167,26),0,359,rim,.46)
            for delta in (-5,0,5): line([(160+delta,5),(157+delta*.4,17),(160+delta*.8,25)],rim,.54)
        elif idx in (67,68,123,149,173,186):
            c=blend(noir,flare,.35)
            line([(153,9),(158,11),(179,11),(184,8)],c,1.3)
            line([(157,14),(180,14)],c,.8)
            line([(160,11),(159,31)],c,1.25); line([(177,11),(178,31)],c,1.25)
            figure(170,27,.75,'blade')
        else: figure(r.uniform(146,169),26,r.uniform(.71,1.0),'blade' if idx not in (170,171) else 'cape')
    elif kind in ('fort','noir'):
        skyline(100,194,floor+2,True)
        if kind=='noir':
            for j in range(32):
                x=r.uniform(90,194); y=r.uniform(4,31)
                line([(x,y),(x-1.8,y+2.8)],blend(sky,flare,r.uniform(.17,.48)),.32)
        else:
            arc((140,0,192,40),174,352,rim,.48)
        figure(r.uniform(140,163),26,r.uniform(.70,1.08),r.choice(('cape','blade','helm')))
    elif kind in ('city','ops'):
        skyline(93,194,floor if kind=='city' else floor+3)
        horizon=r.uniform(140,173)
        for j in range(24):
            x=r.uniform(100,196); y=r.uniform(24,32)
            line([(x,y),(x+(x-horizon)*.14,y+.6)],blend(sky,flare,r.uniform(.32,.65)),.39)
        if kind=='city' and idx in (31,32,100,101,140,188):
            x=r.uniform(133,184)
            line([(x-8,2),(x-8,19),(x+9,19)],flare,.63)
            line([(x-9,3),(x-9,18)],rim,.52)
        if idx in (19,39,81,153,178,179):
            arc((128,8,195,48),167,310,rim,.89)
        figure(r.uniform(148,168),26,r.uniform(.77,1.13),'visor' if kind=='ops' or idx in (31,32,100,101,140) else 'plain')
    elif kind=='car':
        poly([(115,34),(150,21),(167,21),(201,34)],noir)
        for x in (104,116,141,178,194):
            line([(x,34),(155+(x-155)*.17,22)],rim,.60)
        for j in range(15):
            x=r.uniform(119,196); y=r.uniform(11,28)
            line([(x,y),(x+r.uniform(2,9),y-.25)],blend(sky,flare,r.uniform(.35,.76)),.45)
        car(r.uniform(151,166),r.uniform(19,22),r.uniform(.80,1.08))
    elif kind=='sky':
        for j in range(12):
            x=r.uniform(96,194); y=r.uniform(4,23)
            line([(x,y),(x+r.uniform(4,16),y+.5)],blend(sky,flare,.48),.39)
        if idx in (2,78):
            x=r.uniform(150,165)
            poly([(x-29,17),(x-4,12),(x+6,7),(x+8,9),(x+4,13),(x+26,16),(x+23,18),(x+4,17),(x+3,22),(x-1,24),(x-4,20),(x-23,20)],noir)
            line([(x-29,17),(x-4,12),(x+6,7)],rim,.71)
        else:
            figure(r.uniform(148,167),26,.75,'cape')
    elif kind in ('void','arcade','robot'):
        if kind=='robot' or idx in (5,132):
            x=center
            oval((x-14,6,x+14,28),ivory)
            oval((x-11,10,x+11,25),noir)
            oval((x-6,14,x-3,18),flare); oval((x+3,14,x+6,18),flare)
            line([(x,6),(x+2,2),(x+6,2)],rim,.7)
            oval((x+4,.4,x+8,3.4),ivory)
        elif idx==29:
            x=center+8
            for j,(cx,cy,rad) in enumerate(((x-15,22,7),(x,13,11),(x+14,8,5))):
                oval((cx-rad,cy-rad,cx+rad,cy+rad),blend(sky,flare,.36+j*.17))
                arc((cx-rad,cy-rad,cx+rad,cy+rad),185,349,ivory,.48)
                arc((cx-rad+2,cy-rad+1,cx+rad-2,cy+rad-2),15,204,far,.44)
                oval((cx-1,cy-1,cx+1,cy+1),ivory)
        elif kind=='void':
            x=center+9
            sun(x,11,10,True)
            arc((x-21,0,x+20,32),178,346,rim,.58)
            arc((x-26,5,x+24,31),4,170,rim,.54)
            if idx in (79,99,159,161):
                poly([(x-25,19),(x-3,12),(x+20,16),(x+23,19),(x+2,22),(x-16,24)],noir)
                line([(x-24,19),(x-3,12),(x+20,16)],rim,.64)
                line([(x-22,20),(x-10,20)],ivory,.8)
            else: figure(x-12,28,.71,'helm')
        else:
            for j in range(12):
                x=r.uniform(122,194); y=r.uniform(3,31); s=r.uniform(2,7)
                poly([(x-s,y),(x,y-s),(x+s,y),(x,y+s)],blend(sky,flare,r.uniform(.25,.86)))
                line([(x-s,y),(x,y-s),(x+s,y)],rim,.48)
            if idx in (11,89):
                for dx,dy in ((0,0),(7,2),(14,4)):
                    x=146+dx; y=7+dy
                    poly([(x,y),(x+9,y+1),(x+8,y+15),(x-1,y+14)],ivory)
                    oval((x+2,y+5,x+6,y+10),rim)
            elif idx in (6,85):
                figure(158,27,.78,'cape')
    elif kind in ('field','arena'):
        for side in (-1,1):
            x=center+side*23
            for j in range(4):
                line([(x+j*1.4,4),(x+j*1.4,6)],ivory,.7)
            line([(x+2,6),(x+2,24)],rim,.47)
        poly([(91,33),(136,20),(175,20),(194,33)],blend(sky,flare,.27))
        for z in (0,1,2):
            line([(113-z*6,23+z*4),(193,23+z*4)],rim,.45)
        if idx in (115,116,117,118):
            x=170
            oval((x-7,8,x+7,22),blend(flare,(233,109,49),.67))
            arc((x-6,7,x+3,22),260,115,noir,.55)
            line([(x-6,12),(x,13),(x+6,19)],noir,.6)
            line([(181,22),(192,22)],ivory,1)
        elif idx in (120,121,122):
            oval((164,21,177,25),noir)
            arc((164,20,177,24),187,345,ivory,.45)
            line([(151,29),(159,26),(177,8)],rim,1.1)
        elif idx in (128,129):
            line([(167,10),(167,26)],ivory,.6)
            poly([(167,10),(181,13),(167,17)],flare)
            oval((150,25,153,28),ivory)
        elif idx in (106,107):
            poly([(154,24),(165,17),(177,24),(165,30)],rim)
            oval((163,15,171,23),ivory)
            arc((162,15,169,22),270,75,sky,.55)
        else: figure(r.uniform(147,166),26,.84,'helm' if kind=='field' else 'plain')
    elif kind=='sea':
        for j in range(65):
            x=r.uniform(102,191); y=r.uniform(floor-2,32)
            line([(x,y),(x+r.uniform(1,7),y+.23)],blend(sky,flare,r.uniform(.2,.72)),.48)
        if idx==154:
            poly([(130,23),(181,23),(173,29),(143,28)],noir)
            line([(155,24),(155,4),(169,23)],rim,.7)
            poly([(155,5),(157,20),(173,22)],ivory)
        elif idx==71:
            poly([(140,30),(146,19),(145,10),(153,13),(156,7),(162,10),(171,8),(170,15),(165,18),(174,29)],noir)
            line([(145,22),(145,10),(153,13),(156,7),(162,10)],rim,.8)
            line([(164,12),(169,11)],ivory,.6)
        else:
            figure(157,23,.98,'helm')
            for j in range(12):
                x=r.uniform(163,193); y=r.uniform(1,20); s=r.uniform(.4,1.4)
                arc((x,y,x+s,y+s),0,355,rim,.28)
    # Tiny specular flecks, atmosphere and vignette on the art, then a soft title field.
    glow=Image.new('L',(w,h)); gd=ImageDraw.Draw(glow)
    gd.ellipse(xy((center-10,9,center+12,19)),fill=104)
    glow=glow.filter(ImageFilter.GaussianBlur(8*S))
    im=Image.composite(Image.new('RGB',(w,h),flare),im,glow)
    grade=Image.new('L',(w,h))
    grade.putdata([round(255*min(.95,.76/(1+math.exp((x/S-104)/9))+.15*(abs(y/S-15)/17)**2+.08*((x/S-102)/102)**4)) for y in range(h) for x in range(w)])
    im=Image.composite(Image.new('RGB',(w,h),noir),im,grade)
    d=ImageDraw.Draw(im)
    font=fonts['serif' if kind in ('wild','fort','noir') else 'italic' if kind in ('car','field','arena') else 'sans']
    display=unicodedata.normalize('NFC',title).upper().replace('’',"'").replace('—','–')
    if idx==73: display='GRAND THEFT AUTO VI'
    words=display.split()
    maxw=112*S
    def measure(ft,s):return d.textlength(s,font=ft)
    trial=ImageFont.truetype(font,14*S)
    lines=[display]
    if measure(trial,display)>maxw and len(words)>1:
        opts=[(' '.join(words[:i]).rstrip(' :–-'),' '.join(words[i:])) for i in range(1,len(words))]
        lines=list(min(opts,key=lambda a:max(measure(trial,s) for s in a)+abs(measure(trial,a[0])-measure(trial,a[1]))*.12))
    size=(16.4 if len(lines)==1 else 13.3)*S
    start=round(size)
    for size in range(start,7*S-1,-1):
        ft=ImageFont.truetype(font,size)
        if max(measure(ft,s) for s in lines)<=maxw: break
    glyphs=Image.new('L',(int(max(measure(ft,s) for s in lines)+5*S),32*S))
    g=ImageDraw.Draw(glyphs)
    spacing=(size/S+1.25)*S
    for i,l in enumerate(lines):
        y=16*S+(i-(len(lines)-1)/2)*spacing
        g.text((2*S,round(y)),l,anchor='lm',font=ft,fill=255)
    shadow=Image.new('L',(w,h))
    shadow.paste(glyphs,(4*S+1,1*S))
    im=Image.composite(Image.new('RGB',(w,h),noir),im,shadow.filter(ImageFilter.GaussianBlur(.5*S)))
    foreground=Image.new('RGB',(w,h)); fd=ImageDraw.Draw(foreground)
    for y in range(h):
        fd.line((0,y,w,y),fill=blend((254,251,245),blend(ivory,flare,.38 if idx==73 else .08),y/h))
    mask=Image.new('L',(w,h)); mask.paste(glyphs,(4*S,0))
    im=Image.composite(foreground,im,mask)
    im=im.resize(RENDERED_AT,Image.Resampling.LANCZOS)
    return im.filter(ImageFilter.UnsharpMask(radius=.42,percent=76,threshold=2))

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--manifest',type=Path,required=True)
    p.add_argument('--only',nargs='*',help='Optional list of exact PNG names for a review render.')
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--sans',default='/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf')
    p.add_argument('--serif',default='/System/Library/Fonts/Supplemental/Georgia Bold.ttf')
    p.add_argument('--italic',default='/System/Library/Fonts/Supplemental/Arial Narrow Bold Italic.ttf')
    args=p.parse_args()
    manifest=args.manifest.read_bytes()
    games=json.loads(manifest)['games']
    assert hashlib.sha256('\n'.join(i['file'] for i in games).encode()).hexdigest()==MANIFEST_ORDER, 'Unexpected banner order; update the keyed recipes before rendering'
    kinds={i:k for k,indices in SCENES.items() for i in indices}
    assert sorted(kinds)==list(range(189)) and sum(map(len,SCENES.values()))==189, set(range(189))-kinds.keys()
    args.output.mkdir(parents=True,exist_ok=True)
    fonts={k:getattr(args,k) for k in ('sans','serif','italic')}
    for i,game in enumerate(games):
        if args.only and game['file'] not in args.only: continue
        path=args.output/game['file']
        assert path.parent==args.output and path.suffix=='.png'
        render(game['title'],i,kinds[i],fonts).save(path,optimize=True)
    print(f'Rendered {len(args.only) if args.only else len(games)} public illustrations.')

if __name__=='__main__':
    MANIFEST_ORDER='25ac07e3d16a1b71a420d4afd1fd3f4ccc06a15d24de8dec100b0eb6cc28ba18'
    main()
