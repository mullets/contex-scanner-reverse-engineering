#!/usr/bin/env python3
"""
registra_partidas.py - grava no notebook as capturas do ESP32 (sketch partida4)

Uso tipico (notebook Ubuntu ao lado do scanner):
    python3 registra_partidas.py --porta /dev/ttyUSB1 --pasta capturas/2026-12-08 --fonte PPQ --cenario A

O que faz:
  - le a serial do ESP32 (921600 baud) e mostra as linhas "#" na tela;
  - cada bloco #INICIO_CAPTURA ... #FIM_CAPTURA vira um arquivo P001.csv, P002.csv...;
  - grava tudo o que chegou, com hora do notebook, em sessao.log
    (serve para casar com o log do picocom do J12);
  - mantem o indice partidas.csv (uma linha por captura);
  - depois de cada PARTIDA pergunta se o scanner partiu. Responda com uma linha:
        b            boa (painel acendeu, LED verde)
        r            ruim (painel apagado)
        n            nao sei / nao conta
        b obs livre  (o que vier depois da letra vai para a coluna obs)
    Outras linhas que voce pode digitar a qualquer hora:
        m P003 r obs   corrige/marca qualquer captura
        f ATX          muda a fonte das proximas capturas (PPQ, ATX...)
        c B            muda o cenario (A = chave/tomada, B = reencaixe do J18)
        !texto         manda "texto" ao ESP32 (ex.: !r   !k 5V3 5281   !t)
        q              sai
  - tempo desligado antes de cada partida e calculado sozinho (a partir da
    mensagem "fonte desligou" do ESP32); se o ESP32 acabou de ligar, fica vazio.

Sem hardware: --de-arquivo LOG reprocessa um texto salvo (ex.: saida do
simula_partidas.py ou de um picocom), e --rotulos b,r,b... preenche o resultado.

Requer: pyserial (sudo apt install python3-serial  ou  pip install pyserial).
"""
import argparse
import csv
import datetime as dt
import os
import queue
import re
import sys
import threading
import time

CAMPOS = ["id", "arquivo", "hora", "tipo", "canal_disparo", "fonte", "cenario",
          "desligado_s", "resultado", "obs"]


def agora_iso():
    return dt.datetime.now().isoformat(timespec="milliseconds")


class Sessao:
    def __init__(self, pasta, fonte, cenario):
        self.pasta = pasta
        os.makedirs(pasta, exist_ok=True)
        self.indice = os.path.join(pasta, "partidas.csv")
        self.log = open(os.path.join(pasta, "sessao.log"), "a", encoding="utf-8")
        self.fonte = fonte
        self.cenario = cenario
        self.linhas = self._le_indice()
        self.desligou_em = None
        self.pendente = None      # id da ultima PARTIDA sem resultado
        self.trava = threading.Lock()

    def _le_indice(self):
        if not os.path.exists(self.indice):
            return []
        with open(self.indice, newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))

    def _grava_indice(self):
        tmp = self.indice + ".tmp"
        with open(tmp, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=CAMPOS)
            w.writeheader()
            for l in self.linhas:
                w.writerow({k: l.get(k, "") for k in CAMPOS})
        os.replace(tmp, self.indice)

    def proximo_id(self):
        n = 0
        for l in self.linhas:
            m = re.match(r"P(\d+)", l["id"])
            if m:
                n = max(n, int(m.group(1)))
        return "P%03d" % (n + 1)

    def registra_log(self, linha):
        self.log.write("%s %s\n" % (agora_iso(), linha))
        self.log.flush()

    def salva_captura(self, bloco):
        """bloco = lista de linhas de #INICIO_CAPTURA ate #FIM_CAPTURA (inclusive)."""
        cab = dict(re.findall(r"(\w+)=(\S+)", bloco[0]))
        with self.trava:
            ident = self.proximo_id()
            nome = ident + ".csv"
            hora = agora_iso()
            desligado = ""
            if cab.get("tipo") == "PARTIDA" and self.desligou_em is not None:
                desligado = "%.1f" % (time.time() - self.desligou_em)
            with open(os.path.join(self.pasta, nome), "w", encoding="utf-8") as f:
                f.write("#HORA_NOTEBOOK %s\n#FONTE %s\n#CENARIO %s\n" % (hora, self.fonte, self.cenario))
                for l in bloco:
                    f.write(l + "\n")
            linha = {"id": ident, "arquivo": nome, "hora": hora, "tipo": cab.get("tipo", "?"),
                     "canal_disparo": cab.get("canal_disparo", ""), "fonte": self.fonte,
                     "cenario": self.cenario, "desligado_s": desligado, "resultado": "", "obs": ""}
            self.linhas.append(linha)
            self._grava_indice()
            if linha["tipo"] in ("PARTIDA", "MANUAL"):
                self.pendente = ident
        return linha

    def marca(self, ident, resultado, obs=""):
        with self.trava:
            for l in self.linhas:
                if l["id"].upper() == ident.upper():
                    l["resultado"] = {"b": "boa", "r": "ruim", "n": "?"}.get(resultado, resultado)
                    if obs:
                        l["obs"] = obs
                    self._grava_indice()
                    if self.pendente == l["id"]:
                        self.pendente = None
                    return l
        return None


def resumo_rapido(caminho):
    """Mostra t50 e queda de cada trilho, usando a mesma analise do analisa_partidas.py."""
    try:
        import analisa_partidas as ap
        cap = ap.le_captura(caminho)
        partes = []
        for nome in cap["canais"]:
            m = ap.metricas(cap["t"], cap["v"][nome], cap["nominal"][nome])
            if m["subiu"]:
                partes.append("%s t50=%.1fms recuo=%.0fmV queda=%.1f%%" % (nome, m["t50_ms"], m["recuo_mV"], m["queda_pct"]))
            else:
                partes.append("%s NAO SUBIU" % nome)
        return " | ".join(partes)
    except Exception as e:  # o registro nunca pode parar por causa do resumo
        return "(resumo indisponivel: %s)" % e


def processa_linhas(fonte_linhas, sessao, saida_fila, eco=True):
    bloco = None
    for linha in fonte_linhas:
        linha = linha.rstrip("\r\n")
        sessao.registra_log(linha)
        if linha.startswith("#INICIO_CAPTURA"):
            bloco = [linha]
            if eco:
                print("[recebendo captura...]", flush=True)
            continue
        if bloco is not None:
            bloco.append(linha)
            if linha.startswith("#FIM_CAPTURA"):
                info = sessao.salva_captura(bloco)
                bloco = None
                saida_fila.put(info)
            continue
        if "fonte desligou" in linha:
            sessao.desligou_em = time.time()
        if eco and linha.strip():
            print(linha, flush=True)


def linhas_serial(porta, baud, parar):
    import serial  # pyserial
    # dsrdtr/rtscts desligados e DTR/RTS baixos: nao reinicia o DevKit ao abrir
    s = serial.Serial()
    s.port = porta
    s.baudrate = baud
    s.timeout = 0.2
    s.dtr = False
    s.rts = False
    s.open()
    linhas_serial.porta = s
    resto = b""
    while not parar.is_set():
        dados = s.read(4096)
        if not dados:
            continue
        resto += dados
        while b"\n" in resto:
            l, resto = resto.split(b"\n", 1)
            yield l.decode("utf-8", errors="replace")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--porta", default="/dev/ttyUSB0")
    ap.add_argument("--baud", type=int, default=921600)
    ap.add_argument("--pasta", default="capturas/" + dt.date.today().isoformat())
    ap.add_argument("--fonte", default="PPQ")
    ap.add_argument("--cenario", default="A")
    ap.add_argument("--de-arquivo", help="reprocessa um texto salvo em vez da serial")
    ap.add_argument("--rotulos", help="com --de-arquivo: resultados em ordem, ex. b,r,b,b")
    a = ap.parse_args()

    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    sessao = Sessao(a.pasta, a.fonte, a.cenario)
    fila = queue.Queue()

    if a.de_arquivo:
        with open(a.de_arquivo, encoding="utf-8", errors="replace") as f:
            processa_linhas(f, sessao, fila, eco=False)
        rotulos = a.rotulos.split(",") if a.rotulos else []
        i = 0
        while not fila.empty():
            info = fila.get()
            res = ""
            if info["tipo"] in ("PARTIDA", "MANUAL") and i < len(rotulos):
                res = rotulos[i].strip()
                i += 1
                sessao.marca(info["id"], res)
            print("%s %s %s -> %s | %s" % (info["id"], info["tipo"], info["arquivo"], res or "-",
                                          resumo_rapido(os.path.join(a.pasta, info["arquivo"]))))
        print("indice:", sessao.indice)
        return

    parar = threading.Event()

    def leitor():
        try:
            processa_linhas(linhas_serial(a.porta, a.baud, parar), sessao, fila)
        except Exception as e:
            print("\n[ERRO na serial: %s]" % e, flush=True)
            parar.set()

    th = threading.Thread(target=leitor, daemon=True)
    th.start()
    print("Gravando em %s  (fonte=%s cenario=%s). Digite q para sair." % (a.pasta, sessao.fonte, sessao.cenario))

    def mostra_novas():
        while not fila.empty():
            info = fila.get()
            print("\n>>> %s gravada (%s, disparo %s, desligado %s s)" % (
                info["id"], info["tipo"], info["canal_disparo"], info["desligado_s"] or "?"))
            print("    " + resumo_rapido(os.path.join(a.pasta, info["arquivo"])))
            if info["tipo"] in ("PARTIDA", "MANUAL"):
                print("    O scanner partiu?  b = boa | r = ruim | n = nao sei   (pode acrescentar obs)", flush=True)

    import select
    while not parar.is_set():
        mostra_novas()
        pronto, _, _ = select.select([sys.stdin], [], [], 0.3)
        if not pronto:
            continue
        cmd = sys.stdin.readline().strip()
        if not cmd:
            continue
        if cmd == "q":
            break
        if cmd.startswith("!"):
            p = getattr(linhas_serial, "porta", None)
            if p:
                p.write((cmd[1:] + "\n").encode())
            continue
        partes = cmd.split(None, 1)
        letra = partes[0].lower()
        resto = partes[1] if len(partes) > 1 else ""
        if letra in ("b", "r", "n"):
            if sessao.pendente is None:
                print("    (nenhuma partida esperando resultado; use m Pxxx b/r)")
                continue
            l = sessao.marca(sessao.pendente, letra, resto)
            print("    %s = %s" % (l["id"], l["resultado"]))
        elif letra == "m":
            p2 = resto.split(None, 2)
            if len(p2) < 2:
                print("    uso: m P003 r obs")
                continue
            l = sessao.marca(p2[0], p2[1].lower(), p2[2] if len(p2) > 2 else "")
            print("    %s" % ("marcado" if l else "id nao encontrado"))
        elif letra == "f" and resto:
            sessao.fonte = resto
            print("    fonte = %s" % resto)
        elif letra == "c" and resto:
            sessao.cenario = resto
            print("    cenario = %s" % resto)
        else:
            print("    comandos: b r n | m Pxxx b/r obs | f FONTE | c CENARIO | !cmd ESP32 | q")
    parar.set()
    print("indice:", sessao.indice)


if __name__ == "__main__":
    main()
