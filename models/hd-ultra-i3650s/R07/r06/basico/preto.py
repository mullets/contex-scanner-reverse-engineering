"""Testa LineIsBlack, Seek e soma do preto RGB sem scanner nem escrita no equipamento."""

from basico import (
    Basico,
    P,
    S,
    T,
    IMG,
    FRAME,
    CAM,
    SP,
    DI,
    BP,
    IP,
    SI,
    AX,
    u32,
    UC_HOOK_CODE,
    exigir,
    ler_kit,
    fitz,
)
import struct, sys, json
import numpy as np


class Preto(Basico):
    def preparar(self):
        self.iniciar()
        self.reg(SI, T)
        self.bloco(0x100FE674, 0x100FE67E)
        self.limites()

        def log(u, a, sz, ctx):
            bp = self.get(BP)
            if a == 0x1010902B:
                self.nivel = self.inteiro(bp - 0x1C4)
                self.reg(SP, self.get(SP) + 4)
                self.reg(IP, 0x101090EB)
            if a == 0x10109368:
                self.somas = [self.inteiro(bp - off) for off in [0x1BC, 0x1C0]]
                self.reg(IP, 0x1010959E)
            if a == 0x101095C2:
                self.reg(IP, 0x10109667)
            if a == 0x1010966D:
                self.resultado = bool(self.get(AX) & 255)

        for pc in (0x1010902B, 0x10109368, 0x101095C2, 0x1010966D):
            self.u.hook_add(UC_HOOK_CODE, log, begin=pc, end=pc)

    def inteiro(self, a):
        return struct.unpack("<I", self.r(a, 4))[0]

    def branco(self, w, dpi):
        n = dpi // 25
        w = w.copy()
        w[:, :n, :] = 2
        res = self.validar(w, 0, n)
        exigir(not res["falha_branco"], "Falha no branco")
        self.l = w.shape[1]
        self.w(T + 0x228, u32(self.l) * 5 + u32(0) * 3)
        self.w(CAM + 0x28, u32(dpi))
        self.w(T + 0x14B0, b"\0")
        self.reg(DI, T)
        self.reg(BP, FRAME)
        self.reg(SP, S)
        self.bloco(0x1010BD5E, 0x1010BE26)
        self.centros = [3 * self.l // 2, 4 * self.l + self.l // 2]
        self.ref = int(w.ravel()[self.centros[0] - 150 : self.centros[0] + 150].sum()) * 2 // 900
        return dict(
            centros_bytes=self.centros, pular_linhas=self.inteiro(FRAME - 0x288), branco_x86=res["branco_x86"]
        )

    def busca(self, b):
        self.w(P, b.tobytes())
        self.reg(BP, FRAME)
        self.reg(SP, S)
        self.reg(DI, T)
        self.w(FRAME - 0x274, u32(1))
        self.w(FRAME - 0x26C, u32(0))
        self.resultado = None
        self.bloco(0x1010C38F, 0x1010C4A8)
        self.reg(SI, 1)
        self.bloco(0x1010C8F4, 0x1010BEAB)
        estado = self.inteiro(FRAME - 0x274)
        exigir(self.nivel == self.ref and self.resultado == (estado != 1), "Seek")
        exigir(self.somas == [int(b.ravel()[i - 150 : i + 150].sum()) for i in self.centros], "Janelas")
        exigir((max(self.somas) < 300 * self.nivel) == self.resultado, "Decisão")
        return dict(
            limite_x86=self.nivel,
            medias_x86=[round(i / 300, 5) for i in self.somas],
            LineIsBlack=self.resultado,
            estado=estado,
        )

    def acumular(self, b):
        # Imagem RGB de três linhas, ramo da segunda aquisição.
        dados = np.stack([b, b, b])
        q = dados.shape[0]
        self.w(P, dados.tobytes())
        self.w(T + 0x1518, u32(P + 0x400000))
        self.w(P + 0x400000, bytes(b.size * 4))
        self.reg(BP, FRAME)
        self.reg(SP, S)
        self.reg(DI, T)
        self.w(FRAME - 0x188, u32(b.size // 3))
        self.w(FRAME - 0x180, u32(q))
        self.w(FRAME - 0x1B0, u32(P))
        self.bloco(0x10114639, 0x101146AC)
        v = np.frombuffer(self.r(P + 0x400000, 4 * b.size), dtype="<u4")
        exigir(self.inteiro(T + 0x20E8) == q and np.array_equal(v, dados.sum(0).ravel()), "Soma")
        return dict(
            linhas=q, somas_conferidas=len(v), media_rgb=(v.reshape(-1, 3).mean(0) / q).round(4).tolist()
        )


def linha(pag, y, dpi):
    # Intervalo útil de 42 pol. sobre 1.105 mm. Reamostragem linear na malha bruta.
    mm = 72 / 25.4
    rec = fitz.Rect(*(x * mm for x in (19.1, y - 0.5, 1085.9, y + 0.5)))
    px = pag.get_pixmap(clip=rec, colorspace=fitz.csRGB, dpi=150, alpha=False)
    a = np.frombuffer(px.samples, dtype="u1").reshape(-1, px.width, 3)[px.height // 2]
    n = 10736 if dpi == 1200 else 5368
    return a[np.linspace(1, len(a) - 2, n * 5).round().astype(int)].reshape(5, n, 3)


def transicao(m, pag, dpi, b):
    # Simula o envio de linhas contíguas incluindo o vão entre as faixas.
    x_mm = [19.1 + 1066.8 * i / b.size for i in m.centros]
    clips = []
    for x in x_mm:
        rec = fitz.Rect(*[v * 72 / 25.4 for v in (x - 3, 270.4, x + 3, 332)])
        px = pag.get_pixmap(clip=rec, colorspace=fitz.csRGB, dpi=dpi, alpha=False)
        a = np.frombuffer(px.samples, dtype="u1").reshape(px.height, px.width, 3)
        clips.append(a[:, px.width // 2 - 50 : px.width // 2 + 50].reshape(px.height, 300))
    # Só entram na decisão as duas janelas. Reaproveita o resultado se todos os bytes coincidem.
    dados = b.copy()
    ultimo = None
    historico = []
    for k in range(px.height):
        amostras = np.concatenate([a[k] for a in clips])
        if ultimo is not None and np.array_equal(amostras, ultimo):
            continue
        ultimo = amostras
        for c, i in zip(clips, m.centros):
            dados.reshape(-1)[i - 150 : i + 150] = c[k]
        r = m.busca(dados)
        y = round(25.4 * (px.y + k + 0.5) / dpi, 5)
        historico.append(dict(y_mm=y, **r))
        if r["LineIsBlack"]:
            break
    return dict(x_estimado_mm=[round(x, 3) for x in x_mm], mudancas=historico)


def main():
    m = Preto(sys.argv[1])
    m.preparar()
    saida = {}
    with fitz.open(stream=ler_kit(sys.argv[2])[0], filetype="pdf") as d:
        for dpi in [600, 1200]:
            w, b = linha(d[0], 245, dpi), linha(d[0], 350, dpi)
            r = m.branco(w, dpi)
            r["preto_PDF"] = m.busca(b)
            r["branco_PDF"] = m.busca(w)
            r["fluxo_hipotetico"] = transicao(m, d[0], dpi, b)
            r["soma_preto"] = m.acumular(b)
            for dv in [-1, 0, 1]:
                r["nivel_" + str(m.ref + dv)] = m.busca(np.full_like(b, m.ref + dv))
            for k, i in enumerate(m.centros):
                sim = b.copy()
                sim.ravel()[i - 150 : i + 150] = m.ref
                r["limite_apenas_" + str(k + 1)] = m.busca(sim)
            for v in [75, 86, 87, 100, 150, 200]:
                m.branco(np.full_like(w, v), dpi)
                r["branco_" + str(v)] = m.busca(b)
            saida[dpi] = r
    print(json.dumps(saida, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
