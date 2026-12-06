# Esquema da fonte psu-v2 em KiCad (v2 rascunho, 6/dez/2026)

**Não fabricar.** A pinagem dos conectores é provisória e os valores ainda precisam ser conferidos contra os datasheets.

## Arquivos

| Arquivo | O que é |
|---|---|
| `psu-v2.kicad_pro` + `psu-v2.kicad_sch` | Projeto e folha raiz (abre no KiCad 7 ou mais novo) |
| `psu-v2-A.kicad_sch` … `psu-v2-I.kicad_sch` | Uma folha A3 por bloco (A entrada, B 3,3 V, C 5,3 V, D 12 V, E 24 V, F comparadores, G crowbars, H trava, I saídas) |
| `psu-v2.pdf` | As 10 páginas em PDF |
| `psu-v2-bom.csv` | Lista de materiais (210 peças, 110 linhas) |
| `pincheck.py` | Confere, peça por peça, se os números de pino do símbolo batem com os pads do footprint |
| `psu-v2.net` | Netlist exportada pelo KiCad |
| `gen.py`, `libtools.py` | Script que gera tudo. Para mudar um valor, edite `gen.py` e rode `python3 gen.py` (precisa das bibliotecas oficiais do KiCad em `/usr/share/kicad/symbols`) |

Todas as ligações são feitas por rótulos globais nos pinos. Só foram usados símbolos das bibliotecas oficiais do KiCad, para não haver pinagem desenhada à mão.


## v2 (madrugada de 6/dez): correções das revisões

Duas revisões independentes (relatórios 09 e 10 em `research/noite-2026-12-06/`) acharam erros graves na v1, todos corrigidos:

| Problema na v1 | Gravidade | Correção na v2 |
|---|---|---|
| MOSFETs desenhados com símbolo de 3 pinos em footprint de 5 pads (PowerPAK/TDSON): gate, dreno e fonte caíam em pads de fonte | Crítico: nenhum conversor funcionaria | Símbolos oficiais de 5 pinos (1–3 S, 4 G, 5 D): CSD18563Q5A nos LM3150, BSC014N06NS na entrada, BSC100N06LS3 G no 24 V |
| BAT54 com símbolo de diodo genérico (1=K, 2=A) em SOT-23 (1=A, 3=K): os 8 diodos ficavam abertos e a trava nunca armava | Crítico | Símbolo com a pinagem do SOT-23 (1=A, 2=NC, 3=K) |
| Zeners BZX84 com o mesmo erro | Médio | Símbolo BZX84Cxx oficial |
| Capacitor de saída do LM2936 cerâmico (o datasheet exige ESR 0,3–8 Ω); sem footprint | Maior | Tântalo 10 µF; SOT-223 |
| RESTART pelo diodo deixava o SHDN do LTC4365 em ~0,6 V (garantido só abaixo de 0,4 V) | Maior | MOSFET Q46 no lugar do diodo |
| Trava cortava a entrada pelo caminho lento do LTC4365 | Maior | Trava também força o pino OV (D22 + R121), corte em microssegundos |
| TPS3808G50 vigiando o próprio AUX5: no pior caso nunca sai do reset | Maior | TPS3808G01 com divisor 100k/10k (~4,46 V) |
| Trava não desligava os conversores | Moderado | Q47–Q49 puxam os EN dos dois LM3150 e do LMR33630 |
| Resistor de gate dos SCRs (100 Ω) carregava o comparador | Maior | 1 kΩ |
| AO3400A (30 V) na descarga do 24 V | Moderado | 2N7002 (60 V) com 220 Ω |
| Cff 560 pF (calculado pela TI para 6 V de entrada) | Valor | 150 pF C0G (3,3 V) e 270 pF C0G (5,3 V) |
| Indutor XAL1010-362 não existe | Valor | XAL1010-332MED (3,3 µH, Isat 27 A) |
| Soft-start 68 nF | Valor | 150 nF |
| 2 capacitores de saída sem ESR definido | Valor | 3 por saída (6TPE220MI no 3,3 V; T520D227M010ATE018 no 5,3 V) + 100 µF/50 V de amortecimento na entrada de cada conversor |
| Ron 182k (260 kHz) no 5,3 V | Valor | 191k (250 kHz) |

A verificação automática `pincheck.py` agora passa em todas as peças, menos o pino 3 do LM4040, que fica sem ligação de propósito.

Ainda faltam (propostas prontas no relatório 11): trava de sobrecorrente por shunt + INA180 e ordem de subida em cascata. A referência do LM3150 varia ±2 % na temperatura, então o 5,3 V precisa de ajuste fino de bancada (relatório 09).

## Arquitetura

24 V da Mean Well HRP-150-24 (J1) → fusível 10 A + TVS SMBJ33A → desconexão LTC4365 com dois MOSFETs costas com costas (desliga abaixo de 20,1 V e acima de 28,1 V) → barramento VBUS → quatro saídas:

| Saída | Circuito | Valor calculado | Origem dos valores |
|---|---|---|---|
| 3,3 V / 10 A | LM3150 + SI7850DP/SI7478DP, 3,6 µH, 250 kHz | 0,6 × (1 + 22,6k/4,99k) = **3,317 V** | Placa de avaliação TI LM3150 de 250 kHz (SNVA371, tabela 1), entrada 6–36 V |
| 5,3 V / 10 A | LM3150, mesmos MOSFETs, 4,7 µH, Ron 182k | 0,6 × (1 + 33,2k/4,27k) = **5,265 V** | Mesma base; Ron e divisor recalculados para 5,25 V |
| 12 V / 2 A | LMR33630ADDA, 15 µH, 400 kHz | 1,0 × (1 + 102k/8,87k) = **12,50 V** | Valores típicos (a conferir no datasheet) |
| 24 V protegido | LM5060 + BSZ100N06LS3 (60 V, 10 mΩ) | desliga e trava se VDS > 16 µA × 3,09k = 49 mV (~5 A) | Datasheet LM5060 (SENSE 16 µA típico, 13,6–18 µA) |

Proteção e controle:
- Referência LM4040 de 2,048 V (0,1 %) e comparadores TLV7031.
- Power-good: 3,3 V > 3,10 V e 5,3 V > 4,92 V. Só com os dois bons o 24 V liga (EN do LM5060).
- Sobretensão com trava: 3,3 V em 3,51 V (lento) e 3,62 V (crowbar SCR TIC106), 5,3 V em 5,65 V (crowbar), 12 V em 13,3 V, 24 V em 26,0 V.
- Trava CD4013: qualquer sobretensão desliga a entrada (LTC4365) e liga as descargas das saídas e o LED vermelho. Volta só pelo botão RESTART ou desligando a fonte, com atraso mínimo de ~1,9 s (TPS3808, CT 330 nF).
- Auxiliar de 5 V: LM2936-5.0 ligado antes da desconexão.
- Monitoração J6: /2, /3,2, /8, /16 com resistor série de 1k e zener de 2,4 V. Um LED verde por saída. Pontos de teste em todas as redes principais.
- GND da saída não liga no chassi: resistor 0 Ω e capacitor do furo M1 ficam não montados.

## Diferenças em relação ao plano do Flux (e por quê)

| Plano do Flux | Neste esquema | Motivo |
|---|---|---|
| LTC3833 (3,3 e 5,3 V) | LM3150 | Símbolo oficial no KiCad e projeto de referência da TI para 3,3 V/10 A com valores publicados; também é o chip do projeto aberto red-scorp DC-DC |
| LM76003 (12 V) | LMR33630ADDA | Símbolo oficial; 3 A e 36 V bastam para 12 V/2 A |
| TPS26600 (24 V, máx. ~2,2 A) | LM5060 + MOSFET externo | O pico dos motores ainda não foi medido; o LM5060 permite limites maiores |
| Teto local de 5,30 V com laço OPA333 | Regulação local em 5,265 V; sensor remoto opcional por resistores 0 Ω não montados (J7) | Mais simples e sem risco de instabilidade; a janela de 50 mV do chicote continua valendo |
| Limiares 3,547 / 3,602 V | 3,51 / 3,62 V | Afastados para garantir a ordem de disparo (problema apontado pelo agente) |

## O que ainda falta (antes de qualquer layout)

1. Trava na primeira sobrecorrente: ainda não existe. Por enquanto valem os limites dos conversores, o fusível e a trava do LM5060 no 24 V.
2. Ordem de subida (5,3 V e 12 V nunca abaixo de 3,3 V − 0,2 V): não está forçada. Todos sobem juntos quando o VBUS aparece. Medir com o osciloscópio (OD-8).
3. Histerese nos comparadores.
4. Conferir no datasheet: compensação e Cff do LM3150 no 5,3 V, indutor e capacitores do LMR33630, capacitor do TIMER do LM5060, energia dos SCRs e AO3400A (30 V) na descarga do 24 V.
5. A Mean Well HRP-150-24 pode ficar no limite se todas as saídas estiverem no máximo da PPQ: medir as correntes reais (OD-1).
6. Pinagem de J2, J3 e J4: medir o chicote original antes.
7. O KiCad 7 deste ambiente não tem verificação elétrica (ERC) pela linha de comando. Foi feita uma verificação própria pela netlist: nenhuma rede ficou com um pino só. Rodar o ERC no KiCad do Mac.
