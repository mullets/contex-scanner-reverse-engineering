# Diagrama de fiação v5 (24/dez): ATX (só 12 V) -> conversor CPOWER 12->24 V + 3 módulos LM2596 + voltímetro do 24 V -> CN3/CN2 (JST VH igual à PPQ). Cores no padrão ATX.
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle, FancyBboxPatch, Circle
import matplotlib.patheffects as pe
MM = 1/25.4; K = "#111"
COR = {"12": "#f2c500", "GND": "#111111", "5": "#d81e1e", "3": "#ff8a00", "24": "#ffffff", "27": "#7a4a1e", "PSON": "#16a34a"}
fig = plt.figure(figsize=(420*MM, 297*MM)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 420); ax.set_ylim(0, 297); ax.axis("off"); ax.set_aspect("equal")
ax.add_patch(Rectangle((10, 10), 400, 277, fill=False, lw=1, ec=K))
def fio(pts, c, w=2.2):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=c, lw=w, solid_capstyle="round", solid_joinstyle="round", zorder=3,
            path_effects=[pe.Stroke(linewidth=w+1.1, foreground="#333"), pe.Normal()])
def caixa(x, y, w, h, t, fc="#f4f4f4", fs=6.5, **k):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.5", fc=fc, ec=K, lw=.7, zorder=4))
    ax.text(x+w/2, y+h/2, t, ha="center", va="center", fontsize=fs, zorder=5, **k)
def borne(x, y, t, lado="r"):
    ax.add_patch(Circle((x, y), 1.1, fc="white", ec=K, lw=.5, zorder=6))
    ax.text(x+(2 if lado == "r" else -2), y+1.6, t, fontsize=4.6, ha="left" if lado == "r" else "right", zorder=6)
def fus(x, y, t):
    ax.add_patch(Rectangle((x-4, y-1.6), 8, 3.2, fc="white", ec=K, lw=.6, zorder=6)); ax.plot([x-4, x+4], [y, y], color=K, lw=.4, zorder=7)
    ax.text(x+5, y, t, fontsize=4.6, ha="left", va="center", zorder=7)
ax.text(20, 278, "FIAÇÃO v5 — ATX (só 12 V) → CPOWER 12→24 V + 3 reguladores → saídas CN3/CN2 (padrão da PPQ-1003D)", fontsize=11, weight="bold")
ax.text(20, 271, "Cores no padrão ATX/PC (usado no mundo todo). O 24 V não tem cor ATX: usar BRANCO.", fontsize=7)
# ---- ATX
caixa(20, 120, 50, 120, "", fc="#e9e9e9")
ax.text(45, 236, "FONTE ATX", fontsize=8, weight="bold", ha="center", zorder=6)
ax.text(45, 231, "conector 24 pinos + P4", fontsize=5, ha="center", zorder=6)
atx = [(215, "12", "pino 10  +12 V"), (208, "12", "pino 11  +12 V"), (201, "12", "P4  +12 V (2 fios)"),
       (185, "GND", "pinos 3,5,7,15…  GND"), (178, "GND", "P4  GND (2 fios)"), (150, "PSON", "pino 16  PS_ON"), (138, "GND", "pino 17  GND")]
for y, c, t in atx: borne(70, y, t, "l")
fio([(70, 215), (82, 215), (82, 201)], COR["12"]); fio([(70, 208), (82, 208)], COR["12"]); fio([(70, 201), (82, 201)], COR["12"])
fio([(82, 208), (92, 208)], COR["12"], 3.2)
fio([(70, 185), (86, 185), (86, 178)], COR["GND"]); fio([(70, 178), (86, 178)], COR["GND"])
# chave PS_ON
fio([(70, 150), (80, 150)], COR["PSON"]); ax.plot([80, 88], [150, 154], color=K, lw=.8, zorder=6)
ax.add_patch(Circle((80, 150), .8, fc=K, zorder=7)); ax.add_patch(Circle((89, 150), .8, fc=K, zorder=7))
fio([(89, 150), (95, 150), (95, 138), (70, 138)], COR["GND"], 1.6); ax.text(84, 159, "chave liga/desliga", fontsize=4.6, ha="center")
caixa(22, 125, 46, 9, "5 V da ATX (vermelho): sem uso.\nSó se o 12 V sair de 11,4–12,6 V:\nresistor 10 Ω / 5 W no 5 V", fc="#fff6d6", fs=4.3)
# ---- barramento 12 V e GND
BUS12, BUSG = 230, 105
fio([(92, 208), (92, BUS12), (330, BUS12)], COR["12"], 3.2); ax.text(200, BUS12+2.5, "barramento +12 V — 16 AWG", fontsize=5.5, ha="center")
fio([(86, 178), (86, BUSG), (345, BUSG)], COR["GND"], 3.2); ax.text(200, BUSG-4.5, "GND comum — 16 AWG (todos os negativos vêm para cá)", fontsize=5.5, ha="center")
# ---- conversor CPOWER 12->24 V (no chassi), voltímetro e módulos
caixa(110, 185, 40, 18, "CPOWER 12→24 V\n5 A, no chassi", fc="#eef3fb", fs=5.8)
fus(100, BUS12, "F1 15 A geral"); fus(118, 214, "F 10 A"); fio([(118, BUS12), (118, 218)], COR["12"]); fio([(118, 210), (118, 203)], COR["12"]); fio([(130, 185), (130, 178), (130, BUSG)], COR["GND"], 1.6)
fio([(150, 196), (183, 196), (183, 125)], COR["24"]); ax.text(152, 198.5, "+24 V (branco)", fontsize=4.8)
caixa(160, 140, 30, 36, "VOLTÍMETRO\nmini 0,36\"\n\nmede o 24 V", fc="#fff6d6", fs=5.8)
fio([(183, 158), (176, 158)], COR["24"], 1.2); fio([(168, 140), (168, BUSG)], COR["GND"], 1.2)
mods = [("12 V", 200, "12", "24"), ("5,3 V", 240, "5", "12"), ("3,3 V", 280, "3", "12")]
for nome, x, cs, ent in mods:
    caixa(x, 140, 30, 36, f"LM2596\n+ display\n\nOUT {nome}", fc="#eef3fb", fs=6)
    if ent == "24": fio([(183, 190), (x+8, 190), (x+8, 176)], COR["24"]); fus(x+8, 186.5, "F 5 A")
    else: fus(x+8, 214, "F 5 A"); fio([(x+8, BUS12), (x+8, 218)], COR["12"]); fio([(x+8, 210), (x+8, 176)], COR["12"])
    fio([(x+15, 140), (x+15, BUSG)], COR["GND"], 1.6)
    fio([(x+23, 140), (x+23, 125 - (x-160)/40*5)], COR[cs])
ax.text(186, 192.5, "24 V do CPOWER também alimenta o módulo do 12 V", fontsize=4.8)
# ---- saídas CN3 / CN2 (lado do chicote)
CX = 360
caixa(CX, 145, 26, 52, "", fc="white"); caixa(CX, 90, 26, 5*6+4, "", fc="white")
ax.text(CX+13, 200, "CN3  JST B8P-VH", fontsize=6, ha="center", weight="bold"); ax.text(CX+13, 126.5, "CN2  JST B5P-VH", fontsize=6, ha="center", weight="bold")
pinos = {}
for i in range(8): pinos[i+1] = (CX, 192-i*6)
for i in range(5): pinos[9+i] = (CX, 118-i*6)
func = {1: ("3", "+3,3 V"), 2: ("3", "+3,3 V"), 3: ("3", "+3,3 V"), 4: ("GND", "GND"), 5: ("GND", "GND"), 6: ("GND", "GND"), 7: ("GND", "GND"), 8: ("GND", "GND"),
        9: ("5", "+5,3 V"), 10: ("5", "+5,3 V"), 11: ("5", "+5,3 V"), 12: ("12", "+12 V"), 13: ("24", "+24 V")}
for p, (x, y) in pinos.items():
    ax.add_patch(Rectangle((x+2, y-1.5), 3, 3, fc=K, zorder=6)); ax.text(x+8, y, f"{p:>2}  {func[p][1]}", fontsize=5.2, va="center", zorder=6)
# rotas das saídas até os pinos
saidas = {"24": (183, 125, [13]), "12": (223, 120, [12]), "5": (263, 115, [9, 10, 11]), "3": (303, 110, [1, 2, 3])}
lanes = {"24": 340, "12": 344, "5": 348, "3": 352}
for cs, (x, y, ps) in saidas.items():
    L = lanes[cs]; fio([(x, y), (L, y)], COR[cs])
    ys = [pinos[p][1] for p in ps]; fio([(L, min(y, *ys)), (L, max(y, *ys))], COR[cs])
    for yy in ys: fio([(L, yy), (CX+2, yy)], COR[cs], 1.8)
fio([(345, BUSG), (356, BUSG), (356, 174)], COR["GND"], 2.6)
for p in (4, 5, 6, 7, 8): fio([(356, pinos[p][1]), (CX+2, pinos[p][1])], COR["GND"], 1.8)
# cooler (em cima, à direita)
caixa(296, 245, 30, 14, "COOLER 12 V\n(vermelho/preto)", fc="#eef3fb", fs=5.5)
fio([(304, BUS12), (304, 245)], COR["12"], 1.4); ax.text(305.5, 237, "+ do cooler", fontsize=4.4)
fio([(318, 245), (318, 240), (336, 240), (336, BUSG)], COR["GND"], 1.4)
# legenda
lx, ly = 160, 75
ax.text(lx, ly+8, "LEGENDA DE CORES", fontsize=7, weight="bold")
for i, (c, t) in enumerate([("12", "+12 V — AMARELO"), ("5", "+5,3 V — VERMELHO"), ("3", "+3,3 V — LARANJA"), ("24", "+24 V — BRANCO"),
                             ("GND", "GND — PRETO"), ("PSON", "PS_ON — VERDE"), ("24", "24 V do CPOWER — BRANCO")]):
    yy = ly - i*6; fio([(lx, yy), (lx+14, yy)], COR[c]); ax.text(lx+17, yy, t, fontsize=5.5, va="center")
notas = ["NOTAS",
 "1. Bitolas: 12 V de entrada e GND 16 AWG; saídas 18 AWG; cooler 22 AWG.",
 "2. Ajustar cada módulo SEM carga antes de ligar no chicote (5,30 / 3,30 / 12,0 V); conferir 24 V no voltímetro.",
 "3. Ordem dos pinos do CN3/CN2 = PPQ (datasheet + manual), NÃO MEDIDA: conferir pino 1.",
 "4. LIMITE: LM2596 dá ~2–3 A. O 5,3 V e o 3,3 V do scanner podem pedir mais:",
 "   medir a corrente real de cada trilho antes; se passar, trocar por módulo maior.",
 "5. Fusíveis provisórios: ajustar para 1,5–2× a corrente medida.",
 "6. Todos os negativos num só ponto de GND.",
 "7. O 12 V sai do 24 V do CPOWER: buck não regula 12 V a partir de 12 V. O CPOWER (63×60×22) vai no chassi de metal."]
for i, t in enumerate(notas): ax.text(265, 75-5.2*i+8, t, fontsize=5.8 if i else 7, weight="bold" if i == 0 else "normal", color="#a00" if i in (4, 5) else K)
ax.add_patch(Rectangle((250, 10), 160, 22, fill=False, lw=.6, ec=K))
ax.text(253, 26, "CAMP — HP 815mfp — fiação da fonte nova v5 (ATX + CPOWER + 3 reguladores)", fontsize=6.5, weight="bold", va="center")
ax.text(253, 16, "24/12/2026 — diagrama, sem escala", fontsize=6, va="center")
with PdfPages("v5-fiacao-A3.pdf") as pdf: pdf.savefig(fig)
fig.savefig("v5-fiacao.png", dpi=150); print("ok")
