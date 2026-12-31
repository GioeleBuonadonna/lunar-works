# SPDX-License-Identifier: MIT
# Run python3 audit.py from this source directory.
import runpy,numpy as np,csv,itertools
import sys; sys.path.insert(0,".")
v=runpy.run_path('verify.py')
parts=v['parts']
for i,j in itertools.combinations(parts,2):
 a,da=parts[i]; b,db=parts[j]
 lo=(a[:,None,:3]-b[None,:,3:]).reshape(-1,3)+1e-7
 hi=(a[:,None,3:]-b[None,:,:3]).reshape(-1,3)-1e-7
 for start,end in (db-da).reshape(8,101,3)[:,[0,-1],:]:
  delta=end-start
  m=delta!=0
  valid=((start[~m]>lo[:,~m])&(start[~m]<hi[:,~m])).all(1)
  t1=(lo[:,m]-start[m])/delta[m];t2=(hi[:,m]-start[m])/delta[m]
  enter=np.minimum(t1,t2).max(1,initial=0)
  leave=np.maximum(t1,t2).min(1,initial=1)
  assert not (valid&(enter<leave)).any(),(i,j)
print('Continuous box check OK',len(parts))
rows=list(csv.DictReader(open('geometry.csv')))
for trim in (0,.5):
 g=[float(r['reset_gap']) for r in rows if float(r['trim'])==trim]
 assert len(g)==729
 print(trim,min(g),sum(x<=0 for x in g))
k=.9*79000*.36**4/(8*4.9**3*5)
for drag in (.5,.75,.8):
 print(drag,3*k-drag,3-drag/k)
print('energy',79000*1.6**4/(8*19**3*10)*(26+5)/2*21/1000)
