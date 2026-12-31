# SPDX-License-Identifier: MIT
from geometry import *
from math import *
import numpy as np
from PIL import Image
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import pypdfium2 as pdf
from style import logo
out='../docs/LW-001F1C-Manual.pdf'
c=Canvas(out,pagesize=(900,636));c.setTitle('LW-001 F1C  /  Assembly manual')
ink='#152f43';teal='#00695e';mut='#466070';light='#edf3f5';red='#b04019'
def rect(x,y,w,h,col):
 c.setFillColor(col);c.rect(x,636-y-h,w,h,fill=1,stroke=0)
def t(x,y,s,k=13,b=0,col=ink):
 k=min(k,(865-x)/max(1,pdfmetrics.stringWidth(s,'b' if b else 'r',1)))
 c.setFont('b' if b else 'r',k);c.setFillColor(col);c.drawString(x,636-y,s)
def arrow(a,b):
 x,y=a;u,v=b;ang=atan2(v-y,u-x)
 for co,w in [('white',6),(red,3)]:
  c.setLineWidth(w);c.setStrokeColor(co);c.setLineCap(1)
  c.line(x,636-y,u,636-v)
  for s in [-.5,.5]:c.line(u,636-v,u-9*cos(ang+s),636-v+9*sin(ang+s))
def ring(a,b,r,s,n=18):
 T=[]
 for i in range(n):
  def p(j,z,R):return (R*cos(2*pi*j/n),R*sin(2*pi*j/n),z)
  for j,k,l,m in [(a,r,b,r),(b,r,b,s),(b,s,a,s),(a,s,a,r)]:
   A,B,C,D=p(i,j,k),p(i+1,j,k),p(i+1,l,m),p(i,l,m)
   T.extend([[A,B,C],[A,C,D]])
 return T
models={j+1:np.array(mesh(i),float) for j,i in enumerate(ids[:6])}
models[10]=np.array(ring(-20.8,-16.8,3.5,1.5)+ring(-19,-16.8,1.5,0)+ring(-16.8,23.2,2,0))
models[11]=np.array(ring(0,.8,4.5,2.15))
models[12]=np.array(ring(0,3.2,7/sqrt(3),2,6))
def coil(L,D,w,n):
 a=np.linspace(0,2*pi*n,16*n+1)[:,None]
 b=np.linspace(0,2*pi,7)[None,:]
 R=D/2+w/2*np.sin(b)
 v=np.stack([w/2+(L-w)*a/(2*pi*n)+w/2*np.cos(b),R*np.cos(a),R*np.sin(a)],axis=-1)
 return np.stack([v[:-1,:-1],v[1:,:-1],v[1:,1:],v[:-1,:-1],v[1:,1:],v[:-1,1:]],axis=2).reshape(-1,3,3)
models[7]=coil(34,18,1.05,7)
models[8]=coil(8,4.9,.36,7)[:,:,[1,0,2]]
models[9]=coil(71,19,1.6,12)
def obj(i,x=0,y=0,z=0,f=1,rot=False):
 return (models[i]*([-1,1,-1] if rot else [1,1,1])+[x,y,z],f)
def draw(items,x,y,w,h,ang=.34,el=.82):
 M=np.array([[cos(ang),-sin(ang),0],[-sin(ang)*sin(el),-cos(ang)*sin(el),-cos(el)],[-sin(ang)*cos(el),-cos(ang)*cos(el),sin(el)]])
 T=np.concatenate([a for a,f in items])@M.T
 lo=T.min((0,1));hi=T.max((0,1));sc=min((w-4)/(hi[0]-lo[0]),(h-4)/(hi[1]-lo[1]))
 off=np.array([w/2,h/2,0])-(lo+hi)*sc/2
 def point(*p):return ((M@p*sc+off)[:2]+[x,y])
 S=2;T=(T*sc+off)*S
 dep=np.full((h*S,w*S),-1e5,np.float32);cl=np.zeros_like(dep,dtype=np.uint8)
 colors=[[255,255,255],[149,170,183],[191,208,216],[218,230,236],[18,120,110],[46,169,149],[107,218,191]]
 for (a,b,d),f in zip(T,(f for A,f in items for _ in A)):
  v=b-a;u=d-a;N=np.cross(v,u);den=N[2]
  if abs(den)<.00001:continue
  l,r=sorted([a[0],b[0],d[0]])[::2];m,n=sorted([a[1],b[1],d[1]])[::2]
  sl=np.s_[int(m):int(n)+1,int(l):int(r)+1]
  Y,X=np.ogrid[int(m):int(n)+1,int(l):int(r)+1];X=X-a[0];Y=Y-a[1]
  A=(X*u[1]-Y*u[0])/den;B=(Y*v[0]-X*v[1])/den;z=a[2]+A*v[2]+B*u[2]
  good=(A>=-1e-6)&(B>=-1e-6)&(A+B<=1.000001)&(z>dep[sl])
  dep[sl][good]=z[good];cl[sl][good]=1+3*f+[0,1,2][np.argmax(abs(N@M))]
 im=np.array(colors,np.uint8)[cl]
 edge=np.zeros_like(cl,bool)
 for axis in (0,1):
  edge|=(abs(dep-np.roll(dep,1,axis))>4)|(cl!=np.roll(cl,1,axis))
 im[edge|np.roll(edge,1,1)]=[22,54,67]
 c.drawImage(ImageReader(Image.fromarray(im)),x,636-y-h,w,h)
 return point
def start(n,title,desc):
 logo(c,29,594,148);t(361,34,'LW–001   /   REV. F1C     •     ASSEMBLY',12,1);t(737,34,'CAD STUDY',12,1,red)
 rect(32,47,836,1,ink);rect(32,64,52,43,teal);t(42,95,'%02d'%max(n,0) if n>0 else ('A' if n<0 else 'B'),26,1,'white')
 t(100,94,title,26,1);t(33,132,desc,15)
 rect(32,587,836,1,ink);t(32,611,'Axial assembly hammer    /    Concept study. Keep all springs out of the physical mock-up.',12,1,mut)
 t(792,611,'%02d   /   14'%(n+2),12,1)
def check(s):
 rect(32,535,836,37,light);t(45,559,'CHECK',12,1,teal);t(146,559,s,14);c.showPage()
def parts(nums,group=False):
 rect(32,153,183,368,light)
 t(46,178,'SUBASSEMBLY' if group else 'PARTS IN THIS STEP',12,1,teal)
 for j,(i,k) in enumerate(nums):
  y=191+j*104
  draw([obj(i)],45,y,151,64)
  t(44,y+79,'%02d   %s'%(i,labels[i-1]),11,1);t(187,y+79,str(k)+'×',11,1,teal)
 t(46,506,'Green marks the step',12,1,teal)
start(-1,'The 42 parts of the hammer','The CAD includes all springs. For a physical mock-up use only the 39 rigid parts. Skip steps 02, 05 and 08.')
for j in range(12):
 i=j+1;x=32+211*(j%4);y=151+124*(j//4)
 rect(x,y,202,117,light if not 7<=i<=9 else '#fff1e9')
 t(x+8,y+18,'%02d    '%i+labels[j],12,1);t(x+173,y+18,str(qty[j])+'×',12,1,teal)
 t(x+8,y+107,code(ids[j])+'   /   R'+revision(ids[j]),11,0,mut)
 if i in (7,8,9):
  t(x+127,y+107,'CAD ONLY',11,1,red)
  L,R,N={7:(110,16,8),8:(46,13,5),9:(156,21,10)}[i]
  c.setLineWidth(1.7);c.setStrokeColor(mut);p=c.beginPath()
  for a in range(N*48+1):
   (p.lineTo if a else p.moveTo)(x+101-L/2+L*a/(48*N)+5*sin(a*pi/24),636-y-58-R*cos(a*pi/24))
  c.drawPath(p)
 elif i==2:
  for k in range(2):draw([obj(i)],x+5,y+22+k*36,192,35,.07)
 elif i==10:
  for k in range(8):draw([obj(i)],x+12+k*23,y+24,20,65,.4,.32)
 elif i>=11:
  for k in range(qty[j]):draw([obj(i)],x+9+(k%8)*23,y+33+(k//8)*28,21,21)
 else:draw([obj(i)],x+8,y+23,186,69,.15 if i==1 else .4)
check('Use a tray, calipers, blunt tweezers, a 3 mm hex key and a 7 mm wrench. Do not fit springs on the bench.')
base=[obj(2,216,0,-12,0,True),obj(1,f=0)]
pun=[obj(7,15,f=0),obj(3,f=0),obj(6,f=0)]
bat=[obj(8,101,-14,f=0),obj(4,91,f=0),obj(5,97,f=0)]
full=base+pun+bat+[obj(9,131,f=0)]
closed=full+[obj(2,z=12,f=0)]
def down(P,loc,a,b):
 for x,y in loc:arrow(P(x,y,a),P(x,y,b))
start(0,'Exploded view of the complete kit','Numbers refer to the assembly drawing. Green coils identify the return spring 07, gate spring 08 and drive spring 09.')
E=[obj(7,15,0,65),obj(8,130,21,65),obj(9,175,0,65),obj(2,216,0,-66,0,True),obj(1,f=0),obj(3,z=65,f=0),obj(6,-18,0,65,f=0),obj(4,120,0,65,f=0),obj(5,126,42,65,f=0),obj(2,z=146,f=0)]
for x,y in holes:
 E.extend([obj(10,x,y,-119,0),obj(11,x,y,-98,0),obj(11,x,y,181,0),obj(12,x,y,201,0)])
P=draw(E,46,151,572,372,.24,.68)
for j,(key,name) in enumerate([('12 + 11','Nuts and washers'),('02a','Upper plate'),('05 + 08','Gate and spring'),('06 03 07','Front unit'),('04 + 09','Striker and spring'),('01','Frame'),('02b','Lower plate'),('11 + 10','Washers and screws')]):
 y=176+j*44
 rect(598,y-18,270,33,light)
 t(608,y+3,key,13,1,teal);t(685,y+3,name,14,1)
for tag,x,y,z,dx,dy in [('07',29,0,65,-8,-21),('08',130,24,65,11,5),('09',210,0,65,0,-21),('06',-35,0,65,-10,-22),('03',54,0,65,-5,-25),('04',140,0,65,33,6),('05',130,48,65,-28,-1),('01',216,0,0,10,5),('02a',216,0,146,10,5),('02b',216,0,-66,10,5)]:
 u,v=P(x,y,z);t(u+dx,v+dy,tag,13,1,ink)
check('Spacing is illustrative. Follow the numbered steps for the insertion order.')
start(1,'Seat the frame on the first plate','Lift 02b from tray B. Face the guide rib up and point the open end of the frame to the left.')
parts([(2,1),(1,1)])
P=draw([base[0],obj(1,z=68)],235,160,623,350,.12,1.02)
down(P,[(12,-22.75),(204,-22.75)],50,-9)
check('The rib fits inside the cavity on the ramp side. Align all eight fastener holes.')
start(2,'07   /   Slide the return spring onto the shaft','CAD only. Pass 07 over the T-head of plunger 03 before fitting the tip. Keep the collar to the right.')
parts([(3,1),(7,1)])
P=draw([obj(3,f=0),obj(7,-49)],231,164,634,165,.08,.91)
arrow(P(-13,0,0),P(0,0,0))
t(243,364,'Before fitting 06',15,1)
draw([obj(3,f=0),obj(7,16)],255,375,549,135,.06,1.18)
check('The 16.95 mm bore clears both the T-head diagonal (11.3 mm) and the square shaft diagonal (12.7 mm).')
start(3,'Engage the T joint','Hold 07 clear of the joint. Lower 03 sideways into the slot in 06. Then seat the spring against the tip shoulder.')
parts([(6,1)])
P=draw([obj(6),obj(3,z=39,f=0),obj(7,16,0,39,0)],232,159,622,235,.24,.68)
down(P,[(4,0)],32,8)
t(246,453,'Joint engaged',14,1);draw(pun,403,411,432,102,.14,1.3)
check('The 8 mm head fits the 8.9 mm recess. Centre the plunger across the width of the tip.')
start(4,'Lower the front unit into the frame','Insert 06, 03 and 07 through the open side. Place the collar just to the right of the narrow guide in the frame.')
parts([(6,1),(3,1),(7,1)],True)
P=draw(base+[obj(7,15,0,77),obj(6,z=77),obj(3,z=77)],231,165,633,345,.12,1.08)
down(P,[(12,0),(62,0)],62,8)
check('07 spans 34 mm between tip 06 and frame 01. The nose projects 40 mm beyond the frame at rest.')
start(5,'08   /   Locate the gate spring','CAD only. Insert 08 into the open slot of striker 04 before installing gate 05. Seat the spring against the blind end.')
parts([(4,1),(8,1)])
P=draw([obj(4,f=0),obj(8,10,23)],235,155,323,362,.83,2.50)
arrow(P(10,22,0),P(10,12,0))
t(582,188,'Section through 04',15,1)
def seat(x,y):
 rect(x,y,25,232,mut);rect(x+123,y,25,232,mut);rect(x,y+232,148,10,mut)
 rect(x+25,y+223,13,9,mut);rect(x+110,y+223,13,9,mut)
 draw([obj(8)],x+40,y+154,68,80,0,1.53)
seat(625,218)
t(585,490,'08 rests on the blind end.',14,1,teal)
check('08 is 8 mm long and 5.26 mm across. Seat 6.2 × 6.2 mm, depth 0.8 mm. Upper end remains free.')
start(6,'Insert the gate in the striker','Rear view. Align the window in 05 with the channel in 04. The closed end of the striker faces right.')
parts([(5,1)])
P=draw([obj(4,f=0),obj(8,10,-14,0,0),obj(5,6,32)],238,159,321,353,.83,2.50)
arrow(P(10,25,0),P(10,13,0))
draw(bat,581,235,272,192,.83,2.50)
t(586,207,'Rest position',16,1);t(586,465,'Gate projection    7 mm',13,1,teal)
check('05 rests on 08 and projects 7 mm above 04. Support the gate with tweezers in the spring-free mock-up.')
start(7,'Seat the striker on its guide','Return to the original view. Lower the group against the stop with the open channel facing the stem.')
parts([(4,1),(5,1),(8,1)],True)
P=draw(base+pun+[obj(4,91,0,87),obj(5,97,0,87),obj(8,101,-14,87)],231,157,634,354,.1,1.15)
down(P,[(98,-11),(127,-11)],72,4)
check('Leave 1.5 mm between stem and gate. Check motion by hand only with the plate off and all springs absent.')
start(8,'09   /   Locate the drive spring','CAD only. With 04 at its stop, lower 09 through the open side between the rear of 04 and the end wall of 01.')
parts([(9,1)])
P=draw(base+pun+bat+[obj(9,131,0,84)],232,165,631,340,.09,1.06)
down(P,[(135,0),(198,0)],69,11)
check('09 spans 71 mm. Free length 74 mm. Axial guidance and safe installation remain unresolved.')
start(9,'Inspect all three spring seats','View normal to the side plate. The local section below shows spring 08 hidden inside the striker.')
P=draw(base+pun+bat+[obj(9,131)],35,157,825,192,0,1.56)
for x,i in [(31,'07'),(101,'08'),(166,'09')]:
 u,v=P(x,-10 if i=='08' else 0,0);arrow((u,363),(u,v+8));t(u-9,382,i,15,1,teal)
t(38,412,'Spring      Seats at rest',14,1,mut);t(385,412,'Length',14,1,mut)
for j,(n,d,L) in enumerate([('07','06 shoulder  /  01 guide','34 mm'),('08','04 floor  /  05 base','8 mm'),('09','04 rear  /  01 wall','71 mm')]):
 y=441+29*j;t(40,y,n,15,1,teal);t(109,y,d,14);t(394,y,L,14,1)
rect(592,387,16,118,mut);rect(693,387,16,118,mut);rect(592,505,117,9,mut)
rect(612,387,77,39,ink);draw([obj(8)],616,424,68,83,0,1.55)
t(728,413,'05   Gate',13,1);t(728,469,'08   Spring',13,1,teal);t(728,512,'04   Seat',13,1)
check('CAD preload 07 / 08 / 09 = 2.47 / 0.85 / 2.83 N. Retention and safe unloading remain unresolved.')
start(10,'Fit the second plate','Return all parts to rest. Orient 02a with its rib facing down, on the same side of the ramp as the first rib.')
parts([(2,1)])
P=draw(full+[obj(2,z=100)],227,154,640,365,.12,.99)
down(P,[(12,-22.75),(204,-22.75)],94,16)
check('The two plates are identical. Rotate one by 180° about Y relative to the other. Both outer faces are flat.')
start(11,'Install the first fastener','Fit a washer under the screw head. Insert the screw from below. Add the upper washer and nut.')
parts([(10,1),(11,2),(12,1)])
P=draw([obj(10,z=-35),obj(11,z=-27),obj(11,z=25),obj(12,z=36)],238,154,235,360,.32,.32)
for a,b in [(-45,-31),(-24,-16),(24,17),(35,28)]:arrow(P(7,0,a),P(7,0,b))
t(418,194,'12   M4 nut',13,1)
t(418,230,'11   Washer',13,1)
t(418,406,'11   Washer',13,1)
t(418,478,'10   M4 × 40 screw',13,1)
P=draw(closed,413,255,445,138,.04,1.35)
arrow(P(12,-22.75,16)+[0,40],P(12,-22.75,16))
t(605,206,'First hole',16,1);t(605,227,'Lower left corner',13)
check('Finger-tight only. Hold the head with the 3 mm hex key and the nut with the 7 mm wrench. Avoid crushing the plates.')
start(12,'Install the other seven fasteners','Repeat step 11, starting at the opposite corner. Alternate sides to keep the plates parallel.')
parts([(10,7),(11,14),(12,7)])
fix=[]
for j,(x,y) in enumerate(holes):
 for i,z in [(10,0),(11,-16.8),(11,16),(12,16.8)]:fix.append(obj(i,x,y,z,int(j!=0)))
draw(closed+fix,228,167,636,240,.29,.85)
t(244,440,'Replacing the tip on the inert mock-up',16,1)
t(244,465,'Collect the fasteners, lift 02a and remove 04 with 05. Lift out 03 and 06 together.',14)
t(244,487,'Slide the tip off sideways. Refit and check travel by hand before closing.',14)
check('42 pieces in CAD. The bench mock-up has 39 pieces without 07, 08 and 09. Do not load or strike.')
c.save()
doc=pdf.PdfDocument(out)
assert len(doc)==14 and len(E)==len(closed+fix)==sum(qty)==42
