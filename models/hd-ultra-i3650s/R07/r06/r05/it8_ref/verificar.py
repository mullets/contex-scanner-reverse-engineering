"""Leitura isolada de R220702 no código x86. As pastas Windows são simuladas em RAM."""

from pathlib import Path
import argparse, hashlib, io, json, ntpath, struct
import pefile
from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE, UC_PROT_READ, UC_PROT_WRITE, UC_PROT_EXEC
from unicorn.x86_const import (
    UC_X86_REG_EAX as AX,
    UC_X86_REG_ECX as CX,
    UC_X86_REG_EIP as IP,
    UC_X86_REG_ESP as SP,
)

DLL = "c0591ffff90a1a5488fc0a6238662b181110c7b78e5670c69000bc9e2095e174"
IT8 = "a00812548b8dacc2c76e07f77f16383dcc4398e84ea9640c8de602c35fca9163"
PRIMARIO = rb"C:\Programa\WIDEsystem\IT8\R220702.it8"
COMUM = rb"C:\ProgramData"
SEGUNDO = COMUM + rb"\Contex\TouchImage\it8\R220702.it8"
T, STACK, EXIT, IMPORTS, HEAP = 0x300000, 0x280000, 0x400000, 0x400100, 0x600000


def U(x):
    return struct.pack("<I", x)


def verificar(path, h):
    buf = Path(path).read_bytes()
    if hashlib.sha256(buf).hexdigest() != h:
        raise ValueError("Versão inesperada de " + str(path))
    return buf


class Teste:
    def __init__(self, img, arquivos):
        self.u = u = Uc(UC_ARCH_X86, UC_MODE_32)
        self.r, self.w = u.mem_read, u.mem_write
        for x, n in [(0, 4096), (0x200000, 0x1A0000), (HEAP, 0x100000)]:
            u.mem_map(x, n, UC_PROT_READ | UC_PROT_WRITE)
        u.mem_map(EXIT, 4096, UC_PROT_READ | UC_PROT_EXEC)
        u.mem_map(0x10000000, 0x600000, UC_PROT_READ | UC_PROT_EXEC)
        self.w(0x10000000, img)
        self.arquivos = arquivos
        self.abertos = []
        self.heap = HEAP
        self.formatos = []
        imports = [
            0x75E0,
            0x75D8,
            0x7200,
            0x7584,
            0x755C,
            0x7560,
            0x7684,
            0x74DC,
            0x75C8,
            0x7690,
            0x7694,
            0x76B4,
            0x76A0,
            0x76AC,
            0x768C,
        ]
        for i, imp in enumerate(imports):
            loc = IMPORTS + 16 * i
            self.w(0x101C0000 + imp, U(loc))
            u.hook_add(UC_HOOK_CODE, self.api, user_data=imp, begin=loc, end=loc)

    def val(self, x):
        return struct.unpack("<I", self.r(x, 4))[0]

    def s(self, x):
        return bytes(self.r(x, 400)).split(b"\0")[0]

    def api(self, u, addr, size, f):
        sp = u.reg_read(SP)
        ret, x, y, z, v, k, a, b = struct.unpack("<8I", self.r(sp, 32))
        pop = out = 0
        if f == 0x75E0:
            out = self.heap
            self.heap += (x + 15) & ~15
            if self.heap >= HEAP + 0x100000:
                raise RuntimeError("Memória")
        elif f in (0x75D8, 0x7200, 0x76AC):
            pass  # free, log, fclose
        elif f in (0x7584, 0x755C, 0x7560):
            if z > 65536:
                raise ValueError("Tamanho")
            self.w(x, bytes([y & 255]) * z if f == 0x7560 else bytes(self.r(y, z)))
            out = x
        elif f == 0x7684:
            path = self.s(x)
            assert self.s(y) == b"rb"
            self.abertos.append(path.decode())
            if path in self.arquivos:
                self.file = io.BytesIO(self.arquivos[path])
                out = 0x1000
        elif f == 0x74DC:
            assert y == 0x23
            self.w(k, COMUM + b"\0")
            pop = 20
        elif f == 0x75C8:
            drive, rest = ntpath.splitdrive(self.s(x))
            folder, name = ntpath.split(rest)
            fn, ext = ntpath.splitext(name)
            for dest, part in zip((y, z, v, k), (drive, folder + b"\\", fn, ext)):
                self.w(dest, part + b"\0")
        elif f == 0x7690:
            assert self.s(k) == rb"%s\Contex\TouchImage\it8\%s%s"
            t = self.s(k) % tuple(self.s(self.val(b + i * 4)) for i in range(3))
            assert len(t) < v
            self.w(z, t + b"\0")
            out = len(t)
        elif f == 0x7694:
            self.file.seek(y, z)
        elif f == 0x76B4:
            out = self.file.tell()
        elif f == 0x76A0:
            raw = self.file.read(y * z)
            self.w(x, raw)
            out = len(raw) // y
        elif f == 0x768C:
            fmt = self.s(k).split()
            assert fmt == [b"%s"] + [b"%f"] * 8
            for i, (tag, val) in enumerate(zip(fmt, self.s(z).split())):
                dest = self.val(b + 4 * i)
                if tag == b"%s":
                    if len(val) > 8:
                        raise ValueError("Nome longo")
                    self.w(dest, val + b"\0")
                else:
                    self.w(dest, struct.pack("<f", float(val)))
                out += 1
            self.formatos.append(out)
        else:
            raise RuntimeError(f)
        u.reg_write(AX, out)
        u.reg_write(SP, sp + 4 + pop)
        u.reg_write(IP, ret)

    def rodar(self, esperado):
        self.w(T, U(1))
        self.w(T + 0xA0, PRIMARIO + b"\0")
        self.w(STACK, U(EXIT))
        self.u.reg_write(SP, STACK)
        self.u.reg_write(CX, T)
        try:
            self.u.emu_start(0x101A4EB0, EXIT, timeout=10000000)
        except Exception:
            print("Endereço", hex(self.u.reg_read(IP)))
            raise
        if self.u.reg_read(IP) != EXIT:
            raise TimeoutError()
        n = self.val(T + 0x1A8)
        p = self.val(T + 0x1A4)
        assert n <= 288
        ok = 0
        for i in range(n):
            row = p + 56 * i
            nome = self.s(row + 44)
            valores = bytes(self.r(row + 12, 32))
            if nome == esperado[i][0] and valores == esperado[i][1]:
                ok += 1
        return dict(
            tentativas=self.abertos,
            retorno_AL=self.u.reg_read(AX) & 255,
            estado=self.val(T),
            amostras=n,
            com_nove_campos=self.formatos.count(9),
            amostras_identicas_a_referencia_em_float32=ok,
        )


class Perfil(Teste):
    """Leitor separado de perfis. As operações MFC de texto são modelos de CStringA."""

    def __init__(self, img, arquivos):
        super().__init__(img, arquivos)
        imports = [
            0x7330,
            0x7204,
            0x79FC,
            0x7968,
            0x7964,
            0x77F8,
            0x7960,
            0x796C,
            0x79EC,
            0x76A8,
            0x71A4,
        ]
        for i, imp in enumerate(imports):
            loc = IMPORTS + 0x200 + 16 * i
            self.w(0x101C0000 + imp, U(loc))
            self.u.hook_add(UC_HOOK_CODE, self.api, user_data=imp, begin=loc, end=loc)

    def api(self, u, addr, size, f):
        sp = u.reg_read(SP)
        ret, x, y, z, v, k, a, b = struct.unpack("<8I", self.r(sp, 32))
        pop = out = 0
        ptr = HEAP + 0x20000
        if f == 0x7330:
            caminho = rb"C:\Programa\WIDEsystem\Aplicativo.exe"
            self.w(y, caminho + b"\0")
            out = len(caminho)
            pop = 12
        elif f in (0x7204, 0x79FC, 0x79EC):
            pass
        elif f == 0x71A4:
            pop = 12
        elif f == 0x7968:
            pop = 4
            out = ptr
        elif f == 0x7964:
            pop = 4
            self.texto = bytes(self.r(ptr, 65536)).split(b"\0")[0]
        elif f == 0x77F8:
            pop = 4
            self.texto += self.s(x)
            self.w(ptr, self.texto + b"\0")
        elif f == 0x7960:
            pop = 8
            out = self.texto.find(self.s(x), y) & 0xFFFFFFFF
        elif f == 0x796C:
            out = ptr
        elif f == 0x76A8:
            fmt = self.s(k)
            assert fmt in (b"%c%d", b"GS%d")
            name = fmt % tuple(self.val(b + 4 * i) for i in range(fmt.count(b"%")))
            self.w(z, name + b"\0")
            out = len(name)
        elif f == 0x768C:
            fmt = self.s(k).split()
            assert fmt == [b"%f"] * 3 + [b"%lf"] * 3
            for i, (tag, val) in enumerate(zip(fmt, self.s(z).split())):
                try:
                    vfloat = float(val)
                except ValueError:
                    break
                self.w(self.val(b + 4 * i), struct.pack("<d" if tag == b"%lf" else "<f", vfloat))
                out += 1
            self.formatos.append(out)
        else:
            return super().api(u, addr, size, f)
        u.reg_write(AX, out)
        u.reg_write(SP, sp + 4 + pop)
        u.reg_write(IP, ret)

    def perfil(self, ref):
        for off, conteudo in [(0x780, rb".\IT8"), (0x7B0, b"R220702.it8")]:
            self.w(T + off, conteudo.ljust(16, b"\0") + U(len(conteudo)) + U(15))
        vetor = HEAP + 0x40000
        self.w(T + 0x7E8, U(vetor) + U(vetor) + U(vetor + 24 * 288))
        self.w(STACK, U(EXIT))
        self.u.reg_write(SP, STACK)
        self.u.reg_write(CX, T)
        self.u.emu_start(0x100AB920, EXIT, timeout=10000000)
        if self.u.reg_read(IP) != EXIT:
            raise TimeoutError()
        n = (self.val(T + 0x7EC) - vetor) // 24
        assert 0 <= n <= 288
        ok = sum(
            bytes(self.r(vetor + 24 * i, 24)) == struct.pack("<3d", *map(float, ref[i].split()[4:7]))
            for i in range(n)
        )
        return dict(
            tentativas=self.abertos,
            retorno_EAX=hex(self.u.reg_read(AX)),
            amostras=n,
            tripletas_lab_identicas_em_float64=ok,
        )


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("dll")
    ap.add_argument("tabela")
    args = ap.parse_args()
    img = pefile.PE(data=verificar(args.dll, DLL), fast_load=True).get_memory_mapped_image()
    tabela = verificar(args.tabela, IT8)
    linhas = tabela.splitlines()
    dados = linhas[linhas.index(b"BEGIN_DATA") + 1 : linhas.index(b"END_DATA")]
    nomes = [f"{r}{k}".encode() for r in "ABCDEFGHIJKL" for k in range(1, 23)] + [
        f"GS{k}".encode() for k in range(24)
    ]
    esperado = []
    for row in dados:
        campo, *valores = row.split()
        esperado.append((campo, struct.pack("<8f", *map(float, valores))))
    assert [nome for nome, _ in esperado] == nomes
    casos = {
        "principal": {PRIMARIO: tabela},
        "alternativo": {SEGUNDO: tabela},
        "ausente": {},
        "vazio": {PRIMARIO: b""},
        "apenas_cabecalho": {PRIMARIO: tabela.split(b"NUMBER_OF_SETS")[0]},
    }
    casos["sem_GS23"] = {PRIMARIO: tabela.replace(dados[-1], b"")}
    saida = {nome: Teste(img, fs).rodar(esperado) for nome, fs in casos.items()}
    leitura2 = {nome: Perfil(img, fs).perfil(dados) for nome, fs in casos.items()}
    assert [r["estado"] for r in saida.values()] == [1, 1, 3, 4, 5, 1]
    assert [r["amostras_identicas_a_referencia_em_float32"] for r in saida.values()] == [
        288,
        288,
        0,
        0,
        0,
        287,
    ]
    assert [r["tripletas_lab_identicas_em_float64"] for r in leitura2.values()] == [288, 0, 0, 0, 0, 287]
    assert [r["retorno_EAX"] for r in leitura2.values()] == ["0x0"] + ["0x80370400"] * 2 + [
        "0x84370365"
    ] * 3
    print(
        json.dumps(
            dict(
                sha256_dll=DLL, sha256_it8=IT8, ReadIT8RefFile_101a4eb0=saida, Perfil_100ab920=leitura2
            ),
            indent=2,
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
