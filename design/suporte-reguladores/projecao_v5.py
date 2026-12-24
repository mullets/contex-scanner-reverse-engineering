# Projeção ortogonal (3º diedro) do suporte v5 dos 4 reguladores, A3 1:1. Medidas ESTIMADAS por foto.
import runpy, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch
g = runpy.run_path("gerar_v5.py")
part, mods, W, D, A = g["part"], g["mods"], g["W"], g["D"], g["ALT"]
MS, ML, MFS, MFL, ROT = g["MOD_S"], g["MOD_L"], g["MFS"], g["MFL"], g["ROT"]
CB, CN3, CN2, VH = g["CB"], g["CN3"], g["CN2"], g["VH"]
AW, AH, cx, cy, FDX, FDY = g["AREA_W"], g["AREA_H"], g["cx"], g["cy"], g["FURO_DX"], g["FURO_DY"]
MM = 1/25.4; K = "#111"; T, V = .25, .6
fig = plt.figure(figsize=(420*MM, 297*MM))
def view(x, y, w, h, x0, y0):
    a = fig.add_axes([x/420, y/297, w/420, h/297]); a.set_xlim(x0, x0+w); a.set_ylim(y0, y0+h); a.set_aspect("equal"); a.axis("off"); return a
b = view(0, 0, 420, 297, 0, 0)
b.add_patch(Rectangle((10, 10), 400, 277, fill=False, lw=1, ec=K))
def rect(a, x, y, w, h, lw=T, fc="none", ls="-", ec=K, z=3):
    a.add_patch(Rectangle((x, y), w, h, fill=fc != "none", fc=fc, ec=ec, lw=lw, ls=ls, zorder=z))
def circ(a, x, y, r, lw=T): a.add_patch(Circle((x, y), r, fill=False, ec=K, lw=lw, zorder=4))
def eixo(a, x1, y1, x2, y2): a.plot([x1, x2], [y1, y2], color="#777", lw=.18, ls=(0, (8, 2, 1.5, 2)), zorder=2)
def dim(a, p, q, off, txt, vert=False, fs=6):
    (x1, y1), (x2, y2) = p, q; ap = dict(arrowstyle="<|-|>,head_length=.9,head_width=.25", lw=.3, color=K, shrinkA=0, shrinkB=0)
    s = np.sign(off)
    if not vert:
        y = y1 + off; a.plot([x1, x1], [y1, y+s*1.2], color=K, lw=.18); a.plot([x2, x2], [y2, y+s*1.2], color=K, lw=.18)
        a.annotate("", (x1, y), (x2, y), arrowprops=ap); a.text((x1+x2)/2, y+s*.8, txt, ha="center", va="bottom" if s > 0 else "top", fontsize=fs)
    else:
        x = x1 + off; a.plot([x1, x+s*1.2], [y1, y1], color=K, lw=.18); a.plot([x2, x+s*1.2], [y2, y2], color=K, lw=.18)
        a.annotate("", (x, y1), (x, y2), arrowprops=ap); a.text(x+s*.8, (y1+y2)/2, txt, ha="left" if s > 0 else "right", va="center", rotation=90, fontsize=fs)
Z = dict(); z = 0
for k in ["chapa", "esp_base", "base", "esp_mod", "pcb"]: Z[k] = (z, z + A[k]); z += A[k]
TOP = z + A["comp"]
# ---------- PLANTA ----------
a = view(30, 150, 250, 115, -30, -25)
rect(a, cx-AW/2, cy-AH/2, AW, AH, fc="#e6e6e6", ec="#999", lw=.3, z=1)
a.text(cx-AW/2+1, cy-AH/2+1.2, "área preta do scanner (est. 170 × 44)", fontsize=4.8, color="#666", zorder=2)
for r in [part.exterior, *part.interiors]:
    xs, ys = r.xy; a.plot(xs, ys, color=K, lw=V if r is part.exterior else T, ls="-" if r is part.exterior else (0, (2.5, 1.2)), zorder=3)
for sx in (-1, 1):
    for sy in (-1, 1):
        x, y = cx+sx*FDX/2, cy+sy*FDY/2; eixo(a, x-6, y, x+6, y); eixo(a, x, y-4, x, y+4)
VM = g["VM"]
for r, (mx, my) in zip(ROT, mods):
    if r.startswith("24"):
        vx = mx + 1.5; rect(a, vx-1.5, D/2-VM[1]/2-1.5, VM[0]+3, VM[1]+3, lw=V, fc="white", z=4)
        rect(a, vx+2, D/2-VM[1]/2+2, VM[0]-4, VM[1]-4, ec="#c00", lw=.35, z=5)
        a.text(vx+VM[0]/2, D/2+VM[1]/2+3, "VOLTÍMETRO 24 V (recorte 30×11)", fontsize=3.6, ha="center", zorder=6)
        a.text(mx+MS/2, my-4, "24 V", fontsize=8, weight="bold", ha="center", va="top", zorder=6); continue
    a.add_patch(FancyBboxPatch((mx+.6, my+.6), MS-1.2, ML-1.2, boxstyle="round,pad=.6,rounding_size=1.5", fill=True, fc="white", ec=K, lw=V, zorder=4))
    for fx in (-1, 1):
        for fy in (-1, 1): circ(a, mx+MS/2+fx*MFS/2, my+ML/2+fy*MFL/2, 1.6)
    rect(a, mx+14.5, my+1.5, 10, 7.5, z=5); [circ(a, mx+17+5*k, my+5.2, 1.5) for k in (0, 1)]
    rect(a, mx+14.5, my+ML-9, 10, 7.5, z=5); [circ(a, mx+17+5*k, my+ML-5.2, 1.5) for k in (0, 1)]
    a.text(mx+19.5, my+11.2, "ENTRADA", fontsize=3.6, ha="center", zorder=6); a.text(mx+19.5, my+ML-12, "SAÍDA", fontsize=3.6, ha="center", zorder=6)
    circ(a, mx+8.5, my+17, 4); rect(a, mx+22, my+13, 10, 13, z=5)
    rect(a, mx+3.5, my+26, 12, 12, z=5); circ(a, mx+9.5, my+32, 4.5)
    rect(a, mx+3, my+43, 9.5, 4.8, z=5); circ(a, mx+5, my+45.4, 1.2); a.text(mx+7.7, my+49.2, "trimpot", fontsize=3.4, ha="center", zorder=6)
    circ(a, mx+8.5, my+54, 3.1)
    rect(a, mx+19, my+30, 17, 24, lw=V, z=5)
    for d in range(3): rect(a, mx+22.5, my+32.5+d*7, 10, 5.5, ec="#c00", lw=.35, z=6)
    a.text(mx+27.5, my+55.8, "display", fontsize=3.4, ha="center", zorder=6)
    a.text(mx+MS/2, my-4, r, fontsize=8, weight="bold", ha="center", va="top", zorder=6)
dim(a, (0, D), (W, D), 13, f"{W:.0f}"); dim(a, (cx-FDX/2, D), (cx+FDX/2, D), 6, f"{FDX:.0f} (furos da chapa, rasgo ±4)")
dim(a, (0, 0), (0, D), -14, f"{D:.0f}", vert=True); dim(a, (0, cy-FDY/2), (0, cy+FDY/2), -6, f"{FDY:.0f}", vert=True)
dim(a, (mods[3][0], 0), (mods[3][0]+MS, 0), -12, "39 (módulo)", fs=5); dim(a, (mods[0][0]+MS, 0), (mods[1][0], 0), -5, "3", fs=5)
dim(a, (W, mods[0][1]), (W, mods[0][1]+ML), 6, "66 (módulo)", vert=True, fs=5)
# v5: sem step-up (CPOWER 12→24 V no chassi)
# plaquinha de saída CN3 + CN2 (mesmos conectores da PPQ)
a.add_patch(Rectangle((CB[0], CB[1]), CB[2], CB[3], fc="#e3efe3", ec=K, lw=V, zorder=4))
for yy in g["CBH"]: circ(a, g["CBX"], yy, 1.4)
pin = 1
for c, n, nm in [(CN3, 8, "CN3"), (CN2, 5, "CN2")]:
    rect(a, c[0], c[1], c[2], c[3], lw=V, fc="white", z=5)
    for k in range(n):
        y = c[1] + 1.95 + VH*k + VH/2; a.add_patch(Rectangle((c[0]+c[2]-3.2, y-1), 2, 2, fc=K, zorder=6))
        a.text(c[0]+c[2]+2.2, y, str(pin), fontsize=3.6, va="center", zorder=6); pin += 1
    a.text(c[0]+c[2]/2, c[1]+c[3]/2, nm, fontsize=4, ha="center", va="center", rotation=90, color="#555", weight="bold", zorder=6)
a.text(W+9, CN3[1]+CN3[3]/2, "CN3 = JST B8P-VH\n1–3: +3,3 V\n4–8: GND", fontsize=5, va="center")
a.text(W+9, CN2[1]+CN2[3]/2, "CN2 = JST B5P-VH\n9–11: +5,3 V\n12: +12 V\n13: +24 V", fontsize=5, va="center")
a.text(W+9, CB[1]-1, "ordem física igual à PPQ-1003D;\npino 1 e posição: CONFERIR", fontsize=4.5, va="top", color="#c00")
dim(a, (CB[0], 0), (W, 0), -5, f"{W-CB[0]+.5:.0f}", fs=5)
b.text(40, 268, "PLANTA", fontsize=9, weight="bold")
# ---------- FRENTE ----------
a = view(30, 70, 240, 60, -30, -12)
rect(a, cx-AW/2, *[Z["chapa"][0]], AW, A["chapa"], fc="#555", lw=.4)
for sx in (-1, 1): rect(a, cx+sx*FDX/2-2.5, Z["esp_base"][0], 5, A["esp_base"], fc="#e8d9a0", lw=.4)
rect(a, 0, Z["base"][0], W, A["base"], lw=V, fc="#cfe3f2")
for k, (mx, my) in enumerate(mods):
    if k == 0:   # voltímetro: moldura 2 mm acima da base, corpo abaixo (~20 mm, passa pelo recorte)
        vx = mx + 1.5; rect(a, vx-1.5, Z["base"][1], VM[0]+3, 1.5, lw=V, fc="#ddd"); rect(a, vx, Z["base"][1]-10, VM[0], 10, ls=(0, (2, 1)))
        a.text(vx+VM[0]/2, Z["base"][1]+3, "voltímetro", fontsize=4, ha="center"); continue
    for fx in (-1, 1): rect(a, mx+MS/2+fx*MFS/2-2, Z["esp_mod"][0], 4, A["esp_mod"], fc="#e8d9a0", lw=.4)
    p0 = Z["pcb"][0]; rect(a, mx, p0, MS, A["pcb"], lw=V, fc="#9fb7dd"); t = Z["pcb"][1]
    rect(a, mx+4.5, t, 8, 11); rect(a, mx+3.5, t, 12, 5.5); rect(a, mx+19, t, 17, 8, lw=V); rect(a, mx+14.5, t, 10, A["comp"]); rect(a, mx+3, t, 9.5, 10)
rect(a, CB[0], Z["esp_mod"][0], CB[2], 0); rect(a, CB[0], Z["pcb"][0], CB[2], A["pcb"], lw=V, fc="#e3efe3"); rect(a, CN3[0], Z["pcb"][1], CN3[2], 12, lw=V)
for x in (CB[0]+2, CB[0]+CB[2]-4): rect(a, x, Z["esp_mod"][0], 2.5, A["esp_mod"], fc="#e8d9a0", lw=.4)
a.text(CB[0]+CB[2]/2, Z["pcb"][1]+13, "CN3/CN2", fontsize=4.5, ha="center")
a.plot([-6, W+6], [TOP, TOP], color="#c00", lw=.4, ls=(0, (5, 2)))
dim(a, (W, 0), (W, TOP), 16, f"{TOP:.1f} total".replace(".", ","), vert=True)
for k, txt in [("chapa", "chapa 1,5"), ("esp_base", "espaçador M3 10"), ("base", "base 3"), ("esp_mod", "espaçador 6"), ("pcb", "placa 1,6")]:
    z0, z1 = Z[k]; a.text(-3, (z0+z1)/2, txt, fontsize=4.6, ha="right", va="center")
a.text(-3, (Z["pcb"][1]+TOP)/2, "componentes 13", fontsize=4.6, ha="right", va="center")
b.text(40, 133, "FRENTE", fontsize=9, weight="bold")
# ---------- LATERAL DIREITA ----------
a = view(290, 70, 110, 60, -20, -12)
rect(a, cy-AH/2, Z["chapa"][0], AH, A["chapa"], fc="#555", lw=.4)
for sy in (-1, 1): rect(a, cy+sy*FDY/2-2.5, Z["esp_base"][0], 5, A["esp_base"], fc="#e8d9a0", lw=.4)
rect(a, 0, Z["base"][0], D, A["base"], lw=V, fc="#cfe3f2")
my = mods[3][1]
for fy in (-1, 1): rect(a, my+ML/2+fy*MFL/2-2, Z["esp_mod"][0], 4, A["esp_mod"], fc="#e8d9a0", lw=.4)
rect(a, my, Z["pcb"][0], ML, A["pcb"], lw=V, fc="#9fb7dd"); t = Z["pcb"][1]
rect(a, my+1.5, t, 7.5, 10); rect(a, my+ML-9, t, 7.5, 10); rect(a, my+30, t, 24, 8, lw=V); rect(a, my+13, t, 8, 11); rect(a, my+26, t, 12, 5.5)
a.plot([-5, D+5], [TOP, TOP], color="#c00", lw=.4, ls=(0, (5, 2)))
dim(a, (0, 0), (D, 0), -6, f"{D:.0f}")
a.text(cy, -10.5, "faixa preta 44", fontsize=5, ha="center", color="#666")
b.text(290, 133, "LATERAL DIREITA", fontsize=9, weight="bold")
# ---------- notas e carimbo ----------
notas = ["NOTAS", "1. 3 módulos LM2596 com display (12 V, 5,3 V, 3,3 V), girados 90°: display e trimpot para cima.",
 "2. 1ª posição: voltímetro mini 0,36\" do 24 V; o 24 V vem do conversor CPOWER 12→24 V, preso no chassi.",
 f"3. Base {W:.0f} × {D:.0f} × 3 mm (aba das saídas 19 mm); recorte 30×11 do voltímetro: conferir no modelo comprado.",
 "4. A base passa a faixa preta (~7 mm nas pontas, ~13 mm no fundo), elevada 10 mm: conferir.",
 "5. Saídas CN3 + CN2 = mesmos JST VH da PPQ: o chicote original encaixa direto.",
 "6. Altura total ~35 mm acima da chapa: precisa de ≥ 40 mm livres.",
 "7. Peça única impressa em ASA ou ABS (aguenta ~95 °C); PETG só se não houver ASA/ABS; PLA NÃO.",
 "8. Todas as medidas foram estimadas por foto: medir antes de imprimir."]
for i, t in enumerate(notas): b.text(290, 262-5.4*i, t, fontsize=6.2 if i else 8, weight="bold" if i == 0 else "normal")
rect(b, 250, 10, 160, 30, lw=V)
for yy in (20, 30): b.plot([250, 410], [yy, yy], color=K, lw=.25)
b.plot([350, 350], [10, 30], color=K, lw=.25)
b.text(253, 35, "CAMP — HP 815mfp — suporte dos reguladores (v5)", fontsize=6.5, weight="bold", va="center")
b.text(253, 25, "Projeção ortogonal — planta, frente, lateral", fontsize=6, va="center"); b.text(353, 25, "Escala 1:1 (A3)", fontsize=6, va="center")
b.text(253, 15, "Medidas em mm — 24/12/2026 (v5)", fontsize=6, va="center"); b.text(353, 15, "3º diedro", fontsize=6, va="center")
with PdfPages("v5-projecao-A3-1-1.pdf") as pdf: pdf.savefig(fig)
fig.savefig("v5-projecao.png", dpi=150); print("ok", W, D, TOP)
