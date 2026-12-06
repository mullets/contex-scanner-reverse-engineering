# 11 · Trava de sobrecorrente e ordem de subida da fonte psu-v2

Tema: os dois itens que faltam no esquema (`design/psu-v2/kicad/README.md`, "O que ainda falta", itens 1 e 2).
Data: noite de 5 para 6/dez/2026. Só proposta. Nada foi alterado no repositório.

## Resumo

1. **Sobrecorrente (3,3 V e 5,3 V):** shunt de 1 mΩ Kelvin + `Amplifier_Current:INA180A3` (0,1 V/A) + dois `Comparator:TLV7031DBV` por trilho. Nível lento de **13,0 A** com τ = 100 ms e nível rápido de **18,0 A** com τ = 1 µs. Os dois entram na rede FAULT que já existe (trava CD4013).
2. **Também é preciso subir o RLIM dos LM3150 de 1,40 kΩ para 1,78 kΩ.** Com 1,40 kΩ, o limite do próprio conversor pode ficar abaixo de 13 A no pior caso. Aí a trava nunca dispararia.
3. **Ordem de subida:** um `Power_Supervisor:TPS3808DBV` (TPS3808G01) cria um EN comum (EN_ALL) 10,8 ms depois de o VBUS passar de ~19,5 V. O 3,3 V só sai depois que o PG do 5,3 V e o PG do 12 V estiverem altos. Isso **garante** 5,3 V e 12 V ≥ 3,3 V em toda a subida. Os três ficam na janela em menos de 20 ms.
4. Achado à parte, importante: **os 8 BAT54 do esquema atual parecem ter a pinagem errada** (símbolo `Device:D_Schottky` com footprint SOT-23). Do jeito que está, eles ficariam abertos na placa.

---

## Achados

### A. O que o esquema atual faz hoje (lido em `design/psu-v2/kicad/gen.py`)

- **FATO:** a rede FAULT recebe as saídas dos comparadores de sobretensão por BAT54 (anodo no comparador, catodo em FAULT). FAULT vai ao SET do CD4013 (U20, pino 6), com 100 kΩ e 1 nF para GND (R80, C61). O Q do CD4013 (LATCH_Q) desliga o LTC4365 (Q41 → SHDN_N), liga as descargas e o LED vermelho.
- **FATO:** os pinos EN dos LM3150 (EN_A, EN_B) só têm 1 nF para GND (C15, C25). Eles ficam habilitados pelo pull-up interno.
- **FATO:** o EN do LMR33630 (EN_12) vem de um divisor 100 k / 10 k a partir do VBUS (R32, R33). O PG_12 tem 100 kΩ para AUX5 (R34).
- **FATO:** os comparadores PG_3V3 (3,10 V) e PG_5V3 (4,92 V) só servem hoje para ligar o 24 V (EN do LM5060 via PG_ALL).
- **FATO:** os capacitores de soft-start são 68 nF nos dois LM3150 (C16, C26). O RLIM é 1,40 kΩ nos dois (R11, R21).
- **DEDUÇÃO:** hoje a ordem de subida depende só de quando cada chip "acorda" enquanto o VBUS sobe. O LM3150 começa com VCC acima de ~5,1 V (VIN ≈ 5,5 V). O LMR33630 só começa com VBUS ≈ 1,231 × 11 = **13,5 V** (divisor R32/R33). Se o VBUS subir devagar, o 3,3 V pode sair vários ms antes do 12 V. Exemplo: VBUS a 2,5 V/ms dá ~3 ms de atraso; nesse tempo o 3,3 V chega a ~1,9 V com o 12 V em 0 V. **Isso viola a regra de 0,2 V.** A velocidade real do VBUS não é conhecida: medir (OD-8).

### B. Dados dos datasheets usados nos cálculos

| Peça | Dado | Valor | Fonte |
|---|---|---|---|
| LM3150 | EN flutuando = ligado; pull-up interno para VIN | — | FATO, datasheet Rev. G, p. 3 (Pin Functions) e p. 13 (§8.4) |
| LM3150 | EN desliga abaixo de 1,02 V; liga em 1,14–1,26 V; histerese 120 mV | — | FATO, p. 5 (Electrical Characteristics) e p. 13 |
| LM3150 | EN recomendado 0–5 V; "outras entradas" máx. absoluto 7 V | — | FATO, p. 4 |
| LM3150 | 1 nF no EN quando acionado por dreno aberto | — | FATO, p. 13 e §9.2.2.3 item 10 (p. ~24) |
| LM3150 | Corrente de SS: 5,9 / 7,7 / 9,5 µA; tSS = 0,6 V × Css / ISS | — | FATO, p. 5 e p. 12 (eq. 11) |
| LM3150 | SS aterrado (EN baixo, UVLO, térmica) ou por chave externa desliga a saída | — | FATO, p. 12 (§8.3.6) |
| LM3150 | Partida em modo diodo: aceita saída pré-polarizada | — | FATO, p. 12 |
| LM3150 | tSS ≥ VOUT × COUT / (IOCL − IOUT) | eq. 12 | FATO, p. 12 |
| LM3150 | Limite no vale: RLIM × ILIM-TH = I_CL × RDS(on); ILIM-TH = 75 / 85 / 95 µA, sobe +0,33 %/°C com a temperatura do chip | eqs. 6–10 | FATO, p. 5 e p. 10–11 (§8.3.4) |
| LM3150 | Curto: se FB < 0,36 V, entra em "hiccup" (descarrega SS e tenta de novo com corrente no limite) | — | FATO, p. 12 (§8.3.5) |
| SI7478DP (MOSFET de baixo) | RDS(on) máx. 7,5 mΩ (VGS 10 V), 8,8 mΩ (4,5 V); típico 6,8 mΩ a VGS 6 V | — | FATO, Vishay doc 72913, p. 1–3 |
| SI7478DP | RDS(on) normalizado 1,40 a 100 °C | — | FATO, p. 3 (gráfico) |
| LMR33630 | EN liga em 1,20 / 1,231 / 1,26 V; histerese 100 mV; EN não pode flutuar; EN máx. VIN + 0,3 V | — | FATO, Rev. F, p. 6, p. 7 e p. 12–13 (§8.3.2) |
| LMR33630 | Soft-start interno 2,9 / 4 / 6 ms | — | FATO, p. 7–8 (tSS) |
| LMR33630 | PG sobe a 92–97 % do FB; filtro 60–170 µs; PG em dreno aberto; PG baixo com EN baixo; ~4 ms entre EN e PG na partida | — | FATO, p. 7–8 e p. 12 (§8.3.1) |
| LMR33630 | Hiccup em curto: FB < 0,4 V, pausa de 94 ms | — | FATO, p. 9 e p. 14 (§8.3.3) |
| INA180 | Ganho A3 = 100 V/V; erro de ganho ±1 %; offset ±150 µV (VCM 0 V) e ±500 µV (VCM 12 V); banda 150 kHz (A3); slew 2 V/µs | — | FATO, Rev. H, p. 1 e p. 8 |
| INA180 | VCM −0,2 a 26 V; VS 2,7 a 5,5 V; saída até VS − 0,03 V | — | FATO, p. 7–8 |
| INA180 | Pinagem A (SOT-23-5): 1 OUT, 2 GND, 3 IN+, 4 IN−, 5 VS. A pinagem B é diferente | — | FATO, p. 4; o símbolo `INA180A3` do KiCad segue a pinagem A |
| INA180 | Filtrar de preferência na saída; resistor série na entrada ≤ 10 Ω | — | FATO, p. 21–22 (§9.1.3) |
| TLV7031 | Offset ±8 mV máx.; histerese interna 2–17 mV; entrada trilho a trilho; atraso 3 µs | — | FATO, Rev. J, p. 8 |
| TPS3808G01 | Limiar 0,405 V ±2 %; histerese 1,5–3 %; RESET em dreno aberto (VOL ≤ 0,4 V a 1 mA); MR com 90 kΩ interno para VDD; RESET baixo já com VDD ≥ 0,8 V | — | FATO, Rev. N, p. 3, p. 4 e p. 6 |
| TPS3808 | CT (nF) = [tD (s) − 0,5 ms] × 175; SENSE→RESET 20 µs; MR→RESET 150 ns; tolerância de tD ~±40 % (ex.: 180 nF dá 0,62–1,44 s) | eq. 1 | FATO, p. 7 e p. 11 (§7.3.2) |
| LTC4365 | Atraso de 36 ms para religar | — | FATO, datasheet ADI, p. 1 |
| BAT54 | VF ≤ 240 mV a 0,1 mA | — | FATO, Diodes ds11005, p. 2; VF ≤ 320 mV a 1 mA citado no doc 06 do repositório |

### C. Símbolos conferidos nas bibliotecas do KiCad 7 (`/usr/share/kicad/symbols`)

**FATO** (conferido no arquivo da biblioteca):
- `Amplifier_Current:INA180A3` (SOT-23-5): 1 saída, 2 GND, 3 +, 4 −, 5 V+. Existe também `INA180B3`, com outra pinagem. Não trocar uma pela outra.
- `Comparator:TLV7031DBV` (já usado no projeto).
- `Power_Supervisor:TPS3808DBV` (já usado, U21): 1 RESET̅, 2 GND, 3 MR̅, 4 CT, 5 SENSE, 6 VDD.
- `Device:R_Shunt` (4 terminais): 1 e 4 passam a corrente, 2 e 3 são os terminais de medição. O footprint `Resistor_SMD:R_Shunt_Vishay_WSK2512_6332Metric_T2.21mm` é o da faixa de 1 a 4,9 mΩ (a versão T1.19mm é para 5–200 mΩ). Pads 1/4 grandes, 2/3 pequenos.
- `Transistor_FET:AO3400A` (já usado).
- `Diode:BAT54W` (SOT-323): 1 anodo, 2 NC, 3 catodo.
- `Diode:SS34` (D_SMA): 1 catodo, 2 anodo.
- **Não há** no KiCad 7: INA186, ADM1186, TPS25982, LM3880 tem (`Power_Supervisor:LM3880`), mas o doc 06 já o rejeitou.

### D. Achado à parte: pinagem dos BAT54 do esquema atual

- **FATO:** o `gen.py` desenha os BAT54 (D10–D16, D20) com `Device:D_Schottky` (pino 1 = catodo, pino 2 = anodo) e footprint `Package_TO_SOT_SMD:SOT-23`. Isso põe o catodo no pad 1 e o anodo no pad 2.
- **FATO:** o símbolo oficial `Diode:BAT54W` do KiCad usa 1 = anodo, 3 = catodo, 2 = sem ligação.
- **DEDUÇÃO (forte):** o BAT54 simples em SOT-23 segue a mesma ordem (1 anodo, 3 catodo). Então, na placa, o pad 2 cairia no pino sem ligação e o diodo ficaria aberto. Todas as falhas que entram em FAULT por diodo e o PG_ALL deixariam de funcionar.
- **NÃO VERIFICADO:** o desenho de polaridade do BAT54 SOT-23 está numa imagem na p. 1 do ds11005, que não consegui ler como texto. Conferir olhando o PDF.
- **Correção simples:** trocar por `Diode:BAT54W` (SOT-323) com `{'1': anodo, '3': catodo}`. Ou manter SOT-23 com um símbolo de 3 pinos. A proposta abaixo já usa `BAT54W`.

---

## Proposta (a): trava na primeira sobrecorrente (3,3 V e 5,3 V)

### Ideia

- Um shunt de 1 mΩ entre a saída do conversor e o conector.
- Um INA180A3 lê o shunt: **0,1 V por ampère**.
- Dois níveis por trilho, para cumprir R-I-01 (13 A por 100 ms sem desarmar) e R-PROT-04 (limite 120–140 % e curto desliga tudo):
  - **Lento:** 13,0 A com filtro RC de 100 ms. Pega sobrecarga contínua.
  - **Rápido:** 18,0 A com filtro de 1 µs. Pega curto no chicote ou na placa do scanner (os capacitores de saída descarregam no curto pelo shunt).
- A saída de cada comparador entra em FAULT por um BAT54, igual às sobretensões. A trava CD4013 que já existe faz o resto.

### Ligações (por trilho; trilho 3,3 V = sufixo A, 5,3 V = sufixo B)

| Ref. sugerida | Símbolo KiCad | Valor | Ligações |
|---|---|---|---|
| R140 (A), R141 (B) | `Device:R_Shunt` + footprint `R_Shunt_Vishay_WSK2512_6332Metric_T2.21mm` | 1 mΩ 1 % Kelvin, ≥ 1 W | 1 = V3V3_C, 4 = V3V3; 2 = ISP_A, 3 = ISN_A |
| U30 (A), U31 (B) | `Amplifier_Current:INA180A3` | INA180A3IDBVR | 1 = IMON_A, 2 = GND, 3 = ISP_A, 4 = ISN_A, 5 = AUX5 (+ 100 nF) |
| R142 / C132 | `Device:R` / `Device:C` | 100 kΩ / 1 µF X7R | IMON_A → OCS_A (filtro lento, τ = 100 ms) |
| R143 / C133 | `Device:R` / `Device:C` | 1,0 kΩ / 1 nF C0G | IMON_A → OCF_A (filtro rápido, τ = 1 µs) |
| U32 (A lento), U33 (A rápido) | `Comparator:TLV7031DBV` | — | + = OCS_A ou OCF_A; − = OCS_REF ou OCF_REF; saída → BAT54 → FAULT; V+ = AUX5 (+ 100 nF) |
| R146, R147, C136, C137, U34, U35 | idem para o 5,3 V (sufixo B) | — | — |
| R130, R131, R132 | `Device:R` 0,1 % | 19,1 k / 38,3 k / 100 k | Escada única para os dois trilhos: VREF → R130 → **OCF_REF** → R131 → **OCS_REF** → R132 → GND; 100 nF em cada tomada |
| D50–D53 | `Diode:BAT54W` | BAT54W | anodo na saída de U32–U35, catodo em FAULT |

Mudança nos blocos B e C: a saída do conversor (indutor, capacitores de polímero, R14/R24 do FB) vira **V3V3_C / V5V3_C**. Tudo o que vai para fora (conectores, comparadores de OV e PG, crowbar, descarga, LEDs, monitoração) fica em **V3V3 / V5V3**, depois do shunt.

### Valores calculados (DEDUÇÃO, com as fontes da tabela B)

- **Escada de referência:** I = 2,048 / 157,4 k = 13,0 µA (pouca carga para o LM4040, que recebe ~0,63 mA por R50).
  - OCS_REF = 13,0 µA × 100 k = **1,301 V → 13,01 A**.
  - OCF_REF = 13,0 µA × 138,3 k = **1,799 V → 17,99 A**.
- **Erro do nível lento (soma linear, pior caso):** offset do INA ±0,5 A (usando ±500 µV; a 3,3–5,3 V deve ficar entre ±0,15 e ±0,5 A) + ganho ±0,13 A + shunt ±0,13 A + comparador ±0,08 A + referência e escada ~±0,03 A ≈ **±0,9 A → 12,1 a 13,9 A**. Fica dentro dos 120–140 % (12–14 A) do R-PROT-04.
- **Pico de 13 A por 100 ms (R-I-01):** partindo de 10 A, o filtro chega ao limiar mais baixo (12,3 A) só depois de τ × ln(3/0,7) = **146 ms**. Não desarma.
- **Sobrecarga contínua:** de 10 A para 15 A desarma em ~51 ms; de 0 A para 15 A em ~201 ms. Atende "sustentada > 200 ms desliga".
- **Curto:** caminho rápido ≈ INA (~2–3 µs) + RC 1 µs + TLV7031 3 µs + CD4013 → **~10 µs** até LATCH_Q. Com a proposta (b), LATCH_Q também derruba os EN dos conversores (via MR̅ do TPS3808, 150 ns), então os LM3150 param de chavear na hora, sem esperar o VBUS cair.
- **Perda e queda no shunt:** 0,1 W e 10 mV a 10 A; 0,17 W a 13 A. A queda de 10 mV fica fora da malha se R14/R24 continuarem do lado V3V3_C/V5V3_C (5,265 → 5,255 V no 5,3 V, dentro de 5,2–5,3 V). Para eliminar a queda, ligar R14/R24 depois do shunt (testar a estabilidade na bancada) ou usar o sensor remoto J7 no 5,3 V.
- **Partida:** a corrente de carga dos capacitores (5,14 mF = 4,7 mF externos do R-RAMP-05 + 2 × 220 µF) com tSS de 5,3–7,8 ms é de 2–4 A, longe dos 13 A.

### Coordenação com o limite do LM3150 (precisa mudar o RLIM)

Para a trava funcionar, o conversor precisa conseguir passar de 13,9 A antes de limitar. Se ele limitar antes, a tensão cai, o LM3150 entra em hiccup e nada trava.

| RLIM | Caso | Tensão no RLIM | Vale | Média (vale + ripple/2 ≈ 1,6 A) |
|---|---|---|---|---|
| 1,40 kΩ (atual) | típico, frio | 119 mV ÷ 6,8 mΩ | 17,5 A | ~19 A |
| 1,40 kΩ (atual) | pior: chip e MOSFET a ~100 °C, ILIM-TH mínimo, RDS(on) máximo | 122 mV ÷ 12,3 mΩ | 9,9 A | **~11,5 A (abaixo de 13 A)** |
| **1,78 kΩ (proposto)** | pior, quente | 156 mV ÷ 12,3 mΩ | 12,6 A | **~14,2 A** |
| 1,78 kΩ | pior, frio | 134 mV ÷ 8,8 mΩ | 15,2 A | ~16,8 A |
| 1,78 kΩ | típico, frio | 151 mV ÷ 6,8 mΩ | 22,3 A | ~24 A |

- **DEDUÇÃO:** trocar **R11 e R21 de 1,40 kΩ para 1,78 kΩ 1 %**. O limite do conversor vira só uma reserva. Quem desliga é a trava.
- **NÃO VERIFICADO:** corrente de saturação dos indutores XAL1010-362 e XAL1010-472. Ela precisa passar de ~26 A (típico frio + ripple) ou, no mínimo, aguentar os ~10 µs até a trava agir. Conferir no datasheet da Coilcraft.
- A eq. 12 do LM3150 continua valendo: 3,317 V × 5,14 mF / (14,2 − 10) A = 4,1 ms < tSS mínimo de 5,7 ms (com Css = 100 nF, ver parte b). ✓

### Limites desta solução

- Curto **antes** do shunt (ex.: capacitor de saída em curto) não é visto pela trava. Sobra o limite do LM3150 com hiccup, o fusível de 10 A e a trava de OV. **DEDUÇÃO.**
- O 12 V não ganha trava de corrente aqui (fora do pedido). Ele tem o próprio limite e hiccup do LMR33630 (94 ms). Com a parte (b), um curto no 12 V derruba o PG_12 e desliga o 3,3 V. Uma terceira trava igual (shunt 10 mΩ + INA180A3 = 1 V/A) é possível depois.
- Ligar um cabo com a fonte energizada (R-HP-01) vai disparar o nível rápido pela corrente de carga dos capacitores. **DEDUÇÃO.** Isso combina com "a prática de reconectar energizado deve acabar".

---

## Proposta (b): ordem de subida (5,3 V e 12 V nunca abaixo de 3,3 V − 0,2 V)

### Opções avaliadas

| Opção | Garante a regra? | Peças no KiCad 7? | Veredito |
|---|---|---|---|
| Deixar como está (cada chip liga quando o VBUS deixa) | Não. O 12 V só começa com VBUS ≈ 13,5 V; o 3,3 V começa bem antes | — | Rejeitada (ver Achado A) |
| Tracking pelo pino SS do LM3150 (levar o SS do 3,3 V a uma fração do 5,3 V) | Só em parte. O datasheet **não descreve** acionar o SS por fonte externa, só aterrar com chave (p. 12). A fonte interna de 7,7 µA cria um degrau no divisor. E o 12 V (LMR33630) não tem pino SS | Sim | Rejeitada: uso fora do datasheet |
| EN comum + soft-starts escolhidos (3,3 V mais lento) | Quase. Depende do atraso entre o EN e o início da rampa de cada chip, que não está no datasheet. Margem de só ~0,3 ms | Sim | Fica como opção de BOM ("juntos") |
| **EN comum + cascata: 3,3 V só depois de PG_5V3 e PG_12** | **Sim**, por construção | Sim | **Recomendada** |
| Sequenciador ADM1186 (doc 06) | Sim | **Não** há símbolo no KiCad 7 | Fora da regra de usar só símbolos oficiais |

### Circuito recomendado

**1. EN comum (EN_ALL) com supervisor de VBUS**

| Ref. sugerida | Símbolo KiCad | Valor | Ligações |
|---|---|---|---|
| U36 | `Power_Supervisor:TPS3808DBV` | TPS3808G01DBVR | 1 RESET̅ = EN_ALL; 2 GND; 3 MR̅ = MR_SEQ; 4 CT; 5 SENSE = VBUS_SNS; 6 VDD = AUX5 (+ 100 nF) |
| R133 / R134 | `Device:R` 1 % | 464 kΩ / 10,0 kΩ | VBUS → VBUS_SNS → GND |
| C138 | `Device:C` | 1,8 nF C0G | CT → GND |
| R135 | `Device:R` | 100 kΩ | EN_ALL → AUX5 |
| Q50 | `Transistor_FET:AO3400A` | — | G = LATCH_Q, D = MR_SEQ, S = GND (a trava derruba o EN_ALL em 150 ns) |
| D54 | `Diode:BAT54W` | — | anodo EN_B (LM3150 do 5,3 V), catodo EN_ALL |
| D55 | `Diode:BAT54W` | — | anodo EN_12, catodo EN_ALL (R32/R33 continuam) |
| D56 | `Diode:BAT54W` | — | anodo EN_A (LM3150 do 3,3 V), catodo EN_ALL |

Valores (DEDUÇÃO, fontes na tabela B):
- **VBUS:** desliga abaixo de 0,405 × (1 + 464/10) = **19,2 V** (18,6–19,8 V com ±2 % e resistores de 1 %). Liga acima de **19,5–19,8 V** (histerese de 1,5–3 %). Fica abaixo dos ~23,5–24 V normais e abaixo do UV do LTC4365 (20,1 V). Numa queda de rede, o LTC4365 abre primeiro e o EN_ALL cai 20 µs depois de o VBUS passar por 19,2 V.
- **Atraso:** tD = 1,8/175 + 0,5 ms = **10,8 ms** (cerca de 6,5 a 15 ms com a tolerância do TPS3808). Só serve para o VBUS assentar.
- **Nível baixo nos EN:** VOL ≤ 0,4 V + VF do BAT54 ≤ 0,32 V = **≤ 0,72 V**. Fica abaixo de 1,02 V (desliga o LM3150) e de 1,10 V (desliga o LMR33630). ✓
- **Corrente no RESET̅:** R32 (≈ 0,23 mA) + R135 (0,05 mA) + pull-ups internos dos LM3150 (pequenos; valor não publicado) < 1 mA. ✓
- **Na energização:** o AUX5 sobe antes do VBUS. O TPS3808 segura o RESET̅ baixo desde VDD = 0,8 V. Os conversores não partem antes da hora. ✓
- **Não pôr pull-up externo direto nos EN do LM3150.** O pino tem pull-up interno para VIN e o máximo recomendado é 5 V. Com o diodo, o EN fica preso em no máximo ~AUX5 + VF ≈ 5,3 V (abaixo do máximo absoluto de 7 V). **DEDUÇÃO; o valor do pull-up interno não está no datasheet.**

**2. Cascata para o 3,3 V**

| Ref. sugerida | Símbolo KiCad | Valor | Ligações |
|---|---|---|---|
| D57 + R136 | `Diode:BAT54W` + `Device:R` | BAT54W + 0 Ω | EN_A → R136 → anodo D57; catodo D57 = PG_5V3 |
| D58 + R137 | `Diode:BAT54W` + `Device:R` | BAT54W + 0 Ω | EN_A → R137 → anodo D58; catodo D58 = PG_12 |
| C16 (troca) | `Device:C` | **100 nF** (era 68 nF) | SS do 3,3 V |

- **Como garante a regra:** o 3,3 V só começa a chavear com V5V3 > 4,92 V (comparador U12) e V12 > 92–97 % de 12,5 V (≥ 11,5 V). Depois disso o 3,3 V chega no máximo a 3,317 V + 3 % = 3,42 V. Sempre abaixo dos outros. ✓
- **R136/R137 são a opção de BOM do R-SEQ-02.** Tirando os dois 0 Ω, os três partem juntos pelo EN_ALL. Nesse modo, o 3,3 V (100 nF, 0,43–0,58 V/ms) sobe mais devagar que o 5,3 V (68 nF, ≥ 0,69 V/ms) e que o 12 V (≥ 2,1 V/ms). Mas a regra só vale se o atraso entre os EN e as rampas for < ~0,3 ms. Esse atraso não está nos datasheets: **NÃO VERIFICADO**.

**3. Tempos (DEDUÇÃO; t = 0 quando o EN_ALL sobe)**

| Trilho | Rampa (10–90 %) | Entra na janela | Fonte do número |
|---|---|---|---|
| 12 V (LMR33630) | 2,3–4,8 ms | 2,8–6 ms (PG em ~4–6 ms) | tSS 2,9–6 ms |
| 5,3 V (LM3150, 68 nF) | 3,1–6,1 ms | 3,9–7,6 ms (PG_5V3 em 3,6–7,1 ms) | 0,6 × 68 nF / (5,9–9,5 µA), ±10 % no capacitor |
| 3,3 V (LM3150, 100 nF) | 4,5–9,0 ms | **9,5–17,9 ms** | EN_A em ≤ 7,1 ms + 0,965 × (5,7–11,2 ms) |

- Diferença máxima entre o primeiro e o último trilho na janela: ~17,9 − 2,8 = **15 ms < 20 ms** (R-SEQ-01). ✓ Sem contar os atrasos internos entre EN e rampa, que não são publicados.
- Rampas entre 2 e 20 ms (R-RAMP-01). ✓
- O 24 V continua esperando PG_ALL (3,3 V e 5,3 V bons). Agora ele também espera o 12 V, porque o 3,3 V só sobe depois do PG_12.
- **Atenção no 5,3 V:** pela eq. 12 do LM3150, com 5,14 mF e 10 A de carga já na rampa, o tSS mínimo seria 6,4 ms; com 68 nF o mínimo é 3,9 ms. Na prática a placa não deve puxar 10 A durante a rampa, mas é preciso conferir com OD-1 e OD-8. Se precisar, C26 vai para 82 nF; a diferença entre trilhos sobe para ~18 ms.

**4. Desligamento (R-SEQ-03: o 3,3 V não pode passar do 5,3 V por mais de 0,3 V no decaimento)**

| Ref. sugerida | Símbolo KiCad | Valor | Ligações |
|---|---|---|---|
| Q51 + R138 | `Transistor_FET:AO3400A` + `Device:R` | 10 kΩ | G = EN_ALL, D = STOP, S = GND; R138 de STOP para AUX5 (STOP alto quando EN_ALL baixo) |
| D59, D60 + R139 | `Diode:BAT54W` + `Device:R` | 100 kΩ | DIS_G = OU(LATCH_Q, STOP) por diodos; R139 de DIS_G para GND |
| Q42–Q45 (já existem) | — | — | portas passam de LATCH_Q para DIS_G |
| D61 | `Diode:SS34` | SS34 | anodo V3V3, catodo V5V3 (montado) |
| D62 | `Diode:SS34` | SS34 | anodo V3V3, catodo V12 (não montado; footprint reservado) |

- **DEDUÇÃO:** hoje as descargas só ligam com falha travada. Num desligamento normal, o decaimento depende só da placa do scanner. Com DIS_G, toda vez que o EN_ALL cai (queda de rede, RESTART, falha), os conversores param juntos e as descargas ligam juntas.
- Com 4,7 Ω no 3,3 V e no 5,3 V e capacitâncias iguais, o 5,3 V fica sempre acima. O SS34 cobre o caso em que a placa do scanner tem mais capacitância no 3,3 V. Exemplo: τ 4 ms no 3,3 V e 2 ms no 5,3 V daria até ~0,5 V de inversão sem o diodo.
- O 12 V decai mais devagar (33 Ω com 1 mF externo: τ ≈ 35 ms) e parte de mais alto. Por isso D62 fica reservado.
- **NÃO VERIFICADO:** VF do SS34 com corrente baixa (o doc 06 assume "algumas centenas de mV"). O limiar do AO3400A (Q51) contra o VOL de 0,4 V do TPS3808 também precisa ser conferido no datasheet do AO3400A.

### Trecho para o `gen.py` (proposta; não aplicado)

```python
def BAT(ref, k, a, blk):  # BAT54W SOT-323: 1 = anodo, 3 = catodo (simbolo oficial)
    P(ref, 'Diode', 'BAT54W', 'BAT54W', '', {'1': a, '2': None, '3': k}, blk)

b = 'J  Sobrecorrente com trava: shunt 1 mR + INA180A3 (0,1 V/A); lento 13,0 A (tau 100 ms), rapido 18,0 A (tau 1 us)'
R('R130', 'VREF', 'OCF_REF', '19.1k 0.1%', b); R('R131', 'OCF_REF', 'OCS_REF', '38.3k 0.1%', b)
R('R132', 'OCS_REF', 'GND', '100k 0.1%', b)
C('C130', 'OCF_REF', 'GND', '100nF', b); C('C131', 'OCS_REF', 'GND', '100nF', b)
for i, (rail, s) in enumerate([('V3V3', 'A'), ('V5V3', 'B')]):
    P(f'R{140+i}', 'Device', 'R_Shunt', '1mR 1% Kelvin 2512',
      'Resistor_SMD:R_Shunt_Vishay_WSK2512_6332Metric_T2.21mm',
      {'1': f'{rail}_C', '2': f'ISP_{s}', '3': f'ISN_{s}', '4': rail}, b)
    P(f'U{30+i}', 'Amplifier_Current', 'INA180A3', 'INA180A3IDBVR', '',
      {'1': f'IMON_{s}', '2': 'GND', '3': f'ISP_{s}', '4': f'ISN_{s}', '5': 'AUX5'}, b)
    R(f'R{142+4*i}', f'IMON_{s}', f'OCS_{s}', '100k', b); C(f'C{132+4*i}', f'OCS_{s}', 'GND', '1uF', b, 'C0805')
    R(f'R{143+4*i}', f'IMON_{s}', f'OCF_{s}', '1k', b);   C(f'C{133+4*i}', f'OCF_{s}', 'GND', '1nF C0G', b)
    for j, (inp, ref) in enumerate([(f'OCS_{s}', 'OCS_REF'), (f'OCF_{s}', 'OCF_REF')]):
        u = f'U{32+2*i+j}'
        P(u, 'Comparator', 'TLV7031DBV', 'TLV7031DBV', '',
          {'1': f'OC_{u}', '2': 'GND', '3': inp, '4': ref, '5': 'AUX5'}, b)
        BAT(f'D{50+2*i+j}', 'FAULT', f'OC_{u}', b)
    C(f'C{150+i}', 'AUX5', 'GND', '100nF', b)   # mais um 100 nF por comparador/INA no layout
# Nos blocos B e C: lm3150(..., out='V3V3_C' / 'V5V3_C', ...), RLIM '1.78k 1%', C16 '100nF'
```

(Os blocos U36/Q50/Q51 e D54–D62 seguem as tabelas acima. Os números de referência são sugestões e foram escolhidos para não colidir com os atuais.)

---

## O que isso muda para a CAMP

1. **Antes de qualquer layout, corrigir os BAT54** (Achado D). Trocar `Device:D_Schottky` + SOT-23 por `Diode:BAT54W`. Sem isso, a trava de sobretensão e o PG_ALL não funcionariam.
2. **Acrescentar o bloco "J" (sobrecorrente):** 2 shunts, 2 INA180A3, 4 TLV7031, 1 escada de referência, 4 BAT54W, filtros. Trocar R11 e R21 para 1,78 kΩ.
3. **Acrescentar a sequência:** 1 TPS3808G01, 2 AO3400A, 9 BAT54W, 2 SS34 (1 montado), C16 para 100 nF, portas das descargas para DIS_G.
4. **Na bancada (OD-8), medir:** a rampa do VBUS no LTC4365; o atraso entre EN e o início da rampa de cada conversor; as quatro rampas com a placa do scanner ligada; o decaimento no desligamento. Testar o modo "juntos" (sem R136/R137) só se as medições mostrarem atrasos internos < 0,3 ms.
5. **Testar a trava com carga eletrônica:** degrau de 10 → 13 A por 100 ms (não pode desarmar); 15 A contínuo (tem de desarmar em ~50–200 ms); curto pelo conector (tem de desarmar em µs). Conferir que o RESTART só religa depois de ~1,9 s.
6. **Conferir no datasheet da Coilcraft** a saturação dos indutores com o novo RLIM.
7. Lojas no Brasil para INA180A3, TPS3808G01 e shunt Kelvin de 1 mΩ: não pesquisado nesta tarefa. Todos são peças comuns da TI e da Vishay; a PCBWay monta.

## Fontes

- Esquema e requisitos do repositório: `design/psu-v2/kicad/gen.py`, `design/psu-v2/kicad/README.md`, `design/psu-v2/01-requirements.md` (R-I-01, R-PROT-04, R-SEQ-01/02/03, R-RAMP-01/05/06), `design/psu-v2/06-sequencing-reset-protection.md` (§3, §6.4, VF do BAT54), `design/psu-v2/12-decisoes.md` (linhas 6 e 11).
- Bibliotecas do KiCad 7 instaladas: `/usr/share/kicad/symbols/{Amplifier_Current,Comparator,Power_Supervisor,Device,Diode,Transistor_FET}.kicad_sym` e `/usr/share/kicad/footprints/Resistor_SMD.pretty/R_Shunt_Vishay_WSK2512_6332Metric_T2.21mm.kicad_mod`.
- TI LM3150, Rev. G: https://www.ti.com/lit/ds/symlink/lm3150.pdf (p. 3, 4, 5, 10–13).
- TI LMR33630, Rev. F: https://www.ti.com/lit/ds/symlink/lmr33630.pdf (p. 6–9, 12–14).
- TI INA180, Rev. H: https://www.ti.com/lit/ds/symlink/ina180.pdf (p. 1, 4, 7, 8, 21–22).
- TI TLV7031, Rev. J: https://www.ti.com/lit/ds/symlink/tlv7031.pdf (p. 8).
- TI TPS3808, Rev. N: https://www.ti.com/lit/ds/symlink/tps3808.pdf (p. 3, 4, 6, 7, 11).
- ADI LTC4365: https://www.analog.com/media/en/technical-documentation/data-sheets/ltc4365.pdf (p. 1).
- Vishay SI7478DP: https://www.vishay.com/docs/72913/si7478dp.pdf (p. 1–3).
- Diodes BAT54: https://www.diodes.com/assets/Datasheets/ds11005.pdf (p. 1–2).
- Observação: as páginas dos PDFs da TI foram localizadas pelo sumário de cada datasheet e pelos números de seção. Conferir no PDF antes de citar em documento final.
