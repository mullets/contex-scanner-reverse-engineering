"""Verificação x86 de cor a partir das leituras R05, sem hardware ou software Windows em execução."""

import argparse, csv, hashlib, io, json, math, struct, sys, os
from pathlib import Path
import numpy as np
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import (
    UC_X86_REG_EBP as BP,
    UC_X86_REG_EDI as DI,
    UC_X86_REG_ESI as SI,
    UC_X86_REG_XMM0 as X0,
    UC_X86_REG_XMM1 as X1,
)

BASE = Path(__file__).resolve().parent
R05 = Path(os.environ.get("CAMP_R05", BASE.parent / "r05")).resolve()
sys.path.insert(0, str(R05))
from it8_ref.verificar import (
    Teste,
    DLL,
    IT8,
    U,
    STACK,
    EXIT,
    IMPORTS,
    T,
    IP,
    SP,
    AX,
    CX,
    verificar,
    pefile,
    PRIMARIO,
)

CSV_SHA = "c08de98a049ae98226df23aefa512842cacbe9b68e1139daf7aa4b2e28f9c243"
OBJ = T + 0x2F8
FRAME = STACK
GRID = FRAME - 0x32D8


class Cor(Teste):
    def __init__(self, img, tabela):
        super().__init__(img, {} if tabela is None else {PRIMARIO: tabela})
        self.medidos = {}
        self.eventos = []
        self.calculos = 0
        for i, imp in enumerate([0x760C, 0x76A8, 0x76E0, 0x75A4, 0x7170]):
            loc = IMPORTS + 0x300 + 16 * i
            self.w(0x101C0000 + imp, U(loc))
            self.u.hook_add(UC_HOOK_CODE, self.api, user_data=imp, begin=loc, end=loc)
        for loc in (
            0x101A4EB0,
            0x101A4300,
            0x101A3EE0,
            0x1014CD88,
            0x1014CEFC,
            0x1014CD96,
            0x1014CD32,
            0x1014D2C8,
        ):
            self.u.hook_add(UC_HOOK_CODE, self.evento, begin=loc, end=loc)
        self.w(STACK, U(EXIT))
        self.u.reg_write(SP, STACK)
        self.u.reg_write(CX, OBJ)
        self.u.emu_start(0x1019FAF0, EXIT, timeout=2000000)
        if self.u.reg_read(IP) != EXIT:
            raise RuntimeError("Construtor")
        self.w(T + 0x192, PRIMARIO[: -len(b"R220702.it8")] + b"\0")
        self.w(T + 0x5D4, b"R220702.it8\0")
        # Executa as duas atribuições feitas por CTaskVerifyColor após a construção.
        self.u.reg_write(SI, T - 0x388)
        self.u.emu_start(0x100E75C7, 0x100E75D5, timeout=2000000)
        self.w(FRAME - 0x32EC, U(T))

    def evento(self, u, addr, size, ctx):
        self.eventos.append(hex(addr))
        if addr == 0x1014D2C8:
            u.emu_stop()

    def api(self, u, addr, size, f):
        sp = u.reg_read(SP)
        ret, x, y, z, v, k, a, b = struct.unpack("<8I", self.r(sp, 32))
        out = 0
        if f == 0x760C:

            def dbl(reg):
                return struct.unpack("<d", u.reg_read(reg).to_bytes(16, "little")[:8])[0]

            valor = math.pow(dbl(X0), dbl(X1))
            u.reg_write(X0, int.from_bytes(struct.pack("<d", valor), "little"))
            self.calculos += 1
        elif f == 0x76A8:
            fmt = self.s(k)
            if fmt in (b"%c%d", b"GS%d"):
                msg = fmt % tuple(self.val(b + 4 * i) for i in range(fmt.count(b"%")))
            elif fmt.startswith(b"%s\t"):
                msg = fmt % ((self.s(self.val(b)),) + struct.unpack("<12d", self.r(b + 4, 96)))
            elif fmt == b"%-4s%6.2f":
                nome = self.s(self.val(b))
                erro = struct.unpack("<d", self.r(b + 4, 8))[0]
                self.medidos[nome.decode()] = erro
                msg = fmt % (nome, erro)
            elif fmt.startswith(b"m_dALE"):
                msg = fmt % struct.unpack("<d", self.r(b, 8))[0]
            elif b"%" not in fmt:
                msg = fmt
            else:
                raise ValueError(fmt)
            self.w(z, msg + b"\0")
            out = len(msg)
        elif f == 0x76E0:
            aa, bb = self.s(x)[:z], self.s(y)[:z]
            out = int(aa > bb) - int(aa < bb)
        elif f == 0x75A4:
            out = int(self.s(x))
        elif f == 0x7170:
            pass
        else:
            return super().api(u, addr, size, f)
        u.reg_write(AX, out & 0xFFFFFFFF)
        u.reg_write(SP, sp + 4)
        u.reg_write(IP, ret)

    def modo_verificar(self, start=0x1014CBCE):
        self.u.reg_write(BP, FRAME)
        self.u.reg_write(SP, FRAME - 0x3320)
        self.u.reg_write(SI, T)
        self.u.reg_write(DI, T)
        self.u.emu_start(start, 0x1014CF32, timeout=6000000)
        if self.u.reg_read(IP) not in (0x1014CF32, 0x1014D2C8):
            raise RuntimeError("Sem retorno no tempo limite")
        return int(self.r(T + 0x190, 1)[0]), hex(self.val(T + 0x18C))

    def calcular(self, rgb):
        grid = np.zeros((16, 24, 3), "<f8")
        grid[1:13, 1:23] = np.asarray(rgb[:264]).reshape(12, 22, 3)
        grid[14] = rgb[264:]
        self.w(GRID + 8, grid.tobytes())
        ok, rc = self.modo_verificar()
        n = self.val(OBJ + 0x1B8)
        ale = struct.unpack("<d", self.r(OBJ + 0x50, 8))[0]
        self.campos = []
        for i in range(n):
            p = self.val(OBJ + 0x1B0) + 56 * i
            q = self.val(OBJ + 0x1B4) + 56 * i
            nome = self.s(p + 44).decode()
            tripla = lambda j: struct.unpack("<3f", self.r(j, 12))
            rgbref = tripla(q)
            labref = tripla(q + 24)
            lab = tripla(p + 24)
            self.campos.append(
                [nome, rgbref, labref, tripla(p), lab, math.dist(lab, labref), self.medidos.get(nome)]
            )
        return dict(
            campos=n,
            usados=len(self.medidos),
            ale=ale,
            ok=ok,
            rc=rc,
            eventos=self.eventos,
            abertos=self.abertos,
            pow=self.calculos,
        )


def entradas(worker):
    img = pefile.PE(data=verificar(worker, DLL), fast_load=True).get_memory_mapped_image()
    it8 = verificar(R05 / "entradas" / "R220702.it8", IT8)
    csvdata = verificar(R05 / "resultados" / "centros.csv", CSV_SHA)
    casos = {}
    for row in csv.DictReader(io.StringIO(csvdata.decode())):
        key = (row["fonte"], int(row["ppi"]), row["rotina"])
        casos.setdefault(key, []).append([float(row[k]) for k in "RGB"])
    return img, it8, {k: np.array(v) for k, v in casos.items()}


from unicorn import UC_PROT_READ, UC_PROT_WRITE
from carta import rgb
from bateria import ler_kit
from testar_carta import linear
import pymupdf as fitz


class Passagem(Cor):
    """Mesma máquina virtual para a leitura de imagem, Calculate_dE e os dois testes de cor."""

    def __init__(self, img, tabela):
        self.estendido = False
        super().__init__(img, tabela)
        self.estendido = True
        u = self.u
        self.heap = 0x12000000
        u.mem_map(0x12000000, 0x14000000, UC_PROT_READ | UC_PROT_WRITE)
        u.mem_map(0x30000000, 0x11000000, UC_PROT_READ | UC_PROT_WRITE)
        for i, (imp, code) in enumerate(
            [
                (0x7624, "dd442404c3"),
                (0x7618, "d9442404c3"),
                (0x7610, "f20f51c0c3"),
                (0x7048, None),
                (0x7138, None),
            ]
        ):
            loc = IMPORTS + 0x500 + 16 * i
            self.w(0x101C0000 + imp, U(loc))
            if code:
                self.w(loc, bytes.fromhex(code))
            if i != 2:
                u.hook_add(UC_HOOK_CODE, self.api, user_data=imp, begin=loc, end=loc)
        # A interface simulada informa que há colorimetria e não habilita a repetição C1/7C.
        self.w(T + 0x1800, U(T + 0x1900))
        self.w(T + 0x191C, U(IMPORTS + 0x630))
        self.w(0x101C72A4, U(IMPORTS + 0x610))
        self.w(0x101C70E8, U(IMPORTS + 0x620))
        for loc in (
            0x1014B900,
            0x1014BF30,
            0x1012C510,
            0x1012C800,
            0x10002EF0,
            0x10074900,
            0x10076160,
            IMPORTS + 0x610,
            IMPORTS + 0x620,
            IMPORTS + 0x630,
        ):
            u.hook_add(UC_HOOK_CODE, self.aux, begin=loc, end=loc)
        for loc in (0x1014C55D, 0x1014B827, 0x1014B89B, 0x1014B8D0, 0x1014B8E3):
            u.hook_add(UC_HOOK_CODE, self.evento, begin=loc, end=loc)

    def evento(self, u, addr, size, ctx):
        self.eventos.append(hex(addr))
        if addr in (0x1014B89B, 0x1014B8D0, 0x1014B8E3) and self.bifurcacao is None:
            self.bifurcacao = addr
        if addr == 0x1014C55D:
            self.leitura = u.reg_read(AX) & 255

    def aux(self, u, addr, size, ctx):
        sp = u.reg_read(SP)
        ret, x, y = struct.unpack("<3I", self.r(sp, 12))
        pop = 0
        if (
            addr == 0x1014B900
        ):  # Aquisição óptica substituída pelos pixels de uma segunda leitura modelada.
            ny, nx, _ = self.im.shape
            if not (0 < self.im.nbytes <= 0x11000000 and self.im.dtype == np.uint8):
                raise ValueError("Raster")
            self.w(0x30000000, self.im.tobytes())
            for off, val in [
                (0x38, self.im.nbytes),
                (0x3C, self.im.nbytes),
                (0x40, 0x30000000),
                (0x68, nx),
                (0x6C, nx * 3),
                (0x70, ny),
                (0x78, self.dpi),
                (0x7C, 2),
            ]:
                self.w(T + off, U(val))
            u.reg_write(AX, 0)
        elif addr == 0x1014BF30:  # nome de saída do log
            self.w(x, bytes(20) + U(15))
            u.reg_write(AX, x)
            pop = 8
        elif addr == 0x1012C510:
            pop = 4  # log sRGB
        elif addr == 0x1012C800:
            pop = 8  # log Raw
        elif addr == 0x10002EF0:  # formatação da pasta de log
            fmt, a, b = struct.unpack("<3I", self.r(sp + 12, 12))
            if self.s(fmt) == b"%s%s":
                txt = self.s(a) + self.s(b)
            else:
                assert self.s(fmt) == rb"%s\Contex\TouchImage\it8\%s%s"
                txt = self.s(fmt) % (self.s(a), self.s(b), self.s(self.val(sp + 24)))
            assert len(txt) < y
            self.w(x, txt + b"\0")
            u.reg_write(AX, len(txt))
        elif addr == IMPORTS + 0x610:  # CreateDirectoryA simulada
            pop = 8
            u.reg_write(AX, 1)
        elif addr == IMPORTS + 0x620:  # GetFlag
            assert struct.unpack("<4I", self.r(sp + 4, 16)) == (0xC1, 0x7C, 0, 0)
            pop = 16
            u.reg_write(AX, 0)
        elif addr == IMPORTS + 0x630:
            u.reg_write(AX, 1)
        elif addr == 0x10074900:
            u.reg_write(AX, 0)
        elif addr == 0x10076160:
            pop = 8
            u.reg_write(AX, 0)
        u.reg_write(SP, sp + 4 + pop)
        u.reg_write(IP, ret)

    def api(self, u, addr, size, f):
        sp = u.reg_read(SP)
        ret, x, y, z = struct.unpack("<4I", self.r(sp, 16))
        pop = out = 0
        if f in (0x7624, 0x7618):
            fmt = "<d" if f == 0x7624 else "<f"
            val = struct.unpack(fmt, self.r(sp + 4, struct.calcsize(fmt)))[0]
            self.w(sp + 4, struct.pack(fmt, math.copysign(math.floor(abs(val) + 0.5), val)))
            return
        if f == 0x7048:
            pop = 12  # SetUnity simulada, nenhuma comunicação com a máquina
        elif f == 0x7138:
            if x != 1:
                raise ValueError("Tipo de matriz")
            self.w(y, self.matriz.astype("<f8").tobytes())
            pop = 8
        elif f == 0x75E0 and self.estendido:
            out = self.heap
            self.heap += (x + 15) & ~15
            if self.heap > 0x26000000:
                raise MemoryError()
        elif f in (0x7584, 0x755C, 0x7560) and z > 65536:
            if z > 0x11000000:
                raise ValueError("Tamanho")
            self.w(x, bytes([y & 255]) * z if f == 0x7560 else bytes(self.r(y, z)))
            out = x
        else:
            return super().api(u, addr, size, f)
        u.reg_write(AX, out)
        u.reg_write(SP, sp + 4 + pop)
        u.reg_write(IP, ret)

    def testar(self, im, dpi, matriz):
        self.im = im
        self.dpi = dpi
        self.matriz = matriz
        self.leitura = None
        self.bifurcacao = None
        self.w(T + 0x700, U(T + 0x1800))
        self.w(T + 0x2000, b"logs\\" + b"\0")
        self.w(T + 0x2200, b"R220702.it8\0")
        self.w(T + 0x5D4, bytes(64))
        self.w(STACK, struct.pack("<3I", EXIT, T + 0x2000, T + 0x2200))
        self.u.reg_write(SP, STACK)
        self.u.reg_write(CX, T)
        self.u.emu_start(0x1014B650, EXIT, timeout=25000000)
        stop = self.bifurcacao
        if self.u.reg_read(IP) != EXIT or stop not in (0x1014B89B, 0x1014B8D0, 0x1014B8E3):
            raise RuntimeError("Interrupção antes da decisão")
        assert self.u.reg_read(AX) == self.val(T + 0x18C)
        n = self.val(OBJ + 0x1B8)
        ale = struct.unpack("<d", self.r(OBJ + 0x50, 8))[0]
        return dict(
            carta=self.leitura,
            campos=n,
            usados=len(self.medidos),
            ale=ale if n else None,
            ok_ale=int(self.r(T + 0x190, 1)[0]),
            rc=hex(self.val(T + 0x18C)),
            estado=hex(stop),
            eventos=self.eventos,
            retorno_eax=hex(self.u.reg_read(AX)),
            arquivos=self.abertos,
        )


def aplicar(a, m):
    return np.clip(np.rint(np.asarray(a, dtype=np.float64) @ m.T), 0, 255).astype("u1")


def corrigido(a, m):
    out = np.empty_like(a)
    for i in range(0, a.shape[0], 64):
        out[i : i + 64] = aplicar(a[i : i + 64], m)
    return out


def main(worker, saida, matrizes):
    import gc

    img, tab, cenarios = entradas(worker)
    ms = {int(k): np.asarray(v, dtype="<f8") for k, v in json.loads(matrizes.read_text()).items()}
    assert set(ms) >= {200, 300, 400, 600, 1200} and all(m.shape == (3, 3) for m in ms.values())
    saida.mkdir(exist_ok=True, parents=True)
    livro = fitz.open(
        stream=ler_kit(R05 / "entradas" / "CAMP_HD_Ultra_Full_Calibration_R04B.zip")[0], filetype="pdf"
    )
    perfil = json.loads((R05 / "perfil" / "resultado_perfil.json").read_text())
    assert perfil["sha256"]["ScanTrustWorker.dll"] == DLL and "ToW42/FullCalib.ini" in perfil["sha256"]
    detalhes = []
    resultados = dict(
        dll=DLL,
        tabela=IT8,
        centros=CSV_SHA,
        fullcalib=perfil["sha256"]["ToW42/FullCalib.ini"],
        matrizes=hashlib.sha256(matrizes.read_bytes()).hexdigest(),
        limite=struct.unpack_from("<d", img, 0x2CC3D8)[0],
        ensaios_campos=[],
        comparador=[],
        ensaios_raster=[],
    )
    nomes = [r + str(i) for r in "ABCDEFGHIJKL" for i in range(1, 23)] + [
        "GS" + str(j) for j in range(24)
    ]
    usados = [r + str(i) for r in "ABCDEFGHIJKL" for i in [1, 2, 3, 5, 6, 7, 9, 10, 11]]

    def pontos(nome, x, detalhar=False):
        c = Cor(img, tab)
        r = c.calcular(x)
        assert [z[0] for z in c.campos] == nomes
        assert list(c.medidos) == usados and len(c.campos) == 288
        assert abs(np.mean(list(c.medidos.values())) - r["ale"]) < 1e-9
        assert all(z[-1] is None or abs(z[-1] - z[-2]) < 0.0001 for z in c.campos)
        assert (r["ok"] == 1) == (r["ale"] <= resultados["limite"])
        r["media_288_conferencia"] = float(np.mean([z[-2] for z in c.campos]))
        r["max_288_conferencia"] = float(max(z[-2] for z in c.campos))
        resultados["ensaios_campos"].append(dict(caso=nome, **r))
        if detalhar:
            for tag, ref, labref, scan, lab, de, valor in c.campos:
                detalhes.append(
                    [nome, tag, int(valor is not None), *ref, *labref, *scan, *lab, de, valor]
                )
        print(nome, r["ale"], r["ok"], r["rc"], flush=True)
        return np.array([z[1] for z in c.campos])

    ideal = None
    for (fonte, ppi, rotina), vals in cenarios.items():
        aletra = "A" if rotina == "0x101296b0" else "B"
        ref = pontos(
            f"{fonte}_{ppi}_{aletra}", vals, ppi == 1200 and (aletra == "A" or fonte == "R04_RGB")
        )
        if ideal is None:
            ideal = ref
    linear1200 = cenarios["R04_linear", 1200, "0x101296b0"]
    alvo = aplicar(linear1200, ms[1200])
    pontos("referencia_linear_recortada", np.clip(ideal, 0, 255))
    pontos("referencia_8bits", np.rint(np.clip(ideal, 0, 255)))
    pontos("matriz_1200_antes_de_arredondar", np.clip(linear1200 @ ms[1200].T, 0, 255))
    pontos("matriz_1200_8bits", alvo, True)
    pontos("tudo_preto", np.zeros_like(alvo))
    pontos("tudo_branco", np.full_like(alvo, 255))
    pontos("troca_R_B", alvo[:, ::-1])
    pontos("sem_croma", np.tile(np.rint(alvo @ [0.2126, 0.7152, 0.0722])[:, None], (1, 3)))
    for grupo in ("incluidos", "fora_da_media", "somente_cinzas"):
        cpy = alvo.copy()
        for i, tag in enumerate(nomes):
            if {
                "incluidos": tag in usados,
                "fora_da_media": tag not in usados,
                "somente_cinzas": tag.startswith("GS"),
            }[grupo]:
                cpy[i] = 255
        pontos(grupo + "_em_branco", cpy)
    for media in [19.999, 20.0, 20.001]:
        c = Cor(img, tab)
        c.w(T + 0x348, struct.pack("<d", media))
        ok, rc = c.modo_verificar(0x1014CD56)
        resultados["comparador"].append(dict(ale_fornecido=media, ok=ok, rc=rc))
    assert [r["ok"] for r in resultados["comparador"]] == [1, 1, 0]

    def raster(nome, pix, ppi, m, referencia=tab):
        a = Passagem(img, referencia)
        r = a.testar(pix, ppi, m)
        if r["usados"]:
            assert list(a.medidos) == usados
            assert abs(np.mean(list(a.medidos.values())) - r["ale"]) < 1e-9
        r.update(
            tamanho_px=[pix.shape[1], pix.shape[0]],
            hash_pixels=hashlib.sha256(pix).hexdigest(),
            matriz_consultada=bool("0x1014b827" in r["eventos"]),
            resultado_conjunto=r["estado"] == "0x1014b89b",
        )
        resultados["ensaios_raster"].append(dict(caso=nome, ppi=ppi, **r))
        print(nome, ppi, r["ale"], r["ok_ale"], r["rc"], r["estado"], flush=True)
        del a
        gc.collect()
        return r

    for ppi in [200, 300, 400, 600, 1200]:
        pix = corrigido(linear(rgb(livro, ppi)), ms[ppi])
        r = raster("segunda_passagem_modelada", pix, ppi, ms[ppi])
        assert r["resultado_conjunto"] and r["campos"] == 288 and r["usados"] == 108
        del pix
        gc.collect()
    m = ms[200]
    prev = rgb(livro, 200)
    pix = corrigido(linear(prev), m)
    raster("sem_correcao", linear(prev), 200, m)
    raster("previa_RGB", prev, 200, m)
    raster("troca_R_B", np.ascontiguousarray(pix[:, :, ::-1]), 200, m)
    raster("tudo_branco", np.full_like(pix, 255), 200, m)
    raster("sem_tabela", pix, 200, m, None)
    for Delta in [0, 0.001, 0.0011]:
        teste = np.eye(3)
        teste[0, 1] += Delta
        raster("teste_matriz_" + str(Delta), pix, 200, teste)
    assert [r["rc"] for r in resultados["ensaios_raster"][-8:]] == [
        "0x0",
        "0x8037020b",
        "0x80370212",
        "0x8037020b",
        "0x8037020a",
        "0x84370408",
        "0x84370408",
        "0x0",
    ]
    with (saida / "campos.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "caso",
                "id",
                "usado",
                "ref_R",
                "ref_G",
                "ref_B",
                "ref_Lab_L",
                "ref_Lab_a",
                "ref_Lab_b",
                "lido_R",
                "lido_G",
                "lido_B",
                "lido_Lab_L",
                "lido_Lab_a",
                "lido_Lab_b",
                "DE76_conferencia",
                "DE76_motor",
            ]
        )
        w.writerows(detalhes)
    (saida / "decisoes.json").write_text(
        json.dumps(resultados, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dll", type=Path)
    p.add_argument("saida", type=Path)
    p.add_argument("--matrizes", type=Path, default=BASE.parent / "perfil" / "matrizes.json")
    opt = p.parse_args()
    main(opt.dll, opt.saida, opt.matrizes)
