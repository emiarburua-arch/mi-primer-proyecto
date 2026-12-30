"""Acota los pasos sobre el render 'planta'. Uso: python3 pasos.py entrada.jpg salida.jpg"""
import sys
from PIL import Image, ImageDraw, ImageFont
im = Image.open(sys.argv[1]).convert('RGB'); w, h = im.size; k = w/12.6
P = lambda x, y: (w/2+(x-3.65)*k, h/2+(y-3.65)*k); d = ImageDraw.Draw(im)
f = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf', int(w*.0145)); C = (190,40,30)
for x0,y0,x1,y1 in ((2.80,2.7,4.21,2.7),(5.03,2.05,6.61,2.05),(4.6,3.60,4.6,4.78),(3.64,6.25,4.61,6.25),(6.29,5.1,7.15,5.1),
                    (.76,5.95,2.24,5.95),(3.0,4.35,3.0,5.65),(4.62,.40,4.62,1.80)):
    a, b = P(x0,y0), P(x1,y1); d.line([a,b], fill=C, width=max(2,w//500)); r = w*.004
    for q in (a,b): d.ellipse([q[0]-r,q[1]-r,q[0]+r,q[1]+r], fill=C)
    t = f'{abs(x1-x0)+abs(y1-y0):.2f} m'.replace('.',','); m = ((a[0]+b[0])/2,(a[1]+b[1])/2); bx = d.textbbox(m,t,font=f,anchor='mm')
    d.rounded_rectangle([bx[0]-5,bx[1]-4,bx[2]+5,bx[3]+4], 5, fill='white', outline=C); d.text(m,t,font=f,fill=C,anchor='mm')
im.save(sys.argv[2], quality=93)
