from osa import *

L = T + 0x1D0
M = T + 0x14000
PILHA = 0x28000000


class Osc(Osa):
    def __init__(self, lib):
        super().__init__(lib)
        self.u.mem_map(PILHA, 0x12000000, UC_PROT_READ | UC_PROT_WRITE)
        self.u.mem_protect(0x10474000, 0x8000, UC_PROT_READ | UC_PROT_WRITE)
        for a, p in [
            (0x101A7EC9, 0),
            (0x101A7E8B, 0),
            (0x101A7ED2, 0),
            (0x101A996B, 0),
            (0x101A995F, 0),
            (0x101A9965, 0),
            (0x10158D10, 0),
        ]:
            self.hook(a, p, a)
        for a in [0x1018035E, 0x101803AE, 0x101803E0]:
            self.u.hook_add(UC_HOOK_CODE, self.fim, begin=a, end=a)

    def fim(self, u, pc, sz, ct):
        if pc == 0x1018035E:
            u.emu_stop()

    def alocar(self, n):
        r = self.hp
        self.hp += ((n + 31) // 16) * 16
        assert self.hp < PILHA + 0x12000000
        self.w(r, bytes(n))
        return r

    def api(self, u, pc, sz, ct):
        a, pop = self.hooks[pc]
        sp = u.reg_read(SP)
        ret, x, y, z = self.get(sp, "4I")
        if a in (0x101A7EC9, 0x101A7E8B):
            res = self.alocar(x)
        elif a in (0x101A996B, 0x101A995F, 0x101A9965):
            assert z < 0x1000000
            self.w(x, bytes([y & 255]) * z if a == 0x101A996B else bytes(self.r(y, z)))
            res = x
        elif a == 0x10158D10:
            res = 0
            self.sinal()
        elif a == 0x101A7ED2:
            res = 0
        else:
            return super().api(u, pc, sz, ct)
        u.reg_write(AX, res)
        u.reg_write(SP, sp + 4 + pop)
        u.reg_write(IP, ret)

    def preparar(self, dpi=600):
        self.inicializar(dpi)
        self.hp = PILHA
        self.executar(0x10178650, O)
        self.put(L + 0x50, "I", C)
        self.put(O + 0x1DC8, "I", M)
        self.put(O + 0x1F48, "4d", 1, -1, -0.45, 8.65)
        self.put(O + 0x1EF0, "d", dpi * 8.2 / 25.4)
        self.put(O + 0x1E20, "5B", 1, 1, 1, 1, 1)
        self.dpi = dpi
        self.n = round(5368 * dpi / 600)
        n = self.n
        self.put(M, "II", dpi, 5)
        for off, val in [
            (8, round(164 * dpi / 600)),
            (0x28, n - 1 - round(164 * dpi / 600)),
            (0x48, 0),
            (0x68, 24),
        ]:
            self.put(M + off, "5i", *[val] * 5)
        self.put(M + 0x88, "4i", 25, n - 140, 140, n - 25)
        self.put(L + 0x58 + 0x44, "5i", *[n * 3] * 5)
        self.put(L + 0x58 + 0x68, "6i", n * 5, n * 15, 1, 1, dpi, 2)
        self.put(L + 0x1E4, "2i", 0, n * 5 - 1)
        self.put(L + 0x1EC, "3I", *[PIX + i * 100000 for i in range(3)])
        self.put(L + 0x94, "I", n * 15)
        self.put(L + 0x58 + 0x40, "I", PIX + 400000)

    def sinal(self):
        for i, vals in enumerate(self.a):
            self.w(PIX + i * 100000, vals.tobytes())
        self.w(PIX + 400000, self.a.T.copy().tobytes())

    def rodar(self, arr):
        self.a = arr
        self.logs = []
        self.eventos = {}
        self.u.reg_write(SP, S)
        self.u.reg_write(CX, O)
        self.put(S, "II", F, L)
        self.u.emu_start(0x101802F0, F, timeout=9000000)
        return dict(
            pc=hex(self.u.reg_read(IP)),
            erro=self.get(O, "I")[0],
            linhas=[self.get(O + 8 + 0x98 * i + 0x40, "d")[0] for i in range(10)],
            k=self.get(O + 0x1DD0, "2d"),
            y=self.get(O + 0x1DE0, "5d"),
            x=self.get(O + 0x1E58, "4d"),
            flags=self.get(O + 0x1E98, "4b"),
            logs=self.logs,
        )
