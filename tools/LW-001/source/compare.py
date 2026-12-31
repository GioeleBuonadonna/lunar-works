# SPDX-License-Identifier: MIT
from geometry import *
import math
with open('variants.csv','w') as f:
 w=csv.writer(f);w.writerow(['guide_Z','seat','clearance_Z_min','clearance_Z_max','side_margin_seat','window_margin_Z','shoulder_min_X'])
 for width,pocket in itertools.product([12.4,12.6,12.8],[5.8,6.2,6.6]):
  # total dimensional error +/-0.15 per part; OD +0.15; pocket eccentricity .1
  w.writerow([round(x,4) for x in [width,pocket,width-12-.30,width-12+.30,(pocket-.15-5.26-.15)/2-.1,(7.2-5.8-width+12-.30)/2,(8.4-.15-pocket-.15)/2-.1]])
parts=list(csv.DictReader(open('layout-B.csv')))
def evaluate(rows):
 boxes=[tuple(int(r[k]) for k in ('x','y','z','dx','dy','dz')) for r in rows]
 for a,b in itertools.combinations(boxes,2):
  assert any(a[i]+a[i+3]<=b[i] or b[i]+b[i+3]<=a[i] for i in range(3))
 size=[max(b[i]+b[i+3] for b in boxes)+6 for i in range(3)]
 print(size,math.prod(size)/1e6)
evaluate(parts)
x=0
for r in parts:
 r.update(x=x,y=0,z=0);x+=int(r['dx'])
with open('layout-A.csv','w') as f:
 w=csv.DictWriter(f,parts[0].keys());w.writeheader();w.writerows(parts)
evaluate(parts)
vol=0
for i in CODES:
 vs=check(mesh(i));vol+=vs*(2 if i==11 else 1)
 stl=Path(code(i)+'-R'+revision(i)+'.stl').read_bytes()
 assert abs(check([[v[3:6],v[6:9],v[9:12]] for v in struct.iter_unpack('<12fH',stl[84:])])-vs)<.1
print('7 solids',vol)
