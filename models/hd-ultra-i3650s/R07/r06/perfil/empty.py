"""Emula a tarefa EmptyScan de ToW42 com respostas artificiais do scanner."""

from matriz import (
    args,
    Teste,
    T,
    SCA,
    U,
    CX,
    AX,
    IP,
    SP,
    STACK,
    EXIT,
    UC_HOOK_CODE,
    verificar,
    DLL,
)
import json, struct, pefile
from unicorn.x86_const import UC_X86_REG_ESI as SI

# OffsetY, Length, Resolution, ScanCommand, ScanSpeed, LGO, AddedSWPixels, RandomStitching, Correlation, LGM, CFC
CONFIG = (0.0, 1.0, 600, 0, 100, 1, 1, 1, 1, 1, 1)
LINHA = 75600
BUFFER = LINHA * 10


class Vazio(Teste):
    def __init__(self, img, c):
        super().__init__(img, {})
        self.c = c
        self.w(T + 8, U(SCA))
        self.w(SCA, U(0x102B296C))
        self.w(T + 0x388, struct.pack("<ddI8B", *CONFIG))
        self.blocks = 0
        self.lines = []
        self.hw = {}
        self.pop = {
            0x100C47BE: 4,
            0x100C47E8: 4,
            0x100C4812: 4,
            0x100C4879: 0,
            0x1013D076: 4,
            0x1013D0AA: 28,
            0x1013D0DC: 16,
            0x1013D15F: 12,
            0x10079B4F: 16,
            0x1013D242: 0,
            0x1013D263: 8,
            0x1013D270: 0,
            0x1013D28F: 4,
            0x1013D29B: 8,
            0x1013CD54: 12,
            0x1013CD96: 4,
            0x1013CDE4: 0,
            0x1013CE24: 0,
            0x1013CE69: 8,
            0x1013CEFD: 0,
            0x1013CF1C: 4,
            0x1013CF34: 0,
        }
        for a in self.pop:
            self.u.hook_add(UC_HOOK_CODE, self.runtime, begin=a, end=a)
        self.u.hook_add(UC_HOOK_CODE, self.count, begin=0x1013CED7, end=0x1013CED7)

    def count(self, u, a, sz, ctx):
        self.lines.append(self.val(u.reg_read(SI) + 0x38))

    def runtime(self, u, a, sz, ctx):
        sp = u.reg_read(SP)
        arg = struct.unpack("<6I", self.r(sp, 24))
        out = 0
        if a == 0x100C47BE:
            self.hw["flags_1"] = list(self.r(arg[0], 5))
            if self.c == "falha_inicial":
                out = 0x1234
        if a == 0x100C47E8:
            self.hw["flags_2"] = arg[0]
        if a == 0x100C4812:
            self.hw["flags_3"] = arg[0]
        if a in (0x100C4879, 0x10079B4F):
            out = 1
        if a == 0x1013D15F:
            assert arg[:3] == (0xC1, 0x1C, 0)
            out = 50400
        if a == 0x1013D242:
            self.hw["modo_resX_resY_x_y_largura_altura"] = list(
                struct.unpack("<7I", self.r(SCA + 0x58, 28))
            )
            self.hw["velocidade"] = self.r(SCA + 0x80, 1)[0]
            if self.c == "falha_janela":
                out = 0x1234
        if a == 0x1013CD54:
            assert arg[:3] == (0xC1, 0x18, 0)
            out = 0 if self.c == "buffer_zero" else BUFFER
        if a == 0x1013CD96:
            self.hw["comando"] = arg[0]
        if a == 0x1013CDE4:
            self.blocks += 1
            assert self.blocks <= 121 and arg[2] == BUFFER
            n = BUFFER
            if self.c == "fracionado":
                n -= 1
            if self.c == "fim_imediato":
                n = 0
                out = 0x3B0A
            if self.c == "falha_leitura":
                n = 0
                out = 0x1234
            if self.c == "fim_600" and self.blocks == 61:
                n = 0
                out = 0x3B09
            self.w(arg[5], U(n))
        if a == 0x1013CE69:
            assert arg[1] == 8
            self.w(arg[0], struct.pack("<8I", LINHA, 0, 0, 0, 0, 0, 0, 0))
        u.reg_write(AX, out)
        u.reg_write(SP, sp + self.pop[a])
        u.reg_write(IP, a + sz)

    def run(self):
        self.w(STACK, U(EXIT))
        self.u.reg_write(SP, STACK)
        self.u.reg_write(CX, T)
        self.u.emu_start(0x100C4760, EXIT, timeout=5000000)
        assert self.u.reg_read(IP) == EXIT
        return dict(
            self.hw,
            leituras=self.blocks,
            linhas=self.lines[-1] if self.lines else 0,
            retorno=hex(self.u.reg_read(AX)),
        )


if __name__ == "__main__":
    img = pefile.PE(
        data=verificar(args.dll, DLL), fast_load=True
    ).get_memory_mapped_image()
    results = {}
    for caso in (
        "fim_600",
        "contador_1200",
        "fim_imediato",
        "falha_leitura",
        "buffer_zero",
        "fracionado",
        "falha_janela",
        "falha_inicial",
    ):
        t = Vazio(img, caso)
        try:
            results[caso] = t.run()
        except Exception:
            print(
                caso,
                hex(t.u.reg_read(IP)),
                hex(t.val(t.u.reg_read(SP))),
                t.hw,
                t.blocks,
            )
            raise
        print(caso, results[caso])
    assert (
        results["fim_600"]["linhas"] == 600
        and results["contador_1200"]["linhas"] == 1200
    )
    assert results["fim_600"]["modo_resX_resY_x_y_largura_altura"] == [
        3,
        600,
        600,
        0,
        0,
        50400,
        1200,
    ]
    for caso, rc in zip(
        results,
        ("0x0", "0x0", "0x0", "0x1234", "0x84370388", "0x84370389", "0x1234", "0x1234"),
    ):
        assert results[caso]["retorno"] == rc, (caso, results[caso])
    args.saida.mkdir(exist_ok=True, parents=True)
    (args.saida / "empty.json").write_text(
        json.dumps(results, indent=2) + "\n", encoding="utf-8"
    )
