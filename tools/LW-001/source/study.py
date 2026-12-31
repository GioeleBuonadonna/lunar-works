# SPDX-License-Identifier: MIT
"""LW-001 F1 analytical screen. Python 3.10+, N, mm, MPa. No measured inputs."""
import csv,math,itertools
from pathlib import Path
from statistics import median
def save(name,fields,rows):
 with open(name+'.csv','w',newline='') as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(fields.split())
  for r in rows:w.writerow([round(x,6) if isinstance(x,float) else x for x in r])
G=79000
# wire, mean diameter, active coils, free length, installed length, min length
# Evaluate the shorter stem at q=25.6, h=23.9 and gate d=5.1 (flat, high limit).
data={'07':(1.05,18,5,40,34,8.4),'08':(.36,4.9,5,11,8,2.9),'09':(1.6,19,10,74,71,47.1)}
rates={}; springs=[]
for pos,(w,D,n,L,A,B) in data.items():
 C=D/w; K=(4*C-1)/(4*C-4)+.615/C
 k=G*w**4/(8*D**3*n); rates[pos]=k
 solid=(n+2)*w; f=k*(L-B)
 springs.append([pos,w,D,n,L,A,B,C,D-w,D+w,k,k*(L-A),f,solid,B-solid,K*8*f*D/(math.pi*w**3),L/D])
 assert B>solid
save('springs','part wire mean active free installed min_length index ID OD rate_N_mm preload_N max_N solid reserve tau_MPa slenderness',springs)
def force(pos,travel,scale=1):
 return scale*rates[pos]*(data[pos][3]-data[pos][4]+travel)
# Cam travel (1,-s). P stem thrust, B body resistance, R cam drag, S gate resistance.
def input_force(mc,ms,mg,scale=1,extra=0,q=24.5,h=23,d=4):
 s=.5
 if s*mc>=1:return math.inf
 r=(s+mc)/(1-s*mc)
 if r*ms>=1:return math.inf
 B=force('09',h,scale)+extra
 S=force('08',d,scale)+extra
 return (B*(1+r*mg)+r*S)/(1-r*ms)+force('07',q,scale)+extra
fr=[]
for m in [0,.05,.1,.15,.2,.25,.3,.35,.4,.45,.5,.55,.6,.62]:
 fr.append([m,input_force(m,m,m,q=24),input_force(m,m,m),input_force(m,m,m,1.1,.5,25.6,23.9,4.4)])
save('load','mu F1_N short_N short_high_N',fr)
# Gate horizontal load from stem sliding underneath, opposed by slot wall.
# Evaluate last instant before disengagement with minimum remaining motion.
res=[]
for mu,drag in itertools.product([.1,.2,.3,.4],[0,.25,.5,1,1.5,2]):
 normal=(force('08',4.4,1.1)+drag)/(1-mu**2)
 slide=mu*normal
 ret=force('07',0,.9)-drag-slide
 drive=force('09',0,.9)-drag-slide
 lift=force('08',0,.9)-drag
 res.append([mu,drag,normal,slide,ret,drive,lift,min(ret,drive,lift)>0])
save('reset','mu drag_per_axis_N contact_bound_N slide_bound_N return_margin_N striker_margin_N lift_margin_N pass_force_only',res)
cases=[]
for trim in (0,.5):
 for edge,stem,start,cap,gaperr,offset in itertools.product([-.2,0,.2],[-.2,0,.2],[-.1,0,.1],[-.1,0,.1],[-.1,0,.1],[-.2,0,.2]):
  drop=4+edge-stem
  h=15+start+2*drop
  q=h+1+trim+offset
  stop=q-(22.5+gaperr)
  reset=1+trim+offset-.45-.4
  cases.append([trim,edge,stem,start,cap,gaperr,offset,q,5+cap-drop,stop,reset,34-q-7*1.05])
save('geometry','trim edge stem ramp cap gap axial q drop_reserve stop_reserve reset_gap solid_reserve',cases)
for t in (0,.5):
 cols=list(zip(*(x for x in cases if x[0]==t)))
 print(t,[(round(min(x),4),round(max(x),4)) for x in cols[7:]])
assert min(r[-2] for r in cases[:729])<0 and min(min(r[-4:]) for r in cases[729:])>.29
assert abs(input_force(0,0,0)-(force('09',23)+.5*force('08',4)+force('07',24.5)))<1e-8
assert math.isinf(fr[-1][1])
assert min(x[-2] for x in res if x[1]==1)<0
assert all(x[-1] for x in res if x[1]<=.25)
# Energy just before contact, discount constant axial sliding resistance.
for trim in (0,.5):
 W=.5*rates['09']*(26**2-(4.5+trim)**2)
 print('J before losses',W/1000,'J with 2 N drag',(W-2*(21.5-trim))/1000)
# Gate motion AFTER axial clearance. Constant adverse force, no damping.
# y(t) = (d0 + a) cos(omega t) - a, a=(Fpre-drag)/k.
times=[]
for mass_g,drag in itertools.product([5,15,25],[.1,.25,.5,.55,.8]):
 k=.9*rates['08']; a=(.9*force('08',0)-drag)/k
 # SI omega using N/mm and g
 omega=math.sqrt(k*1e6/mass_g)
 t=1000*math.acos(a/(4+a))/omega if a>0 else None
 times.append([mass_g,drag,k*a,t,'positive' if a>0 else 'stall possible'])
save('gate','effective_mass_g adverse_N final_margin_N first_touch_ms static_margin',times)
# Independent contact equilibrium regression with unequal friction coefficients.
for mc,ms,mg in itertools.product([0,.12,.32],repeat=3):
 P=input_force(mc,ms,mg)-force('07',24.5)
 B=force('09',23)
 R=P-B
 assert abs(R*(1-.5*mc)-(.5+mc)*(force('08',4)+ms*P+mg*B))<1e-8
save('preload_comparison','free_mm drag_N min_lift_N tau_peak_MPa',[
 (length,drag,.9*rates['08']*(length-8)-drag,springs[1][-2]*(length-2.9)/(11-2.9))
 for length in (10,11) for drag in (.25,.5,.75,.8)])
