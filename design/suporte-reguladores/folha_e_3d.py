# Folha 1:1 (A4) com cotas + vista 3D da montagem. Usa a mesma geometria de gerar.py.
import runpy, numpy as np, trimesh, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
g = runpy.run_path("gerar.py")
part, mods, et = g["part"], g["mods"], g["etiquetas"]
W, H, MW, MH = g["BASE_W"], g["BASE_H"], g["MOD_W"], g["MOD_H"]
cx, yb, DX, DY = g["cx"], g["yb"], g["CHAPA_FURO_DX"], g["CHAPA_FURO_DY"]
MM = 1/25.4
# ---------- folha A4 1:1 ----------
fig = plt.figure(figsize=(210*MM, 297*MM))
ox, oy = 27, 95   # origem da base na folha (mm)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 210); ax.set_ylim(0, 297); ax.axis("off"); ax.set_aspect("equal")
def P(x, y): return x+ox, y+oy
for ring in [part.exterior, *part.interiors]:
    xs, ys = ring.xy; ax.plot(np.array(xs)+ox, np.array(ys)+oy, "k", lw=0.5)
for (mx, my) in mods:
    ax.add_patch(plt.Rectangle(P(mx, my), MW, MH, fill=False, ls="--", lw=.4, ec="#1f5fbf"))
for (t, x, y) in et: ax.text(*P(x, y), t, ha="center", va="center", fontsize=9, weight="bold", color="#b35c00")
def cota(x1, y1, x2, y2, txt, off=(0, 0)):
    ax.annotate("", P(x1, y1), P(x2, y2), arrowprops=dict(arrowstyle="<->", lw=.5, color="#a33"))
    ax.text((x1+x2)/2+ox+off[0], (y1+y2)/2+oy+off[1], txt, ha="center", va="center", fontsize=6.5, color="#a33",
            bbox=dict(fc="white", ec="none", pad=.5))
cota(0, -6, W, -6, f"{W:.0f} mm"); cota(-6, 0, -6, H, f"{H:.0f} mm", off=(-4, 0))
cota(cx-DX/2, yb-3.5, cx+DX/2, yb-3.5, f"furos da chapa {DX:.0f} mm (est.)")
cota(cx+DX/2+9, yb, cx+DX/2+9, yb+DY, f"{DY:.0f}", off=(3, 0))
mx, my = mods[0]; cota(mx, my-1.5, mx+MW, my-1.5, f"{MW:.0f}"); cota(mx-2.5, my, mx-2.5, my+MH, f"{MH:.0f}", off=(-2.5, 0))
# barra de conferencia de escala
ax.plot([27, 127], [40, 40], "k", lw=1.2); [ax.plot([x, x], [38, 42], "k", lw=.8) for x in range(27, 128, 10)]
ax.text(77, 45, "CONFIRA A ESCALA: esta barra deve medir 100 mm com a régua", ha="center", fontsize=8)
ax.text(105, 285, "Base para 4 reguladores — HP 815mfp — escala 1:1", ha="center", fontsize=11, weight="bold")
ax.text(105, 278, "Imprimir em A4 a 100% / \"tamanho real\" (sem \"ajustar à página\").", ha="center", fontsize=8)
ax.text(105, 272, "Recortar e encostar na chapa: os furos da chapa devem cair dentro dos rasgos de baixo.", ha="center", fontsize=8)
ax.text(105, 25, "Medidas ESTIMADAS por foto (sem paquímetro). Tracejado azul = módulo LM2596/step-up (est. 66 x 39 mm).", ha="center", fontsize=7, color="#555")
ax.text(105, 19, "Furos viram rasgos com folga para absorver o erro. Material: acrílico 3 mm ou PETG/PLA 3 mm.", ha="center", fontsize=7, color="#555")
# ---------- pagina 2: vista lateral 1:1 com todas as alturas ----------
CHAPA_E, STAND, ESP_B, STAND_M, PCB, COMP = 1.5, 12.0, ESP if False else g["ESP"], 6.0, 1.6, 13.0
alt = [("chapa do scanner (est.)", CHAPA_E), ("espaçador M3 base↔chapa", STAND), ("base", ESP_B),
       ("espaçador M3 módulo↔base", STAND_M), ("placa do módulo", PCB), ("componentes (capacitor/bobina, est.)", COMP)]
fig2 = plt.figure(figsize=(210*MM, 297*MM)); a2 = fig2.add_axes([0, 0, 1, 1]); a2.set_xlim(0, 210); a2.set_ylim(0, 297); a2.axis("off"); a2.set_aspect("equal")
a2.text(105, 285, "Vista lateral — escala 1:1 — todas as alturas", ha="center", fontsize=11, weight="bold")
leg = []; x0, y0 = 27, 215; z = 0; cores = ["#333", "#b8860b", "#9cc9e8", "#b8860b", "#1f4fa0", "#777"]
larg = [W, None, W, None, MW, None]
for (nome, h), cor in zip(alt, cores):
    if nome.startswith("espa"):
        for xx in ((cx-DX/2, cx+DX/2) if "chapa" in nome else (mods[0][0]+MW/2-g["MOD_FURO_DX"]/2, mods[0][0]+MW/2+g["MOD_FURO_DX"]/2, mods[1][0]+MW/2-g["MOD_FURO_DX"]/2, mods[1][0]+MW/2+g["MOD_FURO_DX"]/2)):
            a2.add_patch(plt.Rectangle((x0+xx-2.5, y0+z), 5, h, fc=cor, ec="k", lw=.3))
    elif nome.startswith("placa"):
        for (mx, my) in mods[:2]: a2.add_patch(plt.Rectangle((x0+mx, y0+z), MW, h, fc=cor, ec="k", lw=.3))
    elif nome.startswith("compo"):
        for (mx, my) in mods[:2]:
            a2.add_patch(plt.Rectangle((x0+mx+MW*0.55-6, y0+z), 12, h, fc=cor, ec="k", lw=.3))
            a2.add_patch(plt.Rectangle((x0+mx+8, y0+z), 8, h*0.8, fc="#999", ec="k", lw=.3))
    else:
        a2.add_patch(plt.Rectangle((x0, y0+z), W, h, fc=cor, ec="k", lw=.3))
    a2.text(30, 185-6*len([1 for _ in range(0)]) , "", fontsize=1)
    leg.append(f"{nome}: {h:.1f} mm   (topo a {z+h:.1f} mm)")
    z += h
for i, l in enumerate(reversed(leg)): a2.text(30, 200-6*i, l, fontsize=7.5)
a2.annotate("", (x0-6, y0), (x0-6, y0+z), arrowprops=dict(arrowstyle="<->", lw=.6, color="#a33"))
a2.text(x0-8, y0+z/2, f"{z:.0f} mm", rotation=90, ha="center", va="center", fontsize=8, color="#a33")
a2.text(105, 150, f"ALTURA TOTAL acima do fundo da chapa ≈ {z:.0f} mm (estimada).", ha="center", fontsize=10, weight="bold")
a2.text(105, 142, f"Confira: o espaço livre até a tampa fechada precisa ser de pelo menos {z+5:.0f} mm.", ha="center", fontsize=9)
a2.text(105, 134, "Se faltar altura: espaçador base↔chapa de 12 → 8 mm (o mínimo para passar sobre o cabo flat).", ha="center", fontsize=8)
lin = ["Larguras: base %.0f x %.0f mm; módulo %.0f x %.0f mm; furos da chapa %.0f x %.0f mm (est.)." % (W, H, MW, MH, DX, DY),
       "Parafusos: 4x M3 na chapa (espaçador 12 mm F-F) e 16x M3 nos módulos (espaçador 6 mm).",
       "Os quatro módulos são iguais (o de 24 V usa o elevador na fonte e um LM2596 só para o display igual)."]
for i, l in enumerate(lin): a2.text(105, 118-7*i, l, ha="center", fontsize=7.5)
a2.plot([27, 127], [40, 40], "k", lw=1.2); [a2.plot([x, x], [38, 42], "k", lw=.8) for x in range(27, 128, 10)]
a2.text(77, 45, "CONFIRA A ESCALA: 100 mm", ha="center", fontsize=8)
with PdfPages("folha-1-1-A4.pdf") as pdf: pdf.savefig(fig); pdf.savefig(fig2)
fig.savefig("folha-1-1-A4.png", dpi=110); fig2.savefig("folha-1-1-A4-lateral.png", dpi=110); plt.close(fig); plt.close(fig2)
# ---------- montagem 3D ----------
ESP = g["ESP"]; STAND = 12.0
base = trimesh.creation.extrude_polygon(part, ESP); base.apply_translation([0, 0, STAND])
chapa = trimesh.creation.box([DX+28, DY+24, 1.5]); chapa.apply_translation([cx, yb+DY/2, 0.75])
pecas = [("chapa do scanner", chapa, "#333333"), ("base", base, "#cfe6f5")]
for x in (cx-DX/2, cx+DX/2):
    for y in (yb, yb+DY):
        c = trimesh.creation.cylinder(radius=2.5, height=STAND, sections=16); c.apply_translation([x, y, STAND/2]); pecas.append(("espaçador", c, "#b8860b"))
for (mx, my) in mods:
    pcb = trimesh.creation.box([MW, MH, 1.6]); pcb.apply_translation([mx+MW/2, my+MH/2, STAND+ESP+6+0.8]); pecas.append(("módulo", pcb, "#1f4fa0"))
    for fx in (-1, 1):
        for fy in (-1, 1):
            s = trimesh.creation.cylinder(radius=2.2, height=6, sections=12)
            s.apply_translation([mx+MW/2+fx*g["MOD_FURO_DX"]/2, my+MH/2+fy*g["MOD_FURO_DY"]/2, STAND+ESP+3]); pecas.append(("esp", s, "#b8860b"))
    ind = trimesh.creation.cylinder(radius=6, height=7, sections=20); ind.apply_translation([mx+MW*0.55, my+MH*0.65, STAND+ESP+6+1.6+3.5]); pecas.append(("bobina", ind, "#555"))
    disp = trimesh.creation.box([22, 11, 6]); disp.apply_translation([mx+MW*0.5, my+MH*0.28, STAND+ESP+6+1.6+3]); pecas.append(("display", disp, "#7a0000"))
trimesh.util.concatenate([p[1] for p in pecas]).export("montagem-3d.stl")
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
fig = plt.figure(figsize=(10, 8), dpi=120); ax = fig.add_subplot(projection="3d"); ax.computed_zorder = False
for nome, m, cor in pecas:
    ax.add_collection3d(Poly3DCollection(m.triangles, facecolor=cor, edgecolor="none", alpha=1.0))
ax.set_xlim(-5, W+5); ax.set_ylim(-5, H+5); ax.set_zlim(0, 45); ax.set_box_aspect((W+10, H+10, 90))
ax.view_init(elev=22, azim=-55); ax.set_xlabel("mm"); ax.set_ylabel("mm"); ax.set_zlabel("mm")
for (t, x, y) in et: ax.text(x, y, STAND+ESP+1, t, color="#b35c00", fontsize=9, weight="bold")
ax.set_title(f"Montagem: chapa preta → espaçadores {STAND:.0f} mm → base {W:.0f}x{H:.0f}x{ESP:.0f} → espaçadores 6 mm → 4 módulos\n(medidas estimadas por foto)", fontsize=9)
plt.tight_layout(); plt.savefig("montagem-3d.png"); print("ok")
