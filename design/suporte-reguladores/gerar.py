# Base para 4 reguladores LM2596 (modulo ZX-052 com display) sobre a chapa preta do HP 815mfp.
# TODAS as medidas sao ESTIMADAS por foto (sem paquimetro). Furos viram rasgos para absorver o erro.
# Ajuste os parametros abaixo quando tiver as medidas reais e rode de novo: python3 gerar.py
import math, ezdxf, trimesh
from shapely.geometry import box, Point, LineString
from shapely.ops import unary_union
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

# --- chapa do scanner (estimado pelas fotos IMG_6303..6308) ---
CHAPA_FURO_DX = 112.0   # distancia horizontal entre furos esq/dir, centro a centro
CHAPA_FURO_DY = 21.0    # distancia vertical entre os 2 furos de cada lado
FURO_FIX_D   = 3.4      # furo passante para parafuso M3
RASGO_FOLGA  = 4.0      # +/- mm de folga nos rasgos (erro da estimativa)
# --- modulo regulador (estimado pela foto IMG_6309, tipico 66x36 mm) ---
MOD_W, MOD_H = 66.0, 39.0
MOD_FURO_DX, MOD_FURO_DY = 60.0, 33.0   # furos dos cantos, centro a centro (estimado)
# --- base ---
GAP = 8.0; MARGEM = 8.0; ESP = 3.0
BASE_W = 2*MOD_W + GAP + 2*MARGEM
BASE_H = 2*MOD_H + GAP + 2*MARGEM + (CHAPA_FURO_DY + 14.0)   # faixa inferior com os rasgos da chapa
cx, cy = BASE_W/2, 0.0

def slot(p, q, d):  # rasgo entre p e q com largura d
    return LineString([p, q]).buffer(d/2, cap_style=1)

shape = box(0, 0, BASE_W, BASE_H)
cuts = []
# rasgos da fixacao na chapa (horizontais, com folga), faixa inferior
yb = 7.0
for sx in (-1, 1):
    x = cx + sx*CHAPA_FURO_DX/2
    for y in (yb, yb + CHAPA_FURO_DY):
        cuts.append(slot((x-RASGO_FOLGA, y), (x+RASGO_FOLGA, y), FURO_FIX_D))
# modulos 2x2
mods = []
y0 = CHAPA_FURO_DY + 14.0 + MARGEM
for r in range(2):
    for c in range(2):
        mx = MARGEM + c*(MOD_W+GAP); my = y0 + r*(MOD_H+GAP)
        mods.append((mx, my))
        for fx in (-1, 1):
            for fy in (-1, 1):
                px = mx + MOD_W/2 + fx*MOD_FURO_DX/2; py = my + MOD_H/2 + fy*MOD_FURO_DY/2
                cuts.append(slot((px-2, py), (px+2, py), 3.2))   # rasgo curto: M3 + folga
        # janela de ventilacao sob o modulo (longe dos furos)
        cuts.append(box(mx+12, my+8, mx+MOD_W-12, my+MOD_H-8))
# furinhos para abracadeira (passar fios) entre os modulos
for x in (BASE_W/2 - 4, BASE_W/2 + 4):
    for y in (y0+MOD_H/2, y0+MOD_H+GAP+MOD_H/2):
        cuts.append(Point(x, y).buffer(1.6))
part = shape.difference(unary_union(cuts))

# --- etiquetas (texto em relevo 0.6 mm no STL; camada GRAVAR no DXF) ---
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from shapely.geometry import Polygon
from shapely import affinity
ROTULOS = ["5.3 V", "3.3 V", "24 V", "12 V"]   # ordem: baixo-esq, baixo-dir, cima-esq, cima-dir
TXT_H = 5.0
def texto(s, x, y):
    tp = TextPath((0, 0), s, size=TXT_H, prop=FontProperties(family="DejaVu Sans", weight="bold"))
    polys = []
    for verts in tp.to_polygons():
        if len(verts) >= 3: polys.append(Polygon(verts))
    # anel externo menos buracos (letras como 'e','o')
    polys.sort(key=lambda p: -p.area); geom = None
    for p in polys:
        if geom is None: geom = p
        elif geom.contains(p): geom = geom.difference(p)
        else: geom = geom.union(p)
    b = geom.bounds
    return affinity.translate(geom, x - (b[0]+b[2])/2, y - (b[1]+b[3])/2)
etiquetas = []
for (mx, my), s in zip(mods, ROTULOS):
    etiquetas.append((s, mx + MOD_W/2, my - GAP/2 - 0.2))   # logo abaixo de cada modulo

# DXF (corte a laser, acrilico 3 mm)
doc = ezdxf.new(); msp = doc.modelspace()
def add(poly):
    for ring in [poly.exterior, *poly.interiors]:
        msp.add_lwpolyline(list(ring.coords), close=True)
add(part)
for (txt, x, y) in etiquetas:
    msp.add_text(txt, dxfattribs={"height": TXT_H, "layer": "GRAVAR"}).set_placement((x, y), align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)
doc.saveas("base-4-reguladores.dxf")
# STL (impressao 3D)
m = trimesh.creation.extrude_polygon(part, ESP)
partes = [m]
for (txt, x, y) in etiquetas:
    g = texto(txt, x, y)
    for p in (g.geoms if hasattr(g, "geoms") else [g]):
        t = trimesh.creation.extrude_polygon(p, 0.6); t.apply_translation([0, 0, ESP]); partes.append(t)
trimesh.util.concatenate(partes).export("base-4-reguladores.stl")
# PNG de conferencia
fig, ax = plt.subplots(figsize=(9, 7), dpi=120)
for ring in [part.exterior, *part.interiors]:
    xs, ys = ring.xy; ax.plot(xs, ys, "k", lw=1)
for (mx, my) in mods:
    ax.add_patch(plt.Rectangle((mx, my), MOD_W, MOD_H, fill=False, ls="--", ec="#1f5fbf"))
    ax.text(mx+MOD_W/2, my+MOD_H/2, "LM2596\n66x39 (est.)", ha="center", va="center", fontsize=7, color="#1f5fbf")
ax.text(cx, yb-5.5, f"rasgos p/ chapa: {CHAPA_FURO_DX:.0f} x {CHAPA_FURO_DY:.0f} mm (est.) ±{RASGO_FOLGA:.0f}", ha="center", fontsize=8, color="#a33")
for (txt, x, y) in etiquetas:
    ax.text(x, y, txt, ha="center", va="center", fontsize=10, weight="bold", color="#b35c00")
ax.set_aspect("equal"); ax.set_title(f"Base 4 reguladores — {BASE_W:.0f} x {BASE_H:.0f} x {ESP:.0f} mm  (medidas ESTIMADAS por foto)", fontsize=10)
ax.set_xlabel("mm"); ax.grid(alpha=.2)
plt.tight_layout(); plt.savefig("base-4-reguladores.png")
print(f"base {BASE_W:.1f} x {BASE_H:.1f} x {ESP} mm; watertight={m.is_watertight}")
