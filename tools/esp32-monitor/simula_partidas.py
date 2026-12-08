#!/usr/bin/env python3
"""
simula_partidas.py - gera um texto no mesmo formato do ESP32 (partida4), com
partidas "boas" e "ruins" INVENTADAS, para testar o registro e a analise sem hardware.

    python3 simula_partidas.py > /tmp/sim.txt
    python3 registra_partidas.py --de-arquivo /tmp/sim.txt --pasta /tmp/sim --rotulos b,r,b,r,b,r
    python3 analisa_partidas.py /tmp/sim

ATENCAO: as curvas sao simuladas. Nada aqui e medicao do scanner.
As "ruins" tem, de proposito: 3V3 com recuo de 15 % no meio da subida, 5V3 mais
lento e um pulso curto antes da subida (o tipo de coisa que a analise deve achar).
"""
import argparse
import random

CANAIS = [("3V3", 34, 2.0, 3300), ("5V3", 35, 3.2, 5300), ("12V", 32, 8.02, 12000), ("24V", 33, 16.0, 24000)]


def rampa(t, t0, dur):
    return 0.0 if t < t0 else (1.0 if t >= t0 + dur else (t - t0) / dur)


def trilho(nome, t_ms, ruim, rnd):
    if nome == "5V3":
        v = rampa(t_ms, 0, 70 if ruim else 45)
        if ruim and -60 < t_ms < -55:
            v = 0.45                                        # pulso antes da subida
    elif nome == "3V3":
        v = rampa(t_ms, 4, 35)
        if ruim and 14 < t_ms < 19:
            v -= 0.15                                       # recuo (nao monotonica)
    elif nome == "12V":
        v = rampa(t_ms, 2, 50)
    else:
        v = rampa(t_ms, 3, 60)
    if t_ms > 2500:                                         # placa comeca a puxar corrente
        v *= 0.985 if not ruim else 0.97
    return max(v, 0.0)


def bloco(n, ruim, rnd, per_rap=200, per_len=1000, n_rap=6000, n_pre=1000, n_len=6000):
    out = ["# ===== captura %d (PARTIDA, disparo em 5V3) =====" % n,
           "#INICIO_CAPTURA n=%d tipo=PARTIDA canal_disparo=5V3 rodadas=%d idx_disparo=%d atrasos=0" % (n, n_rap + n_len, n_pre - 1),
           "#CONFIG periodo_rapido_us=%d periodo_lento_us=%d n_rapido=%d n_pre=%d" % (per_rap, per_len, n_rap, n_pre),
           "#CANAIS " + ";".join("%s:GPIO%d:%.3f:1.0000:%d" % c for c in CANAIS),
           "t_ms," + ",".join(c[0] for c in CANAIS)]
    t0 = -n_pre * per_rap / 1000.0 + 4.0                    # o disparo cai ~4 ms depois do inicio
    for i in range(n_rap + n_len):
        t = t0 + (i * per_rap if i < n_rap else n_rap * per_rap + (i - n_rap) * per_len) / 1000.0
        vals = []
        for nome, _, fator, nominal in CANAIS:
            pino = trilho(nome, t, ruim, rnd) * nominal / fator + rnd.uniform(-10, 10)
            pino = 0 if pino < 150 else pino                # zona morta do ADC
            vals.append("%.0f" % (pino * fator))
        out.append("%.3f,%s" % (t, ",".join(vals)))
    out.append("#FIM_CAPTURA n=%d" % n)
    out.append("# fonte desligou. Rearmado: esperando a proxima partida...")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=6, help="partidas (alterna boa/ruim)")
    ap.add_argument("--semente", type=int, default=1)
    a = ap.parse_args()
    rnd = random.Random(a.semente)
    print("# partida4 (SIMULADO)")
    for k in range(a.n):
        print("\n".join(bloco(k + 1, ruim=(k % 2 == 1), rnd=rnd)))


if __name__ == "__main__":
    main()
