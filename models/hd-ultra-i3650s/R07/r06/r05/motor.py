"""CAMP. Ensaio local de leitura raster e interpretação de matriz. Nenhum acesso ao SO convidado ou a dispositivos."""

from pathlib import Path
import struct, hashlib
import numpy as np
import pefile
from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE, UC_PROT_READ, UC_PROT_WRITE, UC_PROT_EXEC
from unicorn.x86_const import (
    UC_X86_REG_ESP as SP,
    UC_X86_REG_EIP as IP,
    UC_X86_REG_EAX as AX,
    UC_X86_REG_ECX as CX,
)

T = 0x3000000
B = T + 0x510
P = 0x4000000
S = 0x240000
F = 0x270000
EX = 0x280000
SHA = "c0591ffff90a1a5488fc0a6238662b181110c7b78e5670c69000bc9e2095e174"


def u32(x):
    return struct.pack("<I", x)


class Leitor:
    def __init__(self, path):
        b = Path(path).read_bytes()
        if hashlib.sha256(b).hexdigest() != SHA:
            raise ValueError("Requer ScanTrustWorker.dll do build 97539 especificado")
        pe = pefile.PE(data=b, fast_load=True)
        self.u = u = Uc(UC_ARCH_X86, UC_MODE_32)
        self.r, self.w = u.mem_read, u.mem_write
        for x, n in [(0x200000, 0x100000), (T, 0x20000), (P - 0x10000, 0x1010000)]:
            u.mem_map(x, n, UC_PROT_READ | UC_PROT_WRITE)
        u.mem_map(0x10000000, 0x600000, UC_PROT_READ | UC_PROT_EXEC)
        u.mem_write(0x10000000, pe.get_memory_mapped_image())
        u.mem_protect(F, 4096, UC_PROT_READ | UC_PROT_EXEC)
        u.mem_protect(EX, 4096, UC_PROT_READ | UC_PROT_EXEC)
        # Somente cópia da CRT e funções de log. Nenhum resultado de leitura ou aceitação é injetado.
        self.logs = []
        for i, offset in enumerate(
            [0x101C71A4, 0x101C7204, 0x101C71CC, 0x101C7198, 0x101C71D0, 0x101C755C, 0x101C7560]
        ):
            dest = EX + 32 * i
            self.w(offset, u32(dest))
            u.hook_add(UC_HOOK_CODE, self._runtime, begin=dest, end=dest)
        self.reset()

    def reset(self):
        self.w(T, bytes(0x4000))
        for a in (B + 0xCC4, B + 0xCDC, T + 0x121C):
            self.w(a + 20, u32(15))
        for i in (0, 1):
            p = T + 0x2000 + 0x400 * i
            self.w(T + 0x12A8 + 12 * i, struct.pack("<3I", p, p, p + 0x400))
        self.logs = []

    def _runtime(self, u, a, sz, ctx):
        i = (a - EX) // 32
        sp = u.reg_read(SP)
        ret, x, y, z, v, k = struct.unpack("<6I", self.r(sp, 24))
        pop = 0
        if i == 5:
            assert z <= 65536
            if z:
                self.w(x, bytes(self.r(y, z)))
            u.reg_write(AX, x)
        elif i == 6:
            assert z <= 65536
            if z:
                self.w(x, bytes([y & 255]) * z)
            u.reg_write(AX, x)
        elif i in (0, 3):
            pop = 12
        elif i == 2:
            u.reg_write(AX, 0)
        elif i in (1, 4):
            if 0x10000000 < z < 0x10500000:
                self.logs.append((bytes(self.r(z, 100)).split(b"\0")[0].decode(errors="replace"), v, k))
        u.reg_write(SP, sp + 4 + pop)
        u.reg_write(IP, ret)

    def executar(self, addr, obj):
        self.u.reg_write(SP, S)
        self.u.reg_write(CX, obj)
        self.w(S, u32(F))
        try:
            self.u.emu_start(addr, F, timeout=8000000)
        except Exception:
            print("PC=", hex(self.u.reg_read(IP)), "últimos logs", self.logs[-6:])
            raise
        if self.u.reg_read(IP) != F:
            raise RuntimeError("Sem retorno no tempo limite")
        return self.u.reg_read(AX)

    def interpretar(self, amostras, limiar=128):
        self.w(B, np.asarray(amostras, dtype="<i4").reshape((20, 40)).tobytes())
        self.w(B + 0xD00, u32(limiar))
        ok = self.executar(0x100FACF0, B) & 255

        def string(a):
            return bytes(self.r(B + a, 16)).split(b"\0")[0].decode("ascii", "replace")

        return dict(
            parser=ok,
            indicadores=list(self.r(B + 0xC80, 8)),
            versao=struct.unpack("<i", self.r(B + 0xC88, 4))[0],
            WB=list(struct.unpack("<6d", self.r(B + 0xC90, 48))),
            flags=struct.unpack("<H", self.r(B + 0xCC0, 2))[0],
            IT8=string(0xCC4),
            batch=string(0xCDC),
            id_folha=struct.unpack("<i", self.r(B + 0xCFC, 4))[0],
        )

    def ler(self, im, dpi):
        self.reset()
        h, w = im.shape
        assert 0 < w * h <= 16000000 and im.dtype == np.uint8
        self.w(P, im.tobytes())
        for off, val in [(0x40, P), (0x68, w), (0x70, h), (0x78, dpi), (0x7C, 1)]:
            self.w(T + 0x388 + off, u32(val))
        rc = self.executar(0x1008DB10, T)
        thr = self.r(T + 0x1218, 1)[0]
        res = dict(leitura=rc, limiar=thr, cantos=list(struct.unpack("<8i", self.r(T + 0x1288, 32))))
        self.amostras = np.frombuffer(self.r(B, 3200), dtype="<i4").reshape(20, 40).copy()
        if rc == 0:
            res.update(self.interpretar(self.amostras, thr))
        return res
