#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
teste_simulado.py - testa o j12_console.py sem hardware.

Linux e macOS: cria um par de pseudo-terminais (os.openpty). Um lado faz o papel do
scanner (manda um boot falso e grava o que recebe); o outro é aberto pelo j12_console.
Windows: só roda os testes de lógica (sem portas virtuais); para o teste completo use
um par com0com, ou rode no Linux/macOS.

Uso:  python3 teste_simulado.py
"""

import os
import subprocess
import sys
import tempfile
import threading
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import j12_console as jc  # noqa: E402

FALHAS = []


def confere(cond, msg):
    print(("  ok    " if cond else "  FALHA ") + msg)
    if not cond:
        FALHAS.append(msg)


def teste_logica():
    print("1) lista branca e decisões")
    lista, sha = jc.carregar_lista(jc.LISTA_PADRAO)
    confere(len(lista) >= 10 and len(sha) == 64, "lista carregada (%d comandos)" % len(lista))
    for c in lista.values():
        confere(not jc.eh_proibido(c), "item da lista não é proibido: %s" % c)
    A = jc.avaliar_comando
    confere(A("show status", lista, False)[0] == jc.OK, "show status passa")
    confere(A("  SHOW   status ", lista, False)[:2] == (jc.OK, "show status"),
            "espaços e maiúsculas normalizados, envia a forma canônica")
    confere(A("show status 1", lista, False)[0] == jc.RECUSADO, "argumento extra recusado")
    confere(A("delete saferam now", lista, False)[0] == jc.RECUSADO, "delete saferam now recusado")
    confere(A("delete saferam now", lista, True)[0] == jc.CONFIRMAR_PROIBIDO,
            "com --permitir-escrita: pede frase de backup")
    confere(A("erase profiles agora", lista, True)[0] == jc.CONFIRMAR_PROIBIDO,
            "casamento por prefixo como no firmware")
    confere(A("selftest noerr", lista, True)[0] == jc.CONFIRMAR_PROIBIDO, "selftest proibido")
    confere(A("set trace level 3", lista, True)[0] == jc.CONFIRMAR_PROIBIDO, "set ... proibido")
    confere(A("show readjust", lista, True)[0] == jc.CONFIRMAR, "desconhecido: só reconfirma")
    confere(A("", lista, True)[0] == jc.RECUSADO, "linha vazia sempre recusada")
    confere(A("12", lista, False)[0] == jc.RECUSADO, "dígito (menu de testes) recusado")
    confere(A("+", lista, True)[0] == jc.CONFIRMAR_PROIBIDO, "'+' exige frase de backup")
    confere(A("show\xbdstatus", lista, True)[0] == jc.RECUSADO, "byte 0xBD sempre recusado")
    confere(A("x" * 61, lista, True)[0] == jc.RECUSADO, "linha longa recusada")

    print("2) lista adulterada é recusada inteira")
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
        f.write("show status\ndelete saferam now   # alguém colou isto\n")
        ruim = f.name
    try:
        jc.carregar_lista(ruim)
        confere(False, "lista com comando proibido deveria falhar")
    except jc.ErroLista as e:
        confere("PROIBIDOS" in str(e), "lista com 'delete saferam now' recusada")
    os.unlink(ruim)

    print("3) montagem de linhas e destaques")
    m = jc.MontadorDeLinhas()
    ls = m.alimentar(b"abc\r\ndef\rghi\n\r\nj")
    confere(ls == [b"abc", b"def", b"ghi", b""], "CR, LF e CR+LF fecham linha: %r" % ls)
    confere(m.esvaziar() == b"j", "linha incompleta guardada")
    confere(jc.bytes_para_texto(b"A\x00\xbd") == "A\\x00\\xBD", "bytes estranhos viram \\xNN")


BOOT_FALSO = (
    b"Starting exe...\r\nOS started\r\nini Reading SafeRam.\r\n"
    b"Loading FPGA CB...\r\n4 CBs found\r\n"
    b"ERROR 30-140 camera adjust\r\n"
    b"sci initializing...\r\nIMDB board with IEEE1394 present\r\n"
    b"1394 chip TSB43AA82 (1h) found\r\n"
    b"ini system failed to initialize\r\n"
    b"pfi1 bus reset\r\n"
    b"Run test: "            # sem fim de linha: deve sair como linha parcial
)


def abrir_par():
    mestre, escravo = os.openpty()
    try:
        import tty
        tty.setraw(escravo)
        tty.setraw(mestre)
    except Exception:
        pass
    return mestre, os.ttyname(escravo), escravo


def ler_tudo(fd, segundos=0.6):
    import select
    fim = time.time() + segundos
    dados = b""
    while time.time() < fim:
        r, _, _ = select.select([fd], [], [], 0.05)
        if r:
            try:
                dados += os.read(fd, 4096)
            except OSError:
                break
    return dados


def teste_escuta(pasta):
    print("4) modo só escuta numa porta virtual")
    mestre, nome, escravo = abrir_par()
    saida_tela = open(os.devnull, "w")
    con = jc.Console(nome, 115200, interativo=False, pasta_log=pasta, cor=False,
                     fonte="bancada 5 V/3 A (teste)", tela=saida_tela)
    con.abrir()
    con.iniciar_leitura()
    for i in range(0, len(BOOT_FALSO), 17):     # chega em pedaços, como no fio
        os.write(mestre, BOOT_FALSO[i:i + 17])
        time.sleep(0.01)
    time.sleep(1.0)
    con.enviar("show status")                   # tem de ser bloqueado
    recebido_pelo_scanner = ler_tudo(mestre, 0.4)
    con.fechar()
    saida_tela.close()
    log = open(con.saida.caminho_log, encoding="utf-8").read()
    bruto = open(con.saida.caminho_bin, "rb").read()
    confere(recebido_pelo_scanner == b"", "nada foi escrito na porta no modo só escuta")
    confere(bruto == BOOT_FALSO, "arquivo .bin igual ao que chegou")
    for rot in ("ERROR", "INIT FALHOU", "CBs found", "1394 chip", "sci init", "pfi1 bus reset"):
        confere(("!! [" in log) and (rot in log), "destaque %s no log" % rot)
    confere("Run test:  <sem fim de linha>" in log, "prompt sem fim de linha registrado")
    confere("fonte usada: bancada" in log, "fonte anotada no cabeçalho")
    linhas = [l for l in log.splitlines() if " RX " in l]
    confere(all(l[:4].isdigit() and l[10] == " " for l in linhas), "data/hora em toda linha RX")
    os.close(mestre)
    os.close(escravo)


def teste_interativo(pasta):
    print("5) modo interativo: lista branca e confirmação")
    mestre, nome, escravo = abrir_par()
    respostas = []
    saida_tela = open(os.devnull, "w")
    con = jc.Console(nome, 115200, interativo=True, permitir_escrita=False, pasta_log=pasta,
                     cor=False, tela=saida_tela, perguntar=lambda p: respostas.pop(0))
    con.abrir()
    con.iniciar_leitura()
    ok = con.enviar("show status")
    r = ler_tudo(mestre)
    confere(ok and r == b"show status\r", "show status enviado com CR: %r" % r)
    os.write(mestre, b"show status\r\nScanner mode: ...\r\n")   # eco + resposta
    time.sleep(0.6)
    for ruim in ("delete saferam now", "1", "show status 1", ""):
        confere(con.enviar(ruim) is False, "recusado: %r" % ruim)
    confere(ler_tudo(mestre) == b"", "nada saiu depois das recusas")
    con.fechar()
    saida_tela.close()
    log = open(con.saida.caminho_log, encoding="utf-8").read()
    confere(" TX    show status" in log, "envio registrado no log")

    print("6) --permitir-escrita: confirmação dupla")
    con = jc.Console(nome, 115200, interativo=True, permitir_escrita=True, pasta_log=pasta,
                     cor=False, tela=open(os.devnull, "w"), perguntar=lambda p: respostas.pop(0))
    con.abrir()
    con.iniciar_leitura()
    respostas[:] = ["backup duplo feito", "delete saferam now"]       # frase errada
    confere(con.enviar("delete saferam now") is False, "frase de backup errada cancela")
    respostas[:] = ["show readjust 2"]                               # redigitou diferente
    confere(con.enviar("show readjust") is False, "texto redigitado diferente cancela")
    confere(ler_tudo(mestre) == b"", "nada saiu depois dos cancelamentos")
    respostas[:] = ["show readjust"]
    confere(con.enviar("show readjust") is True, "desconhecido sai após redigitar")
    confere(ler_tudo(mestre) == b"show readjust\r", "texto exato enviado")
    con.fechar()
    os.close(mestre)
    os.close(escravo)


def teste_linha_de_comando(pasta):
    print("7) linha de comando")
    mestre, nome, escravo = abrir_par()
    prog = os.path.join(AQUI, "j12_console.py")
    p = subprocess.Popen([sys.executable, prog, nome, "--duracao", "1.5", "--pasta-log", pasta,
                          "--sem-cor"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    time.sleep(0.7)
    os.write(mestre, b"OS started\r\nERROR 50-77\r\n")
    out = p.communicate(timeout=10)[0].decode("utf-8", "replace")
    confere(p.returncode == 0, "saída 0 em --duracao")
    confere("!! [ERROR] ERROR 50-77" in out, "destaque aparece na tela")
    confere("ERROR=1" in out, "resumo conta os destaques")
    r = subprocess.run([sys.executable, prog, "--listar-portas"], capture_output=True)
    confere(r.returncode in (0, 1), "--listar-portas roda")
    r = subprocess.run([sys.executable, prog, nome, "--permitir-escrita"], capture_output=True)
    confere(r.returncode == 2, "--permitir-escrita sem --interativo é recusado")
    os.close(mestre)
    os.close(escravo)


if __name__ == "__main__":
    teste_logica()
    if os.name == "posix" and jc.serial is not None:
        with tempfile.TemporaryDirectory() as pasta:
            teste_escuta(pasta)
            teste_interativo(pasta)
            teste_linha_de_comando(pasta)
    else:
        print("(portas virtuais: só em Linux/macOS com pyserial instalado; pulado)")
    print("\nRESULTADO: %s" % ("TUDO OK" if not FALHAS else "%d FALHA(S)" % len(FALHAS)))
    sys.exit(1 if FALHAS else 0)
