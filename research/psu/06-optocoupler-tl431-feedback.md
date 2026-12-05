# 06 — Malha de realimentação isolada (optoacoplador + referência tipo TL431): envelhecimento, diagnóstico, troca correta

English version: [06-optocoupler-tl431-feedback.en.md](06-optocoupler-tl431-feedback.en.md)

Escopo: Mean Well PPQ-1003D (3,3 V / 5 V regulados, 12 V / 24 V auxiliares, FAN4803CP-2), partida intermitente.
Data da pesquisa: 2026-12-05. Cerca de 30 buscas na web; todas as fontes listadas abaixo foram baixadas e lidas, salvo indicação em contrário.

## Resumo (pt-BR)

1. A literatura dos fabricantes (Broadcom, Würth, Vishay, Toshiba) mostra que o optoacoplador envelhece devagar: a perda de CTR projetada é de 5 a 20 % em 10–25 anos em uso normal; só a Toshiba usa 50 % como margem de projeto conservadora. Um opto "fraco" é possível, mas não é a causa mais provável de partida intermitente; capacitores eletrolíticos (Vcc do controlador, soft-start, saída) e soldas frias aparecem com mais frequência nos relatos.
2. A ficha da PPQ-1003D diz que a proteção de sobretensão (3,3 V: 3,6–4,3 V; 5 V: 5,75–6,75 V) desliga a saída e só volta religando a rede. Um sobressinal na partida que arme essa trava produz exatamente o sintoma "às vezes não liga".
3. Troque o opto por um da mesma família e da mesma letra de CTR (PC817/EL817/LTV-817: A 80–160 %, B 130–260 %, C 200–400 %, D 300–600 %). O CTR entra direto no ganho da malha; uma letra mais alta sobe o ganho e a frequência de cruzamento e pode causar oscilação ou disparo de proteção.
4. Antes de comprar a referência, leia a marcação: TL431 (2,495 V, até 36 V, mínimo 1 mA) e TLV431 (1,24 V, máximo 6 V, mínimo ~0,1 mA) não são intercambiáveis. Use o grau igual ou melhor (A = 1 %, B = 0,5 %).
5. Não altere resistores nem capacitores da rede de compensação; confira apenas o eletrolítico de soft-start ligado à referência, se existir.
6. Bancada, passo a passo: (a) fonte desligada e capacitores descarregados; (b) teste de diodo no LED do opto (um sentido conduz, o outro não); (c) opto fora da placa: 5 V + ~750 Ω no LED (≈5 mA), 5 V no coletor com resistor de 100 Ω em série, medir IC e calcular CTR = IC/IF, comparar com a faixa da letra; (d) referência fora da placa: catodo ligado ao pino REF, 1 kΩ até 12 V, deve marcar ≈2,5 V (TL431) ou ≈1,24 V (TLV431, usar 5 V); (e) fonte montada, com carga mínima nas saídas de 3,3 V e 5 V, osciloscópio em 3,3 V e 5 V na partida (disparo único) para ver sobressinal; (f) degrau de carga e contagem das oscilações: nenhuma ou uma é bom, três ou mais indica margem de fase baixa.
7. SVR1/SVR2: as saídas de 3,3 V e 5 V vêm do mesmo transformador e, muito provavelmente, de uma malha com realimentação ponderada; ajustar uma mexe na outra e aproxima as duas dos limites de sobretensão. Ajuste pouco, com carga, medindo as duas.

## Legenda

- **VERIFICADO** — lido na página/documento baixado.
- **RELATO** — caso isolado (fórum, comentário de blog); lido na página baixada, mas o fato em si é o relato de uma pessoa.
- **NÃO VERIFICADO** — não confirmado por uma fonte baixada.
- **DEDUÇÃO** — raciocínio meu a partir de fatos verificados; nenhuma fonte afirma isso.

---

## 1. O que os documentos da PPQ-1003D dizem (contexto para tudo o que vem abaixo)

| Item | Valor | Status | Fonte |
|---|---|---|---|
| Saídas | 3,3 V/10 A, 5 V/10 A, 12 V/2 A, 24 V/0,3 A | VERIFICADO | Especificação Mean Well PPQ-1003, https://media.onlinecomponents.com/productfiles/mf-mw/581ppq-1003-spec.pdf |
| Faixa de ajuste | cerca de 3,14–3,63 V e 4,75–5,5 V; o diagrama de blocos mostra "+3.3V ADJ" e "+5V ADJ" | VERIFICADO (o alinhamento das colunas no texto do PDF era ambíguo) | mesma |
| OVP | CH1 3,6–4,3 V, CH2 5,75–6,75 V; desliga a saída, precisa religar a alimentação para voltar | VERIFICADO | mesma |
| Sobrecarga | 105–135 % da potência nominal, limitação por corrente constante, recuperação automática | VERIFICADO | mesma |
| Qual trimpot é SVR1 e qual é SVR2 | não consta no texto que consegui ler | NÃO VERIFICADO | mesma |
| Carga mínima por canal | não encontrada no texto que consegui ler | NÃO VERIFICADO | mesma |

Caminho de realimentação do FAN4803 (datasheet Fairchild FAN4803, https://www.mouser.co.uk/ds/2/308/FAN4803-1122286.pdf), tudo VERIFICADO:

- O pino 5 (VDC) é a entrada de realimentação de tensão do PWM e normalmente vai ligado ao coletor do optoacoplador. Internamente, ele vai à referência de 5 V por 26 kΩ e ao terra por 40 kΩ.
- O PWM é de modo corrente de pico: a rampa de ILIMIT, deslocada de 1,2 V, é comparada com a tensão de realimentação do opto. O limiar CC de ILIMIT é 1,5 V típico.
- A versão -2 roda o PFC a 67 kHz e o PWM a 134 kHz.
- UVLO de VCC: liga em 12 V típico, desliga em 9,1 V. A OVP de VCC (que também serve de OVP do PFC) é 16,3 V típico.
- O datasheet não diz o que o chip faz quando a realimentação do PWM se perde.

DEDUÇÃO: como o transistor do opto puxa VDC para baixo para reduzir o ciclo de trabalho, um opto que não consegue drenar corrente suficiente deixa VDC alto, e as saídas sobem até a OVP do secundário travar. Um eletrolítico de VCC cansado também pode impedir que o chip cruze de forma limpa o limiar de 12 V para ligar; isso produz partida intermitente sem nenhuma falha na realimentação.

---

## 2. Envelhecimento do optoacoplador: o que os fabricantes mediram

| Afirmação | Status | Fonte |
|---|---|---|
| Estresse térmico e elétrico na junção do LED reduz a emissão de luz com o tempo, e o CTR acompanha. | VERIFICADO | White paper Broadcom AV02-3401EN, "Calculate Reliable LED Lifetime Performance in Optocouplers", https://docs.broadcom.com/doc/AV02-3401EN |
| HTOL a 125 °C e 20 mA contínuos; o exemplo resolvido mostra CTR em 99,2 % após 1.000 h. Modelo de Black com energia de ativação de 0,43 eV e N = 2; estresse a 20 mA/125 °C contra uso em campo a 5 mA/60 °C dá fator de aceleração perto de 184,7, então 1.000 horas de estresse correspondem a cerca de 21 anos. | VERIFICADO | mesma |
| Projeção em operação típica: menos de 10 % de perda de CTR após 30 anos em campo (tipos de LED da própria Broadcom). | VERIFICADO | mesma |
| Três alavancas para vida mais longa do LED: corrente direta menor, ciclo de trabalho menor, temperatura ambiente menor. | VERIFICADO | mesma |
| Teste de estresse de 1000 h a 110 °C e 30 mA; com EA = 0,7 eV e N = 2, uso em campo a 5 mA / 80 °C / 100 % de ciclo dá fator de aceleração de 218, cerca de 25 anos. A degradação média de CTR nesse período é no máximo 5 %; o limite inferior de 2σ fica em 87 % do inicial ou acima. | VERIFICADO | Würth Elektronik ANO006, "Lifetime of Optocouplers", https://www.we-online.com/components/media/o303314v410%20ANO006b%20EN.pdf |
| A degradação é atribuída ao LED; o fototransistor contribui pouco. A degradação cai com temperatura menor e corrente de LED menor (termo de corrente ao quadrado). | VERIFICADO | mesma |
| Orientação de projeto: reservar cerca de 20 % de redução extra de CTR para envelhecimento em dez anos (fator 0,8), mais um fator de tolerância de cerca de 0,75 e o fator de temperatura das curvas normalizadas. | VERIFICADO | Vishay Application Note 45, "How to Use Optocoupler Normalized Curves", https://www.vishay.com/docs/83706/applicationnote45.pdf |
| Exemplo resolvido num projeto chaveado supõe que o CTR cai a 50 % após cerca de 88.000 h (44.000 h com 50 % de tempo em operação); fator de temperatura 0,75 a 70 °C; a degradação cresce com IF, então mantenha IF baixo. | VERIFICADO | Nota de aplicação Toshiba, "Basic Characteristics and Application Circuit Design of Transistor Output Photocouplers", https://toshiba.semicon-storage.com/info/docget.jsp?did=13438 |
| Não há limiar fixo de falha: a vida útil é o tempo até o CTR cair o quanto o circuito tolera; IF e temperatura ambiente são os fatores principais. | VERIFICADO | Renesas R08AN0015EJ0100, "Lifetime of Optocoupler/Photocoupler", https://renesas.com/en/document/apn/lifetime-optocouplerphotocoupler |
| O lado do LED de entrada é o lado crítico para a vida útil; a vida depende de IF, da temperatura de longo prazo e da degradação do LED. | VERIFICADO | Vishay "Optocouplers FAQs", https://www.vishay.com/docs/84360/optocouplersfaqs.pdf |
| Numa malha de realimentação com corrente de LED baixa e ambiente moderado, a degradação do LED é tratada como desprezível. | VERIFICADO | E. Falco (Würth), "Effect of Optocoupler Parameter Variations on the Control Loop of a Power Supply", https://eepower.com/technical-articles/effect-of-optocoupler-parameter-variations-on-the-control-loop-of-a-power-supply/ |

Leitura para este reparo (DEDUÇÃO): um opto de realimentação numa fonte off-line trabalha com poucos mA ou menos. Pelos dados dos fabricantes, vinte anos nessa corrente custam entre alguns por cento e 20 % do CTR, a menos que a peça fique num ponto quente. Nenhuma das fontes acima documenta especificamente uma peça da classe PC817 da época de 2005; LEDs mais antigos ou de qualidade inferior podem ser piores, mas não encontrei dados medidos sobre isso (NÃO VERIFICADO).

---

## 3. Quanta perda de CTR uma malha tolera

Existem dois limites separados.

**3a. Limite estático (a malha ainda consegue regular?)**

- Brian King (TI), "Make sure your optocoupler is properly biased", https://ti.com/lit/pdf/SSZTCW5 — VERIFICADO: a rede de realimentação precisa conseguir excursionar o pino de realimentação do controlador por toda a faixa, com tolerâncias de pior caso. O exemplo dele pega o CTR mínimo de um 817 de grau "A" (80 %), aplica cerca de 0,7 para 85 °C e chega a 56 %. Se o opto não tiver corrente suficiente, a saída continua subindo até passar corrente de LED suficiente, o que aparece como sobretensão na saída e é mais provável a quente.
- Seminário onsemi "The TL431 in the Control of Switching Power Supplies" (TND381, https://onsemi.com/pub/Collateral/TND381-D.PDF; mesmos slides de "FB2 - The TL431 in Switching Power Supplies", https://dtsheet.com/doc/1621842/fb2---the-tl431-in-switching-power-supplies) — VERIFICADO: o resistor em série com o LED tem um limite superior definido pela tensão de saída, pela queda no LED, pela tensão mínima de catodo de 2,5 V do TL431, pelo pull-up e pelo CTR mínimo. Exemplo: saída de 5 V, CTRmin 0,3, pull-up de 20 kΩ dá RLED,max ≤ 857 Ω.

DEDUÇÃO: a regulação estática sobrevive a uma queda de CTR enquanto CTR × (corrente máxima de LED que o TL431 consegue puxar pelo resistor em série) ainda superar a corrente de coletor necessária para puxar o pino do controlador até o nível de ciclo mínimo. Projetos feitos com números de pior caso (mínimo da faixa × temperatura × envelhecimento) carregam, portanto, uma margem de cerca de duas vezes em relação à peça nominal. A margem real na PPQ-1003D é desconhecida sem o esquema dela (NÃO VERIFICADO).

**3b. Limite dinâmico (ganho da malha e estabilidade)**

- TND381 — VERIFICADO: o ganho na banda média é CTR × Rpullup / RLED, então o CTR muda diretamente o ganho e a frequência de cruzamento. Alvo de cerca de 60° de margem de fase e nunca menos de 45°.
- C. Basso, "Dealing with Low-Current Optocouplers", Electronic Design 2009, https://www.electronicdesign.com/markets/article/21191374/dealing-with-low-current-optocouplers — VERIFICADO: uma queda de CTR de 120 % para 30 % equivale a 12 dB e divide a frequência de cruzamento por quatro (de 1 kHz para 250 Hz no exemplo dele). O próprio CTR cai com corrente de LED baixa: 60–120 % com alguns mA vira menos de 30 % com 300 µA.
- Falco (artigo da eepower acima) — VERIFICADO: amostras do mínimo e do máximo da faixa moveram o cruzamento entre cerca de 1,1 kHz e 2,2 kHz em torno de um alvo de 2 kHz, e a margem de fase ficou entre 68° e 79°. CTR mais alto também vem com capacitância de saída maior, então o polo do opto desce (24,4 kHz na amostra baixa, 12,5 kHz na amostra alta).

Leitura (DEDUÇÃO): um CTR menor deixa a malha mais lenta e geralmente mais amortecida, com sobressinal maior na partida e queda transitória pior. Um CTR maior a deixa mais rápida e consome margem de fase. Portanto, o envelhecimento por si só raramente causa oscilação; uma peça de reposição com faixa errada pode causar.

---

## 4. Sintomas: opto degradado contra eletrolíticos com defeito

| Sintoma | Opto / referência da realimentação | Eletrolíticos | Fonte e status |
|---|---|---|---|
| Saída alta demais, trimpot com pouco ou nenhum efeito | Opto fraco pode deixar a saída subir; verifique o opto e as peças próximas | — | VERIFICADO, S. Goldwasser, "Notes on the Troubleshooting and Repair of Small Switchmode Power Supplies", https://repairfaq.org/sam/smpsfaq.htm |
| Disparada / disparo da OVP | LED do opto aberto pode causar disparada; retirar o TL431 deixa sem regulação | Capacitores de limitação de taxa de subida (soft-start) que alimentam o regulador podem causar sobressinal na partida ou disparo por sobretensão; substituir é o único teste confiável | VERIFICADO, mesma |
| Não parte | Opto em curto pode impedir a partida; TL431 em curto desliga a fonte ou dá saída muito reduzida | Capacitor de Vcc do controlador ruim: um pulso curto de saída e depois nada; fonte demora a ligar | VERIFICADO, mesma |
| Ciclagem / hiccup | Disparo por sobretensão numa fonte com pouca carga pode ciclar sem nada com defeito | Eletrolítico de partida aberto ou com valor alterado | VERIFICADO, mesma |
| Ripple na frequência da rede, regulação ruim | — | Capacitores de filtro principal secos | VERIFICADO, mesma |
| Desligamento na partida ou trava durante transientes de carga | CTR acima de 200 % pode acionar a trava de desligamento do controlador (específico do TOPSwitch) | Capacitor de soft-start de 4,7–47 µF sobre a referência shunt limita o sobressinal ao ligar | VERIFICADO, Power Integrations AN-14, "TOPSwitch Tips, Techniques, and Troubleshooting Guide", https://www.thierry-lequeu.fr/data/TOPSWITCH/AN14.pdf |
| Oscilação, margem de ganho/fase baixa | CTR não controlado; a AN-14 recomenda peças classificadas em 50–200 % | — | VERIFICADO, mesma |
| Desligamento dependente da temperatura ou aleatório, tique-taque | Listados como sinais de degradação intermitente; a peça pode passar no teste de diodo e mesmo assim não ter corrente de saída | — | VERIFICADO conforme escrito na página, mas a página é um artigo genérico sem autoria: https://macmyths.com/optocoupler-failure-possible-effects-symptoms-and-safe-testing/ |

Carga mínima: muitas fontes precisam de cerca de 5–20 % de carga na saída principal, senão regulam mal ou entram em sobretensão (VERIFICADO, repairfaq). Teste a PPQ com carga tanto em 3,3 V quanto em 5 V.

Leitura para uma partida intermitente com OVP de trava (DEDUÇÃO), em ordem de probabilidade, com base nas fontes acima: (1) eletrolíticos — capacitor de Vcc do controlador, qualquer capacitor de soft-start na referência, capacitores de saída; (2) soldas em volta do opto e da referência; (3) um opto fraco; (4) a referência. O plano do dono de trocar opto e referência é barato e razoável, mas não deve ser a única ação.

---

## 5. Faixas de CTR, e por que a reposição precisa ser igual

| Peça | Faixa e CTR | Condição de teste | Status / fonte |
|---|---|---|---|
| Sharp PC817X | A 80–160 %, B 130–260 %, C 200–400 %, D 300–600 %, sem faixa 50–600 % (faixas derivadas dos limites de IC de 4–8, 6,5–13, 10–20, 15–30 mA) | IF 5 mA, VCE 5 V, 25 °C | VERIFICADO, datasheet Sharp PC817X, https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/8886/PC817X.pdf |
| Everlight EL817 | L 50–100, A 80–160, B 130–260, C 200–400, D 300–600, nenhuma 50–600 | IF 5 mA, VCE 5 V | VERIFICADO, datasheet Everlight EL817, https://www.mouser.com/datasheet/2/143/EL817M_EL817S-1165962.pdf |
| Lite-On LTV-817 | L 50–100, A 80–160, B 130–260, C 200–400, D 300–600, sem classe 50–600 | IF 5 mA, VCE 5 V | VERIFICADO, datasheet Lite-On LTV-8x7 Rev. U, https://www.tme.eu/Document/e5b4af2b19ab34bc5c7ad5f0378d6a5b/LTV-8X7%20series%20Rev.U.pdf |
| Toshiba (família TLP com saída a transistor) | Livre 50–600, GB 100–600, GR 100–300, BL 200–600 | IF 5 mA, VCE 5 V | VERIFICADO, nota de aplicação Toshiba (seção 2) |
| Vishay SFH615A | -1 40–80, -2 63–125, -3 100–200, -4 160–320 | IF 10 mA, VCE 5 V | VERIFICADO, datasheet Vishay SFH615A, https://www.mouser.com/datasheet/2/427/sfh615a-1767026.pdf |
| Vishay CNY17F | -1 40–80, -2 63–125, -3 100–200, -4 160–320 | IF 10 mA, VCE 5 V | VERIFICADO, datasheet Vishay CNY17F, https://www.mouser.com/datasheet/2/427/cny17f-107298.pdf |
| Vishay 4N35/36/37 | 100 % (valor único, muito provavelmente o mínimo); sem sistema de faixas; tem pino de base | IF 10 mA, VCE 10 V | VERIFICADO (coluna mín./típ. pouco clara), datasheet Vishay 4N35, https://www.vishay.com/docs/83717/4n35x.pdf |

Outros dados do PC817X, VERIFICADOS no datasheet da Sharp: VF 1,2 V típico / 1,4 V máximo a 20 mA; IF máximo 50 mA; VCEO 80 V (35 V em peças a partir do código de data P7, julho de 2002); ICEO 100 nA máximo; frequência de corte 80 kHz típica.

Por que a faixa importa:

- FAQ da Vishay (VERIFICADO): as peças são separadas em classes com CTR mínimo e máximo a uma corrente especificada, porque a emissão do LED e a sensibilidade do transistor variam.
- TND381 e Falco (VERIFICADO): o CTR define o ganho na banda média do compensador, e a capacitância de saída do opto define um polo; os dois mudam com a classe.
- Power Integrations AN-14 (VERIFICADO): peças genéricas tipo 4N25/4N26 não são recomendadas porque o CTR delas não é controlado.
- Nota da Toshiba (VERIFICADO): o tempo de comutação aumenta com o CTR, então uma faixa menor é preferível quando a velocidade importa.
- Nota Lite-On/DigiKey (VERIFICADO): um pedido sem sufixo de faixa pode ser atendido com qualquer faixa; o código da faixa está na marcação de cima. Fonte: https://forum.digikey.com/t/lite-on-ltv-817-series-ctr-and-part-markings/7880
- RELATO: Jestine Yong aconselhou um leitor com peças 817B e 817C numa fonte Dell a usar a mesma versão, porque o ganho é diferente (fio de comentários em https://jestineyong.com/problem-in-optoisolator-ic/). Participantes do EEVblog discordaram sobre quão crítico é o CTR: um disse que ele muda o ganho e a estabilidade da malha, outro que a malha de alto ganho esconde isso (https://eevblog.com/forum/projects/how-critical-is-optocouplers-ctr-parameter-in-smps-feedback).

Regra prática (DEDUÇÃO a partir do acima): leia a letra na peça antiga e compre a mesma família e a mesma letra de um distribuidor autorizado. Se a peça antiga não tiver faixa, meça o CTR dela (seção 6) e escolha a faixa cujo intervalo contém o valor que uma peça saudável teria, não a faixa mais alta disponível. Uma mudança de faixa de A para C pode dobrar ou triplicar o ganho da malha (6–10 dB), o que é da mesma ordem de todo o orçamento de margem de fase nas fontes acima.

---

## 6. Testes

### 6a. Na placa, fonte desligada e descarregada

- Teste de diodo nos pinos do LED, nos dois sentidos: conduz em um sentido só (VERIFICADO como método na página macmyths; o repairfaq descreve a mesma ideia). Isso prova a junção, nada mais.
- Repairfaq (VERIFICADO): um teste de bancada não pega um opto fraco; substituir por uma peça sabidamente boa é o teste melhor.
- RELATO: uma fonte de TV LCD Toshiba entrava em OVP toda vez que era ligada; encostar um multímetro na saída do opto de realimentação a fazia funcionar, e ressoldar o opto resolveu por anos (mkarcher, fio do VOGONS "Dead Compaq Deskpro XE 450 AT PSU", https://www.vogons.org/viewtopic.php?p=1242807). Refaça as soldas do opto, da referência e do divisor antes de julgar as peças.

### 6b. Teste de CTR fora da placa (duas fontes e resistores)

Este procedimento é construção minha (DEDUÇÃO), baseada na condição de teste do datasheet IF = 5 mA, VCE = 5 V (VERIFICADO, Sharp/Everlight/Lite-On) e na definição CTR = IC / IF × 100 % (VERIFICADO, FAQ da Vishay).

1. Lado do LED: fonte de bancada de 5 V, resistor em série de cerca de 750 Ω, ao pino 1 (anodo); pino 2 ao negativo da fonte. Com VF perto de 1,2 V, isso dá cerca de 5 mA. Meça a tensão sobre o resistor e calcule o IF real.
2. Lado do transistor: segunda fonte de 5 V (ou a mesma; isolação não é necessária para o teste), positivo por um resistor de medição de 100 Ω ao pino 4 (coletor), pino 3 (emissor) ao negativo. IC = tensão sobre o 100 Ω ÷ 100.
3. CTR = IC ÷ IF. IC esperado com IF = 5 mA: faixa A 4–8 mA, B 6,5–13 mA, C 10–20 mA, D 15–30 mA (VERIFICADO, Sharp). O 100 Ω derruba 0,4–3 V nessas correntes, então VCE fica um pouco abaixo de 5 V; para uma correspondência mais próxima, suba a segunda fonte até VCE marcar 5 V.
4. Repita com cerca de 1 mA (3,9 kΩ em 5 V), que é mais perto de onde uma malha de realimentação realmente trabalha. O CTR é menor ali (VERIFICADO em geral por Basso e Toshiba; o SFH615A-2 é especificado com 22 % mínimo a 1 mA contra 63 % a 10 mA).
5. Compare a peça velha e a nova lado a lado, em condições idênticas. Uma peça que marca abaixo do mínimo da sua faixa marcada está degradada. A Vishay AN45 reserva 20 % para envelhecimento de dez anos, então uma peça de 2005 que marca até cerca de 20–30 % abaixo de uma peça nova da mesma faixa está envelhecendo normalmente e provavelmente não é o defeito (DEDUÇÃO).
6. Aqueça a peça com um secador de cabelo e repita: o CTR cai com a temperatura (fator 0,75 a 70 °C, VERIFICADO, Toshiba).

### 6c. Referência (TL431 / TLV431)

Fatos dos datasheets, VERIFICADOS:

| | TL431 | TLV431 |
|---|---|---|
| Vref | 2,495 V típico | 1,24 V |
| Graus | padrão 2 % (2,440–2,550 V), A 1 % (2,470–2,520 V), B 0,5 % (2,483–2,507 V) | TLV431 1,5 %, A 1 %, B 0,5 % |
| Corrente mínima de catodo para regulação | 0,4 mA típica, 1 mA máxima (0,6–0,7 mA para A/B) | 55 µA típica, 80–100 µA máxima |
| Tensão de catodo | 36 V recomendado, 37 V absoluto | 6 V recomendado, 7 V absoluto |
| Corrente de catodo | 1–100 mA recomendado | 15 mA recomendado, 20 mA absoluto |
| Corrente da entrada de referência | 2 µA típica, 4 µA máxima | — |
| Fonte | Datasheet TI TL431, https://www.ti.com/lit/gpn/tl431 | Datasheet TI TLV431, https://www.ti.com/lit/gpn/TLV431 |

- TI SLLA618, "Optimization of a Shunt Reference for Flyback Converters", https://ti.com/lit/pdf/slla618 — VERIFICADO: uma referência shunt precisa da sua corrente mínima de catodo para funcionar direito; com um resistor sobre o LED do opto, Rbias = (queda direta mínima do LED) ÷ IKA(min). TL431 1 mA, TLVH432 100 µA a 1,24 V, ATL431 35 µA.
- TND381 — VERIFICADO: abaixo de 1 mA o ganho em malha aberta do TL431 piora (10 dB de diferença entre 1,3 mA e 300 µA); um resistor de 1 kΩ sobre o LED é a polarização usual. Esse resistor faz parte do ganho da malha; mantenha o valor.
- Datasheet do TL431 — VERIFICADO: estável sem capacitor no catodo; com capacitância há regiões proibidas, mostradas nos gráficos de limite de estabilidade. Não acrescente um capacitor de catodo para anodo que o original não tem.

Por que TL431 e TLV431 não são intercambiáveis (DEDUÇÃO a partir da tabela): a tensão de referência diferente muda a saída por um fator de dois, e um TLV431 montado onde o catodo pode ver mais de 6–7 V será destruído. Além disso, 3,3 V − 1,0 V (LED) − 2,5 V (tensão mínima de catodo do TL431) é negativo, então um TL431 não consegue acionar um LED de opto alimentado pelo trilho de 3,3 V; a PPQ-1003D precisa alimentar o LED pelo trilho de 5 V ou mais alto, ou usar uma referência do tipo 1,24 V. Leia a marcação (431, AZ431, KA431, TL431A, TLV431, 432 e assim por diante) e identifique a pinagem antes de encomendar; as variantes "432" têm pinagem diferente.

Modos de falha:

- VERIFICADO (repairfaq): um TL431 em curto desliga a fonte ou dá saída muito reduzida; sem ele, não há regulação. Teste se há curto, mas substituir é o melhor.
- RELATO: um participante diz que a peça normalmente falha aberta e sugere substituir temporariamente por um LED polarizado diretamente para ver se o resto da malha responde (dannyf, AllAboutCircuits, https://forum.allaboutcircuits.com/threads/how-to-quick-test-a-tl-431-shunt-regulator.131264/). Outro site de reparo diz que ela não pode ser avaliada com multímetro e deve simplesmente ser trocada (https://www.electronicsrepairfaq.com/?p=527).
- RELATO / medição detalhada: o reparo de uma Antec no Tom's Hardware mediu o pino de referência em 2,74 V e o catodo em 2,05 V e concluiu que a peça estava totalmente conduzindo e saudável (D. Sauvageau, https://www.tomshardware.com/reviews/antec-aria-ar300-power-supply-repair,4258-7.html).

Teste fora da placa (DEDUÇÃO baseada na condição de teste do datasheet VKA = Vref): ligue REF ao catodo, anodo ao negativo, catodo por 1 kΩ a +12 V (cerca de 9,5 mA). Um TL431 precisa marcar dentro dos limites do seu grau, em torno de 2,495 V. Para um TLV431, use +5 V e 1 kΩ e espere cerca de 1,24 V. Na placa, funcionando e regulando: o pino REF fica em Vref e o catodo fica em algum ponto entre cerca de 2,5 V e (trilho − queda do LED). REF em Vref com o catodo preso alto ou baixo aponta para a referência ou para o caminho do LED do opto.

---

## 7. Rede de compensação: não mexa nos valores

- TND381 (VERIFICADO): o resistor em série com o LED define o ganho na banda média quando a "via rápida" está presente; o resistor de polarização e a resistência dinâmica do LED (cerca de 158 Ω a 300 µA, 38 Ω a 1 mA para um SFH615A) também entram no ganho; a capacitância do opto (cerca de 2 nF, polo perto de 4 kHz com pull-up de 20 kΩ) soma-se ao capacitor do polo.
- Basso 2009 (VERIFICADO): o polo do opto se move com o pull-up (10 kHz com 4,7 kΩ, 4 kHz com 15 kΩ para um SFH615A-2).
- AN-14 (VERIFICADO): um eletrolítico de soft-start sobre o elemento shunt limita o sobressinal ao ligar e quase não afeta a malha em funcionamento.

Consequências (DEDUÇÃO): mudar o resistor do LED, o resistor de polarização, o divisor ou o R-C entre catodo e REF altera ganho ou fase. Troque peças da compensação apenas por valores idênticos (filme/cerâmico do mesmo valor e pelo menos a mesma tensão). A única peça que vale verificar é qualquer eletrolítico ligado à referência ou ao LED do opto: se ele secou, o soft-start se perde e a saída tem sobressinal ao ligar, o que dispararia de vez em quando a OVP de trava da PPQ.

---

## 8. Verificação grosseira de estabilidade com osciloscópio (sem analisador de rede)

- TI SLVA381B, "Simplifying Stability Checks" (J. Stevens), https://ti.com/lit/pdf/slva381 — VERIFICADO: aplique um degrau de carga e conte os picos de oscilação. Tabela: cerca de 54° ou mais de margem de fase não dá oscilação; 50°, um pico; 45,7°, um e meio; 40,6°, dois; 34,7°, três; 27,8°, quatro; 19,4°, seis; 9,1°, dezessete. O exemplo de laboratório usou um degrau de 50 % da carga. O relatório avisa que a interpretação exige julgamento.
- Analog Devices (Maxim AN3443), "Line and Load Transient Testing for Power Supplies", https://www.analog.com/en/resources/technical-articles/line-and-load-transient-testing-for-power-supplies.html — VERIFICADO: sobressinal e oscilação crescem conforme a margem de fase cai, com oscilação sustentada perto de margem zero; a carga é chaveada por um MOSFET canal N colocado junto ao capacitor de saída; o degrau precisa ser rápido em relação à banda da malha; depois de um degrau, a saída recupera 63 % do desvio em uma constante de tempo, 1/(2π·fc).

Procedimento para esta fonte (DEDUÇÃO):

1. Carga base fixa em 3,3 V e 5 V (por exemplo, 1–2 A em cada), cargas leves em 12 V e 24 V.
2. Chaveie um resistor extra (acrescentando cerca de 30–50 % da corrente nominal) no trilho de 5 V com um MOSFET de nível lógico acionado por uma onda quadrada de alguns hertz a algumas dezenas de hertz. Mantenha a fiação curta.
3. Osciloscópio em acoplamento AC no trilho com o degrau, 50–100 mV/div, limite de banda de 20 MHz, base de tempo de 200 µs–2 ms/div, disparo no sinal de portão. Meça com a mola curta de terra nos terminais de saída.
4. Conte os picos após cada borda. Nenhum ou um: bom. Dois: marginal. Três ou mais, ou uma oscilação que cresce com carga ou temperatura: não coloque a fonte de volta em uso; verifique de novo a faixa do opto e os capacitores de saída (a ESR deles faz parte da malha).
5. Repita no trilho de 3,3 V e observe os outros três trilhos durante cada degrau para ver a regulação cruzada.
6. Grave uma captura em disparo único de 3,3 V e 5 V ao ligar a rede, a frio e a quente, com carga leve e pesada. Compare o pico de sobressinal com as faixas da OVP (3,6–4,3 V e 5,75–6,75 V). Faça isso antes e depois da troca das peças, para que o efeito do reparo fique visível.

Segurança (DEDUÇÃO): o pino VDC do FAN4803 e o transistor do opto ficam no primário, referenciado à rede. Meça neles apenas com um transformador isolador alimentando a fonte ou com uma ponta diferencial; nunca ligue a garra de terra do osciloscópio ao terra do primário.

---

## 9. Dois trilhos medidos: realimentação ponderada, SVR1/SVR2 e regulação cruzada

- onsemi TND351, "Multi-Output Flyback Off-Line Power Supply", https://www.onsemi.com/pub/Collateral/TND351-D.PDF — VERIFICADO: cada saída medida alimenta o nó da referência por seu próprio resistor; as parcelas são pesos que somam um (exemplos 0,9/0,1 e 0,7/0,3). Rn = (Voutn − Vref) / (Wn · i0), R0 = Vref / i0. Com realimentação combinada, nenhuma das saídas fica tão firme quanto uma saída medida sozinha. A construção do transformador e os enrolamentos empilhados decidem a regulação cruzada.
- R. Kollman (TI), "Power Tip 70: Use weighted feedback in multiple-output supplies to meet regulation specs", https://www.eenewseurope.com/en/power-tip-70-use-weighted-feedback-in-multiple-output-supplies-to-meet-regulation-specs/ — VERIFICADO: num flyback de 3,3 V / 5 V, medir só 3,3 V deixou ±12 % em 5 V; medir só 5 V empurrou 3,3 V para ±10 %. A ponderação divide o erro, e a razão dos resistores segue a razão das variações permitidas.
- Especificação da PPQ-1003 (VERIFICADO): tolerância de 3,3 V e 5 V ±3 %; 12 V +7/−2 %; 24 V ±6 %.

Se a PPQ-1003D usa medição ponderada, ou regula um trilho na malha principal e ajusta o outro com um pós-regulador (amplificador magnético ou similar), é NÃO VERIFICADO; nenhum esquema foi encontrado. Siga as trilhas da placa: dois resistores (cada um possivelmente com um trimpot) de 3,3 V e 5 V entrando num único pino de referência indica realimentação ponderada; uma segunda referência com seu próprio elemento de controle indica pós-regulação.

Se for ponderada (DEDUÇÃO):

- Cada trimpot muda o peso e o ponto de ajuste dos dois trilhos. Girar o trimpot de "5 V" move também o 3,3 V, no mesmo sentido, e leva junto o 12 V e o 24 V.
- A malha mantém uma soma ponderada, então carregar muito um trilho faz ele cair e o outro subir. Ajuste com cargas representativas nos dois e confira os extremos (um trilho carregado, o outro leve).
- Os trimpots estão no divisor, então mudanças grandes também alteram um pouco o ganho da malha e aproximam um trilho da sua faixa de OVP. Marque as posições originais, mova em passos pequenos e mantenha 3,3 V bem abaixo de 3,6 V e 5 V bem abaixo de 5,75 V em todas as combinações de carga.
- Cursores de trimpot desta idade são um risco conhecido de contato intermitente (NÃO VERIFICADO para este modelo): um cursor aberto no ramo superior do divisor retira a realimentação daquele trilho. Meça os trimpots e limpe-os ou troque-os pelo mesmo valor.

---

## 10. Relatos de reparo reunidos

| Relato | Resultado | Status / fonte |
|---|---|---|
| Fonte de TV LCD Toshiba travava em OVP a cada vez que era ligada; o defeito era uma solda ruim no opto de realimentação, resolvido ressoldando | Consertada | RELATO, mkarcher, https://www.vogons.org/viewtopic.php?p=1242807 |
| Fonte de 12 V de impressora 3D, instável em cerca de 10 V, não partia com carga; EL817 e depois TL431 trocados | Sem mudança; defeito em outro lugar (fio sem conclusão) | RELATO, "Faulty SMPSU", sci.electronics.repair, https://groups.google.com/g/sci.electronics.repair/c/MV1AAqqGSxI |
| TV LG com standby piscando; opto suspeito; a causa real era um tântalo de 47 µF na placa principal | Consertada pelo capacitor | RELATO, badcaps "Which optocoupler to buy?", https://www.badcaps.net/forum/troubleshooting-hardware-devices-and-electronics-theory/troubleshooting-power-supplies-and-power-supply-design/47508-which-optocoupler-to-buy |
| Fonte LG LGP32-08H: partida lenta ou falha a frio, partia quando aquecida com soprador térmico; capacitores suspeitos; um caso separado de sobretensão foi rastreado até um zener da realimentação | Resultado não declarado com clareza | RELATO, badcaps, https://www.badcaps.net/forum/troubleshooting-hardware-devices-and-electronics-theory/troubleshooting-tvs-and-video-sources/55152-lg-psu-eay40504401-lgp32-08h-repair?p=1342672 |
| Fonte em ciclo de reinício; MOSFETs e três optos tipo PC817 trocados; funcionou e voltou a falhar em dias | Não consertada pelos optos | RELATO, comentário em https://jestineyong.com/problem-in-optoisolator-ic/ |
| Opto NEC 2561 "marginal" responsabilizado por desligamento por sobretensão | Nenhum resultado publicado | RELATO, mesma página |
| Fonte AT Compaq morta com um único tique; LEDs dos optos testaram bons; voltou a funcionar após retrabalho sem nenhuma peça identificada | Sem explicação (suspeita de solda ou de reformação de capacitor) | RELATO, fio do VOGONS acima |
| Fonte de 12 V morta; opto e referência apenas inspecionados; o defeito era um transistor pequeno em curto, eletrolíticos renovados | Consertada, opto não envolvido | RELATO, gecoz, element14, https://community.element14.com/challenges-projects/project14/restoration-repair/b/blog/posts/fix-that-power-supply-or-bin-it---part-2-troubleshoot-and-repair |

Não encontrei nenhum caso documentado em que um optoacoplador com CTR baixo medido, trocado por uma peça da mesma faixa, tenha curado uma partida intermitente. O caso mais parecido com o sintoma da PPQ é o da solda. Essa ausência é um achado, não prova de que isso nunca acontece.

---

## 11. Lista de verificação da troca

1. Fotografe a placa; anote a marcação do opto (família, letra da faixa, código de data) e a marcação e o encapsulamento da referência.
2. Compre a mesma família e faixa de opto, e o mesmo tipo de referência em grau igual ou mais apertado, de um distribuidor autorizado (o risco de falsificação é NÃO VERIFICADO, mas é levantado com frequência).
3. Mantenha a distância de escoamento: mesmo encapsulamento e mesmo espaçamento de terminais através da barreira de isolação; não feche a fenda com resíduo de fluxo.
4. Refaça as soldas do divisor, dos trimpots, da referência, do opto e do pino VDC do controlador.
5. Troque ou meça os eletrolíticos perto das peças de realimentação e o capacitor de VCC do FAN4803.
6. Meça o opto e a referência antigos fora da placa (seção 6) e guarde os números: eles dizem se a troca atacou um defeito real.
7. Primeira energização com cargas de teste em 3,3 V e 5 V e uma lâmpada em série; o repairfaq avisa que as saídas podem ter sobressinal com tensão de rede reduzida e que alguns projetos não partem com uma rampa lenta.
8. Capture as formas de onda da partida e do degrau de carga (seção 8) e compare com as capturas de antes do reparo.

## 12. Lacunas

- Nenhum esquema da seção de realimentação da PPQ-1003D; o tipo de referência, a faixa do opto, o esquema de medição e a atribuição de SVR1/SVR2 estão todos sem confirmação.
- O artigo da Ridley Engineering sobre o TL431 foi procurado, mas não obtido; nada aqui é atribuído a ele.
- O livro do Basso não foi consultado; apenas o seminário dele na onsemi e o artigo de 2009 na Electronic Design.
- Não foi encontrado nenhum estudo de confiabilidade específico para peças da classe PC817 do início dos anos 2000.
- repairfaq.org: só os primeiros 100.000 caracteres da página foram lidos.
