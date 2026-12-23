"""Bancada local CAMP • Perfil ToW42. Executa o código x86 em RAM, sem I/O de scanner."""

from osciloscopio import *
import argparse, csv, json, gc


def gerar(x, y, w, h, dpi, modo):
    assert (x, w, dpi, modo) == (0, 42, 600, 2)
    a = faixa(kit, y, h, dpi)
    return a, [a.shape[1] // 5] * 5


@functools.lru_cache(3)
def padrao(dpi):
    b, _, _ = ler_kit(kit)
    pdf = fitz.open(stream=b, filetype="pdf")
    pix = pdf[0].get_pixmap(
        clip=fitz.Rect(0, 496, 1105, 523) * (72 / 25.4), dpi=dpi, colorspace=fitz.csGRAY
    )
    return np.frombuffer(pix.samples, dtype="u1").reshape(pix.height, pix.width)


def amostra(dpi=600, Y=509, dy=8, dxs=None, dys=None, efeito=True):
    a = padrao(dpi)
    h, w = a.shape
    n = round(5368 * dpi / 600)
    mat = np.zeros((3, n * 5), "u1")
    for i in range(5):
        x = (
            round(19.1 * dpi / 25.4)
            + i * (dpi * 42 // 5)
            - round(164 * dpi / 600)
            + (dxs[i] if dxs else 0)
        )
        for j in range(3):
            y = round((Y - 496) * dpi / 25.4) + (j - 1) * dy + (dys[i] if dys else 0)
            mat[j, n * i : n * (i + 1)] = a[y, x : x + n]
    for ini in [0, n * 5 - 155]:
        mat[:, ini : ini + 155] = 220
        mat[:, ini + 55 : ini + 63] = 25
        mat[:, ini + 75 : ini + 83] = 25
    if efeito:
        from scipy.ndimage import gaussian_filter1d

        mat = gaussian_filter1d(mat, efeito, axis=1)
    return mat


class Tudo(Osc):
    def __init__(self, lib):
        self.t = 0
        self.frame = 0
        self.comandos = []
        self.hist = []
        self.maxI = 660
        super().__init__(lib)
        self.hook(0x10006D40, 8, 0x10006D40)
        self.hook(0x100F4990, 4, 0x100F4990)
        for a, pop in [
            (0x1006FA00, 4),
            (0x1006F990, 4),
            (0x1006FB40, 4),
            (0x1006FA70, 8),
            (0x1006FBC0, 0),
            (0x10070EB0, 4),
            (0x1015B1C0, 0),
            (0x101A8615, 0),
        ]:
            self.hook(a, pop, a)
        for i, key in enumerate((0x101C71C4, 0x101C71FC)):
            addr = EX + 0x900 + i * 32
            self.w(key, u32(addr))
            self.hook(addr, 0, key)
        self.u.hook_add(UC_HOOK_CODE, self.fim, begin=0x10153840, end=0x10153840)

    def fim(self, u, pc, sz, ct):
        if pc == 0x10153840:
            u.emu_stop()
        if pc == 0x1018035E:
            self.hist.append(
                [
                    self.frame,
                    self.t,
                    self.get(O + 0xAE0, "5i"),
                    self.get(O + 0x1DE0, "5d"),
                    self.get(O + 0x1E58, "4d"),
                    self.get(O + 0x1E98, "4b"),
                    self.get(O + 0xC88, "d")[0],
                    self.get(O + 0x1F80, "i")[0],
                ]
            )
            if self.frame >= self.maxI:
                u.emu_stop()

    def api(self, u, pc, sz, ct):
        a, pop = self.hooks[pc]
        sp = u.reg_read(SP)
        ret, x, y, z = self.get(sp, "4I")
        res = 0
        if a == 0x101C7290:
            res = self.t
        elif a == 0x10158DB0:
            self.pedido = x
        elif a == 0x10158D10:
            self.frame += 1
            self.t += 100
            self.a = self.fig(self)
            self.sinal()
        elif a in [0x1006FA00, 0x1006F990, 0x1006FB40, 0x1006FA70, 0x1006FBC0]:
            self.comandos.append(
                [
                    self.frame,
                    self.t,
                    hex(a),
                    x if pop else -1,
                    self.get(sp + 8, "i")[0] if pop == 8 else None,
                ]
            )
            if pop:
                self.put(
                    C + 4 + 4 * x, "I", {0x1006FA00: 2, 0x1006F990: 1, 0x1006FB40: 3, 0x1006FA70: 3}[a]
                )
        elif a in (0x101C71C4, 0x101C71FC, 0x1015B1C0, 0x10070EB0, 0x101A8615):
            pass
        elif a in (0x10006D40, 0x100F4990):
            res = u.reg_read(CX)
        else:
            return super().api(u, pc, sz, ct)
        u.reg_write(AX, res)
        u.reg_write(SP, sp + 4 + pop)
        u.reg_write(IP, ret)

    def iniciar(self, fonte, fig, dpi=600):
        self.preparar(dpi)
        self.imagem = fonte
        self.fig = fig
        self.u.reg_write(SP, S)
        self.u.reg_write(CX, T)
        self.w(S, u32(F))
        self.u.emu_start(0x101531F0, F, timeout=300000000)
        final = self.u.reg_read(IP)
        if final != F:
            raise RuntimeError("Execução incompleta em " + hex(final))
        return final


def levar(m):
    if not hasattr(m, "prof"):
        m.prof = amostra(Y=round(m.pos * 25.4 / 1200, 3), dy=8, efeito=m.sigma)
    if not hasattr(m, "moto"):
        m.moto = np.zeros(5) + m.ini
        m.com = 0
        m.run = np.zeros(5)
    for i, t, ar, j, v in m.comandos[m.com :]:
        if j < 0:
            m.run[:] = 0
            continue
        m.run[j] = {"0x1006fa00": 1, "0x1006f990": -1, "0x1006fa70": 0, "0x1006fb40": 0}[ar]
        if v is not None:
            m.moto[j] += v * m.fator
    m.com = len(m.comandos)
    m.moto += m.run * m.delta
    m.posicoes.append(m.moto.tolist())
    im = m.prof.copy()
    for ini, off in [(0, m.moto[0]), (m.n * 5 - 155, m.moto[-1])]:
        x = np.arange(155)
        im[:, ini : ini + 155] = np.rint(
            220 - 195 * (np.clip(4.5 - abs(x - 58.5), 0, 1) + np.clip(4.5 - abs(x - 78.815 - off), 0, 1))
        ).astype("u1")
    return im


class Final(Tudo):
    def __init__(self, lib):
        super().__init__(lib)
        self.por_modo = {600: [0] * 7, 1200: [0] * 7}
        self.stitches = []
        self.modo = 600
        self.rodadas = []
        self.testes = []
        self.historico = []
        for a, pop in [
            (0x10073FF0, 4),
            (0x10070440, 4),
            (0x10079380, 4),
            (0x10144970, 0),
            (0x1006D260, 0),
            (0x10147970, 4),
            (0x100739C0, 12),
            (0x10148AB0, 4),
            (0x10007610, 0),
            (0x10073B90, 4),
        ]:
            self.hook(a, pop, a)
        for j, p in [(0x10, 4), (0x18, 0), (0x24, 0)]:
            self.hook(EX + 0x600 + j * 4, p, j)
        for key, n in [(0x101C7094, 4), (0x101C70E8, 16)]:
            addr = EX + 0xB00 + len(self.hooks) * 4
            self.w(key, u32(addr))
            self.hook(addr, n, key)
        for pc in [0x10154048, 0x101540AA, 0x1015409F, 0x10153E00]:
            self.u.hook_add(UC_HOOK_CODE, self.trace, begin=pc, end=pc)

    def fim(self, u, pc, sz, ct):
        if pc != 0x10153840:
            return super().fim(u, pc, sz, ct)

    def trace(self, u, pc, sz, ct):
        super().trace(u, pc, sz, ct)
        if pc == 0x10154048:
            self.v1 = self.get(self.AUTO + 0x13A8, "4d")

    def api(self, u, pc, sz, ct):
        a, pop = self.hooks[pc]
        sp = u.reg_read(SP)
        ret, x, y, z = self.get(sp, "4I")
        obj = u.reg_read(CX)
        res = 0
        if a == 0x24:
            res = 2
        elif a == 0x18:
            res = 9
        elif a == 0x10:
            self.put(x, "7i", *self.por_modo[self.modo])
        elif a == 0x10073FF0:
            res = [600, 1200][x]
        elif a == 0x1006EEE0:
            self.modo = x
        elif a == 0x10070440:
            self.put(x, "I", int(self.modo == 1200))
        elif a == 0x10079380:
            self.atual = self.get(x, "7i")
            self.por_modo[self.modo] = self.atual
            self.stitches.append([self.modo, *self.atual])
        elif a == 0x1006D260:
            res = obj
            self.put(obj, "I", V)
            self.put(obj + 0x28, "I", 600)
        elif a == 0x10148AB0:
            self.AUTO = obj
            img, widths = self.fimg()
            h, w = img.shape
            self.w(PIX, img.tobytes())
            self.put(obj + 0x20 + 0x38, "III", h * w, h * w, PIX)
            self.put(obj + 0x20 + 0x44, "5I", *widths)
            self.put(obj + 0x20 + 0x68, "6I", w, w, h, h, 600, 1)
            res = 1
        elif a == 0x10007610:
            self.w(x, b"\0")
            self.logs.append(bytes(self.r(y, 100)).split(b"\0")[0].decode("latin1"))
        elif a in (0x101C7094, 0x101C70E8, 0x100739C0, 0x10147970, 0x10144970, 0x10073B90):
            pass
        else:
            return super().api(u, pc, sz, ct)
        u.reg_write(AX, res)
        u.reg_write(SP, sp + 4 + pop)
        u.reg_write(IP, ret)

    def preparar(self, dpi):
        super().preparar(dpi)
        for j in (0x10, 0x18, 0x24):
            self.put(V + j, "I", EX + 0x600 + j * 4)
        self.put(D + 0x140, "B", 1)
        self.put(D + 0x158, "2d", 440 / 25.4, 100 / 25.4)


def tentar(m, dy=0):
    def fimg():
        a = faixa(kit, 440 / 25.4, 2.5, 600)
        w = a.shape[1] // 5
        if dy:
            a = a.copy()
            a[:, 2 * w : 3 * w] = np.roll(a[:, 2 * w : 3 * w], dy, axis=0)
        return a, [w] * 5

    m.fimg = fimg


def mover(m):
    im = levar(m)
    for i, off in enumerate(m.moto):
        d = -off
        if not hasattr(m, "banco"):
            m.banco = {}
        n = m.n
        lo = int(np.floor(d))
        f = d - lo
        for r in [lo, lo + 1]:
            if r not in m.banco:
                m.banco[r] = amostra(Y=round(m.pos * 25.4 / 1200, 3), dy=8, dys=[r] * 5, efeito=0.5)
        z = slice(i * n + (155 if i == 0 else 0), (i + 1) * n - (155 if i == 4 else 0))
        im[:, z] = np.rint((1 - f) * m.banco[lo][:, z] + f * m.banco[lo + 1][:, z]).astype("u1")
    return im


def acoplar(m):
    def fimg():
        a = faixa(kit, 440 / 25.4, 2.5, 600).copy()
        w = a.shape[1] // 5
        for j, off in enumerate(m.moto):
            s = slice(j * w, (j + 1) * w)
            a[:, s] = np.roll(a[:, s], round(off), axis=0)
        return a, [w] * 5

    m.fimg = fimg


def caso(nome, ini, sigma, acoplado, dy=0):
    m = Final(lib)
    m.ini = ini
    m.delta = 0.15
    m.fator = 0.1
    m.maxI = 700
    m.posicoes = []
    m.sigma = sigma
    if acoplado:
        acoplar(m)
    else:
        tentar(m, dy)
    m.iniciar(gerar, mover if acoplado else levar)
    colunas = (
        ["leitura", "tempo_virtual_ms"]
        + [
            n + "_" + l
            for n, ls in [
                ("estado", "ABCDE"),
                ("Y", "ABCDE"),
                ("X", ["AB", "BC", "CD", "DE"]),
                ("flag", ["AB", "BC", "CD", "DE"]),
            ]
            for l in ls
        ]
        + ["alvo", "contador"]
        + ["motor_" + l for l in "ABCDE"]
    )
    with (out / (nome + ".csv")).open("w", newline="") as fp:
        wr = csv.writer(fp)
        wr.writerow(colunas)
        for (i, t, s, y, x, f, v, c), mm in zip(m.hist, m.posicoes, strict=True):
            wr.writerow([i, t, *s, *y, *x, *f, v, c, *mm])
    ache = [i for i in m.logs if ("HorizontalLine" in i or "ERROR" in i or "Alignment within" in i)][:13]

    def dd(h):
        return dict(estados=h[2], y=h[3], amplitude_y=float(np.ptp(h[3])), x=h[4], flags=h[5])

    r = dict(
        entrada_px=ini,
        sigma_px=sigma,
        acoplado=acoplado,
        desvio_final_extra_C=dy,
        retorno=hex(m.u.reg_read(AX)),
        leituras=len(m.hist),
        primeira=dd(m.hist[0]),
        ultima=dd(m.hist[-1]),
        emendas_validas_em_todas=sum(all(i[5]) for i in m.hist),
        quadros_com_estados_distintos=sum(len(set(i[2])) > 1 for i in m.hist),
        retornos={
            a: hex(x)
            for a, x in m.eventos.items()
            if a.startswith("0x10153") and int(a, 16) <= 0x10153382
        },
        janela=m.scan,
        centro_px=m.get(T + 0x770, "d")[0],
        variacao_mm=m.get(T + 0x778, "d")[0],
        limite_mm=m.get(T + 0x780, "d")[0],
        y_inicio=m.get(T + 0x6B0, "5d"),
        y_fim=m.get(T + 0x6F0, "5d"),
        posicao=m.pos,
        posicao_mm=m.pos * 25.4 / 1200,
        modo=m.pedido,
        vertical_final_px=getattr(m, "v1", None),
        tabelas_em_ram=m.stitches,
        motores=m.comandos,
        log=ache,
    )
    print(nome, r["retorno"], r["leituras"], r["ultima"], flush=True)
    return r


def controles():
    m = Osc(lib)

    def uma(Y, sigma, dx=None, dy=None, apagar=False):
        m.w(S - 0x10000, bytes(0x10000))
        m.preparar()
        a = amostra(Y=Y, dy=8, dxs=dx, dys=dy, efeito=sigma)
        if apagar:
            a[:, 155:-155] = 255
        r = m.rodar(a)
        assert r["pc"] == "0x1018035e"
        return dict(
            Y=Y,
            sigma=sigma,
            dx=dx,
            dy=dy,
            apagar=apagar,
            erro=hex(r["erro"]),
            y=r["y"],
            x=r["x"],
            flags=r["flags"],
            ok=not r["erro"] and all(r["flags"]),
        )

    probes = [
        uma(508.3, 0.5, a, b, c)
        for a, b, c in [
            (None, None, False),
            ([0, 2, 0, 0, 0], None, False),
            (None, [0, 0, 2, 0, 0], False),
            (None, [0, 1, -1, 2, 0], False),
            (None, None, True),
        ]
    ]
    grade = {str(s): [uma(505 + i * 0.4, s) for i in range(21)] for s in [0, 0.5, 0.7, 0.8, 1, 1.2]}
    validos = {s: sum(int(r["ok"]) for r in g) for s, g in grade.items()}
    print("4 emendas válidas entre 21 posições", validos, flush=True)
    del m
    gc.collect()
    final = []
    for dy in (0, 1, 2, 3, 4, 5, 6, 8, 12, -5, -6):
        m = Final(lib)
        m.preparar(600)
        tentar(m, dy)
        m.put(T + 8 + 0x78, "i", 600)
        rc = m.executar(0x10153E00, T)
        final.append(
            dict(dy_C=dy, vertical=getattr(m, "v1", None), rc=hex(rc), tabelas_em_ram=m.stitches)
        )
        del m
        gc.collect()
    print("C deslocada", [(r["dy_C"], r["rc"]) for r in final], flush=True)
    return dict(deslocamentos=probes, aceitos=validos, grade=grade, verificacao_final=final)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("worker", type=Path)
    ap.add_argument("saida", type=Path)
    ap.add_argument(
        "--kit",
        type=Path,
        default=Path(__file__).resolve().parents[1]
        / "r05"
        / "entradas"
        / "CAMP_HD_Ultra_Full_Calibration_R04B.zip",
    )
    args = ap.parse_args()
    kit = args.kit
    lib = args.worker
    out = args.saida
    out.mkdir(exist_ok=True, parents=True)
    r = {}
    for nome, ini, sigma, ac in [
        ("desfoque", 0.0, 1.0, False),
        ("assimetrico", [0.0, 1.0, -1.5, 2.0, 0.0], 0.5, True),
        ("nominal", 0.0, 0.5, False),
    ]:
        r[nome] = caso(nome, ini, sigma, ac)
        gc.collect()
        (out / "ciclos.json").write_text(json.dumps(r, indent=2) + "\n")
    (out / "controles.json").write_text(json.dumps(controles(), indent=2) + "\n")
