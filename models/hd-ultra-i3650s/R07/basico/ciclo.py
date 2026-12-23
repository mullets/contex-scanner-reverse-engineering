"""Ensaio em RAM de CTaskCalibrateBasic, build 97539. Sem comunicação ou escrita em dispositivo."""

from pathlib import Path
import sys, struct, hashlib, json, argparse
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "r06" / "r05"))
from motor import *
from bateria import ler_kit, fitz, raster, Tarefa
from unicorn.x86_const import UC_X86_REG_EBP as BP, UC_X86_REG_ESI as SI, UC_X86_REG_EDI as DI
from unicorn import UC_HOOK_MEM_INVALID

CAM = T + 0x6000
KIT = ROOT / "r06" / "r05" / "entradas" / "CAMP_HD_Ultra_Full_Calibration_R04B.zip"


def valores(dll, doc):
    if doc:
        m = Tarefa(dll)
        v = m.processar(lambda x, y, w, h, dpi: raster(doc, x, y, w, h, dpi, 42))
        assert v["retorno"] == 0 and v["IT8"] == "R220702.it8"
        return struct.unpack("<6d", m.r(T + 0x1238, 48))


sys.path.insert(0, str(ROOT / "basico"))
from captura import Captura

TASK = T + 0xE000


class TarefaBasica(Captura):
    def __init__(self, dll, pag, dpi=600, modo="base", falha=0):
        super().__init__(dll, pag, dpi, modo)
        self.falha = falha
        self.refs = valores(dll, pag.parent)
        self.tabela = []
        self.io = []
        self.eventos = []
        self.camera_falha = None
        self.put(TASK + 8, "I", CAM)
        self.put(TASK + 0x4D0, "I", T)
        self.put(T + 0x505C, "i", -1)
        self.put(T + 0x14AC, "B", 1)
        self.put(T + 0x2D8, "8d", *self.refs[:3], self.refs[1], *self.refs[3:], self.refs[4])
        self.prepa = {0x1010B160: 0, 0x10109690: 0, 0x10109E60: 0, 0x10102050: 0, 0x10102C80: 0}
        self.fp = {
            0x1010E880: 0,
            0x10073180: 0,
            0x10070B30: 4,
            0x1007A5C0: 4,
            0x10070BF0: 0,
            0x10073FF0: 4,
            0x100704B0: 4,
            0x10073010: 4,
            0x10074900: 0,
            0x1007A140: 0,
            0x10072CA0: 0,
            **self.prepa,
        }
        for i, (ptr, pop) in enumerate(
            [
                (0x101C716C, 0),
                (0x101C711C, 0),
                (0x101C7170, 0),
                (0x101C706C, 4),
                (0x101C7194, 0),
                (0x101C7094, 4),
            ]
        ):
            pc = EX + 0xA00 + i * 16
            self.w(ptr, u32(pc))
            self._import[pc] = ptr
            self.fp[pc] = pop
        for a in [*self.fp, 0x10002880, 0x100028E0, 0x10004260, 0x10001AE0, 0x10119400, 0x10030570]:
            self.vigiar(a, self.api)
        for a in [
            0x101180DC,
            0x101180E1,
            0x10118314,
            0x10118319,
            0x101186ED,
            0x1009CE69,
            0x1009D0C7,
            0x1009D0F9,
        ]:
            self.vigiar(a, self.ev)
        self.u.hook_add(UC_HOOK_MEM_INVALID, self.fault)

    def put(self, a, f, *v):
        self.w(a, struct.pack("<" + f, *v))

    def fault(self, u, k, a, n, v, c):
        print(
            "mem",
            hex(u.reg_read(IP)),
            hex(a),
            n,
            hex(u.reg_read(CX)),
            [hex(i) for i in struct.unpack("<5I", self.r(u.reg_read(SP), 20))],
        )
        return False

    def ev(self, u, a, sz, ct):
        self.eventos.append(
            [
                hex(a),
                hex(self.get(AX)) if a in (0x101180E1, 0x10118319, 0x1009D0F9) else None,
                hex(self.val(T + 0x788)),
            ]
        )
        if a == 0x101180E1:
            self.brutos = self.relatorio()["perfis"]
            self.contagens = [self.val(T + o) for o in [0x20EC, 0x20E8, 0x20F4, 0x20F0]]

    def api(self, u, a, sz, ct):
        sp = self.get(SP)
        ob = self.get(CX)
        ret, x, y, z, v, k, m = struct.unpack("<7I", self.r(sp, 28))
        ad = self._import.get(a, a)
        r = pop = 0
        if a in self.fp:
            pop = self.fp[a]
            if ad in self.prepa:
                self.eventos.append(["simulado", hex(ad)])
            if ad == 0x10073FF0:
                r = self.dpi
            elif ad == 0x10072CA0:
                r = 19
            elif ad == 0x101C7194:
                r = int(self.camera_falha == x)
        elif a == 0x10002880:
            r = self.alocar(x + 40)
            pop = 4
        elif a in (0x100028E0, 0x10004260, 0x10001AE0):
            self.put(ob + 16, "2I", 0, 15)
            self.w(ob, bytes(1))
            r = ob
            pop = {0x100028E0: 8, 0x10004260: 4, 0x10001AE0: 0}[a]
        elif a == EX + 0x520 and (x, y) == (0xC6, 0x2F):
            pop = 12
        elif a == EX + 0x540 and (x, y, z, v) in [(0xC6, 0x2B, 0, 0), (0xC1, 151, 0, 0), (0xC1, 86, 0, 0)]:
            pop = 16
        elif a == 0x100302F0:
            if v == 235 and m == 22 and bytes(self.r(y, 2)) == bytes([0, 6]):
                self.w(y + 2, struct.pack(">HH", 0, self.dpi // 25) * 5)
            elif v == 235 and m == 6 and self.r(y + 1, 1)[0] in (2, 4):
                self.w(y + 2, bytes(4))
            elif v == 1 and m == 7:
                self.w(y, bytes(7))
            elif v == 146 and m == 20:
                self.w(y, struct.pack(">HH", 164 * self.dpi // 600, 5204 * self.dpi // 600 - 1) * 5)
            else:
                return super().api(u, a, sz, ct)
        elif a == 0x10030570:
            assert v == 58 and m == self.L, (x, y, z, v, k, m)
            l = np.frombuffer(self.r(y, m), dtype="u1")
            self.io.append(
                [k >> 16, (k >> 8) & 255, k & 255, m, int(l[m // 2]), hashlib.sha256(l).hexdigest()]
            )
            if len(self.io) == self.falha:
                r = 0x1234
        elif a == 0x10119400:
            l = np.frombuffer(self.r(z, self.n), dtype="u1")
            self.tabela.append(
                [
                    x,
                    y,
                    int(l.min()),
                    int(l.max()),
                    int(l[self.n // 2]),
                    int((l == 255).sum()),
                    hashlib.sha256(l).hexdigest(),
                ]
            )
            return
        else:
            return super().api(u, a, sz, ct)
        self.envio(sp, pop, r)

    def construir(self, md, y, tipo):
        if self.modo == "linear_sem_preto" and tipo == "preto":
            y = 245
        vals = super().construir(md, y, tipo)
        if not self.modo.startswith("linear"):
            return vals
        arr = np.frombuffer(vals, dtype="u1").reshape((5, self.L, -1))
        x = arr.astype(np.float64) / 255.0
        lin = np.rint(255 * np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)).astype("u1")
        if self.modo == "linear_zero" and tipo == "preto":
            lin.fill(0)
        lin[:, : self.dpi // 25, :] = 2
        return lin.tobytes()

    def executar(self):
        self.iniciar()
        self.reg(SI, T)
        self.bloco(0x100FE674, 0x100FE67E)
        self.w(CAM + 0x28, u32(self.dpi))
        self.reg(CX, T)
        self.reg(SP, S)
        self.w(S, u32(F) + u32(0) + u32(5))
        self.bloco(0x10115C30, F)
        # Campos do perfil ToW42. Ligam as faixas, com dimensões em polegadas.
        self.w(T + 0x10, u32(T + 0x5000))
        self.w(T + 0x5094, u32(0xFFFFFFFF))
        self.w(T + 0x528, b"\1")
        self.w(T + 0x550, b"\1")
        self.w(T + 0x568, struct.pack("<dd", 200 / 25.4, 90 / 25.4))
        self.w(T + 0x540, struct.pack("<dd", 310 / 25.4, 80 / 25.4))
        self.reg(CX, T)
        self.reg(SP, S)
        self.w(S, u32(F))
        self.reg(CX, TASK)
        self.u.emu_start(0x1009CDF0, F, timeout=450000000)
        assert self.get(IP) == F and self.get(SP) == S + 4
        return dict(
            caso=self.modo,
            ppi=self.dpi,
            falha_injetada=self.falha,
            retorno=hex(self.get(AX)),
            interno=hex(self.val(T + 0x788)),
            referencias=self.refs,
            etapas=self.eventos,
            linhas=getattr(self, "contagens", None),
            capturas=getattr(self, "brutos", {}),
            perfis=self.tabela,
            transferencias=self.io,
            janelas=self.janelas,
            contadores=self.trechos,
        )


def main():
    p = argparse.ArgumentParser(
        description="Tarefa básica emulada, com preparação de hardware simulada. Não acessa o scanner."
    )
    p.add_argument("dll", type=Path)
    p.add_argument("saida", type=Path)
    p.add_argument("--ppi", type=int, default=600, choices=[600, 1200])
    p.add_argument(
        "--modo",
        default="base",
        choices=[
            "base",
            "falha_rgb",
            "erro_leitura",
            "sem_preto",
            "linear",
            "linear_sem_preto",
            "linear_zero",
            "erro_preto",
            "cinza_transitorio",
        ],
    )
    p.add_argument("--falha", type=int, default=0)
    p.add_argument("--pdf", type=Path, default=ROOT / "folhas" / "CAMP_HD_Ultra_Full_Calibration_R07.pdf")
    a = p.parse_args()
    with fitz.open(a.pdf) as doc:
        m = TarefaBasica(a.dll, doc[0], a.ppi, a.modo, a.falha)
        v = m.executar()
        v["pdf"] = a.pdf.name
        v["sha_pdf"] = hashlib.sha256(a.pdf.read_bytes()).hexdigest()
        print(a.ppi, a.modo, a.falha, v["retorno"], v["interno"], len(v["transferencias"]), flush=True)
        a.saida.write_text(json.dumps(v, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
