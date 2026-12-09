"""Reproduce the Top 100 additions. Requires Pillow. Writes to a new directory."""
import argparse
import colorsys
import hashlib
import json
import random
import re
import unicodedata
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

# Recipe, per chart occurrence: sky color, light color, terrain, scene props.
# These are generic pixel shapes drawn on the subject matter of each title.
RECIPES = """
5a317c ff9569 citadel tentacle portal
164874 b4f9ff space bot planet
6a5346 ebc983 peaks tree ring
3d3e85 b0ebd6 peaks moon witch
2c5559 ead792 woods wolf sword
584965 ffd773 citadel sail blade
882c57 ffaa6d peaks laurel fire
2448a8 fb83fc space blocks prism
67394a f7c87f woods cabin torch
622d62 ffb1e9 woods horn silk
752748 ffd66d city fist streak
33545a b1dfd7 citadel tower moon
533550 fff1e1 woods cabin crown
492761 aec7d6 cavern mouse moon
b62251 ffee75 city mask streak
554973 87e7f5 peaks knight chain
156991 bcf4dc sea diver fish
79445b eed782 citadel shield sword
353c79 f2a87e space station orbit
51397b 8eddf5 space prism wings
2d7462 ecc97d cavern rings moth
4f74a7 fee8aa peaks airship cloud
516646 ffbd76 ruins overgrowth guitar
41638b ffb878 ruins pyramid sun
2e377e ff86da city fist bolts
37436d b1d1ff peaks moon star
2e754a f8d48e woods mouse book
552a89 8bf9fd space streak core
30577d bcf3ff city blade reactors
782b49 ffd4ba city beam window
464b68 f1c272 citadel crown sword
3f5c73 ff9b7b sea bridge storm
19747c ffd368 coast palm wave
592a70 ff9f98 city console bolt
982a4d a5e6ff peaks station planet
415849 fbcb88 woods beam cabin
53353f fcb380 citadel moon whip
794943 f4d6a5 city coat snow
733477 91eaff space blocks core
7b365b ffaf8a ruins blade bolts
496757 f3b888 ruins overgrowth window
634761 ff9f71 citadel dragon moon
345f50 ffc176 peaks dragon dust
653bb3 8df4ff space bot portal
1d6379 d4f7a6 cavern well rings
684f63 e8c580 plains shield tiles
67355a ffab8f coast clock beam
a7666e ffd87c coast sail wave
693949 ff9d77 peaks axe fire
a74782 a9faff city train streak
75364d f9d798 woods mask beam
aa3966 8decff city guitar bolts
713c68 fdba6a citadel dragon frost
5681a3 fde5a0 peaks airship cloud
344d9c a6e7fc city moon clock
7c4546 ffe3a3 plains torii grass
453d7e fd987c citadel helmet blade
7a2e68 ffb778 city guitar bolts
52327b fda9f3 ruins wings star
613950 ff8a7e city torii blade
6c3549 ffad62 peaks wings fire
a25d40 ffdf96 ruins compass mountain
344968 ff9871 coast race streak
394e83 fff09d sea sail star
583495 ff79ec space orbit streak
456254 f7c980 peaks dragon wind
426641 c8f18c citadel crown wings
613978 ffe779 space eclipse storm
59412f ecab6a woods cards cabin
332ba6 72edff space grid prism
8f4841 ffd880 plains axe dust
743e56 ffe047 city beams rain
61455d f4bc7d plains torii fist
73639b f8e095 woods brush rings
54548b f5a66c peaks blade sun
3347a1 81f7ff space blocks orbit
375b82 f8d49c peaks wing cloud
4d394f f6a7aa cavern tears core
4a7956 f5e091 woods fox sword
""".strip().splitlines()

AMEND = {
    "Baldur's Gate 3": ["Baldur’s Gate III", "Baldurs Gate 3"],
    "Astro Bot": ["ASTRO BOT"],
    "Persona 5 Royal": ["P5R"],
    "Persona 3 Reload": ["P3R"],
    "Resident Evil 4": ["Resident Evil 4 Remake"],
    "Resident Evil Requiem": ["Resident Evil 9", "RE Requiem"],
    "Resident Evil 4: Separate Ways": ["RE4 Separate Ways"],
    "Ghost of Tsushima: Director's Cut": ["Ghost of Tsushima"],
    "Ratchet & Clank: Rift Apart": ["Ratchet and Clank Rift Apart"],
    "The Last of Us Part I": ["The Last of Us Part 1"],
    "The Last of Us Part II Remastered": ["The Last of Us Part 2 Remastered"],
    "Final Fantasy VII Remake Intergrade": ["Final Fantasy 7 Remake Intergrade"],
    "Final Fantasy XIV: Endwalker": ["FFXIV Endwalker"],
    "Slay The Princess - The Pristine Cut": ["Slay the Princess The Pristine Cut"],
    "Marvel's Spider-Man 2": [],
    "DOOM: The Dark Ages - Revelations": ["DOOM The Dark Ages Revelations"],
    "Guilty Gear -Strive-": ["Guilty Gear Strive"],
    "Shin Megami Tensei V: Vengeance": ["SMT V Vengeance"],
    "Uncharted: Legacy of Thieves Collection": ["Uncharted Legacy of Thieves"],
    "Disco Elysium: The Final Cut": ["Disco Elysium"],
    "The Witcher 3: Wild Hunt - Complete Edition": ["The Witcher 3 Complete Edition"],
    "Castlevania Dominus Collection": ["Castlevania: Dominus Collection"],
    "Citizen Sleeper 2: Starward Vector": ["Citizen Sleeper 2"],
    "Cyberpunk 2077: Phantom Liberty": ["Cyberpunk Phantom Liberty"],
    "Final Fantasy XVI": ["Final Fantasy 16", "FF16"],
    "Death Stranding 2: On The Beach": ["Death Stranding 2", "Death Stranding 2 On the Beach"],
    "The Nioh Collection": ["Nioh Collection"],
}

def fold(s):
    return ''.join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))

def key(s):
    return re.sub(r'[^a-z0-9]', '', fold(s).casefold())

def rgb(s): return tuple(bytes.fromhex(s))

def mix(a,b,f):
    return tuple(int(v+(w-v)*f) for v,w in zip(a,b))

def clean(s):
    return re.sub(r'[^a-z0-9]+','-', fold(s).casefold()).strip('-')

def title_lines(s, measure):
    s = fold(s).upper().replace('’', "'").replace('–','-').replace('—','-')
    s = re.sub(r'\s*-\s+', ' ', s)
    s = ' '.join(s.split())
    if measure(s) <= 120:
        return [s]
    words=s.split()
    candidates=[(words[:i],words[i:]) for i in range(1,len(words))]
    l,r=min(candidates, key=lambda v:max(measure(' '.join(w)) for w in v))
    return [' '.join(l).rstrip(':'), ' '.join(r)]

def render(game, recipe):
    title=game['title']
    sky, light, landscape, a, b = recipe.split()
    sky, light = rgb(sky), rgb(light)
    deep=(8,10,18); ink=mix(sky,deep,.8)
    r=random.Random(int.from_bytes(hashlib.sha256(title.encode()).digest()[:8]))
    image=Image.new('RGB',(192,32))
    d=ImageDraw.Draw(image)
    for y in range(32):
        d.line((0,y,191,y),fill=mix(ink,sky, .24+(.76 * (y/31)**1.8)))
    for _ in range(56):
        x,y=r.randrange(71,190),r.randrange(3,28)
        d.point((x,y),fill=mix(sky,light,r.choice((.12,.22,.4,.64))))
    def L(points,c=light,width=1): d.line(points,fill=c,width=width)
    def R(b,c=light): d.rectangle(b,fill=c)
    def E(b,c=light): d.ellipse(b,fill=c)
    def P(points,c=light): d.polygon(points,fill=c)
    def A(b,start,end,c=light,width=1): d.arc(b,start,end,fill=c,width=width)
    glow=mix(sky,light,.6); far=mix(sky,deep,.54); mid=mix(sky,deep,.35)
    if landscape in ('peaks','ruins','woods','coast','plains','cavern'):
        for z,c in enumerate((mid,far)):
            pts=[(70,29)]+[(x, r.randint(10+z*7,23+z*3)) for x in range(76,193,8)]
            P(pts+[(192,31),(70,31)],c)
    if landscape in ('city','citadel','ruins'):
        xr=range(91,190,7)
        for x in xr:
            y=r.randrange(12,26); w=r.randrange(4,7)
            R((x,y,x+w,28),far)
            if landscape=='citadel':
                for u in range(x,x+w,3): R((u,y-2,u+1,y),far)
            else:
                for _ in range(3): d.point((r.randrange(x+1,x+w),r.randrange(y+1,28)),fill=mix(sky,light,.38))
    if landscape in ('woods','cavern'):
        for x in range(100,199,11):
            y=r.randrange(15,26)
            if landscape=='woods':
                P([(x,y-6),(x-5,y+9),(x+5,y+9)],far); L([(x,y+3),(x,y+10)],mid)
            else:
                P([(x-4,0),(x+3,0),(x,y-8)],far); P([(x-5,32),(x+4,32),(x,y+2)],far)
    if landscape in ('sea','coast'):
        R((89,24,191,31),far)
        for _ in range(17):
            x,y=r.randrange(91,182),r.randrange(24,32); L([(x,y),(x+r.randrange(2,11),y)],mix(sky,light,.42))
    if landscape=='space':
        for n in range(3): A((106+n*10,4+n,210+n*9,49+n*2),180+n*26,255+n*15,mid)
    if landscape in ('plains','coast'):
        for _ in range(20):
            x,y=r.randrange(87,190),r.randrange(26,32); L([(x,y),(x+2,y-2)],mid)
    def icon(name,x,y,s=1):
        def p(seq,c=light):
            P([(x+int(i*s),y+int(j*s)) for i,j in seq],c)
        def l(seq,c=light,w=1):
            L([(x+int(i*s),y+int(j*s)) for i,j in seq],c,w)
        def q(t,c=light):
            z=(x+int(t[0]*s),y+int(t[1]*s),x+int(t[2]*s),y+int(t[3]*s)); R(z,c)
        def e(t,c=light):
            z=(x+int(t[0]*s),y+int(t[1]*s),x+int(t[2]*s),y+int(t[3]*s)); E(z,c)
        if name in {'moon','sun','planet','eclipse','core','portal','ring','rings','orbit','wheel','clock'}:
            e((-9,-9,9,9),glow)
            e((-7,-7,7,7),light)
            if name in {'moon','eclipse'}: e((-4,-9,9,4),sky if name=='moon' else far)
            if name in {'planet','orbit','rings'}:
                l([(-14,4),(-9,7),(4,3),(14,-3),(13,-6),(8,-5)],light)
                l([(-7,-2),(7,-4)],glow)
            if name in {'ring','rings','portal','clock'}:
                e((-5,-5,5,5),far)
                if name=='portal': l([(1,-7),(-2,-2),(2,1),(-2,7)],light)
                if name=='clock': l([(0,-4),(0,1),(3,3)])
            if name=='core':
                p([(0,-8),(4,-1),(0,8),(-4,-1)],ink); q((-1,-2,1,2))
        elif name in {'tree','palm','overgrowth','grass','silk','wind'}:
            l([(0,10),(-1,5),(0,-7)],glow,2)
            for i in range(5):
                j=i-3
                if name=='silk':
                    l([(j*3,-9),(j*2,-2),(-j*4,5),(-j*4,9)],glow)
                elif name=='palm':
                    l([(0,-7),(j*3,-10+abs(j)),(j*5,-4+abs(j))])
                else:
                    l([(-j,3),(-j*2,0),(-j*4,-6)],glow)
        elif name in {'sword','blade','axe','whip','chain','torch','brush','beam','beams'}:
            if name in ('beam','beams'):
                p([(-17,8),(0,-7),(17,8),(0,3)],mix(sky,light,.45))
                l([(0,-7),(-14,5)],light); q((-2,-9,2,-6))
            elif name in ('whip','chain'):
                l([(-10,7),(-5,5),(-4,-3),(2,-8),(7,-8),(11,-4),(10,0)],glow,2)
                for xx,yy in [(-8,6),(-3,1),(0,-5),(6,-8),(11,-4)]: q((xx,yy,xx+1,yy+1))
            else:
                l([(-7,9),(7,-9)],glow,3); l([(-6,6),(8,-9)],light)
                l([(-9,1),(-2,7)],sky,2)
                if name=='axe': p([(4,-10),(11,-10),(12,-4),(6,0),(4,-4)])
                if name=='torch': p([(5,-1),(2,-8),(5,-6),(7,-12),(10,-8),(9,-3)])
                if name=='brush': p([(5,-5),(6,-10),(11,-11),(10,-6)])
        elif name in {'cabin','tower','station','reactors','window','torii','well','console'}:
            if name=='torii':
                l([(-13,-7),(-10,-4),(10,-4),(13,-7)],light,2)
                q((-10,-1,10,0)); q((-7,-6,-5,10),glow); q((5,-6,7,10),glow)
            elif name=='well':
                e((-14,-7,13,7),glow); e((-11,-5,10,4),far); e((-7,-3,6,2),deep)
            elif name=='console':
                p([(-12,-8),(12,-8),(10,8),(-10,8)],glow); q((-9,-5,9,3),far)
                l([(-7,1),(-3,-2),(1,2),(7,-1)])
            elif name=='cabin':
                q((-10,-2,10,9),far); p([(-13,-3),(0,-10),(13,-3)],glow)
                q((-7,1,-4,5)); q((1,1,4,5)); q((6,0,8,9),sky)
            elif name=='window':
                q((-8,-8,8,9),glow); q((-7,0,7,1),far); q((-1,-7,0,8),far)
            else:
                q((-9,-2,9,7),glow); q((-5,-8,-1,7),light); q((2,-5,6,7),light)
                q((-10,8,10,9),ink); q((-4,-7,-3,-5),ink)
        elif name in {'bot','knight','coat','witch','diver','helmet','mask','shield','crown','fist','laurel','mouse','fox','wolf','tears'}:
            if name=='bot':
                q((-9,-6,9,5),light); q((-7,-4,7,2),far); q((-5,-2,-3,0),light); q((3,-2,5,0),light)
                l([(0,-7),(0,-10),(3,-10)],light)
                q((-4,6,4,8),glow)
            elif name in {'mouse','fox','wolf'}:
                p([(-11,-4),(-10,-11),(-5,-6),(2,-6),(7,-8),(9,-3),(6,4),(0,9),(-10,5)],glow)
                q((3,-2,5,-1),light); l([(-9,4),(-12,7),(-16,6)],glow)
                if name=='mouse': e((-11,-10,-4,-3)); l([(3,4),(12,7)],light)
                elif name=='wolf': p([(-4,0),(12,-2),(11,2),(3,7)],light)
            elif name=='shield':
                p([(-9,-7),(9,-7),(7,3),(0,9),(-7,3)])
                p([(0,-5),(5,-2),(0,5),(-5,-2)],sky)
            elif name in ('crown','laurel'):
                p([(-10,5),(-10,-6),(-5,-2),(0,-9),(5,-2),(10,-6),(10,5)],glow)
                q((-10,7,10,8))
            elif name=='fist':
                q((-6,-6,8,3),glow); q((-8,-1,-4,4)); q((-5,3,4,9),sky)
                for xx in [-4,0,4,8]: q((xx,-8,xx+2,-2))
            elif name in ('mask','helmet','knight','diver'):
                p([(-9,5),(-9,-4),(-5,-8),(5,-8),(9,-4),(9,5),(3,9),(-3,9)],glow)
                q((-6,-3,6,1),far); l([(-4,-2),(4,-2)])
                if name=='diver': l([(7,1),(10,6),(14,6)],light)
            elif name=='tears':
                for xx,yy in [(-8,-4),(0,0),(8,-3)]: p([(xx,yy-4),(xx+2,yy),(xx,yy+3),(xx-2,yy)])
            else:
                p([(-10,7),(-7,-2),(-3,-4),(4,-4),(7,-2),(11,7)],glow); e((-4,-10,4,-3),light)
                if name=='witch': p([(-11,-5),(-1,-6),(2,-12),(6,-8),(11,-5)],light)
        elif name in {'sail','airship','train','race','wing','wings','dragon','fish','moth','tentacle','bridge'}:
            if name=='sail':
                p([(-7,3),(0,-9),(0,3)],light); p([(2,-6),(8,3),(2,3)],glow)
                p([(-12,5),(12,5),(9,8),(-8,8)],glow)
            elif name=='airship':
                e((-15,-6,15,3),glow); l([(-12,-1),(12,-1)]); q((-5,4,6,6)); l([(-9,0),(-6,4),(6,4),(9,0)],glow)
            elif name in ('train','race'):
                p([(-14,3),(-10,-2),(-4,-4),(8,-4),(13,1),(16,5),(-14,5)],glow)
                l([(-8,-2),(6,-2),(11,1)],light); e((-9,3,-4,8),far); e((7,3,12,8),far)
                q((12,1,15,2))
                if name=='train': l([(-16,9),(15,9)],light)
            elif name in ('wing','wings','dragon','moth'):
                p([(-1,3),(-8,-1),(-14,-9),(-5,-7),(0,-2),(5,-7),(14,-9),(8,-1),(1,3),(0,8)],glow)
                l([(-13,-8),(-4,-3),(0,0),(4,-3),(13,-8)],light)
                if name=='dragon': l([(0,0),(2,6),(8,8),(12,6)],light,2)
            elif name=='fish':
                p([(-14,0),(-4,-4),(3,-4),(9,0),(14,-4),(14,4),(9,1),(3,5),(-4,4)],glow)
                q((-8,-1,-7,0))
            elif name=='tentacle':
                for t in (-9,-4,2,7):
                    l([(t,9),(t-3,4),(t-2,-2),(t+2,-6),(t+4,-4)],glow,2)
                    q((t-1,0,t,1))
            elif name=='bridge':
                l([(-15,3),(-8,-2),(0,-5),(8,-2),(15,3)],light,2)
                l([(-15,4),(15,4)],glow,2)
                q((-9,3,-8,9)); q((8,3,9,9))
        elif name in {'blocks','tiles','grid','pyramid','prism','book','cards','compass','guitar','horn','star','bolt','bolts','streak','storm','cloud','snow','frost','fire','rain','dust','mountain','wave','bolts'}:
            if name in ('blocks','tiles','grid'):
                for xx,yy in [(-9,-6),(-4,-6),(-4,-1),(1,-1),(7,4),(12,4),(12,-1),(0,4)]:
                    q((xx,yy,xx+4,yy+4),glow); l([(xx,yy+4),(xx,yy),(xx+4,yy)])
            elif name in ('prism','pyramid','mountain'):
                p([(-13,7),(-1,-10),(12,7)],glow)
                p([(-1,-10),(3,5),(12,7)],sky); l([(-13,7),(-1,-10),(12,7)])
            elif name in ('book','cards'):
                p([(-12,-7),(0,-4),(12,-7),(12,6),(0,9),(-12,6)],glow)
                l([(0,-4),(0,8)],ink); l([(-10,-2),(-3,0)],light); l([(3,0),(10,-2)],light)
            elif name=='compass':
                e((-9,-9,9,9),glow); e((-7,-7,7,7),sky)
                p([(2,-7),(4,2),(-2,6),(-4,-2)],light)
            elif name in ('guitar','horn'):
                e((-8,-1,0,8),glow); l([(-5,3),(8,-8)],light,2); q((7,-9,10,-6))
            elif name in ('star','bolt','bolts','storm'):
                p([(1,-9),(-7,1),(-1,1),(-4,9),(8,-2),(2,-2)],light)
                l([(-11,-5),(-14,-3)],glow); l([(11,3),(14,1)],glow)
            elif name=='fire':
                p([(-11,8),(-7,-3),(-4,2),(1,-10),(4,0),(9,-2),(11,7)],glow)
                p([(-4,8),(2,-2),(4,8)],light)
            else:
                for _ in range(10):
                    xx,yy=r.randrange(-16,10),r.randrange(-9,10)
                    span=r.randrange(2,8)
                    l([(xx,yy),(xx+span,yy+(0 if name in ('cloud','wave','streak') else -2))],r.choice((glow,light)))
        else:
            raise ValueError(name)
    icon(b,149,12,.8)
    icon(a,169,17,1.05)
    # Local fade for legible text, keeping hard native-resolution sprite edges.
    pm=image.load()
    for x in range(131):
        f=max(0,.96-x/136)
        for y in range(1,31): pm[x,y]=mix(pm[x,y],deep,f)
    d.line((0,0,191,0),fill=mix(sky,light,.48))
    d.line((0,31,191,31),fill=mix(sky,light,.36))
    d.line((4,6,4,25),fill=light)
    font=ImageFont.load_default(size=12)
    minor=ImageFont.load_default(size=10)
    big=ImageFont.load_default(size=15)
    def measure(s,f=font): return d.textlength(s,font=f)
    lines=title_lines(title,measure)
    def textline(s,y,f,c):
        while measure(s,f)>125 and f.size>8: f=ImageFont.load_default(size=f.size-1)
        mask=Image.new('L',(129,18)); md=ImageDraw.Draw(mask)
        md.text((0,0),s,font=f,fill=255,stroke_width=0,anchor='lt')
        mask=mask.point(lambda value: 255 if value>=110 else 0)
        image.paste(c,(10,y,139,y+18),mask)
    if len(lines)==1:
        textline(lines[0],11,big,(255,249,236))
    else:
        textline(lines[0],6,font,(255,249,236))
        textline(lines[1],18,minor,mix(light,(255,250,240),.45))
    return image

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    root=Path(__file__).resolve().parent
    entries=json.loads((root/'docs/metacritic-ps5-top-100.json').read_text())['entries']
    missing=[g for g in entries if g['added']]
    if len(missing)!=len(RECIPES): raise ValueError(f'{len(missing)} titles vs {len(RECIPES)} recipes')
    args.output.mkdir()
    made=[]
    for gg,recipe in zip(missing,RECIPES):
        gg={k:gg[k] for k in ('title','file')}
        image=render(gg,recipe)
        image.save(args.output/gg['file'],optimize=True)
        aliases=[]; seen={key(gg['title'])}
        for alias in AMEND.get(gg['title'],[]):
            norm=key(alias)
            if norm not in seen: aliases.append(alias); seen.add(norm)
        if aliases: gg['aliases']=aliases
        made.append(gg)
    (args.output/'manifest.json').write_text(json.dumps({'games':made},ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':
    main()
