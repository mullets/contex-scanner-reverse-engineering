# Montagem 3D v3 + placa de saida com os MESMOS conectores da fonte original (JST VH: CN3 8 vias + CN2 5 vias).
import runpy, numpy as np, trimesh, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from matplotlib.colors import LightSource, to_rgb
g = runpy.run_path("gerar_v3.py")
part, mods, W, D, A = g["part"], g["mods"], g["W"], g["D"], g["ALT"]
MS, ML, ROT = g["MOD_S"], g["MOD_L"], g["ROT"]
cx, cy, FDX, FDY = g["cx"], g["cy"], g["FURO_DX"], g["FURO_DY"]
P = []
def bx(sz, c, cor): m = trimesh.creation.box(sz); m.apply_translation(c); P.append((m, cor)); return m
def cyl(r, h, c, cor, sec=24): m = trimesh.creation.cylinder(radius=r, height=h, sections=sec); m.apply_translation(c); P.append((m, cor))
z = 0
bx([g["AREA_W"], g["AREA_H"], A["chapa"]], [cx, cy, A["chapa"]/2], "#262626"); z += A["chapa"]
for sx in (-1, 1):
    for sy in (-1, 1): cyl(2.6, A["esp_base"], [cx+sx*FDX/2, cy+sy*FDY/2, z+A["esp_base"]/2], "#d4af37", 6)
z += A["esp_base"]
b = trimesh.creation.extrude_polygon(part, A["base"]); b.apply_translation([0, 0, z]); P.append((b, "#e8eef2")); z += A["base"]
zb = z
# modulo LM2596 com display (ZX-052), girado: lado curto (39) em X, longo (66) em Y. Entrada em y baixo, saida em y alto.
for r, (mx, my) in zip(ROT, mods):
    X = lambda f: mx + f*MS; Y = lambda f: my + f*ML
    for fx in (-1, 1):
        for fy in (-1, 1): cyl(2.3, A["esp_mod"], [mx+MS/2+fx*g["MFS"]/2, my+ML/2+fy*g["MFL"]/2, zb+A["esp_mod"]/2], "#d4af37", 6)
    zp = zb + A["esp_mod"]; bx([MS, ML, A["pcb"]], [mx+MS/2, my+ML/2, zp+.8], "#1f4ea8"); zt = zp + A["pcb"]
    bx([10, 8, 10], [X(.5), Y(.06)+2, zt+5], "#1677d6")       # borne de entrada
    bx([10, 8, 10], [X(.5), Y(.94)-2, zt+5], "#1677d6")       # borne de saida
    cyl(4, 9, [X(.27), Y(.24), zt+4.5], "#1b1b1b"); cyl(4, 9, [X(.73), Y(.70), zt+4.5], "#1b1b1b")   # capacitores
    bx([10, 10, 4.5], [X(.70), Y(.30), zt+2.25], "#3a3a3a")   # LM2596 (TO-263)
    bx([12, 12, 7], [X(.40), Y(.52), zt+3.5], "#4a4a4a")      # bobina 47uH
    bx([7, 7, 5], [X(.18), Y(.48), zt+2.5], "#2f6fd6")        # trimpot
    bx([17, 30, 7], [X(.62), Y(.53), zt+3.5], "#111")         # display 3 digitos (girado)
    bx([13, 26, .5], [X(.62), Y(.53), zt+7.1], "#ff3b1f")     # digitos acesos
# placa de saida: mesmos conectores da fonte original, na ponta direita (lado do 3,3 V)
ox, oy = W + 6, D/2
bx([22, 62, 1.6], [ox, oy, zb+.8], "#2e7d32")
for i, (n, col) in enumerate([(8, "#f2f2f2"), (5, "#f2f2f2")]):
    L = n*3.96 + 2; yy = oy - 14 + i*34 - (8-n)*0
    bx([9, L, 11], [ox, oy-31+L/2 + i*(8*3.96+3), zb+1.6+5.5], col)
trimesh.util.concatenate([m for m, _ in P]).export("v3-montagem-3d.stl")
ls = LightSource(azdeg=315, altdeg=45)
for (elev, azim, nome) in [(32, -58, "v3-montagem-3d.png"), (18, -105, "v3-montagem-3d-lado.png")]:
    fig = plt.figure(figsize=(12, 7.5), dpi=130); ax = fig.add_subplot(projection="3d"); ax.computed_zorder = False
    for m, cor in P:
        n = m.face_normals; sh = ls.shade_normals(n, fraction=.9)
        base = np.array(to_rgb(cor)); fc = np.clip(base[None, :]*(.45+.65*sh[:, None]), 0, 1)
        ax.add_collection3d(Poly3DCollection(m.triangles, facecolors=fc, edgecolor="none"))
    ax.set_xlim(-5, W+20); ax.set_ylim(-5, D+5); ax.set_zlim(0, 40); ax.set_box_aspect((W+25, D+10, 40))
    ax.view_init(elev=elev, azim=azim); ax.set_axis_off()
    for r, (mx, my) in zip(ROT, mods): ax.text(mx+MS/2, my-6, zb, r, color="#b35c00", fontsize=12, weight="bold", ha="center")
    ax.text(W+6, D/2, zb+16, "CN3 + CN2\n(JST VH, iguais\nà fonte original)", fontsize=8, color="#2e7d32", ha="center")
    ax.set_title("Suporte v3 montado (medidas estimadas por foto)", fontsize=10)
    plt.tight_layout(); plt.savefig(nome); plt.close(fig)
print("ok")
