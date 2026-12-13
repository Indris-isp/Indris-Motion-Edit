# Builds out/options/<theme>/contact_sheet.png for each design direction.
from PIL import Image, ImageDraw, ImageFont
import os
D=os.path.dirname(os.path.abspath(__file__)); F=os.path.join(D,'..','fonts')
SH=[("1 The ticket","You've got your CES ticket..."),("2 The empty chat","...but nobody to walk the floor with."),
("3 Open ConfCrew","Open ConfCrew and pick your conference."),("4 See who's attending","See who's attending, and who's going solo like you."),
("5 Rooms","Jump into rooms with people just like you."),("6 Send a message","Send a message and make a plan."),
("7 Meet in real life","Then meet up in real life."),("8 Any conference","Works for any conference."),("9 CTA","ConfCrew. Never go solo again.")]
OPT={'ink':('Option A · Ink & Signal','Black, flat and editorial. Smaller type, hairline grid, pink as the single signal colour.','#0A0A0B','#fff','#8C90A0'),
'electric':('Option B · Electric Blue','Every frame on solid brand blue. Pink marker highlight on the second line.','#1E4FD6','#fff','#C7D4FF'),
'daylight':('Option C · Daylight','Light editorial pages. The dark app screens pop off the page; blue type, pink underline.','#F2F3F7','#0E1020','#6B6F7E'),
'block':('Option D · Color Block','Pink, black and blue panels, uppercase headlines, hard offset shadows.','#F9A8EE','#0E1020','#3A2C40')}
f=lambda w,z: ImageFont.truetype(os.path.join(F,f'Inter-{w}.ttf'),z)
TW,TH,G,COLS,CAP=360,640,36,5,120
for k,(title,desc,bg,fg,mut) in OPT.items():
  W=COLS*TW+(COLS+1)*G; H=190+2*(TH+CAP+G)+G
  s=Image.new('RGB',(W,H),bg); d=ImageDraw.Draw(s)
  d.text((G,46),f"ConfCrew · CES launch video · {title}",font=f(700,44),fill=fg)
  d.text((G,112),desc,font=f(500,26),fill=mut)
  def wrap(t,font,w):
    out,line=[], ''
    for word in t.split():
      tr=(line+' '+word).strip()
      if d.textlength(tr,font=font)>w: out.append(line); line=word
      else: line=tr
    return out+[line]
  for i,(t,vo) in enumerate(SH):
    x=G+(i%COLS)*(TW+G); y=190+(i//COLS)*(TH+CAP+G)
    s.paste(Image.open(os.path.join(D,'out','options',k,f'shot_{i+1}.png')).resize((TW,TH),Image.LANCZOS),(x,y))
    d.text((x,y+TH+14),f"Shot {t}",font=f(700,26),fill=fg)
    for j,l in enumerate(wrap('VO: “'+vo+'”',f(500,22),TW)): d.text((x,y+TH+52+j*28),l,font=f(500,22),fill=mut)
  s.save(os.path.join(D,'out','options',k,'contact_sheet.png'))
