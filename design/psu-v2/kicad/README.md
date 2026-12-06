# Esquema da fonte psu-v2 em KiCad (v1 rascunho, 5/dez/2026)

**Não fabricar.** A pinagem dos conectores é provisória e os valores ainda precisam ser conferidos contra os datasheets.

## Arquivos

| Arquivo | O que é |
|---|---|
| `psu-v2.kicad_pro` + `psu-v2.kicad_sch` | Projeto e folha raiz (abre no KiCad 7 ou mais novo) |
| `psu-v2-A.kicad_sch` … `psu-v2-I.kicad_sch` | Uma folha A3 por bloco (A entrada, B 3,3 V, C 5,3 V, D 12 V, E 24 V, F comparadores, G crowbars, H trava, I saídas) |
| `psu-v2.pdf` | As 10 páginas em PDF |
| `psu-v2-bom.csv` | Lista de materiais (199 peças, 108 linhas) |
| `psu-v2.net` | Netlist exportada pelo KiCad |
| `gen.py`, `libtools.py` | Script que gera tudo. Para mudar um valor, edite `gen.py` e rode `python3 gen.py` (precisa das bibliotecas oficiais do KiCad em `/usr/share/kicad/symbols`) |

Todas as ligações são feitas por rótulos globais nos pinos. Só foram usados símbolos das bibliotecas oficiais do KiCad, para não haver pinagem desenhada à mão.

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
