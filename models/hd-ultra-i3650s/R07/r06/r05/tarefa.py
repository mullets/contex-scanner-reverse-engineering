"""CTaskReadBarCode::DoTaskUnsafe isolada. Substitui a aquisição física por uma imagem da região pedida."""

from motor import *
from unicorn.x86_const import UC_X86_REG_XMM0 as X0, UC_X86_REG_XMM1 as X1
import math


class Tarefa(Leitor):
    def __init__(self, path):
        super().__init__(path)
        self.u.mem_map(0, 0x1000, UC_PROT_READ | UC_PROT_WRITE)
        for i, off in enumerate([0x101C719C, 0x101C71B4, 0x101C760C, 0x101C708C, 0, 0]):
            dest = EX + 512 + i * 32
            if off:
                self.w(off, u32(dest))
            self.u.hook_add(UC_HOOK_CODE, self._api, begin=dest, end=dest)
        self.u.hook_add(UC_HOOK_CODE, self._api, begin=0x100F7650, end=0x100F7650)
        # O bloco de registro textual inclui data/hora do Windows. É somente saída de log.
        self.u.hook_add(UC_HOOK_CODE, self._api, begin=0x1008D390, end=0x1008D390)
        for pc in (0x1008C562, 0x1008D6CB, 0x1008D766, 0x1008D7BF):
            self.u.hook_add(UC_HOOK_CODE, self._trace, begin=pc, end=pc)

    def _trace(self, u, a, sz, ctx):
        if a == 0x1008C562:
            self.tr["leitura"] = u.reg_read(AX)
        elif a == 0x1008D6CB:
            self.tr["parser"] = u.reg_read(AX) & 255
        elif a == 0x1008D766:
            self.tr["checou_tipo"] = True
        elif a == 0x1008D7BF:
            self.tr["prosseguiu"] = True

    def _api(self, u, a, sz, ctx):
        i = (a - EX - 512) // 32
        sp = u.reg_read(SP)
        ret, x, y, z = struct.unpack("<4I", self.r(sp, 16))
        pop = 0
        if a == 0x100F7650:
            x0, y0, w, h, dpi, modo = struct.unpack("<4dII", self.r(sp + 4, 40))
            self.tr["aquisicao_pol"] = [x0, y0, w, h]
            self.tr["ppi"] = dpi
            self.tr["modo"] = modo
            im = self.fonte(x0, y0, w, h, dpi)
            ny, nx = im.shape
            assert 0 < nx * ny <= 16000000 and im.dtype == np.uint8
            self.w(P, im.tobytes())
            for off, val in [(0x40, P), (0x68, nx), (0x70, ny), (0x78, dpi), (0x7C, 1)]:
                self.w(T + 0x388 + off, u32(val))
            self.tr["px"] = [nx, ny]
            pop = 80
            u.reg_write(AX, 0)
        elif a == 0x1008D390:
            pass
        elif i in (0, 1):
            u.reg_write(AX, 1)
        elif i == 2:

            def low(r):
                return struct.unpack("<d", u.reg_read(r).to_bytes(16, "little")[:8])[0]

            u.reg_write(X0, int.from_bytes(struct.pack("<d", math.pow(low(X0), low(X1))), "little"))
        elif i == 3:
            assert (x, y, z) == (0xC1, 0x1C, 0)
            u.reg_write(AX, self.largura)
            pop = 12
        elif i == 4:
            u.reg_write(AX, self.cameras)
        elif i == 5:
            u.reg_write(AX, self.familia)
        else:
            raise RuntimeError(hex(a))
        u.reg_write(SP, sp + 4 + pop)
        u.reg_write(IP, ret)

    def processar(self, fonte, largura=50400, cameras=5, familia=5, exigir_it8=True):
        self.reset()
        self.tr = {}
        self.fonte = fonte
        self.largura, self.cameras, self.familia = largura, cameras, familia
        self.w(T + 8, u32(T + 0x3100))
        self.w(T + 0x3100, u32(T + 0x3200))
        self.w(T + 0x3200 + 0x20, u32(EX + 512 + 4 * 32))
        self.w(T + 0x3200 + 0x28, u32(EX + 512 + 5 * 32))
        self.w(T + 0x88, struct.pack("<4d", -1, -1, 25 / 25.4, 120 / 25.4))
        self.w(T + 0x12C0, struct.pack("<3d", *([-6.5] * 3)))
        self.w(T + 0x1234, bytes((int(exigir_it8), 0)))
        self.tr["retorno"] = self.executar(0x1008C240, T)
        self.amostras = np.frombuffer(self.r(B, 3200), dtype="<i4").reshape(20, 40).copy()

        def string(a):
            return bytes(self.r(B + a, 16)).split(b"\0")[0].decode("ascii", "replace")

        self.tr.update(
            limiar=self.r(T + 0x1218, 1)[0],
            cantos=list(struct.unpack("<8i", self.r(T + 0x1288, 32))),
            indicadores=list(self.r(B + 0xC80, 8)),
            versao=struct.unpack("<i", self.r(B + 0xC88, 4))[0],
            WB=list(struct.unpack("<6d", self.r(B + 0xC90, 48))),
            flags=struct.unpack("<H", self.r(B + 0xCC0, 2))[0],
            IT8=string(0xCC4),
            batch=string(0xCDC),
            id_folha=struct.unpack("<i", self.r(B + 0xCFC, 4))[0],
        )
        return self.tr
