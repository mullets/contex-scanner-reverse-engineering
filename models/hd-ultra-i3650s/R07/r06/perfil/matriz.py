"""Calcula M na rotina de WIDEsystem emulada e confere o ajuste por mínimos quadrados."""

import argparse, struct, sys, math, csv, json, io
from pathlib import Path
import numpy as np
import pefile
from unicorn.x86_const import (
    UC_X86_REG_EBP as BP,
    UC_X86_REG_XMM0 as X0,
    UC_X86_REG_XMM1 as X1,
)
from unicorn import UC_HOOK_CODE

parser = argparse.ArgumentParser(
    description=(
        __doc__
        if __name__ == "__main__"
        else "Emula EmptyScan de ToW42 com respostas artificiais."
    )
)
parser.add_argument("dll", type=Path, help="ScanTrustWorker.dll x86 5.7.4")
parser.add_argument(
    "--r05", type=Path, default=Path(__file__).resolve().parents[1] / "r05"
)
parser.add_argument("--saida", type=Path, default=Path(__file__).resolve().parent)
args = parser.parse_args()
sys.path.insert(0, str(args.r05.resolve()))
from it8_ref.verificar import (
    Teste,
    IMPORTS,
    DLL,
    IT8,
    PRIMARIO,
    U,
    T,
    STACK,
    EXIT,
    AX,
    CX,
    IP,
    SP,
    verificar,
)

CENTROS = "c08de98a049ae98226df23aefa512842cacbe9b68e1139daf7aa4b2e28f9c243"
SCA = T + 0x7000
FND = T + 0x1000
TRACE = (0x101A4EB0, 0x101A4300, 0x101A2240, 0x101A282B, 0x101A349D)


class CSC(Teste):
    def __init__(self, img, tab):
        super().__init__(img, {PRIMARIO: tab})
        self.w(SCA, U(0x102B296C))
        self.w(T + 0x6000, PRIMARIO + b"\0")
        self.logs = []
        self.rgb = []
        self.erros = []
        self.math = {
            0x101A99CB: math.cos,
            0x101A99D1: math.exp,
            0x101A99D7: math.sin,
            0x101A99BF: math.sqrt,
        }
        self.w(0x101C75F8, U(IMPORTS + 0x900))
        self.w(
            IMPORTS + 0x900, bytes.fromhex("d9 f3 c3")
        )  # _CIatan2 em RAM via FPATAN, RET
        for a in [0x10007610, 0x101A99B9, 0x10073949, 0x101A11F8, *self.math]:
            self.u.hook_add(UC_HOOK_CODE, self.runtime, begin=a, end=a)
        for a in (*TRACE, 0x101A0580):
            self.u.hook_add(UC_HOOK_CODE, self.record, begin=a, end=a)

    def record(self, u, a, sz, ctx):
        self.logs.append(a)

    def runtime(self, u, a, sz, ctx):
        sp = u.reg_read(SP)
        ret, x, y, z, k = struct.unpack("<5I", self.r(sp, 20))
        if a == 0x101A11F8:
            # Guarda o RGB após saturação e o valor calculado pelo x86, sem rotinas de relatório.
            bp = u.reg_read(BP)
            self.rgb.append(struct.unpack("<3d", self.r(bp - 0x108, 24)))
            self.erros.append(struct.unpack("<f", self.r(bp - 0x154, 4))[0])
            u.reg_write(SP, sp + 32)
            u.reg_write(IP, 0x101A1458)
            return
        if a == 0x101A99B9 or a in self.math:

            def double(reg):
                return struct.unpack("<d", u.reg_read(reg).to_bytes(16, "little")[:8])[
                    0
                ]

            val = (
                math.pow(double(X0), double(X1))
                if a == 0x101A99B9
                else self.math[a](double(X0))
            )
            u.reg_write(X0, int.from_bytes(struct.pack("<d", val), "little"))
        elif a == 0x10073949:
            assert (ret, x, y) == (0xC1, 0x80, 0xFF)
            u.reg_write(AX, 5)
            u.reg_write(SP, sp + 12)
            u.reg_write(IP, a + sz)
            return
        elif a == 0x10007610:
            fmt = self.s(y)
            if fmt == b"%c%d":
                txt = fmt % (z, k)
            elif fmt == b"GS%d":
                txt = fmt % z
            else:
                txt = b"log"
            self.w(x, txt + b"\0")
            u.reg_write(AX, len(txt))
        u.reg_write(SP, sp + 4)
        u.reg_write(IP, ret)

    def execute(self, a, args=(), end=EXIT):
        self.w(STACK, U(EXIT) + b"".join(U(x) for x in args))
        self.u.reg_write(SP, STACK)
        self.u.reg_write(CX, T)
        self.u.emu_start(a, end, timeout=10000000)
        assert self.u.reg_read(IP) == end

    def run(self, x, ppi=1200):
        self.execute(0x1019FAF0)
        self.w(T + 0x60, U(SCA))
        self.w(T + 0x58, struct.pack("<d", 255))
        self.w(FND + 8, x.tobytes())
        self.execute(0x101A0EC0, [FND, T + 0x6000, 1, ppi], 0x101A147A)
        m = np.frombuffer(self.r(T + 8, 72), dtype="<f8").reshape(3, 3)

        def read(addr):
            return np.frombuffer(
                self.r(self.val(T + addr), 288 * 56), dtype="<f4"
            ).reshape(288, 14)[:, :3]

        a, b = read(0x1B0), read(0x1B4)
        return m, a, b


POS = [(i, j) for i in range(1, 13) for j in range(1, 23)] + [
    (14, j) for j in range(24)
]


def sample(buf, ppi):
    data = np.zeros((16, 24, 3), dtype="<f8")
    seen = set()
    for c in csv.DictReader(io.StringIO(buf.decode())):
        if (
            c["ppi"] == str(ppi)
            and c["fonte"] == "R04_linear"
            and c["rotina"] == "0x101296b0"
        ):
            tag = c["campo"]
            p = (
                (14, int(tag[2:]))
                if tag.startswith("GS")
                else (ord(tag[0]) - 64, int(tag[1:]))
            )
            assert p not in seen and c["dentro"] == "1"
            seen.add(p)
            data[p] = [float(c[k]) for k in "RGB"]
    assert seen == set(POS)
    return data


def model(x, y):
    m = np.linalg.lstsq(x, y, rcond=None)[0].T
    return m / m.sum(axis=1, keepdims=True)


def rmse(x, y):
    return float(np.sqrt(((x - y) ** 2).mean()))


def check(img, tab, buf, ppi, shift=0):
    arr = sample(buf, ppi)
    idx = tuple(np.array(POS).T)
    arr[idx] = np.roll(arr[idx], shift, axis=0)
    obj = CSC(img, tab)
    m, x, y = obj.run(arr, ppi)
    assert obj.val(T) == 1 and obj.val(T + 0x1B8) == 288
    assert tuple(obj.logs) == TRACE, obj.logs
    x, y = x.astype(float), y.astype(float)
    assert np.array_equal(x, arr[idx]), (x[:3], arr[idx][:3])
    assert len(obj.erros) == 288 and np.isfinite(obj.erros).all()
    assert np.allclose(np.clip(x @ m.T, 0, 255), obj.rgb, atol=1e-10, rtol=0)
    err = float(np.max(abs(m - model(x, y))))
    assert err < 1e-11 and np.allclose(m.sum(axis=1), 1)
    cv = np.empty_like(x)
    groups = idx[0]
    for g in np.unique(groups):
        test = groups == g
        cv[test] = x[test] @ model(x[~test], y[~test]).T
    if ppi == 600 and not shift:
        args.saida.mkdir(exist_ok=True, parents=True)
        with (args.saida / "campos_600.csv").open(
            "w", newline="", encoding="utf-8"
        ) as f:
            w = csv.writer(f)
            w.writerow(
                ["campo"]
                + [
                    f"{base}_{k}"
                    for base in (
                        "entrada",
                        "ref_worker",
                        "corrigido_x86",
                        "previsto_cv",
                    )
                    for k in "RGB"
                ]
                + ["erro_interno_x86"]
            )
            for n, (i, j) in enumerate(POS):
                label = f"GS{j}" if i == 14 else chr(i + 64) + str(j)
                w.writerow([label, *x[n], *y[n], *obj.rgb[n], *cv[n], obj.erros[n]])
    return m.tolist(), dict(
        campos=len(x),
        deslocamento=shift,
        passagens=[hex(a) for a in obj.logs],
        erro_maximo_matriz=err,
        referencias_fora_da_faixa=int(
            np.count_nonzero(((y < 0) | (y > 255)).any(axis=1))
        ),
        referencias_negativas_por_canal=(y < 0).sum(axis=0).tolist(),
        rmse_entrada=rmse(x, y),
        rmse_pos_saturacao=rmse(np.asarray(obj.rgb), y),
        rmse_matriz_x86=rmse(x @ m.T, y),
        erro_interno_x86_media=float(np.mean(obj.erros)),
        erro_interno_x86_max=float(np.max(obj.erros)),
        erro_interno_x86_p95=float(np.quantile(obj.erros, 0.95)),
        rmse_validacao_cruzada=rmse(cv, y),
        rmse_por_canal_cv=np.sqrt(((cv - y) ** 2).mean(axis=0)).tolist(),
    )


if __name__ == "__main__":
    img = pefile.PE(
        data=verificar(args.dll, DLL), fast_load=True
    ).get_memory_mapped_image()
    tab = verificar(args.r05 / "entradas/R220702.it8", IT8)
    buf = verificar(args.r05 / "resultados/centros.csv", CENTROS)
    matrizes = {}
    controles = {}
    for ppi in (200, 300, 400, 600, 1200):
        matrizes[ppi], controles[ppi] = check(img, tab, buf, ppi)
    m, c = check(img, tab, buf, 600, 1)
    controles["controle_deslocado_600"] = {**c, "matriz": m}
    args.saida.mkdir(exist_ok=True, parents=True)
    for nome, d in (("matrizes", matrizes), ("controles", controles)):
        (args.saida / (nome + ".json")).write_text(
            json.dumps(d, indent=2, allow_nan=False) + "\n", encoding="utf-8"
        )
    print(json.dumps(controles[600], indent=2))
