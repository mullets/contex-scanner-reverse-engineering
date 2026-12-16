# v4 (16/dez 17h50): SUPORTE DA FONTE ATX no lugar da PPQ-1003D. Preso nos 4 furos originais da PPQ.
# PPQ = datasheet (FATO). ATX = padrão 150 x 86 x 140 (FATO do padrão; conferir a unidade). Resto = projeto.
import numpy as np, ezdxf, trimesh, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle, Circle, Polygon
from shapely.geometry import box, Point
from shapely.ops import unary_union
PW, PH, HE, HD = 177.8, 107.95, 6.35, 3.96            # PPQ: placa e furos
AW, AD, AH = 150.0, 140.0, 86.0                       # ATX: largura, fundo, altura
FOL = 1.0                                             # folga em volta da ATX
BW, BD, ESP = PW, AD + 2*FOL + 6, 3.0                 # base: 177,8 x 148
AX0, AY0 = (BW - AW)/2, 3.0 + FOL                     # canto da ATX na base
holes = [(HE, HE), (PW-HE, HE), (HE, PH-HE), (PW-HE, PH-HE)]
WALL, WH, CL_ = 3.0, 12.0, 25.0                       # cantoneiras: espessura, altura, braço
STRAP = 26.0                                          # fita/abraçadeira de 25 mm
straps = [AY0 + 34, AY0 + AD - 16]   # longe dos furos da PPQ (y 6,35 e 101,6)
cuts = [Point(h).buffer(HD/2) for h in holes]
for y in straps:                                      # rasgos para a fita, dos dois lados da ATX
    for x in (AX0 - FOL - WALL - 6, AX0 + AW + FOL + WALL + 1):
        cuts.append(box(x, y - STRAP/2, x + 4, y + STRAP/2))
for i in range(5):                                    # ventilação sob a ATX, longe dos furos
    for j in range(2):
        x = AX0 + 22 + i*23; y = AY0 + 28 + j*46
        cuts.append(box(x, y, x + 14, y + 36))
base = box(0, 0, BW, BD).difference(unary_union(cuts))
def cant(x, y, sx, sy):                               # cantoneira em L no canto (sx,sy = para onde abre)
    a = box(min(x, x + sx*CL_), min(y, y + sy*WALL), max(x, x + sx*CL_), max(y, y + sy*WALL))
    b = box(min(x, x + sx*WALL), min(y, y + sy*CL_), max(x, x + sx*WALL), max(y, y + sy*CL_))
    return a.union(b)
xa, xb, ya, yb = AX0 - FOL, AX0 + AW + FOL, AY0 - FOL, AY0 + AD + FOL
walls = [cant(xa, ya, 1, 1).buffer(0).difference(box(xa, ya, xa+CL_, ya+CL_)) if False else None]
walls = [box(xa-WALL, ya-WALL, xa+CL_, ya), box(xa-WALL, ya-WALL, xa, ya+CL_),
         box(xb-CL_, ya-WALL, xb+WALL, ya), box(xb, ya-WALL, xb+WALL, ya+CL_),
         box(xa-WALL, yb, xa+CL_, yb+WALL), box(xa-WALL, yb-CL_, xa, yb+WALL),
         box(xb-CL_, yb, xb+WALL, yb+WALL), box(xb, yb-CL_, xb+WALL, yb+WALL)]
wall = unary_union(walls)
doc = ezdxf.new(); msp = doc.modelspace()
for r in [base.exterior, *base.interiors]: msp.add_lwpolyline(list(r.coords), close=True)
doc.saveas("v4-suporte-atx.dxf")
m = trimesh.creation.extrude_polygon(base, ESP)
w = [trimesh.creation.extrude_polygon(p, WH) for p in getattr(wall, "geoms", [wall])]
for k in w: k.apply_translation([0, 0, ESP])
trimesh.util.concatenate([m, *w]).export("v4-suporte-atx.stl")

MM = 1/25.4; K = "#111"; T = .25; V = .6
PHN = dict(color="#666", lw=.35, ls=(0, (10, 2, 2, 2)))
def setup(fig, x, y, w, h, esc):            # eixo em mm de modelo, colocado na folha em escala 1:esc
    a = fig.add_axes([x/420, y/297, w/esc/420, h/esc/297]); a.set_xlim(0, w); a.set_ylim(0, h); a.set_aspect("equal"); a.axis("off"); return a
def frame(fig, titulo, esc):
    b = fig.add_axes([0, 0, 1, 1]); b.set_xlim(0, 420); b.set_ylim(0, 297); b.axis("off")
    b.add_patch(Rectangle((10, 10), 400, 277, fill=False, lw=1, ec=K))
    b.add_patch(Rectangle((250, 10), 160, 30, fill=False, lw=V, ec=K))
    for yy in (20, 30): b.plot([250, 410], [yy, yy], color=K, lw=.25)
    b.plot([350, 350], [10, 30], color=K, lw=.25)
    b.text(253, 35, "CAMP — HP 815mfp — suporte da fonte ATX no lugar da PPQ-1003D", fontsize=6.5, weight="bold", va="center")
    b.text(253, 25, titulo, fontsize=6, va="center"); b.text(353, 25, f"Escala 1:{esc} (A3)", fontsize=6, va="center")
    b.text(253, 15, "Medidas em mm — 16/12/2026 — v4", fontsize=6, va="center"); b.text(353, 15, "3º diedro", fontsize=6, va="center")
    return b
def body(a, lw=V):
    for r in [base.exterior, *base.interiors]:
        xs, ys = r.xy; a.plot(xs, ys, color=K, lw=lw if r is base.exterior else T, zorder=3)
    for g in getattr(wall, "geoms", [wall]):
        xs, ys = g.exterior.xy; a.fill(xs, ys, fc="#d0d0d0", ec=K, lw=lw, zorder=4)
    for hx, hy in holes:
        for d in ((-6, 0, 6, 0), (0, -6, 0, 6)): a.plot([hx+d[0], hx+d[2]], [hy+d[1], hy+d[3]], color="#777", lw=.18, ls=(0, (8, 2, 1.5, 2)))
def dim(a, p, q, off, txt, vert=False, fs=6.5):
    (x1, y1), (x2, y2) = p, q; ap = dict(arrowstyle="<|-|>,head_length=1.2,head_width=.35", lw=.3, color=K, shrinkA=0, shrinkB=0)
    if not vert:
        y = y1 + off; [a.plot([x, x], [yy, y + np.sign(off)*1.5], color=K, lw=.18) for x, yy in ((x1, y1), (x2, y2))]
        a.annotate("", (x1, y), (x2, y), arrowprops=ap); a.text((x1+x2)/2, y + (1 if off > 0 else -1), txt, ha="center", va="bottom" if off > 0 else "top", fontsize=fs)
    else:
        x = x1 + off; [a.plot([xx, x + np.sign(off)*1.5], [y, y], color=K, lw=.18) for xx, y in ((x1, y1), (x2, y2))]
        a.annotate("", (x, y1), (x, y2), arrowprops=ap); a.text(x + (-1 if off < 0 else 1), (y1+y2)/2, txt, ha="right" if off < 0 else "left", va="center", rotation=90, fontsize=fs)
pdf = PdfPages("v4-suporte-atx-A3.pdf")
# ---------- FOLHA 1: gabarito 1:1 ----------
f1 = plt.figure(figsize=(420*MM, 297*MM)); frame(f1, "Folha 1/2 — gabarito da base, imprimir a 100%", 1)
a = setup(f1, 60, 80, BW+40, BD+40, 1); a.set_xlim(-20, BW+20); a.set_ylim(-20, BD+20)
body(a); a.add_patch(Rectangle((0, 0), PW, PH, fill=False, ec="#c00", lw=.4, ls=(0, (2, 1.5))))
a.text(PW-1, PH+1.5, "área da PPQ-1003D", color="#c00", fontsize=6, ha="right")
dim(a, (0, BD), (BW, BD), 8, "177,8"); dim(a, (0, 0), (0, BD), -8, f"{BD:.0f}", vert=True)
b = f1.axes[0]
b.plot([260, 340], [60, 60], color=K, lw=1.2); [b.plot([x, x], [58, 62], color=K, lw=.8) for x in range(260, 341, 10)]
b.text(300, 64, "barra de 80 mm: conferir com régua depois de imprimir", ha="center", fontsize=7)
pdf.savefig(f1)
# ---------- FOLHA 2: projeções 1:2 ----------
E = 2
f2 = plt.figure(figsize=(420*MM, 297*MM)); b = frame(f2, "Folha 2/2 — projeções", E)
# planta
a = setup(f2, 40, 130, BW+60, BD+50, E); a.set_xlim(-30, BW+30); a.set_ylim(-25, BD+25)
body(a, lw=.7)
a.add_patch(Rectangle((AX0, AY0), AW, AD, fill=False, zorder=5, **PHN))
a.text(AX0+AW/2, AY0+AD/2, "ATX\n150 × 140", ha="center", va="center", fontsize=6.5, color="#555", zorder=6)
a.add_patch(Rectangle((0, 0), PW, PH, fill=False, ec="#c00", lw=.4, ls=(0, (2, 1.5)), zorder=6))
for y in straps: a.plot([AX0-FOL-WALL-4, AX0+AW+FOL+WALL+3], [y, y], color="#1a8a4a", lw=.5, ls=(0, (4, 2)), zorder=6)
dim(a, (0, BD), (BW, BD), 12, "177,8", fs=5.5); dim(a, (HE, BD), (PW-HE, BD), 5, "165,1", fs=5.5)
dim(a, (0, 0), (0, BD), -16, f"{BD:.0f}", vert=True, fs=5.5); dim(a, (0, HE), (0, PH-HE), -7, "95,25", vert=True, fs=5.5)
dim(a, (AX0, 0), (AX0+AW, 0), -9, "150 + folga 1", fs=5.5)
a.text(HE+3, HE-3.5, "4× Ø3,96", fontsize=5.5)
b.text(40, 130 + (BD+50)/E + 4, "PLANTA", fontsize=9, weight="bold")
# frente
FH = ESP + AH + 20
a = setup(f2, 40, 50, BW+60, FH+20, E); a.set_xlim(-30, BW+30); a.set_ylim(-12, FH+8)
a.add_patch(Rectangle((0, 0), BW, ESP, fill=False, ec=K, lw=.7))
for x in (AX0-FOL-WALL, AX0+AW+FOL): a.add_patch(Rectangle((x, ESP), WALL, WH, fc="#d0d0d0", ec=K, lw=.7))
a.add_patch(Rectangle((AX0, ESP), AW, AH, fill=False, **PHN)); a.text(AX0+AW/2, ESP+AH/2, "ATX (altura 86)", ha="center", fontsize=6.5, color="#555")
dim(a, (BW, 0), (BW, ESP+AH), 12, f"{ESP+AH:.0f}", vert=True, fs=5.5)
dim(a, (0, ESP), (0, ESP+WH), -6, f"{WH:.0f}", vert=True, fs=5.5); dim(a, (0, 0), (0, ESP), -16, "3", vert=True, fs=5.5)
b.text(40, 50 + (FH+20)/E + 2, "FRENTE", fontsize=9, weight="bold")
# lateral direita
a = setup(f2, 175, 50, BD+40, FH+20, E); a.set_xlim(-20, BD+20); a.set_ylim(-12, FH+8)
a.add_patch(Rectangle((0, 0), BD, ESP, fill=False, ec=K, lw=.7))
for y in (ya-WALL, yb): a.add_patch(Rectangle((y, ESP), WALL, WH, fc="#d0d0d0", ec=K, lw=.7))
a.add_patch(Rectangle((AY0, ESP), AD, AH, fill=False, **PHN)); a.text(AY0+AD/2, ESP+AH/2, "ATX (fundo 140)", ha="center", fontsize=6.5, color="#555")
a.plot([0, PH], [-3, -3], color="#c00", lw=1.2); a.text(PH/2, -8, "área da PPQ (107,95)", color="#c00", fontsize=5.5, ha="center")
dim(a, (0, ESP+AH+6), (BD, ESP+AH+6), 3, f"{BD:.0f}", fs=5.5)
b.text(175, 50 + (FH+20)/E + 2, "LATERAL DIREITA", fontsize=9, weight="bold")
notas = ["NOTAS",
 "1. Base presa nos 4 furos originais da PPQ-1003D (Ø3,96; 165,1 × 95,25) sobre os espaçadores originais.",
 "   Parafusar a base ANTES de pôr a ATX: os parafusos ficam embaixo dela.",
 "2. ATX padrão 150 × 86 × 140 (conferir na unidade). 4 cantoneiras de 12 mm, folga de 1 mm.",
 "3. Duas fitas de 25 mm (velcro ou abraçadeira) pelos rasgos laterais (verde).",
 "4. A base passa ~40 mm da área da PPQ no sentido do fundo da ATX (Rafael: cabe).",
 "5. Janelas de ar sob a ATX. Não cobrir o ventilador da ATX.",
 "6. PETG/ABS, base de 3 mm, 100% de preenchimento perto dos furos.",
 "7. Os 4 reguladores ficam na base v3 (faixa preta)."]
for i, t in enumerate(notas): b.text(255, 270-5.4*i, t, fontsize=6.2 if i else 8, weight="bold" if i == 0 else "normal")
pdf.savefig(f2); pdf.close()
f2.savefig("v4-suporte-atx.png", dpi=150); f1.savefig("v4-gabarito-1-1.png", dpi=80)
print("ok", BW, BD)
