# Fonte nova (psu-v2) / New power supply: estudo de projeto, 5 dez 2026

Status: **design study, paused at gate 0.** Nothing here has been built, simulated or ordered. The critical review (report 10) recommends running cheap experiments first; the custom board is only worth building if they show the scanner needs what it adds.

Situação: **estudo de projeto, pausado no portão 0.** Nada foi montado, simulado ou encomendado. A revisão crítica (relatório 10) recomenda fazer primeiro os testes baratos; a placa própria só vale se eles mostrarem que o scanner precisa do que ela acrescenta.

| # | Report | Subject |
|---|---|---|
| 01 | [requirements](01-requirements.md) | ~80 numbered requirements, open data OD-1..OD-10 |
| 02 | [acdc-front-end](02-acdc-front-end.md) | 24 V bus; Mean Well HRP-150-24 (alt. UHP-200-24) |
| 03 | [rail-5v3](03-rail-5v3.md) | LTC3833 controller, 5.25 V / 10 A, remote sense |
| 04 | [rail-3v3](04-rail-3v3.md) | LT8648S, 3.3 V / 10 A, two-stage OVP, protected output for the FireWire board |
| 05 | [rails-12v-24v](05-rails-12v-24v.md) | 24 V through TPS26600 eFuse; 12 V from LM76003 + eFuse |
| 06 | [sequencing-reset-protection](06-sequencing-reset-protection.md) | ADM1186-1 sequencer, brown-out, OVP/crowbars, fault latches, RESTART |
| 07 | [connectors-harness-mechanical](07-connectors-harness-mechanical.md) | Harness from the manual, JST VH, board 177.8 x 107.95 mm, meter procedure |
| 08 | [pcbway-layout-cost](08-pcbway-layout-cost.md) | PCBWay rules, ~US$ 1,200 delivered for 5 boards (estimate) |
| 09 | [test-and-bring-up-plan](09-test-and-bring-up-plan.md) | Bring-up, load tests, staged connection to the scanner |
| 10 | [alternatives-and-critical-review](10-alternatives-and-critical-review.md) | Verdict: not now; experiments first; risk register |
| 11 | [open-projects-and-reference-designs](11-open-projects-and-reference-designs.md) | Vintage-computer PSU replacements, TI TIDA designs, PN Labs Power Pal |

## Resumo (pt-BR)

- **Caminho atual (05/12): a solução barata** em [docs/pt-BR/solucao-barata-fonte.md](../../docs/pt-BR/solucao-barata-fonte.md), ATX só no 12 V + módulos redutores ajustáveis (~R$ 120). Esta placa fica em pausa.
- Arquitetura estudada: fonte certificada Mean Well de 24 V (HRP-150-24, R$ 539,78 em estoque na Mean Well Brasil) + placa própria com 5,3 V/10 A (LTC3833), 3,3 V/10 A (LT8648S), 12 V (LM76003) e 24 V direto do barramento por fusível eletrônico; sequenciador ADM1186-1, proteção de sobretensão por trilho com crowbar, travas de defeito e botão de reinício.
- Custo estimado da placa: ~US$ 1.200 entregue para 5 unidades, mais equipamento de teste. Muito acima das alternativas prontas (R$ 496 a 2.200).
- A revisão crítica recomenda não fazer a placa agora: primeiro medir correntes, contar falhas, testar carga mínima e rodar o scanner com fontes prontas. Projetos de computadores antigos já usam "Mean Well + adaptador" com sucesso.
- Antes de qualquer esquema há 14 contradições entre relatórios para resolver (listadas abaixo).

**Current path (5 Dec): the low-cost solution** in [docs/en/cheap-psu-solution.md](../../docs/en/cheap-psu-solution.md). This board stays paused.

## Plano em etapas / Staged plan with decision gates

| Gate | Experiment | Cost | Decision |
|---|---|---|---|
| 0 | Measure current per rail; 20 cold starts on the original PSU; 20 on a properly wired ATX (crimped terminals, not jumpers) | ~R$ 0 | Baseline failure rate |
| 1 | Dummy load on the original PSU: 2.5 Ω/25 W on 5.3 V, 56 Ω/5 W on 12 V; 20 starts | ~R$ 65 | If it always starts: minimum load is the cause; a fixed preload or a supply without minimum load fixes it |
| 2 | Temporary harness with four Mean Well single supplies (or HRP-150-24 + ready modules / Power Pal); 30 cold starts | R$ 496-2,200 | If the scanner always starts, the fault is the PPQ; if not, look at the main board's reset, not at supplies |
| 3 | Custom board (this study) | ~R$ 6,850 + test gear | Only if gate 2 shows a need for sequencing/PG/OVP or a drop-in fit that ready units cannot give |

## Conflicts between reports, to resolve before any schematic

- Output ground to chassis: 02 bonds it, 01 forbids it. Proposed: follow 01 (no bond on the custom board; the certified unit's own earthing stays as designed).
- 5.3 V maximum: 07 lets it exceed 5.3 V for cable-drop compensation; the manual's maximum is 5.3 V at the board. Proposed: regulate at the load with remote sense (03), never above 5.3 V at J18.
- 3.3 V OVP: 01 asks 3.70-3.90 V, the brief and 04 use below 3.6 V. Proposed: 3.51-3.58 V slow stage, ~3.60 V crowbar (04), and correct 01.
- 5.3 V OVP worst case 5.78 V (03) vs 5.75 V limit: needs a tighter divider or a separate comparator (06 already adds one per rail).
- Trim range vs OVP margin: 3.3 V trim limited to 3.15-3.39 V (04); same logic needed for 5.3 V.
- Current limit 12-14 A asked by 01 is not achievable with LT8648S (04): limit via eFuse/sense or relax 01.
- One converter family: LT8648S could cover both 3.3 V and 5.3 V (04), but LCSC price/stock is poor; LTC3833 (03) is cheaper. Decide on price and availability at Digi-Key/Mouser.
- Front-end start-up time 3 s (HRP-150-24) vs 2 s target (01, 09): relax the target or choose another unit.
- Board outline: 08 used 127 x 76 mm (wrong, that is the PPT-125); correct size 177.8 x 107.95 mm (07).
- 08 planned a 12-to-24 V converter that 01, 02 and 05 removed (24 V comes straight from the bus).
- 06 vs 01: discharge ~11 ms (not 1 ms); latch on first over-current (not 3 retries); 24 V undervoltage below the bus threshold; 1.03 s minimum off-time.
- Reset output (06): optional and unconnected by default; never wire it to CPU pin 110 (RESET is active high).
- Lamp/motor board type (LME vs LMF) unknown: on LMF models the main board's 3.3 V comes from the LMF board (01). Read the board marking before layout.
- 12 V tolerance: manual table +1/-0 V, Fig. 3-1 ±0.5 V; design targets ~12.5 V at the load (05).
