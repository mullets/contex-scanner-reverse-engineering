"""Confere por emulação a origem dos metadados dos perfis SCANdump 5.7.4."""

import sys, json, struct
from pathlib import Path
import unicorn as uc
from unicorn.x86_const import (
    UC_X86_REG_EIP as IP,
    UC_X86_REG_EBP as BP,
    UC_X86_REG_ESP as SP,
    UC_X86_REG_EBX as BX,
)

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "r06/r05/diagnostico"))
from validar_largura import pe, mapear, FONTES


def exigir(ok):
    if not ok:
        raise ValueError("Resultado de emulação inesperado")


def teste(exe, dll, c104, c17c, geracao, familia, n, cor):
    u = uc.Uc(uc.UC_ARCH_X86, uc.UC_MODE_32)
    mapear(u, exe)
    mapear(u, dll)
    u.mem_map(0x200000, 0x30000, uc.UC_PROT_READ | uc.UC_PROT_WRITE)

    def ptr(a, v):
        u.mem_write(a, struct.pack("<I", v))

    def texto(a):
        return bytes(u.mem_read(a, 60)).split(b"\0")[0].decode().strip()

    for imp, pc in [
        (0x4B5074, 0x10008C10),
        (0x4B50E0, 0x10008D50),
        (0x4B5070, 0x10008BD0),
    ]:
        ptr(imp, pc)
    ptr(0x220050, 0x221000)
    ptr(0x221000, 0x495750)
    for i in range(2):
        page = 0x222000 + i * 0x30
        buf = 0x223000 + i * 0x1000
        ptr(0x221104 + i * 4, page)
        ptr(page + 8, buf)
        ptr(page + 12, buf + 255)
        u.mem_write(buf, bytes([0, 0xC0 + i, 0, 251]))
    u.mem_write(0x22303C, geracao.to_bytes(4, "big"))
    u.mem_write(0x224004, c104.to_bytes(4, "big"))
    for offset, value in [(8, cor), (0x13, n), (0x7C, c17c), (0x80, familia)]:
        u.mem_write(0x224000 + offset, bytes([value]))

    def stop(ini, end):
        u.emu_start(ini, end, timeout=700000, count=512)
        exigir(u.reg_read(IP) == end)
        return u.reg_read(SP)

    def setup():
        u.reg_write(BP, 0x212000)
        u.reg_write(SP, 0x210000)
        u.reg_write(BX, 0x220000)

    out = {}
    for ini, end in [(0x4136DA, 0x40E723), (0x4136EE, 0x40EDB3), (0x4136A2, 0x40DF33)]:
        setup()
        sp = stop(ini, end)
        fmt, v = struct.unpack("<II", u.mem_read(sp + 4, 8))
        nome = texto(fmt)
        exigir(nome in ("Generation=%d", "ScannerFamily=%d", "CameraCount=%d"))
        out[nome.split("=")[0]] = v
    setup()
    sp = stop(0x413689, 0x40E7AB)
    chave = texto(struct.unpack("<I", u.mem_read(sp, 4))[0])
    # A chamada omitida concatena o nome do campo e consome um argumento.
    u.reg_write(SP, sp + 4)
    sp = stop(0x40E7B1, 0x40E7C5)
    val = texto(struct.unpack("<I", u.mem_read(sp, 4))[0])
    exigir(chave == "ColorScanner=" and val in ("TRUE", "FALSE"))
    out["ColorScanner"] = val
    esperado = dict(
        Generation=geracao,
        ScannerFamily=familia,
        CameraCount=n,
        ColorScanner="TRUE" if cor else "FALSE",
    )
    exigir(out == esperado)
    return dict(
        entrada={
            "C0_3C": geracao,
            "C1_04": c104,
            "C1_08": cor,
            "C1_13": n,
            "C1_7C": c17c,
            "C1_80": familia,
        },
        cabecalho=out,
    )


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Uso: python consulta.py pasta_dos_binarios")
    exe, dll = pe("SCANdump.exe"), pe("GS.Calib.Scanner.dll")
    casos = [teste(exe, dll, x, y, 9, 5, 5, 1) for x in (0, 7, 8) for y in (0, 1)]
    casos.append(teste(exe, dll, 7, 0, 4, 3, 2, 0))
    casos.append(teste(exe, dll, 8, 1, 12, 8, 7, 2))
    print(json.dumps(dict(sha256=FONTES, casos=casos), indent=2))
