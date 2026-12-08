# 04 — De onde vem o VCC do FAN4803 depois da partida: enrolamento auxiliar, bomba de carga, reservatório e o J18

Data: 2026-12-08 (pesquisa feita em 07/12). Escopo: só o ramo que alimenta o pino 7 (VCC) do FAN4803CP2 da Mean Well PPQ-1003D (placa PPQ-1003-R4, carimbo 0309) do HP Designjet 815mfp. Nada aqui foi medido na nossa unidade.

Rótulos: **[fato]** = lido numa fonte (datasheet, página aberta, foto nossa); **[relato]** = história de fórum lida na página, não confirmada; **[dedução]** = conta ou raciocínio meu; **[não verificado]** = visto só em trecho de busca.

> **ALTA TENSÃO.** Tudo o que está neste arquivo fica no **primário**: o pino 7 do FAN4803, os capacitores de 1 µF, 4,7 µF e 470 µF, o 2SC4242 e o indutor do PFC. O primário não tem referência de terra. Com a fonte ligada, o terra do FAN4803 (pino 2) fica no potencial da rede retificada; com o PFC chaveando, o barramento passa de 380 V, e o capacitor principal (100 µF) guarda cerca de 8 J, o bastante para matar. Ele continua carregado depois de desligar da tomada (ver `15-primario-seguranca-potencia.md`). **Nunca** ligue a garra do DSO152, um PC, a fonte ATX ou um ESP32 alimentado por USB do PC a qualquer ponto do primário. A seção 9 diz o que é seguro.

---

## Resumo (pt-BR)

1. **[relato + fato]** Depois da partida, o VCC vem de um **enrolamento auxiliar no indutor do PFC (L2)**, não do transformador principal. Quem disse isso foi quem desenhou a placa no fórum romeno ("L2, care din secundar alimenteaza c.i. FAN4803"). O datasheet do FAN4803 descreve esse mesmo arranjo como o típico. Antes disso, um regulador linear (15 kΩ + 2SC4242 + zener de 13,6 V) carrega o VCC até o limiar de 12 V.
2. **[fato]** No projeto de referência da Fairchild (Fig. 12), esse enrolamento tem 4 espiras e alimenta o VCC por uma **bomba de carga**: dois capacitores de 1 µF (C9, C21), dois 1N4148 (CR8, CR15) e 10 Ω em série (R31). **[dedução]** Os "dois 1 µF/50 V" que danb1974 mandou trocar quase certamente são essa dupla. Na nossa placa existem eletrolíticos pequenos chamados **C9** e **C21**, e o C21 fica junto ao indutor do PFC. Isso precisa ser confirmado seguindo as trilhas.
3. **[fato]** Um eletrolítico de 1 µF/50 V **novo** já tem impedância de 4 a 11 Ω a 100 kHz (Rubycon YXF: 4,0 Ω; Nichicon UPM: 11 Ω). A −10 °C ela dobra ou mais. **[dedução]** Com 1 µF, isso dá uma constante de tempo de 4 a 11 µs, contra um período do PFC de 15 µs (67 kHz). Se a ESR subir 10 vezes com a idade (o número de danb1974), a bomba quase não transfere carga. É por isso que esses dois são "os mais suspeitos", e a capacitância medida não revela nada.
4. **[fato]** No instante em que o CI liga (VCC = 12 V), o PFC começa com **ciclo zero** (soft-start pelo VEAO). Nesses primeiros milissegundos o enrolamento auxiliar não entrega nada. **[dedução]** Quem segura o VCC nessa janela de algumas dezenas de ms é o reservatório (470 µF/25 V no relato), com a ajuda do 2SC4242.
5. **[dedução]** A carga pesa nos dois sentidos. Com carga leve, o PFC trabalha pouco (ciclo curto, modo descontínuo, pulos), e a bomba entrega menos. Com carga pesada na subida, as saídas demoram mais a chegar ao ponto. Em **127 V** o 15 kΩ fornece cerca de **metade** da corrente que fornece em 230 V, então a fonte depende mais do enrolamento auxiliar no Brasil do que na Romênia.
6. **[dedução] Ponto central:** em 07/12, numa partida que falhou, a placa principal tinha **+5 V = 4,95 V** presente. Se o ramo do VCC estivesse em hiccup contínuo, as saídas cairiam a zero de tempos em tempos. Então esse ramo só explicaria o defeito se fizesse a fonte **gaguejar no primeiro segundo** (sobe, cai, sobe de novo). Uma subida assim pode deixar a placa travada, e replugar o J18 dá depois uma borda limpa. **Teste seguro que decide isso:** DSO152 no +5 V, do lado do secundário, olhando a rampa numa partida ruim. Rampa limpa e monotônica afasta o ramo do VCC como causa deste sintoma.
7. **[dedução]** Uma conta descarta um caminho: se o VCC nunca chegasse a 12 V, replugar o J18 não ajudaria, porque nada no carregamento do VCC depende da carga de saída. Se o J18 ajuda, o CI chegou a ligar. O defeito, se estiver neste ramo, é de **sustentação logo após a partida**, não de "não alcançar o limiar".
8. **Troca preventiva deste ramo** (barata, cerca de US$ 3 em peças de marca):
   - 2 × 1 µF/50 V e 1 × 4,7 µF/50 V, 105 °C, de vida longa (Rubycon YXF/YXM, Nichicon UPM, Panasonic FR);
   - 1 × 470 µF/25 V de baixa impedância (Nichicon UHE1E471MPD6, Rubycon ZLH, Panasonic FR);
   - os 1N4148 da bomba.

   Antes, medir o resistor série, o zener de grampo, o zener de 13,6 V e o 15 kΩ. Fontes com part number: Mouser Brasil e DigiKey (em dólar, imposto na entrega) e Ecotron (em reais). Marketplace só com risco de falsificação.
9. **Como medir o VCC sem risco ao corpo:**
   - (a) indireto, pelo secundário, com o DSO152;
   - (b) multímetro a bateria preso no pino 7 e no pino 2 com a rede desligada, depois ligar sem tocar (de preferência com transformador isolador);
   - (c) ESP32 **a bateria**, dentro de caixa plástica, com divisor resistivo, mandando a curva por Wi-Fi.

   O nível do VCC em funcionamento diz quem alimenta o CI: perto de **13 V** = só o 2SC4242 (bomba morta); **14–15,5 V** = a bomba assumiu; dente de serra **12 → 9 V** = hiccup.
10. **Correção:** os relatórios anteriores chamam danb1974 de "moderador". Na página, ele é o **autor do tópico** (selo "Author", distintivo "Mentor"), não moderador. O conselho é o mesmo.

---

## 1. O que foi lido

### 1.1 O tópico original no elforum.info (lido de novo, páginas 1 e 2 inteiras)

Tópico "FAN4803 (ML4803)": https://www.elforum.info/topic/33851-fan4803-ml4803/ e https://www.elforum.info/topic/33851-fan4803-ml4803/page/2/ (a página 3 já foi resumida em `research/equivalentes-erros/07`).

- **[fato]** danb1974 **abriu** o tópico em 02/04/2010 por causa de uma fonte **dele**, e não da PPQ: "e o sursa chinezeasca 230-48 […] Chestia a murit in timp din cauza caldurii care a terminat toti electroliticii mici si medii". Tradução: era uma fonte chinesa de 230 V para 48 V que "morreu com o tempo, por causa do calor, que acabou com todos os eletrolíticos pequenos e médios". É **outro relato de FAN4803 em que o calor matou os eletrolíticos pequenos.** https://www.elforum.info/topic/33851-fan4803-ml4803/?do=findComment&comment=322279
- **[relato]** Cat6 (dono da PPQ-1003-R4), em 28/03/2011, compara com a Fig. 12 do datasheet usando **os designadores do datasheet**:
  - os resistores R27/R26 não existem; em vez deles há "una de 15k (alimentata din tensiunea pulsatorie de 100Hz, inainte de dioda CR1) impreuna cu un tranzistor care in baza are un zenner de 13.6V, pe emiter iese tensiunea stabilizata ce vine pe C11". Tradução: um só de 15 kΩ, alimentado pela tensão pulsante de 100 Hz antes do diodo CR1, junto com um transistor que tem um zener de 13,6 V na base; no emissor sai a tensão estabilizada que vai para C11 (#456327);
  - "2SK1940 (Q5) pe circuitul PFC comanda traful L2, care din secundar alimenteaza c.i. FAN4803. Tranzistorul 2SC4242 care am zis ca alimenteaza in prima faza pe FAN4803". Tradução: o 2SK1940 aciona L2, que pelo secundário alimenta o FAN4803; o 2SC4242 alimenta o CI na primeira fase (#456507).
- **[relato]** Em 08/04/2011, Cat6 diz que viu no osciloscópio "circuitul de alimentare initial cu 2SC4242, si apoi intrarea in functie a alimentarii din circuitul PFC". Tradução: primeiro a alimentação inicial pelo 2SC4242, depois a entrada da alimentação vinda do PFC. Ele mediu o VCC "stabila, 14.6V […] dar are zgomot mare" (estável em 14,6 V, mas com muito ruído). (#461058, #459322)
- **[relato]** Os conselhos de danb1974, na íntegra:
  - #458445 (01/04/2011): "daca nu ai esr metru schimbi tot ce e electrolitic in afara de C1 […] La aia mici chiar daca nu-s umflati pot sa fie praștie si se comporta sursa de nu stii ce e cu ea". Tradução: sem medidor de ESR, troque todos os eletrolíticos menos o C1 (o principal); os pequenos, mesmo sem estufar, podem estar estragados, e a fonte se comporta de um jeito que você não entende. Ele também manda olhar o pino 7 no osciloscópio, entre os limiares de liga e desliga.
  - #460450 (06/04/2011): "Condensatorul de filtraj pt ic mai traieste […]? Ca tare am senzatia ca nu mai are filtraj si merge integratul in reprize". Tradução: o capacitor de filtro do CI ainda vive? Tenho a forte impressão de que não há mais filtragem e de que o CI funciona aos trancos.
  - #461279 (08/04/2011): "Eu as schimba cei doi 1u/50v si cel de 4u7/50v inainte sa incep sa depanez asa ceva. De fapt as schimba si cel de 470u/25v tot cam in etapa aia. Cei doi de 1u sint cei mai suspecti daca ceva nu e in regula pe alimentarea ic. Interesant mod de a-l alimenta, de obicei se foloseste o infasurare dedicata de pe traful din primar si nu de pe bobina din pfc." Tradução: eu trocaria os dois de 1 µF/50 V e o de 4,7 µF/50 V antes de começar a depurar uma coisa dessas; trocaria também o de 470 µF/25 V. Os dois de 1 µF são os mais suspeitos se algo está errado na alimentação do CI. Modo interessante de alimentá-lo: normalmente se usa um enrolamento dedicado do transformador, não da bobina do PFC.
  - #463245 (13/04/2011): "Degeaba vezi tu ca nu e umflat si are vreo 0.9u daca esr-ul e deja de 10 ori mai mare si la frecventa la care lucreaza sursa e ca si cum nu ar fi." Tradução: não adianta ver que não está estufado e que mede uns 0,9 µF, se a ESR já está 10 vezes maior; na frequência em que a fonte trabalha, é como se o capacitor não existisse.
- **[fato]** Os valores (dois de 1 µF/50 V, 4,7 µF/50 V, 470 µF/25 V) vieram de um **desenho do circuito de alimentação do CI** que Cat6 postou como imagem. A imagem não aparece sem login e não foi vista; só conhecemos a leitura de danb1974.
- **[relato]** Cat6 nunca trocou esses capacitores (#462709: "Sunt buni", isto é, estão bons, medidos com capacímetro). Não consertou a fonte (#470121). A unidade dele tinha **outro** defeito: saídas baixas e ruidosas, conversor a 33 kHz e VCC estável. O caso dele não testa a hipótese da bomba.

### 1.2 Datasheet do FAN4803 (Fairchild, PDF lido de novo)

https://www.mouser.com/ds/2/308/FAN4803-1-1191942.pdf

- **[fato]** "VCC is assumed to be a voltage proportional to the PFC output voltage, typically a bootstrap winding off the boost inductor." Isto é: supõe-se que o VCC seja proporcional à saída do PFC, normalmente um enrolamento de bootstrap no indutor boost. E: "Given that 15V on VCC corresponds to 400V on the PFC output, 16V on VCC corresponds to an OVP level of 426V." (seção "VCC OVP")
- **[fato]** A seção "Generating VCC" pede um resistor em série ligado a uma alimentação de polarização "of typically 14V to 18V", dimensionado para os 4 mA do CI mais a corrente das duas saídas de portão.
- **[fato]** A seção "PFC Start-Up and Soft Start":
  - até o VCC chegar a 12 V, o dreno de 35 µA do VEAO fica desligado; então "VCC on the VEAO pin forces zero duty on the PFC output" (com VCC no pino VEAO, o ciclo do PFC é zero);
  - depois, os componentes de compensação do VEAO são descarregados pelos 35 µA "until the steady state operating point is reached";
  - acima de 6,5 V no VEAO, a rampa interna fica desabilitada (seção "Soft Recovery").
- **[fato]** UVLO: liga em 12 V e desliga em 9,1 V (histerese de 2,9 V); OVP do VCC em 16,2 V corta só o PFC; grampo interno de 16,7–18,3 V, no máximo 10 mA.
- **[fato, a partir dos nossos relatórios]** Fig. 12 (exemplo de 240 W): enrolamento de 4 espiras no indutor boost, C9 = 1 µF, C21 = 1 µF, CR8/CR15 = 1N4148, R31 = 10 Ω, C11 = reservatório, C6/C28 = 1 µF e C27 = 10 nF no pino 7, CR9 = 1N5246B (16 V). Lido em `research/psu/02` §5. O relatório 12 acrescenta que a referência usa **cerâmicos** em C9/C21 (`research/psu/12` §6, item 1).
- **[fato]** Champion CM6803 (sucessor declarado do FAN4803): "VCC is typically produced by an additional winding off the boost inductor or PFC Choke" e "It is a necessary to put RC filter between bootstrap winding and VCC". Isto é, é preciso um filtro RC entre o enrolamento de bootstrap e o VCC. https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/188/CM6803.pdf

### 1.3 Arquivos do repositório lidos antes de escrever

`research/equivalentes-erros/07` e `08`; `research/psu/01` a `15` (foco em 02, 05, 07, 12, 13, 15); `research/fonte-2026-12-08/01` e `15`; recortes em `hardware/photos/psu-crops/` (área do FAN4803 e o capacitor "47 µF").

---

## 2. De onde vem o VCC, passo a passo

### 2.1 As três fontes de energia do pino 7

```
 rede retificada (100/120 Hz,      15 kΩ            2SC4242 (emissor)
 antes do diodo do boost CR1) ─────/\/\/───┬────── C ─┐
                                           │          │ E ───┬──── VCC (pino 7)
                                   zener 13,6 V ── B ─┘      │
                                           │                 ├── 470 µF/25 V (reservatório, relato)
                                          GND                ├── cerâmico/1 µF de desacoplamento
                                                             ├── grampo (zener ~16 V?)
 enrolamento auxiliar do indutor PFC (L2) ── 1 µF ──┬── D ──┤
                                                     D       │   (bomba de carga, como C9/C21/
                                                     │       │    CR8/CR15/R31 da Fig. 12;
                                                    GND      R    na PPQ, não confirmado)
```

**[dedução]** Este diagrama junta o relato (15 kΩ, 2SC4242, zener de 13,6 V, L2) e a Fig. 12 (a bomba). A posição exata do 15 kΩ (coletor ou base) e a ligação exata da bomba na PPQ **não** estão confirmadas. Cat6 escreveu também "montat in conexiune baza comuna" (montado em base comum), o que não fecha com o seguidor de emissor que ele descreveu antes.

1. **Partida (regulador linear).** O 15 kΩ e o 2SC4242 levam o VCC até cerca de 13,6 − 0,6 ≈ **13,0 V** **[dedução]**. O CI liga em 11,5–12,5 V **[fato]**.
2. **Funcionamento (enrolamento auxiliar).** Com o PFC chaveando, o enrolamento de L2 entrega pulsos a 67 kHz. A bomba de carga os retifica.
3. **Reservatório.** O 470 µF (relato) segura o VCC na transição e nos buracos.

**[dedução]** O 2SC4242 só conduz enquanto o VCC está abaixo da tensão do emissor (~13 V). Quando a bomba empurra o VCC para 14–15 V, o transistor corta sozinho, e a passagem de um para o outro é automática. Daí a regra de diagnóstico da seção 9: **VCC em funcionamento perto de 13 V quer dizer que a bomba não está entregando.**

### 2.2 Indutor do PFC ou transformador?

- **[relato]** Indutor do PFC (Cat6, #456507), e danb1974 aceitou o desenho (#461279).
- **[fato]** O datasheet do FAN4803 trata o enrolamento no indutor boost como o normal. O CM6800 aceita os dois lugares (`research/psu/13` §1).
- **Como confirmar na bancada (rede desligada, principal descarregado) [dedução]:**
  1. Contar os terminais do indutor do PFC (núcleo EE, fita amarela, adesivo "9400"). Com 2 terminais não há auxiliar ali; com 3 ou 4 há.
  2. Ohmímetro entre os terminais extras: deve dar menos de 1 Ω (poucas espiras de fio fino).
  3. Continuidade desses terminais até C21/C9 e aos diodos pequenos próximos (D7, D5, D12/D14 são candidatos pela posição na foto; não confirmado).

### 2.3 Por que a tensão do auxiliar acompanha o barramento (e não a rede)

**[dedução, física do boost]**
- Enquanto o MOSFET do PFC conduz, o indutor tem Vin aplicada.
- Enquanto o diodo do boost conduz, o indutor tem Vbus − Vin.
- Um enrolamento de n espiras auxiliares para N principais vê +n/N·Vin num instante e −n/N·(Vbus − Vin) no outro. O **pico a pico** é n/N·Vbus, qualquer que seja a rede.
- A bomba de carga (capacitor em série + dois diodos) retifica justamente o pico a pico. Daí "15 V no VCC = 400 V no barramento" **[fato]**, e daí o OVP do VCC funcionar como segunda proteção do PFC.

**Consequência:** a bomba só entrega enquanto o diodo do boost conduz em cada ciclo. Sem chaveamento do PFC (soft-start, OVP do VCC, carga muito leve com pulos), ela não entrega **nada**.

---

## 3. As peças deste ramo

| Peça | Valor (relato / referência) | Função | Candidata na nossa placa | Confiança |
|---|---|---|---|---|
| Resistor de partida | 15 kΩ (relato) | Alimenta o 2SC4242 a partir da rede retificada | Resistores R5/R6 perto de D1/D3 e do C9, ou o resistor grande de corpo cerâmico ao lado do capacitor principal (`15-…` e `research/psu/15` A.5) | [dedução] pela posição; ler as faixas |
| 2SC4242 | NPN 400 V / 7 A / 40 W, TO-220 (**[fato]**, Mospec, citado em `15-…`) | Regulador linear de partida | TO-220 isolado perto de D5/capa azul, ou TO-92 perto de R37/R43 | [dedução] |
| Zener da base | 13,6 V (relato) | Fixa ~13 V no VCC na partida | ZD1, ZD8 ou outro zener perto do TO-220 | [dedução] |
| Enrolamento auxiliar | 4 espiras na referência | Fonte de energia em funcionamento | Terminais extras do indutor do PFC | [relato + fato] |
| 2 × 1 µF/50 V | "cei doi 1u/50v" (danb1974); C9/C21 = 1 µF na Fig. 12 | Capacitores da bomba de carga (ou desacoplamento do pino 7, que na Fig. 12 também tem dois de 1 µF, C6/C28) | **C9** (ao lado de D1/R6, 105 °C) e **C21** (ao lado de D7, junto ao indutor do PFC) | [dedução]: os designadores coincidem com a Fig. 12; confirmar pelas trilhas |
| Diodos da bomba | 1N4148 (CR8/CR15 na Fig. 12) | Retificação do pico a pico | D7, D5 ou D12/D14 (os dois pretos maiores perto do CI) | [dedução] |
| Resistor série | 10 Ω (R31 na Fig. 12) | Limita a corrente no grampo; parte do filtro RC que o CM6803 pede | não identificado | [dedução] |
| 4,7 µF/50 V | relato | Desacoplamento do VCC, filtro do RC ou soft-start | Capacitor "47 µF" lido ao lado de ZD1/J22 (vírgula provavelmente escondida); a foto recortada mostra "4 7 µF" e "VENT" na capa | [dedução] |
| 470 µF/25 V | relato; C11 na Fig. 12 (1000 µF lá) | Reservatório do VCC | Capacitor de **capa azul/violeta** (8–10 mm, cor diferente de todos: possível troca antiga) | [dedução] (`01-inventario` §4.4) |
| Grampo do VCC | 1N5246B 16 V na Fig. 1/Fig. 12 | Protege o pino 7 | ZD1? | [dedução] |
| Cerâmicos no pino 7 | 10 nF + 1 µF na Fig. 12 | Desacoplamento de alta frequência ("critical", datasheet) | filmes verdes C16/C17/C18? | [não verificado] |

**[dedução, achado lateral]** O filme `.15J100` (0,15 µF) da nossa placa tem o mesmo valor do C8 da Fig. 12, que é a **compensação do VEAO** e não o desacoplamento do VCC (o relatório 15 sugeriu "desacoplamento"). Se for isso, é ele quem define quanto tempo o PFC fica parado no soft-start (seção 5.1).

---

## 4. O que ESR alta, capacitância baixa ou diodo fraco fazem neste ramo

### 4.1 Números de datasheet para capacitores pequenos novos

| Peça nova | Impedância máx. 20 °C / 100 kHz | A −10 °C | Ripple nominal | Fonte |
|---|---|---|---|---|
| Rubycon YXF 1 µF/50 V 5×11 | 4,0 Ω | 8,0 Ω | 30 mA (105 °C/100 kHz) | **[não verificado]**: trecho do PDF da RS (tabela sem rótulo de tensão; atribuí à coluna de 50 V pela série de tamanhos) https://docs.rs-online.com/f8b3/0900766b80029b9d.pdf |
| Rubycon YXF 4,7 µF/50 V 5×11 | 1,9 Ω | 5,0 Ω | 88 mA | idem |
| Nichicon UPM1H010MDD 1 µF/50 V 5×11, passo 2 mm | 11 Ω | — | 18 mA a 120 Hz; 36 mA a 10 kHz | **[fato]** página DigiKey (peça obsoleta, estoque 0) https://www.digikey.com/en/products/detail/nichicon/UPM1H010MDD/2599614 |
| Panasonic EEU-FC1H1R0 1 µF/50 V | 2,4 Ω | — | — | **[não verificado]** trecho Octopart; obsoleta |
| Rubycon YXM 1 µF/50 V 5×11 | — | — | 25 mA; vida de 10.000 h a 105 °C | **[não verificado]** trecho do PDF YXM (bdtic); a DigiKey confirma 10.000 h para 50YXM1MEFR5X11 |
| Rubycon YXM 4,7 µF/50 V 5×11 | — | — | 80 mA | idem |
| Nichicon UHE1E471MPD6 470 µF/25 V 10×16 | 0,060 Ω | 0,24 Ω | 1210 mA | **[fato]** catálogo Nichicon UHE https://www.nichicon.co.jp/english/series_items/catalog_pdf/e-uhe.pdf |
| Nichicon UHE (geral) | tan δ ≤ 0,10 (50 V) e 0,14 (25 V) a 120 Hz; Z(−25 °C)/Z(20 °C) ≤ 2 e Z(−40 °C)/Z(20 °C) ≤ 3 (25–100 V); fim de vida = tan δ ≤ 200 % do inicial | | | **[fato]** idem |

**[fato]** Até numa série de baixa impedância, a impedância a −10 °C é **2 a 4 vezes** a de 20 °C (tabelas acima). **[dedução]** Uma fonte que falha mais a frio e melhora depois de algumas tentativas, ou depois de aquecer, é a assinatura clássica de eletrolítico cansado.

### 4.2 A bomba de carga com capacitores de 1 µF ruins

**[dedução, conta própria]**
- Período do PFC: 1/67 kHz ≈ **15 µs**. A janela em que a bomba carrega em cada ciclo é a parte em que o diodo do boost conduz: alguns µs.
- Constante de tempo do capacitor de acoplamento: R·C = (ESR + resistência dos diodos + resistor série) × 1 µF.
  - Novo, de baixa impedância: (4 + ~2 + 10) Ω × 1 µF ≈ **16 µs**. Já fica na ordem do período, e o projeto conta com isso (é o "filtro RC" do CM6803).
  - Envelhecido ×10 (40–110 Ω, o número de danb1974): **50–120 µs**, de 3 a 8 períodos. A carga transferida por ciclo cai mais ou menos na mesma proporção.
  - Frio (×2 a ×4 em cima disso): pior ainda.
- A capacitância quase não muda nesse processo (o "0,9 µF" de Cat6). Por isso **um capacímetro não acha o defeito, e um medidor de ESR acha**.
- **Corrente de ripple.** O CI consome até 4 mA. A carga de portão soma Qg·f: o 2SK2850 a 134 kHz e o 2SK1940 a 67 kHz. Não li os Qg; com valores típicos de 30–60 nC, isso dá algo como 4–8 mA no PWM e 2–4 mA no PFC. Total: **~10–16 mA médios**. Numa bomba, a corrente é pulsada: o RMS no capacitor de acoplamento fica, por estimativa, 2 a 3 vezes a média, uns **20–50 mA**. Isso é a corrente nominal de um 1 µF de 5 mm (25–36 mA) ou mais, perto do indutor do PFC, que é quente. Faz sentido que **esses dois sejam os que mais envelhecem** na placa.

**O que a bomba fraca produz [dedução]:**
1. Com carga média ou alta, a bomba ainda entrega um pouco, e o VCC fica entre 13 e 14 V (mais baixo que o normal).
2. Com carga leve, ou logo depois da partida, a bomba não entrega quase nada. O VCC fica pendurado no 2SC4242 (~13 V).
3. Se a corrente do 2SC4242 não cobre o consumo (ver 5.3, sobretudo em 127 V), o VCC desce até 9,1 V, o CI desliga, recarrega e tenta de novo. Isso é o hiccup, ou uma gagueira de uma ou duas tentativas antes de pegar.

### 4.3 Reservatório de 470 µF com capacitância baixa ou ESR alta

**[dedução]** Na janela do soft-start do PFC (5.1), o reservatório e o 2SC4242 sustentam o CI sozinhos. Queda de tensão = I·t/C:

| Consumo líquido (consumo − 2SC4242) | Janela | 470 µF bom | 235 µF (metade) | 100 µF |
|---|---|---|---|---|
| 3 mA | 40 ms | 0,26 V | 0,5 V | 1,2 V |
| 8 mA | 40 ms | 0,68 V | 1,4 V | 3,2 V → **desliga** |
| 8 mA | 100 ms | 1,7 V | 3,4 V → **desliga** | 8 V → **desliga** |

- A margem vai do VCC no instante de ligar (~12–13 V) até 9,1 V, ou seja, **2,9 a 3,9 V**.
- A ESR do reservatório pesa menos aqui, porque a corrente é de mA e a ESR fica em décimos de ohm. Pesa nos picos de corrente de portão (até 1 A por borda, **[fato]** datasheet), e é por isso que o datasheet chama o cerâmico no pino 7 de crítico.

### 4.4 Diodo fraco

**[dedução]**
- Um 1N4148 com fuga reversa (alguns µA a mA quando quente) devolve parte da carga a cada ciclo: a bomba "vaza".
- Um 1N4148 aberto zera a bomba. Aí o VCC fica preso em ~13 V, pelo 2SC4242.
- Um diodo em curto transforma a bomba num retificador de meia onda de um só lado. O VCC muda de nível, mais baixo ou mais alto conforme o lado.
- Teste: modo diodo fora da placa (0,55–0,75 V direto, OL reverso). A fuga a quente só aparece com o diodo aquecido (secador).

---

## 5. Relação com a carga e com a tensão da rede

### 5.1 Os primeiros milissegundos: o PFC está parado

**[fato]** Ao ligar, o VEAO está no VCC, e o ciclo do PFC é zero até os 35 µA descarregarem a compensação.

**[dedução]** Uma estimativa da janela, supondo valores como os da Fig. 12: C8 = 0,15 µF (temos um `.15J100` na placa) e os resistores de programação (~11,3 MΩ) ligados ao barramento, que **injetam** corrente no VEAO e se opõem ao dreno.
- **127 V:** barramento sem boost em ~180 V, injeção ≈ 15 µA, dreno líquido ≈ 20 µA. Para descer de ~12 V a ~6,5 V: 0,15 µF × 5,5 V / 20 µA ≈ **40 ms**.
- **230 V:** barramento sem boost em ~325 V, injeção ≈ 28 µA, dreno líquido ≈ 7 µA, **100 ms ou mais**.
- Enquanto isso o PWM já está rodando (**[fato]**: o FAN4803 libera PFC e PWM juntos, sem VIN-OK). O CI consome o tempo todo, e **a bomba não entrega nada**.

### 5.2 Carga leve reduz o ciclo do PFC e o VCC

- **[fato]** O datasheet diz que, com carga leve, o PFC pode disparar até o OVP do VCC pará-lo. A solução que ele mostra (Fig. 9) é um offset no ISENSE que **força ciclo zero com carga leve**. Se a Mean Well usou algo assim, com carga leve o PFC pula pulsos.
- **[dedução]** Pouca energia passa pelo indutor, e a bomba entrega pouco ou nada (2.3). Com a bomba boa, o VCC cai do valor normal e o 2SC4242 cobre a diferença. Com a bomba fraca, o 2SC4242 sozinho pode não bastar (5.3).
- **[dedução]** A carga própria da PPQ sem o scanner (pré-cargas de 27 Ω, 51 Ω e 270 Ω, relato) dá cerca de 1,4 W. É muito leve: a fonte só com as pré-cargas é o pior caso para a bomba.

### 5.3 Em 127 V o regulador de partida fornece cerca de metade

**[dedução]** Hipótese: o 15 kΩ alimenta o coletor do 2SC4242 a partir da rede retificada (a posição não está confirmada; ver 2.1). A corrente média é cerca de (0,9·Vrede − 13 V) / 15 kΩ:

| Rede | Média retificada | Corrente média pelo 15 kΩ | Potência no 15 kΩ (≈ Vrms²/R) |
|---|---|---|---|
| 127 V | 114 V | **≈ 6,7 mA** | ≈ 1,1 W |
| 220–230 V | 198–207 V | **≈ 12–13 mA** | ≈ 3,2–3,5 W |

- Em 230 V o regulador quase sustenta o CI sozinho (10–16 mA estimados na seção 4.2). Em **127 V, não**: a diferença tem de vir da bomba.
- **[dedução]** Isso explicaria por que uma bomba já fraca passaria despercebida na Europa e apareceria em São Paulo. Também explica o tamanho do 2SC4242 (TO-220 de 40 W) e um resistor de 15 kΩ de corpo grande.
- **[fato]** A tomada comum da CAMP deve ser 127 V (Enel SP 127/220 V; ver `15-primario-seguranca-potencia.md`), ainda **não medida**.
- **Teste A-B possível [dedução]:** a PPQ aceita 90–264 VCA sem chave. Se existir tomada de 220 V e a etiqueta do 815mfp aceitar 100–240 V, 20 partidas em 127 V contra 20 em 220 V. Se a taxa de falha cair muito em 220 V, isso aponta para margem do VCC (partida/bomba). O relatório 07 já propõe esse teste.

### 5.4 Carga pesada na subida

- **[fato]** A TI diz que carga pesada ou de corrente constante na partida é o caso mais difícil para controlador autoalimentado; mais capacitância no VDD ou menos capacitância de saída ajudam (SLUA783 §2.1, em `research/psu/13` §5).
- **[dedução]** Com o J18 ligado, a placa SUCF01 (conversores, capacitores de entrada) puxa corrente enquanto as saídas sobem. A fonte fica mais tempo no limite e a subida demora. Se o VCC não aguentar esse tempo (soft-start do PFC + bomba fraca + reservatório cansado), há uma ou mais tentativas abortadas antes de pegar.

---

## 6. Por que replugar o J18 ajudaria, e o que este ramo **não** explica

### 6.1 O que já se sabe da nossa unidade

- **[fato, registro do Rafael em `01-inventario` §1]**
  - Partida boa: 3,23 / 5,03 / 5,27 / 12,19 V na placa principal.
  - **Falha: +5 V = 4,95 V, presente.**
  - Em 07/12, de 1 a 4 tentativas por partida.
  - A ATX alimentou os mesmos plugues do chicote e ligou de primeira.

### 6.2 Consequência lógica

1. **[dedução]** Na falha, a PPQ **está funcionando** (4,95 V estáveis no multímetro). Um hiccup contínuo do VCC daria saídas indo a zero de tempos em tempos, e o multímetro mostraria uma média bem mais baixa ou oscilando.
2. **[dedução]** O ramo do VCC só entra no defeito por um caminho: **gagueira nos primeiros 0,1–2 s** (uma ou duas tentativas abortadas antes de pegar). A placa SUCF01 recebe uma rampa não monotônica (sobe, cai, sobe), o reset de energização dela não se completa direito e ela fica travada. Depois, a fonte segue normal. Replugar o J18 dá à placa uma borda limpa vinda de uma fonte que já está estável, e a ATX dá sempre uma subida monotônica.
3. **[dedução]** Se a fonte nunca chegasse a 12 V no VCC, replugar o J18 não mudaria nada (o carregamento do VCC não depende da carga de saída). O J18 só pode ajudar (a) a placa (borda limpa) ou (b) uma fonte que já está tentando partir.
4. **[dedução]** A trava de OVP (BT169D) não é rearmada por replugar o J18 (`research/equivalentes-erros/07` §1.2). Isso não muda.

### 6.3 Como cada mecanismo apareceria no secundário (DSO152 no +5 V, seguro)

| O que se vê na partida ruim | Interpretação | Peso no ramo do VCC |
|---|---|---|
| Uma subida limpa e monotônica até 4,95–5 V e depois reta | A fonte partiu de primeira; a falha está na placa ou em contato/chicote | **Afasta** este ramo como causa do sintoma |
| Sobe, cai a zero, sobe de novo (1 a 4 vezes) e depois fica | Tentativas abortadas no começo: VCC não sustenta ou alguma proteção corta | **Aponta** para este ramo (bomba, reservatório, 2SC4242) |
| Dente de serra contínuo, sem estabilizar | Hiccup do VCC sem fim | Este ramo, forte (não é o que o multímetro mostrou) |
| Degrau ou patamar na rampa, no mesmo nível sempre | PWM com barramento sem boost até o PFC entrar | Normal neste CI; comparar a ruim com a boa |

---

## 7. Outros relatos de PPQ/PQ e de FAN4803 com partida ruim

| Relato | O que diz | Rótulo | Fonte |
|---|---|---|---|
| danb1974, fonte própria 230 V → 48 V com FAN4803 | "Morreu com o tempo por causa do calor, que acabou com todos os eletrolíticos pequenos e médios" | [relato] | elforum #322279 |
| Cat6, PPQ-1003-R4 | VCC 14,6 V estável e ruidoso; defeito diferente (33 kHz, saídas baixas); capacitores medidos só por capacitância; sem conserto | [relato] | elforum páginas 1–2 |
| Suécia, PPQ-1003D (FAN4803CP2 + HA17358A) | Saídas sobem a cerca de 2/3 e caem, ~70 vezes por minuto, com ou sem carga; trocar os eletrolíticos de 3,3/5 V mudou só o **ritmo**; sem conserto. **[dedução]** os do primário não foram citados como trocados | [relato] | `research/psu/13` §7.1 (S2) |
| Fonte Mean Well com 2SK2850 (modelo não informado) | Os dois eletrolíticos pequenos do primário com **7 Ω e 20 Ω** de ESR; trocar os dois resolveu; o moderador diz que isso tipicamente dá "não parte, parte atrasada, parte só quente" | [relato] | `research/psu/12` §3.1 (electronicwerkstatt.de) |
| PSP-500 (FAN4803) | "Parte mas nunca passa para a autoalimentação"; conselho: conferir D36/R51/C45/R52 (cadeia do auxiliar); sem solução | [relato] | `research/psu/13` §3.4 (cqham.ru) |
| Lote de fontes Mean Well usadas (modelo não informado) | Capacitores pequenos 0,47 µF, 10 µF, 47 µF/50 V com ESR **2 vezes** a de peças novas; recap dos menores de 100 µF | [relato, lido nesta rodada] | https://www.badcaps.net/forum/troubleshooting-hardware-devices-and-electronics-theory/general-electronics-technical-discussion/3153889-meanwell-switching-power-supplies-intermittent-every-capacitor-under-100uf |
| Família CM6800/FAN4800 | Nenhum caso confirmado de eletrolítico do VCC como culpado; culpados variados | [relato] | `research/psu/13` §7.3 |

**Busca sem resultado nesta rodada:** "PPQ-1003"/"PPQ-100"/"PQ-100" com falha de partida em inglês, e "FAN4803 + bomba de carga + 1 µF". Nenhum relato novo da PPQ.

---

## 8. Peças deste ramo para troca preventiva

### 8.1 Regras

- **[dedução, regra de reparo]** Mesma capacitância, tensão igual ou maior, **105 °C**, vida de 2.000 h ou mais (de preferência 5.000–10.000 h), **mesmo diâmetro e passo** (5×11 mm, passo 2 mm para os pequenos; conferir na placa). Ler o valor real de cada capacitor **antes** de comprar (`01-inventario` §6, foto pendente 2).
- **[dedução]** **Não aumentar** o reservatório sem motivo. Mais capacitância atrasa o primeiro "liga" (o 15 kΩ tem de carregá-la), e em 127 V esse tempo já é o mais longo. 470 µF → 470 µF.
- **[dedução]** Na bomba, ESR menor faz a bomba entregar mais, e o VCC sobe. Depois da troca, conferir que o VCC em funcionamento fica **abaixo de 15,5 V** (o OVP do VCC vai de 15,5 a 16,8 V, **[fato]**), senão o PFC passa a ser cortado pelo OVP.

### 8.2 Lista

| # | Peça | Valor | Escolha recomendada (part number) | Alternativas | Observações |
|---|---|---|---|---|---|
| 1 | Bomba de carga (×2) | 1 µF / 50 V, 105 °C, 5×11, passo 2 mm | **Rubycon 50YXM1MEFR5X11** (10.000 h; [fato] DigiKey) ou Rubycon **50YXF1M** 5×11 (4,0 Ω) | Nichicon UPM (11 Ω), Panasonic FR; 63 V serve se couber | Os "mais suspeitos" de danb1974. **Opcional:** filme de poliéster (MKT) 1 µF/63–100 V passo 5 mm (WIMA MKS2, TDK B3252x, KEMET R82) **se** a referência usa cerâmico ali (relatório 12). Precisa caber (dobrar terminais) e depois medir o VCC (8.1). [dedução] |
| 2 | Desacoplamento/filtro | 4,7 µF / 50 V, 105 °C, 5×11 | **Rubycon 50YXF4R7** (1,9 Ω, 88 mA) ou 50YXM4R7 | Nichicon UPM, Panasonic FR | Confirmar que o "47 µF" da foto é 4,7 µF |
| 3 | Reservatório do VCC | 470 µF / 25 V, 105 °C, baixa impedância, 10×16 (conferir) | **Nichicon UHE1E471MPD6** (0,060 Ω; [fato]) | Rubycon 25ZLH470 (ZLH, `research/psu/15` B.2), Panasonic FR, Chemi-Con KYB; 35 V se couber | Provavelmente o de capa azul (possível troca antiga, origem desconhecida) |
| 4 | Diodos da bomba (×2) | 1N4148 | Vishay/onsemi 1N4148 (DO-35) | 1N4148 de loja nacional serve (peça de commodity) | Trocar só se a placa já estiver aberta; antes, modo diodo |
| 5 | Resistor série | ~10 Ω (Fig. 12) | Medir; trocar só se fora de ±5 % | — | Pode estar trincado (perto de calor) |
| 6 | Grampo do VCC | ~16 V (1N5246B na Fig. 12) | Medir a fuga em ~11–12 V (`research/psu/15` B.7) | 1N5246B | Zener com fuga perto de 12 V impede a partida |
| 7 | Zener da base do 2SC4242 | 13,6 V (relato) | Medir com 2 baterias de 9 V + 1 kΩ (`15-…` §2) | Repor com o **mesmo** valor medido | **Não** "melhorar" a margem com zener maior sem entender: muda a passagem para a bomba e a dissipação |
| 8 | Resistor de partida | 15 kΩ (relato), potência alta | Medir com um terminal levantado; trocar se > 16 kΩ | Mesma potência ou maior, filme metálico/fio | Pior em 127 V se tiver subido |
| 9 | Cerâmicos no pino 7 | 10 nF / 1 µF (Fig. 12) | Medir; repor se trincados | X7R 50 V | "Critical" no datasheet |

### 8.3 Onde comprar no Brasil (de `research/psu/05` e desta rodada)

- **Mouser Brasil** (br.mouser.com): preço em dólar, sem pedido mínimo, impostos cobrados na entrega; frete fixo citado de US$ 35 (**[não verificado]**). Tem Rubycon ZLH/TXW, Nichicon, Chemi-Con e Sharp PC817X (**[fato]** em `research/psu/05`). Nesta rodada, um trecho de busca mostrou um Rubycon 1 µF/50 V radial a US$ 0,39 com 7.514 em estoque (**[não verificado]**, part number não visível).
- **DigiKey Brasil** (digikey.com.br): frete CPT, impostos com o comprador (**[fato]** em `research/psu/05`).
- **Ecotron (Santo André)**: lista Rubycon ZLH em reais (**[fato]** em `research/psu/05`).
- **Mercado Livre / Shopee**: anúncios de "Rubycon ZLH" e "Nichicon" sem verificação de autenticidade. Risco de falsificação; servem no máximo para posições não críticas, depois de medidas.
- **Lojas de hobby** (Baú da Eletrônica, Soldafria, Proesi, Huinfinito): capacitor sem marca de primeira linha ou sem série. Servem para 1N4148, não para os eletrolíticos deste ramo.
- **[dedução]** Juntar tudo num pedido só, na Mouser ou na DigiKey: os capacitores deste ramo, os de saída, os optos, o TL431 e os conectores JST VH. O frete fixo domina o custo.

### 8.4 Medidor de ESR

- **[dedução]** Um medidor de ESR em circuito (tipo MESR-100) ou o LCR-T4 (este fora do circuito) resolve a dúvida antes de trocar.
- Referência de valores novos: 1 µF ≈ 4–11 Ω; 4,7 µF ≈ 2–2,5 Ω; 470 µF/25 V de baixa impedância ≈ 0,06–0,12 Ω (seção 4.1).
- **Trocar** se a ESR passar de cerca de 2 vezes o máximo do datasheet ou se a capacitância ficar abaixo de 80 % do valor marcado (critério de fim de vida da Nichicon: tan δ 200 %, **[fato]**).

---

## 9. Como medir o VCC numa partida ruim e numa boa

### 9.1 Antes de tudo (segurança)

- **ALTA TENSÃO.** Tudo abaixo, exceto o nível 0, fica no primário.
  - Ligar e desligar **só pela tomada** (ou por um filtro de linha com chave), com as mãos fora da placa.
  - Prender as pontas **com a rede desligada** e o capacitor principal descarregado e medido (< 5 V; roteiro em `15-primario-seguranca-potencia.md` §1).
  - Uma mão no bolso; óculos; tomada com DR (dispositivo diferencial residual).
  - De preferência, **transformador isolador** 1:1 na fonte (um autotransformador/variac **não** isola).
- **Nunca** prender a garra do DSO152 no primário. **Nunca** ligar a ATX, o PC ou um carregador USB de tomada a nada do primário.
- Tudo o que tocar o primário (multímetro, ESP32, power bank) fica **no potencial da rede** enquanto a fonte estiver ligada. Não tocar até tirar da tomada e esperar.

### 9.2 Nível 0: indireto, pelo secundário (sem risco ao corpo; fazer primeiro)

- **DSO152** no **+5 V** do CN3 (ou no J18) contra o COM do secundário, ponta em 1x, mola curta de terra. Disparo único (single) na borda de subida em ~1 V, 100–200 ms/div, janela de 1–2 s.
- Fazer 10 a 20 partidas, anotando para cada uma o resultado (placa subiu ou não) e o formato da rampa (tabela 6.3).
- **Resultado que decide:** rampa limpa nas partidas ruins → o ramo do VCC não é a causa do sintoma (trocar mesmo assim, como preventivo). Rampa com quedas → seguir para os níveis 1–2.

### 9.3 Nível 1: multímetro a bateria no pino 7 (primário)

1. Rede desligada, principal descarregado.
2. Prender garras finas (ou fios soldados) no **pino 7** (VCC) e no **pino 2** (GND) do FAN4803. Multímetro em VCC, escala de 20 V ou automática, função **MIN/MAX** se houver.
3. Afastar as mãos. Ligar na tomada. Ler de longe.

O que se espera:

| Situação | Leitura no multímetro |
|---|---|
| Partida boa, bomba ok | Sobe até 12 V, cai um pouco (mín. ~10,5–11,5 V) e se firma em **~14–15,5 V** |
| Bomba morta, CI só no 2SC4242 | Firma em **~12,5–13,2 V** e não passa disso (com qualquer carga) |
| Gagueira na partida | MIN registra ~9 V; depois fica normal |
| Hiccup | Valor indo e voltando entre ~9 e ~12 V; MIN ≈ 9 V |
| OVP do VCC atuando | MAX ≈ 16 V; VCC encostando em 16 V (bomba forte demais ou barramento alto) |
| VCC nunca chega a 12 V | Fica parado em 10–12 V: zener baixo, 15 kΩ alto, fuga no VCC (o J18 não ajudaria) |

**Limite [dedução]:** o multímetro responde em ~100–400 ms. Pega o hiccup (período de centenas de ms) e o MIN de uma gagueira, mas não mostra o ripple de 120 Hz.

### 9.4 Nível 2: ESP32 a bateria registrando a curva (primário, isolado por bateria)

Ideia **[dedução]**: o ESP32 alimentado por **power bank** (sem nenhum cabo para fora), dentro de uma **caixa plástica fechada**, mede o VCC por um divisor resistivo e manda a curva por Wi-Fi para o notebook. Não há ligação galvânica com você nem com o terra. O ESP32 e a bateria ficam no potencial da rede: não tocar na caixa com a fonte ligada.

- **Divisor:** 220 kΩ (do pino 7) para 33 kΩ (para o pino 2), com 10 nF na entrada do ADC.
  - 18 V → 2,35 V; carga no VCC ≈ 70 µA (pequena perto dos mA do 2SC4242).
  - Thévenin ≈ 29 kΩ × 10 nF ≈ 0,3 ms: deixa ver 120 Hz, filtra os 67/134 kHz.
- **ADC:** GPIO34 (ADC1, só entrada), atenuação de 11 dB, `analogReadMilliVolts()` (usa a calibração de fábrica). Precisão de alguns %, que basta para separar 9, 12, 13 e 15 V.
- **Calibrar o divisor antes**, longe da PPQ: aplicar 12 V da ATX ao divisor (só nessa hora a ATX entra, e nunca com a PPQ ligada).
- **Cabos:** GND do ESP32 no **pino 2** do FAN4803, e nada mais ligado ao ESP32.
- Rotina: armar, ligar a PPQ na tomada, gravar 4 s a 2 kHz, servir CSV no navegador.

```cpp
// ESP32 (Arduino core 2.x/3.x). Bateria + caixa plástica. NADA de USB ligado ao PC durante o teste.
#include <WiFi.h>
#include <WebServer.h>
const int PIN = 34; const float K = (220.0 + 33.0) / 33.0;  // ajustar K na calibração
const int N = 8000; uint16_t buf[N]; volatile bool done = false;
WebServer srv(80);
void handleCsv() {                                // envia em pedaços para não esgotar a RAM
  srv.setContentLength(CONTENT_LENGTH_UNKNOWN);
  srv.send(200, "text/csv", "ms,vcc\n");
  String s;
  for (int i = 0; i < N; i++) {
    s += String(i / 2.0, 1) + "," + String(buf[i] * K / 1000.0, 2) + "\n";
    if (s.length() > 1000) { srv.sendContent(s); s = ""; }
  }
  srv.sendContent(s); srv.sendContent("");
}
void setup() {
  analogSetPinAttenuation(PIN, ADC_11db);
  WiFi.softAP("vcc-log", "12345678");           // conectar o notebook a esta rede
  srv.on("/csv", handleCsv); srv.begin();
  while (analogReadMilliVolts(PIN) * K < 2000) delay(0);   // espera o VCC passar de 2 V
  uint32_t t = micros();
  for (int i = 0; i < N; i++) { buf[i] = analogReadMilliVolts(PIN); t += 500; while (micros() < t) {} }
  done = true;
}
void loop() { srv.handleClient(); }   // abrir http://192.168.4.1/csv depois de tirar a fonte da tomada
```

- **[dedução]** Baixar o CSV **depois** de tirar a PPQ da tomada (o notebook não toca em nada; o Wi-Fi atravessa a caixa).
- Repetir em partidas boas e ruins e sobrepor as curvas. O que comparar:
  - (a) tempo da tomada até 12 V;
  - (b) a menor tensão entre 0 e 200 ms depois de ligar (o vale do soft-start);
  - (c) o patamar final (13 V contra 14–15 V);
  - (d) número de dentes 12 → 9 V;
  - (e) ripple de 120 Hz no patamar: grande quer dizer reservatório fraco ou CI pendurado no 2SC4242.
- Gravar junto, no DSO152, o +5 V do secundário. **Atenção:** os dois instrumentos **não** podem compartilhar terra. O DSO152 fica só no secundário, o ESP32 só no primário, e nenhum fio entre eles.

### 9.5 Nível 3: sem rede, injetando VCC (testa CI e acionamento, não a partida)

- **[relato]** Já usado em PSP-500 e HRP-600 (`research/psu/13` §6): com a rede **desligada** e o principal descarregado, aplicar ~15 V ao pino 7/pino 2 e procurar pulsos nos pinos 1 e 8.
- **[dedução]** A fonte de 15 V tem de ser isolada e flutuante: duas baterias de 9 V em série (~18 V), com 100–220 Ω em série, servem por pouco tempo. **Nunca** usar a ATX (o terra dela é o terra da tomada).
- Isso **não** testa a bomba (sem PFC chaveando com energia, o auxiliar não entrega). Serve para separar "CI ou acionamento ruim" de "alimentação ruim".

### 9.6 Teste a frio do ramo, antes de energizar

Com a rede desligada e o principal descarregado:
- ESR e capacitância de C9, C21, do "47 µF" e do de capa azul;
- modo diodo nos diodos da bomba;
- resistência do enrolamento auxiliar;
- ohms do resistor série e do 15 kΩ;
- tensão de zener e fuga do zener de 13,6 V e do grampo;
- resistência entre pino 7 e pino 2: muito baixa (dezenas a centenas de ohms) indica CI morto (**[relato]**, `research/psu/02` §8).

Anotar tudo no registro de testes.

---

## 10. O que ainda não se sabe

- O desenho de Cat6 com o circuito de alimentação do CI não foi visto (imagem de fórum só com login). Não está confirmado: a topologia exata da bomba na PPQ, se o 470 µF é o reservatório e se os 1 µF são da bomba ou do desacoplamento.
- A posição do 15 kΩ (coletor ou base do 2SC4242). As contas de 5.3 supõem o coletor.
- Valores e marcas reais de C9, C21, do "47 µF" e do de capa azul (fotos pendentes em `01-inventario` §6).
- Se o técnico anterior trocou esses capacitores do primário ("recapeada, lista incerta").
- Qg dos MOSFETs: não li, então o consumo de portão é estimativa.
- A tensão da tomada da bancada (127 V esperado, não medido).

## 11. Ordem sugerida (só para este ramo)

1. Nível 0 (DSO152 no +5 V) em 10–20 partidas. Decide se este ramo entra no sintoma.
2. Fotos dos capacitores do primário e leitura dos valores.
3. Teste a frio (9.6).
4. Troca preventiva dos itens 1–3 de 8.2 (e do 4, se a placa já estiver aberta).
5. Primeira energização com lâmpada em série e só a carga de teste (`15-…` §3). Depois, o nível 1 ou 2 para conferir o VCC em 14–15,5 V.
6. Repetir o nível 0 com o J18 ligado. Se as rampas ficarem limpas e a placa ainda falhar, o problema está do lado da placa ou do chicote.

## 12. Fontes

- elforum.info, "FAN4803 (ML4803)", páginas 1 e 2 lidas nesta rodada: https://www.elforum.info/topic/33851-fan4803-ml4803/ ; https://www.elforum.info/topic/33851-fan4803-ml4803/page/2/
- Datasheet Fairchild FAN4803: https://www.mouser.com/ds/2/308/FAN4803-1-1191942.pdf
- Datasheet Champion CM6803: https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/188/CM6803.pdf
- Catálogo Nichicon UHE: https://www.nichicon.co.jp/english/series_items/catalog_pdf/e-uhe.pdf
- DigiKey, Nichicon UPM1H010MDD: https://www.digikey.com/en/products/detail/nichicon/UPM1H010MDD/2599614
- Rubycon YXF (trecho do PDF, RS): https://docs.rs-online.com/f8b3/0900766b80029b9d.pdf (**[não verificado]**)
- Rubycon YXM (trecho do PDF): http://www.bdtic.com/datasheet/Rubycon/YXM.pdf (**[não verificado]**); DigiKey 50YXM1MEFR5X11 (10.000 h a 105 °C, trecho): https://www.digikey.co.uk/en/products/detail/rubycon/50YXM1MEFR5X11/11312838
- Badcaps, lote de fontes Mean Well com eletrolíticos pequenos de ESR alta: https://www.badcaps.net/forum/troubleshooting-hardware-devices-and-electronics-theory/general-electronics-technical-discussion/3153889-meanwell-switching-power-supplies-intermittent-every-capacitor-under-100uf
- Repositório: `research/equivalentes-erros/07` §1, `08`; `research/psu/02` §3, §5, §6, §8; `05`; `07`; `12` §3.1, §6; `13` §1–§7; `15` A.2–A.6, B.2, B.7; `research/fonte-2026-12-08/01` §1, §4.4, §6; `15` §1–§3; fotos `hardware/photos/psu-crops/primary-controller-area_*.jpg` e `small-electrolytic-near-ZD1_*.jpg`.

### Buscas feitas nesta rodada

1. Mean Well PQ-100/PPQ-100/PQ-200/PPQ-1003 won't start intermittent capacitor repair
2. FAN4803/ML4803 auxiliary winding PFC inductor VCC 1 µF charge pump 1N4148 not starting
3. Mean Well SP-200/SP-150/PSP-600/PSP-500 FAN4803 не запускается питание микросхемы обмотка дросселя ККМ
4. Busca por part numbers de 1 µF/50 V (UPW, EEU-FC, YXF; depois UPM, FR, ZLH, UHW, UKL)
5. Panasonic FC 1 µF 50 V impedância
6. Ecotron capacitor 1 µF 50 V 105 °C (localização Brasil)
7. Rubycon YXM datasheet 1 µF / 4,7 µF 50 V
8. site:br.mouser.com Rubycon YXM 1 µF 50 V
9. "PPQ-1003" OR "PPQ-100" OR "PPQ-1004" reparo/partida (só o datasheet voltou)

Páginas abertas: elforum p. 1 e 2; datasheet FAN4803 (Mouser); catálogo Nichicon UHE; DigiKey UPM1H010MDD; Badcaps (fontes Mean Well). A listagem de categoria da Mouser Brasil recusou a captura.
