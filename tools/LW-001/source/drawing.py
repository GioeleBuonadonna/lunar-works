# SPDX-License-Identifier: MIT
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import mm
from reportlab.lib.utils import simpleSplit
import math, json, os
from pathlib import Path
from geometry import *
from math import *
from style import logo
import io
import pypdfium2 as pdf
from PIL import Image
def render(t,idx,stage,caption):
 global c,K,OX,OY,h,q,d,shift
 q,h,d=map(float,poses[t][:3])
 shift=0
 out=io.BytesIO()
 c=Canvas(out,pagesize=(594*mm,420*mm),pageCompression=1)
 c.setTitle("LW-001 F1C  |  Axial assembly hammer")
 c.setAuthor("Lunar Works")
 c.scale(mm,mm)
 c.setLineJoin(1)
 sheet(t,idx,stage,caption)
 c.showPage()
 c.save()
 return out.getvalue()
def ln(x,y,X,Y,w=.35,white=0,dash=None):
 c.setLineWidth(w);c.setStrokeGray(white);c.setDash(dash or []);c.line(x,y,X,Y)
def txt(x,y,s,size=4,font='r',align='l',halo=0):
 w=fm.stringWidth(s,font,size)
 xx=x-{'l':0,'r':w,'c':w/2}[align]
 if halo:c.setFillGray(1);c.rect(xx-halo,y-size*.25-halo,w+2*halo,size*1.1+2*halo,fill=1,stroke=0)
 c.setFont(font,size);c.setFillGray(0);c.drawString(xx,y,s)
def path(a):
 p=c.beginPath();p.moveTo(*a[0])
 for v in a[1:]:p.lineTo(*v)
 p.close();return p
def fill(a,f=0):
 c.setFillGray(f);c.drawPath(path(a),fill=1,stroke=0)
def dot(x,y,r=.92,ring=False):
 c.setFillGray(0);c.setStrokeGray(0);c.setLineWidth(.48);c.setDash([]);c.circle(x,y,r,stroke=int(ring),fill=int(not ring))
def head(x,y,ang,L=3.4,w=1.1):
 fill([(x,y)]+[(x-L*cos(ang)+j*w*sin(ang),y-L*sin(ang)-j*w*cos(ang)) for j in [1,-1]])
def arrow(x,y,X,Y,w=.72,L=4.8):
 ln(x,y,X,Y,w);head(X,Y,atan2(Y-y,X-x),L,L*.29)
def hatch(a,slope=1,step=3.2,weight=.21,double=False):
 p=path(a);c.setDash([]);c.setFillGray(1);c.drawPath(p,fill=1,stroke=0)
 if slope:
  c.saveState();c.clipPath(p,stroke=0)
  ymin=min(y for x,y in a);ymax=max(y for x,y in a);xmin=min(x for x,y in a);xmax=max(x for x,y in a)
  T=sorted([x-y*slope for x,y in a]);start=floor(T[0]/step);end=ceil(T[-1]/step)
  for n in range(start-1,end+2):
   for j in ([0,1.15] if double else [0]):ln(n*step+j+shift%step+slope*ymin,ymin,n*step+j+shift%step+slope*ymax,ymax,weight)
  c.restoreState()
 c.setStrokeGray(0);c.setLineWidth(.69);c.drawPath(p,stroke=1,fill=0)
def lead(pts,kind='dot'):
 for i in [1,0]:
  for a,b in zip(pts,pts[1:]):ln(*a,*b,1.18 if i else .32,i)
 if kind=='dot':dot(*pts[-1])
 elif kind=='arrow':head(*pts[-1],atan2(pts[-1][1]-pts[-2][1],pts[-1][0]-pts[-2][0]))
def horiz(a,b,y,src,d):
 for x,Y in [(a,src[0]),(b,src[1])]:
  sign=1 if y>Y else -1
  ln(x,Y+sign*1.5,x,y+sign*2,.24)
 ln(a,y,b,y,.28);head(a,y,pi,3.2,.72);head(b,y,0,3.2,.72)
 txt((a+b)/2,y-1.6,d,4.7,'b','c',1)
def vert(x,a,b,label):
 ln(x,a-8,x,b+8,.29);head(x,a,pi/2,3,.75);head(x,b,-pi/2,3,.75);txt(x+3,(a+b)/2-1.5,label,4.6,'b','l',.8)
def para(x,y,s,w,sz=4.4):
 for ln_ in simpleSplit(s,'r',sz,w):
  txt(x,y,ln_,sz);y-=6.1
 return y
def X(x):return x*K+OX
def Y(y):return OY+K*y
def sec(p,*opts):hatch([(X(x),Y(y)) for x,y in p],*opts)
def box(x,u,y,v,*opts):sec([(x,y),(u,y),(u,v),(x,v)],*opts)
def spring(x,X,r,w,n,axis):
 # orthographic projection of each half turn, rear wire drawn first
 c.saveState()
 if axis:c.translate(globals()['X'](axis),OY);c.rotate(90)
 else:c.translate(OX,OY)
 x*=K;X*=K;r*=K;w*=K
 def at(a):return x+w+(X-x-2*w)*(a+0.98*(1-cos(a)))/(2*pi*n),r*cos(a)
 c.setLineCap(1)
 for phase in [1,0]:
  for j in range(phase,n*2,2):
   p=c.beginPath();p.moveTo(*at(j*pi))
   for k in range(1,65):p.lineTo(*at(j*pi+k*pi/64))
   for col,W in [(0,2*w+.27),(1,max(.15,2*w-.24))]:
    c.setLineWidth(W);c.setDash([]);c.setStrokeGray(col);c.drawPath(p)
 c.restoreState()
def line(x,y,u,v):ln(x,y,u,v,.24)
def field(x,y,s,w,k,d,font="r"):
 for a in simpleSplit(s,font,k,w):txt(x,y,a,k,font);y-=d
def ref(i,x,y,u,v):
 txt(x,y,'%02d'%i,7,'i','c',.4)
 Y=y-2 if v<y else y+6
 lead([(x,Y),(x,(Y+v)/2),(u,v)],'dot' if i not in (7,8,9) else 'arrow')
def blocktitle(n,s,ss):
 c.setLineWidth(.3);c.rect(9,9,576,402)
 logo(c,18,392,62);txt(297,397,'LW–001   /   REV. F1C',4.6,'m','c');txt(574,397,n,4.35,'m','r')
 line(18,390,576,390);txt(20,372,s,11.2,'s');txt(574,372,ss,5.1,'r','r');ln(18,365,576,365,.65)
def sheet(t,idx,stage,caption):
 global K,OX,OY,shift
 blocktitle('SHEET  01 / 01','Axial assembly hammer for hinge pins','Longitudinal section    /    '+stage)
 K=2;OX=114;OY=272

 def profile(i,slope=1):
  t=shapes(i)
  return t
 def punch():
  sec([(2+q,-4),(6+q,-4),(6+q,-2),(16+q,-2),(16+q,-4.5),(59+q,-4.5),(59+q,-10),(68.5+q,-10),(68.5+q,-3),(95.5+q,-3),(95.5+q,3),(68.5+q,3),(68.5+q,10),(59+q,10),(59+q,4.5),(16+q,4.5),(16+q,2),(6+q,2),(6+q,4),(2+q,4)],0)
 def tip():
  sec([(x+q,y) for x,y in [(-40,-4),(-28,-4),(-28,-6),(9,-6),(9,-11),(15,-11),(15,-2.45),(6.45,-2.45),(6.45,-4.45),(2,-4.45),(2,4.45),(6.45,4.45),(6.45,2.45),(15,2.45),(15,11),(9,11),(9,6),(-28,6),(-28,4),(-40,4)]],-.7,2.45)
 def striker():
  z=91+h
  box(z,z+5.6,3.5,11,-1,2.6)
  sec([(z+x,y) for x,y in [(0,-3.5),(5.6,-3.5),(5.6,-13.2),(6.9,-13.2),(6.9,-14),(13.1,-14),(13.1,-13.2),(14,-13.2),(14,-3.5),(37,-3.5),(37,3.5),(14,3.5),(14,11),(40,11),(40,-15),(0,-15)]],-1,2.6)
  global shift
  shift+=d*K
  for a,b in [(-6,1),(10,18)]:box(z+6,z+14,a-d,b-d,1,3.65,.21,True)
  for a in [6,14]:ln(X(z+a),Y(1-d),X(z+a),Y(10-d),.23,0,[1.3,1])
  shift-=d*K
  spring(-14,-6-d,2.45,.18,7,z+10)
 # body cut, including front and rear seats
 sec([(0,6.5),(9,6.5),(9,13),(49,13),(49,5),(59,5),(59,18),(120,18),(130,13),(202,13),(202,-15.5),(91,-15.5),(91,-10.8),(86,-10.8),(86,-15.5),(59,-15.5),(59,-5),(49,-5),(49,-13),(9,-13),(9,-6.5),(0,-6.5),(0,-27.5),(216,-27.5),(216,27.5),(0,27.5)],1,3.15)
 for x,y in holes:box(x-2.4,x+2.4,y-2.4,y+2.4,0)
 shift=q*K;punch();tip();shift=h*K;striker();shift=0
 spring(15+q,49,9,.525,7,0);spring(131+h,202,9.5,.8,12,0)
 for y in [11.5,12.8]:ln(X(72),Y(y),X(144),Y(y),.27,0,[3,1])
 for x in [72,144]:ln(X(x),Y(11.5),X(x),Y(12.8),.27)
 ln(59,272,557,272,.25,0,[8,1,1.3,1])
 horiz(X(q-40),X(216),351,(Y(4),Y(27.5)),num(256-q)+'   AS SHOWN')
 gap=22.5+h-q
 if gap>10:horiz(X(68.5+q),X(91+h),Y(-8.5),(Y(-10),Y(-15)),num(gap))
 for i,x,a,b in [(6,99,q-2,1),(1,239,64,23),(5,337,101+h,15.5-d),(4,407,123+h,6),(9,482,(333+h)/2,9.5)]:ref(i,x,334,X(a),Y(b))
 for i,x,a,b in [(7,181,(64+q)/2,-9),(3,254,51+q,-2),(8,362,101+h,-10-d/2)]:ref(i,x,203,X(a),Y(b))
 txt(428,203,'A',6.8,'i');lead([(427,209),(414,215),(X(118+h),241)],'none')
 c.setDash([2,1.2]);c.rect(X(88+h),Y(-16),60,72);c.setDash([])
 txt(69,239,'B',6.8,'i');lead([(79,240),(117,240),(X(12),Y(-22.75))],'none')
 if idx in (1,2,3,4) and t!=403:
  txt(564,295,'Push',4.2,'r','r');arrow(568,285,548,285,.75)
 elif idx==5:
  txt(564,295,'Release',4.2,'r','r');arrow(548,285,568,285,.75)
 txt(19,287,'Pin Ø12',4.4,'r');arrow(19,272,X(q-40)-1,272,.6)
 if idx in (1,2,5):
  a=X(q+21);b=a+32
  if idx==5:a,b=b,a
  arrow(a,272,b,272,1)
 if idx==4:
  arrow(X(166),310,X(143),310,1.2,6)
  txt(X(154),314,'04',4.6,'b','c',.7)
 txt(118,232,'',4,'r')
 ln(19,194,575,194,.58);line(295,36,295,187)
 txt(20,182,'A   /   Ramp and gate',7.4,'i');txt(174,182,'3.5:1',4.2,'r','r')
 K=3.5;OX=98-(101+h)*K;OY=104
 c.saveState();cp=c.beginPath();cp.rect(20,49,156,126);c.clipPath(cp,stroke=0)
 shift=-h*K
 sec([(70,18),(120,18),(130,13),(161,13),(161,27.5),(70,27.5)],1,3)
 shift=0;striker();shift=(q-h)*K;punch();shift=0
 ln(20,OY,176,OY,.24,0,[9,1,2,1])
 c.restoreState()
 if idx in (2,3):
  dot(112,Y(18-d),2.7,True)
  ln(112,Y(18-d),105,Y(14-d),2.6,1);arrow(112,Y(18-d),105,Y(14-d),.75,4)
 if idx in (1,2,3):arrow(27,104,68,104,.82)
 if idx==4:arrow(73,132,44,132,1)
 if idx==5:arrow(68,104,27,104,.82)
 if idx in (2,6):
  u,v=(Y(16-d),Y(11-d)) if idx==2 else (Y(11-d),Y(16-d))
  ln(97,u,97,v,3,1);arrow(97,u,97,v,1,4)
 txt(24,146,'05',6.6,'i','l',.8);lead([(33,147),(58,147),(89,Y(13-d))])
 txt(137,127,'7.2 × 9',4.7,'b','l',.8);lead([(134,128),(121,128),(101,Y(8.6-d))],'arrow')
 txt(27,65,'08',6.6,'i','l',.8);lead([(37,66),(64,66),(94,Y(-10-d/2))],'arrow')
 txt(21,42,caption,4.35,'b')
 line(182,39,182,188)
 txt(189,182,'B   /   Through bolt',6.6,'i')
 txt(189,173,'Scale 2:1   •   8 locations',4.3)
 # local section of screw along Z (left screw head)
 xc=236;yc=133
 def rect(a,b,p,r,s):hatch([(xc+2*u,yc+2*v) for u,v in [(a,p),(b,p),(b,r),(a,r)]],s,2.3)
 for sign in [1,-1]:
  for a,b,m in [(-16,-12,-1),(-12,12,1),(12,16,-1)]:rect(a,b,2.4*sign,10*sign,m)
  for a,b in [(-16.8,-16),(16,16.8)]:rect(a,b,2.15*sign,4.5*sign,.25)
  rect(16.8,20,2*sign,3.5*sign,-1)
 rect(-20.8,-16.8,-3.5,3.5,0);rect(-16.8,23.2,-2,2,0)
 ln(188,133,287,133,.25,0,[5,1,1,1])
 for a,x,y in [(10,196,160),(2,209,160),(1,235,160),(12,275,160)]:
  tx={10:198,2:208,1:236,12:273}[a];ref(a,x,y,tx,138 if a==12 else 136 if a==10 else 147)
 ref(11,260,102,269,126)
 field(189,91,'Stack from screw head',99,4.7,6,'b')
 field(189,83,'Screw, washer, plate, frame, plate, washer and nut. Square holes are 4.8 mm across. Rotate the second plate 180° about Y.',98,4.05,5.7)
 field(189,54,'Remove one plate and lift the front unit to slide the tip off its T joint.',98,4.05,5.7)
 txt(303,182,'Bill of materials',7.6,'i');txt(574,182,'12 IDs   /   42 parts',4.45,'m','r')
 for x,s in [(303,'Item'),(320,'Part ID'),(365,'Rev.'),(382,'Qty'),(398,'Part'),(465,'Function')]:txt(x,171,s,4,'b')
 line(302,168,574,168)

 for i,(l,n,r,fun) in enumerate(zip(labels,ids,qty,roles)):
  y=160-i*10.4
  for x,s in [(303,'%02d'%(i+1)),(320,code(n)),(365,revision(n)),(382,str(r)),(398,l),(465,fun)]:txt(x,y,s,4.1,'b' if x==398 else 'r')
  line(302,y-3.3,574,y-3.3)
 ln(19,33,575,33,.52)
 txt(20,23,'CAD sequence    /    02b + 01    →    03 + 07 + 06    →    04 + 08 + 05    →    09    →    02a + 10–12.    Omit all springs on the bench.',4.3,'b')
 txt(20,14,'Rest length 256 mm   /   External pin excluded   /   Nominal mm   /   Prescribed motion only. 04 seat 6.2 square × 0.8 deep. Concept 01. No impact testing.',4.1)
 txt(574,17,'A2   /   100%',4.5,'m','r')
 assert sum(qty)==42
poses=list(csv.reader(open('cycle.csv')))[1:]
def num(a):return ('%.1f'%a).removesuffix('.0')
def frame(t,idx,stage,caption):
 with pdf.PdfDocument(render(t,idx,stage,caption)) as pdfdoc:
  im=pdfdoc[0].render(scale=2375.99/pdfdoc[0].get_width()).to_pil().convert('L').resize((1782,1260),Image.Resampling.LANCZOS)
 return im.point([round(i/8)*8 if i<252 else 255 for i in range(256)])
seq=[]
def add(t,idx,label,msg,ms):seq.append((t,idx,label,msg,ms))
add(0,0,'01    Rest','Gate 05 is up. Stem 03 is 1.5 mm short of the gate.',1400)
for i in [25,50,75,100]:add(i,1,'02    Take-up','Stem 03 meets the solid face of gate 05.',90)
for i in range(4,101,4):add(101+i,1,'03    Loading','03 drives 05 and 04 to the right, compressing 09.',70 if i<100 else 850)
for i in range(2,100,2):
 d=i*.04
 add(202+i,2,'04    Cam engagement','The ramp lowers 05 by '+num(d)+' mm. Overlap '+num(4-d)+' mm.',850 if i==50 else 60)
add(302,3,'05    Release threshold','05 drops 4 mm. The stem has zero lower clearance.',1800)
for i in [1,2,4,7,11,16,22,29,37,46,56,67,79,92,100]:
 add(303+i,4,'06    Release in slow motion' if i<100 else '07    Predicted contact','09 drives 04 left. The stem passes through 05.' if i<100 else 'After 21 mm, striker 04 contacts the collar of 03.',60 if i<100 else 1400)
for i in [25,50,75,100]:add(404+i,5,'08    Return','04 reaches its stop. Spring 07 extends 03.',70)
for i in range(4,101,4):add(505+i,5,'08    Return','The withdrawing stem holds gate 05 down.',70)
for i in [25,50,75,100]:add(606+i,5,'08    Return','The stem clears gate 05.',80 if i<100 else 550)
for i in range(5,101,5):add(707+i,6,'09    Reset','08 raises 05 (assumed). Check recapture.',60 if i<100 else 1000)

if __name__=='__main__':
 Path('../docs/LW-001F1C-Assembly.pdf').write_bytes(render(252,2,'Scale 2:1    /    Mid-ramp','2 mm of engagement remains between stem and gate.'))
 frames=[frame(*r[:4]) for r in seq]
 frames[0].save('../docs/LW-001F1C-Assembly.gif',save_all=True,append_images=frames[1:],duration=[r[-1] for r in seq],loop=0,disposal=1,optimize=False)
