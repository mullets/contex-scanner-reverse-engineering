"""Detecção da carta no raster RGB por CFindIT8 do Worker, com substitutos em memória para as funções de sistema."""

import struct
from motor import *
from PIL import Image
import pymupdf as fitz
import numpy as np
from bateria import ler_kit


class Carta(Leitor):
    def __init__(self, path):
        super().__init__(path)
        self.u.mem_map(0, 0x1000, UC_PROT_READ | UC_PROT_WRITE)
        self.u.mem_map(0x30000000, 0x11000000, UC_PROT_READ | UC_PROT_WRITE)
        self.u.mem_map(0x12000000, 0x14000000, UC_PROT_READ | UC_PROT_WRITE)
        self.w(0x101C7624, u32(EX + 920))
        self.w(EX + 920, bytes.fromhex("dd442404c3"))
        self.u.hook_add(UC_HOOK_CODE, self._round, begin=EX + 920, end=EX + 920)
        self.w(0x101C7610, u32(EX + 960))
        self.w(EX + 960, bytes.fromhex("f20f51c0c3"))  # sqrtsd xmm0, xmm0
        self.w(0x101C7618, u32(EX + 880))
        self.w(EX + 880, b"\xd9\x44\x24\x04\xc3")  # fld dword ptr [esp+4], ret
        self.u.hook_add(UC_HOOK_CODE, self._round, begin=EX + 880, end=EX + 880)
        self.w(0x101C7200, u32(EX + 800))
        for pc in (0x101A7E8B, 0x101A7EC9, 0x101A7ED2, 0x101A7EBB, 0x101A995F, 0x10007610, EX + 800):
            self.u.hook_add(UC_HOOK_CODE, self.runtime, begin=pc, end=pc)

    def _round(self, u, a, sz, ct):
        addr = u.reg_read(SP) + 4
        fmt = "<d" if a == EX + 920 else "<f"
        x = struct.unpack(fmt, self.r(addr, struct.calcsize(fmt)))[0]
        self.w(addr, struct.pack(fmt, float(np.copysign(np.floor(abs(x) + 0.5), x))))

    def runtime(self, u, a, sz, ct):
        sp = u.reg_read(SP)
        r, x, y, z, v, w = struct.unpack("<6I", self.r(sp, 24))
        if a in (0x101A7E8B, 0x101A7EC9):
            n = (x + 15) // 16 * 16
            assert 0 < n <= 0x11000000
            assert self.heap + n < 0x26000000
            u.reg_write(AX, self.heap)
            self.heap += n
        elif a == 0x101A995F:
            assert z <= 0x11000000
            if z:
                self.w(x, bytes(self.r(y, z)))
            u.reg_write(AX, x)
        elif a == 0x10007610:
            fmt = bytes(self.r(y, 120)).split(b"\0")[0].decode("latin1")
            if "%s" in fmt:
                z = bytes(self.r(z, 120)).split(b"\0")[0].decode("latin1")
            args = tuple(t - 2**32 if type(t) == int and t >= 2**31 else t for t in (z, v, w))
            txt = fmt % (args[: fmt.count("%")])
            self.w(x, txt.encode() + b"\0")
            u.reg_write(AX, len(txt))
        elif a == EX + 800:
            n, cap = struct.unpack("<II", self.r(x + 16, 8))
            if cap >= 16:
                x = struct.unpack("<I", self.r(x, 4))[0]
            self.logs.append(bytes(self.r(x, min(n, 150))).decode("latin1"))
        u.reg_write(SP, sp + 4)
        u.reg_write(IP, r)

    def carta(self, im, dpi, modo=1, metodo=0x1012D3E0):
        self.reset()
        self.heap = 0x12000000
        self.w(T, bytes(0x9000))
        ny, nx, _ = im.shape
        assert 0 < im.nbytes <= 0x11000000 and im.dtype == np.uint8
        self.w(0x30000000, im.tobytes())
        self.executar(0x10129350, T)
        self.w(T, u32(T + 0x4000))
        self.w(T + 0x3070, bytes([modo]))
        for off, val in [
            (0x38, im.nbytes),
            (0x3C, im.nbytes),
            (0x40, 0x30000000),
            (0x68, nx),
            (0x6C, nx * 3),
            (0x70, ny),
            (0x78, dpi),
            (0x7C, 2),
        ]:
            self.w(T + 0x4000 + off, u32(val))
        rc = self.executar(metodo, T)
        self.campos = np.frombuffer(self.r(T + 8, 9216), dtype="<f8").reshape(16, 24, 3).copy()
        self.centros = np.frombuffer(self.r(T + 0x244C, 3072), dtype="<i4").reshape(16, 24, 2).copy()
        return dict(
            retorno=rc if metodo == 0x1012D3E0 else rc & 255,
            log=self.logs,
            moldura=list(struct.unpack("<8i", self.r(T + 0x2408, 32))),
            fiduciais=list(struct.unpack("<8i", self.r(T + 0x242C, 32))),
        )


def rgb(doc, dpi, x=19.1, y=50.8, w=203.2, h=177.8):
    pix = doc[0].get_pixmap(
        dpi=dpi, clip=fitz.Rect(x, y, x + w, y + h) * (72 / 25.4), colorspace=fitz.csRGB
    )
    return np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, 3)
