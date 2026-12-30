"""Planta alta, A3 apaisado 1:50. Mismo origen que planta_baja.py: las dos láminas se superponen."""
import os
from comun import *
E = T = .15; W = H = 7.30; RET = .25
XM = 3.00                      # pared entre escalera/pasillo/hab 2 y balcón/hab 1 (3,00 a 3,15)
Y1 = H-E-4.00                  # hab 1: 4,00 x 4,00 reales
BA0, BA1 = 2.20, 4.20          # baño: 2,00 de fondo
XB = E+1.80                    # baño: 1,80 de ancho; pasillo 0,90
S0, S1 = 2.05, 1.10            # fin de la escalera / separación de tramos (igual que planta baja)
WALL, TAB = '#4a5055', '#7d848a'
def wall(*r, f=WALL): rect(*r, f=f, s=f, w=.1)
def tag(x, y, k):
    w = 6.6 if len(k) > 2 else 5.2
    o.append(f'<rect x="{X(x)-w/2:.2f}" y="{Y(y)-1.8:.2f}" width="{w}" height="3.6" rx="1.8" fill="#fff" stroke="{BLU}" stroke-width=".25"/>')
    mm(X(x), Y(y)+.85, k, 2.3, 'middle', BLU, 700)
def win(a, b, c, hz, k, t):
    r = (a, c, b, c+E) if hz else (c, a, c+E, b)
    rect(*r, f='#fff', w=.2)
    for q in (.4, .6):
        line(*((a, c+E*q, b, c+E*q) if hz else (c+E*q, a, c+E*q, b)), s=BLU, w=.25)
    tag(*t, k)
def door(hx, hy, ox, oy, lx, ly, box, k, t, c=INK):
    """bisagra, extremo cerrado, extremo abierto, vano"""
    rect(*box, f='#fff', s=c, w=.2)
    line(hx, hy, lx, ly, s=c, w=.4)
    r = max(abs(ox-hx), abs(oy-hy))*K
    sw = 1 if (ox-hx)*(ly-hy)-(oy-hy)*(lx-hx) > 0 else 0
    o.append(f'<path d="M{X(ox)} {Y(oy)} A{r} {r} 0 0 {sw} {X(lx)} {Y(ly)}" fill="none" stroke="{c}" stroke-width=".15"/>')
    tag(*t, k)
# balcón
rect(XM+E, RET, W, Y1-E, f='#f4f1ea', s='none')
# muros exteriores
wall(0,0,XM+E,E); wall(0,0,E,H); wall(0,H-E,W,H); wall(W-E,Y1-E,W,H)
wall(XM,0,XM+E,H-E); wall(XM,Y1-E,W,Y1)
MED.add((4.10,6.10))
# baranda de mampostería del balcón y columna de esquina
rect(XM+E,RET,W-E,RET+E,f='#cfd4d7',w=.25); rect(W-E,RET,W,Y1-E,f='#cfd4d7',w=.25)
wall(W-.25,RET,W,RET+E); wall(W-E,RET,W,.70)
# tabiques
wall(E,S0,XB+T,BA0,f=TAB); wall(XB,S0,XB+T,BA1,f=TAB); wall(E,BA1,XM,BA1+T,f=TAB)
# aberturas
win(.35,.85,0,True,'V9',(.6,-.13)); win(2.35,2.85,0,True,'V10',(2.6,-.13))
rect(4.10,Y1-E,6.10,Y1,f='#fff',w=.2)
line(4.10,Y1-E*.65,5.14,Y1-E*.65,s=BLU,w=.6); line(5.06,Y1-E*.35,6.10,Y1-E*.35,s=BLU,w=.6); tag(5.10,Y1+.2,'V11')
dimh(Y1+1.15,[XM+E,4.10,6.10,W-E])
win(6.25,6.95,W-E,False,'V12',(W-.42,6.45)); win(6.25,6.95,H-E,True,'V13',(6.45,H-.34))
win(.70,2.20,H-E,True,'V14',(1.45,H-.34)); win(3.05,3.65,0,False,'V15',(-.17,3.35))
door(XM+E,2.20,XM+E,2.95,XM+E+.75,2.20,(XM,2.20,XM+E,2.95),'P3',(3.95,2.05))
door(XM+E,4.00,XM+E,3.20,XM+E+.80,4.00,(XM,3.20,XM+E,4.00),'P4',(4.05,3.55))
door(2.92,BA1+T,2.17,BA1+T,2.92,BA1+T+.75,(2.17,BA1,2.92,BA1+T),'P5',(2.2,4.95))
door(XB,4.05,XB,3.35,XB-.70,4.05,(XB,3.35,XB+T,4.05),'P6',(1.2,3.62),PRO)
# escalera
for i in range(8): line(1.1+i*.27,E,1.1+i*.27,S1,w=.15,s='#9aa1a6')
for i in range(5): line(1.1+i*.27,S1,1.1+i*.27,S0,w=.2)
line(E,S1,1.1,S1,w=.2); line(1.1,S1,XM,S1,s=EST,w=.5)
line(.75,1.58,2.5,1.58,w=.25); line(2.5,1.58,2.4,1.53,w=.25); line(2.5,1.58,2.4,1.63,w=.25)
rect(1.4,1.49,1.86,1.67,f='#fff',s='none'); text(1.63,1.62,'SUBE',2.3,b=700)
text(.6,1.35,'descanso',1.9); text(.6,.68,'descanso',1.9,c='#70777d'); text(2.6,1.35,'descanso',1.9)
rect(1.35,.52,2.7,.74,f='#fff',s='none'); text(2.02,.67,'baja al living',1.9,c='#70777d')
# locales
text(1.05,2.75,'BAÑO',3.4,b=700); text(1.05,2.95,'1,80 × 2,00 m',2.2)
text(2.55,3.2,'PASILLO',2.5,b=700,r=-90); text(2.72,3.2,'0,90 m',2.1,r=-90)
text(5.15,5.0,'HABITACIÓN 1',4.2,b=700); text(5.15,5.25,'4,00 × 4,00 m',2.3)
text(1.45,5.75,'HABITACIÓN 2',3.6,b=700); text(1.45,5.98,'2,85 × 2,80 m',2.3,c=EST)
text(5.3,1.55,'BALCÓN',4.2,b=700); text(5.3,1.80,'≈ 2,80 × 4,00 m',2.3)
text(5.2,-.05,'FRENTE',2.4,b=700); text(5.2,.35,'antepecho',1.7,c='#555d63')
# cotas
MED.update({(.35,.85),(2.35,2.85)}); dimh(-.38,[0,.35,.85,2.35,2.85,XM+E]); dimh(-.38,[XM+E,W])
MED.update({(.70,2.20),(6.25,6.95),(3.05,3.65),(4.10,6.10),(E,XB),(XB+T,XM),(XM+E,W-E),(Y1,H-E),(BA0,BA1)})
dimh(H+.4,[0,.70,2.20,6.25,6.95,W]); dimh(H+.8,[0,E,XM,XM+E,W-E,W]); dimh(H+1.15,[E,W-E],INK)
dimv(-.48,[0,3.05,3.65,H]); dimv(-.9,[0,E,S0,BA0,BA1,BA1+T,H-E,H])
dimv(W+.45,[RET,Y1-E,Y1,H-E,H]); dimv(W+.85,[Y1,6.25,6.95,H])
# rótulo y planilla
mm(10,11,'PLANTA ALTA',5.4,b=700); mm(10,16,'Borrador 5 · escala 1:50 en A3 (imprimir al 100 %)',2.6,c='#555d63')
L=226; y=22
mm(L,11,'Aberturas',4,b=700); mm(L,16,'Ancho × alto. En naranja, lo estimado; en verde, propuesto',2.6,c=EST)
def row(c,b=400,col=INK):
    mm(L,y,c[0],2.45,b=b); mm(L+15,y,c[1],2.45,b=b); mm(L+76,y,c[2],2.45,b=b,c=col)
row(('Cód.','Tipo','Medida (m)'),700)
for c in [('V9 V10','Paños verticales, escalera','0,50 × 1,50'),('V11','Corrediza hab. 1 al balcón, hasta el piso','2,00 × 2,00'),
 ('V12','Ventana vertical hab. 1, lateral','0,70 × 1,40'),('V13','Ventana vertical hab. 1, fondo','0,70 × 1,40'),
 ('V14','Corrediza hab. 2, fondo','1,50 × 1,00'),('V15','Ventana del baño','0,60 × 0,40'),
 ('P3','Puerta pasillo – balcón','0,75 × 2,05'),('P4','Puerta hab. 1','0,80 × 2,05'),('P5','Puerta hab. 2','0,75 × 2,05'),
 ('P6','Puerta del baño (no estaba en el croquis)','0,70 × 2,05')]:
    y+=2; o.append(f'<line x1="{L}" y1="{y-.4}" x2="{L+100}" y2="{y-.4}" stroke="#cfd4d7" stroke-width=".15"/>'); y+=3.6
    row(c,col=PRO if c[0]=='P6' else EST if c[0][0]=='P' else INK)
def par(ls,c=INK):
    global y
    for t in ls: y+=4.2; mm(L,y,t,2.6,c=c)
    y+=1.6
y+=9; mm(L,y,'Cómo leerlo',4,b=700); y+=1.5
par(['Negro: medidas que diste (algunas aproximadas).'])
par(['Naranja: estimado por fotos y croquis, o por descarte.','No usar para construir ni encargar muebles.'],EST)
par(['Verde: propuesta para revisar.'],PRO)
par(['Hab. 2: lo que queda después de restar hab. 1 y paredes.'])
par(['Cielorraso plano a 2,60 m.'])
par(['Las paredes coinciden con las de la planta baja.'])
y+=7; mm(L,y,'Confirmar',4,b=700); y+=1.5
par(['1. Por dónde se entra al baño (P6).'])
par(['2. Altura libre en el lado más bajo del techo (hab. 2 y baño):','    por las fotos, unos 2,45 m. El cielorraso pedido es a 2,60 m.'])
par(['3. Baño: si los 2,00 m van a lo largo del pasillo o a lo ancho.'])
par(['4. Qué baranda lleva la escalera (línea naranja gruesa).'])
par(['5. Antepecho del balcón: por las fotos, unos 0,30 m.'])
svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 420 297" font-family="Liberation Sans, Arial, sans-serif"><rect width="420" height="297" fill="#fff"/>{"".join(o)}</svg>'
open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'planta_alta.svg'),'w').write(svg)
