# 08 — A carga que o scanner põe na PPQ-1003D na partida (e por que replugar o J18 funciona)

Data: 7→8/dez/2026. Só leitura, conta e pesquisa. **Nenhuma corrente foi medida até hoje** no scanner: tudo o que está em ampères neste arquivo é estimativa e serve para escolher a escala, o shunt e a ordem dos testes.

Rótulos: **[fato]** = lido em fonte citada, em foto ou no registro de testes; **[dedução]** = raciocínio/conta minha; **[não verificado]** = plausível, sem confirmação. As contas estão escritas para poderem ser refeitas com os números medidos.

Base lida: `research/psu/07` e `08`, `research/equivalentes-erros/08-asia.md`, `docs/pt-BR/hp815mfp-registro-de-testes.md`, `analysis/links/06-falha-de-inicializacao.md`, `hardware/maps/03_J18_J19_IC76.png`, fotos `hardware/photos/2026-12-07_suc-rafa/` (01, 02, 04, 09, 10), `research/noite-2026-12-06/12-pinagem-chicote.md`, `24-teoria-partida.md`, `43-rele-atrasado.md`, `research/psu/14`, `design/psu-v2/01-requirements.md` e o manual de serviço Contex (cópia privada, citada por seção, sem trechos copiados).

## Resumo

1. **[dedução forte] Na partida normal (rede ligada), a corrente de carga dos capacitores da placa é pequena.** A placa SUC tem uns 4,5 mF contados nas fotos; numa subida de 50 ms isso pede só 0,2–0,5 A por trilho. Não chega perto dos 15 A da PPQ. O surto dos capacitores **não** é o que impede a partida.
2. **[fato, manual] A lâmpada não pesa na PPQ.** O inversor da lâmpada fica na metade da placa LME ligada à rede, e quem acende a lâmpada é o firmware, uns segundos depois. Os motores (câmera, passo, ATAC) também só andam por comando. Na partida, a PPQ vê basicamente **lógica em reset, as duas câmeras e a ventoinha**.
3. **[dedução] O trilho mais suspeito é o 5,3 V.** A soma estimada (CPU, câmeras, IMDB, LME) dá uns 0,8–1,8 A, **abaixo da carga mínima de 2 A** da PPQ, e ainda menos com a CPU parada em reset. O 12 V fica perto do mínimo de 0,2 A. O 3,3 V não tem mínimo, mas é feito por mag-amp e depende do 5 V carregado (rel. psu/14).
4. **[fato, Xilinx XAPP450] Existe uma carga que "puxa forte em tensão baixa"**: se o FPGA da câmera CBIA for mesmo um Spartan-IIE (dedução do registro de 7/dez), cada um consome 0,3–0,5 A (no mínimo garantido; na prática até ~1 A) quando o núcleo está entre 0,6 e 0,8 V, por alguns ms. Também exige que o núcleo suba em **no mínimo 0,5 ms** e **sem degraus negativos**. É pouco para a PPQ, mas é exatamente o tipo de carga da FAQ da Mean Well.
5. **[dedução] Replugar o J18 com a fonte de pé troca uma subida de ~50 ms por uma de ~0,5–1 ms.** Conta: os capacitores descarregados da placa "roubam" carga dos capacitores de saída da PPQ. O trilho pula para ~60 % em dezenas de µs, com pico de **dezenas de ampères** no contato. O resto sobe em ~1 ms, puxado pelo limite de corrente da PPQ. Além disso, a fonte já terminou o soft-start, o VCC do controlador já vem do enrolamento auxiliar e o mag-amp já está regulando.
6. **[fato, registro] Numa partida falha o +5 estava em 4,95 V**: a fonte estava de pé. Então a falha típica é "PPQ ligada, placa travada", e não "PPQ que não consegue subir com a carga". Isso põe o peso na **forma da subida sob carga** (e na carga mínima), não no surto.
7. **Medir primeiro, gastando quase nada:** shunt de amperímetro 10 A/75 mV (7,5 mΩ, ~R$ 15–25) em série com cada trilho e multímetro em mV para o regime. Para a partida: DSO152 **só na bateria, sem USB** (senão o terra do USB curto-circuita o trilho), sobre um shunt de 25–50 mΩ, em Single. Para registrar tudo junto: ESP32 + 3 módulos INA226 (~R$ 37 cada), ~1 kamostra/s por trilho.
8. **Soluções, em ordem:** (a) se o 5,3 V medido ficar < 2 A, **resistor de carga mínima** no lado da PPQ (2,2–2,7 Ω/50 W, ~R$ 16–35); (b) **MOSFET com rampa de 5–10 ms no J18**, atrasado ~2 s (IRLB3034, ~R$ 5–20 cada), que imita a ATX sem o pico de dezenas de ampères do relé; (c) relé temporizado só como teste. **NTC no lado DC: não.** Ele deixa a subida ainda mais lenta e derruba 0,2–0,6 V a 3 A, o que tira o 5,3 V da tolerância.
9. **[fato] O manual de serviço não traz nem a pinagem do J18 nem as correntes por trilho.** Ele dá só as tensões e quem usa cada trilho. A pinagem continua por medir (rel. 12), e é o primeiro passo antes de montar qualquer coisa no J18.

---

## 1. O que se sabe de fato

### 1.1 Limites da PPQ-1003D

| Item | 3,3 V (CH1) | 5 V (CH2) | 12 V (CH3) | 24 V (CH4) | Fonte |
|---|---|---|---|---|---|
| Nominal | 10 A | 10 A | 2 A | 0,3 A | [fato] datasheet PPQ-1003 (psu/01, psu/07 §1) |
| Faixa de corrente | 0–15 A | **2**–15 A | **0,2**–3 A | 0–1 A | [fato] idem |
| Potência total | 114,2 W com ar forçado; **70 %** em convecção até 40 °C | | | | [fato] idem |
| Sobrecarga | 105–135 % da potência, **corrente constante, volta sozinha** | | | | [fato] idem |
| OVP | 3,6–4,3 V | 5,75–6,75 V | — | — | [fato] trava até religar a rede |
| Subida / estabelecimento | 50 ms / 800 ms, declarados **a plena carga** | | | | [fato] idem |
| Ordem entre saídas | **nenhuma especificada**; sem power-good | | | | [fato, ausência] |
| Pré-carga interna (placa irmã R4) | 27 Ω (~0,12 A) | 51 Ω (~0,1 A) | 270 Ω (~44 mA) | ? | [relato] fórum romeno, via psu/14 §1 |

[dedução] Ordem real entre saídas: todas saem do mesmo transformador e sobem juntas. O 5 V é o trilho medido pela malha. O 3,3 V passa pelo mag-amp, que só consegue tirar tensão e pode dar sobressinal na partida com pouca carga (psu/14). O 12 V e o 24 V são semirregulados e dependem da carga do 5 V (regulação cruzada, psu/07 §2).

### 1.2 Quem consome cada trilho (manual, §3.3.7, §3.4, §3.7)

| Trilho | Cargas segundo o manual | Comentário |
|---|---|---|
| 3,3 V | SUC, câmeras, placa de interface (IMB/IMD, aqui IMDB), painel | [fato] |
| 5,3 V | LME, câmeras, SUC (vira 5V_CAM e, ~0,24 V abaixo, o "+5" da CPU), IMDB, MDA | [fato]; a queda de 0,24 V é medida (`componentes.md`) |
| 12 V | LME, câmeras (CCD e **motor da câmera**), **ventoinha**, motor de elevação ATAC via MDA | [fato] |
| 24 V | só o driver do **motor de passo** na LME | [fato] |
| Lâmpada | alimentada pelo **lado de rede** da LME (pontos de ±200 V), acesa por comando da SUC (J11 pino 2, ativo baixo; jumper SR1 em A) | [fato] manual §3.4 e §3.4.9. **[dedução forte]** a energia da lâmpada não sai da PPQ |
| Ventoinha | velocidade controlada por um NTC sob a tampa do lado do painel (J7 da LME) | [fato] §3.4.9 |

[fato] O manual **não** tem tabela de corrente por trilho nem pinagem do J18; só tensões e tolerâncias. A pinagem do J18 continua hipótese (rel. 12 §G: 2× 3,3 V, 2× 5,3 V, 1× 12 V, 3× GND).

### 1.3 Medições que existem

- [fato, registro, sessão 1] Partida boa com PPQ: 12V_CAM 12,19; 5V_CAM 5,27; +3 3,23; +5 5,03 V. Partida **falha**: +5 = **4,95 V** (fonte de pé). ATX: parte de primeira, com 5V_CAM 4,98 e +5 4,65 V.
- [fato, registro, 7/dez] Com a fonte original, partidas em 3, 2, 1 e 4 tentativas. "Partiu depois de reencaixar o J18."
- [fato, registro, 7/dez] DSO152 em Single não pegou a subida da ATX pela tomada: a janela de 100 ms (10 ms/div) não alcança a subida.
- [fato] Nenhuma medição de corrente (perguntas em aberto, item 8).

---

## 2. Quanta capacitância a placa põe na saída da fonte

Contagem nas fotos 01, 02 e 04 da SUC-RAFA (nossa placa). Os eletrolíticos são todos da mesma família de marcação ("Y1409 330 µF 6 V", "Y1275 100 µF 6 V", "Y1261 47 µF 16 V"):

| Tipo | Quantos (aprox.) | Soma | Trilho provável |
|---|---|---|---|
| 330 µF 6 V | 8–9 | 2,6–3,0 mF | 3,3 V e 5,3 V (6 V de isolação) |
| 100 µF 6 V | 15–17 | 1,5–1,7 mF | idem |
| 47 µF 16 V | 4, ao lado dos conectores das câmeras J13–J16 | 0,19 mF | 12V_CAM (16 V de isolação) [dedução] |
| Cerâmicos 100 nF | centenas | ~0,02–0,05 mF | todos; desprezível |

- [fato] As contagens vêm das fotos. O 330 µF ao lado do J19/IC76 e o do ponto APEX_SUP estão na foto 01; dois perto do IC43 e um perto do J8 na foto 04. A foto 03 não foi contada, então pode haver mais alguns.
- [dedução] **Total da SUC: ~4–5 mF**, divididos entre 3,3 V, 5,3 V (e "+5") e 1,8 V, em proporção desconhecida. Para as contas: **~2,5 mF no 5,3 V, ~2 mF no 3,3 V, ~0,2 mF no 12 V**.
- [não verificado] O brief fala em "muitos capacitores de polímero". Se forem polímero, a ESR somada fica em poucos mΩ, e o pico na conexão a quente passa a ser limitado só pelo chicote e pelos contatos (§4.2).
- [não verificado] Câmeras CBIA e IMDB: capacitância não contada. Estimativa: 0,3–1 mF em cada câmera. A IMDB não entra no J18.

---

## 3. Partida normal (rede ligada): a carga trilho por trilho

### 3.1 Corrente de carga dos capacitores

I = C · ΔV / t_subida, com subida linear [dedução]:

| Trilho | C (estimada) | Subida de 50 ms (PPQ a plena carga) | Subida de 10 ms (PPQ leve, se for mais rápida) | Subida de 1 ms (reencaixe) |
|---|---|---|---|---|
| 5,3 V | 2,5 mF (+1 mF câmeras) | 0,37 A | 1,9 A | ~19 A (na prática, limitada pela fonte; §4) |
| 3,3 V | 2 mF (+1 mF câmeras) | 0,2 A | 1,0 A | ~10 A |
| 12 V | 0,2 mF (+0,2 câmeras) | 0,1 A | 0,5 A | ~5 A |

- [dedução forte] Na partida pela rede, a carga dos capacitores pede **décimos de ampère**. A fonte tem 15 A no 3,3 V e no 5 V. **O surto dos capacitores não explica a falha.** Ele só fica grande no reencaixe (§4).
- [dedução] Pela mesma conta, um soft-start no J18 de 5–10 ms (§7.2) pede 1–3 A no 5,3 V. Dá folga e não derruba a PPQ.

### 3.2 Cargas que começam a puxar com tensão baixa

| Carga | Comportamento na subida | Quanto | Rótulo |
|---|---|---|---|
| FPGA da câmera CBIA (Spartan-IIE, se confirmado) | "Surto de energização": entre 0,6 e 0,8 V de núcleo vira uma carga de 0,3–6 Ω; mínimo garantido de 0,3–0,5 A por FPGA comercial, na prática até ~1 A, por alguns ms. Se a fonte não entrega, o núcleo **para num patamar** e o FPGA não liga | 2 câmeras → ~0,6–2 A, tirados do trilho que alimenta o 1,8 V da câmera (3,3 ou 5,3 V: não verificado) | [fato] XAPP450 (Xilinx), para a família; [dedução] para esta placa (FPGA da CBIA lido só pelo tamanho do bitstream; o 1,8 V da CBIA está no ponto C308 do manual) |
| Spartan-IIE, tempo de subida | o núcleo **não pode subir em menos de 500 µs** e não pode ter degrau negativo | — | [fato] XAPP450. [dedução] o reencaixe dá ~0,5–1 ms no trilho de entrada; se o regulador da câmera acompanhar, isso encosta no limite de 500 µs. Não há indício de problema (o 40-76 já foi explicado pelo pacote de FPGA), mas é um motivo a mais para não reencaixar a quente |
| APEX 20KE e FLEX 6000 da SUC (antes de configurar) | corrente de repouso baixa (APEX 20KE: ICC0 de 5–10 mA); exigem subida monotônica em ≤ 100 ms | pequena | [fato] datasheet APEX 20K (tab. 29) e psu/08 §1 |
| LDO IC76 (MIC29302, 1,8 V) | em dropout funciona como chave fechada: a saída acompanha a entrada, sem patamar | = consumo do APEX (pequeno antes da configuração) | [fato] tipo do CI; [dedução] o comportamento |
| 386EX segurado em reset | até ~250 mA a 25 MHz | 0,25 A no "+5" (via o elemento de ~0,24 V) | [fato] datasheet (rel. 24 §B2) |
| SRAM, FIFOs OKI, buffers LCX/ACTQ | CMOS parado: correntes de espera; abaixo do VCC mínimo, consumo indefinido mas moderado | 0,1–0,5 A somando | [dedução] |
| Ventoinha 12 V (pela LME) | ventoinha DC sem escova: o CI parte com ~4–6 V e puxa 1,5–2× a corrente nominal até girar | 0,2–0,6 A por ~0,5–2 s | [dedução]; modelo da ventoinha não lido |
| Motores (câmera 12 V, passo 24 V, ATAC) | desligados até o firmware mandar | ~0, **a menos** que o driver do motor de passo energize as fases com a SUC em reset | [dedução]; a medir no 24 V |
| Lâmpada | inversor no lado de rede, acende por comando ~segundos depois | 0 na PPQ | [fato] manual §3.4; [dedução forte] |

[fato, FAQ Mean Well, citada em `08-asia.md`] Cargas que puxam corrente grande com tensão baixa podem segurar a saída e impedir a partida (Q9: motores, lâmpadas e cargas capacitivas; Q20: drivers que partem com metade da tensão). [dedução] Nesta placa as cargas desse tipo são pequenas diante dos 15 A: a soma do surto das câmeras com a ventoinha dá ~1–3 A. Isso só pesaria se a PPQ estivesse com o limite de corrente muito baixo ou com o VCC do controlador no limite (psu/07 §3: o ciclo de VCC entre ~12 e 9,1 V). Uma fonte nesse estado apareceria como dente de serra nas saídas, e a única leitura que temos de uma partida falha (4,95 V) não é isso.

### 3.3 Estimativa por trilho: regime e reset

Tudo **[dedução]**, em ordem de grandeza, a partir do tipo de cada CI e de placas parecidas. Serve para escolher a escala e o shunt.

| Trilho | Em reset / logo após ligar | Em regime (aquecendo, motores parados) | Picos de operação | Limite PPQ | Leitura |
|---|---|---|---|---|---|
| 3,3 V | 0,5–1,5 A | 1,5–3,5 A (SUC 0,7–2; 2 câmeras 0,6–1,2; IMDB 0,1–0,2; painel) | idem | 0–15 A | folga enorme; sem mínimo |
| 5,3 V | **0,6–1,5 A** | **0,8–1,8 A** (CPU ~0,3; câmeras 0,4–1; IMDB, LME, MDA) | idem | **2**–15 A | **provavelmente abaixo do mínimo**, mais ainda em reset |
| 12 V | 0,15–0,6 A (câmeras 0,1–0,3; ventoinha) | 0,2–0,6 A | +0,3–0,8 A (motor da câmera, ATAC) | **0,2**–3 A | perto do mínimo; depende da ventoinha (que pode estar lenta a frio, NTC) |
| 24 V | 0–0,3 A | 0–0,3 A (corrente de retenção do passo, se houver) | 0,3–1 A ao alimentar papel | 0–1 A | sem mínimo |

- [dedução] Pela própria especificação, a Contex escolheu uma fonte com 10 A nominais no 3,3 V e no 5 V. O scanner deve usar uma fração disso. A carga mínima de 2 A no 5 V foi escrita para uma fonte de uso geral, não para esta placa.
- [dedução, fraca] A queda de 0,24 V (PPQ) contra 0,33 V (ATX) entre 5V_CAM e "+5" combina com um Schottky em série levando poucas centenas de mA. Não dá para tirar a corrente disso sem saber o diodo.
- **[conclusão provisória]** O ponto mais provável de "carga fora da especificação" é **o 5,3 V abaixo de 2 A**, justamente durante o reset. Com isso, o mag-amp do 3,3 V perde folga e os trilhos semirregulados ficam fora da faixa garantida (psu/07 §7, mecanismo 1; psu/14). A medição da §6 decide.

---

## 4. Por que replugar o J18 com a fonte de pé funciona: a visão da carga

### 4.1 O que muda para a placa (resumo)

| Aspecto | Partida pela rede (falha às vezes) | J18 replugado com a PPQ ligada (funciona) | ATX (funciona) |
|---|---|---|---|
| Subida que a placa vê | ~50 ms (a plena carga; com carga leve, desconhecida), forma não garantida | **~0,5–1 ms** (conta na §4.2) | 0,1–20 ms pela norma; forma monotônica exigida |
| Estado da fonte | soft-start em curso, VCC do controlador ainda pelo resistor de partida, mag-amp sem amplificador de erro alimentado | **regime**: malha fechada, VCC pelo enrolamento auxiliar, mag-amp regulando | fonte de PC; PS_ON não usado aqui |
| Carga durante a subida da fonte | placa inteira (reset + câmeras + ventoinha) | só IMDB + LME (a placa entra depois) | placa inteira |
| Ordem dos trilhos na placa | a da PPQ (desconhecida) | aleatória no milissegundo do encaixe (pinos Mini-Fit sem escalonamento) | 12 V/5 V ≥ 3,3 V pela norma |
| Repique | não | sim: o contato fecha e abre algumas vezes em poucos ms | não |

### 4.2 Conta do reencaixe a quente [dedução]

Modelo: os capacitores de saída da PPQ (C_f, desconhecida; para a conta, ~3–5 mF no 5 V) já estão em 5,3 V. Os da placa (C_p ≈ 2,5–3,5 mF) estão em zero. Entre eles, o chicote e os contatos: ida e volta de ~1,5 m de fio 18 AWG (~21 mΩ/m, fios em paralelo por trilho) mais 4 contatos (VH e Mini-Fit, ida e volta, 10–20 mΩ cada pela Molex). Isso dá R ≈ 25–50 mΩ e L ≈ 0,5–1 µH.

1. **Divisão de carga instantânea:** V ≈ 5,3 · C_f / (C_f + C_p) ≈ 5,3 · 4/(4+3) ≈ **3,0 V**. Nos primeiros ~50–100 µs, o 5,3 V **da própria saída da PPQ** cai para ~55–65 %. Isso vale também para a IMDB e a LME, que ficam no mesmo trilho antes do J18.
2. **Pico de corrente:** com R ≈ 35 mΩ e L ≈ 0,7 µH, o circuito fica perto do amortecimento crítico (R_crit = 2√(L/C_eq) ≈ 37 mΩ para C_eq ≈ 1,7 mF). No amortecimento crítico o pico é I ≈ 2V/(e·R) ≈ 110 A com R = 35 mΩ. Com R = 50 mΩ e a ESR dos capacitores da PPQ, cai para ~50–80 A. Faixa: **50–110 A**, com τ = 2L/R ≈ 40 µs. A energia perdida nas resistências é ½·C_eq·V² ≈ **25 mJ por encaixe**, boa parte nos contatos de estanho.
3. **Recuperação:** daí em diante, a malha da PPQ empurra a corrente até o limite (15 A × 1,05–1,35 ≈ 16–20 A). A derivada fica em dV/dt ≈ 18 A / 7 mF ≈ 2,6 V/ms. **Faltam ~2,3 V, que sobem em ~1 ms.**
4. Repique: cada abertura e fechamento repete parte do item 1, com arco nos contatos (psu/07 §5–6; rel. 12: "não ligar/desligar com tensão" é da própria Molex).

Resultado: a placa vê um degrau até ~60 % em dezenas de µs e o restante em ~1 ms. **É uma subida ~50 vezes mais rápida que a da PPQ pela rede, e com a fonte já regulando.** Os números de C_f, R e L são estimativas, mas a ordem de grandeza (pico de dezenas de A, subida de ~1 ms) se mantém dentro de qualquer faixa razoável.

### 4.3 Quais explicações isso favorece [dedução]

1. **Subida rápida → reset certo.** Se o RESET do 386EX sai de um RC ou de um supervisor fraco, a subida de ~1 ms dá um pulso de reset inteiro. A de 50 ms pode encurtá-lo ou apagá-lo (rel. 24, H1; tabela de pico do RC na §C). É a hipótese que melhor explica "PPQ falha, ATX e reencaixe funcionam", e é compatível com a fonte de pé em 4,95 V na falha.
2. **A fonte "já venceu" a própria partida.** No reencaixe, a carga entra numa fonte com malha fechada. Os mecanismos de partida da própria fonte deixam de existir: sobressinal do mag-amp com pouca carga, VCC do FAN4803 caindo antes do enrolamento auxiliar assumir e um eventual patamar na subida causado pelas cargas da §3.2. Pela leitura de 4,95 V, esses mecanismos não parecem ser o caso típico. Mas só uma captura de **tensão e corrente** na partida falha os exclui.
3. **Carga mínima.** No reencaixe, durante a subida da PPQ ficam pendurados só a IMDB e a LME, ou seja, **ainda menos carga**, e a fonte sobe bem. Logo, a PPQ sobe sem a carga mínima. O que a falta de carga mínima pode estragar é a **forma** dos trilhos semirregulados (3,3 V por mag-amp, 12 V) enquanto a placa está em reset, e não a partida da fonte. O teste com resistor de carga separa isso (§7.1).
4. **Repique = várias tentativas.** Mesmo que um encaixe "dê errado", os fechamentos seguintes dentro de poucos ms são novos resets. Isso explica por que às vezes é preciso replugar mais de uma vez.
5. **Carga residual não parece ser o caso.** Com as pré-cargas internas (~51 Ω no 5 V) e ~8 mF somados, τ ≈ 0,4 s: em 2–3 s desligada, a placa já está em zero. [dedução] Vale testar mesmo assim: esperar 30 s entre tentativas pela rede muda alguma coisa?

[dedução] A ATX pelo mesmo chicote parte de primeira (sessão 1, linha 3; correção de 6/dez). Então o contato do J18 não é o fator principal. O que muda é a **fonte**: forma e tempo de subida, ordem, carga mínima.

### 4.4 Efeito colateral do reencaixe e do relé

- [dedução] O passo 1 da §4.2 derruba o trilho **também na IMDB** (o J2 fica antes do J18) por ~0,1 ms, para ~60 %. Um relé atrasado no J18 (rel. 43, versão A) repete esse tranco a cada partida, com 50–110 A passando pelos contatos do relé. Por isso a versão com MOSFET e rampa (§7.2) é preferível como solução, e o relé fica só como teste.

---

## 5. Comparação com os limites da PPQ

| Limite | Situação estimada | Risco | Rótulo |
|---|---|---|---|
| Corrente máxima (15 A / 15 A / 3 A / 1 A) | regime bem abaixo; partida pela rede bem abaixo | nenhum | [dedução] |
| Pico no reencaixe | 50–110 A por ~0,1 ms, tirados dos capacitores de saída; depois 16–20 A em limite de corrente por ~1 ms | a fonte aguenta (corrente constante, volta sozinha); **os contatos e o resto do trilho sofrem** | [dedução]; tipo de proteção [fato] |
| Carga mínima 5 V (2 A) | 0,6–1,8 A estimados | **provável violação**, mais forte em reset | [dedução] — medir |
| Carga mínima 12 V (0,2 A) | 0,15–0,6 A | possível violação a frio (ventoinha lenta) | [dedução] — medir |
| Subida de 50 ms a plena carga | a carga real é leve, e o tempo com carga leve não é especificado | a forma é que importa (monotônica, sem patamar); FPGAs Altera ≤ 100 ms e monotônica | [fato] para os limites; forma [não verificado] |
| Ordem entre saídas | sem especificação; ATX exige 12 V e 5 V ≥ 3,3 V | desconhecido | [fato] ausência |
| OVP 3,3 V a partir de 3,6 V | mag-amp com pouca carga pode passar na partida | trava (só volta religando a rede); **não** combina com 4,95 V presentes | [fato] limites; [dedução] |
| Potência em convecção (70 % = ~80 W) | consumo estimado de 20–35 W | nenhum | [dedução] |

---

## 6. Como medir a corrente de cada trilho com o que o Rafael tem

**Antes de tudo:** pinagem do J18 por continuidade, com o scanner fora da tomada (rel. 12 §D/§G). Sem ela não se monta nada no J18. Na saída da PPQ a pinagem é conhecida (CN3: 3,3 V ×3, GND ×5; CN2: 5,3 V ×3, 12 V, 24 V).

### 6.1 Corrente de regime: shunt + multímetro (custo ~R$ 15–25 por trilho)

- Peça: **shunt de amperímetro 10 A / 75 mV** (7,5 mΩ, latão com dois parafusos grossos e dois finos de medição). [fato] No Mercado Livre há anúncios a ~R$ 24,80; no AliExpress, a ~R$ 28.
- Onde: no lado da PPQ, emendar os 3 fios do 5,3 V num borne, ligar o shunt entre esse borne e os pinos do CN2 (um adaptador com plugue VH e fio 16 AWG). Assim se mede o **trilho inteiro** (J18 + IMDB + LME). Para medir **só a SUC**, o shunt vai no adaptador Mini-Fit do J18 (o mesmo que o MOSFET da §7.2 vai usar).
- Leitura: multímetro em 200 mV DC nos parafusos finos. **I = mV / 7,5**, ou seja, 15 mV = 2 A. Com resolução de 0,1 mV, isso dá ~13 mA.
- Queda: 37 mV a 5 A. Tolerável num teste. Lembrar que o 5,3 V tem tolerância +0/−0,2 V.
- Custo zero, menos preciso: usar o **próprio fio do chicote** como shunt. Medir os mV entre o pino da PPQ e o pino do J18 do mesmo trilho, com a placa funcionando. Calibrar o fio passando uma corrente conhecida por ele (o resistor de 2,2 Ω da §7.1: 5,3/2,2 ≈ 2,4 A). Isso também mede a queda nos contatos (psu/07 §5).
- Opcional: alicate amperímetro DC (UNI-T UT210E: [fato] R$ 310–620 nos anúncios vistos). Mede sem abrir nada, abraçando os fios de um trilho só, mas lê ~10 mA no melhor caso e não acompanha a partida.

O que anotar, para cada trilho: corrente em reset (falha) e na partida boa (aquecendo); com ventoinha fria e quente; com o motor de passo parado. **O valor do 5,3 V em reset é o número que decide a §7.1.**

### 6.2 Corrente na partida: shunt + DSO152

[fato] O DSO152 tem 1 canal, 2,5 MS/s, 200 kHz de banda e 10 mV/div no mínimo, com entrada de 1 MΩ.

- **Segurança do terra (crítico):** com o shunt no lado positivo, a garra do osciloscópio fica no potencial do trilho. O DSO152 tem de estar **só na bateria, com o cabo USB/carregador desconectado**. Com o USB ligado a um PC ou carregador aterrado, a garra põe o trilho em curto com o terra. [dedução]
- Shunt para a partida: as correntes esperadas na rampa são 0,3–2 A. Com 7,5 mΩ isso dá 2–15 mV, pouco para 10 mV/div. Use **25–50 mΩ** (4 ou 2 resistores de 0,1 Ω/5 W em paralelo, ~R$ 1–3 cada). 1 A vira 25–50 mV. Só para a captura, e de preferência primeiro no 12 V e no 24 V, onde a queda extra não pesa. No 5,3 V, 50 mΩ a 2 A tiram 0,1 V. Aceitável por alguns segundos de teste, mas anote.
- Ligação: ponta no lado da fonte, garra no lado da carga (corrente positiva = tensão positiva).
- Ajuste: Single, borda de subida, 10 mV/div (ou 20), disparo a ~1 div, 5–10 ms/div. A janela começa no disparo, então o atraso de 800 ms da PPQ não atrapalha. Capturar 5 partidas boas e 5 falhas.
- O que procurar:
  - **corrente subindo e voltando em ~ms** = carga dos capacitores (esperado: décimos de A);
  - **um "dorso" de corrente alta enquanto a tensão está baixa** = cargas da §3.2 (surto do FPGA da câmera, ventoinha). É o mecanismo da FAQ da Mean Well;
  - **dente de serra** = a fonte tentando partir de novo (VCC do controlador);
  - corrente que fica baixa e plana na falha e sobe na partida boa = **CPU parada em reset** (a assinatura esperada pela hipótese do reset).
- Tensão e corrente juntas: o DSO152 é de um canal só. Use o ESP32 (`tools/esp32-monitor`) gravando 3,3 V e 5 V na mesma partida e o DSO na corrente, ou repita a captura com o mesmo disparo.
- Reencaixe (para confirmar a §4.2, **uma vez só**, porque cada vez gasta o contato): 10 µs/div, disparo em ~5 A no shunt de 7,5 mΩ (37 mV). Os 200 kHz de banda deixam ver um pulso de dezenas de µs, com o pico achatado.

### 6.3 Registro contínuo: ESP32 + INA226 (~R$ 37 por módulo)

- [fato] Módulos INA226 no Mercado Livre: ~R$ 37 a unidade, R$ 57,90 o par. O INA226 mede a queda no shunt e a tensão do barramento (0–36 V de modo comum: serve para os 4 trilhos) e fala I²C.
- Ligação: um módulo por trilho (3,3, 5,3, 12 V; endereços diferentes pelos jumpers A0/A1). **Tirar o shunt de 0,1 Ω da placa do módulo** e ligar IN+/IN− aos parafusos finos do shunt de 7,5 mΩ, porque 0,1 Ω derrubaria 0,3 V a 3 A. GND do módulo ao GND do scanner, como já se faz com o monitor ESP32. Nunca alimentar o ESP32 pelo scanner.
- Ritmo: [fato, datasheet TI, não relido nesta sessão] conversão mínima de 140 µs por canal. Com shunt e barramento, sem média, e o I²C a 400 kHz, dá ~1 leitura/ms por trilho. É o suficiente para ver a rampa de 50 ms (~50 pontos), o consumo em reset e a ventoinha partindo. Não serve para o pico do reencaixe (µs).
- O ADC do próprio ESP32 não mede um shunt de mV direto (o ruído é de dezenas de mV). Para ele, só tensões, como faz o `scanner_monitor.ino`. [não verificado nesta sessão] No modo contínuo (DMA) do ESP-IDF o ADC vai a centenas de kamostras/s.
- Resultado esperado: um CSV com I(t) e V(t) dos três trilhos em cada tentativa, com marcação de sucesso ou falha. É a prova direta da tabela da §3.3.

---

## 7. Soluções

### 7.1 Resistor de carga mínima (se o 5,3 V em reset der < 2 A)

- Cálculo: R = 5,3 / (2,0 A − I_medida + 0,3 A de margem). Exemplos: se a placa puxar 0,8 A em reset, R = 5,3/1,5 ≈ **3,3 Ω** (8,5 W); se puxar quase nada, **2,2–2,7 Ω** (10–13 W).
- 12 V, se der < 0,25 A: **56 Ω / 5 W** (0,21 A, 2,6 W) (psu/14 §7).
- Onde: no lado da PPQ (CN2), para valer desde o primeiro milissegundo da subida e ajudar o mag-amp do 3,3 V.
- Montagem: resistor de alumínio de 50 W **parafusado no chassi** (sem dissipador, um de 25 W só aguenta ~12 W), longe dos eletrolíticos da PPQ. Ou porcelana de 50 W com ar.
- Preços vistos [fato]: 2R2 50 W de porcelana no Mercado Livre a ~R$ 15,83 a unidade (kit de 3); Soldafria e Ponto da Eletrônica com 2R2 50 W; resistores de alumínio de 50 W na TMG e no ML (~R$ 20–35).
- Custo: ~10 W a mais de calor dentro do scanner, perto de uma fonte que já trabalha em convecção. [dedução] Aceitável, mas é remendo. Na fonte nova (psu-v2) o requisito R-I-05 elimina a carga mínima.
- Teste A-B-A: 20 partidas a frio sem a carga, 20 com, 20 sem. Se a falha some só com a carga, está confirmado (psu/07 §8 linha E; psu/14 §8).

### 7.2 Atraso + rampa no J18 com MOSFET (a solução que imita a ATX)

Ideia (base: rel. 43, versão B, com os números deste arquivo):

- Um módulo temporizador NE555 com relé de 12 V (~R$ 16–30) fecha **~2 s depois** de a PPQ subir.
- O contato do relé carrega um RC no gate de dois N-MOSFET IRLB3034, um no 3,3 V e outro no 5,3 V do J18, com o GND passando direto.
- Os MOSFETs trabalham como seguidores de fonte: a saída sobe com o gate e sem degrau.
- **Rampa alvo: 5–10 ms.** A carga dos capacitores pede 1–3 A (§3.1). A PPQ não cai, a IMDB não leva tranco (§4.4) e o resultado fica dentro da faixa ATX que a placa aceita.
- Gate comum para os dois MOSFETs: o 3,3 V e o 5,3 V sobem **juntos** (mesma inclinação) até o 3,3 V chegar ao valor final. O 3,3 V nunca passa o 5,3 V, como pede a norma ATX.
- Tensão de gate: o RC é alimentado pelo 12 V da PPQ (atrás do contato do relé). O gate termina perto de 11–12 V, o que dá VGS de ~6 V no 5,3 V e ~8 V no 3,3 V. Fica abaixo dos ±20 V do datasheet e acima dos 4,5 V em que o RDS(on) é especificado (2,0 mΩ máx.) [fato, Infineon, via rel. 43]. Resistor de 100 kΩ do gate ao terra para descarregar no desligamento.
- **12 V do J18:** deixar direto num primeiro momento. Ele chega junto com a PPQ, antes do 3,3 V e do 5,3 V, e "12 V antes" é permitido pela norma ATX. Se o teste pedir chavear o 12 V também, use um P-MOSFET no lado alto (gate puxado ao terra por RC) ou um terceiro N-MOSFET com gate tirado do 24 V e zener de 12 V entre gate e fonte.
- Dissipação na rampa: ~½CV² + I_carga·(V/2)·t ≈ 35 + 40 mJ ≈ **~0,1 J** por partida. Um TO-220 aguenta sem dissipador. Em regime, 2 mΩ × (2 A)² ≈ 8 mW.
- Preço [fato]: IRLB3034 no Mercado Livre a ~R$ 8,63 o pacote de 4 (preço suspeito de falsificação) e ~R$ 18,90 a unidade na Shopee. A rel. 43 recomenda loja com nota (Eletronic Brasil, ETI).
- Total: ~R$ 60–120 com extensão Mini-Fit, capacitores (0,47–4,7 µF para varrer o tempo), resistores, módulo e barra de terminais.
- Bônus de diagnóstico: trocando o capacitor do gate se varre o tempo de subida (≈4 → 40 ms). Se a placa parte sempre com rampa curta e começa a falhar a partir de um certo tempo, a hipótese do reset sensível à rampa fica praticamente provada, e esse número vira requisito da psu-v2.
- Primeiro na bancada, **sem o scanner**: PPQ com as cargas da §7.1 e o DSO na saída do MOSFET.

### 7.3 Relé temporizado puro (só como teste)

- Copia o reencaixe, inclusive o repique e o pico de 50–110 A da §4.2 nos contatos do relé, e derruba o trilho da IMDB a cada partida (§4.4). Os dados do relé automotivo (contato < 100 mΩ garantido, ~0,5 V a 5 A no pior caso) estão no rel. 43 §C.
- Use para responder uma pergunta: "partir com a fonte já de pé resolve?". Se resolver, monte a §7.2 como solução.

### 7.4 NTC: não usar no lado DC

- [fato] Um NTC 5D-9 típico tem 5 Ω frio e cai "bem abaixo de 0,5 Ω" a 3 A. [dedução] Mesmo 0,2 Ω quente derrubam 0,4 V a 2 A no 5,3 V, cuja tolerância é +0/−0,2 V. E com a placa puxando só 1–2 A, o NTC nem esquenta direito.
- Pior: ele **deixa a subida mais lenta** e com forma ruim, exatamente o contrário do que parece fazer a placa partir.
- A limitação do surto de rede já existe dentro da PPQ (pegada RTH1 vista nas fotos, psu/15). No lado DC, a rampa controlada por MOSFET faz o papel do NTC sem a queda.

### 7.5 Ordem sugerida

1. Pinagem do J18 (continuidade, sem tensão).
2. §6.1: corrente de regime e em reset por trilho, com o shunt de 7,5 mΩ e o multímetro.
3. §6.2: 5 partidas boas e 5 falhas com o DSO152 na bateria (corrente) e o ESP32 (tensão).
4. Se o 5,3 V em reset der < 2 A: §7.1, teste A-B-A.
5. Em paralelo ou depois: §7.2 na bancada sem o scanner, depois no scanner, com 20 partidas e a varredura do capacitor.
6. Parar de reencaixar o J18 energizado: 25 mJ e dezenas de ampères por encaixe em contato de estanho (§4.2).

---

## 8. Lista de compras (preços vistos em 7/dez/2026, sem frete)

| Item | Uso | Preço visto | Onde |
|---|---|---|---|
| Shunt 10 A / 75 mV (7,5 mΩ) ×3 | §6.1, §6.3 | ~R$ 24,80 cada | Mercado Livre ("shunt resistor 10a 75mv"); AliExpress ~R$ 28 |
| Resistor 0,1 Ω 5 W ×4 | shunt de 25–50 mΩ para o DSO (§6.2) | ~R$ 1–3 cada [não verificado] | lojas da Santa Ifigênia |
| Módulo INA226 ×3 | §6.3 | ~R$ 37 (ou R$ 57,90 o par) | Mercado Livre |
| Resistor 2R2 50 W (porcelana) ou alumínio 50 W 2R2–3R3 | §7.1 | ~R$ 15,83 cada (kit de 3); alumínio ~R$ 20–35 | Mercado Livre; Soldafria; Ponto da Eletrônica; TMG |
| Resistor 56 Ω 5 W | §7.1 (12 V) | ~R$ 1–3 [não verificado] | qualquer loja |
| IRLB3034 ×2 (+reserva) | §7.2 | R$ 8,63 (4 peças, ML) a R$ 18,90 (1 peça, Shopee) | ML, Shopee, Eletronic Brasil, ETI (preferir com nota) |
| Módulo temporizador NE555 12 V com relé | §7.2/7.3 | ~R$ 16–30 | Saravati, ML, Usinainfo (rel. 43) |
| Extensão Mini-Fit Jr 2x4 | §7.2 e shunt só da SUC | R$ 20–50 | rel. 28 |
| (Opcional) alicate DC UNI-T UT210E | §6.1 sem abrir fios | R$ 310–620 | ML, Shopee, Loja Elétrica |

---

## 9. O que continua em aberto

- Corrente real de cada trilho, em reset e em regime (a §6 mede).
- Capacitância de saída da PPQ e das câmeras (muda os números da §4.2, não a conclusão).
- Se os capacitores da SUC são polímero ou eletrolítico comum (a marcação "Y1409/Y1275/Y1261" não foi identificada).
- Qual FPGA está na CBIA (ler o chip grande) e de qual trilho sai o 1,8 V dela.
- Se o driver do motor de passo energiza as fases com a SUC em reset (medir o 24 V em reset).
- Se a subida da PPQ com carga leve é mais rápida ou mais lenta que os 50 ms declarados, e se é monotônica (osciloscópio).
- Pinagem do J18.

## Fontes

Web (lidas ou vistas em 7/dez/2026):
- Xilinx XAPP450, *Power-On Requirements for the Spartan-II and Spartan-IIE Families* (surto de energização, 0,6–0,8 V, 0,3–6 Ω, rampa ≥ 500 µs no Spartan-IIE, patamar com limite de corrente): https://docs.amd.com/api/khub/documents/VXjP5lfTLv9xO0CZvKdrBA/content
- Altera, *APEX 20K Programmable Logic Device Family Data Sheet*, tab. 29 (ICC0 5–10 mA em repouso), só trecho da busca: https://www.rxelectronics.id/datasheet/19/EP20K160EQC240-3N.pdf
- FNIRSI DSO-152, especificações (1 canal, 2,5 MS/s, 200 kHz, 10 mV/div): https://www.fnirsi.com/products/dso-152 ; manual: https://manuals.plus/asin/B0FKN1S22Y
- Espressif, ADC em modo contínuo (ESP32): https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/peripherals/adc/adc_continuous.html
- NTC 5D-9 (5 Ω frio, "much less than 0.5 Ω" a 3 A), só trecho da busca: https://www.amazon.com/clp/B019RPDBJU
- Mercado Livre, INA226: https://lista.mercadolivre.com.br/ina226 ; shunt 10 A/75 mV: https://lista.mercadolivre.com.br/shunt-resistor ; resistor 2R2 50 W: https://www.mercadolivre.com.br/resistor-de-porcelana-22-ohms2r2-50w-5--kit-c-03-pcs/up/MLBU3063316609 ; IRLB3034 (4 peças): https://www.mercadolivre.com.br/4-transistor-irlb3034-mosfet-lb3034/p/MLB46186958 ; UNI-T UT210E: https://lista.mercadolivre.com.br/uni-t-ut210e
- Shopee, IRLB3034: https://shopee.com.br/Componente-Eletr%C3%B4nico-Irlb3034-Transistor-Mosfet-Canal-N-To-220-i.351541938.58271455156
- Soldafria, resistor 2R2 50 W: https://www.soldafria.com.br/resistor-de-2r2-50w-5 ; Ponto da Eletrônica: https://www.pontodaeletronica.com.br/resistor-2r2-50w-10.html ; TMG, resistor de alumínio 50 W: https://www.tmgeletronica.com.br/resistor/resistor-de-aluminio/resistor-de-aluminio-50w
- AliExpress, shunt 75 mV: https://pt.aliexpress.com/item/1005012871116156.html

No repositório: `research/psu/01`, `07`, `08`, `14`, `15`; `research/equivalentes-erros/08-asia.md` (FAQ Mean Well Q9/Q20); `research/noite-2026-12-06/12`, `24`, `43`; `design/psu-v2/01-requirements.md`; `docs/pt-BR/hp815mfp-registro-de-testes.md`; `analysis/pt-BR-raw/componentes.md` (via `/home/claude/agents/placa/componentes.md`); `research/placa-suc-rafa/08-comparacao-sucf01-vagner.md`; fotos `hardware/photos/2026-12-07_suc-rafa/suc-rafa-01, 02, 04`; mapa `hardware/maps/03_J18_J19_IC76.png`; manual Contex FSG/MTM/001 §3.3, §3.4, §3.7 (cópia privada, só paráfrase).
