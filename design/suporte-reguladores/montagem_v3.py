import runpy, numpy as np, trimesh, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
g = runpy.run_path("gerar_v3.py")
part, mods, W, D, A = g["part"], g["mods"], g["W"], g["D"], g["ALT"]
MS, ML, ROT = g["MOD_S"], g["MOD_L"], g["ROT"]
cx, cy, FDX, FDY = g["cx"], g["cy"], g["FURO_DX"], g["FURO_DY"]
P = []  # (nome, mesh, cor)
def bx(sz, c, cor, n="x"): m = trimesh.creation.box(sz); m.apply_translation(c); P.append((n, m, cor))
def cyl(r, h, c, cor): m = trimesh.creation.cylinder(radius=r, height=h, sections=20); m.apply_translation(c); P.append(("c", m, cor))
z = 0
bx([g["AREA_W"], g["AREA_H"], A["chapa"]], [cx, cy, A["chapa"]/2], "#2b2b2b"); z += A["chapa"]
for sx in (-1, 1):
    for sy in (-1, 1): cyl(2.5, A["esp_base"], [cx+sx*FDX/2, cy+sy*FDY/2, z+A["esp_base"]/2], "#c9a227")
z += A["esp_base"]
b = trimesh.creation.extrude_polygon(part, A["base"]); b.apply_translation([0, 0, z]); P.append(("base", b, "#bfe0f5")); z += A["base"]
zb = z
for r, (mx, my) in zip(ROT, mods):
    for fx in (-1, 1):
        for fy in (-1, 1): cyl(2.2, A["esp_mod"], [mx+MS/2+fx*g["MFS"]/2, my+ML/2+fy*g["MFL"]/2, zb+A["esp_mod"]/2], "#c9a227")
    zp = zb+A["esp_mod"]
    bx([MS, ML, A["pcb"]], [mx+MS/2, my+ML/2, zp+A["pcb"]/2], "#1d4fa8"); zt = zp+A["pcb"]
    bx([24, 12, 7], [mx+MS/2, my+ML*0.22, zt+3.5], "#222")              # display (corpo)
    bx([20, 9, 0.6], [mx+MS/2, my+ML*0.22, zt+7.3], "#ff3b1f")           # display aceso
    cyl(6, 7, [mx+MS/2, my+ML*0.52, zt+3.5], "#3a3a3a")                   # bobina
    cyl(4, 11, [mx+MS*0.25, my+ML*0.75, zt+5.5], "#202020")               # capacitor entrada
    cyl(4, 11, [mx+MS*0.75, my+ML*0.75, zt+5.5], "#202020")               # capacitor saida
    bx([9, 9, 4], [mx+MS*0.72, my+ML*0.38, zt+2], "#2b6be0")              # trimpot
    bx([8, 10, 10], [mx+MS/2, my+ML-6, zt+5], "#1a7fd1"); bx([8, 10, 10], [mx+MS/2, my+5, zt+5], "#1a7fd1")  # bornes
trimesh.util.concatenate([p[1] for p in P]).export("v3-montagem-3d.stl")
for (elev, azim, nome) in [(28, -60, "v3-montagem-3d.png"), (14, -100, "v3-montagem-3d-lado.png")]:
    fig = plt.figure(figsize=(11, 7), dpi=120); ax = fig.add_subplot(projection="3d"); ax.computed_zorder = False
    for n, m, cor in P:
        ax.add_collection3d(Poly3DCollection(m.triangles, facecolor=cor, edgecolor=(0, 0, 0, .15), linewidth=.1))
    ax.set_xlim(-5, W+5); ax.set_ylim(-5, D+5); ax.set_zlim(0, 40); ax.set_box_aspect((W+10, D+10, 40))
    ax.view_init(elev=elev, azim=azim)
    for r, (mx, my) in zip(ROT, mods): ax.text(mx+MS/2, my+ML+8, zb+20, r, color="#b35c00", fontsize=11, weight="bold", ha="center")
    ax.set_xlabel("mm"); ax.set_ylabel("mm"); ax.set_zlabel("mm")
    ax.set_title(f"Suporte v3 montado — base {W:.0f}x{D:.0f} mm elevada {A['esp_base']:.0f} mm; altura total ≈ 35 mm (medidas estimadas)", fontsize=9)
    plt.tight_layout(); plt.savefig(nome); plt.close(fig)
print("ok")
