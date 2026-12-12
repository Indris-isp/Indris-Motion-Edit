# Builds out/contact_sheet.png from out/shot_*.png with shot titles and VO lines.
from PIL import Image, ImageDraw, ImageFont
import os
D=os.path.dirname(os.path.abspath(__file__)); F=os.path.join(D,'..','fonts')
SH=[("1 The ticket","0–4s","You've got your CES ticket..."),("2 The empty chat","4–8s","...but nobody to walk the floor with."),
("3 Open ConfCrew","8–12s","Open ConfCrew and pick your conference."),("4 See who's attending","12–17s","See who's attending, and who's going solo like you."),
("5 Send a message","17–22s","Send a message and make a plan."),("6 Meet in real life","22–26s","Then meet up in real life."),("7 CTA","26–30s","ConfCrew. Never go solo again.")]
TW,TH,G,COLS=432,768,40,4; CAP=150
W=COLS*TW+(COLS+1)*G; H=170+2*(TH+CAP+G)+G
s=Image.new('RGB',(W,H),'#0B0C16'); d=ImageDraw.Draw(s)
f=lambda w,z: ImageFont.truetype(os.path.join(F,f'Inter-{w}.ttf'),z)
d.text((G,50),"ConfCrew · 30s launch video · storyboard (placeholder UI and logo)",font=f(700,44),fill='#fff')
d.text((G,112),"1080×1920 · 9:16 · VO lines under each frame",font=f(500,26),fill='#8A8CA3')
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
  for j,l in enumerate(wrap(tm+' · VO: “'+vo+'”',f(500,23),TW)): d.text((x,y+TH+58+j*30),l,font=f(500,23),fill='#A9ABC0')
s.save(os.path.join(D,'out','contact_sheet.png'))
