#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
sbp2_login_manual.py - login SBP-2 "a mao" no HP Designjet 815mfp (Contex GB67M,
placa IMDB com TI TSB43AA82) a partir do Linux, sem o driver firewire-sbp2.

POR QUE ESTE SCRIPT EXISTE
  O driver do kernel (firewire-sbp2) guarda o ORB de login em memoria fisica (DMA)
  e o controlador OHCI responde sozinho quando o scanner le esse ORB. Por isso o
  dmesg nao mostra se o scanner chegou a buscar o ORB. Aqui o ORB fica numa faixa
  de enderecos alocada pelo /dev/fw* (FW_CDEV_IOC_ALLOCATE). Toda leitura e toda
  escrita que o scanner fizer nessa faixa chega a este programa e e registrada com
  horario. Assim se ve, passo a passo:
    1. o ack/rcode da nossa escrita no management agent (FFFF F001 0000);
    2. se o scanner buscou o ORB (leitura em bloco na nossa faixa);
    3. se o scanner escreveu a resposta de login (12 bytes);
    4. se o scanner escreveu o bloco de status (8 bytes) e com qual codigo.
  As leituras do EUI-64 do PC (FFFF F000 040C e 0410) o OHCI responde sozinho e
  nao aparecem aqui; no console J12 (sci=3) elas aparecem como "SBP LOGIN ... EUI64".

MODOS (do mais seguro para o menos seguro)
  (sem opcao)       SO LEITURA. Lista os nos FireWire pelo sysfs, mostra a Config
                    ROM em cache do kernel (GUID mascarado) e faz 3 leituras de
                    quadlet na Config ROM do scanner (o que todo PC ja faz ao
                    enumerar). Mostra o ORB que SERIA enviado. Nao escreve nada.
  --sem-barramento  Ainda mais seguro: nem as 3 leituras faz. So sysfs e cache.
  --query-logins --confirmo
                    Envia um ORB de gerenciamento QUERY LOGINS (funcao 1). Nao cria
                    login. O firmware nao le o EUI-64 do PC nessa funcao, entao este
                    teste exercita escrita -> busca do ORB -> status sem a etapa
                    GET_EUI64 (ver analysis/links/03, secao 4.3).
  --login --confirmo
                    Envia o ORB de LOGIN (funcao 0, LUN 0). Se der certo, faz LOGOUT
                    (funcao 7) logo depois, a menos que --manter-login seja dado.
  --login --inquiry --confirmo
                    Depois do login, manda um ORB de comando com INQUIRY (0x12, 36
                    bytes, so leitura) para o command agent devolvido no login.

O QUE ISTO NAO FAZ
  - Nao grava nada na flash/PMB do scanner. LOGIN, QUERY LOGINS, LOGOUT e INQUIRY
    so mexem em estado volatil do chip e do firmware (o mesmo que o Windows tenta).
  - Nao manda nenhum comando SCSI que grave (nada de WRITE BUFFER, SEND, SET WINDOW).
  - Nao usa escrita fisica/DMA remoto. Nao muda nada no PHY.

PRE-REQUISITOS (Linux com FireWire, ex.: iMac com DVD/pendrive Ubuntu)
  sudo modprobe -r firewire_sbp2      # o driver do kernel nao pode logar junto
  ls -l /dev/fw*                      # fw0 costuma ser o proprio PC
  sudo python3 sbp2_login_manual.py   # modo so leitura
  Deixar o console J12 gravando (picocom -g arquivo) durante o teste e anotar a
  hora: as linhas daqui tem horario com milissegundos para casar com o console.
  Opcional (kernel ate 6.16, conferido): echo 1 | sudo tee
  /sys/module/firewire_ohci/parameters/debug  -> o dmesg passa a listar cada pacote
  enviado/recebido pelo PC com o ack ("AT ack_complete", "AT ack_busy_X" ...).

PRIVACIDADE
  O GUID (EUI-64) do scanner esta nos quadlets 3 e 4 da Config ROM. Este script
  mascara esses campos em tudo o que imprime. Nao publicar logs sem conferir.

Escrito em 8/dez/2026 sem hardware FireWire no ambiente de desenvolvimento: as
estruturas seguem include/uapi/linux/firewire-cdev.h (ABI 4) e drivers/firewire/
sbp2.c do Linux. "--autoteste" confere so a parte offline (montagem de ORB e
decodificacao de status). Nao foi rodado contra o scanner.
"""

import argparse
import ctypes
import datetime
import errno
import fcntl
import glob
import os
import select
import struct
import sys
import time

# ---------------------------------------------------------------------------
# 1. Constantes do IEEE 1394 / firewire-cdev (fonte: include/uapi/linux/
#    firewire-cdev.h e firewire-constants.h do Linux)
# ---------------------------------------------------------------------------

TCODE_WRITE_QUADLET_REQUEST = 0x0
TCODE_WRITE_BLOCK_REQUEST = 0x1
TCODE_READ_QUADLET_REQUEST = 0x4
TCODE_READ_BLOCK_REQUEST = 0x5
TCODE_NOMES = {0x0: "escrita quadlet", 0x1: "escrita bloco",
               0x4: "leitura quadlet", 0x5: "leitura bloco"}

RCODE_COMPLETE = 0x00
RCODE_TYPE_ERROR = 0x06
RCODE_ADDRESS_ERROR = 0x07
# Codigos "do Linux" (juju) que traduzem acks e falhas locais em rcode:
RCODE_NOMES = {
    0x00: "complete (ack_complete ou resposta OK)",
    0x04: "conflict error",
    0x05: "data error (ack_data_error: CRC dos dados)",
    0x06: "type error (ack_type_error ou resposta type_error)",
    0x07: "address error (endereco nao existe no destino)",
    0x10: "send error (o OHCI nao conseguiu transmitir)",
    0x11: "cancelled/timeout (ack_pending e a resposta nunca veio)",
    0x12: "busy (ack_busy_* mesmo depois das retentativas do OHCI)",
    0x13: "generation (houve bus reset; pedido descartado)",
    0x14: "no ack (ninguem confirmou o pacote)",
}

FW_CDEV_EVENT_BUS_RESET = 0x00
FW_CDEV_EVENT_RESPONSE = 0x01
FW_CDEV_EVENT_REQUEST2 = 0x06
ABI_VERSION = 4          # pedimos ABI 4: eventos REQUEST2 e RESPONSE (sem tstamp)

CSR_BASE = 0xFFFFF0000000
CONFIG_ROM_BASE = CSR_BASE + 0x400

# Faixa "high memory" do firewire-core: acima de 4 GiB, abaixo de FFFF E000 0000.
# Enderecos ai NAO sao respondidos por DMA fisico: vao para o software (nos).
REGIAO_INICIO = 0x0001_0000_0000
REGIAO_FIM = 0xFFFF_E000_0000
REGIAO_TAM = 0x1000

# Leiaute da nossa "memoria" de 4 KiB
OFS_MGMT_ORB = 0x000     # ORB de gerenciamento (32 bytes)
OFS_RESPOSTA = 0x100     # resposta de login / query logins (ate 64 bytes)
OFS_STATUS = 0x200       # status FIFO (8 a 32 bytes por escrita)
OFS_CMD_ORB = 0x300      # ORB de comando (32 bytes)
OFS_DADOS = 0x400        # buffer de dados do INQUIRY (64 bytes)

# Funcoes de ORB de gerenciamento (SBP-2; tabela confere com o firmware,
# analysis/links/03 secao 4.3, passo 4)
FUNC_LOGIN, FUNC_QUERY_LOGINS, FUNC_LOGOUT = 0, 1, 7

SBP_STATUS = {
    0x0: "sem informacao adicional (OK)",
    0x1: "tipo de pedido nao suportado",
    0x2: "velocidade nao suportada",
    0x3: "tamanho de pagina nao suportado",
    0x4: "acesso negado",
    0x5: "LUN nao suportada",
    0x6: "max_payload pequeno demais",
    0x8: "recursos indisponiveis (outro iniciador ja logado)",
    0x9: "funcao rejeitada",
    0xA: "login_ID nao reconhecido",
    0xB: "dummy ORB completado",
    0xC: "pedido abortado",
    0xFF: "erro nao especificado",
}
RESP_NOMES = {0: "request complete", 1: "transport failure",
              2: "illegal request", 3: "vendor dependent"}

# ---------------------------------------------------------------------------
# 2. Estruturas de ioctl. ctypes usa o alinhamento nativo, entao o tamanho
#    confere com o kernel tanto em i386 (u64 alinhado a 4) quanto em x86_64.
# ---------------------------------------------------------------------------

class GetInfo(ctypes.Structure):
    _fields_ = [("version", ctypes.c_uint32), ("rom_length", ctypes.c_uint32),
                ("rom", ctypes.c_uint64), ("bus_reset", ctypes.c_uint64),
                ("bus_reset_closure", ctypes.c_uint64), ("card", ctypes.c_uint32)]


class SendRequest(ctypes.Structure):
    _fields_ = [("tcode", ctypes.c_uint32), ("length", ctypes.c_uint32),
                ("offset", ctypes.c_uint64), ("closure", ctypes.c_uint64),
                ("data", ctypes.c_uint64), ("generation", ctypes.c_uint32)]


class SendResponse(ctypes.Structure):
    _fields_ = [("rcode", ctypes.c_uint32), ("length", ctypes.c_uint32),
                ("data", ctypes.c_uint64), ("handle", ctypes.c_uint32)]


class Allocate(ctypes.Structure):
    _fields_ = [("offset", ctypes.c_uint64), ("closure", ctypes.c_uint64),
                ("length", ctypes.c_uint32), ("handle", ctypes.c_uint32),
                ("region_end", ctypes.c_uint64)]


class BusReset(ctypes.Structure):
    _fields_ = [("closure", ctypes.c_uint64), ("type", ctypes.c_uint32),
                ("node_id", ctypes.c_uint32), ("local_node_id", ctypes.c_uint32),
                ("bm_node_id", ctypes.c_uint32), ("irm_node_id", ctypes.c_uint32),
                ("root_node_id", ctypes.c_uint32), ("generation", ctypes.c_uint32)]


def _ioc(direcao, nr, estrutura):
    # _IOC do Linux (x86): dir<<30 | tamanho<<16 | tipo<<8 | nr ; tipo = '#'
    return (direcao << 30) | (ctypes.sizeof(estrutura) << 16) | (ord('#') << 8) | nr


_W, _R = 1, 2
IOC_GET_INFO = _ioc(_W | _R, 0x00, GetInfo)
IOC_SEND_REQUEST = _ioc(_W, 0x01, SendRequest)
IOC_ALLOCATE = _ioc(_W | _R, 0x02, Allocate)
IOC_SEND_RESPONSE = _ioc(_W, 0x04, SendResponse)

# ---------------------------------------------------------------------------
# 3. Utilidades
# ---------------------------------------------------------------------------

T0 = time.monotonic()
LOG = None


def log(msg):
    """Imprime com hora de parede (para casar com o console J12) e tempo relativo."""
    agora = datetime.datetime.now().strftime("%H:%M:%S.%f")[:-3]
    linha = "%s +%7.3fs  %s" % (agora, time.monotonic() - T0, msg)
    print(linha, flush=True)
    if LOG:
        LOG.write(linha + "\n")
        LOG.flush()


def hexa(b):
    return " ".join("%02x" % x for x in b)


def rcode_txt(r):
    return "0x%02x = %s" % (r, RCODE_NOMES.get(r, "desconhecido"))


def mascarar_rom(quads):
    """Copia da ROM com o GUID (quadlets 3 e 4 do bus info block) mascarado."""
    q = list(quads)
    for i in (3, 4):
        if i < len(q):
            q[i] = None
    return q


# ---------------------------------------------------------------------------
# 4. Config ROM: so o necessario para achar o management agent
# ---------------------------------------------------------------------------

def ler_diretorio(rom, inicio):
    """Le um diretorio IEEE 1212 a partir do indice 'inicio' (quadlet de cabecalho)."""
    if inicio >= len(rom):
        return []
    n = rom[inicio] >> 16
    entradas = []
    for i in range(1, n + 1):
        if inicio + i >= len(rom):
            break
        q = rom[inicio + i]
        entradas.append((inicio + i, q >> 24, q & 0xFFFFFF))
    return entradas


def analisar_rom(rom):
    """Devolve dict com os campos SBP-2 da primeira unidade 0x00609E."""
    info = {}
    if not rom:
        return info
    info_len = rom[0] >> 24
    info["bus_options"] = rom[2] if len(rom) > 2 else None
    raiz = 1 + info_len
    for idx, chave, valor in ler_diretorio(rom, raiz):
        if chave == 0xD1:                         # diretorio de unidade
            unidade = ler_diretorio(rom, idx + valor)
            campos = {k: v for _, k, v in unidade}
            if campos.get(0x12) == 0x00609E:
                info["unit_spec"] = campos.get(0x12)
                info["unit_sw"] = campos.get(0x13)
                info["command_set"] = campos.get(0x39)
                info["mgmt_agent_quadlets"] = campos.get(0x54)
                info["unit_char"] = campos.get(0x3A)
                info["lun"] = campos.get(0x14)
                break
    if info.get("mgmt_agent_quadlets") is not None:
        info["mgmt_agent"] = CSR_BASE + 4 * info["mgmt_agent_quadlets"]
    uc = info.get("unit_char")
    if uc is not None:
        info["mgt_orb_timeout_ms"] = ((uc >> 8) & 0xFF) * 500   # sbp2.c, ~linha 1047
        info["orb_size_quadlets"] = uc & 0xFF
    return info


# ---------------------------------------------------------------------------
# 5. Montagem de ORBs (SBP-2). Os bytes vao na ordem do barramento (big-endian).
# ---------------------------------------------------------------------------

def ponteiro(node_id, endereco48):
    """Endereco SBP-2 de 64 bits: node_ID(16) | offset_hi(16) | offset_lo(32)."""
    return struct.pack(">II", ((node_id & 0xFFFF) << 16) | ((endereco48 >> 32) & 0xFFFF),
                       endereco48 & 0xFFFFFFFF)


def orb_gerenciamento(funcao, lun_ou_login_id, node_resp, end_resposta, tam_resposta,
                      end_status, reconnect=0, exclusivo=False):
    """
    ORB de gerenciamento de 32 bytes, mesmo leiaute de struct sbp2_management_orb
    (drivers/firewire/sbp2.c): password(8) | resposta(8) | misc(4) | length(4) | status_fifo(8)
      misc = notify(bit31) | exclusive(bit28) | reconnect(bits 20-23) | funcao(16-19) | LUN(0-15)
    """
    misc = (1 << 31) | ((funcao & 0xF) << 16) | (lun_ou_login_id & 0xFFFF)
    if funcao == FUNC_LOGIN:
        misc |= (reconnect & 0xF) << 20
        if exclusivo:
            misc |= 1 << 28
    senha = b"\x00" * 8
    resp = ponteiro(node_resp, end_resposta) if tam_resposta else b"\x00" * 8
    length = struct.pack(">I", tam_resposta & 0xFFFF)   # password_length = 0
    return senha + resp + struct.pack(">I", misc) + length + ponteiro(node_resp, end_status)


def orb_inquiry(node_id, end_dados, tam=36, max_payload=4):
    """
    ORB de comando de 32 bytes com CDB de INQUIRY (so leitura).
      next_ORB = nulo (bit 31 do primeiro quadlet), data_descriptor = buffer,
      misc = notify | max_payload | direcao (alvo escreve no PC) | velocidade S100 | data_size
    O firmware le 11 quadlets do CRF e 12 bytes de CDB (analysis/links/03, 4.4).
    """
    nulo = struct.pack(">II", 0x80000000, 0)
    misc = (1 << 31) | ((max_payload & 0xF) << 20) | (1 << 27) | (0 << 24) | (tam & 0xFFFF)
    cdb = bytes([0x12, 0, 0, 0, tam, 0]) + b"\x00" * 6
    return nulo + ponteiro(node_id, end_dados) + struct.pack(">I", misc) + cdb


def decodificar_status(b):
    """Decodifica um bloco de status SBP-2 (8 a 32 bytes, ordem do barramento)."""
    if len(b) < 8:
        return "bloco curto demais (%d bytes)" % len(b)
    q0, orb_lo = struct.unpack_from(">II", b, 0)
    src, resp = (q0 >> 30) & 3, (q0 >> 28) & 3
    dead, ln = (q0 >> 27) & 1, (q0 >> 24) & 7
    sbp = (q0 >> 16) & 0xFF
    orb = ((q0 & 0xFFFF) << 32) | orb_lo
    txt = ("src=%d resp=%d (%s) dead=%d len=%d sbp_status=0x%02x (%s) ORB=%012x"
           % (src, resp, RESP_NOMES[resp], dead, ln, sbp,
              SBP_STATUS.get(sbp, "reservado"), orb))
    if len(b) >= 12:
        sfmt, st = b[8] >> 6, b[8] & 0x3F
        txt += " | SCSI: sfmt=%d status=0x%02x chave=0x%x ASC=0x%02x ASCQ=0x%02x" % (
            sfmt, st, b[9] & 0xF, b[10], b[11])
    return txt


# ---------------------------------------------------------------------------
# 6. Acesso ao /dev/fw*
# ---------------------------------------------------------------------------

def listar_nos():
    nos = []
    for caminho in sorted(glob.glob("/sys/bus/firewire/devices/fw*")):
        nome = os.path.basename(caminho)
        if "." in nome:          # fwN.M sao unidades, nao nos
            continue

        def ler(arq):
            try:
                with open(os.path.join(caminho, arq)) as f:
                    return f.read().strip()
            except OSError:
                return ""
        nos.append({"dev": "/dev/" + nome, "local": ler("is_local"),
                    "vendor": ler("vendor_name"), "model": ler("model_name"),
                    "units": ler("units")})
    return nos


class Fw:
    def __init__(self, dev):
        self.fd = os.open(dev, os.O_RDWR)
        self.rom_buf = (ctypes.c_uint32 * 256)()
        self.br = BusReset()
        gi = GetInfo(version=ABI_VERSION, rom_length=1024,
                     rom=ctypes.addressof(self.rom_buf),
                     bus_reset=ctypes.addressof(self.br), bus_reset_closure=0)
        fcntl.ioctl(self.fd, IOC_GET_INFO, gi)
        self.abi = gi.version
        n = min(gi.rom_length, 1024) // 4
        self.rom = [self.rom_buf[i] for i in range(n)]   # ordem da CPU (o kernel ja converteu)
        self.geracao = self.br.generation
        self.no_local = self.br.local_node_id & 0xFFFF
        self.no_alvo = self.br.node_id & 0xFFFF
        self._fecho = 1
        self._mantidos = {}          # buffers que o kernel le depois do ioctl

    def alocar(self):
        a = Allocate(offset=REGIAO_INICIO, closure=0xCA, length=REGIAO_TAM,
                     region_end=REGIAO_FIM)
        fcntl.ioctl(self.fd, IOC_ALLOCATE, a)
        return a.offset

    def pedir(self, tcode, endereco, dados=b"", tamanho=None):
        """Envia um pedido assincrono; devolve o 'closure' para casar com a resposta."""
        buf = ctypes.create_string_buffer(dados if dados else b"\x00" * (tamanho or 4))
        fecho = self._fecho
        self._fecho += 1
        self._mantidos[fecho] = buf
        sr = SendRequest(tcode=tcode, length=len(dados) if dados else (tamanho or 4),
                         offset=endereco, closure=fecho, data=ctypes.addressof(buf),
                         generation=self.geracao)
        fcntl.ioctl(self.fd, IOC_SEND_REQUEST, sr)
        return fecho

    def responder(self, handle, rcode, dados=b""):
        buf = ctypes.create_string_buffer(dados) if dados else None
        sr = SendResponse(rcode=rcode, length=len(dados),
                          data=ctypes.addressof(buf) if buf else 0, handle=handle)
        fcntl.ioctl(self.fd, IOC_SEND_RESPONSE, sr)

    def evento(self, timeout_s):
        """Le um evento (o kernel entrega um por read). None se o tempo acabar."""
        r, _, _ = select.select([self.fd], [], [], max(0.0, timeout_s))
        if not r:
            return None
        b = os.read(self.fd, 8192)
        _, tipo = struct.unpack_from("=QI", b, 0)
        if tipo == FW_CDEV_EVENT_BUS_RESET:
            campos = struct.unpack_from("=QIIIIIII", b, 0)
            return {"tipo": "bus_reset", "node_id": campos[2] & 0xFFFF,
                    "local": campos[3] & 0xFFFF, "raiz": campos[6] & 0xFFFF,
                    "geracao": campos[7]}
        if tipo == FW_CDEV_EVENT_RESPONSE:
            fecho, _, rcode, ln = struct.unpack_from("=QIII", b, 0)
            self._mantidos.pop(fecho, None)
            return {"tipo": "resposta", "fecho": fecho, "rcode": rcode,
                    "dados": b[20:20 + ln]}
        if tipo == FW_CDEV_EVENT_REQUEST2:
            _, _, tcode = struct.unpack_from("=QII", b, 0)
            (ofs,) = struct.unpack_from("=Q", b, 16)
            src, dst, card, ger, handle, ln = struct.unpack_from("=IIIIII", b, 24)
            return {"tipo": "pedido", "tcode": tcode, "offset": ofs, "origem": src & 0xFFFF,
                    "geracao": ger, "handle": handle, "tamanho": ln, "dados": b[48:48 + ln]}
        return {"tipo": "outro", "codigo": tipo}


# ---------------------------------------------------------------------------
# 7. A sessao de teste: emula a memoria do PC e acompanha o que o scanner faz
# ---------------------------------------------------------------------------

class Sessao:
    def __init__(self, fw, base):
        self.fw = fw
        self.base = base
        self.mem = bytearray(REGIAO_TAM)
        self.eventos = []          # (rotulo, detalhe) para o resumo final
        self.bus_resets = 0

    def anotar(self, rotulo, detalhe=""):
        self.eventos.append((rotulo, detalhe))

    def tratar_pedido(self, e):
        """Responde a um pedido do scanner dentro da nossa faixa (obrigatorio responder)."""
        rel = e["offset"] - self.base
        nome = TCODE_NOMES.get(e["tcode"], "tcode 0x%x" % e["tcode"])
        if rel < 0 or rel + max(e["tamanho"], 4) > REGIAO_TAM:
            self.fw.responder(e["handle"], RCODE_ADDRESS_ERROR)
            log("  pedido fora da faixa: %s em %012x -> address error" % (nome, e["offset"]))
            return
        if e["tcode"] in (TCODE_READ_QUADLET_REQUEST, TCODE_READ_BLOCK_REQUEST):
            n = 4 if e["tcode"] == TCODE_READ_QUADLET_REQUEST else e["tamanho"]
            self.fw.responder(e["handle"], RCODE_COMPLETE, bytes(self.mem[rel:rel + n]))
            area = self.area(rel)
            log("  <- scanner (no %04x) LEU %d bytes de +0x%03x [%s]" % (e["origem"], n, rel, area))
            self.anotar("leu " + area, "%d bytes" % n)
        elif e["tcode"] in (TCODE_WRITE_QUADLET_REQUEST, TCODE_WRITE_BLOCK_REQUEST):
            d = e["dados"]
            self.mem[rel:rel + len(d)] = d
            self.fw.responder(e["handle"], RCODE_COMPLETE)
            area = self.area(rel)
            log("  <- scanner (no %04x) ESCREVEU %d bytes em +0x%03x [%s]: %s"
                % (e["origem"], len(d), rel, area, hexa(d)))
            if area == "status FIFO":
                log("     status: " + decodificar_status(d))
            self.anotar("escreveu " + area, hexa(d))
        else:
            self.fw.responder(e["handle"], RCODE_TYPE_ERROR)
            log("  <- pedido inesperado (%s) -> type error" % nome)

    def area(self, rel):
        if rel < OFS_RESPOSTA:
            return "ORB de gerenciamento"
        if rel < OFS_STATUS:
            return "resposta de login/query"
        if rel < OFS_CMD_ORB:
            return "status FIFO"
        if rel < OFS_DADOS:
            return "ORB de comando"
        return "dados"

    def esperar(self, segundos, ate_status=True, fecho_escrita=None):
        """
        Processa eventos ate chegar um status novo (ou o tempo acabar).
        Devolve (rcode_da_escrita, bytes_do_status ou None).
        """
        limite = time.monotonic() + segundos
        rcode = None
        self.mem[OFS_STATUS:OFS_STATUS + 32] = b"\x00" * 32
        while time.monotonic() < limite:
            e = self.fw.evento(limite - time.monotonic())
            if e is None:
                break
            if e["tipo"] == "resposta" and e["fecho"] == fecho_escrita:
                rcode = e["rcode"]
                log("  ack/rcode da nossa escrita: " + rcode_txt(rcode))
                self.anotar("rcode escrita", rcode_txt(rcode))
                if rcode != RCODE_COMPLETE:
                    return rcode, None
            elif e["tipo"] == "pedido":
                self.tratar_pedido(e)
                if ate_status and self.area(e["offset"] - self.base) == "status FIFO":
                    return rcode, bytes(self.mem[OFS_STATUS:OFS_STATUS + max(8, e["tamanho"])])
            elif e["tipo"] == "bus_reset":
                self.bus_resets += 1
                self.fw.geracao = e["geracao"]
                log("  ** BUS RESET durante o teste: geracao %d, no local %04x, raiz %04x"
                    % (e["geracao"], e["local"], e["raiz"]))
                self.anotar("bus reset", "geracao %d" % e["geracao"])
        return rcode, None


def enviar_gerenciamento(s, agente, funcao, lun_ou_id, tam_resp, timeout_s, node_ptr):
    orb = orb_gerenciamento(funcao, lun_ou_id, node_ptr, s.base + OFS_RESPOSTA, tam_resp,
                            s.base + OFS_STATUS)
    s.mem[OFS_MGMT_ORB:OFS_MGMT_ORB + 32] = orb
    s.mem[OFS_RESPOSTA:OFS_RESPOSTA + 64] = b"\x00" * 64
    log("ORB (%d bytes) em %012x: %s" % (len(orb), s.base + OFS_MGMT_ORB, hexa(orb)))
    # A escrita no management agent e um bloco de 8 bytes com o endereco do ORB,
    # exatamente como sbp2_send_orb() do Linux (TCODE_WRITE_BLOCK_REQUEST, 8 bytes).
    ptr = ponteiro(node_ptr, s.base + OFS_MGMT_ORB)
    log("-> escrevendo 8 bytes em %012x (management agent): %s" % (agente, hexa(ptr)))
    fecho = s.fw.pedir(TCODE_WRITE_BLOCK_REQUEST, agente, ptr)
    return s.esperar(timeout_s, fecho_escrita=fecho)


def modo_leitura(fw, info, sem_barramento):
    q = mascarar_rom(fw.rom)
    log("Config ROM em cache do kernel (%d quadlets; GUID mascarado):" % len(q))
    for i in range(0, len(q), 4):
        linha = " ".join("--------" if x is None else "%08x" % x for x in q[i:i + 4])
        log("  [%02x] %s" % (i * 4, linha))
    esperado = {"unit_spec": 0x00609E, "unit_sw": 0x010483, "command_set": 0x0104D8,
                "mgmt_agent_quadlets": 0x004000, "unit_char": 0x000A08, "lun": 0x060000}
    for k, v in esperado.items():
        lido = info.get(k)
        log("  %-20s lido=%s esperado=%06x %s" % (
            k, "%06x" % lido if lido is not None else "ausente", v,
            "OK" if lido == v else "<-- DIFERENTE"))
    if info.get("bus_options") is not None:
        bo = info["bus_options"]
        log("  bus options %08x: max_rec=%d max_ROM=%d link_spd=%d" % (
            bo, (bo >> 12) & 0xF, (bo >> 8) & 0x3, bo & 0x7))
    if sem_barramento:
        return
    log("Leituras de quadlet na Config ROM do scanner (so leitura, sem GUID):")
    for ofs in (0x400, 0x404, 0x408):
        fecho = fw.pedir(TCODE_READ_QUADLET_REQUEST, CSR_BASE + ofs, tamanho=4)
        fim = time.monotonic() + 2
        while time.monotonic() < fim:
            e = fw.evento(fim - time.monotonic())
            if e and e["tipo"] == "resposta" and e["fecho"] == fecho:
                log("  FFFF F000 %04x -> %s, dados %s" % (ofs, rcode_txt(e["rcode"]),
                                                       hexa(e["dados"])))
                break
            if e and e["tipo"] == "bus_reset":
                log("  ** bus reset (geracao %d)" % e["geracao"])
                fw.geracao = e["geracao"]
        else:
            log("  FFFF F000 %04x -> sem resposta em 2 s" % ofs)


def resumo(s, etapa, rcode, status):
    log("=" * 70)
    log("RESUMO %s:" % etapa)
    leu_orb = any(r.startswith("leu ORB") for r, _ in s.eventos)
    if status is not None:
        log("  status recebido: " + decodificar_status(status))
        if rcode is None:
            log("  (o status chegou antes do evento de ack da nossa escrita; normal)")
    elif rcode is None:
        log("  nenhuma resposta a nossa escrita (nem ack). Ver tabela, linha 'sem resposta'.")
    elif rcode != RCODE_COMPLETE:
        log("  a escrita no agente falhou: %s" % rcode_txt(rcode))
    elif not leu_orb:
        log("  escrita aceita (ack_complete), mas o scanner NAO buscou o ORB.")
    else:
        log("  o scanner buscou o ORB, mas nao escreveu status no prazo.")
    if s.bus_resets:
        log("  houve %d bus reset(s) durante a etapa." % s.bus_resets)
    log("=" * 70)


# ---------------------------------------------------------------------------
# 8. Autoteste offline (nao abre /dev/fw*)
# ---------------------------------------------------------------------------

def autoteste():
    base = 0x0001_0000_0000
    orb = orb_gerenciamento(FUNC_LOGIN, 0, 0xFFC1, base + OFS_RESPOSTA, 16, base + OFS_STATUS)
    assert len(orb) == 32
    assert orb[16:20] == bytes.fromhex("80000000"), orb[16:20].hex()     # notify, login, LUN 0
    assert orb[8:16] == bytes.fromhex("ffc1000100000100"), orb[8:16].hex()
    assert orb[20:24] == bytes.fromhex("00000010")
    assert orb[24:32] == bytes.fromhex("ffc1000100000200")
    q = orb_gerenciamento(FUNC_QUERY_LOGINS, 0, 0, base, 32, base + 0x200)
    assert q[16:20] == bytes.fromhex("80010000")
    lo = orb_gerenciamento(FUNC_LOGOUT, 0, 0, base, 0, base + 0x200)
    assert lo[16:20] == bytes.fromhex("80070000") and lo[8:16] == b"\x00" * 8
    c = orb_inquiry(0xFFC1, base + OFS_DADOS)
    assert len(c) == 32 and c[20] == 0x12 and c[24] == 36
    # status que o firmware monta num LOGIN aceito: ((0x4100|0)<<16)|ORB_hi, ORB_lo
    st = struct.pack(">II", (0x4100 << 16) | 0x0001, 0x00000000)
    t = decodificar_status(st)
    assert "src=1 resp=0" in t and "sbp_status=0x00" in t, t
    st8 = struct.pack(">II", ((0x4100 | 8) << 16), 0)
    assert "recursos indisponiveis" in decodificar_status(st8)
    rom = [0x0420EBE1, 0x31333934, 0x00FF2000, 0, 0,
           0x0004AAAA, 0x030008C3, 0x8100000E, 0x0C0083C0, 0xD1000001,
           0x000ABBBB, 0x1200609E, 0x13010483, 0x3800609E, 0x390104D8,
           0x54004000, 0x3A000A08, 0x3D000004, 0x14060000, 0x17000025, 0x81000006]
    i = analisar_rom(rom)
    assert i["mgmt_agent"] == 0xFFFFF0010000, hex(i["mgmt_agent"])
    assert i["mgt_orb_timeout_ms"] == 5000 and i["lun"] == 0x060000
    print("autoteste OK (tamanhos de ioctl nesta maquina: get_info=%d send_request=%d "
          "allocate=%d send_response=%d)" % (ctypes.sizeof(GetInfo), ctypes.sizeof(SendRequest),
                                             ctypes.sizeof(Allocate), ctypes.sizeof(SendResponse)))


# ---------------------------------------------------------------------------
# 9. Principal
# ---------------------------------------------------------------------------

def main():
    global LOG
    p = argparse.ArgumentParser(description="Login SBP-2 manual (so leitura por padrao).")
    p.add_argument("--dispositivo", help="/dev/fwN do scanner (padrao: o no com unidade 0x00609e)")
    p.add_argument("--sem-barramento", action="store_true", help="nao manda nem leituras")
    p.add_argument("--query-logins", action="store_true", help="ORB QUERY LOGINS (nao cria login)")
    p.add_argument("--login", action="store_true", help="ORB LOGIN (+ LOGOUT no fim)")
    p.add_argument("--inquiry", action="store_true", help="com --login: manda INQUIRY")
    p.add_argument("--manter-login", action="store_true", help="nao faz LOGOUT no fim")
    p.add_argument("--confirmo", action="store_true", help="exigido para qualquer escrita")
    p.add_argument("--ponteiro-node", choices=["local", "zero"], default="local",
                   help="node_ID nos ponteiros: 'local' (como o antigo ieee1394/sbp2) ou "
                        "'zero' (como o firewire-sbp2 atual)")
    p.add_argument("--timeout", type=float, default=0, help="segundos (padrao: ROM + 1 s)")
    p.add_argument("--log", help="grava tambem neste arquivo")
    p.add_argument("--autoteste", action="store_true", help="so testes offline")
    a = p.parse_args()

    if a.autoteste:
        autoteste()
        return 0
    escrever = a.query_logins or a.login
    if escrever and not a.confirmo:
        p.error("--query-logins/--login escrevem no management agent: repita com --confirmo")
    if a.inquiry and not a.login:
        p.error("--inquiry exige --login")
    if a.log:
        LOG = open(a.log, "a")

    if os.path.isdir("/sys/module/firewire_sbp2"):
        log("AVISO: o modulo firewire_sbp2 esta carregado. Ele loga sozinho e disputa o "
            "scanner. Rode 'sudo modprobe -r firewire_sbp2' antes de --login.")
        if escrever:
            return 2

    nos = listar_nos()
    if not nos:
        log("Nenhum no FireWire no sysfs. Controlador presente? (lspci | grep -i 1394)")
        return 1
    for n in nos:
        log("%s local=%s vendor='%s' model='%s' units='%s'" % (
            n["dev"], n["local"], n["vendor"], n["model"], n["units"]))
    dev = a.dispositivo
    if not dev:
        cand = [n for n in nos if "0x00609e" in n["units"].lower() and n["local"] != "1"]
        if not cand:
            log("Nenhum no remoto com unidade SBP-2 (0x00609e). Scanner ligado e no cabo?")
            return 1
        dev = cand[0]["dev"]
    log("Usando %s" % dev)

    try:
        fw = Fw(dev)
    except OSError as e:
        log("Falha ao abrir %s: %s (precisa de sudo?)" % (dev, e))
        return 1
    log("ABI do kernel=%d geracao=%d no local=%04x no do scanner=%04x" % (
        fw.abi, fw.geracao, fw.no_local, fw.no_alvo))
    info = analisar_rom(fw.rom)
    modo_leitura(fw, info, a.sem_barramento)

    agente = info.get("mgmt_agent")
    timeout = a.timeout or (info.get("mgt_orb_timeout_ms", 5000) / 1000.0 + 1.0)
    node_ptr = fw.no_local if a.ponteiro_node == "local" else 0
    if agente is None:
        log("Management agent nao encontrado na ROM; parando.")
        return 1

    if not escrever:
        demo = orb_gerenciamento(FUNC_LOGIN, 0, node_ptr, REGIAO_INICIO + OFS_RESPOSTA, 16,
                                 REGIAO_INICIO + OFS_STATUS)
        log("Modo so leitura. ORB de LOGIN que seria enviado (endereco ilustrativo): " + hexa(demo))
        log("Para testar: --query-logins --confirmo, depois --login --confirmo.")
        return 0

    try:
        base = fw.alocar()
    except OSError as e:
        log("FW_CDEV_IOC_ALLOCATE falhou: %s" % os.strerror(e.errno or errno.EIO))
        return 1
    log("Faixa alocada no PC: %012x .. %012x (respondida por este programa)"
        % (base, base + REGIAO_TAM - 1))
    s = Sessao(fw, base)

    if a.query_logins:
        log("--- QUERY LOGINS (funcao 1, LUN 0) ---")
        rc, st = enviar_gerenciamento(s, agente, FUNC_QUERY_LOGINS, 0, 64, timeout, node_ptr)
        log("  resposta do query: %s" % hexa(s.mem[OFS_RESPOSTA:OFS_RESPOSTA + 16]))
        log("  (bytes seguintes omitidos: podem conter EUI-64 de iniciador)")
        resumo(s, "QUERY LOGINS", rc, st)

    if a.login:
        s.eventos, s.bus_resets = [], 0
        log("--- LOGIN (funcao 0, LUN 0, reconnect=0, nao exclusivo) ---")
        rc, st = enviar_gerenciamento(s, agente, FUNC_LOGIN, 0, 16, timeout, node_ptr)
        resp = bytes(s.mem[OFS_RESPOSTA:OFS_RESPOSTA + 16])
        log("  resposta de login: %s" % hexa(resp))
        resumo(s, "LOGIN", rc, st)
        ok = st is not None and ((st[0] >> 4) & 3) == 0 and st[1] == 0
        if ok and resp[:4] != b"\x00" * 4:
            comprimento, login_id = struct.unpack_from(">HH", resp, 0)
            cmd_agent = ((struct.unpack_from(">I", resp, 4)[0] & 0xFFFF) << 32) | \
                struct.unpack_from(">I", resp, 8)[0]
            log("  login_ID=%d command_block_agent=%012x (firmware: FFFF F001 0040)"
                % (login_id, cmd_agent))
            if a.inquiry:
                s.eventos, s.bus_resets = [], 0
                cmd = orb_inquiry(node_ptr, base + OFS_DADOS)
                s.mem[OFS_CMD_ORB:OFS_CMD_ORB + 32] = cmd
                ptr = ponteiro(node_ptr, base + OFS_CMD_ORB)
                log("--- INQUIRY: escrevendo ORB_POINTER (%012x) ---" % (cmd_agent + 8))
                fecho = fw.pedir(TCODE_WRITE_BLOCK_REQUEST, cmd_agent + 8, ptr)
                rc2, st2 = s.esperar(timeout, fecho_escrita=fecho)
                dados = bytes(s.mem[OFS_DADOS:OFS_DADOS + 36])
                log("  INQUIRY: tipo=0x%02x vendor='%s' produto='%s'" % (
                    dados[0] & 0x1F, dados[8:16].decode("ascii", "replace"),
                    dados[16:32].decode("ascii", "replace")))
                resumo(s, "INQUIRY", rc2, st2)
            if not a.manter_login:
                s.eventos, s.bus_resets = [], 0
                log("--- LOGOUT (funcao 7, login_ID %d) ---" % login_id)
                rc3, st3 = enviar_gerenciamento(s, agente, FUNC_LOGOUT, login_id, 0, timeout,
                                                node_ptr)
                resumo(s, "LOGOUT", rc3, st3)
        elif ok:
            log("  status OK mas a resposta de login veio vazia: anotar e comparar com o console.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
