# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Lunar Works LW-001 F1C. Python 3, stdlib. Dimensions in mm; axial coordinate X."""
import math, struct, itertools, collections, json, csv, sys
from pathlib import Path
CODES=[10,11,12,13,7,14]
def revision(i):return '03' if i==12 else '02' if i in (10,7,13,15,16,17) else '01'
def code(i):return 'LWC-%06d'%i
labels=['Cam frame', 'Guide plate', 'Plunger', 'Striker', 'Gate', 'T-slot tip', 'Return spring', 'Gate spring', 'Drive spring', 'M4 × 40 screw', 'M4 washer', 'M4 nut']
roles=['Guides, ramp and stop', 'Closes and guides the striker', 'Transfers thrust and impact', 'Carries the gate and strikes 03', 'Releases the plunger stem', 'Replaceable contact face', 'Extends the plunger', 'Lifts the gate', 'Accelerates the striker', 'Clamps both plates', 'Spreads bearing load', 'Secures the screw']
ids=CODES+[15,16,17,18,19,20]
qty=[1,2,1,1,1,1,1,1,1,8,16,8]
holes=[(x,y) for y in (-22.75,22.75) for x in (12,74,142,204)]
# Baseline. Changing coupled dimensions requires a fresh fit review.
hole=4.8
plate=4
web=24
stem_width=5.8
window=7.2
slot=6.3
def shapes(i):
 out=[]
 def add(x,X,y,Y,z,Z,mode=1):
  assert x<X and y<Y and z<Z
  out.append((x,X,y,Y,z,Z,mode))
 if i in (10,11):
  z=web/2 if i==10 else plate
  add(0,216,-27.5,27.5,-z if i==10 else 0,z)
  for a,b in holes:add(a-hole/2,a+hole/2,b-hole/2,b+hole/2,-14,14,-1)
 if i==10:
  for a,b,l,u in [(0,9,-6.5,6.5),(9,49,-13,13),(49,59,-5,5),(59,86,-15.5,18),(86,91,-10.8,18),(91,120,-15.5,18),(120,130,-15.5,18),(130,202,-15.5,13)]:
   add(a,b,l,u,-13,13,-1)
 elif i==11:add(72,144,11.5,12.8,-5,0)
 elif i==12:
  for a,b,y,z in [(2,6,4,4),(6,16,2,4),(16,59,4.5,4.5),(59,68.5,10,11.5),(68.5,95.5,3,stem_width/2)]:add(a,b,-y,y,-z,z)
 elif i==14:
  add(-40,-28,-4,4,-4,4)
  add(-28,9,-6,6,-11.5,11.5)
  add(9,15,-11,11,-11.5,11.5)
  add(2,6.45,-4.45,4.45,-12,12,-1)
  add(6.45,16,-2.45,2.45,-12,12,-1)
 elif i==13:
  add(0,40,-15,11,-11.5,11.5)
  add(-1,37,-3.5,3.5,-3.5,3.5,-1)
  add(5.6,14,-13.2,12,-slot,slot,-1)
  add(6.9,13.1,-14,-13.2,-3.1,3.1,-1)
 elif i==7:
  add(0,8,-6,18,-6,6)
  add(-1,9,1,10,-window/2,window/2,-1)
 return out
def mesh(i):
 boxes=shapes(i)
 axes=[sorted(set(v for b in boxes for v in b[2*k:2*k+2])) for k in range(3)]
 # Cut the 10 x 5 cam plane from the top edge of the loading slot.
 def pt(cell):
  x,y,z=(axes[j][cell[j]] for j in range(3))
  if i==10 and x==130 and y==18:y=13
  return (x,y,z)
 # avoid degeneracy by merging y=13 and 18 only via a local remap
 if i==10:
  axes[1]=sorted(set(axes[1])-{13})
  boxes=[(a,b,l,18 if a==130 and u==13 else u,z,Z,m) for a,b,l,u,z,Z,m in boxes]
  # restore both 13 mm spring seats independently of the 18 mm gate track
  def pt(cell):
   x,y,z=(axes[j][cell[j]] for j in range(3))
   if (x<=49 or x>=130) and y==18:y=13
   return x,y,z
 filled=set()
 for j in itertools.product(*(range(len(r)-1) for r in axes)):
  x,y,z=[(axes[a][j[a]]+axes[a][j[a]+1])/2 for a in range(3)]
  hit=False
  for a,b,l,u,k,K,mode in boxes:
   if a<x<b and l<y<u and k<z<K:hit=mode>0
  if hit:filled.add(j)
 triangles=[]
 for j in sorted(filled):
  for ax in range(3):
   for s in (-1,1):
    n=list(j);n[ax]+=s
    if tuple(n) in filled:continue
    a=list(j);a[ax]+=int(s==1);b=a[:];b[(ax+1)%3]+=1;c=b[:];c[(ax+2)%3]+=1;d=a[:];d[(ax+2)%3]+=1
    vs=[pt(v) for v in [a,b,c,d]]
    if s<0:vs.reverse()
    triangles.extend([(vs[0],vs[1],vs[2]),(vs[0],vs[2],vs[3])])
 return triangles
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def cross(a,b):return tuple(a[j-2]*b[j-1]-a[j-1]*b[j-2] for j in range(3))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def orientation(i,p):
 x,y,z=p
 if i==11:return x,-y,-z
 if i==13:return x,z,-y
 if i==12:return x,z,-y
 return x,y,z
def check(T):
 edges=collections.Counter();vol=0;graph=collections.defaultdict(set)
 for a,b,c in T:
  n=cross(sub(b,a),sub(c,a));assert dot(n,n)>1e-14
  vol+=dot(a,n)/6
  for u,v in [(a,b),(b,c),(c,a)]:
   edges[u,v]+=1;graph[u].add(v)
 assert all(n==1 and edges[b,a]==1 for (a,b),n in edges.items())
 seen=set();todo=[next(iter(graph))]
 while todo:
  v=todo.pop()
  if v not in seen:seen.add(v);todo.extend(graph[v]-seen)
 assert len(seen)==len(graph) and vol>0
 return vol
def generate(i,out):
 T=mesh(i);V=check(T)
 def bounds(T):return [[min(x),max(x)] for x in zip(*(p for t in T for p in t))]
 dims=[round(b-a,5) for a,b in bounds(T)]
 U=[[orientation(i,p) for p in t] for t in T];low=[x[0] for x in bounds(U)]
 with open(out,'wb') as f:
  f.write((code(i)+' R'+revision(i)+' mm LW-001 '+'F1C'+' MOCKUP ONLY').encode().ljust(80,b' '));f.write(struct.pack('<I',len(U)))
  for t in U:
   a,b,c=[sub(v,low) for v in t];n=cross(sub(b,a),sub(c,a));n=[v/math.sqrt(dot(n,n)) for v in n]
   f.write(struct.pack('<12fH',*n,*a,*b,*c,0))
 raw=Path(out).read_bytes();assert len(raw)==84+50*len(T)
 U=[[v[3:6],v[6:9],v[9:12]] for v in struct.iter_unpack('<12fH',raw[84:])]
 assert abs(check(U)-V)<.01
 bed=[round(b-a,3) for a,b in bounds(U)]
 assert all(a==0 and b<=lim for (a,b),lim in zip(bounds(U),(250,210,210)))
 return [i,len(T),dims,bed,round(V,3)]
if __name__=='__main__':
 for i in (13,):print(generate(i,code(i)+'-R'+revision(i)+'.stl'))
