# SPDX-License-Identifier: MIT
from pathlib import Path
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
def register():
 for k,n,b in [('r','Arial','Helvetica'),('b','Arial Bold','Helvetica-Bold'),('s','Times New Roman','Times-Roman'),('i','Times New Roman Italic','Times-Italic'),('m','Courier New Bold','Courier-Bold')]:
  f=Path('/System/Library/Fonts/Supplemental')/(n+'.ttf')
  if f.exists():pdfmetrics.registerFont(TTFont(k,str(f)))
  else:pdfmetrics.registerFont(pdfmetrics.Font(k,b,'WinAnsiEncoding'))
register()
def logo(c,x,y,w):
 c.drawImage('Lunar-Works-Horizontal.png',x,y,w,w*.23,mask='auto')
