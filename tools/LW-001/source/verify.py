# SPDX-License-Identifier: MIT
from geometry import *
import numpy as np
from itertools import combinations
def cells(i):
 b=shapes(i);axes=[sorted(set(v for a in b for v in a[j*2:j*2+2])) for j in range(3)]
 for I in itertools.product(*[range(len(s)-1) for s in axes]):
  L=[r[j] for j,r in zip(I,axes)];H=[r[j+1] for j,r in zip(I,axes)]
  x,y,z=[(m+n)/2 for m,n in zip(L,H)]
  on=False
  for a,A,f,F,g,G,m in b:
   if a<x<A and f<y<F and g<z<G:on=m==1
  if on:yield L+H
# continuous linear segments parametrised by the displacement at their endpoints
st=[(0,0,0),(1.5,0,0),(16.5,15,0),(24.5,23,4),(24.5,2,4),(22.5,0,4),(1,0,4),(0,0,4),(0,0,0)]
path=np.vstack([np.linspace(a,b,101) for a,b in zip(st,st[1:])])
q,h,d=path.T
parts={}
for i in CODES:
 c=np.array(list(cells(i)),float)
 if i==10:
  # strip cam wedge for separate analytical clearance test
  c=c[~((c[:,0]>=120)&(c[:,3]<=130)&(c[:,1]>=13)&(c[:,1]<18))]
 offset={7:[97+h,-d,0*q],13:[91+h,0*q,0*q],12:[q,0*q,0*q],14:[q,0*q,0*q]}.get(i,[q*0,q*0,q*0])
 parts[i]=c,np.array(offset).T
 if i==11:
  parts[i]=(c+[0,0,12,0,0,12],np.array(offset).T)
  parts[-11]=(c[:,[3,1,5,0,4,2]]*[-1,1,-1,-1,1,-1]+[216,0,-12,216,0,-12],np.array(offset).T)
# AABB pairs. Require positive overlap in all axes before reporting interference
for i,j in combinations(parts,2):
 a,da=parts[i];b,db=parts[j]
 if i==10 and abs(j)==11:assert set(holes)=={(216-x,y) for x,y in holes}
 low=(a[:,None,:3]-b[None,:,3:]).reshape(-1,3)
 high=(a[:,None,3:]-b[None,:,:3]).reshape(-1,3)
 delta=db-da
 ok=((delta.max(0)>low+1e-7)&(delta.min(0)<high-1e-7)).all(1)
 for l,r in zip(low[ok],high[ok]):
  collision=((delta>l+1e-7)&(delta<r-1e-7)).all(1)
  if collision.any():raise RuntimeError((i,j,path[np.where(collision)[0][0]],l,r))
assert (18-d<=18-np.clip((h-15)/2,0,5)+1e-8).all()
assert (22.5+h-q>=-1e-8).all()
assert (34-q>=7*1.05).all() and (8-d>=7*.36).all() and (71-h>=12*1.6).all()
assert min(34-q)==9.5 and min(71-h)==48 and min(8-d)==4
with open('cycle.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['q_mm','h_mm','d_mm','L07','L08','L09','impact_gap','cam_gap'])
 for a,b,c in path:w.writerow([round(x,4) for x in [a,b,c,34-a,8-c,71-b,22.5+b-a,c-max(0,(b-15)/2)]])
print('OK',len(path),'poses')
