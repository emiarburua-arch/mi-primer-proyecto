"""Funciones de dibujo compartidas por los planos (1:50, medidas en metros)."""
MED = set()   # tramos (desde, hasta) con medida dada por el dueño: se acotan en negro
K, OX, OY = 20, 31, 36     # 1 m = 20 mm (1:50)
o = []
PRO = '#2e7d4f'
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
