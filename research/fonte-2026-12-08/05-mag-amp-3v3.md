# 05 — O mag-amp do 3,3 V da PPQ-1003D: funcionamento, deriva, oscilação lenta, carga mínima do 5 V, falhas e roteiro de medição

Escrito na noite de 7→8/dez/2026. **Pesquisa documental e plano de medição. Nenhuma medição nova foi feita e nada aqui manda mexer em hardware.** Complementa, sem repetir, o estudo aprofundado [`research/psu/14-magamp-minload-ovp-deep-dive.md`](../psu/14-magamp-minload-ovp-deep-dive.md) (teoria, patentes, relatos de conserto, carga mínima, OVP), o [`06-camada-fisica-alimentacao.md`](../firewire-2026-12-08/06-camada-fisica-alimentacao.md) (limites do DSO152 e o que a alimentação pode ou não explicar no FireWire) e o projeto [`design/psu-v2/04-rail-3v3.md`](../../design/psu-v2/04-rail-3v3.md).

Rótulos: **[fato, fonte]** = lido em documento, datasheet ou página; **[medido]** = registro de testes do projeto; **[relato]** = afirmação de alguém (fórum, dono); **[dedução]** = raciocínio meu, a conferir; **[não verificado]** = plausível, sem fonte lida.

> **ATENÇÃO: ALTA TENSÃO.** A PPQ-1003D tem PFC ativo: o capacitor principal do primário fica tipicamente em ~380–400 V CC [dedução: valor usual de saída de PFC boost; não medido nesta placa] e **continua carregado por minutos** depois de tirar a tomada. O dissipador **HS1 (primário) está energizado**. Tudo neste arquivo é medido **só no lado secundário** (do rasgo de isolação para o lado dos conectores CN2/CN3): terra da ponta sempre num pino COM da saída. Prender e soltar pontas **com a fonte fora da tomada** e as saídas descarregadas. Nunca encostar a ponta, a garra ou uma chave de fenda metálica em HS1, no FAN4803, no SCR1 ou no capacitor grande. Nunca interligar HS1 e HS2 (nota do datasheet). Ajuste de trimpot com chave plástica de ajuste.

---

## Resumo (10 linhas)

1. O 3,3 V **não tem regulador próprio de verdade**: ele "recorta" o mesmo pulso do enrolamento que gera o 5 V. O reator saturável L4 atrasa a subida de cada pulso; o transistor de reset (um PNP comandado por um TL431, segundo a placa irmã) decide quanto atrasar. **O mag-amp só consegue tirar tensão, nunca pôr.**
2. Quem regula o pulso é a malha principal (FAN4803 + optoacoplador + U5 LM358 + TL431), que olha o **5 V** (talvez uma mistura 5 V/3,3 V). Se o 5 V tem pouca carga, o pulso encolhe e o 3,3 V perde "folga" e **cai sob carga**. Isso é regulação cruzada, documentada em vários casos.
3. Uma leitura de 2,9 V (2024) não se explica só pelo trimpot (a faixa vai de 3,14 a 3,63 V). Ela aponta para falta de folga, reset excessivo, diodo/núcleo, queda nos fios ou multímetro fazendo média de uma oscilação.
4. A "oscilação lenta de ~130 mV" tem quatro candidatos: referência de terra (melhorou ao parafusar a IMDB), queda variável no chicote (o 3,3 V é o trilho de maior corrente), malha do mag-amp instável (a literatura cita a ESR do capacitor de saída como parâmetro crítico, e a fonte foi recapeada) e falta de folga intermitente. **Depois de aterrar, o 5 V ficou parado (5,32 V) e o 3,3 V continuou variando 3,20–3,35 V.** Isso aponta para algo **específico do 3,3 V**.
5. O teste que mais separa com o DSO152 é o **degrau de carga** no 3,3 V (a malha do mag-amp fica na faixa de kHz, dentro dos 200 kHz do aparelho). Toque amortecido = malha sã. Toque longo ou oscilação sustentada = margem de fase ruim.
6. Medir em três pontos (CN3 da fonte, J18, +3,3V_A1 da IMDB), com o scanner e com carga fictícia, com e sem 2,5 Ω no 5 V. O roteiro e os critérios estão nas §6–7.
7. Aprovação na IMDB: CC de 3,25 a 3,40 V em todos os estados; variação lenta ≤ 50 mVpp em 60 s; 120 Hz ≤ 30 mVpp; comutação ≤ 50 mVpp (no DSO152); degrau de carga acomodando em ≤ ~3 ciclos, sem oscilação.
8. Trocar peças só depois de medir. Ordem provável: SVR2 (cursor), PNP e TL431 do reset, diodo de reset, retificador duplo D24 (mesmo tipo Schottky), capacitores de saída do 3,3 V (**mesma ESR**, não "a menor possível") e capacitor do primário (se houver 120 Hz). O L4 quase nunca falha.
9. Buck separado: elimina toda a classe "mag-amp/regulação cruzada" e dá 3,3 V firme sem carga mínima. Mas **não fecha sozinho a dúvida do FireWire**. O Código 10 já apareceu com a ATX (que também deu 3,16 V na placa), e um módulo buck barato traz ruído próprio. Para isso, o teste mais limpo é um LDO a partir do 5 V **só para a IMDB** (se o 3,3 V do J2 for isolado do J21), mais o teste de velocidade no Linux (doc 06 §7).
10. Uma placa custom (psu-v2) continua não justificada pelo FireWire. Ela se justifica pela partida e pela robustez, depois dos testes E0–E3 do `design/psu-v2/10`.

---

## 1. Topologia do 3,3 V nesta fonte

### 1.1 O que se sabe e de onde vem

| Peça / bloco | O que é | Rótulo |
|---|---|---|
| Diagrama de blocos: "MA & CONTROL" antes do retificador e filtro do 3,3 V; "detection circuit" no 3,3 V/5 V acionando um optoacoplador; "O.V.P." acionando outro | Mag-amp no 3,3 V; malha principal; OVP com trava | [fato, datasheet PPQ-1003, via research/psu/01 §4] |
| L4: toroide pequeno encapsulado, ~10 espiras de fio grosso, ao lado do transformador, D24 ao lado | Reator saturável (núcleo de laço quadrado) | [dedução, research/psu/15, pela foto] |
| Toroide verde de poucas espiras grossas, perto do segundo trimpot | Indutor de saída do 3,3 V | [dedução, research/psu/15] |
| TO-92 perto de D21/D22/R77, junto do trimpot perto de R78/R83/R82/C52 | Transistor de reset + SVR2 (ajuste do 3,3 V) | [dedução, research/psu/15; o manual Contex rotula SVR2 = 3,3 V] |
| U5 LM358P (TI), SHR1 (TO-92, provável TL431), U1/U2 optoacopladores, R57–R69, C33, C57 | Grupo de controle do secundário: malha principal e, talvez, OVP/limite de corrente | [fato: marcações na foto `feedback-area_U1-U2-optos_U5_SHR1_isolation-slot.jpg`; papel: dedução] |
| Placa irmã PPQ-1003-R4: 3,3 V do **mesmo enrolamento do 5 V**, controlado por TL431 + PNP 2SA1020; amp-op "6358" acionando o LED do opto de realimentação; resistores de carga fixos de 27 Ω (3,3 V), 51 Ω (5 V), 270 Ω (12 V); zeners de 3,6 V e 5,4 V no opto de OVP, que dispara um BT169D | Circuito clássico de reset de mag-amp | [relato, elforum.info, via research/psu/11 §D1 e 14 §1] |
| Serigrafia da nossa placa: "PPQ-1003-…", "4V0", "2001-11-…" | Revisão do layout de 2001 (unidade de 2005) | [fato, foto acima] |

### 1.2 Diagrama (deduzido; **não há esquema da PPQ**)

```
        transformador forward (secundário do 5 V)
               │  pulso de ~Vp volts, período 7,46 µs (134 kHz)
      ┌────────┴──────────────────────────┐
      │                                   │
  [diodo D 5 V]                         [L4 reator saturável]
      │                                   │  ← bloqueia o início do pulso até saturar
  indutor acoplado 5/12/24 (vermelho)   [D24 retificador duplo Schottky: direto + roda-livre]
      │                                   │
   C saída 5 V ──► CN2 (+5 V)           [toroide verde] ── C saída 3,3 V ──► CN3 (+3,3 V)
      │                                   │                    │
      └─► malha principal:                │            R carga fixa (~27 Ω, relato)
          TL431/LM358 → opto U1/U2        │                    │
          → FAN4803 (primário)            │      SVR2 + divisor ─► TL431 (erro)
                                          │                    │
                                          └── diodo de reset ◄── PNP (fonte de corrente de reset)
                                              (aplica volts-segundos negativos ao L4 no "off")
```

### 1.3 Como funciona, em números (exemplo)

[fato, Mammano/TI SLUP129, via research/psu/14 §2.1] O reator não saturado bloqueia; saturado, conduz. O atraso de cada pulso é igual aos **volts-segundos de reset** aplicados ao núcleo no intervalo desligado anterior. Alguns mA de reset controlam muitos ampères. Mais reset = mais atraso = saída mais baixa.

[dedução, exemplo numérico com valores supostos, para dar escala] Período a 134 kHz = 7,46 µs. Suponha que o pulso do secundário tenha Vp ≈ 16 V e a malha principal o deixe com ciclo D ≈ 0,36 para o 5 V em modo contínuo: 0,36 × 16 = 5,76 V ≈ 5,3 V + ~0,45 V de diodo. Para o 3,3 V o ciclo efetivo precisa ser (3,3 + 0,45)/16 ≈ 0,23. O L4 tem de "comer" (0,36 − 0,23) × 7,46 µs ≈ **1,0 µs** do início de cada pulso, ou seja, ~16 V·µs de bloqueio. O PNP precisa repor esses volts-segundos no intervalo desligado. Duas consequências:

- **Folga** = parte do pulso que sobra quando o reset é zero. Aqui é ~1 µs de 2,7 µs. A Magnetics recomenda projetar o secundário ≥ 20 % acima do necessário [fato, SR-4, via 14 §2.1]. Qualquer coisa que **encurte o pulso** (5 V com pouca carga, ripple de 120 Hz no barramento primário) ou que **roube volts** (diodo pior, queda no núcleo) come essa folga. Com folga zero, o reset vai a zero e a saída **ainda assim** cai.
- **O DSO152 vê isso só grosseiramente.** O atraso de ~1 µs é menor que o tempo de subida do aparelho (~1,75 µs, doc 06 §8.1) e equivale a ~2–3 amostras (400 ns cada). Dá para distinguir "atraso grande" de "atraso quase zero", mas não para medir.

### 1.4 Quem é o LM358 (U5)?

[relato, irmã] Um amp-op duplo aciona o LED do opto de realimentação, e o 3,3 V usa um TL431 próprio com o PNP. [dedução] Isso torna mais provável que o **U5 seja o amplificador de erro da malha principal** (metade A) e que a metade B faça limite de corrente ou proteção. O controle do mag-amp seria o TO-92 ao lado do L4, e não o U5. A literatura mostra as duas formas: um amp-op na malha e outro para proteção [fato, Mammano SLUP129; Magnetics SR-4 Fig. 5; ST AN1007 Fig. 3, via 14 §2.2 e §5]. **Rastrear os pinos 1 e 7 do U5 resolve em minutos** (com a fonte desligada e descarregada, continuidade até o LED do opto e até a base do PNP perto do L4).

---

## 2. Por que o 3,3 V derivaria para baixo

| # | Mecanismo | Assinatura | Como separar (lado secundário) | Rótulo |
|---|---|---|---|---|
| D1 | **Queda no caminho**: 3 pinos JST VH no CN3 + chicote + J18 + derivação de 4 fios até o J2 da IMDB, e o **retorno** pelos COM | CN3 correto, J18/IMDB baixos; a diferença cresce com a corrente | Medir CC no CN3 e na IMDB no mesmo estado; medir também **COM do CN3 × GND_T1** | [dedução] |
| D2 | **Falta de folga por 5 V leve** (scanner puxando menos de 2 A do 5 V) | 3,3 V cai quando a carga do 3,3 V sobe; volta ao pôr 2,5 Ω no 5 V; atraso no nó do L4 perto de zero | Passos 2 e 3 da §6 | [fato do mecanismo: TDK-Lambda, US 6.501.666, caso Corsair CX600, via 14 §3] |
| D3 | **Falta de folga por ripple do barramento primário** (capacitor principal cansado, PFC fraco) | Ripple de 120 Hz no 3,3 V, crescendo com a carga; 5 V também com 120 Hz | R3 da §6 | [relato: EEVblog, 2,7 V "no multímetro" eram 1,8–4 V a 100 Hz, curado com os capacitores do primário; via 14 §6] |
| D4 | **Reset demais** (PNP com fuga C-E, TL431 com fuga, divisor/SVR2 com cursor ruim, metade de proteção do U5 puxando o reset) | Atraso longo no nó do L4 com a saída baixa; REF do TL431 < ~2,5 V e mesmo assim reset fluindo | Passo 3 da §6 + tensão no REF do TL431 | [dedução a partir de ST AN1007 e Mammano, via 14 §2.6] |
| D5 | **Retificador ou núcleo**: D24 trocado por outro tipo, recuperação lenta do diodo de reset, fluxo residual | Cai com a carga e com a **temperatura**, mesmo com reset zero | Medir frio e depois de 30 min; atraso ≈ 0 e saída baixa | [fato: US 6.504.737, US 6.147.476; relato: AXP no Badcaps, 3,35 → 3,0 V após trocar o retificador; via 14 §2.2 e §6] |
| D6 | **Ponto de ajuste** (referência, divisor) | Estável, limpo, independente da carga, no valor errado | REF do TL431 = 2,5 V e saída fora: divisor/SVR2 | [dedução] |
| D7 | **Malha principal sentindo mistura 5 V + 3,3 V** | 3,3 V baixo faz o 5 V subir. O par de 2024 (2,9 V / 5,5 V) encaixa, mas também encaixa num SVR1 mal ajustado | Carregar só o 3,3 V e ver se o 5 V se mexe | [dedução, 14 §2.7 H] |

[medido] Hoje, na IMDB, com a fonte recapeada: 3,17–3,30 V antes de parafusar a placa e 3,20–3,35 V depois. Com a ATX, +3 = 3,16 V na placa principal. [dedução] **As duas fontes entregam o 3,3 V na borda de baixo** no ponto de uso, o que sugere uma parcela comum de queda no chicote e nos contatos (D1), além do que for da PPQ. A leitura de 2024 (2,9 V, ponto desconhecido) foi muito pior. O ajuste feito desde então mascara a causa sem dizer qual era.

---

## 3. Por que oscilaria: a "oscilação lenta de ~130 mV"

### 3.1 O que foi visto

- [medido, 17h05] IMDB **solta**: +3,3V_A1 "oscila" 3,17–3,30 V e +5,0V_D1 5,17–5,30 V. Mesma amplitude (~130 mV), aparentemente juntos.
- [medido, depois de parafusar e aterrar] +3,3V_A1 **3,20–3,35 V** (ainda ~150 mV de faixa); +5,0V_D1 = **5,32 V** (valor único); R34 = 5,35 V; "bem mais estável".
- Estado do scanner: NOT_READY, painel piscando o padrão de busca de câmera [medido, registro de testes]. [dedução] Nesse estado o firmware **refaz periodicamente a busca de câmera**, e a carga de 3,3 V (FPGAs, câmeras, lógica) deve variar em ciclos de segundos.

[dedução] A primeira observação (dois trilhos juntos) é a cara de **referência de terra**, e de fato melhorou ao parafusar. A segunda (só o 3,3 V variando, 5 V parado) é a cara de algo **específico do 3,3 V**. Ninguém mediu ainda **na saída da fonte** se a variação existe lá.

### 3.2 Candidatos e assinaturas

| # | Candidato | Mecanismo | Assinatura no DSO152 e no multímetro | Rótulo |
|---|---|---|---|---|
| O1 | **Queda variável no caminho** | O 3,3 V é o trilho de maior corrente. Se a busca de câmera varia a corrente do 3,3 V em ~1–2 A e o caminho ida+volta tem ~50–100 mΩ (3 contatos VH, fio, J18, derivação, retorno), ΔV = 50–200 mV. O 5 V da IMDB vem por outro fio, com outra corrente | Variação **na IMDB e não no CN3**; degraus sincronizados com a busca de câmera; amplitude proporcional à corrente | [dedução, valores de resistência supostos] |
| O2 | **Malha do mag-amp com pouca margem de fase** | A malha do mag-amp tem uma ressonância de 2ª ordem cuja frequência depende do reator e da condição de linha/carga. A **ESR do capacitor de saída**, a indutância do choke e a permeabilidade do reator são as variações críticas [fato, Yang, Chen, Jamerson e Wu, IEEE Trans. Power Electronics, 1991]. Numa fonte recapeada, um capacitor de ESR muito diferente da original desloca o zero de ESR em que a compensação se apoiava. **Contraponto:** um técnico experiente do Badcaps escreve que circuitos de mag-amp "não se importam tanto" com capacitores de baixa ESR quanto a saída principal [relato, trecho de busca] | Toque longo ou oscilação **na faixa de centenas de Hz a dezenas de kHz** no 3,3 V, já no CN3, piorando com certas cargas. O multímetro mostra só a média, que pode "andar" quando a amplitude muda | [fato + relato; aplicação: dedução] |
| O3 | **Interação entre as duas malhas** | Com a malha principal em modo corrente (FAN4803), uma oscilação numa malha quase certamente produz outra "simpática" na outra; o ganho da malha principal afunda perto do cruzamento do mag-amp [fato, Jamerson e Hosseini, SR-6, via 14 §2.5] | Oscilação no 3,3 V **e** um resíduo na mesma frequência no 5 V; tremulação na borda de subida no nó do L4 | [fato do mecanismo; aplicação: dedução] |
| O4 | **Falta de folga intermitente** | Quando a carga do 5 V cai (motor, lâmpada ou câmeras desligando), o pulso encolhe e o 3,3 V afunda até a carga do 5 V voltar | Vales no 3,3 V coincidindo com eventos de carga no **5 V**; some com 2,5 Ω no 5 V | [dedução, mecanismo do §2 D2] |
| O5 | **Referência de terra** | GND_T1 a 20–70 mV do chassi com a IMDB solta | Os dois trilhos juntos; some ao medir contra o GND do próprio capacitor | [medido; explica a 1ª observação] |
| O6 | **Artefato do multímetro** | Um multímetro integra ~100 ms (múltiplo de 1/60 s), o que rejeita bem 120 Hz [não verificado para o modelo do Rafael]. Oscilação de kHz não aparece como "andar lento", a não ser que a amplitude ou a média mudem | DSO152 mostra trilho parado e multímetro "andando": suspeitar do aparelho ou da ponta | [dedução] |

[fato, datasheet, via research/psu/01] Regulação de carga do 3,3 V = **±2 %** (±66 mV, faixa total de 132 mV), tolerância total ±3 %. [dedução] Uma variação de ~130 mV **cabe** na regulação de carga especificada se a carga passar de 20 % a 100 %. Mas o scanner não varia de 2 A para 10 A em segundos, e uma malha de mag-amp sã segura degraus de 1–2 A em poucas dezenas de mV. A amplitude é suspeita, não absurda.

### 3.3 Ripple de baixa frequência: o que é normal

- 120 Hz (rede de 60 Hz retificada): numa fonte com PFC deve ser pequeno na saída, porque duas malhas o atenuam [dedução]. Se aparecer > 30 mVpp no 3,3 V, suspeitar do capacitor principal ou do PFC (D3). Jamerson descreve falhas de ~0,5 ms a 240 Hz em saídas baixas de fontes com PFC, vindas da interação do boost [fato, SR-6, via 14 §2.5]; no Brasil isso seria 120/240 Hz.
- 134 kHz e 67 kHz: ripple de comutação (PWM e PFC). A especificação é 100 mVpp **medidos com 20 MHz, 0,1 µF + 47 µF no ponto** [fato, datasheet].
- Degraus de segundos: carga do scanner (O1, O4).

---

## 4. Carga mínima do 5 V e o 3,3 V: a resposta direta

**Sim, a realimentação principal está no 5 V** (talvez misturada com o 3,3 V; o diagrama desenha a detecção nos dois) [fato: datasheet; mistura: dedução]. O 12 V é só regulação cruzada; o 24 V tem regulador próprio; o 3,3 V é pós-regulado pelo mag-amp a partir do enrolamento do 5 V [fato, datasheet via 01 §4; relato, irmã].

Cadeia [fato do mecanismo, TDK-Lambda e US 6.501.666, via 14 §3.1; dedução para esta fonte]:

1. A malha principal ajusta a largura do pulso para manter o 5 V.
2. Com o 5 V acima de 2 A, o indutor do 5 V fica em condução contínua e o ciclo é "cheio" (≈ (5,3 + Vf)/Vp). O mag-amp tem folga.
3. Com o 5 V abaixo do mínimo, o indutor do 5 V entra em condução descontínua e a malha **encurta o pulso** abaixo do valor contínuo. O 3,3 V, que ainda precisa de ciclo contínuo para sua própria carga, fica com menos pulso que o necessário. O reset vai a zero e **a saída cai**, tanto mais quanto mais carga houver no 3,3 V.
4. Precedente com carga digital [relato, Badcaps, Corsair CX600]: 3,3 V por mag-amp colapsava acima de 200 mA com o trilho principal sem carga; com 22 Ω no principal, segurava vários ampères. Supermicro (FAQ 560): servidor sem boot por faltar 3 A no 5 V [fato, via 14 §3.2].
5. Carga interna da PPQ (relatada na irmã): ~0,1 A no 5 V, cerca de 1/20 do mínimo. O mínimo de 2 A é **exigência externa real** [dedução, 14 §1].

O que falta: **a corrente do 5 V do scanner** (OD-1). Se for > 2 A em todos os estados, a carga mínima sai da lista. Se for < 2 A durante o reset ou o NOT_READY, ela entra forte, também para a partida.

Efeito inverso (§2 D7): muita carga no 3,3 V com o 5 V leve também pode puxar o 5 V para cima, se a detecção misturar os dois. Testar carregando só o 3,3 V.

---

## 5. Modos de falha e o que trocar

**Regra:** medir antes (§6), trocar depois e uma peça por vez. Anotar as tensões nos pinos do TL431, do PNP e do U5 no estado bom e no ruim antes de dessoldar qualquer coisa, senão a evidência se perde [dedução, 14 §5].

| Peça | Falha típica | Sintoma no 3,3 V | Teste | Troca (Brasil) | Rótulo |
|---|---|---|---|---|---|
| **SVR2** (trimpot do 3,3 V) | Cursor oxidado, pista gasta | Saltos ao bater de leve na placa; deriva com temperatura; ajuste "pula" | Bater com cabo plástico olhando o DSO152 (DC, 0,2 V/div, 50 ms/div); medir o divisor com a fonte desligada | Trimpot cermet de **mesmo valor** e mesmo passo (Santa Ifigênia). Ler o código antes | [dedução] |
| **TL431 do 3,3 V** | Fuga, deriva da referência | Baixo e estável (D6) ou reset excessivo (D4) | REF ≈ 2,495 V em regulação. Ler a marcação: TL431 (2,5 V) ≠ TLV431 (1,24 V) | TL431 em TO-92 (TL431A ou B), mesma pinagem | [fato da diferença TL431/TLV431, research/psu/15 B.6] |
| **PNP de reset** (2SA1020 na irmã) | Fuga C-E, ganho caído | Reset alto demais: 3,3 V baixo, atraso longo no L4 | Fora do circuito: diodos B-E/B-C e ausência de fuga C-E | Mesmo tipo, ou PNP de Vceo ≥ 50 V e Ic ≥ 0,5 A. **Conferir a pinagem** (as famílias japonesa e europeia diferem); confirmar o tipo lendo a peça | [relato: AXP curado trocando TL431 + 2SA1015; via 14 §6] |
| **Diodo de reset** (perto do PNP) | Aberto ou lento | Aberto: sem reset, saída sobe até o OVP. Lento: reset indesejado, saída cai com a carga | Diodo no multímetro; trocar por igual | Diodo rápido (tipo 1N4148 ou rápido de potência, conforme o original). **Nunca** um 1N400x lento | [fato do mecanismo: Jamerson SR-6; US 6.147.476; via 14 §2.2] |
| **D24** (retificador duplo do 3,3 V, no dissipador do secundário) | Fuga, queda alta, trocado por outro tipo | Cai com a carga e quente | Queda direta nos dois diodos; comparar com o datasheet do tipo lido | **Mesmo tipo Schottky** (ler a peça). Trocar de tipo mudou um 3,3 V de 3,35 para 3,0 V num caso | [relato, AXP no Badcaps] |
| **Capacitores de saída do 3,3 V** | ESR alta (velhos) ou **ESR baixa demais** (recapeamento com polímero ou ultra-baixa ESR) | Ripple alto; ou toque longo ou oscilação no degrau de carga (O2) | Degrau de carga (§6, R5) | Mesmo valor, tensão e **série de ESR parecida** com a original, 105 °C. Se a troca anterior usou outra família, considerar voltar à série original | [fato: Yang et al. 1991; contraponto: relato Badcaps] |
| **Resistor de carga fixo** (~27 Ω, relato) | Aberto | Com o scanner em reset (3,3 V quase sem carga), o mag-amp perde regulação e a saída **sobe** [fato, ST AN1007, via 14 §2.3] | Medir com a fonte desligada | Mesmo valor e potência (≥ 1 W) | [relato do valor; dedução] |
| **Capacitor principal / PFC (primário)** | Capacidade caída | 120 Hz em todos os trilhos (D3) | Só pelo efeito no secundário (R3 da §6). **Não medir no primário** | Serviço de técnico, com descarga segura | [relato, EEVblog] |
| **U5 LM358** | Entrada degradada, saída presa | Desloca os dois trilhos, se compartilharem a referência; partida irregular | Tensões dos pinos nos estados bom e ruim | LM358P (DIP-8) barato. Trocar só depois de registrar as tensões | [dedução, 14 §5] |
| **L4** (reator) | Raro; ruptura de isolação | Saída puxada para o pulso do 5 V; OVP; capacitor estufado | Inspeção visual | Último da lista | [relato, All About Circuits, via 14 §6] |

[dedução, a partir de oito relatos em 14 §6] Nos casos resolvidos, a causa foi **perda de folga** (2 de 3) ou **semicondutores do reset** (1 de 3). Em nenhum o núcleo envelheceu. Trocar só os capacitores do secundário não curou os casos 1 e 2. Isso combina com "recapeada e ainda com problema".

---

## 6. Roteiro de medição com o DSO152

### 6.1 Limites que mudam o roteiro [fato, FNIRSI DSO-152, via doc 06 §8.1]

1 canal; banda de 200 kHz; 2,5 MS/s; 10 mV/div só em 1x; 10 µs/div a 50 s/div; acoplamento AC/DC (corte do AC não informado); ±40 V em 1x.

[dedução] Consequências:

- **Acoplamento AC com variação lenta:** se o corte do AC for de alguns Hz, uma variação de 0,2–1 Hz aparece **atenuada e deformada**. Para a variação lenta, usar **DC** a 0,1–0,2 V/div em modo rolagem, se o aparelho permitir deslocar o traço verticalmente [não verificado no DSO152]. Se não permitir, usar o **MIN/MAX do multímetro** (60 s) mais o ESP32 em tendência. Para eventos rápidos (degrau, 120 Hz, comutação), usar AC.
- Um canal só: nada de correlação simultânea. Usar o multímetro como "segundo canal" em outro ponto (CC no CN3 enquanto o DSO152 olha a IMDB).
- Ponta em 1x para ripple; 10x só para o nó do L4.

### 6.2 Montagem e segurança

1. **Fonte fora da tomada** para prender ou trocar pontas. Esperar e confirmar 0 V nas saídas. **Não tocar no lado primário.** DSO152 na bateria, sem cabo USB.
2. Terra da ponta pela **mola curta** sobre o GND do **mesmo capacitor** medido (doc 06 §8.2). Linha de base: ponta e mola no mesmo GND com tudo funcionando, < 5 mVpp.
3. Pontos (todos no secundário ou no scanner):
   - **A** = CN3 da fonte, pinos 1–3 (+3,3 V) contra 4–8 (COM). Melhor sobre um capacitor de saída do 3,3 V (lado secundário, perto do conector).
   - **B** = J18, pino de +3,3 V contra um GND do J18 (lado da placa principal).
   - **C** = IMDB, **+3,3V_A1** contra o GND do capacitor ao lado (parafusada).
   - **D** (só no passo 3) = nó entre L4 e D24, ponta em **10x**, 10 V/div, terra no COM. Esperar dezenas de V pico a pico, com excursão negativa. Usar 10x para não arriscar passar dos ±40 V de entrada em 1x.
4. Cargas fictícias, sobre chapa metálica, nunca na bancada de madeira ou encostadas em plástico [fato das potências: 14 §3.3 e §8]:
   - 5 V: **2,5 Ω** (4 × 10 Ω 5 W em paralelo) → ~2,1 A, 11 W.
   - 3,3 V: **3,3 Ω 10 W** (1 A, 3,3 W) e um segundo igual para 2 A.
   - 12 V: **56 Ω 5 W** (0,21 A).
   - Ligação pelo chicote curto com carcaças JST VHR no CN2/CN3, com a fonte desligada.
5. **Degrau de carga repetitivo (opcional, recomendado):** MOSFET de nível lógico (tipo IRLZ44N) do lado baixo de um 3,3 Ω no 3,3 V, comandado pelo **ESP32** a ~10 Hz (5 ms ligado, 95 ms desligado). GND do ESP32 no COM da fonte; ESP32 alimentado por power bank. Dá um disparo estável para o DSO152 em modo Normal. Dissipação média do resistor ~0,17 W. Sem ESP32, um interruptor de 5 A manual em disparo Single.

### 6.3 Matriz de condições

| Cond. | O que está ligado | Objetivo |
|---|---|---|
| **F1** | Fonte sozinha: 2,5 Ω no 5 V + 56 Ω no 12 V + 3,3 Ω no 3,3 V | Referência sã (carga mínima atendida) |
| **F2** | F1 **sem** o 2,5 Ω do 5 V (o 3,3 V continua com 1 A) | Carga mínima violada: testa D2/O4 |
| **F3** | F1 com 2 A no 3,3 V (dois 3,3 Ω) | Folga sob carga maior; testa D7 (olhar o 5 V) |
| **F4** | F2 com 2 A no 3,3 V | Pior caso de regulação cruzada |
| **F5** | Só cargas internas (todos os resistores externos fora). **Nunca com o scanner** | Carga leve do mag-amp: deriva para cima? |
| **S1** | Scanner ligado (NOT_READY / busca de câmera), sem carga extra | Situação real do FireWire |
| **S2** | S1 + 2,5 Ω no 5 V, no CN2 (conferir antes: corrente do 5 V do scanner + 2,1 A < 10 A) | Carga mínima garantida com o scanner |

### 6.4 Capturas por condição (cada linha = uma captura; anotar no registro de testes)

| # | Onde | Acoplamento | V/div | Base | Disparo | Procura |
|---|---|---|---|---|---|---|
| R0 | A, B, C | multímetro CC (MIN/MAX 60 s) | — | — | — | Nível e variação lenta; diferença A−C = queda no caminho |
| R1 | A e C | DC | 0,2 V/div (ou 0,1 V/div deslocado) | 0,5–1 s/div, rolagem | — | Variação lenta: periódica? Degraus? Sincronizada com a busca de câmera? |
| R2 | A e C | AC | 20 mV/div | 10 µs/div | Auto/Normal | Comutação 134/67 kHz (Vpp, período). Teste de aliasing: 10 → 20 → 50 µs/div |
| R3 | A | AC | 20 mV/div | 2 ms/div | Auto | 120 Hz (D3) |
| R4 | A | AC | 50 mV/div | 0,1–1 ms/div | Auto | Oscilação sustentada de centenas de Hz a kHz (O2/O3) sem degrau |
| R5 | A | AC | 50 mV/div | 0,2–1 ms/div | Normal/Single na borda do degrau | **Resposta ao degrau 1 A ↔ 2 A**: queda, tempo de acomodação, número de oscilações |
| R6 | A (5 V no CN2) | AC | 50 mV/div | igual ao R5 | igual | O 5 V reage ao degrau do 3,3 V? (O3, D7) |
| R7 | D | DC, 10x | 10 V/div | 2–5 µs/div | Normal | Forma de onda depois do L4: atraso grande × quase zero; tremulação da borda |
| R8 | A | DC | 1 V/div | 20 ms/div, Single, subida 1,5 V | partida | Sobressinal na partida (OVP a partir de 3,6 V) e monotonicidade |

Ordem sugerida: F1 (R0–R5, R7) → F2 (idem) → F3/F4 (R0, R5, R6) → F5 (R0, R1, R8) → S1 (R0–R5 em A **e** C) → S2 (idem). R7 só em F1 e F2, e só se as anteriores apontarem para dentro da fonte.

### 6.5 Interpretação

| Resultado | Leitura | Próximo passo |
|---|---|---|
| Variação lenta **em C e não em A** (S1) | Caminho (O1) ou terra | Medir queda contato a contato (ida **e** retorno) com o multímetro em mV; limpar e recrimpar; considerar fio de 3,3 V dedicado à IMDB |
| Variação lenta **já em A** em S1, ausente em F1 | Carga do scanner + malha ou folga (O2/O4) | Repetir em S2: se some, é folga (carga mínima) |
| F2 pior que F1 (3,3 V cai ou fica ruidoso sem o 2,5 Ω) | **Carga mínima governa o 3,3 V nesta unidade** | Guardar como causa provável também da partida; ver 14 §8 passo 5 (A-B-A de 30 partidas) |
| R5 com toque de > 3–4 ciclos, ou R4 com oscilação sustentada | Margem de fase baixa no mag-amp (O2) | Ver a série e a ESR dos capacitores trocados; comparar com a original; considerar reverter. R6 com a mesma frequência no 5 V = interação (O3) |
| R3 > 30 mVpp em 120 Hz | Primário/PFC (D3) | Técnico para o capacitor principal (alta tensão) |
| R7: atraso longo com a saída baixa | Reset demais (D4) | REF do TL431; PNP; metade de proteção do U5 |
| R7: atraso ≈ 0 com a saída baixa | Sem folga (D2/D3) ou diodo/núcleo (D5) | Repetir com 2,5 Ω no 5 V; medir D24 quente e frio |
| F5: 3,3 V sobe > 3,45 V sem carga | Pré-carga interna aberta ou mag-amp sem regulação em carga leve | Medir o resistor de carga fixo |
| R8: pico > 3,5 V na partida | Pouca margem até o OVP (3,6 V mín.) | Não subir o SVR2; investigar a partida (candidata 4 do README da psu) |
| Tudo limpo em A, B e C | Fonte e caminho bons em baixa frequência | A alimentação sai da frente do FireWire em LF; HF continua "inconclusivo" (doc 06 §8) |

### 6.6 Critério de aprovação do 3,3 V

| Grandeza | Onde | Limite | Base |
|---|---|---|---|
| CC | C (IMDB), em S1 e S2 | **3,25 a 3,40 V** (manual 3,20–3,40; 50 mV de margem no fundo) | [fato: manual Contex ±0,1 V; chip 3,0–3,6 V; margem: dedução] |
| CC | A (CN3), F1–F4 | 3,20 a 3,40 V (±3 % do datasheet) e diferença entre F1 e F4 ≤ 66 mV (±2 % de regulação de carga) | [fato, datasheet] |
| Queda A → C | S1 | ≤ 50 mV | [dedução] |
| Variação lenta (pico a pico em 60 s) | C, S1 | ≤ 50 mVpp | [dedução: heurística; hoje 130–150 mV reprova] |
| 120 Hz | A e C | ≤ 30 mVpp | [doc 06 §8.3, heurística] |
| Comutação (vista no DSO152) | A e C | ≤ 50 mVpp | [doc 06 §8.3; espec. 100 mVpp a 20 MHz] |
| Degrau 1 ↔ 2 A | A | Excursão ≤ 100 mV; acomodação em ≤ ~1 ms com ≤ 2–3 oscilações visíveis; **nenhuma oscilação sustentada** | [dedução: critério prático de margem de fase] |
| F2 vs. F1 | A | 3,3 V não muda mais que 30 mV ao tirar o 2,5 Ω do 5 V | [dedução; se mudar, a carga mínima importa] |
| Partida | A | Monotônica, pico < 3,50 V | [fato: OVP ≥ 3,6 V; FPGAs pedem rampa monotônica, research/psu/08] |
| Ajuste | SVR2 | Chegar a 3,30 V **longe do fim de curso**; se precisar do fim de curso, há defeito | [dedução, 14 §8 passo 6] |

---

## 7. Alternativa: 3,3 V por um conversor separado

### 7.1 O que um buck separado resolve [dedução, com fatos do design/psu-v2]

- **Some a classe inteira** de problemas desta fonte no 3,3 V: folga, carga mínima do 5 V, regulação cruzada, interação de duas malhas, ESR "certa" para o mag-amp. Um buck síncrono moderno regula desde corrente zero, em PWM forçado, com malha própria e rápida. O CX600 do Badcaps tinha o mesmo contraste: uma fonte com pós-reguladores buck partia a placa "pelada" sem problema [relato, via 14 §3.2].
- O projeto do `design/psu-v2/04-rail-3v3.md` (LT8648S, depois trocado pelo LTC3833 no `12-decisoes.md` item 7) acrescenta o que a PPQ não tem: soft-start de 5–20 ms monotônico, PG, OVP em dois níveis (3,51–3,58 V e crowbar em ~3,60 V) e, principalmente, uma **saída protegida e filtrada para a IMDB** (eFuse TPS259470A + ferrite + cerâmicos) [fato, design/psu-v2/04 §5.10, §6].
- Frequência fixa (400 kHz, sem espalhamento espectral) põe a energia de comutação em harmônicos conhecidos, longe da faixa de kHz [fato do projeto; efeito no PLL: dedução].

### 7.2 O que ele **não** resolve, ou só resolve em parte

1. **O Código 10 já apareceu com a ATX** [relato, registro de testes linha 13]. Mas a ATX deu +3 = 3,16 V na placa principal [medido], fora da faixa. Então aquele A-B **não** testou "FireWire com 3,3 V correto e limpo". Testou "com outra fonte, também baixa". A dúvida sobre o **nível CC** continua aberta; a dúvida sobre **ripple do mag-amp da PPQ** fica fraca (outra fonte, mesmo sintoma) [dedução].
2. **Um módulo buck barato** (do tipo "300 W 20 A" do `docs/pt-BR/solucao-barata-fonte.md`) tem layout ruim e comutação de ~100–300 kHz com picos rápidos [não verificado para o módulo; típico da classe]. Para o PLL do PHY pode ser **pior** que a PPQ. O DSO152 não vê esses picos (doc 06 §8). Um resultado "FireWire continua falhando com o buck" não absolve a alimentação em alta frequência; um resultado "passou a funcionar" incrimina a PPQ com força.
3. O **caminho** (contatos, retorno, terra do chassi) é o mesmo, a não ser que o novo 3,3 V vá por fio próprio até a IMDB.
4. Pelo doc 06 §3–§6, o padrão do FireWire (ROM sempre lida, login sempre falha, em todos os PCs, com as duas IMDBs) é **determinístico**. Ruído aleatório ou queda não o produzem. A única ponte plausível é a **margem em S400** degradada. O teste de velocidade do Linux mede isso de graça e deve vir antes ou junto (doc 06 §7).

### 7.3 O teste que realmente fecha a dúvida (proposta, a confirmar antes)

**Alimentar só a IMDB por um 3,3 V linear e limpo, derivado do 5 V do próprio scanner**, mantendo o resto igual:

- Peça: regulador LDO de 3,3 V de 1 A ou mais, a partir dos 5,3 V que já chegam no J2. Exemplos baratos em São Paulo: módulos com AMS1117-3.3 ou LM1117-3.3 [não verificado: preço e estoque]. Com 5,3 V na entrada há ~2 V de folga, o bastante para o dropout típico de ~1,1–1,3 V dessa família [não verificado no datasheet]. Dissipação = 2 V × I da IMDB.
- Por que linear: rejeita muito bem 120 Hz e a variação lenta; não acrescenta comutação; sobe junto com o 5 V do scanner (sem problema de sequência maior que o atual) [dedução]. Em 134 kHz a rejeição é modesta: pôr uma ferrite + 22 µF cerâmico na saída, como no `design/psu-v2/04` §6.3.
- **Pré-requisitos obrigatórios** (sem eles, não fazer):
  1. Pinagem do **J2** da IMDB confirmada no multímetro (quais pinos são 3,3 V, 5,3 V e GND).
  2. Confirmar que o **J21 não leva 3,3 V** da placa principal para a IMDB (continuidade entre os pinos de alimentação do J21 e o +3,3V_A1, com tudo desligado). Se levar, os planos estão ligados e um LDO ficaria **em paralelo** com a PPQ: não fazer.
  3. Medir a corrente da IMDB no fio de 3,3 V (OD-1). Se passar de ~0,6 A, o AMS1117 em módulo esquenta demais (> 1,2 W); usar um LDO maior com dissipador.
  4. Desligar o fio de 3,3 V da PPQ **no J2** (isolar o pino do chicote com fita). Nunca deixar duas fontes ligadas no mesmo nó.
- Leitura: LDO no ar, +3,3V_A1 aprovado pela §6.6 (DC 3,30 V, variação lenta ≈ 0, 120 Hz ≈ 0) e **o Código 10 persiste** → a hipótese "3,3 V da PPQ causa o FireWire" fica **descartada** para CC e baixa frequência, e muito enfraquecida em alta frequência (o LDO + ferrite é mais limpo que qualquer buck). Se o login **passa a funcionar**, a alimentação da IMDB fica incriminada, e a correção permanente é exatamente a saída filtrada do psu-v2 (ou o próprio LDO, se a corrente permitir).

Alternativas para o mesmo teste: fonte de bancada linear (se houver), ajustada em 3,30 V no J2; ou o buck separado para todo o 3,3 V (solução barata), aceitando a ressalva 7.2 item 2.

### 7.4 Veredito

| Pergunta | Resposta |
|---|---|
| Um buck separado elimina a dúvida sobre o mag-amp? | **Sim.** Folga, carga mínima, regulação cruzada e estabilidade do mag-amp deixam de existir |
| Elimina a dúvida sobre o FireWire? | **Não sozinho.** Elimina a parte "nível CC e baixa frequência da PPQ". A parte de alta frequência depende da qualidade do buck. O teste mais limpo é o LDO só na IMDB (§7.3) mais o Linux (doc 06 §7) |
| Vale a pena para o scanner? | Para a **partida** e a robustez, provavelmente sim, depois de E0–E3 (`design/psu-v2/10` §1.2). Para o FireWire, só se o §7.3 ou o Linux implicarem a alimentação |
| Consertar o mag-amp da PPQ? | Só se a §6 achar um defeito pontual (SVR2, TL431, PNP, diodo, D24, capacitor de ESR errada). Consertar "no escuro" é aposta ruim: a fonte já foi recapeada sem cura [relato, research/psu/11] |

---

## 8. Pendências que este arquivo cria

1. Corrente do 5 V e do 3,3 V do scanner em reset, NOT_READY e escaneando (OD-1). Decide a §4.
2. Ler as marcações: TO-92 ao lado do L4, D24, diodos D21/D22, código do SVR2, série dos capacitores de saída do 3,3 V **e qual série foi usada no recapeamento**.
3. Rastrear os pinos 1 e 7 do U5 (fonte desligada e descarregada).
4. Pinagem do J2 da IMDB e continuidade J21 ↔ +3,3V_A1 (pré-requisito do §7.3).
5. Executar a §6 na ordem F1 → F2 → F3/F4 → F5 → S1 → S2 e registrar no `docs/pt-BR/hp815mfp-registro-de-testes.md`.

---

## Fontes

Documentos do projeto (lidos nesta rodada): `research/psu/01`, `14` (base teórica e relatos; citações marcadas "via 14"), `15` (fotos e peças), `research/firewire-2026-12-08/06-camada-fisica-alimentacao.md`, `design/psu-v2/04-rail-3v3.md`, `10-alternatives-and-critical-review.md`, `12-decisoes.md`, `docs/pt-BR/hp815mfp-registro-de-testes.md` (linhas 11, 25, 279–290), `docs/pt-BR/solucao-barata-fonte.md`, fotos `hardware/photos/psu-crops/feedback-area_U1-U2-optos_U5_SHR1_isolation-slot.jpg` e `output-capacitors-tops-only_unreadable.jpg`.

Web (lidas em 7/dez/2026):

- C.-H. Yang, D. Y. Chen, C. Jamerson e Y. P. Wu, "Stabilizing Magamp Control Loop by Using an Inner-Loop Compensation", IEEE Transactions on Power Electronics, 1991. Páginas 1–3 de 11 lidas: ressonância de 2ª ordem dependente do reator e da condição de linha/carga; ESR do capacitor de saída, indutância do choke e permeabilidade do reator como as principais variações de parâmetro. https://u.dianyuan.com/bbs/u/43/1153660197.pdf
- Würth Elektronik, "How the output capacitor can cause instability of a power supply" (só o trecho do resultado de busca: com compensador fixo, mudar os capacitores de saída altera as margens de estabilidade e pode levar à instabilidade). https://www.we-online.com/files/pdf1/how-the-output-capacitor-can-cause-instability-of-a-power-supply-v6.pdf
- Badcaps, "Power supply build quality pictorial, part 2" (só o trecho do resultado de busca: capacitores de baixa ESR "should be OK for the 3.3V rail here, as mag-amp circuits don't mind them as much"). https://www.badcaps.net/forum/troubleshooting-hardware-devices-and-electronics-theory/troubleshooting-power-supplies-and-power-supply-design/6806-power-supply-build-quality-pictorial-part-2
- Já lidas em `research/psu/14` e reaproveitadas aqui: TI SLUP129 (Mammano), Magnetics SR-4 e SR-6 (Jamerson e Hosseini), ST AN1007, patentes US 6.501.666, 5.521.808, 6.147.476 e 6.504.737, blog da TDK-Lambda sobre carga mínima, FAQ 560 da Supermicro, tópicos do Badcaps (CX600, AXP) e do EEVblog.
