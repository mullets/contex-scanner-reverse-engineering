"""Executa a etapa x86 de calibração de cor com as duas operações Set em memória."""

import argparse, struct, json, math, hashlib, gc
from pathlib import Path
import numpy as np
from cor import (
    Passagem,
    BASE,
    R05,
    OBJ,
    T,
    SI,
    IMPORTS,
    U,
    AX,
    IP,
    SP,
    BP,
    X0,
    UC_HOOK_CODE,
    fitz,
    ler_kit,
    linear,
    rgb,
    corrigido,
    entradas,
    DLL,
    IT8,
)


class Calibrar(Passagem):
    def __init__(self, img, tabela, ppi):
        super().__init__(img, tabela)
        self.gravacoes = []
        self.erros = []
        self.falha = None
        # O objeto de calibração compartilha o método com VerifyColor, com a chave +6F8 ativa.
        self.u.reg_write(SI, T - 0x388)
        self.u.emu_start(0x100CC757, 0x100CC791, timeout=2000000)
        assert self.r(T + 0x6F8, 1) == self.r(T + 0x710, 1) == b"\x01"
        self.w(T + 0x704, U(ppi))
        self.w(OBJ + 0x60, U(T + 0x2800))
        self.w(T + 0x2800, U(0x102B296C))
        self.w(0x101C75F8, U(IMPORTS + 0x900))
        self.w(IMPORTS + 0x900, bytes.fromhex("d9f3c3"))
        self.w(0x101C713C, U(IMPORTS + 0x920))
        self.w(0x101C71FC, U(IMPORTS + 0x930))
        self.funcoes = {
            0x101A99CB: math.cos,
            0x101A99D1: math.exp,
            0x101A99D7: math.sin,
            0x101A99BF: math.sqrt,
        }
        for a in [
            0x10073949,
            0x101A11F8,
            0x101A147A,
            0x10070440,
            IMPORTS + 0x920,
            IMPORTS + 0x930,
            *self.funcoes,
        ]:
            self.u.hook_add(UC_HOOK_CODE, self.motor, begin=a, end=a)
        for a in [
            0x101A0EC0,
            0x101A2240,
            0x101A282B,
            0x101A349D,
            0x101A1E3E,
            0x1014CF32,
            0x1014CF82,
            0x1014CFAD,
        ]:
            self.u.hook_add(UC_HOOK_CODE, self.evento, begin=a, end=a)

    def motor(self, u, a, tam, ctx):
        sp = u.reg_read(SP)
        ret, x, y, z, k = struct.unpack("<5I", self.r(sp, 20))
        pop = 0
        if a == 0x10073949:  # Consulta sintética da família ToW42
            assert (ret, x, y) == (0xC1, 0x80, 0xFF)
            u.reg_write(AX, 5)
            u.reg_write(SP, sp + 12)
            u.reg_write(IP, a + tam)
            return
        if a in self.funcoes:
            x0 = struct.unpack("<d", u.reg_read(X0).to_bytes(16, "little")[:8])[0]
            u.reg_write(X0, int.from_bytes(struct.pack("<d", self.funcoes[a](x0)), "little"))
        elif a == 0x101A11F8:  # Captura dE00 e pula log por campo e criação de vetores estatísticos.
            self.erros.append(struct.unpack("<f", self.r(u.reg_read(BP) - 0x154, 4))[0])
            u.reg_write(SP, sp + 32)
            u.reg_write(IP, 0x101A1458)
            return
        elif a == 0x101A147A:  # Pula ordenação e log do resumo, preservando o epílogo.
            u.reg_write(IP, 0x101A1E3E)
            return
        elif a == 0x10070440:
            self.w(x, U(self.dpi))
            pop = 4
            u.reg_write(AX, 0)
        elif a == IMPORTS + 0x920:
            assert x == len(self.gravacoes) and z == k == 0
            self.gravacoes.append(np.frombuffer(self.r(y, 72), dtype="<f8").reshape(3, 3))
            pop = 16
            u.reg_write(AX, 2 if self.falha == x else 0)
        elif a == IMPORTS + 0x930:
            u.reg_write(AX, 0)
        u.reg_write(SP, sp + 4 + pop)
        u.reg_write(IP, ret)

    def api(self, u, a, sz, f):
        if f == 0x76A8:
            sp = u.reg_read(SP)
            ret, x, y, z, v, k, p, b = struct.unpack("<8I", self.r(sp, 32))
            fmt = self.s(k)
            if b"%8.4f" in fmt:
                msg = b"matriz"
                self.w(z, msg + b"\0")
                u.reg_write(AX, len(msg))
                u.reg_write(SP, sp + 4)
                u.reg_write(IP, ret)
                return
        return super().api(u, a, sz, f)


def main(dll, saida, matrizes):
    img, tab, _ = entradas(dll)
    ms = json.loads(matrizes.read_text())
    livro = fitz.open(
        stream=ler_kit(R05 / "entradas" / "CAMP_HD_Ultra_Full_Calibration_R04B.zip")[0], filetype="pdf"
    )
    dados = dict(dll=DLL, it8=IT8, metodo="0x1014b650", familia_simulada=5, passagens=[], controles=[])
    for ppi in [600, 200, 300, 400, 1200]:
        im = linear(rgb(livro, ppi))
        c = Calibrar(img, tab, ppi)
        r = c.testar(im, ppi, None)
        r["leitura_inicial_ale"] = r.pop("ale")
        r["sinalizador_190"] = r.pop("ok_ale")
        assert r["retorno_eax"] == "0x0" and r["campos"] == 288 and r["carta"] == 1
        assert len(c.erros) == 288 and len(c.gravacoes) == 2
        assert "0x1014cd88" not in c.eventos and "0x1014b827" not in c.eventos
        m = c.gravacoes[1].copy()
        assert np.array_equal(m, c.gravacoes[0]) and np.array_equal(m, np.asarray(ms[str(ppi)]))
        r.update(
            set_0=c.gravacoes[0].tolist(),
            set_1=m.tolist(),
            media_de00=float(np.mean(c.erros)),
            maximo_de00=float(np.max(c.erros)),
            hash_pixels=hashlib.sha256(im).hexdigest(),
        )
        print(ppi, "CalibrationColor", r["retorno_eax"], r["media_de00"], flush=True)
        del c, im
        gc.collect()
        # A segunda passagem lê M diretamente da resposta capturada em Set(1).
        leitura = corrigido(linear(rgb(livro, ppi)), m)
        v = Passagem(img, tab)
        rr = v.testar(leitura, ppi, m)
        rr["hash_pixels"] = hashlib.sha256(leitura).hexdigest()
        assert rr["retorno_eax"] == "0x0" and rr["usados"] == 108
        assert "0x1014cd88" in v.eventos and "0x1014b827" in v.eventos
        print(ppi, "VerifyColor", rr["retorno_eax"], rr["ale"], flush=True)
        dados["passagens"].append(dict(ppi=ppi, calibracao=r, verificacao=rr))
        del v, leitura
        gc.collect()
    im = linear(rgb(livro, 200))
    for falha in [0, 1]:
        c = Calibrar(img, tab, 200)
        c.falha = falha
        r = c.testar(im, 200, None)
        print("Erro de teste", falha, r["retorno_eax"], flush=True)
        assert r["retorno_eax"] == "0x2" and len(c.gravacoes) == falha + 1
        dados["controles"].append(
            dict(
                ppi=200,
                falha_em_set=falha,
                codigo_simulado=2,
                chamadas_set=len(c.gravacoes),
                retorno_eax=r["retorno_eax"],
            )
        )
        del c
        gc.collect()
    saida.write_text(json.dumps(dados, indent=2, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dll", type=Path)
    p.add_argument("saida", type=Path)
    p.add_argument("--matrizes", type=Path, default=BASE.parent / "perfil" / "matrizes.json")
    args = p.parse_args()
    main(args.dll, args.saida, args.matrizes)
