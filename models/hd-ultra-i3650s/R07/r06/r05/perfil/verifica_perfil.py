"""Teste de seleção de perfil do WIDEsystem 5.7.4 x86, sem acesso ao equipamento.

Uso: python verifica_perfil.py PASTA_EXTRAIDA [diagnostico.json | primeiro.con segundo.con]
Sem o último argumento, executa apenas cenários com dados simulados.
Dependências: python 3.10+, pefile, capstone, unicorn.
A pasta deve conter SCANdump.exe, as duas DLLs e ToW42/{FullCalib,MechCalib}.ini, inclusive
em subpastas. Lê imagens PE como dados. Não executa DLLs no sistema, nem
grava alterações. As instruções indicadas por RVA são emuladas em memória.
"""

from pathlib import Path
from hashlib import sha256
from configparser import ConfigParser
import json
import struct
import sys
import pefile
import capstone as cs
import unicorn as uc
from unicorn.x86_const import (
    UC_X86_REG_EAX as EAX,
    UC_X86_REG_ESP as ESP,
    UC_X86_REG_EBP as EBP,
    UC_X86_REG_EIP as EIP,
    UC_X86_REG_EDI as EDI,
    UC_X86_REG_ESI as ESI,
)

REF = {
    "SCANdump.exe": "96b4d17afc6666a13a6a1f4a1e2c2f531be8870552abc669d9166509efc8cc87",
    "ctx_scan_2000.dll": "5fdb97db75e2eaf23f988b8335dc505ddf1c61f1a378cbdc594e3f65919b8719",
    "ScanTrustWorker.dll": "c0591ffff90a1a5488fc0a6238662b181110c7b78e5670c69000bc9e2095e174",
    "ToW42/FullCalib.ini": "69f101a463cdb8ed57c86e9871b4b5ef97e0496438d9d88b91cc5425b67db08d",
    "ToW42/MechCalib.ini": "f801817b4afe5c529826450cdc7b671cb00414fe586ac09401bcc6978dad858a",
}


def check(cond, note):
    if not cond:
        raise ValueError(note)


def resolve(folder, name):
    for p in folder.rglob(name):
        if p.is_file() and sha256(p.read_bytes()).hexdigest() == REF[name]:
            return p
    raise ValueError(f"Arquivo ausente ou diferente da compilação analisada: {name}")


def u32(data, n=0):
    return struct.unpack_from("<I", data, n)[0]


def addr(x):
    return f"0x{x:08X}"


B = 0x10000000
FRAME, TEMP = 0x208000, 0x210000


class Module:
    def __init__(self, file):
        pe = pefile.PE(str(file), fast_load=True)
        pe.parse_data_directories([1])
        self.base = pe.OPTIONAL_HEADER.ImageBase
        check(
            self.base == (0x400000 if file.name == "SCANdump.exe" else B)
            and pe.FILE_HEADER.Machine == 0x14C,
            "Imagem PE divergente",
        )
        self.data = pe.get_memory_mapped_image()
        self.imports = {
            z.address: z.name.decode() for m in pe.DIRECTORY_ENTRY_IMPORT for z in m.imports if z.name
        }
        self.arch = cs.Cs(cs.CS_ARCH_X86, cs.CS_MODE_32)
        self.arch.detail = True

    def ins(self, rva):
        return next(self.arch.disasm(self.data[rva : rva + 16], self.base + rva, count=1))

    def literal(self, rva, delta=0):
        item = self.ins(rva)
        check(
            item.mnemonic == "push" and item.operands[0].type == cs.CS_OP_IMM,
            "Era esperado push imediato",
        )
        start = item.operands[0].imm - self.base + delta
        return self.data[start : start + 140].split(b"\0")[0].decode("ascii")

    def imported(self, rva):
        return self.imports[self.ins(rva).operands[0].mem.disp]

    def emu(self):
        cpu = uc.Uc(uc.UC_ARCH_X86, uc.UC_MODE_32)
        cpu.mem_map(B, (len(self.data) + 4095) & ~4095, uc.UC_PROT_READ | uc.UC_PROT_EXEC)
        cpu.mem_write(B, self.data)
        cpu.mem_map(0x200000, 0x20000, uc.UC_PROT_READ | uc.UC_PROT_WRITE)
        cpu.reg_write(EBP, FRAME)
        cpu.reg_write(ESP, FRAME - 0x800)
        cpu.reg_write(ESI, TEMP)
        cpu.reg_write(EDI, TEMP)
        return cpu


def part(cpu, start, end):
    cpu.emu_start(B + start, B + end, timeout=1000000, count=1500)
    check(cpu.reg_read(EIP) == B + end, "Não chegou ao destino do trecho emulado")


def text_at(cpu, ptr):
    n = u32(cpu.mem_read(ptr + 16, 4))
    check(0 < n < 16, "Não é uma string curta")
    return bytes(cpu.mem_read(ptr, n)).decode("ascii")


def simulate(driver, worker, index):
    # Fornece uma página de consulta já lida, sem enviar comandos de E/S.
    page = bytearray(256)
    page[0x7C] = 1
    page[0x80] = index
    row = u32(driver.data, 0x4D794 + 4 * index) - B
    cpu = driver.emu()
    cpu.mem_write(TEMP, bytes(page))
    part(cpu, 0x4C493, row)
    label = driver.literal(row + 0x1B)
    constructor = driver.imported(row + 0x77)
    # A chamada externa GetUInt8 recebe os três parâmetros da função original.
    cpu = worker.emu()
    args = []

    def read_page(cpu, pc, size, ud):
        sp = cpu.reg_read(ESP)
        pg, off, default = struct.unpack("<III", cpu.mem_read(sp, 12))
        check((pg, off, default) == (0xC1, 0x80, 0xFF), "Parâmetros de leitura inesperados")
        args.extend([pg, off, default])
        cpu.reg_write(EAX, page[off])
        cpu.reg_write(ESP, sp + 12)
        cpu.reg_write(EIP, pc + size)

    def move(cpu, pc, size, ud):
        sp = cpu.reg_read(ESP)
        ret, dst, src, n = struct.unpack("<IIII", cpu.mem_read(sp, 16))
        check(
            n < 16 and 0x200000 <= dst < 0x220000 and B <= src < B + len(worker.data),
            "Cópia fora de alcance",
        )
        cpu.mem_write(dst, bytes(cpu.mem_read(src, n)))
        cpu.reg_write(EAX, dst)
        cpu.reg_write(ESP, sp + 4)
        cpu.reg_write(EIP, ret)

    cpu.hook_add(uc.UC_HOOK_CODE, read_page, begin=B + 0x73949, end=B + 0x73949)
    cpu.hook_add(uc.UC_HOOK_CODE, move, begin=B + 0x1A9965, end=B + 0x1A9965)
    part(cpu, 0x694D, 0x6965)
    folder = text_at(cpu, FRAME - 0x58)
    modes = {}
    for mode in (0, 1):
        cpu.mem_write(TEMP + 0x68, struct.pack("<I", mode))
        part(cpu, 0x69F8, 0x6AA8)
        modes[str(mode)] = text_at(cpu, FRAME - 0x28)
    check(modes == {"0": "FullCalib.ini", "1": "MechCalib.ini"}, "Seleção de arquivo inesperada")
    return {
        "C1_80": hex(index),
        "argumentos_GetUInt8": [hex(i) for i in args],
        "ramo_driver_RVA": addr(row),
        "log_driver": label.split(" (")[0],
        "construtor": constructor,
        "ramo_Worker_RVA": addr(u32(worker.data, 0x4914 + 4 * index) - B),
        "diretorio": folder,
        "arquivos_por_modo": modes,
    }


def verify_scandump(e, w):
    # O campo ScannerFamily é formatado com o retorno virtual do slot 28h.
    vt = e.ins(0x3BA4E).operands[1].imm
    loc = u32(e.data, vt - e.base - 4)
    typename = u32(e.data, loc - e.base + 12) - e.base + 8
    check(e.data[typename:].startswith(b".?AVCScanner@@\0"), "RTTI do módulo de diagnóstico divergente")
    thunk = u32(e.data, vt - e.base + 0x28)
    get = e.ins(thunk - e.base).operands[0].imm - e.base
    check(
        get == 0x46120 and e.imported(get + 0x19) == w.imported(0x73949), "Leitor de família divergente"
    )
    # Confere todo o método de consulta das duas imagens, excetuando
    # os endereços de importação GetUInt8/GetFlag, distintos em cada PE.
    check(e.imported(get + 0x37) == w.imported(0x73967), "GetFlag divergente")
    for a, z in [(0, 0x1B), (0x1F, 0x39), (0x3D, 0x4B)]:
        check(
            e.data[get + a : get + z] == w.data[0x73930 + a : 0x73930 + z],
            "Rotinas de família diferentes",
        )
    for op in [0x136F3, 0x13BE8]:
        check(
            e.ins(op).mnemonic == "call" and e.ins(op).op_str == "dword ptr [eax + 0x28]",
            "Slot inesperado",
        )
        check(e.ins(op + 3).mnemonic == "push" and e.ins(op + 3).op_str == "eax", "Argumento inesperado")
        fmt = e.ins(op + 10).operands[0].imm - e.base
        check(
            e.ins(fmt).operands[0].imm == e.base + 0xEDA0
            and e.literal(0xEDAA).strip() == "ScannerFamily=%d",
            "Formatador divergente",
        )
    return {
        "vtable_CScanner_RVA": addr(vt - e.base),
        "metodo_RVA": addr(get),
        "formatacao_RVA": ["0x136F3", "0x13BE8"],
        "campo": e.literal(0xEDAA).strip(),
        "metodo_equivalente_Worker_RVA": "0x73930",
        "conclusao": "A leitura do campo no SCANdump e a leitura usada pelo seletor do Worker têm código idêntico após normalização de dois endereços de importação.",
    }


def read_reports(sources):
    if not sources:
        return []
    if len(sources) == 1 and sources[0].suffix.lower() == ".json":
        records = json.loads(sources[0].read_text(encoding="utf-8"))["scandump"]
        for r in records:
            check(
                r["modelo"] == "HD Ultra i3650s"
                and r["blocos"] == 8
                and r["campos_comuns"]["build_ws"] == 97539,
                "Modelo, perfis ou versão divergentes",
            )
        return [r["campos_comuns"]["familia"] for r in records for _ in range(r["blocos"])]
    vals = []
    for f in sources:
        blob = f.read_bytes()
        check(
            blob.startswith(b"[SCANdump]\n") and b"HD Ultra i3650s" in blob,
            "Modelo ou contêiner divergente",
        )
        sections = blob.split(b"[Oscilloscope]\n")[1:]
        check(len(sections) == 8, "Esperados oito cabeçalhos de osciloscópio")
        for sec in sections:
            dp = int(sec.split(b"\n", 1)[0].split(b"=")[1])
            lines = sec[: dp - len(b"[Oscilloscope]\n")].splitlines()
            fields = dict(l.split(b"=", 1) for l in lines if b"=" in l)
            check(
                fields[b"ProgramVersion"] == b"5.7.4" and fields[b"ProgramBuild"] == b"Build 97539",
                "Versão divergente",
            )
            vals.append(int(fields[b"ScannerFamily"]))
    return vals


def main(folder):
    files = {n: resolve(folder, n) for n in REF}
    d = Module(files["ctx_scan_2000.dll"])
    w = Module(files["ScanTrustWorker.dll"])
    check(
        "GetUInt8@CInquiryPages" in w.imported(0x73949) and w.imported(0x1A9965) == "memmove",
        "Importações divergentes",
    )
    ident = d.literal(0x58F24, 8)
    log = d.literal(0x5CC4C)
    check(d.imported(d.ins(0x58F36).operands[0].imm - B) == "__RTDynamicCast", "RTTI inválido")
    check(ident == ".?AVCConfMgr_TopWing42@@" and "(HD Ultra)" in log, "Identificação divergente")
    check(
        d.ins(0x58F43).mnemonic == "je"
        and d.ins(0x58F43).operands[0].imm == B + 0x58F53
        and d.ins(0x58F46).operands[0].imm == B + 0x5CC20,
        "Desvio condicional diferente",
    )
    family_link = verify_scandump(Module(files["SCANdump.exe"]), w)
    values = read_reports([Path(t) for t in sys.argv[2:]])
    check(not values or set(values) == {5}, "Família inesperada nos diagnósticos")
    family_link["valor_familia_por_perfil"] = values
    family_link["origem"] = (
        "perfis de diagnóstico ou respectivo resumo" if values else "entrada sintética"
    )
    runs = [simulate(d, w, i) for i in (values[0] if values else 5, 29, 30)]
    check([r["diretorio"] for r in runs] == ["ToW42", "Tgr42", "Tgr60"], "Perfil inesperado")
    check(
        "TopWing42" in runs[0]["construtor"] and "Tiger42" in runs[1]["construtor"], "Classe divergente"
    )
    evidence = {}
    for filename in runs[0]["arquivos_por_modo"].values():
        key = runs[0]["diretorio"] + "/" + filename
        c = ConfigParser(interpolation=None)
        c.optionxform = str
        c.read(files[key], encoding="cp1252")
        evidence[key] = {
            "tarefas_ativas": [k for k, v in c["Tasks"].items() if v == "1"],
            "grava_flash": [s for s in c.sections() if c.get(s, "StoreToFlash", fallback="0") == "1"],
            "codigo": c["SheetCalibration"]["BarCode"],
            "exige_IT8": c.get("CalibrationColor", "NeedIt8Sheet", fallback=None),
            "ClearParameterBlock": c.get("InitializeScanner", "ClearParameterBlock"),
            "DoBackupRestore": c.get("InitializeScanner", "DoBackupRestore"),
        }
    print(
        json.dumps(
            {
                "versao": "WIDEsystem 5.7.4 x86",
                "sha256": REF,
                "evidencia_estatica": {
                    "classe_RTTI_RVA_58F24": ident,
                    "log_RVA_5CC4C": log,
                    "caminho": "Após o teste de classe em 58F36, o ramo não nulo chama 5CC20 em 58F46. A rotina usa a mensagem de HD Ultra.",
                    "driver": "4C3D4 seleciona a página C1. 4C493 e 4C4B4 despacham com o byte 80h.",
                    "worker": "694D–6965 seleciona a pasta. 69F8–6AA8 identifica os arquivos. 6B02–6B37 concatena a pasta e o nome.",
                },
                "trechos_emulados_RVA": [
                    "driver 4C493 até o destino da tabela",
                    "worker 694D–6965",
                    "worker 69F8–6AA8",
                ],
                "substituicoes": [
                    "GetUInt8 lê página C1 sintética",
                    "memmove copia a cadeia dentro do emulador",
                ],
                "ligacao_com_SCANDump": family_link,
                "casos": runs,
                "configuracoes": evidence,
                "limites": "A família HD Ultra foi vinculada a TopWing42 pelo código. A página de consulta é simulada. Só o valor de família do primeiro caso usa os perfis de diagnóstico, quando fornecidos. Os dois últimos casos são controles sintéticos. Não houve reconhecimento da folha, sessão do assistente ou escrita no scanner neste teste.",
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "."))
