"""Validação parcial de CalibrateBasic do ScanTrustWorker 5.7.4 build 97539.
Uso a partir do R06: python basico/basico.py DLL KIT_R04B [--con A.con B.con]
O módulo motor da R05 valida a DLL e a mapeia em memória. Não há acesso ao scanner.
"""

from pathlib import Path
import sys, argparse, json, struct, re
import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "r05"))
from motor import Leitor, T, S, F, P, EX, SP, IP, AX, CX, u32, UC_HOOK_CODE, UC_PROT_READ, UC_PROT_WRITE
from bateria import exigir, ler_kit
from unicorn.x86_const import UC_X86_REG_EBP as BP, UC_X86_REG_EDI as DI, UC_X86_REG_ESI as SI
import pymupdf as fitz

CAM = T + 0x6000
IMG = T + 0x378
FRAME = S + 0x1000
TMP = T + 0x8000


class Basico(Leitor):
    def __init__(self, path):
        super().__init__(path)
        self.u.mem_map(0, 4096, UC_PROT_READ | UC_PROT_WRITE)
        # Descritor local CScanner com as funções virtuais originais do worker.
        self.w(T + 0x14, u32(CAM))
        self.w(CAM, u32(0x102B296C))

        self.c1_04 = 0
        self.largura = 50400
        self.total = 5
        for i, a in enumerate([0x101C708C, 0x101C7088, 0x101C70E8]):
            pc = EX + 0x500 + 32 * i
            self.w(a, u32(pc))
            self.u.hook_add(UC_HOOK_CODE, self.api, begin=pc, end=pc)
        for pc in [0x101A7EC9, 0x101A7ED2, 0x100302F0]:
            self.u.hook_add(UC_HOOK_CODE, self.api, begin=pc, end=pc)
        self.reg = self.u.reg_write
        self.get = self.u.reg_read

    def bloco(self, ini, fim):
        self.u.emu_start(ini, fim, count=100000000, timeout=8000000)
        exigir(self.get(IP) == fim, "Execução incompleta: " + hex(self.get(IP)))

    def api(self, u, a, sz, ctx):
        sp = self.get(SP)
        ret, x, y, z, v, k, m = struct.unpack("<7I", self.r(sp, 28))
        pop = 0
        result = 0
        if a == EX + 0x500:
            exigir(x == 0xC1 and z == 0, "Consulta GetInt32 inesperada")
            result = {4: self.c1_04, 0x1C: self.largura}[y]
            pop = 12
        elif a == EX + 0x520:
            exigir(x == 0xC1, "INQUIRY")
            result = {(0x13, 0): self.total, (0x80, 0xFF): 5, (8, 0): 1, (0x7D, 1): 1}[y, z]
            pop = 12
        elif a == EX + 0x540:
            exigir((x, y, z, v) == (0xC1, 0x7C, 0, 0), "Bandeira inesperada")
            pop = 16  # ramo simulado sem ação de transporte
        elif a == 0x101A7EC9:
            exigir(x == 2 + 4 * self.total, "Estrutura inesperada")
            result = TMP
        elif a == 0x101A7ED2:
            exigir(x == TMP, "Liberação inesperada")
        elif a == 0x100302F0:
            # scanReadBuffer. Resposta de posições ausente nos diagnósticos.
            exigir((y, z, v, k, m) == (TMP, 1, 0xEB, 0, 2 + 4 * self.total), "Requisição inesperada")
            exigir(self.r(y, 2) == b"\x00\x06", "Faltou identificador")
            self.w(y + 2, b"".join(struct.pack(">HH", *par) for par in self.intervalos))
            self.leu = True
        else:
            raise RuntimeError(hex(a))
        self.reg(AX, result)
        self.reg(SP, sp + 4 + pop)
        self.reg(IP, ret)

    def iniciar(self):
        self.reg(SP, S)
        self.reg(SI, T + 0x9000)
        self.bloco(0x1009CB46, 0x1009CB7A)
        self.reg(CX, T)
        self.bloco(0x100A5BCF, 0x100A5BDF)
        self.limite = struct.unpack("<d", self.r(T + 0x14F0, 8))[0]
        exigir(self.limite == 50, "Confirme KPlateBlackMaxVal")

    def padrao(self, dpi, ref_branca=False):
        self.c1_04 = 0
        self.w(CAM + 0x28, u32(dpi))
        self.reg(BP, FRAME)
        self.reg(SP, S)
        self.reg(DI, T)
        self.w(T + 0x10, u32(T + 0x5000))
        self.w(T + 0x5094, u32(0xFFFFFFFF))
        self.bloco(0x10113836, 0x101139F1)
        self.w(T + 0x528, b"\1")
        self.w(T + 0x550, b"\1")
        self.c1_04 = 7 if ref_branca else 0
        self.reg(SI, T + 0x9000)
        self.w(T + 0x9008, u32(CAM))
        self.w(T + 0x94D0, u32(T))
        self.bloco(0x100A5D08, 0x100A5D39)
        exigir(self.r(T + 0x14B0, 1) == bytes([ref_branca]), "Escolha da segunda janela")
        self.reg(DI, T)
        self.reg(SP, S)
        self.w(T + 0x568, struct.pack("<dd", 200 / 25.4, 90 / 25.4))
        self.w(T + 0x540, struct.pack("<dd", 310 / 25.4, 80 / 25.4))
        self.bloco(0x10113AC3, 0x10113C6C)
        self.bloco(0x10113DA0, 0x10116300)
        x, y, w, h, modo, res = struct.unpack("<4dII", self.r(self.get(SP) + 4, 40))
        exigir((modo, res) == (3, dpi), "Branco RGB")
        branco = [round(a * 25.4, 4) for a in (x, y, w, h)]
        self.reg(BP, FRAME)
        self.reg(SP, S)
        self.reg(DI, T)
        self.bloco(0x10114333, 0x100F7650)
        x, y, w, h, res, modo = struct.unpack("<4dII", self.r(self.get(SP) + 4, 40))
        exigir((modo, res) == (3, dpi), "Preto RGB")
        preto = [round(a * 25.4, 4) for a in (x, y, w, h)]
        return dict(branco=branco, preto=preto)

    def limites(self):
        for pc in [0x1010DD06, 0x1010CEFC, 0x1010D5EC]:
            self.u.hook_add(
                UC_HOOK_CODE,
                lambda u, a, sz, ctx: None if getattr(self, "acumulando", False) else u.emu_stop(),
                begin=pc,
                end=pc,
            )

        def capturar(u, a, sz, ctx):
            exigir(self.get(AX) & 255, "Média inválida")
            self.rgb.append(struct.unpack("<3d", self.r(FRAME - 0x2D8, 24)))

        self.u.hook_add(UC_HOOK_CODE, capturar, begin=0x1010C87A, end=0x1010C87A)

    def validar(self, im, inicio, n):
        q, l, c = im.shape
        exigir(q == 5 and c in (1, 3) and im.dtype == np.uint8 and 0 <= inicio < inicio + n <= l, "Perfil")
        self.w(P, im.tobytes())
        self.w(IMG + 0x3C, u32(im.size))
        self.w(IMG + 0x40, u32(P) + u32(l * c) * q)
        self.w(IMG + 0x68, u32(l * q) + u32(im.size) + u32(1))
        self.w(IMG + 0x7C, u32(2 if c == 3 else 1))
        self.c1_04 = 0
        self.intervalos = [(inicio, n)] * q
        self.rgb = []
        self.leu = False
        self.reg(SP, S)
        self.reg(BP, FRAME)
        self.reg(DI, T)
        for off, val in [(0x2AC, T), (0x274, 0), (0x298, IMG)]:
            self.w(FRAME - off, u32(val))
        self.bloco(0x1010BE3A, 0x1010BEA3)
        exigir(self.r(FRAME - 0x2BC, 1) == bytes([1]), "Verificação inicial")
        self.u.emu_start(0x1010C786, 0x1010C8F4, count=10000000, timeout=2000000)
        pc = self.get(IP)
        exigir(pc in [0x1010DD06, 0x1010C8F4] and self.leu, "Decisão faixa escura " + hex(pc))
        v = im[:, inicio : inicio + n, :].mean(1)
        if c == 1:
            v = np.repeat(v, 3, axis=1)
        idx = np.where(np.any(v > self.limite, axis=1))[0]
        k = int(idx[0]) if len(idx) else None
        exigir((pc == 0x1010DD06) == (k is not None), "Ramo escuro")
        n_avaliadas = q if k is None else k + 1
        exigir(
            len(self.rgb) == n_avaliadas and np.allclose(self.rgb, v[:n_avaliadas]), "Conferência das médias"
        )
        res = dict(
            escuro_x86=np.array(self.rgb).round(4).tolist(), falha_escuro=None if k is None else "ABCDE"[k]
        )
        if c == 3 and k is None:
            self.reg(SI, IMG)
            self.reg(DI, T)
            self.reg(SP, S)
            self.u.emu_start(0x1010CB94, 0x1010D5EC, count=1000000, timeout=2000000)
            pc = self.get(IP)
            exigir(pc in [0x1010CEFC, 0x1010D5EC], "Decisão branco " + hex(pc))
            valores = [struct.unpack("<I", self.r(FRAME - o, 4))[0] for o in [0x260, 0x284, 0x270]]
            ref = im[0, l // 2 - 50 : l // 2 + 50].mean(0).astype(int)
            exigir(np.array_equal(ref, valores) and (min(ref) < 50) == (pc == 0x1010CEFC), "Limiar branco")
            res.update(branco_x86=valores, falha_branco=pc == 0x1010CEFC)
            if pc == 0x1010D5EC:
                self.w(T + 0x151C, u32(P + 0x800000))
                self.w(P + 0x800000, bytes(4 * im.size))
                self.acumulando = True
                self.bloco(pc, 0x1010D63F)
                self.acumulando = False
                soma = np.frombuffer(self.r(P + 0x800000, 4 * im.size), dtype="<u4")
                exigir(np.array_equal(soma, im.ravel()), "Acumulador RGB")
                res["amostras_acumuladas"] = len(soma)
        return res


def perfis(p):
    b = p.read_bytes()
    for m in re.finditer(rb"\[Oscilloscope\]", b):
        box = b[m.start() :]
        inicio = int(box.splitlines()[1].split(b"=")[1])
        d = dict(x.split(b"=", 1) for x in box[:inicio].splitlines() if b"=" in x)
        exigir(
            int(d[b"CameraCount"]) == 5
            and int(d[b"ScannerFamily"]) == 5
            and int(d[b"ScannerWidth(1/1200)"]) == 50400,
            "Perfil de outro tipo de scanner",
        )
        c = 1 if b"Gray" in d[b"Color"] else 3
        a = np.frombuffer(box, dtype="u1", offset=inicio, count=int(d[b"Width"])).reshape(5, -1, c)
        exigir(
            all(int(d[b"Camera" + cam + b"Pix"]) == a[0].size for cam in [b"A", b"B", b"C", b"D", b"E"]),
            "Segmentação",
        )
        dpi = {5368: 600, 10736: 1200}[a.shape[1]]
        yield a, dpi, d[b"Corrected"] == b"TRUE"


def prova(folha, m, dpi):
    j = m.padrao(dpi)
    alt = m.padrao(dpi, True)["preto"]
    resultado = {}
    for nome, caixa in j.items():
        faixa = folha[nome]
        x, y, w, h = caixa
        borda = (1105 - w) / 2
        margens = [borda - faixa[0], y - faixa[1], faixa[2] - borda - w, faixa[3] - y - h]
        exigir(min(margens) >= 0, "Janela fora da faixa no caso centralizado")
        resultado[nome] = dict(
            janela_xywh_mm=caixa,
            faixa_pdf_xyxy_mm=faixa,
            margens_esq_sup_dir_inf_mm=[round(v, 4) for v in margens],
        )
    resultado["variante_14b0_1_segunda_janela_xywh_mm"] = alt
    return resultado


def controles(m, cor):
    # Modelo sintético. A referência do sensor fica separada do papel.
    base = np.full((5, 10736, 3), cor, dtype="u1")
    base[:, :48] = 2
    r = {}

    def caso(id, im, i=0):
        v = m.validar(im, i, 48)
        v.pop("escuro_x86")
        r[id] = v

    caso("PDF_RGB_ideal", base)
    caso("posicao_deslocada_48px", base, 48)
    for v in [49, 50, 51]:
        im = base.copy()
        im[:, :48] = v
        caso("escuro_" + str(v), im)
        im = base.copy()
        im[0, 5318:5418] = v
        caso("branco_" + str(v), im)
    for i, cam in enumerate("ABCDE"):
        for k, canal in enumerate("RGB"):
            im = base.copy()
            im[i, :48, k] = 51
            caso("escuro_" + cam + canal, im)
            im = base.copy()
            im[i, 5318:5418, k] = 49
            caso("branco_" + cam + canal, im)
    return r


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dll", type=Path)
    p.add_argument("kit", type=Path)
    p.add_argument("--con", nargs="+", type=Path, default=[])
    args = p.parse_args()
    m = Basico(args.dll)
    m.iniciar()
    m.limites()
    with fitz.open(stream=ler_kit(args.kit)[0], filetype="pdf") as pdf:
        retangulos = [x for x in pdf[0].get_drawings() if x.get("fill") and x["rect"].width > 3000]
        retangulos.sort(key=lambda x: x["rect"].y0)
        exigir(len(retangulos) == 2, "Faixas")
        faixas = {
            n: [round(float(v) * 25.4 / 72, 3) for v in f["rect"]]
            for n, f in zip(["branco", "preto"], retangulos)
        }
        cores = {
            n: [round(float(v) * 255) for v in f["fill"]] for n, f in zip(["branco", "preto"], retangulos)
        }
    dados = dict(
        janelas={p: prova(faixas, m, p) for p in (600, 1200)},
        cores_pdf_aproximadas=cores,
        controles=controles(m, cores["branco"]),
        perfis=[],
    )
    for num, path in enumerate(args.con, 1):
        for a, dpi, corr in perfis(path):
            n = dpi // 25
            r = dict(
                arquivo=num,
                ppi_inferido=dpi,
                corrigido=corr,
                canais=a.shape[-1],
                n=n,
                amplitude_inicio=[int(a[:, :n].min()), int(a[:, :n].max())],
            )
            r["principal"] = m.validar(a, 0, n)
            r["subintervalos"] = []
            for i, tam in [(0, n // 2), (n // 4, n // 2), (n, n)]:
                v = m.validar(a, i, tam)
                r["subintervalos"].append(
                    dict(inicio=i, n=tam, falha_escuro=v["falha_escuro"], falha_branco=v.get("falha_branco"))
                )
            dados["perfis"].append(r)
    print(json.dumps(dados, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
