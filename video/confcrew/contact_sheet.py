# Builds out/contact_sheet.png from out/shot_*.png with shot titles and VO lines.
from PIL import Image, ImageDraw, ImageFont
import os
D=os.path.dirname(os.path.abspath(__file__)); F=os.path.join(D,'..','fonts')
SH=[("1 The ticket","0:00–0:03","You've got your CES ticket..."),("2 The empty chat","0:03–0:07","...but nobody to walk the floor with."),
("3 Open ConfCrew","0:07–0:10","Open ConfCrew and pick your conference."),("4 See who's attending","0:10–0:14","See who's attending, and who's going solo like you."),
("5 Rooms (new)","0:14–0:17","Jump into rooms with people just like you."),("6 Send a message","0:17–0:21","Send a message and make a plan."),
("7 Meet in real life","0:21–0:24","Then meet up in real life."),("8 Any conf. (new)","0:24–0:27","Works for any conference."),("9 CTA","0:27–0:31","ConfCrew. Never go solo again.")]
TW,TH,G,COLS=360,640,36,5; CAP=150
W=COLS*TW+(COLS+1)*G; H=170+2*(TH+CAP+G)+G
s=Image.new('RGB',(W,H),'#0B0C10'); d=ImageDraw.Draw(s)
f=lambda w,z: ImageFont.truetype(os.path.join(F,f'Inter-{w}.ttf'),z)
d.text((G,50),"ConfCrew · 31s launch video · storyboard — premium glow, extended",font=f(700,44),fill='#fff')
d.text((G,112),"1080×1920 · 9:16 · VO lines under each frame",font=f(500,26),fill='#8C90A0')
def wrap(t,font,w):
  out,line=[], ''
  for word in t.split():
    tr=(line+' '+word).strip()
    if d.textlength(tr,font=font)>w: out.append(line); line=word
    else: line=tr
  return out+[line]
for i,(t,tm,vo) in enumerate(SH):
  x=G+(i%COLS)*(TW+G); y=170+(i//COLS)*(TH+CAP+G)
  s.paste(Image.open(os.path.join(D,'out',f'shot_{i+1}.png')).resize((TW,TH),Image.LANCZOS),(x,y))
  d.text((x,y+TH+16),f"Shot {t}",font=f(700,28),fill='#fff')
  for j,l in enumerate(wrap(tm+' · VO: “'+vo+'”',f(500,23),TW)): d.text((x,y+TH+58+j*30),l,font=f(500,23),fill='#8C90A0')
s.save(os.path.join(D,'out','contact_sheet.png'))
