# SPDX-License-Identifier: MIT
from style import logo
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
c=Canvas('../docs/LW-001F1C-Brief.pdf',pagesize=(595,842));c.setTitle('LW-001 F1C | Gate reset review')
teal='#00695e';ink='#152f43'
def t(x,y,s,k=11,f='r',col=ink):
 c.setFillColor(col);c.setFont(f,k);c.drawString(x,842-y,s)
logo(c,36,785,132);t(293,46,'LW–001   /   F1C      •      01  CONCEPT DESIGN',11,'b',teal)
t(36,101,'Axial assembly hammer for hinge pins',28,'b')
t(36,127,'Seat a 12 mm pin flush in a clean workshop with no room to swing a hammer.',13)
c.setFillColor('#e4f2ee');c.rect(36,637,523,58,fill=1,stroke=0)
t(48,170,'The striker locates the spring base. Repeatable reset is still unproven.',13,'b',teal)
t(48,190,'Digital study only. Spring-free fit checks only. No powered tests or lunar qualification.',11)
for x,a,b in [(36,'0.45 mm','minimum withdrawal gap'),(216,'0.261 N','lift margin at 0.50 N'),(393,'0.307 J','work before losses')]:
 t(x,244,a,21,'b');t(x,262,b,10,'r',teal)
y=283
def block(title,s):
 global y
 c.setStrokeColor('#bbcdcb');c.line(36,842-y,559,842-y);y+=20;t(36,y,title,13,'b',teal);y+=17
 for l in simpleSplit(s,'r',10.8,521):
  t(36,y,l,10.8);y+=13.7
 y+=9
block('01    One part changes from F1B','Striker 04 (LWC-000013 R02) narrows the guide from 12.8 to 12.6 mm. A 6.2 mm square pocket, 0.8 mm deep, locates the base of spring 08. Its floor stays at Y = −14 mm, keeping nominal preload at 0.85 N. The upper end remains free. Measure friction and tilt before choosing this version.')
block('02    From contact to reset','Overall length at rest is 256 mm. Tip 06 bears on the pin. After 1.5 mm of take-up, plunger 03 pushes gate 05 and striker 04 against spring 09. The ramp lowers 05 by 4 mm. At 24.5 mm of travel the stem clears the edge with no lower gap. Spring 09 drives 04 through 21 mm to the collar. The force path continues through 03 and 06 to the pin. On unloading, 07 withdraws the stem and 08 should lift 05. Stop if it binds.')
block('03    What the model shows','Across 729 combinations, release occurs at 23.4–25.6 mm with at least 0.8 mm of travel before the stop. The prescribed path passes 808 sampled poses. At a common friction coefficient of 0.20 the predicted thrust is 47.9 N. With 2 N constant drag, 0.265 J remains before contact. Pin work and acceptable hand force are unknown.')
block('04    What could change the decision','At 90% spring rate, lift margin falls to −0.039 N against 0.80 N. Compare R01 and R02 without springs. Measure the final 0.5 mm of rise and check guided recapture for ten cycles in each gravity direction. Target total resistance including uncertainty at or below 0.50 N. A guided fit test cannot prove automatic reset.')
block('05    Kit and service','Eleven of twelve part IDs carry over. Six closed meshes cover seven printed pieces. Estimated kit volume is 1.45 L. The inert model uses 39 pieces. To replace the tip, remove one plate and the striker, then slide the T joint apart sideways. Spring retention, safe unloading and durability remain open.')
assert y<801
t(36,810,'Sources    /    LW-001 F1B study and F1C calculations    •    RoyMech, Compression Spring Buckling & Stability',9,'r',teal)
c.linkURL('https://www.roymech.co.uk/Useful_Tables/Springs/Springs_stability.html',(257,24,555,47))
c.save()
