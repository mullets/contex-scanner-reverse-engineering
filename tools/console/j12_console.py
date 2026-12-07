#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
j12_console.py - console de serviço do HP Designjet 815mfp (Contex GB67M, placa SUCF01)
pelo conector J12, com log em arquivo e lista branca de comandos somente-leitura.

Uso rápido:
    python3 j12_console.py --listar-portas
    python3 j12_console.py COM5                      # só escuta (padrão), 115200 8N1
    python3 j12_console.py /dev/ttyUSB0 --baud 111607
    python3 j12_console.py /dev/cu.usbserial-XXXX --interativo

Regras de segurança embutidas (veja README.md):
  * O modo padrão é SÓ ESCUTA: o programa nunca escreve na porta.
  * No modo interativo, só saem comandos da lista branca (comandos_seguros.txt),
    exatamente como estão lá, sem argumentos extras.
  * Qualquer outro comando é recusado. Com --permitir-escrita ele pode sair, mas só
    depois de você digitar o texto de novo. Comandos conhecidos como de escrita,
    apagamento, calibração ou movimento pedem ainda a frase "BACKUP DUPLO FEITO".
  * Sempre bloqueados: linha vazia, bytes fora de ASCII imprimível (o byte 0xBD
    dispara um despejo de registradores no firmware) e linhas com mais de 60 caracteres.
  * Linhas que começam com algo que não é letra (dígito, + / * -) abrem o menu
    numérico de testes do firmware (motor, FPGA, FRAM...). Bloqueadas sem
    --permitir-escrita.

Fatos do firmware 6G_1094 usados aqui (endereços HEX = offset no arquivo + 0x20000):
  * Leitor de linha HEX 0x21638: a linha termina com CR (0x0D); BS (0x08) apaga;
    uma linha de comando só começa com letra A-Z/a-z; o texto vai ao despachante
    HEX 0x4F7AC, que casa o prefixo com a tabela de comandos.
  * Primeiro caractere dígito -> "Run test: " (0x217D0); '/', '*', '-' listam os
    testes (0x4FEAC, tabela VA 0x4CE314); '+' ou CR roda o teste escolhido (0x4FF9C).
  * Tratador de recepção HEX 0x204F8: o byte 0xBD dispara "Current CS:EIP:".
  * Taxa: divisor 7 -> cerca de 111607 baud, 3,1 % abaixo de 115200
    (analysis/links/05-boot-flash-reset-serial.md, seção 3.2).

Requer: Python 3.7+ e pyserial (pip install pyserial). Roda em Windows, macOS e Linux.
"""

import argparse
import datetime as _dt
import hashlib
import os
import platform
import re
import sys
import threading
import time

try:
    import serial
    import serial.tools.list_ports
except ImportError:  # deixa o --help e o py_compile funcionarem sem pyserial
    serial = None

VERSAO = "1.0 (05/dez/2026)"
TAXA_PADRAO = 115200
TAXA_REAL_PLACA = 111607          # 12,5 MHz / (16 x 7), relatório 05 seção 3.2
TERMINADOR = b"\r"                # FATO: leitor de linha HEX 0x21638 fecha a linha em 0x0D
TAMANHO_MAXIMO = 60               # buffer de linha do firmware: 64 bytes (rep stosd 16 dwords)
ATRASO_ENTRE_CARACTERES = 0.003   # segundos; o firmware ecoa cada caractere
OCIOSO_PARA_LINHA_PARCIAL = 0.4   # segundos sem dados -> grava a linha incompleta (ex.: prompt)
FRASE_BACKUP = "BACKUP DUPLO FEITO"

PASTA_DESTE_ARQUIVO = os.path.dirname(os.path.abspath(__file__))
LISTA_PADRAO = os.path.join(PASTA_DESTE_ARQUIVO, "comandos_seguros.txt")

# Linhas a destacar no log e na tela: (rótulo, expressão regular, sensível a maiúsculas?)
DESTAQUES = [
    ("ERROR", r"ERROR", True),
    ("INIT FALHOU", r"ini system failed to initialize", False),
    ("CBs found", r"CBs found", False),
    ("CBs missing", r"CBs missing", False),
    ("1394 chip", r"1394 chip", False),
    ("sci init", r"sci initializing", False),
    ("pfi1 bus reset", r"pfi1 bus reset", False),
    # extras úteis (fontes: 05 seção 1.5 / 3.2, 03 seção 6.1)
    ("REBOOT", r"REBOOTING|REQUESTING DOWNLOAD", True),
    ("DESPEJO CPU", r"Current CS:EIP", False),
    ("IM board NOT", r"IM board NOT", False),
    # relatório 59 (noite 2026-12-06): erros antigos recarregados da flash no boot
    ("ERROS ANTIGOS", r"Setting old errors", False),
    ("SEM ERROS", r"No errors detected", False),
    # relatório 57: linhas de identificação a conferir (esperado SUCF, KBD 1Bh, 1840, IMDB)
    ("HW SU", r"Hardware:\s*SU", False),
    ("CHAVES KBD", r"Switches:\s*KBD", False),
    ("SMART CARD", r"Smart card scanner type", False),
    # primeiro boot capturado (7/dez/2026, logs/console/2026-12-07-boot1.txt)
    ("FATAL pss", r"pss FATAL_ERROR", False),
    ("PROFILES INVALIDOS", r"profile FLASH values are not valid", False),
    ("BOOT SECTOR DESPROTEGIDO", r"FLASH boot sector is unprotected", False),
]

# Comandos conhecidos que gravam, apagam, calibram, movem ou reiniciam.
# PROIBIDOS até existir o backup duplo (backups/README.md).
# Fontes: analysis/pt-BR-raw/console.md (tabela e seção "Destrutivos"),
# analysis/links/04-cameras-image-path.md seção 7, analysis/links/06-falha-de-inicializacao.md.
# O casamento é por prefixo, como no firmware: "erase profiles agora" casa com "erase profiles".
PROIBIDOS = [
    # flash / SafeRam / parâmetros / identidade
    "erase parameter blocks", "erase profiles", "store calibration", "store max move speed",
    "delete saferam now", "reset stat", "reset all stat", "set sn", "born on",
    # calibração e ajuste
    "calibrate", "cbw", "adjust", "unadjust", "req adj", "default cam", "default csc",
    "load offset", "setwolf", "setextdac", "setfixedampgain", "setfixedampoffset",
    "avg lp norm", "avg lp ref", "stitch", "skipbasic", "lpdisp", "cam param", "adjmethod",
    # escrita direta em portas / memória / câmera
    "out reg", "outw reg", "outb cam", "cam out", "wp", "cam reset", "bank",
    # reinício, modos de teste, injeção de erro
    "reboot", "cold boot", "boot mode", "firmware", "selftest", "test mode", "set err",
    "oddeven start", "oddeven stop", "fail", "div0", "delete task", "powerdown",
    "lifetest", "lifetest2", "set hw test", "set emc test",
    # movimento de papel, motor, lâmpada, ventilador, solenoides
    "reload", "eject", "to end", "unload", "abs pos", "show dist", "motor start stop",
    "fr test", "blink light", "fan", "fantest", "set sol feed", "set sol gear", "warm",
    "start pop", "stop pop", "poff", "pon",
    # escritor de smart card (tabela alternativa)
    "cscw.", "read scanner type",
    # qualquer "set ..." muda configuração
    "set ",
]


# --------------------------------------------------------------------------- utilidades

def agora_txt():
    """Data e hora local com milissegundos, para cada linha do log."""
    t = _dt.datetime.now()
    return t.strftime("%Y-%m-%d %H:%M:%S.") + "%03d" % (t.microsecond // 1000)


def _junta_espacos(txt):
    """Tira espaços das pontas e junta espaços repetidos (o firmware separa por espaço)."""
    return re.sub(r" +", " ", txt.strip())


def texto_imprimivel(txt):
    return all(0x20 <= ord(c) <= 0x7E for c in txt)


def casa_prefixo(cmd, nome):
    """Mesma regra do despachante HEX 0x4F80C: nome inteiro, depois fim ou espaço."""
    c = cmd.lower()
    n = nome.lower()
    if n.endswith(" ") or n.endswith("."):
        return c.startswith(n)
    return c == n or c.startswith(n + " ")


def eh_proibido(cmd):
    return any(casa_prefixo(cmd, p) for p in PROIBIDOS)


def bytes_para_texto(dados):
    """Converte bytes recebidos em texto seguro: ASCII imprimível fica, o resto vira \\xNN."""
    partes = []
    for b in dados:
        if 0x20 <= b <= 0x7E or b == 0x09:
            partes.append(chr(b))
        else:
            partes.append("\\x%02X" % b)
    return "".join(partes)


# --------------------------------------------------------------------------- lista branca

class ErroLista(Exception):
    pass


def carregar_lista(caminho):
    """Lê comandos_seguros.txt. Formato: um comando por linha; '#' inicia comentário.

    Recusa a lista inteira se algum item for inseguro (proibido, não começa com letra,
    não imprimível, longo demais). Assim um erro de edição não libera um comando perigoso.
    Devolve (dict minúsculo->canônico, sha256 do arquivo).
    """
    with open(caminho, "rb") as f:
        bruto = f.read()
    sha = hashlib.sha256(bruto).hexdigest()
    lista = {}
    for num, linha in enumerate(bruto.decode("utf-8").splitlines(), 1):
        cmd = _junta_espacos(linha.split("#", 1)[0])
        if not cmd:
            continue
        motivo = None
        if not texto_imprimivel(cmd):
            motivo = "tem caractere fora de ASCII imprimível"
        elif not cmd[0].isalpha():
            motivo = "não começa com letra (abriria o menu numérico de testes)"
        elif len(cmd) > TAMANHO_MAXIMO:
            motivo = "mais de %d caracteres" % TAMANHO_MAXIMO
        elif eh_proibido(cmd):
            motivo = "está na lista de comandos PROIBIDOS deste programa"
        if motivo:
            raise ErroLista("%s, linha %d: '%s' %s" % (caminho, num, cmd, motivo))
        lista[cmd.lower()] = cmd
    if not lista:
        raise ErroLista("%s: nenhum comando na lista" % caminho)
    return lista, sha


# --------------------------------------------------------------------------- decisão

OK, RECUSADO, CONFIRMAR, CONFIRMAR_PROIBIDO = "ok", "recusado", "confirmar", "confirmar_proibido"


def avaliar_comando(texto, lista, permitir_escrita):
    """Decide o que fazer com um comando digitado.

    Devolve (decisão, texto_a_enviar, motivo).
    """
    cmd = _junta_espacos(texto or "")
    if not cmd:
        return RECUSADO, None, "linha vazia não é enviada (um CR sozinho vai ao menu de testes)"
    if not texto_imprimivel(cmd):
        return RECUSADO, None, "só ASCII imprimível é enviado (0xBD dispara despejo da CPU)"
    if len(cmd) > TAMANHO_MAXIMO:
        return RECUSADO, None, "mais de %d caracteres (buffer do firmware: 64)" % TAMANHO_MAXIMO
    if cmd.lower() in lista:
        return OK, lista[cmd.lower()], "na lista branca"
    if not permitir_escrita:
        if not cmd[0].isalpha():
            return RECUSADO, None, ("começa com '%s': abriria o menu numérico de testes do "
                                    "firmware (motor, FPGA, FRAM)" % cmd[0])
        return RECUSADO, None, ("fora da lista branca (comandos_seguros.txt); "
                                "argumentos extras também não são aceitos")
    if not cmd[0].isalpha() or eh_proibido(cmd):
        return CONFIRMAR_PROIBIDO, cmd, "PROIBIDO até o backup duplo"
    return CONFIRMAR, cmd, "fora da lista branca, efeito desconhecido"


# --------------------------------------------------------------------------- montagem de linhas

class MontadorDeLinhas:
    """Junta os pedaços recebidos em linhas. CR, LF e CR+LF fecham a linha."""

    def __init__(self):
        self.buf = bytearray()
        self.ultimo_cr = False
        self.total = 0
        self.estranhos = 0

    def alimentar(self, dados):
        linhas = []
        for b in dados:
            self.total += 1
            if b in (0x0D, 0x0A):
                if b == 0x0A and self.ultimo_cr:
                    self.ultimo_cr = False
                    continue
                self.ultimo_cr = (b == 0x0D)
                linhas.append(bytes(self.buf))
                self.buf.clear()
            else:
                self.ultimo_cr = False
                if not (0x20 <= b <= 0x7E or b == 0x09):
                    self.estranhos += 1
                self.buf.append(b)
        return linhas

    def esvaziar(self):
        """Devolve a linha incompleta (por exemplo um prompt sem fim de linha)."""
        if not self.buf:
            return None
        resto = bytes(self.buf)
        self.buf.clear()
        return resto

    def parece_embaralhado(self):
        return self.total >= 200 and self.estranhos > 0.2 * self.total


# --------------------------------------------------------------------------- saída: tela + log

class Saida:
    CORES = {"RX!": "\033[1;31m", "TX": "\033[1;36m", "NOTA": "\033[1;33m",
             "INFO": "\033[2m", "AVISO": "\033[1;35m"}
    FIM_COR = "\033[0m"

    def __init__(self, pasta, cor=True, tela=sys.stdout):
        os.makedirs(pasta, exist_ok=True)
        base = "j12_" + _dt.datetime.now().strftime("%Y-%m-%d_%H%M%S")
        caminho = os.path.join(pasta, base)
        n = 1
        while os.path.exists(caminho + ".log"):
            n += 1
            caminho = os.path.join(pasta, "%s_%d" % (base, n))
        self.caminho_log = caminho + ".log"
        self.caminho_bin = caminho + ".bin"
        self.log = open(self.caminho_log, "w", encoding="utf-8", newline="\n")
        self.bin = open(self.caminho_bin, "wb")
        self.cor = cor
        self.tela = tela
        self.trava = threading.Lock()
        self.contagem = {rot: 0 for rot, _, _ in DESTAQUES}
        self.linhas_rx = 0
        self.regex = [(rot, re.compile(rx, 0 if sens else re.IGNORECASE))
                      for rot, rx, sens in DESTAQUES]

    def destaques_de(self, texto):
        return [rot for rot, rx in self.regex if rx.search(texto)]

    def _escrever(self, tipo, texto, rotulos=None):
        marca = ("!! [" + ", ".join(rotulos) + "] ") if rotulos else ""
        linha = "%s %-5s %s%s" % (agora_txt(), tipo, marca, texto)
        with self.trava:
            self.log.write(linha + "\n")
            self.log.flush()
            chave = "RX!" if rotulos else tipo
            if self.cor and chave in self.CORES:
                txt = self.CORES[chave] + linha + self.FIM_COR
            else:
                txt = linha
            try:
                self.tela.write(txt + "\n")
                self.tela.flush()
            except UnicodeEncodeError:
                self.tela.write(txt.encode("ascii", "replace").decode() + "\n")

    def bruto(self, dados):
        with self.trava:
            self.bin.write(dados)
            self.bin.flush()

    def rx(self, dados, parcial=False):
        texto = bytes_para_texto(dados)
        rot = self.destaques_de(texto)
        for r in rot:
            self.contagem[r] += 1
        self.linhas_rx += 1
        self._escrever("RX", texto + (" <sem fim de linha>" if parcial else ""), rot)

    def tx(self, texto):
        self._escrever("TX", texto)

    def nota(self, texto):
        self._escrever("NOTA", texto)

    def info(self, texto):
        self._escrever("INFO", texto)

    def aviso(self, texto):
        self._escrever("AVISO", texto)

    def fechar(self):
        with self.trava:
            for f in (self.log, self.bin):
                try:
                    f.close()
                except Exception:
                    pass


# --------------------------------------------------------------------------- console

class Console:
    def __init__(self, porta, baud=TAXA_PADRAO, interativo=False, permitir_escrita=False,
                 caminho_lista=LISTA_PADRAO, pasta_log="logs_j12", cor=True,
                 fonte=None, obs=None, tela=sys.stdout, perguntar=None):
        self.porta = porta
        self.baud = baud
        self.interativo = interativo
        self.permitir_escrita = permitir_escrita and interativo
        self.caminho_lista = caminho_lista
        self.lista, self.sha_lista = ({}, None)
        if interativo:
            self.lista, self.sha_lista = carregar_lista(caminho_lista)
        self.saida = Saida(pasta_log, cor=cor, tela=tela)
        self.fonte = fonte
        self.obs = obs
        self.perguntar = perguntar or input
        self.ser = None
        self.parar = threading.Event()
        self.fio = None
        self.montador = MontadorDeLinhas()
        self.avisou_embaralhado = False
        self.inicio = None

    # ---- abertura

    def abrir(self):
        if serial is None:
            raise RuntimeError("pyserial não está instalado: pip install pyserial")
        s = serial.Serial()
        s.port = self.porta
        s.baudrate = self.baud
        s.bytesize = serial.EIGHTBITS
        s.parity = serial.PARITY_NONE
        s.stopbits = serial.STOPBITS_ONE
        s.timeout = 0.1
        s.write_timeout = 2
        s.xonxoff = False
        s.rtscts = False
        s.dsrdtr = False
        # DTR e RTS desligados: o J12 não tem esses sinais, e numa ponte ESP32
        # isso evita reiniciar a placa ao abrir a porta.
        s.dtr = False
        s.rts = False
        try:
            s.open()
        except (ValueError, serial.SerialException, OSError) as e:
            dica = ""
            if self.baud not in (TAXA_PADRAO,):
                dica = (" Talvez o adaptador ou o driver não aceite %d baud. Teste com 115200 "
                        "ou use um adaptador FTDI." % self.baud)
            raise RuntimeError("não consegui abrir %s a %d baud: %s.%s"
                               % (self.porta, self.baud, e, dica))
        self.ser = s
        self.inicio = time.time()
        self._cabecalho()

    def _cabecalho(self):
        sv = self.saida
        sv.info("j12_console %s | %s | Python %s | pyserial %s"
                % (VERSAO, platform.platform(), platform.python_version(),
                   getattr(serial, "__version__", "?")))
        sv.info("porta=%s taxa=%d 8N1 modo=%s%s"
                % (self.porta, self.baud,
                   "INTERATIVO" if self.interativo else "SÓ ESCUTA (nada é enviado)",
                   " +permitir-escrita" if self.permitir_escrita else ""))
        if self.interativo:
            sv.info("lista branca: %s (%d comandos, sha256 %s)"
                    % (self.caminho_lista, len(self.lista), self.sha_lista[:16]))
        if self.fonte:
            sv.nota("fonte usada: %s" % self.fonte)
        if self.obs:
            sv.nota("observação: %s" % self.obs)
        sv.info("log: %s | bruto: %s" % (sv.caminho_log, sv.caminho_bin))

    # ---- recepção

    def _ler(self):
        ultimo_dado = time.time()
        while not self.parar.is_set():
            try:
                n = self.ser.in_waiting
                dados = self.ser.read(n if n else 1)
            except (serial.SerialException, OSError) as e:
                self.saida.aviso("porta perdida: %s" % e)
                self.parar.set()
                break
            except TypeError:
                # pyserial pode levantar TypeError se a porta fechar no meio da leitura
                break
            if dados:
                ultimo_dado = time.time()
                self.saida.bruto(dados)
                for linha in self.montador.alimentar(dados):
                    self.saida.rx(linha)
                if (not self.avisou_embaralhado) and self.montador.parece_embaralhado():
                    self.avisou_embaralhado = True
                    self.saida.aviso("muitos bytes estranhos: taxa errada ou ligação ruim? "
                                     "Tente --baud %d (adaptador FTDI) e confira o GND."
                                     % TAXA_REAL_PLACA)
            elif time.time() - ultimo_dado > OCIOSO_PARA_LINHA_PARCIAL:
                resto = self.montador.esvaziar()
                if resto is not None:
                    self.saida.rx(resto, parcial=True)

    def iniciar_leitura(self):
        self.fio = threading.Thread(target=self._ler, name="leitor-j12", daemon=True)
        self.fio.start()

    # ---- envio (só no modo interativo)

    def _enviar_bruto(self, texto):
        if not self.interativo:
            raise RuntimeError("modo só escuta: envio bloqueado")
        dados = texto.encode("ascii")
        assert all(0x20 <= b <= 0x7E for b in dados) and 0xBD not in dados
        for b in dados:
            self.ser.write(bytes([b]))
            time.sleep(ATRASO_ENTRE_CARACTERES)
        self.ser.write(TERMINADOR)
        self.ser.flush()
        self.saida.tx(texto)

    def enviar(self, texto):
        """Avalia e, se permitido, envia. Devolve True se algo foi enviado."""
        if not self.interativo:
            self.saida.aviso("modo só escuta: nada é enviado. Use --interativo.")
            return False
        decisao, cmd, motivo = avaliar_comando(texto, self.lista, self.permitir_escrita)
        if decisao == RECUSADO:
            self.saida.aviso("RECUSADO '%s': %s" % (_junta_espacos(texto or ""), motivo))
            return False
        if decisao in (CONFIRMAR, CONFIRMAR_PROIBIDO):
            self.saida.aviso("'%s' %s." % (cmd, motivo))
            if decisao == CONFIRMAR_PROIBIDO:
                self.saida.aviso("Este comando grava, apaga, calibra, move ou reinicia. "
                                 "Só com backup duplo feito e conferido (backups/README.md).")
                frase = self.perguntar("Digite exatamente '%s' para continuar: " % FRASE_BACKUP)
                if frase.strip() != FRASE_BACKUP:
                    self.saida.aviso("cancelado (frase de backup não confere)")
                    return False
            de_novo = self.perguntar("Digite o comando de novo, igual, para confirmar: ")
            if _junta_espacos(de_novo) != cmd:
                self.saida.aviso("cancelado (texto diferente)")
                return False
            self.saida.nota("envio CONFIRMADO pelo operador fora da lista: '%s'" % cmd)
        self._enviar_bruto(cmd)
        return True

    # ---- encerramento

    def resumo(self):
        sv = self.saida
        dur = time.time() - (self.inicio or time.time())
        sv.info("fim: %.0f s, %d bytes, %d linhas recebidas"
                % (dur, self.montador.total, sv.linhas_rx))
        achados = ["%s=%d" % (k, v) for k, v in sv.contagem.items() if v]
        sv.info("destaques: " + (", ".join(achados) if achados else "nenhum"))
        if self.montador.total == 0:
            sv.aviso("nada recebido. Confira GND, o fio no pino em -5,6 V e se o scanner ligou.")
        sv.info("envie para análise os dois arquivos: %s e %s"
                % (sv.caminho_log, sv.caminho_bin))

    def fechar(self):
        self.parar.set()
        if self.fio:
            self.fio.join(timeout=2)
        resto = self.montador.esvaziar()
        if resto is not None:
            self.saida.rx(resto, parcial=True)
        if self.ser is not None:
            self.resumo()
            try:
                self.ser.close()
            except Exception:
                pass
        self.saida.fechar()


# --------------------------------------------------------------------------- laços de uso

AJUDA_INTERATIVA = """Comandos locais (não vão ao scanner):
  :lista            mostra a lista branca
  :nota TEXTO       grava uma anotação no log (ex.: ':nota LED verde piscando')
  :ajuda            esta ajuda
  :sair             encerra (Ctrl+C também)
Qualquer outra linha é tratada como comando do scanner e passa pela lista branca."""


def laco_escuta(con, duracao=None):
    con.saida.info("SÓ ESCUTA. Ligue o scanner agora. Digite uma anotação e Enter para "
                   "marcar o horário no log (ex.: 'liguei', 'LED 2 piscando'). Ctrl+C encerra.")
    fim = (time.time() + duracao) if duracao else None
    tem_teclado = sys.stdin is not None and sys.stdin.isatty() and not duracao
    if tem_teclado:
        def ler_notas():
            while not con.parar.is_set():
                try:
                    txt = input()
                except (EOFError, KeyboardInterrupt, ValueError, OSError):
                    break
                if txt.strip():
                    con.saida.nota(txt.strip())
        threading.Thread(target=ler_notas, name="notas", daemon=True).start()
    while not con.parar.is_set():
        if fim and time.time() >= fim:
            break
        time.sleep(0.1)


def laco_interativo(con):
    con.saida.info("INTERATIVO. Só comandos da lista branca. ':ajuda' para ajuda.")
    if con.permitir_escrita:
        con.saida.aviso("--permitir-escrita ATIVO: comandos fora da lista podem sair após "
                        "confirmação. Nada de escrita antes do backup duplo.")
    while not con.parar.is_set():
        try:
            linha = input("j12> ")
        except EOFError:
            break
        txt = linha.strip()
        if not txt:
            continue
        if txt.startswith(":"):
            partes = txt[1:].split(" ", 1)
            c = partes[0].lower()
            if c in ("sair", "q", "quit", "exit"):
                break
            elif c == "lista":
                for k in sorted(con.lista.values()):
                    print("   " + k)
            elif c == "nota":
                con.saida.nota(partes[1] if len(partes) > 1 else "(vazia)")
            else:
                print(AJUDA_INTERATIVA)
            continue
        con.enviar(txt)
        time.sleep(0.3)  # deixa a resposta começar a aparecer antes do próximo prompt


def listar_portas():
    if serial is None:
        print("pyserial não está instalado: pip install pyserial")
        return 1
    portas = sorted(serial.tools.list_ports.comports(), key=lambda p: p.device)
    if not portas:
        print("Nenhuma porta serial encontrada. Confira o cabo e o driver do adaptador.")
        return 1
    for p in portas:
        print("%-28s %s  [%s]" % (p.device, p.description or "", p.hwid or ""))
    if platform.system() == "Darwin":
        print("No macOS, use o nome /dev/cu.* (não o /dev/tty.*).")
    return 0


def habilitar_cor_windows():
    """Liga as sequências ANSI no console do Windows 10+. Falha em silêncio."""
    if os.name != "nt":
        return True
    try:
        import ctypes
        k = ctypes.windll.kernel32
        h = k.GetStdHandle(-11)
        modo = ctypes.c_uint32()
        if k.GetConsoleMode(h, ctypes.byref(modo)):
            return bool(k.SetConsoleMode(h, modo.value | 0x0004))
    except Exception:
        pass
    return False


def principal(argv=None):
    ap = argparse.ArgumentParser(
        description="Console do J12 do HP 815mfp: log com data/hora e lista branca "
                    "de comandos somente-leitura.",
        epilog="Exemplos: j12_console.py --listar-portas | j12_console.py COM5 | "
               "j12_console.py /dev/ttyUSB0 --baud 111607 --interativo")
    ap.add_argument("porta", nargs="?", help="COM5, /dev/ttyUSB0, /dev/cu.usbserial-XXXX ...")
    ap.add_argument("--baud", type=int, default=TAXA_PADRAO,
                    help="taxa (padrão 115200). Use 111607 com adaptador FTDI: é a taxa real "
                         "da placa (divisor 7)")
    ap.add_argument("--listar-portas", action="store_true", help="lista as portas e sai")
    ap.add_argument("--interativo", action="store_true",
                    help="permite enviar comandos da lista branca (padrão: só escuta)")
    ap.add_argument("--permitir-escrita", action="store_true",
                    help="permite comandos fora da lista, com confirmação. NÃO use antes do "
                         "backup duplo")
    ap.add_argument("--lista", default=LISTA_PADRAO, help="arquivo da lista branca")
    ap.add_argument("--pasta-log", default="logs_j12", help="pasta dos logs (padrão logs_j12)")
    ap.add_argument("--duracao", type=float, help="só escuta: encerra depois de N segundos")
    ap.add_argument("--fonte", help="anota no log a fonte usada (ex.: 'original', 'ATX 450 W')")
    ap.add_argument("--obs", help="anota no log uma observação livre")
    ap.add_argument("--sem-cor", action="store_true", help="tela sem cores")
    a = ap.parse_args(argv)

    if a.listar_portas:
        return listar_portas()
    if not a.porta:
        ap.error("informe a porta (ou use --listar-portas)")
    if a.permitir_escrita and not a.interativo:
        ap.error("--permitir-escrita só faz sentido com --interativo")
    if a.duracao and a.interativo:
        ap.error("--duracao é só para o modo de escuta")

    cor = (not a.sem_cor) and sys.stdout.isatty() and habilitar_cor_windows()
    try:
        con = Console(a.porta, a.baud, a.interativo, a.permitir_escrita, a.lista,
                      a.pasta_log, cor, a.fonte, a.obs)
    except ErroLista as e:
        print("Lista branca recusada: %s" % e, file=sys.stderr)
        return 2
    try:
        con.abrir()
    except RuntimeError as e:
        print("ERRO: %s" % e, file=sys.stderr)
        con.saida.fechar()
        return 3
    con.iniciar_leitura()
    try:
        if a.interativo:
            laco_interativo(con)
        else:
            laco_escuta(con, a.duracao)
    except KeyboardInterrupt:
        pass
    finally:
        con.fechar()
    return 0


if __name__ == "__main__":
    sys.exit(principal())
