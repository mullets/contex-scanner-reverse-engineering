# Fonte nova (psu-v2): estudo de projeto, 5/dez/2026

Situação (5/dez, noite): **esquema retomado no Flux**, com as contradições fechadas no [relatório 12](12-decisoes.md). Encomendar placa continua dependendo dos portões abaixo.

Situação anterior: **estudo de projeto, pausado no portão 0.** Nada foi montado, simulado ou encomendado. A revisão crítica (relatório 10) recomenda fazer primeiro os testes baratos; a placa própria só vale se eles mostrarem que o scanner precisa do que ela acrescenta.

**Caminho atual (05/12): a solução barata** em [docs/pt-BR/solucao-barata-fonte.md](../../docs/pt-BR/solucao-barata-fonte.md), ATX só no 12 V + módulos redutores ajustáveis (~R$ 120). Esta placa fica em pausa.

## Resumo

- Arquitetura estudada: fonte certificada Mean Well de 24 V (HRP-150-24, R$ 539,78 em estoque na Mean Well Brasil) + placa própria com 5,3 V/10 A (LTC3833), 3,3 V/10 A (LT8648S), 12 V (LM76003) e 24 V direto do barramento por fusível eletrônico; sequenciador ADM1186-1, proteção de sobretensão por trilho com crowbar, travas de defeito e botão de reinício.
- Custo estimado da placa: ~US$ 1.200 entregue para 5 unidades, mais equipamento de teste. Muito acima das alternativas prontas (R$ 496 a 2.200).
- A revisão crítica recomenda não fazer a placa agora: primeiro medir correntes, contar falhas, testar carga mínima e rodar o scanner com fontes prontas. Projetos de computadores antigos já usam "Mean Well + adaptador" com sucesso.
- Antes de qualquer esquema há 14 contradições entre relatórios para resolver (listadas abaixo).

## Relatórios

| # | Relatório | Assunto |
|---|---|---|
| 01 | [requisitos](01-requirements.md) | ~80 requisitos numerados, dados em aberto OD-1 a OD-10 |
| 02 | [entrada CA/CC](02-acdc-front-end.md) | Barramento de 24 V; Mean Well HRP-150-24 (alt. UHP-200-24) |
| 03 | [trilho 5,3 V](03-rail-5v3.md) | Controlador LTC3833, 5,25 V / 10 A, sensor remoto |
| 04 | [trilho 3,3 V](04-rail-3v3.md) | LT8648S, 3,3 V / 10 A, sobretensão em dois estágios, saída protegida para a placa FireWire |
| 05 | [trilhos 12 V e 24 V](05-rails-12v-24v.md) | 24 V por fusível eletrônico TPS26600; 12 V por LM76003 + fusível eletrônico |
| 06 | [sequência, reset e proteção](06-sequencing-reset-protection.md) | Sequenciador ADM1186-1, subtensão, sobretensão/crowbar, travas de defeito, RESTART |
| 07 | [conectores, chicote e mecânica](07-connectors-harness-mechanical.md) | Chicote pelo manual, JST VH, placa 177,8 x 107,95 mm, procedimento de medição |
| 08 | [layout e custo PCBWay](08-pcbway-layout-cost.md) | Regras da PCBWay, ~US$ 1.200 entregue para 5 placas (estimativa) |
| 09 | [plano de testes e partida](09-test-and-bring-up-plan.md) | Primeira energização, testes de carga, ligação em etapas ao scanner |
| 10 | [alternativas e revisão crítica](10-alternatives-and-critical-review.md) | Veredito: agora não; testes primeiro; registro de riscos |
| 11 | [projetos abertos e referências](11-open-projects-and-reference-designs.md) | Substitutos de fontes de computadores antigos, projetos TI TIDA, PN Labs Power Pal |
| 12 | [decisões](12-decisoes.md) | As 14 contradições fechadas; esquema destravado (5/dez) |
| 13 | [lições do Hackaday e conectores](13-licoes-hackaday-e-conectores.md) | 6 projetos de fonte revistos; conectores Mini-Fit Jr. provisórios |
| — | [esquema em KiCad](kicad/README.md) | v1 rascunho: 9 folhas, 199 peças, PDF e lista de materiais (5/dez) |

## Plano em etapas, com portões de decisão

| Portão | Teste | Custo | Decisão |
|---|---|---|---|
| 0 | Medir corrente por trilho; 20 partidas a frio na fonte original; 20 numa ATX bem ligada (terminais crimpados, não jumpers) | ~R$ 0 | Taxa de falha de referência |
| 1 | Carga de teste na fonte original: 2,5 Ω/25 W no 5,3 V, 56 Ω/5 W no 12 V; 20 partidas | ~R$ 65 | Se sempre partir: a causa é carga mínima; uma pré-carga fixa ou fonte sem carga mínima resolve |
| 2 | Chicote provisório com fontes prontas (solução barata, quatro Mean Well simples, ou HRP-150-24 + módulos / Power Pal); 30 partidas a frio | R$ 120 a 2.200 | Se o scanner sempre partir, o defeito é a PPQ; se não, olhar o reset da placa principal, não as fontes |
| 3 | Placa própria (este estudo) | ~R$ 6.850 + equipamento de teste | Só se o portão 2 mostrar necessidade de sequência/PG/sobretensão ou encaixe direto que fontes prontas não dão |

## Contradições entre relatórios, a resolver antes de qualquer esquema

- Terra da saída no chassi: 02 liga, 01 proíbe. Proposta: seguir 01 (sem ligação na placa própria; o aterramento da fonte certificada fica como projetado).
- Máximo do 5,3 V: 07 deixa passar de 5,3 V para compensar a queda no cabo; o máximo do manual é 5,3 V na placa. Proposta: regular na carga com sensor remoto (03), nunca acima de 5,3 V no J18.
- Sobretensão do 3,3 V: 01 pede 3,70-3,90 V; o briefing e 04 usam abaixo de 3,6 V. Proposta: estágio lento 3,51-3,58 V, crowbar em ~3,60 V (04), e corrigir 01.
- Pior caso da sobretensão do 5,3 V em 5,78 V (03) contra limite de 5,75 V: precisa de divisor mais apertado ou comparador separado (06 já põe um por trilho).
- Faixa de ajuste contra margem da sobretensão: ajuste do 3,3 V limitado a 3,15-3,39 V (04); a mesma lógica é necessária no 5,3 V.
- Limite de corrente de 12-14 A pedido por 01 não é possível com o LT8648S (04): limitar por fusível eletrônico/resistor de medição ou relaxar 01.
- Uma família de conversor: o LT8648S cobriria 3,3 V e 5,3 V (04), mas preço e estoque na LCSC são ruins; o LTC3833 (03) é mais barato. Decidir por preço e disponibilidade na Digi-Key/Mouser.
- Tempo de partida da entrada 3 s (HRP-150-24) contra meta de 2 s (01, 09): relaxar a meta ou escolher outra fonte.
- Contorno da placa: 08 usou 127 x 76 mm (errado, é a PPT-125); o tamanho certo é 177,8 x 107,95 mm (07).
- 08 previa um conversor de 12 para 24 V que 01, 02 e 05 retiraram (o 24 V vem direto do barramento).
- 06 contra 01: descarga de ~11 ms (não 1 ms); trava na primeira sobrecorrente (não 3 tentativas); subtensão do 24 V abaixo do limiar do barramento; tempo mínimo desligado de 1,03 s.
- Saída de reset (06): opcional e desligada por padrão; nunca ligar ao pino 110 da CPU (o RESET é ativo em nível alto).
- Tipo da placa de lâmpada/motor (LME ou LMF) desconhecido: nos modelos LMF o 3,3 V da placa principal vem da LMF (01). Ler a marcação da placa antes do layout.
- Tolerância do 12 V: tabela do manual +1/-0 V, Fig. 3-1 ±0,5 V; o projeto mira ~12,5 V na carga (05).

---

## English summary

Design study, paused at gate 0; nothing built, simulated or ordered. Current path is the low-cost solution ([docs/en/cheap-psu-solution.md](../../docs/en/cheap-psu-solution.md)). Studied architecture: certified Mean Well 24 V front end (HRP-150-24) plus a custom board with 5.3 V/10 A (LTC3833), 3.3 V/10 A (LT8648S), 12 V (LM76003) and 24 V through an eFuse; ADM1186-1 sequencer, per-rail OVP crowbars, fault latches. Estimated ~US$ 1,200 delivered for 5 boards. The critical review recommends cheap experiments first (gates 0-2 above). Fourteen inter-report conflicts are listed above and must be resolved before any schematic. Reports 01-11 are linked in the table above; each is in Portuguese, with the English original in a `.en.md` file next to it.
