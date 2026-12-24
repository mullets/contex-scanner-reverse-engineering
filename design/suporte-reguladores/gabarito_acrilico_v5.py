# Gabarito de furação A4 1:1 para a chapa de acrílico 3 mm (base v5: voltímetro 24 V + 3 módulos + saídas CN3/CN2; o CPOWER 12→24 V vai no chassi).
import runpy, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch
from shapely.geometry import LineString
g = runpy.run_path("gerar_v5.py")
W, D, mods, MS, ML, MFS, MFL, ROT = g["W"], g["D"], g["mods"], g["MOD_S"], g["MOD_L"], g["MFS"], g["MFL"], g["ROT"]
cx, cy, FDX, FDY, FOLGA = g["cx"], g["cy"], g["FURO_DX"], g["FURO_DY"], g["FOLGA"]
CB, CBH, CN3, CN2, SU, SUH = g["CB"], g["CBH"], g["CN3"], g["CN2"], g["SU"], g["SUH"]
MM = 1/25.4; K = "#000"
fig = plt.figure(figsize=(297*MM, 210*MM)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 297); ax.set_ylim(0, 210); ax.axis("off"); ax.set_aspect("equal")
OX, OY = (297 - W)/2, 82
P = lambda x, y: (OX + x, OY + y)
ax.text(148.5, 200, "GABARITO DE FURAÇÃO 1:1 — chapa de acrílico 3 mm — suporte dos reguladores", ha="center", fontsize=10, weight="bold")
ax.text(148.5, 194, "Imprimir em A4 a 100% (\"tamanho real\", SEM \"ajustar à página\"). Conferir as barras de 100 mm e 50 mm com régua.", ha="center", fontsize=7)
ax.add_patch(Rectangle(P(0, 0), W, D, fill=False, ec=K, lw=.9))
ax.text(*P(W/2, D+2.5), f"LINHA DE CORTE — chapa {W:.0f} × {D:.0f} mm", ha="center", fontsize=6.5)
furos = []   # (x, y, diâmetro, rótulo)
for r, (mx, my) in zip(ROT, mods):
    ax.add_patch(FancyBboxPatch(P(mx+.5, my+.5), MS-1, ML-1, boxstyle="round,pad=0,rounding_size=1.5", fill=False, ec="#888", lw=.4, ls=(0, (3, 1.5))))
    ax.text(*P(mx+MS/2, my+ML/2), f"{r}\n(display p/ cima)", ha="center", va="center", fontsize=6, color="#555")
    ax.text(*P(mx+MS/2, my+7.5), "entrada", ha="center", fontsize=4.5, color="#777"); ax.text(*P(mx+MS/2, my+ML-9), "saída", ha="center", fontsize=4.5, color="#777")
    if r.startswith("24"):
        vm = g["VM"]; vx = mx + 1.5; ax.add_patch(Rectangle(P(vx, D/2-vm[1]/2), vm[0], vm[1], fill=False, ec=K, lw=.6))
        ax.text(*P(vx+vm[0]/2, D/2-vm[1]/2-6), "E  recorte 30×11\nvoltímetro 24 V", ha="center", va="top", fontsize=4.5, weight="bold"); continue
    for fx in (-1, 1):
        for fy in (-1, 1): furos.append((mx+MS/2+fx*MFS/2, my+ML/2+fy*MFL/2, 3.2, "A"))
ax.add_patch(Rectangle(P(CB[0], CB[1]), CB[2], CB[3], fill=False, ec="#888", lw=.4, ls=(0, (3, 1.5))))
for c, n in ((CN3, "CN3"), (CN2, "CN2")):
    ax.add_patch(Rectangle(P(c[0], c[1]), c[2], c[3], fill=False, ec="#aaa", lw=.3)); ax.text(*P(c[0]+c[2]/2, c[1]+c[3]/2), n, rotation=90, ha="center", va="center", fontsize=5, color="#555")
for yy in CBH: furos.append((g["CBX"], yy, 2.7, "C"))
for sx in (-1, 1):
    for sy in (-1, 1):
        x, y = cx+sx*FDX/2, cy+sy*FDY/2
        sl = LineString([(x-FOLGA, y), (x+FOLGA, y)]).buffer(1.7); xs, ys = sl.exterior.xy
        ax.plot([OX+v for v in xs], [OY+v for v in ys], color="#c00", lw=.4, ls=(0, (2, 1)))
        furos.append((x, y, 3.4, "D"))
for x, y, d, t in furos:
    X, Y = P(x, y)
    ax.add_patch(Circle((X, Y), d/2, fill=False, ec=K, lw=.4))
    ax.plot([X-3.5, X+3.5], [Y, Y], color=K, lw=.2); ax.plot([X, X], [Y-3.5, Y+3.5], color=K, lw=.2)
    ax.text(X+1.6, Y+1.4, t, fontsize=4, weight="bold")
# legenda
leg = ["FUROS (broca)",
       "A  Ø3,2 — módulos LM2596 (parafuso M3 + espaçador 6 mm)  ×12",
       "E  recorte 30 × 11 — voltímetro mini 0,36\" do 24 V (CONFERIR no voltímetro comprado antes de cortar)",
       "C  Ø2,7 — plaquinha CN3/CN2 (M2,5)  ×2",
       "D  Ø3,4 — fixação na chapa do scanner (espaçador M3 10 mm)  ×4",
       "    contorno vermelho = rasgo de ajuste ±4 mm: se não alinhar, abrir com lima",
       "    os furos D ficam ao lado do voltímetro e embaixo do módulo 3,3 V: parafusar a chapa ANTES de pôr o módulo",
       "",
       "ANTES DE FURAR: deitar cada módulo de verdade sobre a folha e ver se os furos batem.",
       "As medidas dos módulos foram estimadas por foto. Ajustar o desenho se não bater.",
       "Acrílico: fita crepe em cima, broca afiada, rotação baixa, madeira por baixo; não forçar perto da borda."]
for i, t in enumerate(leg): ax.text(20, 68-5*i, t, fontsize=6.8 if i else 7.5, weight="bold" if i in (0, 8) else "normal", color="#a00" if i in (8, 9) else K)
ax.plot([180, 280], [18, 18], color=K, lw=1); [ax.plot([x, x], [16.5, 19.5], color=K, lw=.6) for x in range(180, 281, 10)]
ax.text(230, 21, "100 mm", ha="center", fontsize=6.5)
ax.plot([285, 285], [18, 68], color=K, lw=1); [ax.plot([283.5, 286.5], [y, y], color=K, lw=.6) for y in range(18, 69, 10)]
ax.text(288, 43, "50 mm", rotation=90, va="center", fontsize=6.5)
ax.text(*P(0, -4), "canto de referência (0,0)", fontsize=5, va="top")
with PdfPages("v5-gabarito-acrilico-A4-1-1.pdf") as pdf: pdf.savefig(fig)
fig.savefig("v5-gabarito-acrilico.png", dpi=130); print(len(furos), "furos")
