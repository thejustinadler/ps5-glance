
import hashlib,json,random,re
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'banners'
OUT.mkdir(exist_ok=True)
GAMES=[
('Grand Theft Auto VI','GRAND THEFT|AUTO VI','vice','#d65aaf','#7affdf',['GTA VI','Grand Theft Auto 6','GTA 6']),
('NBA 2K27','NBA 2K27','basketball','#b651cf','#ffad62',['NBA® 2K27']),
('EA Sports FC 27','EA SPORTS|FC 27','football','#38ba77','#a7ff68',['FC 27','EA SPORTS FC™ 27']),
('PEAK','PEAK','mountain','#42b6d1','#fbcb84',[]),
('BeamNG.drive','BEAMNG.DRIVE','crash','#5588a9','#ffa252',['BeamNG Drive']),
('Phantom Blade Zero','PHANTOM|BLADE ZERO','blade','#b94171','#ff7870',[]),
('Grand Theft Auto V','GRAND THEFT|AUTO V','nightdrive','#5a68b1','#ff8bc7',['GTA V','Grand Theft Auto 5']),
('College Football 27','COLLEGE|FOOTBALL 27','college','#a65c4b','#fff1b0',['EA Sports College Football 27','EA SPORTS™ College Football 27']),
('Minecraft','MINECRAFT','blocks','#55b97a','#d2e582',[]),
('Godzilla: Destroy All Monsters Melee Remastered','GODZILLA|MELEE REMASTERED','monster','#5574a8','#9eeefe',['Godzilla Destroy All Monsters Melee Remastered']),
("Marvel's Wolverine",'MARVEL’S|WOLVERINE','claws','#6399d1','#ffda74',['Wolverine','Marvel’s Wolverine']),
('RV There Yet?','RV THERE YET?','rv','#e27a5a','#fbd397',['RV There Yet']),
('Call of Duty: Black Ops II','CALL OF DUTY|BLACK OPS II','ops','#755da1','#ffad60',['Black Ops II','Call of Duty Black Ops 2']),
('It Takes Two','IT TAKES TWO','twosteps','#d5687c','#ffe682',[]),
('NHL 27','NHL 27','hockey','#3ea6ce','#e3fbff',['EA Sports NHL 27','EA SPORTS™ NHL 27']),
('Shrek','SHREK','swamp','#718e55','#d8ed7a',[]),
('Forza Horizon 5','FORZA|HORIZON 5','speed','#f3739d','#ffbe68',[]),
('Silent Hill f','SILENT HILL F','mists','#a75d80','#ffc2bd',['SILENT HILL f','Silent Hill F']),
('EA Sports UFC 6','EA SPORTS|UFC 6','cage','#b64762','#ffcb94',['UFC 6','EA SPORTS UFC® 6']),
('Football Manager 27 Console','FOOTBALL MANAGER|27 CONSOLE','chalk','#5d65c9','#90eac1',['Football Manager 27','FM27 Console']),
('Split Fiction','SPLIT FICTION','split','#a161d2','#8dfff1',[]),
('Call of Duty: Warzone','CALL OF DUTY|WARZONE','drop','#72865b','#dcdf87',['Warzone','Call of Duty Warzone','Call of Duty®: Warzone™']),
('Rocket League','ROCKET LEAGUE','rocket','#5078cf','#ffc079',[]),
('Roblox','ROBLOX','playblocks','#d24f66','#ffc184',[]),
('Apex Legends','APEX LEGENDS','shooter','#c35f4e','#ffba78',[]),
]
def colors(t): return tuple(bytes.fromhex(t[1:]))
def blend(a,b,f): return tuple(round(x+(y-x)*f) for x,y in zip(a,b))
def sl(t): return re.sub(r'[^a-z0-9]+','-',t.lower()).strip('-')
def make(idx, title, text, scene, pal, bright):
 a,b=colors(pal),colors(bright); low=(9,12,22); white=(248,244,232)
 sh=blend(low,a,.48); deep=blend(low,a,.22); mid=blend(low,a,.7)
 rand=random.Random(7109+idx*331)
 im=Image.new("RGB",(192,32),low)
 d=ImageDraw.Draw(im)
 def point(x,y,c): d.point((110+x,y),fill=c)
 def line(p,c,width=1): d.line([(110+x,y) for x,y in p],fill=c,width=width)
 def polygon(p,c): d.polygon([(110+x,y) for x,y in p],fill=c)
 def rect(x,y,w,h,c): d.rectangle((110+x,y,110+x+w-1,y+h-1),fill=c)
 def orb(x,y,r,c): d.ellipse((110+x-r,y-r,110+x+r,y+r),fill=c)
 for y in range(32):
  for x in range(82):
   t=max(0,1-abs(x-58)/61)*max(0,1-abs(y-16)/29)
   point(x,y,blend(low,a,t*.73))
 for _ in range(27):
  x=rand.randrange(7,82); y=rand.randrange(1,26); point(x,y,blend(sh,b,rand.uniform(.10,.46)))
 def mountains(base=28, top=5):
  polygon([(0,base),(18,base-7),(34,base-5),(52,top),(57,top+2),(64,top-1),(81,base-4),(81,31),(0,31)],deep)
  polygon([(14,base+3),(37,base-8),(51,base-4),(67,top+8),(80,base-4),(81,31),(14,31)],sh)
 def skyline(y=28):
  for x in range(6,82,6):
   h=rand.randint(4,15)
   rect(x,y-h,rand.randrange(3,6),h,sh)
   for z in range(y-h+2,y-1,3):
    if rand.randrange(4):point(x+1,z,blend(a,b,.5))
 def floor(y=27):
  rect(0,y,82,32-y,deep);line([(3,y),(81,y)],mid)
 def car(x,y,s=0):
  polygon([(x,y+5),(x+4,y+2),(x+10,y+2),(x+14,y-2),(x+23,y-2),(x+29,y+2),(x+36,y+3),(x+38,y+6),(x+35,y+8),(x+1,y+8)],a)
  polygon([(x+13,y+2),(x+16,y-1),(x+22,y-1),(x+26,y+2)],low)
  line([(x+3,y+4),(x+34,y+4)],b)
  for xx in (x+8,x+29): orb(xx,y+8,3,low); orb(xx,y+8,1,b)
  point(x+37,y+5,white)
 def person(x,y):
  orb(x,y,2,b); line([(x,y+3),(x-1,y+8)],b,2)
  line([(x,y+4),(x+3,y+6),(x+5,y+3)],b)
  line([(x-1,y+8),(x-4,y+12)],b); line([(x-1,y+8),(x+3,y+11)],b)
 def stars(tips):
  for x,y in tips:
   line([(x-2,y),(x+2,y)],b);line([(x,y-2),(x,y+2)],b)
 if scene=='basketball':
  floor(26);line([(20,29),(72,29)],b);line([(71,6),(78,6),(78,25)],b,2)
  rect(65,6,7,5,white);line([(57,12),(72,12)],b);line([(58,13),(61,18),(67,18),(70,13)],white)
  orb(47,13,7,b);line([(41,12),(46,11),(51,14),(52,17)],sh);line([(45,7),(46,13),(49,18)],sh)
  line([(19,22),(37,16)],a);line([(26,25),(39,20)],a)
 elif scene=='football':
  floor(21)
  for x in range(9,82,11):line([(x,31),(47+(x-47)//3,21)],a)
  rect(62,7,18,14,sh);line([(62,20),(62,7),(80,7),(80,21)],white)
  for y in range(10,21,3):line([(63,y),(79,y)],mid)
  orb(48,19,7,white); polygon([(47,15),(51,16),(52,20),(49,23),(45,21),(44,17)],a)
  line([(26,25),(39,21)],b);line([(28,20),(38,18)],a)
 elif scene in ('mountain','rv'):
  orb(65,10,7,b);mountains()
  if scene=='mountain':
   polygon([(43,17),(52,5),(57,7),(64,4),(72,15),(64,10),(60,14),(57,9),(53,13)],white)
   person(59,17)
   line([(32,27),(36,18),(33,15),(41,12)],b)
  else:
   floor(26);rect(35,15,32,11,b);rect(36,18,30,2,a);rect(40,17,7,4,low);rect(53,17,9,5,sh)
   for x in (42,61): orb(x,26,3,low);orb(x,26,1,white)
   for x in (19,74): polygon([(x-5,25),(x,12),(x+5,25)],sh)
 elif scene in ('crash','nightdrive','speed','rocket'):
  if scene=='nightdrive': skyline(23)
  else: mountains(26,7);orb(71,9,6,blend(a,b,.67))
  floor(26)
  for x in range(5,82,16):line([(x,29),(x+6,29)],a)
  if scene=='rocket':
   d.arc((141,1,181,32),195,320,fill=b,width=2)
   orb(64,8,6,white);line([(60,4),(66,7),(63,11),(59,9)],a)
   stars([(73,13),(28,16)])
  if scene=='crash':
   polygon([(53,25),(64,20),(70,20),(70,25)],mid)
   for x,y in ((65,17),(72,13),(75,18),(77,10)):line([(x,y),(x+3,y-2)],b)
  if scene=='nightdrive':
   for x in (18,75):
    line([(x,24),(x,12),(x+2,8)],mid,2)
    line([(x+2,8),(x-6,11)],a);line([(x+2,8),(x+9,11)],a)
  if scene=='speed': 
   for y in (19,22,24):line([(14,y),(40+y%3,y)],blend(a,b,.55))
  car(34,18)
 elif scene=='vice':
  orb(58,12,9,(246,97,152))
  for y in (12,15,18):line([(49,y),(67,y)],deep)
  for x,y,w in ((26,19,6),(34,11,8),(43,17,5),(63,16,6),(72,9,7)):
   rect(x,y,w,25-y,sh)
   for z in range(y+1,24,3):
    point(x+2,z,b if x%2 else a);point(x+w-2,z,a)
  floor(26)
  for x,y in ((23,15),(71,17)):
   lean=4 if x<50 else -4
   line([(x,y),(x+lean,28)],low,2)
   for dx,dy in ((-9,4),(-6,-2),(0,-5),(7,-3),(10,2)):
    line([(x,y),(x+dx//2,y+dy//2-1),(x+dx,y+dy)],b)
  line([(15,30),(45,30)],a);line([(50,28),(80,28)],b)
 elif scene=='blade':
  orb(68,12,9,mid);mountains()
  for x in (34,40,74):line([(x,9),(x+1,29)],sh,2)
  person(59,17);line([(44,28),(65,7),(71,5)],white,2)
  line([(66,11),(76,4)],b);line([(53,9),(36,16)],a)
 elif scene=='college':
  floor(25);line([(19,31),(62,25)],mid);line([(56,28),(79,28)],b)
  line([(66,25),(66,18),(55,18),(55,7)],b,2);line([(66,18),(77,18),(77,7)],b,2)
  d.ellipse((147,12,162,23),fill=a);line([(39,19),(43,15),(50,15)],white)
  for x in (42,45,48): line([(x,15),(x,17)],b)
 elif scene=='blocks':
  for x,y,w,h in ((12,24,10,8),(22,22,10,10),(32,24,10,8),(42,19,12,13),(54,22,12,10),(66,22,14,10)):
   rect(x,y,w,h,sh);rect(x,y,w,3,a);rect(x+1,y+4,w-1,2,blend(a,b,.45))
  rect(62,11,5,11,mid)
  for x,y,w,h in ((56,9,16,5),(60,5,9,6),(63,2,6,6)):rect(x,y,w,h,a)
  rect(56,10,6,2,b); line([(36,10),(39,7),(45,10),(41,14),(37,14)],b)
  line([(41,12),(28,23)],white,2)
 elif scene=='monster':
  orb(70,12,10,mid);skyline(28);floor(28)
  polygon([(36,28),(43,24),(46,17),(50,15),(51,9),(55,6),(65,8),(67,11),(61,13),(58,17),(62,24),(63,28),(57,28),(54,23),(51,28)],sh)
  for x,y in ((44,19),(47,16),(50,13)): polygon([(x-2,y),(x,y-5),(x+3,y)],b)
  point(60,9,b);line([(65,12),(80,18)],b,2);line([(67,13),(81,18)],white)
 elif scene=='claws':
  mountains()
  for x in (30,39,48):line([(x,28),(x+15,9),(x+23,4)],b,2);line([(x+1,28),(x+16,9),(x+23,5)],white)
  stars([(73,19),(61,26)])
 elif scene=='ops':
  skyline(28); floor(27)
  for x in range(13,81,7):line([(x,27),(x+3,26)],a)
  for i in range(2):
   rect(45+i*12,7,6,19,b);line([(47+i*12,7),(47+i*12,25)],white)
  line([(27,14),(40,14),(46,5),(57,5),(61,16),(73,16),(81,10)],a)
 elif scene=='twosteps':
  floor(28);line([(13,27),(25,24),(39,24),(47,19),(64,19),(75,15)],a,2)
  person(36,11);person(60,6)
  polygon([(51,9),(47,4),(51,2),(54,4),(57,2),(60,4),(58,7)],b)
  stars([(71,7),(25,13)])
 elif scene=='hockey':
  floor(23);line([(23,28),(73,28)],b)
  line([(65,23),(66,11),(76,11),(81,23)],a,2);line([(71,11),(72,23)],white)
  for y in (14,17,20):line([(69,y),(77,y)],mid)
  line([(48,5),(37,20),(42,22),(55,23)],b,2);orb(55,25,2,sh)
  line([(25,25),(40,25)],a)
 elif scene=='swamp':
  orb(65,9,8,b);mountains()
  for x in (27,66,79):
   line([(x,29),(x-1,14),(x-4,9)],sh,3)
   line([(x-1,15),(x+5,11),(x+10,11)],a)
  polygon([(42,23),(49,17),(58,17),(65,23)],a);rect(45,23,17,7,sh);rect(51,24,4,5,b)
  for j in range(4):line([(18+j*15,29),(25+j*15,29)],mid)
 elif scene=='mists':
  skyline(26)
  for x,y,ww in ((9,16,27),(26,22,34),(52,13,29),(44,28,35)):line([(x,y),(x+ww,y)],blend(sh,b,.33),2)
  for x in (51,63,73):
   line([(x,30),(x-1,19),(x+1,14)],a)
   orb(x+1,14,2,b);point(x+2,13,white)
 elif scene=='cage':
  polygon([(35,9),(67,9),(77,15),(77,24),(69,28),(34,28),(23,23),(23,15)],sh)
  line([(35,9),(67,9),(77,15),(77,24),(69,28),(34,28),(23,23),(23,15),(35,9)],b)
  for x in range(29,75,5):
   line([(x,13),(x+2,24)],mid)
  person(46,13);person(62,13);stars([(74,6),(28,5)])
 elif scene=='chalk':
  rect(20,4,58,24,sh)
  line([(22,6),(76,6),(76,26),(22,26),(22,6)],b);line([(49,6),(49,26)],b);orb(49,16,4,mid)
  for x,y in ((29,11),(35,21),(43,12),(55,21),(66,11),(70,19)):orb(x,y,1,white)
  line([(35,21),(43,12),(66,11)],a,2)
 elif scene=='split':
  polygon([(16,30),(43,1),(58,1),(28,30)],sh);polygon([(42,31),(61,1),(80,3),(81,31)],a)
  orb(66,12,8,mid);orb(69,12,6,sh)
  line([(54,0),(50,8),(55,10),(46,18),(52,21),(43,31)],b,2)
  stars([(35,9),(68,24),(74,5)])
 elif scene=='drop':
  skyline(27);floor(27)
  for x,y in ((34,8),(60,12)):
   d.arc((110+x-9,y-2,110+x+9,y+8),178,360,fill=b,width=2)
   line([(x-8,y+3),(x,y+11),(x+8,y+3)],b)
   rect(x-1,y+10,3,4,white)
  line([(19,23),(23,24),(27,22)],a)
 elif scene=='playblocks':
  for x,y,h in ((27,17,9),(46,9,17),(63,15,10)):
   polygon([(x,y),(x+5,y-3),(x+16,y-3),(x+12,y)],b)
   rect(x,y,13,h,a);polygon([(x+13,y),(x+16,y-3),(x+16,y+h-4),(x+13,y+h-1)],sh)
   rect(x+2,y+2,4,2,white)
  stars([(72,6),(41,10)])
 elif scene=='shooter':
  mountains();floor(27)
  for x,y in ((40,18),(60,13),(73,17)):
   polygon([(x-6,27),(x,y),(x+7,27),(x+4,27),(x,y+4),(x-4,27)],b)
  line([(32,10),(54,5),(63,7)],a);line([(17,23),(34,17)],mid)
 # A soft seam joins independently designed backgrounds to the type column.
 for x in range(110,130):
  for y in range(32):
   im.putpixel((x,y),blend(low,im.getpixel((x,y)),(x-110)/20))
 for y in range(32):
  d.point((0,y),fill=b if 8 <= y <= 23 else sh)
 lines=text.split('|')
 if len(lines)==1:
  size=19
 else:
  size=13
 max_w=110
 while size>8 and max(d.textlength(t,font=ImageFont.load_default(size=size)) for t in lines)>max_w:
  size-=1
 f=ImageFont.load_default(size=size)
 if len(lines)==1:
  d.text((8,6),lines[0],font=f,fill=white,stroke_width=0)
  d.line((9,26,103,26),fill=mid);d.line((9,26,28+idx%18,26),fill=b)
 else:
  step=13
  for i,l in enumerate(lines):
   d.text((8,1+i*step),l,font=f,fill=white if not i else blend(white,b,.15))
  d.line((9,29,103,29),fill=mid);d.line((9,29,26+idx%21,29),fill=b)
 return im

def emit():
 manifest={'games':[]}
 output=[]
 for i,(title,word,scene,pal,bright,alias) in enumerate(GAMES):
  file=sl(title)+'.png'
  im=make(i,title,word,scene,pal,bright);im.save(OUT/file,optimize=True)
  manifest['games'].append(dict(title=title,file=file,**({'aliases':alias} if alias else {})))
  output.append(im)
 assert len(output)==25
 assert len({hashlib.sha256(i.tobytes()).digest() for i in output})==25
 assert all(i.mode=='RGB' and i.size==(192,32) for i in output)
 (OUT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
 contact=Image.new('RGB',(808,910),(12,16,26));d=ImageDraw.Draw(contact)
 d.text((16,7),'GLANCE  /  PS5 BANNER PACK',font=ImageFont.load_default(size=16),fill=(250,239,225))
 d.text((16,27),'25 original 192 x 32 pixel-art designs  /  November PS Store chart picks',font=ImageFont.load_default(size=12),fill=(158,181,212))
 for i,im in enumerate(output):
  x=i%2*400+12;y=i//2*66+44
  contact.paste(im.resize((384,64),Image.Resampling.NEAREST),(x,y))
 contact.save(ROOT/'banner-preview.png',optimize=True)
 print('25 distinct RGB 192×32 banners verified.')
if __name__=='__main__': emit()

