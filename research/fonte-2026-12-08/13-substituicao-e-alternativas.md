# 13 · Fonte do HP 815mfp: consertar, substituir ou contornar (comparação com preços no Brasil, 7/dez/2026)

Escopo: cinco caminhos para alimentar o scanner (Contex GB67M, placa principal SUCF01) no lugar da Mean Well PPQ-1003D original: (a) consertar a PPQ; (b) Mean Well atual de 4 saídas; (c) PPQ-1003D / HP Q1278-60072 importada, nova ou recondicionada; (d) ATX de qualidade + reguladores; (e) várias Mean Well de saída única.

Rótulos: **[fato, fonte, data]** = lido na página ou no PDF indicado, na data indicada. **[fato, trecho, data]** = só o trecho do buscador (a página não abriu ou caiu num captcha). **[dedução]** = raciocínio meu. **[estimativa]** = valor que eu calculei ou supus, sem preço lido. Os preços são de tabela, sem frete, vistos em 7/dez/2026, salvo outra data indicada. Câmbio: PTAX de venda de 7/dez/2026, **R$ 5,6706** [fato, Banco Central, Olinda PTAX, 07/12/2026].

Base no repositório (não repetida aqui): `research/psu/09-replacement-options-brazil.md` (5/dez), `docs/pt-BR/solucao-barata-fonte.md`, `design/psu-v2/01-requirements.md`, `design/psu-v2/10-alternatives-and-critical-review.md`, `design/psu-v2/12-decisoes.md`, `docs/pt-BR/hp815mfp-registro-de-testes.md`, `research/psu/13-…` e `14-…`.

---

## Resumo

1. **Nenhuma fonte Mean Well atual de 4 saídas tem 3,3 V + 5 V + 12 V + 24 V juntos.** A QP-150-3B (3,3/5/12/−12 V) é a mais próxima e está em estoque (R$ 922,91, 3 un.). Mas ela repete os pontos fracos da PPQ: 3,3 V por mag-amp, carga mínima de 3 A no 5 V, 12 V sem ajuste e partida de 1,8 s em 115 V. Não recomendo.
2. **A PPQ-1003 consta como "Discontinued" na Mean Well Austrália** [fato, meanwellaustralia.com.au, 07/12/2026]. Isso corrige o relatório 09, que só não a tinha achado nas listas globais de EOL.
3. **A peça HP Q1278-60072 existe à venda nos EUA**: recondicionada a US$ 80,96 (LPS, 2 unidades, 12 meses de garantia) e nova a US$ 217,53 (Wide Image). Fora do Remessa Conforme, o imposto de importação é de 60 %, mais 20 % de ICMS. Na porta, sai por cerca de **R$ 1.500 (recondicionada)** a **R$ 3.000 (nova)** [estimativa]. É o mesmo projeto de 20 anos. Serve sobretudo de teste diagnóstico: uma PPQ sabidamente boa parte sempre?
4. **Consertar a PPQ** custa pouco em peças (R$ 150–400 [estimativa]), mas não há causa identificada. Um recap profissional já falhou, e o controlador FAN4803CP-2 está obsoleto (Digi-Key: "no longer manufactured"; no Mercado Livre há lotes de origem duvidosa).
5. **ATX + reguladores** é o caminho mais barato (R$ 60–150 com a ATX que já existe). Os 3,3 V ficam bons com o fio de sense estendido ao J18. Os 5,3 V só saem de um conversor buck, que pode falhar em curto e jogar 12 V no trilho. Sem proteção projetada, é solução de bancada.
6. **Quatro Mean Well simples** (LRS-50-5, LRS-50-3.3, LRS-50-12 ou RS-25-12, RS-15-24 ou RS-50-24) custam **R$ 470–620** sem caixa. Todas ajustam para dentro das faixas do manual, nenhuma exige carga mínima e todas são certificadas. Os riscos: ordem de subida (cada uma leva até 2 s em 115 V) e ruído em carga leve (modo burst no 3,3 V e no 5 V).
7. **Curto prazo (para testar já):** manter a ATX só para o 12 V e o conversor de 24 V que já existe, e comprar uma **LRS-50-5 e uma LRS-50-3.3 no Mercado Livre** (cerca de R$ 250, entrega em dias). Ligar primeiro as LRS e depois o PS_ON da ATX. O trilho de 5,3 V deixa de depender de um buck sem proteção.
8. **Longo prazo:** as quatro Mean Well simples numa caixa fechada, com entrada CA única, fusíveis, terra em estrela, um relé no lado CC que libera todos os trilhos juntos e um crowbar de sobretensão no 5,3 V (a OVP da LRS-50-5 só garante desarme em 7,3 V). A placa psu-v2 só entra se o portão 2 mostrar que isso não basta.
9. Nada disto substitui as medições pendentes: corrente por trilho (OD-1), espaço no compartimento (OD-4) e captura da partida no osciloscópio. Elas decidem carga mínima, dissipação e encaixe.

---

## 0. Referência: o que qualquer solução precisa entregar

Faixas do manual, por trilho, como já registradas em `design/psu-v2/01-requirements.md` §4 (o manual privado não é copiado aqui):

| Trilho | Faixa exigida | Onde medir | Leitura com a ATX (teste 3) | Leitura com a PPQ (partida boa) |
|---|---|---|---|---|
| 3,3 V | 3,2–3,4 V | conector da fonte; "+3" na SUC | +3 = **3,16 V** (fora) | 3,23 V |
| 5,3 V | ≤ 5,3 V na fonte; ≥ 5,1 V na câmera; 5V_CAM 5,1–5,3 V | fonte / C46 da câmera / SUC | 5V_CAM = **4,98 V**, câmeras ≈ **4,9 V** (fora) | 5V_CAM 5,27 V; câmeras 5,25–5,35 V |
| +5 (derivado na SUC) | 4,9–5,2 V | SUC | **4,65 V** (fora) | 5,03 V |
| 12 V | 12,0–13,0 V (a Fig. 3-1 traz ±0,5 V) | fonte; 12V_CAM | dentro | 12,19 V |
| 24 V | 23–25 V | fonte; LMx J10 | — | — |

[fato, `docs/pt-BR/hp815mfp-registro-de-testes.md`, linhas 1, 3 e tabela de 7/dez] O +5 da SUC fica 0,24–0,33 V abaixo do 5V_CAM [fato, `01-requirements.md` C-6].

[dedução] Consequência: para o +5 ficar ≥ 4,9 V, o 5V_CAM precisa ficar ≥ ~5,15 V. Nenhuma fonte ATX dentro da norma (5 V no máximo 5,25 V no conector) garante isso depois da queda no chicote. Por isso toda opção abaixo precisa de um 5 V **ajustável** em ~5,3 V.

Correntes: tetos provisórios de 10 / 10 / 2 / 0,3 A (nominais da PPQ). O consumo real não foi medido (OD-1).

---

## (a) Consertar a PPQ-1003D

### Situação
- [fato, `research/psu/15-…`] A unidade já passou por oficina (etiqueta "LIGA FONTE", soldas refeitas, inclusive no FAN4803). [fato, `research/psu/11-…` L65 e registro de testes linha 16] Uma troca parcial de capacitores não resolveu.
- [fato, registro de testes, 7/dez] Continua precisando de 1 a 4 tentativas (replugando o J18) para partir.
- [fato, Digi-Key, https://www.digikey.be/en/products/detail/onsemi/FAN4803CP2/480464, trecho, 07/12/2026] O FAN4803CP2 aparece como "no longer manufactured". O FAN4803CS2 (SOIC) aparece como "Obsolete" [fato, Digi-Key, trecho, 07/12/2026].
- [fato, research/psu/13 e 14] As causas candidatas continuam sem prova: circuito de partida (15 kΩ, transistor 2SC4242, zener de 13,6 V, segundo relato de fórum de uma placa irmã), eletrolítico do VCC, carga mínima de 2 A no 5 V e o mag-amp do 3,3 V, trava de OVP (BT169D), realimentação (optoacoplador / TL431 / LM358) e capacitores de saída.

### Lista de peças e custo (troca "ampla" do que pode causar partida intermitente)

| Peça | Qtde | Preço visto / estimado | Fonte |
|---|---|---|---|
| FAN4803CP-2 (DIP-8) | 1 (comprar 5) | R$ 19,49 (1 pç) a R$ 29 (5 pç), "Grátis" | [fato, trecho, Mercado Livre via Google, 07/12/2026]; obsoleto, **risco de peça remarcada** |
| Eletrolítico do VCC (47–100 µF, 50 V, 105 °C, baixa ESR) | 1–2 | R$ 3–10 | [estimativa] |
| Eletrolítico principal 100 µF/450 V 105 °C | 1 | US$ 4,66 (Rubycon 450TXW100, Mouser) ou R$ 17,69 (genérico, Soldafria) | [fato, `research/psu/05-…`, 05/12/2026] |
| Eletrolíticos do secundário (5 V, 3,3 V, 12 V, 24 V; ~10–14 peças, de marca) | 10–14 | R$ 60–200 (ex.: 680 µF/16 V a R$ 2,25 sem marca na Proesi; Rubycon 50ZLH470 a R$ 48,30 na Ecotron) | [fato, `research/psu/05-…`, 05/12/2026]; total [estimativa] |
| Optoacopladores (PC817/PC123, faixa de CTR conferida) | 2 | US$ 0,69–0,83 cada (Mouser) | [fato, `research/psu/05-…`] |
| TL431 / referência SHR1 | 1–2 | R$ 1–3 | [estimativa] |
| SCR BT169D (trava de OVP) | 1 | R$ 3–6 | [estimativa] |
| 2SC4242 + zener de 13,6 V + resistor de partida de 15 kΩ/2 W | 1 conj. | R$ 10–25 | [estimativa]; valores do relato romeno, **a conferir na placa** |
| Carga de teste (2,5 Ω/50 W de alumínio + 56 Ω/5 W) | 1 conj. | ~R$ 65 | [estimativa, portão 1 do `design/psu-v2/README.md`] |
| **Total em peças** | | **≈ R$ 150–400** | [estimativa] |

### Avaliação

| Critério | Resultado |
|---|---|
| Faixas do manual | Sim, por projeto: 5 V ajusta de 4,75 a 5,5 V, 3,3 V de 3,14 a 3,63 V [fato, datasheet PPQ-1003, `research/psu/09-…` §1]. O 12 V e o 24 V não ajustam (+7/−2 % e ±6 %) |
| Ruído | O original, conhecido (as câmeras funcionam com ele) |
| Partida | **O próprio defeito.** Setup de 800 ms/50 ms; 2 A mínimos no 5 V; 3,3 V por mag-amp sensível a carga leve [fato, `research/psu/14-…`] |
| Segurança | Fonte certificada original, mas já mexida por oficina e com 20+ anos (carimbo 0309) |
| Montagem | Encaixe direto (mesmo lugar e chicote) |
| Custo total | R$ 150–400 em peças + horas de bancada; sem garantia de cura |
| Prazo | Peças nacionais em 2–7 dias; diagnóstico de 1–3 semanas (precisa do osciloscópio e, para medir o primário, de sonda diferencial ou transformador isolador) |

[dedução] Vale como projeto paralelo de aprendizado e para ter uma fonte de reserva. Não vale como caminho principal enquanto a causa não for isolada. O teste de carga mínima (portão 1, R$ 65) é o único passo barato que pode revelar uma correção simples, como um resistor de dreno permanente no 5 V.

---

## (b) Mean Well atual de 4 saídas

### O que existe hoje (datasheets oficiais lidos em 07/12/2026)

| Modelo | Saídas | Faixas de corrente (mín.–máx.) | Ajuste | Tolerância 12 V / 24 V | Setup em 115 V | Tamanho | Fonte |
|---|---|---|---|---|---|---|---|
| **QP-150-3B** | 5 V 10 A / 3,3 V 10 A / 12 V 5 A / −12 V 0,6 A | 5 V **3**–15 A; 3,3 V 0–15 A; 12 V **0,4**–5 A | 5 V 4,75–5,5; 3,3 V 3,14–3,63 | 12 V ±5–6 % (tabela do PDF extraída com colunas embaralhadas) | **1800 ms**, subida 50 ms | 199 × 99 × 50 mm, bornes | [fato, https://www.meanwell.com/Upload/PDF/QP-150/QP-150-SPEC.PDF, rev. 2024-09-02, 07/12/2026] |
| QP-150-3D | 5 / 3,3 / **24 V 2,5 A** / −12 V | 24 V 0,3–3 A | igual | 24 V ±6 % | 1800 ms | igual | mesma |
| QP-100-3B | 5 V 8 A / 3,3 V 8 A / 12 V 2,2 A / −12 V | 5 V **2**–10 A; 12 V 0,3–3 A | igual | 12 V ±6 % | 1800 ms | 199 × 99 × 50 mm | [fato, https://www.meanwell.com/Upload/PDF/QP-100/QP-100-SPEC.PDF, 07/12/2026] |
| QP-100D | 5 / **12 V 2,4 A** / **24 V 1 A** / −12 V (sem 3,3 V) | 24 V 0,3–2 A | 5 V 4,75–5,5; 12 V 11,4–13,2 | 24 V ±6 % | 1800 ms | igual | mesma |
| **RQ-125D** | 5 V 8 A / 12 V 2,5 A / 24 V 2 A / −12 V (sem 3,3 V) | **todas a partir de 0 A** (nota: 5 V > 10 % da nominal para cumprir a tolerância) | só 5 V, 4,75–5,5 | 12 V **+10/−1 %**; 24 V **±8 %** | 1200 ms, subida 30 ms | 199 × 98 × 38 mm | [fato, https://www.meanwell.com/Upload/PDF/RQ-125/RQ-125-SPEC.PDF, rev. 2024-11-22, 07/12/2026] |
| MPQ-200D (médica) | 5 V 3–18 A / 24 V / 12 V / −12 V (sem 3,3 V) | 5 V mín. 3 A | — | — | — | — | [fato, trecho do catálogo Mean Well, 07/12/2026]; sem oferta no Brasil encontrada |
| QP-320D | 5 V 2,5–20 A / 12 V / 24 V / −12 V (sem 3,3 V) | 5 V mín. 2,5 A | — | — | — | 215 × 115 × 50 mm | idem |

- [fato, QP-150-SPEC, diagrama de blocos] O canal de 3,3 V (V2) da QP-150 sai de um **mag-amp** ("MA RECTIFIERS"), como na PPQ. A OVP trava ("re-power on to recover").
- [fato, RQ-125-SPEC] Na RQ-125, a entrada é escolhida por chave (88–132 / 176–264 VCA), sem PFC, e a OVP é do tipo hiccup.
- [dedução] **Nenhum modelo cobre 3,3 + 5 + 12 + 24 V.** Usar o −12 V como +12 V exigiria uma saída flutuante, mas o −12 V tem o comum compartilhado. Não serve.

### Preço e disponibilidade no Brasil

| Item | Preço | Estoque | Fonte |
|---|---|---|---|
| QP-150-3B | R$ 922,91 (R$ 895,22 no PIX) | **3 em estoque** | [fato, Mean Well Brasil, busca "QP-150", 07/12/2026] |
| QP-150-3B (Mercado Livre, loja oficial) | R$ 1.054 | ? | [fato, trecho, 07/12/2026] |
| QP-150-3D | R$ 922,91 | sem rótulo de estoque (em 05/12: sob encomenda, 45 dias úteis) | [fato, Mean Well Brasil, 07/12/2026; `research/psu/09-…`] |
| QP-100-3B/-3D | não encontrada; só a QP-100C (5/15/−5/−15 V) a R$ 851,56 | — | [fato, Mean Well Brasil, 07/12/2026] |
| RQ-125D | R$ 551,36, sob encomenda (~23/12) | — | [fato, fontesmeanwell.com.br, `research/psu/09-…`, 05/12/2026] |
| RT-125D (5/24/12 V) | R$ 379,11 | em 07/12 sem rótulo de estoque (em 05/12: 1 un.) | [fato, Mean Well Brasil, 07/12/2026] |
| Complementos: LRS-50-3.3 / RS-15-24 / RS-50-24 | ver opção (e) | | |

### Avaliação das combinações viáveis

| Combinação | Faixas do manual | Ruído | Partida | Custo | Prazo |
|---|---|---|---|---|---|
| QP-150-3B + RS-15-24 (ou RS-50-24) | 3,3 e 5 V ajustáveis ✔; 12 V fixo, ±5–6 % = 11,3–12,7 V, **pode ficar abaixo de 12,0 V** ✘; 24 V ✔ (ajustável) | 100 mV no 5/3,3 V; 150 mV no 12 V | **Mesma família de risco da PPQ:** mag-amp no 3,3 V, 3 A mínimos no 5 V, 0,4 A no 12 V, 1,8 s de setup | R$ 1.016–1.103 | imediato (3 un.) |
| RQ-125D + LRS-50-3.3 | 5 V ✔; 12 V 11,9–13,2 V ≈ ✔; 24 V ±8 % = 22,1–25,9 V **pode sair de 23–25 V** ✘ (sem ajuste); 3,3 V ✔ | 80 / 120 / 150 mV | sem carga mínima ✔; 1,2 s + 2 s (duas unidades) | ≈ R$ 650–695 | ~2–3 semanas |
| RT-125D + LRS-50-3.3 | 5 V ✔; 24 V exige 0,4 A mínimos (o scanner usa ~0,3 A) ✘ sem resistor de dreno | — | duas unidades | ≈ R$ 523 | incerto |

- Montagem: todas são **maiores** que o envelope da PPQ (177,8 × 107,95 × 40 mm, quadro aberto) em comprimento e/ou altura [fato, datasheets; dedução sobre o encaixe]. Usam bornes de parafuso, então o chicote é refeito. O encaixe depende da medição OD-4.
- Segurança: unidades fechadas, certificadas (UL/TUV 62368-1), com PFC na QP-150 [fato, datasheets].

[dedução] **Veredito (b):** a QP-150-3B é a única "caixa única" em estoque, mas troca um mag-amp com carga mínima por outro. Se o defeito da PPQ for de partida em carga leve, a QP-150 pode herdá-lo, e ela custa o dobro da opção (e). A RQ-125D é melhor tecnicamente (sem carga mínima), mas não tem 3,3 V e o 24 V tem tolerância larga.

---

## (c) PPQ-1003D / HP Q1278-60072, usada ou nova, importada

| Oferta | Estado | Preço | Observação | Fonte |
|---|---|---|---|---|
| LPS Computer (EUA) | **recondicionada, testada ligada, 12 meses de garantia** | **US$ 80,96** | "Only 2 left"; envio no dia seguinte; não pede núcleo de troca | [fato, https://www.lpscomputer.com/products/q1278-60001-designjet-815mfp-scanner-power-supply, 07/12/2026] |
| Wide Image Solutions (EUA) | nova | US$ 217,53 | "Includes power supply and the IC Power Filter"; serve 815mfp/4200/CC800/4500/5500mfp | [fato, wideimagesolutions.com, 07/12/2026] |
| PartsHere (EUA) | nova | US$ 215,27 | | [fato, trecho, partshere.com, 07/12/2026] |
| eBay | usada | US$ 89,06, "free shipping" (destino não lido) | | [fato, trecho, ebay.com, 07/12/2026] |
| PPQ-1003D Mean Well (avulsa) | nova | US$ 99,99, "3 month" de prazo | anúncio agregado; estoque real não confirmado | [fato, trecho, octopart.com, 07/12/2026] |
| Mean Well Austrália | — | — | série PPQ-1003 marcada **"Discontinued"** | [fato, https://www.meanwellaustralia.com.au/products/PPQ-1003, 07/12/2026] |
| Lojas brasileiras / Mercado Livre | — | nenhuma oferta da PPQ-1003D ou da Q1278-60072 encontrada | | [fato, buscas de 05 e 07/12/2026] |

**Custo na porta** [estimativa]: lojas fora do Remessa Conforme pagam 60 % de imposto de importação sem desconto, mais ICMS (20 % em SP, "por dentro") [fato, trecho, usepicnic.com e brasilbitcoin.com.br, regras de 2026, 07/12/2026]. O fator fica em ≈ 1,6 / 0,8 = **2,0 × (preço + frete)**. Com frete EUA→BR de US$ 40–70 [estimativa, não cotado]:
- LPS recondicionada: (80,96 + 40…70) × 2 ≈ US$ 242–302 → **R$ 1.370–1.710**.
- Nova (Wide Image): (217,53 + 40…70) × 2 ≈ US$ 515–575 → **R$ 2.920–3.260**.
- Prazo: 2–6 semanas, mais a alfândega.

| Critério | Resultado |
|---|---|
| Faixas do manual | Sim, por projeto (como em (a)) |
| Ruído | Original |
| Partida | [dedução] Mesmo projeto, mesma carga mínima e mesmo mag-amp. Uma unidade recondicionada pode ter folga maior e partir sempre, mas também pode ter os mesmos limites com 20 anos de envelhecimento. Uma "nova" de estoque antigo tem eletrolíticos envelhecidos na prateleira |
| Segurança | Certificada; recondicionamento de terceiros |
| Montagem | Encaixe direto [dedução: a Q1278-60072 deve ser a PPQ-1003D (peça Contex 0080A058R01); não confirmei pela foto] |
| Custo / prazo | R$ 1.400–3.300; 2–6 semanas |

[dedução] **Valor diagnóstico alto:** se uma Q1278-60072 boa partir 30/30 vezes no nosso scanner, o defeito é desta unidade de PPQ e não uma sensibilidade da SUCF01 ao tipo de fonte. Como solução, porém, custa 3× a opção (e) e prolonga a dependência de uma peça fora de linha.

---

## (d) ATX de qualidade + reguladores para 5,3 V e 3,3 V

### Peças
| Item | Preço | Fonte |
|---|---|---|
| ATX do HP (já existe) | R$ 0 | — |
| ou ATX nova com DC-DC (3,3 e 5 V regulados à parte), ex.: MSI MAG A550BN | R$ 278–339 (Kabum, marketplace) | [fato, trecho, kabum.com.br, 07/12/2026]; "circuito DC-to-DC" [fato, trecho, buscape.com.br, 07/12/2026] |
| Buck 12 → 5,3 V "300 W 20 A" (módulo) | R$ 42–50 | [fato, trecho, Mercado Livre, 07/12/2026] |
| ou Mean Well SD-50A-5 (CC-CC certificado, entrada 9,2–18 V, 5 V 10 A) | R$ 369,13, sem estoque indicado | [fato, Mean Well Brasil, 07/12/2026]; faixa de ajuste **não lida** |
| 3,3 V: fio de sense da ATX (pino 13) estendido até o J18 | R$ 0 | [fato, `research/psu/09-…` §6] |
| 24 V: conversor CY12S24V5A4L (já existe) ou XL6009 | R$ 0 / R$ 10,90 | [fato, `solucao-barata-fonte.md`; `09-…` §6] |
| Fusíveis, porta-fusíveis, TVS | ~R$ 20 | [fato, `solucao-barata-fonte.md`] |
| Proteção de sobretensão projetada (crowbar) | não orçada | [fato, revisão de 7/dez em `solucao-barata-fonte.md`] |

### Avaliação
| Critério | Resultado |
|---|---|
| Faixas do manual | 3,3 V ✔ com o sense no J18 [dedução] ou com um segundo buck; 5,3 V ✔ **só com buck** (a ATX vai até 5,25 V no conector, e o +5 da SUC cai a 4,65 V [fato, teste 3]); 12 V ≈ ✔ (ATX ±5 %, típico 12,0–12,2 V; no 12V_CAM pode passar a < 12,0 V com queda no fio, sem ajuste) [dedução]; 24 V ✔ (ajustável) |
| Ruído | ATX: 50 mV p-p no 3,3/5 V e 120 mV no 12 V pela norma [fato, `research/psu/09-…`, Wikipedia ATX]; buck barato: **desconhecido**, provavelmente pior; pôr um LC na saída do 5,3 V e medir com osciloscópio no J18 |
| Partida | **A melhor evidência que temos:** com ATX o scanner parte de primeira em todos os testes de 4–7/dez [fato, registro de testes]. O buck acrescenta o próprio soft-start (ms); a ordem relativa muda, mas a ATX faz todos os trilhos subirem juntos |
| Segurança | ATX certificada; os módulos não. Falha típica do buck: chave em curto põe 12 V no 5,3 V. A OVP da ATX não enxerga isso. TVS + fusível **não garante** proteção [fato, revisão de 7/dez] |
| Montagem | Chicote de bancada; a ATX fica fora do scanner |
| Custo total | **R$ 60–150** com a ATX existente; R$ 350–450 com ATX nova; R$ 700+ com SD-50A-5 no lugar do buck |
| Prazo | Imediato a 3 dias |

[dedução] Ótima para **testes funcionais** (FireWire, console, câmeras). Como solução permanente, só com proteção de sobretensão projetada e ensaiada no 5,3 V, o que traz de volta o trabalho da psu-v2.

---

## (e) Várias Mean Well de saída única

### Peças e preços (07/12/2026)
| Trilho | Modelo | Ajuste | OVP | Ripple máx. | Preço | Estoque | Fonte |
|---|---|---|---|---|---|---|---|
| 5,3 V | **LRS-50-5** (5 V 10 A) | 4,5–5,5 V | 5,9–7,3 V (trava) | 80 mV | R$ 150,90 (Mercado Livre) / R$ 143,91 (Mean Well Brasil) | ML: anúncio com "+50 vendidos" [trecho]; MWB: sem rótulo (05/12: 45 dias úteis) | [fato, LRS-50-SPEC rev. 2025-04-07, 07/12/2026]; preços [fato, trecho ML / MWB, 07/12/2026] |
| 3,3 V | **LRS-50-3.3** (3,3 V 10 A, 33 W) | 2,97–3,6 V | 3,8–4,45 V (trava) | 80 mV | R$ 96,90 (ML) / R$ 143,91 (MWB) | ML: [trecho]; MWB: sem rótulo (05/12: 20 dias úteis) | idem |
| 3,3 V alt. | RS-50-3.3 | — | — | — | R$ 109,90 (ML, frete grátis) | [trecho] | [fato, trecho ML, 07/12/2026] |
| 12 V | **LRS-50-12** (4,2 A) | 10,2–13,8 V | 13,8–17,2 V | 120 mV | R$ 130,76 (avulsa) ou **kit 2 un. R$ 261,52 – 3 em estoque** | MWB | [fato, MWB, 07/12/2026] |
| 12 V alt. | RS-25-12 (2,1 A) | 10,8–13,2 V | — | — | R$ 114,96 | sob encomenda (05/12) | [fato, `09-…`] |
| 24 V | **RS-15-24** (0,625 A) | 22–27,6 V | — | — | R$ 92,82 | sem rótulo (05/12: 77 un.) | [fato, MWB, 07/12/2026] |
| 24 V alt. | RS-50-24 (2,2 A) | — | — | — | R$ 180,48 | **4 em estoque** | [fato, MWB, 07/12/2026] |
| 24 V alt. | LRS-35-24 | — | — | — | R$ 119,13 (MWB) / R$ 143,90 (ML) | — | [fato, MWB / trecho ML, 07/12/2026] |

Total: **R$ 470–620** em fontes (ex.: ML LRS-50-5 + ML LRS-50-3.3 + RS-25-12 + RS-15-24 ≈ R$ 455; tudo na MWB ≈ R$ 510). Somando caixa, entrada CA com fusível e chave, bornes, fios de 1,5 mm² e relé(s) CC (~R$ 80–150 [estimativa]): **≈ R$ 550–770**.

### Avaliação
| Critério | Resultado |
|---|---|
| Faixas do manual | **Todas ✔ por ajuste independente:** 5 V a ~5,30 V nos bornes (câmera ≥ 5,1 V; 5V_CAM ~5,2 V → +5 ≈ 4,95 V) [dedução]; 3,3 V a ~3,32 V no J18; 12 V a 12,40 V (janela do `12-decisoes.md` #14); 24 V a 24,0 V. Tolerância de fábrica ±1–3 % [fato, LRS-50-SPEC] |
| Ruído | 80 mV (3,3/5 V), 120 mV (12 V); **com 0–50 % de carga o 3,3 V e o 5 V entram em modo burst e o ripple pode passar da especificação** [fato, LRS-50-SPEC nota 7]. Se o consumo real do 5 V ficar abaixo de 5 A (OD-1), avaliar um LC na saída ou a EPS-65-5 [dedução; `09-…` §3.3] |
| Partida | Sem carga mínima ✔. Setup **2000 ms em 115 VCA**, subida 30 ms, medido em partida a frio; ligar e desligar rápido aumenta o tempo [fato, LRS-50-SPEC notas 1 e 6]. Quatro unidades sobem em instantes diferentes (dezenas a centenas de ms de diferença) [dedução]. Mitigação: um relé (ou MOSFET) por trilho, comandados juntos, que fecha 3–5 s depois da CA, quando todas já estão estáveis; assim o scanner vê uma borda única e rápida, parecida com a da ATX [dedução] |
| Segurança | Fontes certificadas (UL/TUV 62368-1, 4 kVCA entrada-saída) [fato, LRS-50-SPEC]. **Ponto fraco:** a OVP da LRS-50-5 vai até 7,3 V, acima do máximo absoluto de 6,5 V do 386EX [fato, `01-requirements.md` §6], então um crowbar externo no 5,3 V continua recomendado. Os bornes das LRS/RS têm rede exposta: precisam de tampa e de terra (FG) em cada carcaça |
| Montagem | Quatro caixas: três de 99 × 82 × 30 mm + uma de 62,5 × 51 × 28 mm [fato, datasheets]. **Não cabe** no envelope da PPQ sem medir o compartimento (OD-4) [dedução]; caixa externa ao lado do scanner é o mais simples. Terra em estrela no conector do scanner; 5 V, 3,3 V e GND com condutores dobrados (como os 3 pinos por trilho da PPQ) |
| Custo total | ≈ R$ 550–770 com caixa e relé |
| Prazo | 2–7 dias se 5 V e 3,3 V vierem do Mercado Livre e 12/24 V do estoque da MWB (kit LRS-50-12, RS-50-24); 20–45 dias úteis se tudo for por encomenda na MWB |

---

## Quadro comparativo

| | (a) Consertar PPQ | (b) QP-150-3B + 24 V | (c) Q1278-60072 importada | (d) ATX + buck | (e) 4 × Mean Well |
|---|---|---|---|---|---|
| 3,3 V na faixa | sim (ajuste) | sim | sim | sim (sense ou buck) | sim |
| 5,3 V na faixa | sim | sim | sim | só com buck | sim |
| 12 V na faixa | sim (fixo) | **arriscado** (fixo, ±5–6 %) | sim (fixo) | quase (fixo, ±5 %) | sim (ajuste) |
| 24 V na faixa | sim (fixo) | sim | sim | sim | sim |
| Carga mínima | **2 A no 5 V** | **3 A no 5 V, 0,4 A no 12 V** | 2 A no 5 V | ATX: depende do modelo | nenhuma |
| Partida | é o defeito | mesma família de risco (mag-amp, 1,8 s) | incerta (mesmo projeto) | **comprovada** (ATX) | 2 s + espalhamento; resolver com relé CC |
| Ruído | original | 100–150 mV | original | buck desconhecido | 80–150 mV; burst em carga leve |
| Segurança | certificada, velha | certificada | certificada, recondicionada | **módulo sem proteção** | certificada; OVP do 5 V alta |
| Encaixe | direto | maior que a PPQ | direto | bancada | caixa externa |
| Custo | R$ 150–400 (+ horas) | R$ 1.016–1.103 | R$ 1.400–3.300 | R$ 60–150 | R$ 550–770 |
| Prazo | 1–3 semanas | imediato | 2–6 semanas | imediato | 2–7 dias (ML) / 20–45 dias úteis |

---

## Recomendação

### Curto prazo: para testar já (esta semana)

1. **Hoje, R$ 0:** seguir com a ATX do HP nos testes de FireWire e console, que não dependem do 5,3 V exato. Estender o fio de sense de 3,3 V (pino 13, marrom) até o 3,3 V do J18, o que deve levar o +3 de 3,16 para ~3,3 V [dedução; `09-…` §6].
2. **Comprar no Mercado Livre uma LRS-50-5 e uma LRS-50-3.3 (≈ R$ 250, 2–5 dias).** Ajustar a LRS-50-5 em ~5,30 V nos bornes, conferindo ≥ 5,1 V na C46 da câmera e +5 ≥ 4,9 V na SUC, e a LRS-50-3.3 em 3,30–3,35 V no J18. O 12 V continua vindo da ATX e o 24 V do conversor que já existe. Ordem: ligar a CA das duas LRS, esperar ≥ 3 s e então fechar o PS_ON da ATX. Terra comum em estrela no J18.
   - [dedução] Por que isto em vez dos dois bucks de R$ 50: o 5,3 V e o 3,3 V passam a sair de fontes certificadas com OVP própria, sem o modo de falha "12 V no trilho de 5,3 V". Custa ~R$ 150 a mais e reaproveita as peças na solução definitiva (e).
   - Ensaio antes de ligar ao scanner: as LRS com carga resistiva, medindo tensão, ripple (osciloscópio) e tempo de subida; depois 30 partidas a frio com o scanner (portão 2).
3. **Opcional e diagnóstico:** se as 30 partidas com a fonte nova saírem limpas, a suspeita fica na PPQ. Uma Q1278-60072 recondicionada (LPS, US$ 80,96, ≈ R$ 1.400–1.700 na porta) só vale para confirmar se "PPQ boa = partida boa" interessar ao projeto de longo prazo ou ao segundo scanner (Hawk-Eye).

### Longo prazo

**Opção (e) completa numa caixa:** LRS-50-5 + LRS-50-3.3 (as do curto prazo) + LRS-50-12 (ou RS-25-12) + RS-15-24 (ou RS-50-24). Entrada CA única com fusível e chave; tampa sobre os bornes de rede; terra em todas as carcaças. No lado CC, um conjunto de relés (ou MOSFETs) acionado junto, 3–5 s depois da CA, e uma descarga ativa ao desligar. **Crowbar de sobretensão no 5,3 V** (e, se possível, no 3,3 V), porque a OVP da LRS-50-5 só garante desarme em 7,3 V. Chicote novo com conectores padrão, como decidido em `12-decisoes.md` #13. Custo ≈ R$ 550–770.

- A placa **psu-v2** fica reservada para o caso em que o portão 2 mostre que o scanner precisa de sequência, power-good ou proteção que a caixa de fontes simples não dá (`design/psu-v2/10-…` §1.3).
- Alternativa se o espaço pesar mais que a tolerância: **RQ-125D + LRS-50-3.3** (duas caixas, sem carga mínima, ≈ R$ 650–695). Antes, medir se o 24 V real da unidade fica dentro de 23–25 V, porque a especificação permite ±8 %.
- Não recomendo a QP-150-3B: preço alto, mesma arquitetura de partida da PPQ, 12 V sem ajuste.

---

## O que não consegui confirmar

- Preços e estoque reais no Mercado Livre: as páginas de anúncio caíram num captcha; os valores são do trecho do buscador.
- Se a LPS Computer envia para o Brasil e quanto custa o frete; se a Q1278-60072 é exatamente uma PPQ-1003D (a foto não foi conferida).
- A tolerância do 12 V da QP-150-3B por coluna (a tabela do PDF veio embaralhada; o intervalo de 5–6 % é a leitura possível).
- A faixa de ajuste do SD-50A-5 e se ele está em estoque.
- Se a MSI MAG A550BN mantém o fio de sense do 3,3 V no conector de 24 pinos (é o normal da norma ATX, mas não li o manual).
- Correntes reais por trilho (OD-1) e espaço no compartimento (OD-4): elas decidem burst, carga mínima, dissipação e encaixe de todas as opções.
- A sensibilidade da SUCF01 à ordem e ao intervalo de subida dos trilhos (precisa da captura de partida no osciloscópio).
