# v5 (24/dez): conversor CPOWER 12->24 V no chassi (sai o step-up); 1a posição = voltímetro de painel do 24 V.
# Base: v3 (16/dez 17h35): "0000" — 4 modulos em serie, deitados, girados 90 graus (39 mm ao longo da faixa preta),
# displays e trimpots para cima, a vista e alcancaveis. Medidas ESTIMADAS por foto.
import numpy as np, ezdxf, trimesh, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from shapely.geometry import box, Point, LineString
from shapely.ops import unary_union
AREA_W, AREA_H = 170.0, 44.0
FURO_DX, FURO_DY = 112.0, 21.0
MOD_L, MOD_S = 66.0, 39.0; MFL, MFS = 60.0, 33.0   # modulo: lado longo / curto; furos
GAP = 3.0; ESP = 3.0; FOLGA = 4.0; MARG = 2.0
CONN_W = 19.0                        # aba com a plaquinha das saídas CN3+CN2 (JST VH, igual à PPQ)
STEP_W = 0.0                         # sem step-up: o CPOWER vai no chassi de metal
W = 4*MOD_S + 3*GAP + 2*MARG + CONN_W + STEP_W   # ao longo da faixa
D = MOD_L + 2*MARG                  # profundidade (passa da faixa preta)
ROT = ["24 V (voltímetro)", "12 V", "5.3 V", "3.3 V"]
VM = (30.0, 11.0)                    # recorte do voltímetro mini 0,36" (corpo ~30 x 11): CONFERIR no modelo comprado.
                                     # O 0,56" (26,5 x 45,5) não cabe: comeria o furo D da fixação na chapa do scanner.
ALT = dict(chapa=1.5, esp_base=10.0, base=ESP, esp_mod=6.0, pcb=1.6, comp=13.0)
def slot(p, q, d): return LineString([p, q]).buffer(d/2)
cuts = []; mods = []
for i in range(4):
    mx = MARG + STEP_W + i*(MOD_S+GAP); my = MARG; mods.append((mx, my))
    if i == 0:   # voltímetro de painel: recorte retangular, display para cima
        VX = mx + 1.5; cuts.append(box(VX, D/2-VM[1]/2, VX+VM[0], D/2+VM[1]/2)); continue
    for fx in (-1, 1):
        for fy in (-1, 1):
            px, py = mx+MOD_S/2+fx*MFS/2, my+MOD_L/2+fy*MFL/2
            cuts.append(slot((px, py-2), (px, py+2), 3.2))
    cuts.append(box(mx+9, my+12, mx+MOD_S-9, my+D/2-14))   # ventilacao (metade de baixo, longe dos rasgos)
    cuts.append(box(mx+9, my+D/2+14, mx+MOD_S-9, my+MOD_L-12))
# plaquinha de saída 13 x 66 na aba (lado do 3,3 V), 2 furos M3
CB = (W - CONN_W + 0.5, 0.5, 17.0, D - 1.0)
VH = 3.96; L8 = 8*VH + 3.9; L5 = 5*VH + 3.9                       # carcaças B8P-VH / B5P-VH (aprox.)
CN3 = (CB[0] + 1.2, CB[1] + 2.0, 9.8, L8); CN2 = (CB[0] + 1.2, CN3[1] + L8 + 3.0, 9.8, L5)
CBH = [D*0.28, D*0.72]; CBX = CB[0] + CB[2] - 3.2                # 2 furos M2,5 ao lado dos conectores
for yy in CBH: cuts.append(Point(CBX, yy).buffer(1.4))
SU, SUH = None, []                                                  # v5: sem step-up
cx, cy = W/2, D/2
for sx in (-1, 1):
    for sy in (-1, 1):
        x, y = cx+sx*FURO_DX/2, cy+sy*FURO_DY/2
        cuts.append(slot((x-FOLGA, y), (x+FOLGA, y), 3.4))
part = box(0, 0, W, D).difference(unary_union(cuts))
doc = ezdxf.new(); msp = doc.modelspace()
for ring in [part.exterior, *part.interiors]: msp.add_lwpolyline(list(ring.coords), close=True)
for r, (mx, my) in zip(ROT, mods):
    msp.add_text(r, dxfattribs={"height": 4, "layer": "GRAVAR"}).set_placement((mx+MOD_S/2, D/2), align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)
doc.saveas("v5-base.dxf"); trimesh.creation.extrude_polygon(part, ESP).export("v5-base.stl")
MM = 1/25.4
fig = plt.figure(figsize=(210*MM, 297*MM)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 210); ax.set_ylim(0, 297); ax.axis("off"); ax.set_aspect("equal")
ox, oy = (210-W)/2, 160
ax.text(105, 285, "Suporte reguladores v5 — voltímetro 24 V + 3 módulos — escala 1:1", ha="center", fontsize=11, weight="bold")
ax.text(105, 279, "Imprimir em A4 a 100% (\"tamanho real\"). Displays e trimpots ficam para cima, à vista.", ha="center", fontsize=8)
ax.add_patch(plt.Rectangle((ox+W/2-AREA_W/2, oy+D/2-AREA_H/2), AREA_W, AREA_H, fc="#222", alpha=.15, ec="#222", lw=.4))
ax.text(ox+W/2-AREA_W/2, oy+D/2-AREA_H/2-3, "sombra = área preta (est. 170 x 44)", fontsize=6.5, color="#333")
for ring in [part.exterior, *part.interiors]:
    xs, ys = ring.xy; ax.plot(np.array(xs)+ox, np.array(ys)+oy, "k", lw=.5)
for r, (mx, my) in zip(ROT, mods):
    ax.add_patch(plt.Rectangle((mx+ox, my+oy), MOD_S, MOD_L, fill=False, ls="--", lw=.4, ec="#1f5fbf"))
    ax.add_patch(plt.Rectangle((mx+ox+8, my+oy+MOD_L*0.18), MOD_S-16, 10, fc="#7a0000", alpha=.25))
    ax.text(mx+ox+MOD_S/2, my+oy+MOD_L*0.18+5, "display", ha="center", va="center", fontsize=5)
    ax.text(mx+ox+MOD_S/2, oy+D/2, r, ha="center", va="center", fontsize=9, weight="bold", color="#b35c00")
ax.annotate("", (ox, oy-4), (ox+W, oy-4), arrowprops=dict(arrowstyle="<->", lw=.5, color="#a33")); ax.text(ox+W/2, oy-7, f"{W:.0f} mm", ha="center", fontsize=7, color="#a33")
ax.annotate("", (ox-4, oy), (ox-4, oy+D), arrowprops=dict(arrowstyle="<->", lw=.5, color="#a33")); ax.text(ox-7, oy+D/2, f"{D:.0f} mm", rotation=90, ha="center", va="center", fontsize=7, color="#a33")
ax.text(105, 140, f"Base {W:.0f} x {D:.0f} x {ESP:.0f} mm. Módulos girados 90°: {MOD_S:.0f} mm ao longo da faixa, {MOD_L:.0f} mm de fundo.", ha="center", fontsize=7.5)
ax.text(105, 134, f"ATENÇÃO: {MOD_L:.0f} mm de fundo > {AREA_H:.0f} mm da faixa preta → a base passa ~{(D-AREA_H)/2:.0f} mm para cada lado, ELEVADA {ALT['esp_base']:.0f} mm.", ha="center", fontsize=7.5, color="#a33")
ax.text(105, 128, "Conferir com a folha impressa se esse avanço bate em algo (cabo flat, ventilador, tampa).", ha="center", fontsize=7.5, color="#a33")
# lateral (corte no sentido do fundo)
x0, y0 = (210-D)/2, 70; z = 0; leg = []
def cam(n, h, xs, w, cor):
    global z
    for x in xs: ax.add_patch(plt.Rectangle((x0+x, y0+z), w, h, fc=cor, ec="k", lw=.3))
    leg.append(f"{n}: {h:.1f} (topo {z+h:.1f} mm)"); z += h
cam("chapa", ALT["chapa"], [D/2-AREA_H/2], AREA_H, "#333")
cam("espaçador M3 base↔chapa", ALT["esp_base"], [D/2-FURO_DY/2-2.5, D/2+FURO_DY/2-2.5], 5, "#b8860b")
cam("base", ALT["base"], [0], D, "#9cc9e8")
cam("espaçador do módulo", ALT["esp_mod"], [MARG+3-2.5, MARG+MOD_L-3-2.5], 5, "#b8860b")
cam("placa do módulo", ALT["pcb"], [MARG], MOD_L, "#1f4fa0")
cam("componentes (est.)", ALT["comp"], [MARG+MOD_L*0.5-6], 12, "#777")
ax.text(105, y0-8, f"Vista lateral 1:1 (de lado da faixa) — ALTURA TOTAL ≈ {z:.0f} mm; precisa ≥ {z+5:.0f} mm livres até a tampa", ha="center", fontsize=8, weight="bold")
for i, l in enumerate(leg): ax.text(25, 58-4.2*i, l, fontsize=6.5)
ax.plot([110, 190], [20, 20], "k", lw=1.2); [ax.plot([x, x], [18, 22], "k", lw=.8) for x in range(110, 191, 10)]
ax.text(150, 24, "barra = 80 mm (conferir escala)", ha="center", fontsize=7)
with PdfPages("v5-folha-1-1-A4.pdf") as pdf: pdf.savefig(fig)
fig.savefig("v5-folha.png", dpi=110)
print(f"base {W:.0f} x {D:.0f}; altura {z:.1f}")
