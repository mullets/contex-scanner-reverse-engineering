"""CAMP. Análise horizontal do perfil ToW42 em memória. Nenhum acesso ao aparelho."""

from pathlib import Path
import sys, struct, math, functools

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "r05"))
from motor import *
from bateria import ler_kit
import pymupdf as fitz
from PIL import Image, ImageFilter
from unicorn.x86_const import UC_X86_REG_EBP as BP
from unicorn import UC_HOOK_MEM_INVALID

C = T + 0x3000
V = T + 0x4000
O = T + 0x6000
D = T + 0x9000
R = T + 0xB000
PIX = 0x18000000


class Osa(Leitor):
    def __init__(self, lib):
        super().__init__(lib)
        self.u.mem_map(0, 0x1000, UC_PROT_READ | UC_PROT_WRITE)
        self.u.mem_map(PIX - 0x10000, 0x9000000, UC_PROT_READ | UC_PROT_WRITE)
        self.u.hook_add(UC_HOOK_MEM_INVALID, self.fault)
        self.hooks = {}
        for a, b in [(0x101C7200, 0), (0x101C7334, 4), (0x101C7290, 0), (0x101C708C, 12)]:
            t = EX + 0x400 + len(self.hooks) * 32
            self.w(a, u32(t))
            self.hook(t, b, a)
        for a, b in [
            (0x1006EEE0, 4),
            (0x100F7650, 80),
            (0x10002880, 4),
            (0x10002EF0, 0),
            (0x100028E0, 8),
            (0x101A7EBB, 0),
            (0x10074900, 0),
            (0x10076160, 8),
            (0x10074680, 0),
            (0x10075070, 4),
            (0x10158DB0, 4),
            (0x100F0470, 0),
        ]:
            self.hook(a, b, a)
        for j in [0x1C, 0x20, 0x28]:
            self.hook(EX + 0x600 + j * 4, 0, j)
        for pc in [
            0x101532B1,
            0x101532C2,
            0x1015335B,
            0x10153368,
            0x10153375,
            0x10153382,
            0x10180336,
            0x1018033E,
            0x10180346,
            0x1018034E,
            0x10180356,
            0x1018035E,
        ]:
            self.u.hook_add(UC_HOOK_CODE, self.trace, begin=pc, end=pc)

    def hook(self, t, p, a):
        self.hooks[t] = (a, p)
        self.u.hook_add(UC_HOOK_CODE, self.api, begin=t, end=t)

    def fault(self, u, kind, ad, n, v, ct):
        print(
            "erro",
            kind,
            hex(ad),
            "pc",
            hex(u.reg_read(IP)),
            "stack",
            list(map(hex, self.get(u.reg_read(SP), "6I"))),
            "last",
            self.logs[-5:],
        )
        return False

    def trace(self, u, pc, sz, ct):
        self.eventos[hex(pc)] = u.reg_read(AX)

    def get(self, ad, fmt):
        return struct.unpack("<" + fmt, self.r(ad, struct.calcsize("<" + fmt)))

    def put(self, ad, fmt, *vals):
        self.w(ad, struct.pack("<" + fmt, *vals))

    def api(self, u, pc, sz, ct):
        a, pop = self.hooks[pc]
        sp = u.reg_read(SP)
        obj = u.reg_read(CX)
        ret, x, y, z = self.get(sp, "4I")
        res = 0
        if a in (0x20, 0x28):
            res = 5
        if a == 0x1C:
            res = 1
        if a == 0x101C708C:
            assert (x, y, z) == (193, 28, 0)
            res = 50400
        if a == 0x10002880:
            res = R
        if a == 0x100028E0:
            res = obj
            self.put(obj + 16, "II", 0, 15)
        if a == 0x10002EF0:
            fmt = bytes(self.r(z, 220)).split(b"\0")[0].decode("latin1")
            import re

            args = []
            j = sp + 16
            for tok in re.findall(r"%[ .0-9-]*[difc]", fmt):
                if tok[-1] == "f":
                    args.append(self.get(j, "d")[0])
                    j += 8
                else:
                    args.append(self.get(j, "i")[0])
                    j += 4
            try:
                self.logs.append(fmt % tuple(args))
            except:
                self.logs.append(fmt)
            self.w(x, b"\0")
        if a == 0x100F7650:
            q = self.get(sp + 4, "4dII")
            self.scan = q
            im, widths = self.imagem(*q)
            ny, nx = im.shape
            assert im.dtype == np.uint8 and nx * ny < 0x8F00000 and sum(widths) == nx
            self.w(PIX, im.tobytes())
            self.put(T + 8 + 0x38, "III", nx * ny, nx * ny, PIX)
            self.put(T + 8 + 0x44, "5I", *widths)
            self.put(T + 8 + 0x68, "6I", nx, nx, ny, ny, q[4], 1)
        if a == 0x10075070:
            self.pos = x
        if a == 0x100F0470:
            self.w(x, b"\0")
        if a == 0x10158DB0:
            self.pedido = x
            self.pcstop = hex(a)
            u.emu_stop()
            return
        u.reg_write(AX, res)
        u.reg_write(SP, sp + 4 + pop)
        u.reg_write(IP, ret)

    def inicializar(self, dpi=600, perfil=True):
        self.w(T, bytes(0x20000))
        self.logs = []
        self.eventos = {}
        self.pos = None
        self.pedido = None
        self.pcstop = None
        self.put(T, "I", C)
        self.put(C, "I", V)
        for j in [0x1C, 0x20, 0x28]:
            self.put(V + j, "I", EX + 0x600 + j * 4)
        self.put(C + 0x28, "I", dpi)
        self.put(V + 0x2C, "I", 0x10072FF0)
        self.put(T + 0x640, "II", D if perfil else 0, O)
        self.put(D + 0x78, "B", 1)
        self.put(D + 0x90, "d", 440 / 25.4)
        self.put(D + 0x168, "B", 1)
        self.put(D + 0x180, "dd", 497 / 25.4, 25.4 / 25.4)
        self.put(T + 0x668, "d", 5.0)
        self.put(T + 0x660, "I", 15)
        self.put(T + 0x770, "6d", -1e9, 1e9, 5, 45, 17.5, 2.5)

    def executar_osa(self, func, dpi=600, perfil=True):
        self.inicializar(dpi, perfil)
        self.imagem = func
        self.u.reg_write(SP, S)
        self.u.reg_write(CX, T)
        self.w(S, u32(F))
        self.u.emu_start(0x101531F0, F, timeout=12000000)
        stop = self.u.reg_read(IP)
        assert stop in [F, 0x10158DB0], hex(stop)
        return dict(
            fim=hex(stop),
            retorno=self.u.reg_read(AX) if stop == F else None,
            etapas=self.eventos,
            aquisicao=self.scan,
            inicio=self.get(T + 0x670, "5i"),
            fim_linha=self.get(T + 0x690, "5i"),
            y0=self.get(T + 0x6B0, "5d"),
            y1=self.get(T + 0x6F0, "5d"),
            inclinacao=self.get(T + 0x730, "5d"),
            centro_px=self.get(T + 0x770, "d")[0],
            variacao_mm=self.get(T + 0x778, "d")[0],
            limite_mm=self.get(T + 0x780, "d")[0],
            posicao=self.pos,
            modo=self.pedido,
            log=self.logs,
        )


@functools.lru_cache(5)
def faixa(kit, top, h, dpi):
    b, _, _ = ler_kit(kit)
    pdf = fitz.open(stream=b, filetype="pdf")
    box = fitz.Rect(19.1, top * 25.4, 1085.9, (top + h) * 25.4) * (72 / 25.4)
    pix = pdf[0].get_pixmap(clip=box, dpi=dpi, colorspace=fitz.csGRAY)
    a = np.frombuffer(pix.samples, dtype="u1").reshape(pix.height, pix.width)
    return a[: round(h * dpi), : 42 * dpi]
