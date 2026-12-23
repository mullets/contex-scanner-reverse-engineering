"""Execução em memória de ScanBlackWhiteArea em WIDEsystem 5.7.4."""

from pathlib import Path
import sys, struct, json, collections, argparse
import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "r06" / "basico"))
from basico import (
    Basico,
    T,
    S,
    P,
    F,
    IMG,
    CAM,
    EX,
    BP,
    SP,
    IP,
    DI,
    SI,
    CX,
    AX,
    u32,
    UC_HOOK_CODE,
    UC_PROT_READ,
    UC_PROT_WRITE,
    exigir,
    fitz,
    ler_kit,
)
from preto import linha


class Captura(Basico):
    def __init__(self, dll, pag, dpi=600, modo="base", linhas=48):
        super().__init__(dll)
        # Permissões PE da seção .data do worker, incluindo o contador da janela.
        self.u.mem_protect(0x10474000, 0x5000, UC_PROT_READ | UC_PROT_WRITE)
        self.pag = pag
        self.dpi = dpi
        self.modo = modo
        self.linhas = linhas
        self.L = 10736 if dpi == 1200 else 5368
        self.n = 5 * self.L
        self.maxtransf = self.n * 3 * linhas
        self.heap = 0x20000000
        self.intervalos = [(0, dpi // 25)] * 5
        self.trechos = collections.Counter()
        self.janelas = []
        self.transferencias = []
        self.parada = None
        self.chamadas = collections.Counter()
        self._import = {}
        for i, ptr in enumerate(
            [
                0x101C71C4,
                0x101C71E4,
                0x101C7200,
                0x101C71FC,
                0x101C71F8,
                0x101C7334,
                0x101C70DC,
                0x101C70D8,
                0x101C713C,
                0x101C7584,
                0x101C7168,
                0x101C7290,
            ]
        ):
            pc = EX + 0x700 + i * 8
            self._import[pc] = ptr
            self.w(ptr, u32(pc))
            self.vigiar(pc, self.api)
        # Métodos de interface simulados. Valores indicam bytes limpos da pilha.
        self.perifericos = {
            0x10074DE0: 16,
            0x10078180: 24,
            0x10079990: 52,
            0x100753C0: 0,
            0x10077CE0: 4,
            0x10079DC0: 0,
            0x10076160: 8,
            0x10078060: 28,
            0x1007A080: 8,
            0x10077D60: 0,
        }
        for pc in [
            0x100302A0,
            0x101A7E8B,
            0x101A7EBB,
            0x10007610,
            0x10030040,
            0x100F6340,
            0x10002EF0,
            *self.perifericos,
        ]:
            self.vigiar(pc, self.api)
        for pc in [
            0x101137E0,
            0x100F7650,
            0x100F7C20,
            0x100F8AF3,
            0x100F7B3C,
            0x10116300,
            0x1010BC90,
            0x1010C786,
            0x1010D7AD,
            0x1010D91E,
            0x1010D972,
            0x1010DD06,
            0x1010CEFC,
            0x1010E7F7,
            0x1010E833,
            0x10114639,
            0x10114C82,
            0x10114DF9,
            0x10114777,
            0x10114DC1,
            0x1010C8F4,
            0x10114137,
            0x10114A35,
            0x101144C8,
            0x10114C01,
        ]:
            self.vigiar(pc, self.obs)

    def _runtime(self, u, a, sz, ctx):
        if a == EX + 192:
            sp = self.get(SP)
            x, y, z = struct.unpack("<III", self.r(sp + 4, 12))
            exigir(z <= 5000000, "memset")
            self.w(x, bytes([y & 255]) * z)
            self.envio(sp, 0, x)
        else:
            super()._runtime(u, a, sz, ctx)

    def vigiar(self, pc, func):
        self.u.hook_add(UC_HOOK_CODE, func, begin=pc, end=pc)

    def val(self, a):
        return struct.unpack("<I", self.r(a, 4))[0]

    def obs(self, u, a, sz, ctx):
        # Observação sem alterar registradores ou forçar decisões da captura.
        self.trechos[hex(a)] += 1
        if a in [0x10114777, 0x10114DC1] and self.trechos[hex(a)] >= 2:
            self.parada = "Segunda repetição solicitada, emulação interrompida pelo ensaio"
            u.emu_stop()
            return
        if a == 0x100F7650:
            x0, y0, w, h, dpi, md = struct.unpack("<4dII", self.r(self.get(SP) + 4, 40))
            self.modoatual = md
            self.tempo_atual = 0
            self.janelas.append(dict(modo=md, ppi=dpi, xywh_mm=[round(q * 25.4, 4) for q in (x0, y0, w, h)]))
        if a == 0x10116300:
            x, y, w, h, md, dpi = struct.unpack("<4dII", self.r(self.get(SP) + 4, 40))
            self.modoatual = md
            self.tempo_atual = 0
            self.janelas.append(dict(modo=md, ppi=dpi, xywh_mm=[round(v * 25.4, 4) for v in (x, y, w, h)]))
        if a in [0x1010E833, 0x100F7B3C]:
            self.janelas[-1]["recebidas"] = self.tempo_atual
        if a in [0x10114137, 0x10114A35, 0x101144C8, 0x10114C01]:
            self.janelas[-1]["retorno_parcial"] = hex(self.get(AX))

    def alocar(self, x):
        exigir(x < 560000000, "Alocação inesperada")
        n = (x + 4095) // 4096 * 4096 or 4096
        ptr = self.heap
        self.heap += n
        exigir(self.heap < 0xE0000000, "Memória esgotada")
        self.u.mem_map(ptr, n, UC_PROT_READ | UC_PROT_WRITE)
        return ptr

    def envio(self, sp, pop, res):
        self.reg(AX, res & 0xFFFFFFFF)
        self.reg(SP, sp + 4 + pop)
        self.reg(IP, self.val(sp))

    def construir(self, md, y, tipo):
        l = linha(self.pag, y, self.dpi)
        if tipo == "preto" and self.modo == "sem_preto":
            l = linha(self.pag, 245, self.dpi)
        if tipo == "branco" and self.modo == "sem_branco":
            l[:] = 30
        if md == 2:
            l = l.mean(2).round().astype("u1")[:, :, None]
        escuro = 2
        if self.modo == "falha_rgb" and md == 3:
            escuro = 51
        if md == 2 and (
            self.modo == "falha_cinza" or (self.modo == "cinza_transitorio" and len(self.janelas) <= 4)
        ):
            escuro = 58
        l[:, : self.dpi // 25, :] = escuro
        return l.tobytes()

    def ler(self, x, y, z, v, k, m):
        if v == 0xF0:
            self.w(m, u32(0))
            return 0
        if v == 0x80:
            exigir(z == 21, "Status")
            self.w(y, bytes(21))
            self.w(m, u32(21))
            return 0
        # O comando FF,2 pede comprimentos de cada segmento em bytes.
        if v == 0xFF:
            exigir(z == 10 and k == 2, "Câmeras")
            self.w(y, struct.pack(">H", self.L * (3 if self.modoatual == 3 else 1)) * 5)
            self.w(m, u32(10))
            return 0
        exigir(v == 0 and k == 0, "Comando de leitura")
        md = self.modoatual
        j = self.janelas[-1]
        if self.tempo_atual == 0:
            _, y0, _, h = j["xywh_mm"]
            self.linha = self.construir(md, y0 + h / 2, "branco" if h > 30 else "preto")
        preto = j["xywh_mm"][-1] < 30
        restante = self.dpi * (1 if preto else 2) - self.tempo_atual
        # A simulação termina o branco na leitura seguinte e o preto junto com os dados.
        if restante <= 0:
            self.w(m, u32(0))
            return 0x3B09
        if (self.modo == "erro_leitura" or (self.modo == "erro_preto" and preto)) and self.tempo_atual > 0:
            self.w(m, u32(0))
            return 0x1234
        n = min(restante, z // len(self.linha))
        exigir(n > 0, "Tamanho insuficiente")
        size = n * len(self.linha)
        self.w(y, self.linha * n)
        self.w(m, u32(size))
        self.tempo_atual += n
        self.transferencias.append(size)
        j["blocos"] = j.get("blocos", 0) + 1
        j["bytes"] = j.get("bytes", 0) + size
        return 0x3B09 if (preto or self.modo == "fim_com_dados") and n == restante else 0

    def api(self, u, a, sz, ctx):
        sp = self.get(SP)
        ret, x, y, z, v, k, m = struct.unpack("<7I", self.r(sp, 28))
        a = self._import.get(a, a)
        self.chamadas[hex(a)] += 1
        r = pop = 0
        if a == 0x100302A0:
            r = self.ler(x, y, z, v, k, m)
        elif a == EX + 0x500:
            r = {
                (0xC1, 0x18): self.maxtransf,
                (0xC1, 4): 0,
                (0xC1, 0x1C): 50400,
                (0xC6, 0x54): 0,
                (0xC0, 0x3C): 9,
            }[x, y]
            pop = 12
        elif a == EX + 0x520 and (x, y) == (0xC1, 8):
            r = 2 if self.modo == "somente_rgb" else 1
            pop = 12
        elif a == 0x101C70DC:
            r = z
            pop = 12
        elif a == 0x101C70D8:
            exigir(x == 0xC6 and y in [15, 17, 19, 21], "Consulta C6")
            r = self.L
            pop = 12
        elif a == 0x101C713C:
            pop = 16
        elif a in [0x101A7EC9, 0x101A7E8B] and not (x == 22 and a == 0x101A7EC9):
            r = self.alocar(x)
        elif a in [0x101A7EBB, 0x101A7ED2]:
            pass
        elif a in [0x101C71C4, 0x101C71E4, 0x101C7200, 0x101C71F8, 0x101C71FC, 0x10030040]:
            pass
        elif a == 0x101C7334:
            pop = 4
        elif a == 0x101C7584:
            exigir(z <= 65536, "Cópia")
            self.w(x, bytes(self.r(y, z)))
            r = x
        elif a == 0x10007610:
            self.w(x, b"\0")
        elif a in self.perifericos:
            pop = self.perifericos[a]
            if a == 0x10079990:
                self.janelas[-1]["set_window"] = list(struct.unpack("<6I", self.r(sp + 4, 24)))
        elif a == 0x101C7168:
            self.camera_falha = x
        elif a == 0x101C7290:
            r = self.chamadas[hex(a)] * 3
        elif a == 0x100F6340:
            pass
        elif a == 0x10002EF0:
            self.w(x, b"\0")
        else:
            return super().api(u, a, sz, ctx)
        self.envio(sp, pop, r)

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
        self.u.emu_start(0x101137E0, F, timeout=360000000)
        exigir(self.get(IP) == F or self.parada, "Incompleto " + hex(self.get(IP)))
        if self.parada is None:
            exigir(self.trechos["0x10114df9"] > 0 and self.get(SP) == S + 4, "Retorno incompleto")
        return self.relatorio()

    def relatorio(self):
        resultado = dict(
            caso=self.modo,
            ppi=self.dpi,
            limite_transferencia=self.maxtransf,
            retorno=hex(self.get(AX)) if self.parada is None else None,
            parada=self.parada,
            codigo=hex(self.val(T + 0x788)),
            falha_referencia=self.r(T + 0x14A7, 1)[0],
            janelas=self.janelas,
            execucoes=self.trechos,
            perfis={},
        )
        for nome, o, k, c in [
            ("branco_RGB", 0x151C, 0x20EC, 3),
            ("preto_RGB", 0x1518, 0x20E8, 3),
            ("branco_cinza", 0x1524, 0x20F4, 1),
            ("preto_cinza", 0x1520, 0x20F0, 1),
        ]:
            ptr = self.val(T + o)
            h = self.val(T + k)
            info = dict(linhas=h)
            if ptr and h:
                a = np.frombuffer(self.r(ptr, self.n * c * 4), dtype="<u4").reshape(5, self.L, c)
                info.update(
                    centro=(a[:, self.L // 2] / h).round(5).tolist(), soma_por_canal=a.sum((0, 1)).tolist()
                )
            resultado["perfis"][nome] = info
        return resultado

    def salvar_somas(self, destino):
        n = self.val(T + 0x210C)
        d = {
            hex(o): np.frombuffer(self.r(self.val(T + o), n * 4 * (3 if o < 0x1520 else 1)), dtype="<i4")
            for o in [0x1518, 0x151C, 0x1520, 0x1524]
        }
        d.update({hex(o): self.val(T + o) for o in [0x20E8, 0x20EC, 0x20F0, 0x20F4, 0x210C, 0x2110, 0x20E4]})
        d["cameras"] = np.frombuffer(self.r(T + 0x228, 32), dtype="<i4")
        np.savez_compressed(destino, **d)


CASOS = [
    "base",
    "sem_preto",
    "somente_rgb",
    "falha_rgb",
    "falha_cinza",
    "cinza_transitorio",
    "erro_leitura",
    "erro_preto",
    "sem_branco",
    "fim_com_dados",
]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dll", type=Path)
    p.add_argument("kit", type=Path)
    p.add_argument("--caso", choices=CASOS, default="base")
    p.add_argument("--ppi", type=int, choices=[600, 1200], default=600)
    p.add_argument("--somas", type=Path)
    args = p.parse_args()
    with fitz.open(stream=ler_kit(args.kit)[0], filetype="pdf") as pdf:
        m = Captura(args.dll, pdf[0], args.ppi, args.caso)
        resultado = m.executar()
        if args.somas and resultado["retorno"] == "0x0" and not resultado["parada"]:
            m.salvar_somas(args.somas)
    print(json.dumps(resultado, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
