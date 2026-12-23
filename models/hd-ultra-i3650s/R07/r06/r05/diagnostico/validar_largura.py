"""Valida o caminho C1:1C → ScannerWidth do SCANdump 5.7.4 x86.
python validar_largura.py PASTA_COM_ARQUIVOS_EXTRAIDOS
Requer pefile e unicorn. Nenhuma DLL é instalada ou executada pelo sistema.
"""

from pathlib import Path
import sys, json, struct, hashlib
import pefile
import unicorn as uc
from unicorn.x86_const import (
    UC_X86_REG_EIP,
    UC_X86_REG_ESP,
    UC_X86_REG_EBP,
    UC_X86_REG_ECX,
    UC_X86_REG_ESI,
    UC_X86_REG_EBX,
)

FONTES = {
    "SCANdump.exe": "96b4d17afc6666a13a6a1f4a1e2c2f531be8870552abc669d9166509efc8cc87",
    "GS.Calib.Scanner.dll": "4655bf7f754dafedc026ec6e432eefed76fb1a3460eff16f2b05f1d57eaf2fb9",
}


def conferir(ok):
    if not ok:
        raise ValueError("Falha na verificação da cadeia de leitura de largura.")


def pe(nome):
    for f in Path(sys.argv[1]).rglob(nome):
        if hashlib.sha256(f.read_bytes()).hexdigest() == FONTES[nome]:
            p = pefile.PE(str(f), fast_load=True)
            p.parse_data_directories([0, 1])
            return p
    raise ValueError("Arquivo ausente ou versão divergente: " + nome)


def mapear(u, p):
    b = p.get_memory_mapped_image()
    a = p.OPTIONAL_HEADER.ImageBase
    u.mem_map(a, (len(b) + 4095) & ~4095, uc.UC_PROT_READ | uc.UC_PROT_EXEC)
    u.mem_write(a, b)


def rodar(inicio, valor):
    u = uc.Uc(uc.UC_ARCH_X86, uc.UC_MODE_32)
    mapear(u, exe)
    mapear(u, dll)
    u.mem_map(0x200000, 0x30000, uc.UC_PROT_READ | uc.UC_PROT_WRITE)

    def ptr(end, v):
        u.mem_write(end, struct.pack("<I", v))

    # Resolução da importação simulando a tarefa do carregador Windows.
    ptr(iat, getint32)
    u.reg_write(UC_X86_REG_EBP, 0x212000)
    u.reg_write(UC_X86_REG_ESP, 0x210000)
    u.reg_write(UC_X86_REG_ESI, 0x220000)
    u.reg_write(UC_X86_REG_EBX, 0x220000)
    ptr(0x220000 + 0x51C, 0x221000)
    ptr(0x220000 + 0x50, 0x221000)
    # Tabela de páginas já preenchida e uma página C1 sintética em memória.
    ptr(0x221000 + 0x100 + 8, 0x222000)
    ptr(0x222000 + 8, 0x223000)
    ptr(0x222000 + 12, 0x223000 + 255)
    u.mem_write(0x223000, bytes([0, 0xC1, 0, 251]))
    u.mem_write(0x223000 + 0x1C, valor.to_bytes(4, "big"))

    def parar(endereco, destino):
        u.emu_start(endereco, destino, timeout=500000, count=512)
        conferir(u.reg_read(UC_X86_REG_EIP) == destino)
        return u.reg_read(UC_X86_REG_ESP)

    s = parar(0x400000 + inicio, getint32)
    args = struct.unpack("<III", u.mem_read(s + 4, 12))
    conferir(args == (0xC1, 0x1C, 0))
    # Interrompe antes da função de formatação de texto.
    s = parar(getint32, 0x40EE73)
    fmt, n = struct.unpack("<II", u.mem_read(s + 4, 8))
    texto = bytes(u.mem_read(fmt, 64)).split(b"\0")[0].decode("ascii").rstrip()
    conferir(texto == "ScannerWidth(1/1200)=%d" and n == valor)
    return dict(
        rva_inicio=hex(inicio),
        C1_1C_simulado=valor.to_bytes(4, "big").hex(" "),
        para_formatacao=texto % n,
    )


if __name__ == "__main__":
    exe = pe("SCANdump.exe")
    dll = pe("GS.Calib.Scanner.dll")
    nome = b"?GetInt32@CInquiryPages@@QAEHW4PageType@@EH@Z"
    iat = next(
        i.address
        for d in exe.DIRECTORY_ENTRY_IMPORT
        if d.dll == b"GS.Calib.Scanner.dll"
        for i in d.imports
        if i.name == nome
    )
    getint32 = dll.OPTIONAL_HEADER.ImageBase + next(
        i.address for i in dll.DIRECTORY_ENTRY_EXPORT.symbols if i.name == nome
    )
    conferir(iat == 0x4B5074 and getint32 == 0x10008C10)
    casos = [rodar(i, n) for i in (0x136B6, 0x13BAB, 0x1EDAB, 0x1F267) for n in (50400, 43200, 48713)]
    print(
        json.dumps(
            dict(
                sha256=FONTES,
                metodo="Emulação x86 até a chamada de formatação, página C1 sintética.",
                casos=casos,
            ),
            indent=2,
            ensure_ascii=False,
        )
    )
