"""Modelo 3D de la casa (Blender: pip install bpy, Python 3.13).
Uso: python casa.py CARPETA [vista ...] [--muestras N] [--ancho PX]
Medidas en metros; x e y son las mismas de los planos (y crece del frente al fondo)."""
import bpy, math, sys, os
from mathutils import Vector
# ---------- alturas ----------
CIEL = 2.60                 # cielorraso, las dos plantas y la galería (dado)
N2 = 2.95                   # piso de planta alta (estimado)
TB, TA = N2+2.70, N2+3.55   # techo: lado bajo y lado alto (estimado)
ANT = .30                   # antepecho actual del balcón (estimado por fotos)
W = H = 7.30; E = .15; RET = .25; XM = 3.00; Y1 = 3.15; S1, S0 = 1.10, 2.05
AL = .60                    # alero
roof = lambda x: TB+(TA-TB)*x/W

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
# ---------- materiales ----------
M = {}
def mat(n, col, rough=.6, metal=0, noise=None, bump=0, scale=20, emit=0, alpha=1):
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree
    b = next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emit
    if noise or bump:
        tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 6
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        if noise:
            r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].position = .65
            r.color_ramp.elements[0].color = (*col, 1); r.color_ramp.elements[1].color = (*noise, 1)
            nt.links.new(nz.outputs['Fac'], r.inputs['Fac']); nt.links.new(r.outputs['Color'], b.inputs['Base Color'])
        if bump:
            bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .01
            nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    M[n] = m; return m
def wood(n, a, b_, along_x=True, plank=.18):
    m = mat(n, a, .45); nt = m.node_tree; bs = next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED')
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    if not along_x: mp.inputs['Rotation'].default_value = (0, 0, math.pi/2)
    br = nt.nodes.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 1
    br.inputs['Brick Width'].default_value = 1.2; br.inputs['Row Height'].default_value = plank; br.inputs['Mortar Size'].default_value = .0015
    br.inputs['Color1'].default_value = (*a, 1); br.inputs['Color2'].default_value = (*b_, 1); br.inputs['Mortar'].default_value = (*[c*.5 for c in a], 1)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], br.inputs['Vector'])
    nt.links.new(br.outputs['Color'], bs.inputs['Base Color'])
mat('ext', (.47,.48,.48), .9, bump=.25, scale=60)
mat('volumen', (.33,.31,.28), .9, bump=.35, scale=45)
mat('int', (.86,.85,.82), .85); mat('cielo', (.9,.9,.89), .9)
mat('moldura', (.66,.67,.67), .85)
mat('negro', (.012,.012,.013), .4, .3); mat('chapa', (.16,.17,.18), .45, .7)
mat('chapanegra', (.014,.014,.015), .38, .5); mat('hormigon', (.42,.41,.39), .8, noise=(.50,.49,.47), bump=.1, scale=4)
mat('pasto', (.055,.12,.022), 1, noise=(.11,.20,.045), bump=1, scale=9)
mat('mesada', (.085,.087,.09), .3, noise=(.12,.122,.125), scale=5); mat('negromate', (.022,.022,.023), .55); mat('junta', (.004,.004,.004), .8)
mat('grisparrilla', (.20,.20,.20), .85, bump=.2, scale=40)
mat('inox', (.55,.56,.57), .3, 1); mat('tela', (.36,.37,.36), .95, bump=.3, scale=200)
mat('alfombra', (.68,.64,.56), 1, bump=.5, scale=150); mat('ladrillo', (.30,.12,.07), .9, noise=(.42,.18,.10), scale=8)
mat('brasa', (.05,.045,.04), .9); mat('luz', (1,.86,.68), emit=12); mat('blanco', (.85,.85,.85), .3)
mat('tronco', (.12,.08,.05), .9); mat('hoja', (.04,.09,.025), .9, noise=(.08,.15,.04), scale=3, bump=1)
wood('piso', (.40,.40,.39), (.43,.43,.42), False, .60)          # porcelanato gris cemento 60 x 120
q = next(n for n in M['piso'].node_tree.nodes if n.type == 'TEX_BRICK'); q.offset = 0; q.inputs['Mortar'].default_value = (.27,.27,.26,1); q.inputs['Mortar Size'].default_value = .002
next(n for n in M['piso'].node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Roughness'].default_value = .38
def tabla(n, a, b_):
    m = mat(n, a, .55, noise=b_, bump=.15, scale=1); nt = m.node_tree
    nz = next(q for q in nt.nodes if q.type == 'TEX_NOISE'); tc = next(q for q in nt.nodes if q.type == 'TEX_COORD'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (45,45,1.6); nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
for i, (a, b_) in enumerate([((.30,.155,.070),(.38,.21,.105)),((.26,.13,.058),(.34,.185,.09)),((.34,.185,.088),(.42,.24,.125)),((.28,.145,.066),(.35,.19,.095))]): tabla(f'tabla{i}', a, b_)
wood('roble', (.40,.26,.14), (.46,.31,.18), True, 3)
wood('puerta', (.10,.045,.02), (.13,.06,.03), True, .15)
g = bpy.data.materials.new('vidrio'); g.use_nodes = True; nt = g.node_tree; nt.nodes.clear()
ou = nt.nodes.new('ShaderNodeOutputMaterial'); mx = nt.nodes.new('ShaderNodeMixShader'); tr = nt.nodes.new('ShaderNodeBsdfTransparent')
gl = nt.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .01; fr = nt.nodes.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.45
tr.inputs['Color'].default_value = (.93,.96,.95,1)
for a, b in ((fr.outputs[0], mx.inputs[0]), (tr.outputs[0], mx.inputs[1]), (gl.outputs[0], mx.inputs[2]), (mx.outputs[0], ou.inputs[0])): nt.links.new(a, b)
M['vidrio'] = g
# ---------- geometría ----------
def mesh(n, vs, fs, m, bevel=0):
    me = bpy.data.meshes.new(n); me.from_pydata([(x, -y, z) for x, y, z in vs], [], fs); me.update()
    ob = bpy.data.objects.new(n, me); sc.collection.objects.link(ob); me.materials.append(M[m])
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if bevel:
        bv = ob.modifiers.new('b', 'BEVEL'); bv.width = bevel; bv.segments = 3
        for p in me.polygons: p.use_smooth = True
        ob.modifiers.new('w', 'WEIGHTED_NORMAL')
    return ob
F6 = [(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(x0, y0, z0, x1, y1, z1, m, bevel=0, n='pieza', top=None):
    t = top or (lambda x: z1)
    return mesh(n, [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,t(x0)),(x1,y0,t(x1)),(x1,y1,t(x1)),(x0,y1,t(x0))], F6, m, bevel)
def cyl(x, y, z0, z1, r, m, seg=32):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=z1-z0, location=(x, -y, (z0+z1)/2), vertices=seg)
    o = bpy.context.object; o.data.materials.append(M[m])
    for p in o.data.polygons: p.use_smooth = len(p.vertices) == 4
    return o
def wall(axis, u0, u1, c, z0, z1, m, holes=(), th=E, top=None, n='muro'):
    """pared a lo largo de 'x' o 'y', con huecos (u0,u1,z0,z1) y remate opcional según la pendiente"""
    us = sorted({u0, u1} | {round(q, 4) for h in holes for q in h[:2] if u0 < q < u1})
    for a, b in zip(us, us[1:]):
        hs = sorted((h[2], h[3]) for h in holes if h[0] < (a+b)/2 < h[1]); z = z0
        for h0, h1 in hs+[(None, None)]:
            last = h0 is None; zt = z1 if last else h0
            if last or zt > z+1e-4:
                t = top if last else None
                if axis == 'x': box(a, c, z, b, c+th, zt, m, n=n, top=t)
                else: box(c, a, z, c+th, b, zt, m, n=n, top=(lambda x, k=c: top(k+th/2)) if t else None)
            if not last: z = h1
def bar(axis, u0, u1, c0, c1, z0, z1, m, n='carpinteria'):
    return box(u0, c0, z0, u1, c1, z1, m, n=n) if axis == 'x' else box(c0, u0, z0, c1, u1, z1, m, n=n)
def window(axis, u0, u1, c, z0, z1, hojas=1, ext=None):
    """marco negro y vidrio en el eje de la pared; ext=+1/-1 agrega la moldura del lado exterior"""
    f = .05; k0, k1 = c+.04, c+.11
    bar(axis,u0,u1,k0,k1,z0,z0+f,'negro'); bar(axis,u0,u1,k0,k1,z1-f,z1,'negro')
    for a, b in [(u0,u0+f),(u1-f,u1)]+[(u0+(u1-u0)*i/hojas-f/2, u0+(u1-u0)*i/hojas+f/2) for i in range(1, hojas)]:
        bar(axis,a,b,k0,k1,z0+f,z1-f,'negro')
    bar(axis,u0+f,u1-f,c+.07,c+.076,z0+f,z1-f,'vidrio','vidrio')
    if ext:
        a, b = (c-.03, c) if ext < 0 else (c+E, c+E+.03); w = .12
        for q in ((u0-w,u0,z0-(w if z0 % N2 > .05 else 0),z1+w),(u1,u1+w,z0-(w if z0 % N2 > .05 else 0),z1+w),(u0,u1,z1,z1+w))+(((u0,u1,z0-w,z0),) if z0 % N2 > .05 else ()):
            bar(axis,q[0],q[1],a,b,q[2],q[3],'moldura','moldura')
def door(axis, u0, u1, c, z0, m='blanco'):
    bar(axis,u0,u1,c+.05,c+.10,z0+.01,z0+2.05,m,'puerta')
    bar(axis,u1-.12,u1-.09,c+.0,c+E,z0+.95,z0+1.15,'negro','manija')
# ---------- aberturas: (id, u0, u1, z0, z1, hojas) ----------
front_v = [(.35,.85,.45,1.95),(2.35,2.85,.45,1.95),(.35,.85,N2+.35,N2+1.85),(2.35,2.85,N2+.35,N2+1.85)]
P1 = (3.55,4.45,0,2.05); V1 = (5.0,6.5,.45,1.95); BF = (XM+E,W-.25,N2+ANT,N2+2.15)
V4 = (.95,1.45,.45,1.95); PB1 = (4.65,6.65,0,2.0); BL = (.70,3.0,N2+ANT,N2+2.15); V12 = (6.25,6.95,N2+.5,N2+1.9)
back = [(.30,1.50,1.10,1.50,2),(3.30,4.80,0,2.0,2),(6.25,6.75,.45,1.95,1),(.70,2.20,N2+.9,N2+1.9,2),(6.25,6.95,N2+.5,N2+1.9,1)]
left = [(5.68,6.88,1.10,1.50,2),(2.90,3.50,1.60,2.0,2),(3.05,3.65,N2+1.5,N2+1.9,2)]
V11 = (4.10,6.10,N2,N2+2.0)
# muros exteriores (con una capa interior blanca de 5 mm)
wall('x',0,XM+E,0,-.15,9,'volumen',front_v,top=roof); wall('y',E,RET+E,XM,-.15,9,'volumen',top=roof)
wall('x',XM+E,W,RET,-.15,9,'ext',[P1,V1,BF],top=roof)
wall('y',RET+E,H,W-E,-.15,9,'ext',[V4,PB1,BL,V12],top=roof)
wall('x',0,W-E,H-E,-.15,9,'ext',[b[:4] for b in back],top=roof); wall('y',E,H-E,0,-.15,9,'ext',[b[:4] for b in left],top=roof)
s = .006
wall('x',E,XM,E,0,N2+CIEL,'int',front_v,th=s); wall('x',XM,W-E,RET+E,0,CIEL,'int',[P1,V1],th=s)
wall('y',RET+E,H-E,W-E-s,0,CIEL,'int',[V4,PB1],th=s); wall('y',Y1,H-E,W-E-s,N2,N2+CIEL,'int',[V12],th=s)
wall('x',E,W-E,H-E-s,0,N2+CIEL,'int',[b[:4] for b in back],th=s); wall('y',E,H-E,E,0,N2+CIEL,'int',[b[:4] for b in left],th=s)
# revestimiento símil madera: tablas verticales de 14 cm sobre el sector de la escalera
import random as rnd; rnd.seed(7)
nt_ = 23; aw = (XM+E+.02)/nt_
for i in range(nt_): wall('x',i*aw+.003,(i+1)*aw-.003,-.022,-.10,9,f'tabla{rnd.randrange(4)}',front_v,th=.022,top=lambda x: roof(x)-.005,n='tabla')
for i in range(2): wall('y',i*.125+.003,(i+1)*.125-.003,XM+E,-.10,9,f'tabla{rnd.randrange(4)}',th=.022,top=lambda x: roof(x)-.005,n='tabla')
for i, (a, b, c, d) in enumerate(front_v): window('x',a,b,0,c,d)
window('x',*V1[:2],RET,*V1[2:],2,-1); window('y',*V4[:2],W-E,*V4[2:],1,1); window('y',*PB1[:2],W-E,*PB1[2:],2,1); window('y',*V12[:2],W-E,*V12[2:],1,1)
for a, b, c, d, h in back: window('x',a,b,H-E,c,d,h,1)
for a, b, c, d, h in left: window('y',a,b,0,c,d,h)
door('x',*P1[:2],RET,0,'puerta')
# interiores planta baja
wall('x',E,2.65,2.05,0,N2,'int'); wall('x',E,2.65,4.20,0,N2,'int'); wall('y',2.05,4.35,2.65,0,N2,'int',[(2.90,3.70,0,2.05)]); door('y',2.90,3.70,2.65,0)
box(2.97,RET+E,2.35,3.15,H-E,CIEL+.02,'int',n='viga')
# losa + cielorraso planta baja, pisos
for r in ((E,S0,XM+E,H-E),(XM,RET+E,W-E,H-E)): box(r[0],r[1],CIEL,r[2],r[3],N2-.02,'cielo',n='losa')
box(E,S0,N2-.02,XM,H-E,N2,'piso',n='piso alto'); box(XM,Y1,N2-.02,W-E,H-E,N2,'piso',n='piso alto')
box(XM,RET+E,N2-.02,W-E,Y1,N2,'hormigon',n='piso balcon'); box(E,E,-.12,XM,H-E,0,'piso',n='piso bajo'); box(XM,RET+E,-.12,W-E,H-E,0,'piso',n='piso bajo')
for a, b in ((3.55,4.45),): box(a,RET,-.12,b,RET+E,0,'hormigon',n='umbral')
box(3.30,H-E,-.12,4.80,H,0,'hormigon',n='umbral'); box(W-E,4.65,-.12,W,6.65,0,'hormigon',n='umbral')
# interiores planta alta
wall('y',RET+E,H-E,XM,N2-.35,9,'ext',[(2.20,2.95,N2,N2+2.05),(3.20,4.0,N2,N2+2.05)],top=roof)
wall('y',E,H-E,XM-s,N2-.35,N2+CIEL,'int',[(2.20,2.95,N2,N2+2.05),(3.20,4.0,N2,N2+2.05)],th=s); wall('y',Y1,H-E,XM+E,N2,N2+CIEL,'int',[(3.20,4.0,N2,N2+2.05)],th=s)
door('y',2.20,2.95,XM,N2); door('y',3.20,4.0,XM,N2)
wall('x',XM+E,W-E,Y1-E,N2,9,'ext',[V11],top=roof); wall('x',XM+E,W-E,Y1,N2,N2+CIEL,'int',[V11],th=s); window('x',*V11[:2],Y1-E,*V11[2:],2,-1)
wall('x',E,1.95,S0,N2,N2+CIEL,'int'); wall('y',S0,4.20,1.95,N2,N2+CIEL,'int',[(3.35,4.05,N2,N2+2.05)]); door('y',3.35,4.05,1.95,N2)
wall('x',E,XM,4.20,N2,N2+CIEL,'int',[(2.17,2.92,N2,N2+2.05)]); door('x',2.17,2.92,4.20,N2)
box(E,E,N2+CIEL,XM,H-E,N2+CIEL+.03,'cielo',n='cielorraso'); box(XM+E,RET+E,N2+CIEL,W-E,H-E,N2+CIEL+.03,'cielo',n='cielorraso')
# techo
v = [(-AL,-AL),(W+AL,-AL),(W+AL,H+AL),(-AL,H+AL)]
mesh('techo',[(x,y,roof(x)) for x,y in v]+[(x,y,roof(x)+.13) for x,y in v],F6,'chapa')
for i in range(43): 
    y = -AL+.1+i*.2; mesh('nervio',[(-AL,y,roof(-AL)+.13),(W+AL,y,roof(W+AL)+.13),(W+AL,y+.04,roof(W+AL)+.13),(-AL,y+.04,roof(-AL)+.13)]+[(-AL,y,roof(-AL)+.155),(W+AL,y,roof(W+AL)+.155),(W+AL,y+.04,roof(W+AL)+.155),(-AL,y+.04,roof(-AL)+.155)],F6,'chapa')
# barandas de balcón (vidrio + pasamanos) hasta 1,00 m
Z = N2+1.0
box(XM+E,RET+.05,N2+ANT,W-.25,RET+.065,Z,'vidrio'); box(XM+E,RET+.035,Z,W-.25,RET+.08,Z+.03,'negro')
box(W-.10,.70,N2+ANT,W-.085,3.0,Z,'vidrio'); box(W-.115,.70,Z,W-.07,3.0,Z+.03,'negro')
# escalera: 16 alzadas de N2/16
A = N2/16
mesh('esc',[(2.99,.40,0),(3.45,.40,0),(3.28,S1+.12,0),(2.99,S1+.12,0),(2.99,.40,A),(3.45,.40,A),(3.28,S1+.12,A),(2.99,S1+.12,A)],F6,'hormigon')
for i in range(2, 9):
    x1 = 2.99-(i-2)*.27; box(x1-.27,E,max(0,A*i-.34),x1,S1,A*i,'hormigon')
box(E,E,A*9-.2,1.1,S1,A*9,'hormigon'); box(E,S1,A*10-.2,1.1,S0,A*10,'hormigon')
for i in range(4): box(1.1+i*.27,S1,A*(11+i)-.34,1.37+i*.27,S0,A*(11+i),'hormigon')
box(2.18,S1,A*15-.2,XM,S0,A*15,'hormigon')
def rail(p, q, h=.92):
    n = max(2, int(math.dist(p[:2], q[:2])/.13))
    for i in range(n+1):
        t = i/n; x, y, z = [p[k]+(q[k]-p[k])*t for k in range(3)]; box(x-.007,y-.007,z,x+.007,y+.007,z+h,'negro',n='baranda')
    mesh('pasamano',[(p[0],p[1]-.02,p[2]+h),(q[0],q[1]-.02,q[2]+h),(q[0],q[1]+.02,q[2]+h),(p[0],p[1]+.02,p[2]+h),(p[0],p[1]-.02,p[2]+h+.03),(q[0],q[1]-.02,q[2]+h+.03),(q[0],q[1]+.02,q[2]+h+.03),(p[0],p[1]+.02,p[2]+h+.03)],F6,'negro')
rail((2.95,S1+.03,A*2),(1.15,S1-.03,A*8.7)); rail((1.12,S1+.03,A*10.5),(2.18,S1+.03,A*14.8)); rail((2.18,S1+.03,A*15),(XM,S1+.03,A*15))
# ---------- cocina ----------
hm = .90
def mueble(x0, y0, x1, y1, front, m='negromate'):
    box(x0,y0,.10,x1,y1,hm-.03,m); box(x0+.04,y0+.04,0,x1-.04,y1-.04,.10,'negro')
mueble(E+.01,5.2,.74,H-E-.01,'x'); mueble(.74,6.56,2.26,H-E-.01,'y'); mueble(2.26,5.67,2.84,H-E-.01,'x','roble')
box(E+.01,5.18,hm-.03,.76,H-E-.01,hm,'mesada',.003); box(.76,6.54,hm-.03,2.24,H-E-.01,hm,'mesada',.003); box(2.24,5.65,hm-.03,3.15,H-E-.01,hm,'mesada',.003)
for y in (5.7,6.2): box(.735,y,.12,.742,y+.006,hm-.05,'junta')
for x in (1.25,1.6): box(x,6.553,.12,x+.006,6.562,hm-.05,'junta')
for y in (6.15,6.65): box(2.838,y,.12,2.845,y+.006,hm-.05,'junta')
box(1.60,6.55,.12,2.16,6.58,hm-.06,'inox'); box(1.62,6.64,hm,2.14,7.06,hm+.012,'negro')
box(.27,6.02,hm-.001,.67,6.55,hm+.004,'inox',.002); cyl(.24,6.28,hm,hm+.28,.012,'negro'); box(.24,6.268,hm+.27,.44,6.292,hm+.29,'negro')
box(E+.03,4.42,.02,.83,5.10,1.80,'inox',.01); box(.83,4.45,1.10,.845,4.47,1.75,'negro')
box(1.55,6.80,1.75,2.21,H-E-.01,CIEL,'inox',.005)
for y in (5.93,6.48):
    cyl(3.36,y,.62,.66,.17,'roble')
    for dx, dy in ((-.11,-.11),(.11,-.11),(.11,.11),(-.11,.11)): cyl(3.36+dx,y+dy,0,.62,.011,'negro',12)
# ---------- living comedor ----------
box(4.15,1.55,.001,6.65,3.95,.015,'alfombra')
box(4.36,1.91,.10,5.03,3.49,.30,'tela',.02); box(4.15,1.70,.08,4.37,3.70,.80,'tela',.05)
for a, b in ((1.70,1.90),(3.50,3.70)): box(4.375,a,.08,5.05,b,.58,'tela',.04)
for a in (1.92,2.71): box(4.38,a,.30,5.06,a+.77,.44,'tela',.05)
box(5.45,2.25,.30,6.0,3.15,.34,'roble',.005); 
for x in (5.5,5.92):
    for y in (2.3,3.07): box(x,y,.015,x+.03,y+.03,.30,'negro')
box(6.74,1.75,.18,7.13,3.55,.50,'roble',.005); box(7.08,1.93,1.0,7.13,3.38,1.82,'negro',.004)
tx, ty = 5.45, 5.55
box(tx-.45,ty-.85,.72,tx+.45,ty+.85,.76,'roble',.006)
for a in (-.38,.33):
    for b in (-.78,.73): box(tx+a,ty+b,0,tx+a+.05,ty+b+.05,.72,'negro')
def silla(x, y, d):
    box(x-.21,y-.21,.44,x+.21,y+.21,.48,'roble',.01); xb = x+d*.20; box(min(xb,xb-d*.03),y-.21,.62,max(xb,xb-d*.03),y+.21,.84,'roble',.01)
    for a in (-.19,.17):
        for b in (-.19,.17): box(x+a,y+b,0,x+a+.022,y+b+.022,.84 if (a>0) == (d>0) else .44,'negro')
for y in (ty-.48,ty+.05,ty+.55): silla(tx-.62,y,-1); silla(tx+.62,y,1)
for y in (ty-.45,ty+.45): cyl(tx,y,1.62,1.84,.11,'negro'); cyl(tx,y,1.615,1.62,.09,'luz'); cyl(tx,y,1.84,CIEL,.004,'negro',8)
# cama hab 1
box(4.5,5.0,N2+.05,6.1,7.05,N2+.30,'roble',.01); box(4.52,5.02,N2+.30,6.08,7.0,N2+.55,'blanco',.05)
# ---------- galería ----------
GX, GY = W+3.5, H+3.0
box(W,.30,-.14,GX,GY,-.02,'hormigon',n='galeria'); box(E,H,-.14,W,GY-E,-.02,'hormigon',n='galeria'); box(.60,GY-E,-.14,W,GY,-.02,'hormigon',n='galeria')
# techo de chapa negra a la vista: cae desde la casa hacia afuera en los dos lados, limatesa en la esquina
G0, PEN = 2.93, .10          # altura bajo chapa contra la casa y pendiente (estimadas)
U = lambda d: G0-PEN*d
X9, Y9 = GX+.10, GY+.10
def chapa(vs):               # vs: (x, y, distancia a la casa)
    n = len(vs); fs = [tuple(range(n)), tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    mesh('chapa galeria',[(x,y,U(d)) for x,y,d in vs]+[(x,y,U(d)+.02) for x,y,d in vs],fs,'chapanegra')
chapa([(W,.25,0),(X9,.25,X9-W),(X9,Y9,X9-W),(W+Y9-H,Y9,Y9-H),(W,H,0)]); chapa([(-.05,H,0),(W,H,0),(W+Y9-H,Y9,Y9-H),(-.05,Y9,Y9-H)])
def viga(p, q, b=.05, h=.10, m='negro', dz=0):   # p, q: (x, y, d); corre bajo la chapa
    vx, vy = q[0]-p[0], q[1]-p[1]; L = math.hypot(vx, vy); nx, ny = -vy/L*b/2, vx/L*b/2
    lo = [(p[0]+nx,p[1]+ny,U(p[2])),(q[0]+nx,q[1]+ny,U(q[2])),(q[0]-nx,q[1]-ny,U(q[2])),(p[0]-nx,p[1]-ny,U(p[2]))]
    mesh('viga galeria',[(x,y,z-h+dz) for x,y,z in lo]+[(x,y,z+dz) for x,y,z in lo],F6,m)
y = .35
while y < Y9: viga((W+max(0,y-H),y,max(0,y-H)),(X9,y,X9-W),.035,.018,'chapanegra',.036); y += .2
x = .02
while x < W+Y9-H: viga((x,H+max(0,x-W),max(0,x-W)),(x,Y9,Y9-H),.035,.018,'chapanegra',.036); x += .2
viga((W,H,0),(W+Y9-H,Y9,Y9-H),.16,.02,'chapanegra',.05); viga((W,H,0),(GX-.6,GY-.1,2.9),.06,.12)
for d in (.03,.9,1.8,2.65): viga((W+d,.30,d),(W+d,H+min(d,2.9),d),.04,.05); viga((E,H+d,d),(W+d,H+d,d),.04,.05)
viga((GX-.1,.30,3.4),(GX-.1,GY,3.4),.08,.14); viga((E,GY-.1,2.9),(GX-.6,GY-.1,2.9),.08,.14); viga((GX-.6,GY-.1,2.9),(GX-.1,GY-.1,3.4),.08,.14)
for y in (.35,3.6,6.9): viga((W,y,0),(GX-.1,y,3.4))
for x in (3.9,W): viga((x,H,0),(x,GY-.1,2.9))
for x, y, d in ((GX-.1,.35,3.4),(GX-.1,3.6,3.4),(GX-.1,6.9,3.4),(GX-.1,GY-.1,3.4),(W,GY-.1,2.9),(3.9,GY-.1,2.9)): box(x-.05,y-.05,-.02,x+.05,y+.05,U(d)-.13,'negro',n='columna')
mesh('pared parrilla',[(0,H,-.14),(E,H,-.14),(E,GY,-.14),(0,GY,-.14),(0,H,U(0)-.01),(E,H,U(0)-.01),(E,GY,U(3)-.01),(0,GY,U(3)-.01)],F6,'ext'); box(E,GY-E,-.14,.60,GY,U(3)-.01,'ext')
# parrilla de 1,80
p0, p1 = GY-E-1.8, GY-E; xp = E+.70
box(E,p0,-.02,xp,p0+.12,.85,'grisparrilla'); box(E,p1-.12,-.02,xp,p1,.85,'grisparrilla'); box(E,p0,.80,xp,p1,.90,'hormigon')
box(E,p0,.90,xp,p0+.12,1.75,'grisparrilla'); box(E,p1-.12,.90,xp,p1,1.75,'grisparrilla'); box(E,p0+.12,.90,E+.08,p1-.12,1.75,'brasa')
box(E,p0,1.75,xp,p1,1.83,'negro')
mesh('frente parrilla',[(E,p0,1.83),(xp,p0,1.83),(xp,p1,1.83),(E,p1,1.83)]+[(x,y,U(y-H)-.01) for x,y in ((E,p0),(xp,p0),(xp,p1),(E,p1))],F6,'ext')   # recta hasta el techo
box(E,p0+.60,2.40,E+.40,p1-.60,3.6,'ext'); box(E-.05,p0+.55,3.7,E+.45,p1-.55,3.74,'negro'); 
for a in (p0+.62,p1-.66): box(E+.02,a,3.6,E+.06,a+.04,3.7,'negro')
for i in range(30): box(E+.12,p0+.18+i*.05,1.08,xp-.05,p0+.188+i*.05,1.088,'inox')
# barra con bacha y lavarropas
bx = E+.70+1.10
box(bx+.02,p0+.02,-.02,bx+.58,p1-.02,.87,'roble'); box(bx,p0,.87,bx+.60,p1,.90,'mesada',.003)
box(bx+.10,p1-.65,.899,bx+.50,p1-.15,.905,'inox',.002); cyl(bx+.52,p1-.40,.90,1.15,.012,'negro'); box(bx+.34,p1-.412,1.14,bx+.52,p1-.388,1.16,'negro')
box(E+.05,H+.05,-.02,E+.65,H+.65,.83,'blanco',.01); o = cyl(0,0,0,.01,.18,'negro'); o.rotation_euler = (0,math.pi/2,0); o.location = (E+.653,-(H+.35),.42)
# ---------- terreno ----------
mesh('terreno',[(-900,-900,-.15),(900,-900,-.15),(900,900,-.15),(-900,900,-.15)],[(0,1,2,3)],'pasto')
box(3.45,-7,-.15,4.55,RET,-.07,'hormigon',n='vereda')
import random; random.seed(4)
for x, y, h in ((-9,-1,7),(-12,8,9),(-7,20,8),(3,27,9),(13,25,8),(24,17,9),(25,3,8),(-15,-9,8),(-3,31,10),(19,30,10)):
    cyl(x,y,-.2,h*.55,.16,'tronco',10)
    for _ in range(14):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=h*random.uniform(.12,.2), location=(x+random.uniform(-1.2,1.2),-y+random.uniform(-1.2,1.2),h*random.uniform(.5,.9)))
        o = bpy.context.object; o.data.materials.append(M['hoja']); t = bpy.data.textures.new('t','CLOUDS'); t.noise_scale = .22
        d = o.modifiers.new('d','DISPLACE'); d.texture = t; d.strength = .9
        for q in o.data.polygons: q.use_smooth = True
# ---------- luz ----------
w = bpy.data.worlds.new('cielo'); sc.world = w; w.use_nodes = True; nt = w.node_tree
bg = next(q for q in nt.nodes if q.type == 'BACKGROUND'); sk = nt.nodes.new('ShaderNodeTexSky')
sk.sky_type = 'MULTIPLE_SCATTERING' if 'MULTIPLE_SCATTERING' in sk.bl_rna.properties['sky_type'].enum_items else 'NISHITA'
sk.sun_disc = False; sk.sun_elevation = math.radians(38); nt.links.new(sk.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .12
sun = bpy.data.objects.new('sol', bpy.data.lights.new('sol','SUN')); sun.data.energy = 3.2; sun.data.angle = .01; sun.data.color = (1,.93,.82); sc.collection.objects.link(sun)
def soles(ax, el):
    d = Vector((math.cos(el)*math.cos(ax), -math.cos(el)*math.sin(ax), math.sin(el))); sun.rotation_euler = d.to_track_quat('Z','Y').to_euler()
def area(x, y, z, sx, sy, e):
    l = bpy.data.lights.new('a','AREA'); l.shape = 'RECTANGLE'; l.size = sx; l.size_y = sy; l.energy = e; l.color = (1,.9,.78)
    o = bpy.data.objects.new('a', l); o.location = (x,-y,z); sc.collection.objects.link(o); o.visible_camera = False
for a in ((5.2,2.6,2.57,1.5,1.5,28),(5.2,5.6,2.57,1.2,1.2,18),(1.5,5.9,2.57,1.2,1.0,18),(1.5,8.9,2.57,1,1,14)): area(*a)
# ---------- vistas ----------  (cámara, mira, lente mm, exposición, azimut del sol, elevación)
VISTAS = {
 'frente': ((13.5,-10.5,1.7),(5.0,3.0,2.7),30,.0,-60,38),
 'fondo': ((16.0,17.5,2.2),(5.2,6.6,2.3),30,.0,50,38),
 'aerea': ((17,17,12),(5.0,5.2,1.6),33,.0,40,48),
 'living': ((5.0,9.0,1.5),(4.85,1.0,1.18),25,1.7,60,35,2.0),    # último valor: corte de cámara (saca la pared de atrás)
 'cocina': ((9.1,5.15,1.5),(1.0,5.25,1.15),25,1.7,60,35,2.1),
 'planta': ((3.65,3.65,14),(3.65,3.65,0),0,.7,60,60,11.9),        # desde arriba, cortada a 2,10 m
 'parrilla': ((6.6,9.3,1.6),(.6,8.6,1.25),21,1.3,60,30),
}
args = sys.argv[1:]; out = args.pop(0); opt = lambda k, d: int(args.pop(args.index(k)+1)) if k in args else d
ns, an = opt('--muestras', 96), opt('--ancho', 1600)
views = [a for a in args if a in VISTAS]
sc.render.engine = 'CYCLES'; sc.cycles.samples = ns; sc.cycles.use_denoising = True; sc.cycles.adaptive_threshold = .04; sc.cycles.max_bounces = 8; sc.cycles.transparent_max_bounces = 16
sc.cycles.sample_clamp_indirect = 5; sc.render.resolution_x = an; sc.render.resolution_y = an*5//8; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
for n in views:
    p, t, l, ex, az, el, *ck = VISTAS[n]; top = n == 'planta'; cam.data.type = 'ORTHO' if top else 'PERSP'; cam.data.ortho_scale = 12.6
    if not top: cam.data.lens = l
    for o in sc.objects: o.hide_render = top and o.type == 'MESH' and min((o.matrix_world @ Vector(c)).z for c in o.bound_box) > 1.6
    cam.location = (p[0],-p[1],p[2])
    cam.rotation_euler = (Vector((t[0],-t[1],t[2]))-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.clip_start = ck[0] if ck else .05
    if top: cam.rotation_euler = (0,0,0)
    soles(math.radians(az), math.radians(el)); sc.view_settings.exposure = ex
    sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 93
    sc.render.filepath = os.path.join(out, n+'.jpg'); bpy.ops.render.render(write_still=True)
