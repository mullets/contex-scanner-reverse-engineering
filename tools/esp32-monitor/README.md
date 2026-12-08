# esp32-monitor

Registrador de trilhos com ESP32. **Só mede**: divisores resistivos no lado de baixa tensão (secundário), nada no primário, nunca os pinos 3V3/5V/VIN do ESP32 ligados ao scanner.

| Arquivo | Para quê |
|---|---|
| `partida4/partida4.ino` | **Novo (8/dez/2026).** Até 6 canais do ADC1 (padrão: 3,3 / 5,3 / 12 / 24 V da PPQ-1003D), disparo automático na subida com pré-disparo, ~1,2 s rápido + ~6 s lento, despejo automático em CSV, captura de quedas depois da partida, calibração com multímetro gravada na flash (`k 5V3 5281`) |
| `registra_partidas.py` | No notebook: grava cada captura em `Pxxx.csv`, mantém `partidas.csv`, pergunta se a partida foi boa ou ruim, guarda `sessao.log` com hora |
| `analisa_partidas.py` | Compara boas x ruins: tempo de subida, t50, ordem, recuo (monotonicidade), tentativas (soluço/pulso antes), overshoot, queda depois de firmar, pico (OVP). Gera `metricas.csv`, `comparacao.txt` e gráficos PNG |
| `simula_partidas.py` | Gera capturas **simuladas** para testar o fluxo sem hardware |
| `scanner_monitor.ino` | Versão antiga (2 canais, 3,3 V e 5 V, CSV pelo comando `c`, escuta serial). Mantida para referência |

Teste sem hardware:

```
python3 simula_partidas.py > /tmp/sim.txt
python3 registra_partidas.py --de-arquivo /tmp/sim.txt --pasta /tmp/sim --rotulos b,r,b,r,b,r
python3 analisa_partidas.py /tmp/sim
```

Na bancada (detalhes, divisores, esquema e passo a passo em `research/fonte-2026-12-08/14-captura-partida-esp32.md`):

```
python3 registra_partidas.py --porta /dev/ttyUSB1 --pasta capturas/2026-12-08 --fonte PPQ --cenario A
python3 analisa_partidas.py capturas/2026-12-08
```

Requisitos no notebook: `python3-serial`, `python3-numpy`, `python3-matplotlib` (opcional). Arduino IDE ou arduino-cli com o pacote "esp32" da Espressif. O sketch foi verificado só com compilador de PC e ADC simulado: na primeira gravação, confira a linha "uma rodada de N canais leva X us".

Limites: não vê ripple de chaveamento (67/134 kHz), picos de microssegundos nem quedas mais curtas que ~2 períodos de amostragem; erro absoluto de alguns % sem calibrar.
