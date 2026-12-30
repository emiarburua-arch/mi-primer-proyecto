"""Planta baja, A3 apaisado 1:50. Unidades: metros. x desde la izquierda del croquis, y desde el frente.
Uso: python3 planta_baja.py  -> planta_baja.svg   (editar las medidas de abajo y volver a correr)"""
import math, os
W = H = 7.30               # exterior: 7,00 interior + 2 paredes
E = T = .15                # espesor de todas las paredes
XS, RET = 3.30, .25        # ancho exterior del volumen de escalera / retiro del frente
BX = E+2.50+T              # baño 2,50 x 2,00 interior
BY1 = H-E-2.80             # cocina 3,00 x 2,80 interior
BY0 = BY1-T-2.00-T
S1 = E+(BY0-E)/2           # la escalera ocupa el resto: dos tramos iguales
# barra: a la altura de la mesada; largo desde la pared del fondo, mueble + vuelo para sentarse
BL, BM, BV, HM = 1.50, .60, .30, .90
B1 = E+3.00; B0 = B1-BV-BM; BYI = H-E-BL
PRO = '#2e7d4f'
# id: (lado, desde, hasta, tipo)
AB = {
 'P1': ('F', 3.55, 4.45, 'puerta'), 'V1': ('F', 5.00, 6.50, 'v'),
 'V2': ('E', .35, .85, 'v'), 'V3': ('E', 2.35, 2.85, 'v'),
 'V4': ('D', .95, 1.45, 'v'), 'PB1': ('D', 4.65, 6.65, 'c'),
 'PB2': ('C', 3.30, 4.80, 'c'), 'V5': ('C', 6.25, 6.75, 'v'),
 'V6': ('C', .30, 1.50, 'v'), 'V7': ('I', 5.68, 6.88, 'v'), 'V8': ('I', 2.89, 3.50, 'v'),
}
MED = {(a, b) for k, (_, a, b, _t) in AB.items() if k not in ('P1', 'V8')}   # anchos dados por el dueño
K, OX, OY = 20, 31, 36     # 1 m = 20 mm (1:50)
o = []
X = lambda x: OX + x*K
Y = lambda y: OY + y*K
INK, EST, BLU = '#1d2226', '#a8480f', '#2f6f9f'
def rect(x0, y0, x1, y1, f='none', s=INK, w=.25, d=''):
    o.append(f'<rect x="{X(x0):.2f}" y="{Y(y0):.2f}" width="{(x1-x0)*K:.2f}" height="{(y1-y0)*K:.2f}" fill="{f}" stroke="{s}" stroke-width="{w}" stroke-dasharray="{d}"/>')
def line(x0, y0, x1, y1, s=INK, w=.2, d=''):
    o.append(f'<line x1="{X(x0):.2f}" y1="{Y(y0):.2f}" x2="{X(x1):.2f}" y2="{Y(y1):.2f}" stroke="{s}" stroke-width="{w}" stroke-dasharray="{d}"/>')
def mm(x, y, t, sz=2.6, a='start', c=INK, b=400, r=0):
    tr = f' transform="rotate({r} {x:.2f} {y:.2f})"' if r else ''
    o.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{sz}" text-anchor="{a}" fill="{c}" font-weight="{b}"{tr}>{t}</text>')
def text(x, y, t, sz=2.6, a='middle', c=INK, b=400, r=0): mm(X(x), Y(y), t, sz, a, c, b, r)
def num(v): return f'{v:.2f}'.replace('.', ',')
def dimh(y, pts, c=EST):
    line(pts[0], y, pts[-1], y, c, .15)
    for p in pts: line(p-.05, y+.05, p+.05, y-.05, c, .3)
    for a, b in zip(pts, pts[1:]): text((a+b)/2, y-.06, num(b-a), 1.9 if b-a < .4 else 2.2, c=INK if (a, b) in MED else c)
def dimv(x, pts, c=EST):
    line(x, pts[0], x, pts[-1], c, .15)
    for p in pts: line(x-.05, p+.05, x+.05, p-.05, c, .3)
    for a, b in zip(pts, pts[1:]): text(x-.06, (a+b)/2, num(b-a), 1.9 if b-a < .4 else 2.2, c=INK if (a, b) in MED else c, r=-90)
# galería en L (se dibuja primero, debajo de todo)
GA, GL, GF = 3.50, 10.0, 3.00      # ancho lateral, largo lateral, profundidad del fondo
GX, GY = W+GA, H+GF
o.append(f'<path d="M{X(W)} {Y(GY-GL)} H{X(GX)} V{Y(GY)} H{X(0)} V{Y(H)} H{X(W)}Z" fill="#f4f1ea" stroke="#70777d" stroke-width=".3"/>')
line(W,H,W,GY,s='#70777d',w=.15,d='1 .7')
o.append(f'<path d="M{X(0)} {Y(H)} H{X(E)} V{Y(GY-E)} H{X(.6)} V{Y(GY)} H{X(0)}Z" fill="#4a5055" stroke="{INK}" stroke-width=".3"/>')
rect(E+.03,H+1.2,E+.75,H+2.4,s=EST,w=.25,d='1 .7'); text(.55,H+1.78,'parrilla',2.1); text(.55,H+1.93,'(posición ?)',1.7,c=EST)
text(4.6,H+1.75,'GALERÍA',4.2,b=700); text(4.6,H+2.0,'fondo: 3,00 × 7,00 m',2.3)
text(W+2.1,4.6,'GALERÍA',4.2,b=700); text(W+2.1,4.85,'lateral: 3,50 × 10,00 m',2.3)
dimh(GY+.75,[W,GX],INK); dimv(GX+.45,[GY-GL,GY],INK); dimv(-.48,[H,GY],INK)
# muros
P = [(0,0),(XS,0),(XS,RET),(W,RET),(W,H),(0,H)]
Q = [(E,E),(XS-E,E),(XS-E,RET+E),(W-E,RET+E),(W-E,H-E),(E,H-E)]
path = ' '.join('M'+' L'.join(f'{X(a):.2f} {Y(b):.2f}' for a, b in p)+'Z' for p in (P, Q))
o.append(f'<path d="{path}" fill="#4a5055" fill-rule="evenodd" stroke="{INK}" stroke-width=".3"/>')
for r in ((E,BY0,BX,BY0+T),(E,BY1-T,BX,BY1),(BX-T,BY0,BX,BY1)): rect(*r, f='#7d848a', s='none')
# aberturas
LAB = {'F':(0,.42),'E':(0,.42),'D':(-.42,0),'C':(0,-.34),'I':(.36,0)}
for k, (l, a, b, t) in AB.items():
    bx = {'F':(a,RET,b,RET+E),'E':(a,0,b,E),'D':(W-E,a,W,b),'C':(a,H-E,b,H),'I':(0,a,E,b)}[l]
    rect(*bx, f='#fff', w=.2)
    x0,y0,x1,y1 = bx; hz = l in 'FEC'
    if t == 'v':
        for q in (.4,.6):
            line(*((x0,y0+E*q,x1,y0+E*q) if hz else (x0+E*q,y0,x0+E*q,y1)), s=BLU, w=.25)
    if t == 'c':
        m=(a+b)/2
        for q,(u,v) in ((.35,(a,m+.04)),(.65,(m-.04,b))):
            line(*((u,y0+E*q,v,y0+E*q) if hz else (x0+E*q,u,x0+E*q,v)), s=BLU, w=.6)
    if t == 'puerta':
        L=b-a; yy=RET+E
        line(a,yy,a,yy+L,w=.4)
        o.append(f'<path d="M{X(a)} {Y(yy+L)} A{L*K} {L*K} 0 0 0 {X(b)} {Y(yy)}" fill="none" stroke="{INK}" stroke-width=".15"/>')
    dx,dy=LAB[l]; cx,cy=(x0+x1)/2+dx,(y0+y1)/2+dy
    if t=='puerta': cy+=.02; cx+=.05
    if k in('V6','V7'): 
        cx,cy = (cx,cy+.02) if k=='V6' else (cx,cy)
    TAG=(cx,cy,k); o.append(('TAG',TAG))
# baño: vano actual sin puerta, zona baja
a,b=2.50,3.90; rect(BX-T,a,BX,b,f='#fff',w=.2,d='1 .7')
o.append(('TAG',(BX+.27,3.2,'P2')))
line(.95,BY0+T,.95,BY1-T,w=.2,d='1 .7'); text(.55,3.92,'desnivel',1.9); text(.55,4.06,'¿ducha?',1.9,c=EST)
# escalera: tramo 1 sube desde el living hacia la izquierda; tramo 2 pasa por arriba
for i in range(8): line(1.1+i*.27,E,1.1+i*.27,S1,w=.2)
line(1.1,S1,2.99,S1,w=.3)
pts=[(2.99,E),(3.15,E),(3.15,.40),(3.45,.40),(3.28,S1+.12),(2.99,S1+.12)]
o.append('<path d="M'+' L'.join(f'{X(a)} {Y(b)}' for a,b in pts)+'Z" fill="#fff" stroke="#1d2226" stroke-width=".25"/>')
for i in range(5): line(1.1+i*.27,S1,1.1+i*.27,BY0,w=.15,s='#70777d',d='1 .7')
line(E,S1,1.1,S1,w=.2,d='1 .7')
line(3.15,.68,1.2,.68,w=.25); line(1.2,.68,1.3,.63,w=.25); line(1.2,.68,1.3,.73,w=.25)
rect(1.85,.60,2.3,.77,f='#fff',s='none'); text(2.075,.72,'SUBE',2.3,b=700)
text(.62,.68,'descanso',1.9)
rect(1.13,1.43,2.6,1.75,f='#fff',s='none'); text(1.87,1.56,'2.º tramo por arriba',2.1); text(1.87,1.70,'espacio libre debajo',1.9,c='#555d63')
# viga y zona marcada
for v in (2.97,3.15): line(v,RET+E if v>9 else BY1,v,H-E,w=.15,s='#70777d',d='2 1')
text(3.09,4.95,'viga',1.8,c='#555d63',r=-90)
rect(W-E-.07,1.75,W-E-.01,3.55,f='#d9534a',s='none'); text(W-E-.17,2.65,'TV',2.6,b=700,r=-90)
# cocina
g='#eceff0'
o.append(f'<path d="M{X(E)} {Y(5.2)} H{X(.75)} V{Y(6.55)} H{X(B0)} V{Y(BYI)} H{X(B1)} V{Y(H-E)} H{X(E)}Z" fill="{g}" stroke="{INK}" stroke-width=".25"/>')
line(B1-BV,BYI,B1-BV,H-E,w=.2,d='1 .7')
for c in (BYI+.28, BYI+.83): o.append(f'<circle cx="{X(B1+.17)}" cy="{Y(c)}" r="3.6" fill="#fff" stroke="{INK}" stroke-width=".25"/>')
text(B0+.33,(BYI+H-E)/2,'BARRA',2.7,b=700,r=-90); text(B0+.48,(BYI+H-E)/2,f'altura {num(HM)} m',1.9,c=PRO,r=-90)
dimv(3.85,[BY1,BYI,H-E],PRO)
rect(E+.04,4.41,.83,5.09,w=.25,d='1 .7'); text(.49,4.78,'heladera',2)
rect(.27,6.05,.67,6.55,f='#fff',w=.2); text(.47,6.33,'pileta',1.8)
rect(1.60,6.62,2.16,7.10,f='#fff',w=.25)
for i in (1.75,2.01):
    for j in (6.75,6.97): o.append(f'<circle cx="{X(i)}" cy="{Y(j)}" r="1.3" fill="none" stroke="{INK}" stroke-width=".25"/>')
# locales
def net(a,b): return f'{num(a)} × {num(b)} m'
text(1.8,3.15,'BAÑO',3.6,b=700); text(1.8,3.38,net(BX-T-E,BY1-BY0-2*T),2.3)
text(1.5,5.6,'COCINA',3.6,b=700); text(1.5,5.83,net(3.0,H-E-BY1),2.3)
text(4.75,2.75,'LIVING',4.2,b=700); text(4.75,5.65,'COMEDOR',4.2,b=700)
dimh(4.2,[3.15,W-E],INK); dimv(6.25,[RET+E,H-E],INK)
text(3.5,-.05,'FRENTE',2.4,b=700,a='start'); 

tags=[t[1] for t in o if isinstance(t,tuple)]; o[:]=[t for t in o if not isinstance(t,tuple)]
for x,y,k in tags:
    # las etiquetas de cocina van fuera del mueble
    if k=='V7': x,y=-.17,6.33
    if k=='V8': x,y=-.17,3.195
    if k=='V6': x,y=1.16,6.72
    if k in('V2','V3'): y=-.13
    w=6.6 if len(k)>2 else 5.2
    o.append(f'<rect x="{X(x)-w/2:.2f}" y="{Y(y)-1.8:.2f}" width="{w}" height="3.6" rx="1.8" fill="#fff" stroke="{BLU}" stroke-width=".25"/>')
    mm(X(x),Y(y)+.85,k,2.3,'middle',BLU,700)
# cotas
side=lambda ls: sorted({v for l,a,b,_ in AB.values() if l in ls for v in (a,b)})
dimh(-.38,[0]+side('E')+[XS]+side('F')+[W]); dimh(-.75,[0,XS,W])
dimh(GY+.4,[0]+side('C')+[W]); dimh(GY+.75,[0,E,W-E,W],INK)
dimv(W+.45,[RET]+side('D')+[H]); dimv(-.48,[0]+side('I')+[H]); dimv(-.9,[0,E,H-E,H],INK)
# rótulo y planilla
mm(10,11,'PLANTA BAJA',5.4,b=700); mm(10,16,'Borrador 8 · escala 1:50 en A3 (imprimir al 100 %)',2.6,c='#555d63')
L=288; y=22
def row(c,b=400,col=INK):
    for xx,t in zip((0,12,64),c): mm(L+xx,y,t,2.45,b=b,c=col)
mm(L,11,'Aberturas',4,b=700); mm(L,16,'Ancho × alto. En naranja, lo estimado',2.6,c=EST)
row(('Cód.','Tipo','Medida (m)'),700); 
for c in [('P1','Puerta de entrada','0,90 × 2,05'),('P2','Vano del baño (sin puerta)','1,40 × 2,10'),
 ('V1','Ventana living','1,50 × 1,50'),('V2 V3','Paños verticales, escalera','0,50 × 1,50'),
 ('V4','Paño vertical, living','0,50 × 1,50'),('V5','Paño vertical, comedor','0,50 × 1,50'),
 ('V6','Corrediza cocina, fondo','1,20 × 0,40'),('V7','Corrediza cocina, lateral','1,20 × 0,40'),('V8','Ventana alta del baño','0,60 × 0,45'),
 ('PB1','Ventana balcón lateral','2,00 × 2,00'),('PB2','Ventana balcón al fondo','1,50 × 2,00')]:
    y+=2; o.append(f'<line x1="{L}" y1="{y-.4}" x2="{L+95}" y2="{y-.4}" stroke="#cfd4d7" stroke-width=".15"/>'); y+=3.6; row(c if c[0] not in ('P1','P2','V8') else c[:2]); (c[0] in ('P1','P2','V8')) and mm(L+64,y,c[2],2.45,c=EST)
y+=9; mm(L,y,'Cómo leerlo',4,b=700)
def par(ls,c=INK):
    global y
    for t in ls: y+=4.2; mm(L,y,t,2.6,c=c)
    y+=1.6
y+=1.5
par(['Negro: medidas que diste (algunas aproximadas).'])
par(['Naranja: estimado por fotos y croquis.','No usar para construir ni encargar muebles.'],EST)
par(['Verde: propuesta de diseño (barra 1,50 × 0,90 m,','con 0,30 m de vuelo para dos banquetas).'],PRO)
par(['Paredes de 0,15 m. Interior 7,00 × 7,00 m;','exterior 7,30 × 7,30 m.'])
par(['Escalera: 1,90 m de profundidad por descarte','(7,00 menos cocina, baño y dos paredes).'])
y+=7; mm(L,y,'Medir primero',4,b=700); y+=1.5
par(['1. Profundidad de la escalera y ancho de cada tramo.'])
par(['2. Del borde de PB2 a la esquina de la cocina: la','    barra queda a unos 0,15 m de esa abertura.'])
par(['3. Vano y ventana del baño, y puerta de entrada.'])
par(['4. Altura de piso a techo (≈ 2,70 m por fotos).'])
par(['5. Dónde empieza la galería lateral respecto del','    frente, y dónde va la parrilla en su pared.'])
svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 420 297" font-family="Liberation Sans, Arial, sans-serif"><rect width="420" height="297" fill="#fff"/>{"".join(o)}</svg>'
open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'planta_baja.svg'),'w').write(svg)
