# v2 (16/dez 17h31): so a AREA PRETA da chapa pode ser usada -> retangulo ~170 x 44 mm (ESTIMADO por foto).
# 4 modulos 66x39 nao cabem lado a lado em 44 mm de altura -> 2 andares de 2 modulos.
import numpy as np, ezdxf, trimesh, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from shapely.geometry import box, Point, LineString
from shapely.ops import unary_union
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from shapely.geometry import Polygon
from shapely import affinity
# ---- medidas (ESTIMADAS por foto IMG_6303..6311) ----
AREA_W, AREA_H = 170.0, 44.0          # area preta util
FURO_DX, FURO_DY = 112.0, 21.0        # furos da chapa
MOD_W, MOD_H = 66.0, 39.0; MFX, MFY = 60.0, 33.0
GAP = 6.0; ESP = 3.0; FOLGA = 4.0
W = 2*MOD_W + GAP + 8.0               # 146 mm
H = AREA_H - 2.0                      # 42 mm (1 mm de folga em cada lado)
cx, cy = W/2, H/2
ALT = dict(chapa=1.5, base=ESP, esp_mod=6.0, pcb=1.6, comp=13.0, esp_andar=28.0)
def slot(p, q, d): return LineString([p, q]).buffer(d/2)
def placa(rotulos, com_furos_chapa):
    cuts = []
    mods = [(4.0, (H-MOD_H)/2), (4.0+MOD_W+GAP, (H-MOD_H)/2)]
    for (mx, my) in mods:
        for fx in (-1, 1):
            for fy in (-1, 1):
                px, py = mx+MOD_W/2+fx*MFX/2, my+MOD_H/2+fy*MFY/2
                cuts.append(slot((px-2, py), (px+2, py), 3.2))
        lado = 0 if mx < W/2 else 1      # janela longe dos rasgos da chapa (lado externo)
        x1, x2 = (mx+24, mx+MOD_W-10) if lado == 0 else (mx+10, mx+MOD_W-24)
        cuts.append(box(x1, my+9, x2, my+MOD_H-9))       # ventilacao
    if com_furos_chapa:   # rasgos para os 4 furos da chapa (ficam sob os modulos: usar parafuso escareado)
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = cx+sx*FURO_DX/2, cy+sy*FURO_DY/2
                cuts.append(slot((x-FOLGA, y), (x+FOLGA, y), 3.4))
    # 4 furos de canto para os espacadores do 2o andar
    for x in (2.2, W-2.2):
        for y in (3.0, H-3.0):
            pass
    for y in (H/2-8, H/2+8):
        cuts.append(Point(W/2, y).buffer(1.7))   # 2 espacadores entre andares, no vao entre os modulos
    part = box(0, 0, W, H).difference(unary_union(cuts))
    return part, mods
def txtpoly(s, x, y, h=4.0):
    tp = TextPath((0, 0), s, size=h, prop=FontProperties(family="DejaVu Sans", weight="bold"))
    ps = sorted([Polygon(v) for v in tp.to_polygons() if len(v) >= 3], key=lambda p: -p.area); g = None
    for p in ps: g = p if g is None else (g.difference(p) if g.contains(p) else g.union(p))
    b = g.bounds; return affinity.translate(g, x-(b[0]+b[2])/2, y-(b[1]+b[3])/2)
andares = [("andar 1 (embaixo)", ["5.3 V", "3.3 V"], True), ("andar 2 (em cima)", ["24 V", "12 V"], False)]
geo = []
for nome, rot, furos in andares:
    part, mods = placa(rot, furos)
    et = [(r, mx+MOD_W/2, my+MOD_H/2) for r, (mx, my) in zip(rot, mods)]   # etiqueta no meio (aparece pela janela? nao) -> borda
    et = [(r, mx+MOD_W/2, 2.0) if False else (r, mx+MOD_W/2, my+MOD_H/2) for r, (mx, my) in zip(rot, mods)]
    geo.append((nome, part, mods, et))
    tag = "andar1" if furos else "andar2"
    doc = ezdxf.new(); msp = doc.modelspace()
    for ring in [part.exterior, *part.interiors]: msp.add_lwpolyline(list(ring.coords), close=True)
    for (t, x, y) in et:
        msp.add_text(t, dxfattribs={"height": 4, "layer": "GRAVAR"}).set_placement((x, y), align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)
    doc.saveas(f"v2-{tag}.dxf")
    m = trimesh.creation.extrude_polygon(part, ESP)
    trimesh.util.concatenate([m]).export(f"v2-{tag}.stl")
print(f"placa {W:.0f} x {H:.0f} x {ESP:.0f} mm (x2)")
# ---------- PDF 1:1 ----------
MM = 1/25.4
fig = plt.figure(figsize=(210*MM, 297*MM)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 210); ax.set_ylim(0, 297); ax.axis("off"); ax.set_aspect("equal")
ax.text(105, 285, "Suporte reguladores v2 — só a área preta — escala 1:1", ha="center", fontsize=11, weight="bold")
ax.text(105, 279, "Imprimir em A4 a 100% (\"tamanho real\"). Recortar e encostar na chapa preta.", ha="center", fontsize=8)
ox = (210-W)/2
for i, (nome, part, mods, et) in enumerate(geo):
    oy = 215 - i*70
    ax.add_patch(plt.Rectangle((ox-(AREA_W-W)/2, oy-1), AREA_W, AREA_H, fc="#222", alpha=.12, ec="#222", lw=.4, ls=":"))
    for ring in [part.exterior, *part.interiors]:
        xs, ys = ring.xy; ax.plot(np.array(xs)+ox, np.array(ys)+oy, "k", lw=.5)
    for (mx, my) in mods: ax.add_patch(plt.Rectangle((mx+ox, my+oy), MOD_W, MOD_H, fill=False, ls="--", lw=.4, ec="#1f5fbf"))
    for (t, x, y) in et: ax.text(x+ox, y+oy, t, ha="center", va="center", fontsize=10, weight="bold", color="#b35c00")
    ax.text(ox, oy+H+3, f"{nome}: {W:.0f} x {H:.0f} x {ESP:.0f} mm", fontsize=8)
    ax.annotate("", (ox, oy-4), (ox+W, oy-4), arrowprops=dict(arrowstyle="<->", lw=.5, color="#a33")); ax.text(ox+W/2, oy-6.5, f"{W:.0f} mm", ha="center", fontsize=6.5, color="#a33")
    ax.annotate("", (ox-4, oy), (ox-4, oy+H), arrowprops=dict(arrowstyle="<->", lw=.5, color="#a33")); ax.text(ox-7, oy+H/2, f"{H:.0f}", rotation=90, ha="center", va="center", fontsize=6.5, color="#a33")
ax.text(105, 128, f"Sombra cinza = área preta útil estimada ({AREA_W:.0f} x {AREA_H:.0f} mm). Furos da chapa {FURO_DX:.0f} x {FURO_DY:.0f} mm (est.) = rasgos do andar 1.", ha="center", fontsize=7)
ax.text(105, 122, "Os rasgos da chapa ficam embaixo dos módulos: usar parafuso M3 de cabeça escareada (rente) no andar 1.", ha="center", fontsize=7)
ax.plot([55, 155], [40, 40], "k", lw=1.2); [ax.plot([x, x], [38, 42], "k", lw=.8) for x in range(55, 156, 10)]
ax.text(105, 45, "CONFIRA A ESCALA: esta barra deve medir 100 mm", ha="center", fontsize=8)
ax.text(105, 25, "Medidas ESTIMADAS por foto (sem paquímetro). Tracejado azul = módulo 66 x 39 mm (est.).", ha="center", fontsize=7, color="#555")
# pagina 2: lateral
fig2 = plt.figure(figsize=(210*MM, 297*MM)); a2 = fig2.add_axes([0, 0, 1, 1]); a2.set_xlim(0, 210); a2.set_ylim(0, 297); a2.axis("off"); a2.set_aspect("equal")
a2.text(105, 285, "Vista lateral v2 — escala 1:1 — todas as alturas", ha="center", fontsize=11, weight="bold")
x0, y0 = ox, 175; z = 0; leg = []
def cam(nome, h, larg, cor, xs=None, w=None):
    global z
    if xs is None: a2.add_patch(plt.Rectangle((x0, y0+z), larg, h, fc=cor, ec="k", lw=.3))
    else:
        for x in xs: a2.add_patch(plt.Rectangle((x0+x, y0+z), w, h, fc=cor, ec="k", lw=.3))
    leg.append(f"{nome}: {h:.1f} mm   (topo a {z+h:.1f} mm)"); z += h
modx = [4.0, 4.0+MOD_W+GAP]
cam("chapa preta (est.)", ALT["chapa"], W, "#333")
cam("andar 1 (placa)", ALT["base"], W, "#9cc9e8")
z0 = z
cam("espaçador M3 do módulo", ALT["esp_mod"], 0, "#b8860b", xs=[m+3-2.5 for m in modx]+[m+MOD_W-3-2.5 for m in modx], w=5)
cam("placa do módulo (5.3 V / 3.3 V)", ALT["pcb"], 0, "#1f4fa0", xs=modx, w=MOD_W)
cam("componentes (est.)", ALT["comp"], 0, "#777", xs=[m+MOD_W*0.55-6 for m in modx], w=12)
z = z0; a2.add_patch(plt.Rectangle((x0+W/2-2.5, y0+z), 5, ALT["esp_andar"], fc="#d4a017", ec="k", lw=.3))
leg.append(f"espaçador M3 entre andares (centro): {ALT['esp_andar']:.0f} mm"); z += ALT["esp_andar"]
cam("andar 2 (placa)", ALT["base"], W, "#9cc9e8")
cam("espaçador M3 do módulo", ALT["esp_mod"], 0, "#b8860b", xs=[m+3-2.5 for m in modx]+[m+MOD_W-3-2.5 for m in modx], w=5)
cam("placa do módulo (24 V / 12 V)", ALT["pcb"], 0, "#1f4fa0", xs=modx, w=MOD_W)
cam("componentes (est.)", ALT["comp"], 0, "#777", xs=[m+MOD_W*0.55-6 for m in modx], w=12)
a2.annotate("", (x0-6, y0), (x0-6, y0+z), arrowprops=dict(arrowstyle="<->", lw=.6, color="#a33")); a2.text(x0-9, y0+z/2, f"{z:.0f} mm", rotation=90, ha="center", va="center", fontsize=8, color="#a33")
for i, l in enumerate(leg): a2.text(25, 160-6*i, l, fontsize=7.5)
a2.text(105, 75, f"ALTURA TOTAL ≈ {z:.0f} mm acima da chapa (estimada). Precisa de ≥ {z+5:.0f} mm livres até a tampa.", ha="center", fontsize=9, weight="bold")
a2.text(105, 68, "Espaçadores entre andares no centro (entre os dois módulos), 2 unidades; fixar também nas bordas se balançar.", ha="center", fontsize=7.5)
a2.plot([55, 155], [40, 40], "k", lw=1.2); [a2.plot([x, x], [38, 42], "k", lw=.8) for x in range(55, 156, 10)]
a2.text(105, 45, "CONFIRA A ESCALA: 100 mm", ha="center", fontsize=8)
with PdfPages("v2-folha-1-1-A4.pdf") as pdf: pdf.savefig(fig); pdf.savefig(fig2)
fig.savefig("v2-folha-planta.png", dpi=110); fig2.savefig("v2-folha-lateral.png", dpi=110)
print("altura total", round(z, 1))
