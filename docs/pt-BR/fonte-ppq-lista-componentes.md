# Fonte PPQ-1003D (placa PPQ-1003-R4, 2001-11-02, lote 0309): lista de componentes

Fonte do Rafael, desmontada em 8/dez/2026. Fotos: `hardware/photos/2026-12-08_psu-rafael-desmontada/` (15 fotos).
Legenda: **[lido]** = lido na foto; **[conferir]** = leitura incompleta, confirmar na peça; **[dedução]** = função deduzida pelo circuito e pela posição.

## Lido nas fotos de 8/dez

| Ref. | O que é | Marcação | Status |
|---|---|---|---|
| FS1 | Fusível de vidro 5×20 mm | F 4A/250V (rápido) | [lido] |
| C1 | Capacitor X2 de filtro de rede | KNB1530 0,47 µF ±10 % 275 VAC MKP X2 | [lido] |
| C2 | Capacitor X2 (o outro bloco branco, perto do L) | — | [conferir] |
| RTH1 | Termistor NTC de entrada (disco verde) | — | [conferir] |
| ZNR1 | Varistor (disco verde-escuro) | — | [conferir] |
| Y (vários) | Capacitores Y cerâmicos azuis | — | [conferir] |
| Filtro de modo comum | Choke em carretel preto | "12280V" | [lido] |
| **C5** | Eletrolítico de entrada (bulk), Rubycon CE 85 °C | **400 V 100 µF** (confirmado pelo Rafael, 8/dez) | [lido] — falta: diâmetro × altura, tipo de terminal, capacidade medida |
| **C20** | Eletrolítico pequeno, ao lado do C21 e do D7, perto do L1 (canto superior esquerdo); estava com cola | **1 µF 50 V** (Rafael, 8/dez) | [lido] — falta a leitura no testador |
| **C21** | Eletrolítico pequeno, igual ao C20 e ao lado dele | **1 µF 50 V** (Rafael, 8/dez) | [lido] — falta a leitura no testador |
| **D6, D7** | Diodos pequenos logo abaixo do C20/C21 | marcação a ler | [conferir] — [dedução] provavelmente 1N4148 da alimentação auxiliar (vinda do L1) |
| **C19** | Eletrolítico ao lado do C20/C21 | **470 µF 25 V** (Rafael, 8/dez) | [lido] — falta a leitura no testador; [dedução] reservatório da alimentação do CI de partida (o "capacitor azul-marinho A" da imagem fonte-o-que-trocar.jpg) |
| **C9** | Eletrolítico pequeno perto do C5 (bulk), no primário | **1 µF 100 V** (Rafael, 8/dez); **pernas e ilhas (pads) com aspecto estranho; precisou ser cortado para sair; solda RACHADA e em mau estado (Rafael)** | [lido] — [dedução] possível vazamento de eletrólito; trocar e limpar/inspecionar as ilhas e trilhas em volta |
| **C14** | Eletrolítico pequeno do primário | **4,7 µF 100 V** (Rafael, 8/dez) | [lido] — [dedução] é o "B" (perto do ZD1) da imagem fonte-o-que-trocar.jpg, que eu tinha estimado em 50 V: o certo é 100 V |
| L1 | Indutor do PFC (bobina amarela) | TF-661 R4 0309 | [lido] |
| T1 | Transformador principal | TF-662 R2 0309, etiqueta CA33056902 | [lido] |
| U3 | CI 8 pinos DIP do primário (PFC + PWM) | nota escrita à mão no dissipador: "CI 8 pinos DIP FAN4803" | [lido: nota] / [conferir: marcação do CI] |
| U5 | CI 8 pinos DIP do secundário | — | [conferir] |
| U1, U2 | Optoacopladores (4 pinos) | — | [conferir] |
| SHR1 | Regulador shunt TO-92 (TL431 ou equivalente) | — | [dedução] / [conferir] |
| SCR1 | Tiristor TO-92 da trava de sobretensão | BT169D (sessões anteriores) | [conferir] |
| ZD1, ZD7, ZD8, ZD10, ZD11 | Zeners | — | [conferir] |
| Q4 | Transistor TO-92 (secundário, perto do SVR2) | — | [conferir] |
| SVR1 / SVR2 | Trimpots de ajuste (5 V / 3,3 V) | — | [lido: posição] |
| C (perto do SVR1) | Eletrolítico Rubycon YXG | 50 V 220 µF | [lido] |
| C (saída 3,3 V, 2 un.) | Eletrolíticos | 16 V 2200 µF | [lido] |
| C (perto do LED1, 2 un.) | Capacitores de filme azuis | .033K 630 VCMC (33 nF 630 V) | [lido] |
| C (primário) | Filme | 15J100 (0,15 µF 100 V), 223J 100V (22 nF 100 V) | [lido] |
| Retificadores de saída | 2× TO-247/TO-3P + 2× TO-220 no dissipador do secundário | não legível nas fotos | [conferir] |
| Transistores do primário | 3× TO-220/TO-247 no dissipador do primário | não legível | [conferir] |
| CN1 / CN2 / CN3 | Entrada AC (2 pinos) / saída 5 pinos / saída 8 pinos | — | [lido] |

## Observações visuais (8/dez)
- Nenhum eletrolítico com o topo estufado nas fotos. Isso não prova que estão bons: perda de capacidade e ESR alta não aparecem por fora.
- A fita do T1 e do L1 está amarronzada por calor (envelhecimento). Pelas fotos parece só estética.
- Há cola branca ou cinza em volta de capacitores e toroides do secundário. **Se alguma cola estiver marrom-escura e quebradiça, remover**: essa cola antiga pode ficar condutiva.

## Achado: solda rachada (8/dez 13h51)
- **Fato (Rafael):** a solda do C9 estava rachada e em mau estado.
- **Dedução:** solda rachada é causa clássica de defeito intermitente. Um contato que abre e fecha na alimentação auxiliar do CI de controle explica "às vezes parte, às vezes não". Pode haver outras soldas assim: verificar a face de baixo inteira, principalmente as peças pesadas ou quentes (T1, L1, C5, choke de entrada, semicondutores dos dissipadores, conectores CN1/CN2/CN3, toroides).

## Medições no testador (8/dez)
| Ref. | Nominal | Medido | Vloss | ESR | Leitura |
|---|---|---|---|---|---|
| C9 | 1 µF 100 V | 1007 nF e 1010 nF (2 medidas) | 0,3 % / 0,2 % | "0" | Capacidade boa. A ESR "0" nesse tipo de testador é pouco confiável para capacitor de 1 µF. Conclusão: o defeito do C9 era a **solda rachada**, não o capacitor. Trocar mesmo assim (pernas corroídas). |
| C14 | 4,7 µF 100 V | 4793 nF | 1,0 % | "0" | Bom: capacidade dentro da tolerância e Vloss baixo. |
| C20/C21 (1º) | 1 µF 50 V | 930,7 nF | 1,2 % | 4,5 Ω | Bom. |
| C20/C21 (2º) | 1 µF 50 V | 960,6 nF | 1,2 % | "0" | Bom. Os dois iguais; troca preventiva dos dois. |
| **C19** | 470 µF 25 V | **384,6 µF** (−18 %) | 1,4 % | **2,1 Ω** | **RUIM.** Capacidade no limite da tolerância (−20 %); ESR **várias vezes acima** do esperado para 470 µF (esperado < 0,5 Ω). [dedução] Reservatório da partida fraco → o VCC do CI cai antes da alimentação auxiliar assumir → partida falha. **Primeiro culpado concreto.** |
| C5 | 100 µF 400 V | 83,32 µF (−17 %) | 0,5 % | 0,49 Ω | **Gasto, mas ainda dentro da tolerância (±20 %).** ESR aceitável para 100 µF/400 V. Peça de 85 °C com ~23 anos: troca preventiva (afeta ripple do PFC e tempo de retenção, menos a partida). |
| **C32** | 1 µF 50 V (centro da placa) | 1009 nF | **3,6 %** | **25 Ω** | **RUIM.** Capacidade certa, mas ESR e perda altas. Troca obrigatória. |
| **C40** | 1 µF 50 V (centro da placa) | 1002 nF (2ª medida) | **5,5 %** | **67 Ω** | **RUIM**, o pior até agora. Troca obrigatória. |
| **C54** | 220 µF 50 V (Rubycon YXG, lado das saídas, perto do SVR1) | 184,7 µF (−16 %) | 0,8 % | **0,93 Ω** | **Gasto.** Capacidade dentro da tolerância, mas ESR alta para um 220 µF de baixa impedância (YXG novo fica bem abaixo disso). Na saída, ESR alta = mais ripple: trocar. |
| C43 | 22 µF 25 V (lado das saídas) | 21,63 µF (−2 %) | 0,9 % | 1 Ω | Bom. ESR normal para 22 µF. |
| C55 | 47 µF 25 V (lado das saídas) | 47,76 µF | 2,1 % | 1,2 Ω | Bom. ESR aceitável para 47 µF comum; Vloss um pouco mais alto que os outros, mas abaixo de 5 %. |
| **C51** | 2200 µF 16 V (saída de 3,3 V; trocado pelo técnico anterior) | 1835 µF (−17 %) | 0,6 % | **1,1 Ω** | **RUIM.** Um 2200 µF de saída, de baixa ESR, fica na casa de centésimos de ohm; 1,1 Ω é dezenas de vezes acima. [dedução] capacitor de baixa qualidade ou tipo errado (não é de baixa ESR) colocado no recap anterior. Na saída de 3,3 V, ESR alta = ripple alto na lógica do scanner (possível ligação com os erros de FireWire e a exceção 13 — não provado). |
| **C49** | 2200 µF 16 V (saída de 3,3 V; trocado pelo técnico anterior) | 1835 µF (−17 %) | 0,6 % | **1,2 Ω** | **RUIM**, igual ao C51. Os dois do recap anterior têm a mesma ESR alta: reforça "capacitor comum/de baixa qualidade no lugar de um de baixa ESR". |
| **C44** | 2200 µF 16 V (saída; estava com cola; Rafael tinha dito C34 e corrigiu) | 1939 µF (−12 %) | 0,6 % | **1,1 Ω** | **RUIM** pela ESR. Atenção: os três de 2200 µF deram ESR quase igual (1,1–1,2 Ω). Conferir se não é limite do testador: calibrar com as pontas em curto e, se possível, medir um 2200 µF novo de baixa ESR para comparar. Trocar de qualquer jeito (barato e importante na saída). |
| **C34** | 470 µF 35 V (saída) | 383,2 µF (−18 %) | 0,8 % | **1,5 Ω** | **RUIM.** Capacidade no limite e ESR alta para 470 µF de saída. Trocar por baixa ESR. |
| **R17**, resistor de partida 15 kΩ (cinza, marrom-verde-laranja, ao lado do C5) | 15 kΩ ±5 %, potência | **14,75 kΩ** no segundo multímetro. (O primeiro multímetro, com um jacaré ruim, deu leitura instável, e o T7 deu "unknown or damaged part": leituras descartadas.) | — | — | **Bom** (dentro de 14,25–15,75 kΩ). Não precisa trocar. |
| Transistor de partida (TO-220 solto ao lado do R17) | 2SC4242, marcação "C4242 F" | **Escala de diodo** (de frente, pernas para baixo): esquerda(+)→meio **0,419 V**; esquerda(+)→direita **0,450 V**; meio↔direita **nada** nos dois sentidos. (Antes: T7 instável e hFE 0 no multímetro — provável perna mal encaixada ou ordem errada no soquete E-C-B; leituras descartadas.) | — | — | **Bom pelas junções**: base à esquerda, as duas junções conduzindo, sem fuga nem curto entre coletor e emissor. Tensões de 0,42–0,45 V são normais para transistor de potência com a corrente baixa do multímetro. Não precisa trocar. |

## Lista de compra FINAL — Santa Ifigênia, 8/dez (dobrada: fonte do Rafael + fonte do Vagner)
Mesmo modelo de fonte (PPQ-1003D) nas duas; quantidades = 2 × o que a do Rafael precisa. Eletrolíticos todos de **105 °C**, marca japonesa (Rubycon, Nichicon, Panasonic, Nippon Chemi-Con), mesmo diâmetro e passo do original. Levar os capacitores velhos para comparar tamanho.

| Qtd. | Peça | Onde vai (em cada fonte) |
|---|---|---|
| 2 | 100 µF 400 V | C5 |
| 2 | 1 µF 100 V | C9 |
| 2 | 4,7 µF 100 V | C14 |
| 2 | 470 µF 25 V (ou 35 V), **baixa ESR** | C19 |
| 8 | 1 µF 50 V | C20, C21, C32, C40 |
| 2 | 220 µF 50 V, **baixa impedância** | C54 |
| 2 | 47 µF 25 V | C55 |
| 6 | 2200 µF 16 V (ou 25 V no mesmo tamanho), **baixa ESR** | C44, C49, C51 |
| 2 | 470 µF 35 V, **baixa ESR** | C34 |
| 4 | Diodo 1N4148 | D6, D7 (mediram bons; troca opcional) |
| opcional 2 | 22 µF 25 V | C43 (mediu bom na do Rafael; útil para a do Vagner) |
| opcional 2 | 2SC4242 ou MJE13007 | transistor de partida (mediu bom; reserva) |
| 2 | **22 µF 50 V** (105 °C) | C43 — valor de fábrica, conferido na fonte do Vagner (9/dez) |
| 1 | Fluxo de solda (pasta ou líquido "no-clean", não ácido) | soldar e dessoldar sem levantar ilhas |
| 1 rolo | Estanho/solda 0,8 mm com fluxo no núcleo (Sn63/Pb37 ou 60/40) | ressoldar tudo |
| 1 (sugestão) | Malha dessoldadora 2–3 mm | limpar as ilhas |
| 1 | Ponta de reposição para ferro de solda **Hikari SC-40** (levar a ponta velha para conferir o encaixe; para esta placa, ponta fina cônica ou chanfrada pequena) | ferro do Rafael |

Pendente: o último capacitor da ponta das saídas (não medido) e o ZD1 da fonte do Vagner (montado ou vazio).

## Lista de compra detalhada (fonte do Rafael)
Todos os eletrolíticos: **105 °C**, de marca boa (Nichicon, Panasonic, Rubycon, Nippon Chemi-Con ou Elna), radiais, com o mesmo diâmetro e o mesmo passo do original. Compra só no Brasil.

| Qtd. | Peça | Para | Observação |
|---|---|---|---|
| 1 (+1 reserva) | Eletrolítico 100 µF 400 V, 105 °C | C5 (bulk) | mediu 83,3 µF / 0,49 Ω (gasto); falta diâmetro × altura e tipo de terminal |
| 1 (+2) | Eletrolítico 1 µF 100 V, 105 °C | C9 | mediu bem; troca pela solda rachada e pelas pernas corroídas |
| 1 (+1) | Eletrolítico 4,7 µF 100 V, 105 °C | C14 | mediu bem (4,79 µF); troca preventiva, ao lado do CI |
| 1 (+1) | Eletrolítico 470 µF 25 V (ou 35 V), 105 °C, baixa ESR | C19 (reservatório da partida) | **mediu ruim: 384,6 µF, ESR 2,1 Ω**; troca obrigatória |
| 4 (+4) | Eletrolítico 1 µF 50 V, 105 °C | C20, C21, **C32, C40** | C20/C21 mediram bem (troca preventiva); **C32 (25 Ω) e C40 (67 Ω) ruins** |
| 1 (+1) | Eletrolítico 220 µF 50 V, 105 °C, baixa impedância (ex.: Rubycon YXG/ZLH, Nichicon HE, Panasonic FR) | C54 | 184,7 µF / 0,93 Ω (gasto) |
| 1 (+1) | Eletrolítico 47 µF 25 V, 105 °C | C55 | mediu bem (Vloss 2,1 %); troca preventiva por decisão do Rafael |
| 3+ (+1) | Eletrolítico 2200 µF 16 V, 105 °C, **baixa ESR** (Rubycon ZLH, Nichicon HE/HW, Panasonic FR/FM, Nippon KZE/KZH) | C51 e os outros 2200 µF da saída | C51 (1,1 Ω), C49 (1,2 Ω) e C44 (1,1 Ω) **ruins**; quantidade final depois dos que faltam |
| 1 (+1) | Eletrolítico 470 µF 35 V, 105 °C, **baixa ESR** | C34 | 383,2 µF / 1,5 Ω (ruim) |
| 2 (+5) | Diodo 1N4148 | D6, D7 | marcação ilegível; confirmar no teste |
| (opcional, reserva) | Transistor 2SC4242 ou MJE13007 (TO-220, conferir ordem B-C-E) | transistor de partida | mediu bom na escala de diodo; só se quiser uma reserva |

## Remontagem (8/dez 16h–17h20) — o que saiu e o que voltou
| Ref. | O que saiu | O que voltou | Status |
|---|---|---|---|
| C5 | 100 µF 400 V (medido) | novo 100 µF 400 V 105 °C (tamanho um pouco diferente) | voltou |
| C9 | 1 µF 100 V (solda rachada) | novo | voltou |
| C14 | 4,7 µF 100 V | novo | voltou |
| C19 | 470 µF 25 V (ruim) | novo 470 µF 35 V | voltou |
| C20, C21 | 1 µF 50 V | novos | voltaram |
| C32, C40 | 1 µF 50 V (ruins) | novos | voltaram |
| C34 | 470 µF 35 V (ruim) | novo | voltou |
| C43 | 22 µF 25 V | novo — **esquecido na 1ª montagem; com ele faltando a fonte ligava e desarmava** | voltou (16h~17h) |
| C44, C49, C51 | 2200 µF 16 V Ketuo (ruins) | novos, marca **HYNCDZ** (genérica; ESR não medida) | voltaram |
| C54 | 220 µF 50 V | novo, marca **Ketuo** (provisório) | voltou |
| C55 | 47 µF 25 V | novo | voltou |
| D6, D7 | só uma perna levantada | ressoldadas | voltaram |
| ZD8 | uma perna levantada | ressoldada com emenda (perna curta) — **esquecida na 1ª montagem** | voltou |
| R17 (15 kΩ) | saiu inteiro | o mesmo, ressoldado por cima — **esquecido na 1ª montagem** | voltou |
| Transistor de partida | saiu inteiro | 2SC4242 (novo ou o original — confirmar) | voltou |
| SCR1 (BT169D) | saiu inteiro | o original, face plana do lado da faixa grossa da serigrafia | voltou |

**Resultado às ~17h20:** a fonte liga e fica ligada sozinha, com **chiado**; no scanner, **ainda não parte de primeira**. Continua em 9/dez.

**Conferência pelas fotos IMG_5875–5889 (placa sem os capacitores, ~15h, antes da compra):** `hardware/photos/2026-12-08_psu-rafael-sem-capacitores/`
- Ilhas vazias nas fotos = exatamente as peças anotadas: primário C5, C9, C14, C19, C20, C21; centro C32, C40; saídas C34, C43, C44, C49, C51, C54, C55. Nenhuma peça tirada ficou de fora da lista.
- **Ficaram na placa sem medir nem trocar (fato, foto 06):** (1) um eletrolítico preto **Ketuo** deitado entre o R52/R54 e o dissipador do secundário, encostado nele. Provavelmente é o **"8º capacitor"** que o Rafael contou. Valor a ler; pela marca, deve ser do mesmo recap anterior dos 2200 µF ruins. (2) Uma peça cilíndrica azul deitada ao lado do L5/toroide vermelho, perto do CN2: pode ser eletrolítico; conferir a marcação.
- **Dedução:** se o Ketuo tiver a mesma ESR alta dos outros e ficar numa saída, pode contribuir para o chiado e para a partida ruim. Trocar pelo 2200 µF de reserva, se o valor bater.

**Pendências para conferir (9/dez):**
1. A ponta das saídas tinha **8** capacitores, segundo o Rafael; só 7 aparecem na lista (C34, C43, C44, C49, C51, C54, C55). Ver se há um 8º que saiu e não voltou, ou se a contagem incluía outro componente.
2. Conferir na placa a polaridade de **todos** os eletrolíticos novos (faixa do negativo × lado marcado), principalmente C5, C19 e C34.
3. Conferir a ordem das pernas do 2SC4242 (base à esquerda, de frente) e a posição do SCR1.
4. Ver se alguma ilha levantada ficou sem contato (C9 e as do centro).
5. Medir a ESR de um 2200 µF HYNCDZ e do 220 µF Ketuo sobrando.
6. Achar a origem do chiado (tubo de caneta como estetoscópio, sem encostar no primário).

## Lista de compra 2 — Santa Ifigênia, 9/dez
| Qtd. | Peça | Para | Por quê |
|---|---|---|---|
| 6 | **1200 µF 16 V** (ou 25 V no mesmo tamanho), 105 °C, **baixa ESR** | C44, C49, C51 (×2 fontes) | Na fonte do Vagner os três são 1200 µF: valor de fábrica. Os 2200 µF vieram do reparo anterior. |
| 2 | **22 µF 50 V**, 105 °C | C43 (×2) | O de fábrica é 50 V (o atual é 25 V). |
| 2 | **4,7 µF 50 V**, 105 °C | C40 (fonte do Vagner + reserva) | O C40 é 4,7 µF; na compra de 8/dez entrou como 1 µF. |
Os 8 × 2200 µF 16 V comprados em 8/dez ficam de reserva.

## Conferência com a fonte do Vagner (9/dez, manhã)
- **C40:** na fonte do Vagner o C40 é **4,7 µF 50 V**. Entre as peças que saíram da do Rafael havia um **4,7 µF** (ESR 81 Ω, ruim). Na remontagem foi posto um 1 µF por engano; foi trocado por um **Epcos 4,7 µF**. Inconsistência a esclarecer: o "C40" medido em 8/dez deu 1002 nF, então provavelmente houve troca de etiqueta entre peças soltas.
- **C43:** na do Vagner é **22 µF 50 V**; na do Rafael entrou 22 µF 25 V. Trocar por um de 50 V (na lista de compra).
- **2200 µF:** na fonte do Vagner, C44, C49 e C51 são todos **1200 µF** (Rafael, 9/dez). Valor de fábrica = 1200 µF.
- Conferidos por leitura na placa do Rafael: C5 100 µF 400 V, C9 1 µF 100 V, C14 4,7 µF 100 V, C19 470 µF 35 V, C20/C21/C32 1 µF 50 V. O C32 ainda deve ser conferido contra a fonte do Vagner.

## Compra feita (8/dez 15h40, Mult Comercial, Santa Ifigênia — R$ 90,60)
| Item da nota | Qtd. | Para | Situação |
|---|---|---|---|
| 100 µF 400 V | 2 | C5 | ok |
| 1 µF 100 V 5×11 | 2 | C9 | ok |
| 4,7 µF 100 V | 2 | C14 | ok |
| 470 µF 35 V | 4 | C19 + C34 (×2 fontes) | ok (35 V serve no C19) |
| 220 µF 50 V 10×16 | 2 | C54 | ok |
| 47 µF 25 V | 2 | C55 | ok |
| 2200 µF 16 V | 8 | C44, C49, C51 (precisa 6) | ok, +2 reserva |
| 1 µF 50 V 5×11 | 8 | C20, C21, C32, C40 | ok |
| 1N4148 | 4 | D6, D7 | ok |
| 22 µF 25 V | 2 | C43 | ok |
| 2SC4242 | 2 | transistor de partida (reserva) | ok |
| Solda fio 60/40 | 1 | — | ok |
| PP-6900 "ponta de pro…" | 1 | provavelmente ponta de prova do multímetro | — |

**Não aparecem na nota:** fluxo, malha dessoldadora, ponta para ferro Hikari SC-40, descanso para ferro.
**A conferir:** a nota não mostra marca nem série. Ver no corpo dos capacitores se são de **105 °C** e, nos de saída (2200 µF, 470 µF, 220 µF), se são de **baixa ESR**. Medir um 2200 µF novo no testador: isso também mostra se a ESR de ~1,1 Ω dos velhos era real ou limite do aparelho.

## ZD1 vazio (8/dez 14h17)
- **Fato (Rafael):** a posição do ZD1 tem a serigrafia completa, mas **não tem componente**.
- **Fato (Rafael, ~15h):** na fonte do Vagner o ZD1 também está vazio → **vazio de fábrica**; o zener da partida é o ZD8 (mediu bom). Na fonte do Vagner o **BT169D (SCR1) já foi trocado** antes.
- (Antes:) vazio de fábrica (posição opcional) ou retirado no reparo anterior. Teste: olhar o ZD1 na fonte PPQ do Vagner. Se lá tiver um zener, o da nossa foi retirado e precisa voltar (ler o valor na do Vagner). Se lá também estiver vazio, é opção de fábrica, e o zener da partida deve ser o ZD8.

## Recap anterior
- **Fato (Rafael, 8/dez):** os capacitores de 2200 µF 16 V trocados pelo técnico anterior (C44, C49, C51…) são da marca **Ketuo** (K-E-T-U-O). Os três medidos deram ESR de 1,1–1,2 Ω.
- **Dedução:** marca chinesa de linha econômica, sem especificação de baixa ESR para saída de fonte chaveada. Substituir por série de baixa ESR de fabricante japonês (Rubycon ZLH, Nichicon HE, Panasonic FR, Nippon Chemi-Con KZE).

## Observação de bancada
- **Fato (Rafael, 8/dez ~14h):** as ilhas (pads) desta placa estão levantando junto com a solda na hora de dessoldar. Usar mais fluxo, ponta quente por pouco tempo, nunca puxar a perna com a solda meio derretida. Ilha solta → jumper de fio da perna até a trilha. Anotar quais ilhas soltaram.

## Próximo passo
Medir cada eletrolítico fora da placa com o testador de componentes (capacidade + ESR) e anotar aqui. Fotos de perto das marcações que faltam.

## Próximas trocas e verificações (9/dez 13h)
**Trocar (decidido, com base em medição ou na fonte do Vagner):**
- C44, C49 e C51: 1200 µF 16 V, baixa ESR, de marca (valor de fábrica). Retiram os HYNCDZ 2200 µF.
- C43: 22 µF 50 V (é o valor na fonte do Vagner; hoje está um de 25 V).
- C54: substituir o Ketuo provisório por um 220 µF 50 V de baixa impedância de marca (Rubycon YXG/ZLH, Nichicon HE, Panasonic FR).
- 8º capacitor (Ketuo deitado junto ao dissipador do secundário): ler o valor e trocar pelo equivalente de baixa ESR, porque é do mesmo recap ruim.

**Verificar antes de comprar:**
- Peça azul junto do L5 e do CN2: ler a marcação.
- Optoacoplador (PC817 ou similar) e TL431: o envelhecimento afeta a regulação. Medir antes; trocar só se houver desvio.
- Diodos Schottky das saídas: teste de diodo fora do circuito, ou ao menos procurar curto ou fuga.
- SVR1 (trimpot de ajuste): não girar. Marcar a posição. Se os 5 V oscilarem quando ele é tocado, limpar ou trocar.
- Soldas: refazer as do transformador, dos indutores, dos dissipadores e dos conectores (o C9 já tinha solda rachada).

## Datasheet Mean Well PPQ-1003 (PPQ-1003N-SPEC, 2012-06-28; recebido em 9/dez, não versionado aqui)
**Fatos do datasheet, modelo D:**
- Saídas: CH1 3,3 V 10 A (faixa 0–15 A); **CH2 5 V 10 A, faixa 2–15 A (carga mínima de 2 A)**; CH3 12 V 2 A; CH4 24 V 0,3 A.
- Ajuste: 3,3 V entre 3,14 e 3,63 V; 5 V entre 4,75 e 5,5 V. Ripple máximo de 100 mVp-p em 3,3 V e 5 V e de 150 mVp-p em 12 V e 24 V.
- Partida (setup) em 800 ms; subida em 50 ms com carga total; retenção de 18 ms.
- **OVP:** CH1 dispara entre 3,6 e 4,3 V, CH2 entre 5,75 e 6,75 V. Ela **desliga e trava**; só volta desligando e religando da tomada.
- Sobrecarga: limitação de corrente entre 105 e 135 %, com retorno automático.
- Blocos: start ativo, controle PWM+PFC (PFC a 67 kHz), **3,3 V regulado por mag-amp**, 24 V com regulador. Há 2 optoacopladores: um de realimentação (detecção) e um da OVP.
- CN2: pinos 1–3 = 5 V, 4 = 12 V, 5 = 24 V. CN3: pinos 1–3 = 3,3 V, 4–8 = COM.
- Carga total só com ventilação de 18 CFM; sem ventilação, no máximo 70 % de carga (até 40 °C).

**Deduções:**
- Testar a fonte sem carga no 5 V a deixa fora da especificação, e ela pode partir mal ou chiar. Os testes de bancada precisam de **≥ 2 A no 5 V** (cerca de 2,5 Ω e 10 W) ou do scanner ligado.
- "Não liga de primeira, liga na segunda" combina com a OVP travando num pico da saída na partida, porque só religar da tomada destrava. O excesso de capacitância (2200 µF) ou um laço de controle instável pode causar esse pico. Verificar com o DSO152 na subida do 5 V e do 3,3 V.
- Peças a conferir pelo datasheet: os 2 optoacopladores (U1 e U2), o TL431 da detecção (SHR1), o controle do mag-amp do 3,3 V (U5, Q4 e SVR2) e o regulador do 24 V.

## Manual de instalação Mean Well para fontes de placa aberta (INB-MN-PCB-EN, TME; recebido em 9/dez)
- **Fato:** é um manual genérico de instalação que cita a família PPQ. Não traz esquema, referências de peças nem procedimento de troca.
- **Fatos úteis:** o **FG (terra de carcaça) tem de ir ao terra da rede**; deixar ≥ 5 mm de isolação embaixo da placa e um filme Mylar entre ela e o chassi; manter cerca de 10 mm de folga em volta.
- **Dedução:** confirmar que o FG da fonte (o furo M1 junto ao CN1) está aterrado no chassi do scanner e que a tomada tem terra. Isso se liga ao efeito de terra visto no FireWire.

## 9/dez 17h
- **Fato (Rafael):** o FAN4803 é o **U5** (8 pinos, primário). A referência do outro CI de 8 pinos, no secundário, ainda não foi lida (U3?). Isso corrige a tabela do início deste documento, que trazia U3 = FAN4803.
- **Fato (Mean Well Austrália e distribuidores):** a PPQ-1003 está **descontinuada**. A substituta indicada é a **QP-150-3D** (150 W, 4 saídas), que **não é encaixe direto**: é fechada, com ventoinha, tem outro tamanho e outros conectores.
- **Fato (datasheet de 2017):** para EMC, ligar eletricamente **M1, M2 e M3 ao terra do chassi**.
- Ficha para identificar as peças: `hardware/maps/fonte/identificar-fonte-ppq1003d.html` (26 itens).
- **Fatos (fotos IMG_5914 e IMG_5915, serigrafia):** U1 é o opto da esquerda e U2 o da direita. O CI de 8 pinos do secundário fica abaixo dos optos, entre R86/R57/R64/C33 e R66/R67. A serigrafia **SCR1 fica no primário**, ao lado do U5, junto de C25, C27 e R21. Q4 fica junto do SVR2, com D21, D22 e R76–R78. ZD10 e ZD7 ficam junto do SVR1.
- **A conferir:** na IMG_5914, os furos do SCR1 parecem **vazios**. Se o SCR1 não estiver montado, a trava da OVP não funciona.
- **Dedução:** com o SCR1 no primário, o opto da OVP deve disparar o SCR, que derruba o VCC do FAN4803. Isso explica "desliga e só volta religando".

## 10/dez 13h — Troca dos 1200 µF e do 8º capacitor
- **Fato (Rafael):** C44, C49 e C51 trocados por 1200 µF 16 V low-ESR de 105 °C; o 8º capacitor (Ketuo) também foi trocado. O comportamento continua **igual**: não liga de primeira.
- **Dedução:** os capacitores de saída não são a causa. Os próximos suspeitos são a trava da OVP (o SCR1 está montado?) e a partida (VCC do FAN4803).
- **Próximo teste, só no secundário:** DSO152 no 5 V do CN2 (pinos 1–3, terra no COM), com carga (o scanner ou ≥ 2 A). Ligar e ver se o 5 V nunca sobe, se sobe e cai, ou se passa de 5,75 V antes de cair.

## 10/dez 14h — Fonte candidata para teste A–B: Jasper Electronics CM305-M1230
- **Fatos (etiqueta):** modelo CM305-M1230, revisão C1, part no. 03174-901, customer P/N 105E14293 Rev A. Entrada de 100 a 240 V AC, 3,5 A. Saída de 300 W no máximo: V1 3,3 V 7 A; V2 5 V 6 A; V3 12 V 2 A; V4 24 V 6 A; V5 5 V 0,25 A (standby).
- **Comparação com a PPQ-1003D:** as **tensões são as mesmas** (3,3 / 5 / 12 / 24 V). As correntes nominais são menores no 3,3 V (7 contra 10 A) e no 5 V (6 contra 10 A).
- **Dedução:** serve para o teste A–B na bancada com um **chicote adaptador** até os conectores do scanner, sem mexer no scanner. Antes de usar, falta a pinagem do conector dela e saber se precisa de um sinal de liga (PS_ON ou intertravamento). O consumo real do scanner ainda não foi medido.
- **Documentação (10/dez):** não há datasheet público da Jasper CM305-M1230. Pelo número 105E14293, ela é a LVPS (fonte de baixa tensão) da família Xerox 105E14290–105E14293, vendida para a **Xerox 510DP** (impressora de grande formato). A pinagem e o sinal de liga devem estar no **manual de serviço da Xerox 510**. Há uma página russa de reparo do modelo (svarka.deria.ru), sem pinagem.
- **Busca do manual de serviço da Xerox 510 (10/dez):** só apareceram manuais de operação (manualslib e manuals.plus) e o manual do controlador AccXES. O manual de serviço com a pinagem da LVPS não está disponível de forma pública. **Caminho:** abrir a fonte e levantar a pinagem pela serigrafia da placa e com o multímetro.

## 10/dez 15h50 — A fonte do Vagner tem o mesmo comportamento
- **Fato (Rafael):** a fonte do Vagner também não liga de primeira, igual à dele. Os técnicos de fontes consultados dizem que a fonte está boa.
- **Dedução:** com duas fontes iguais, de unidades diferentes, mostrando o mesmo sintoma, a causa provavelmente está **fora da fonte**: na carga (o scanner na partida), na montagem do teste (tomada, régua, sem carga ou com carga errada) ou no próprio projeto. Isso explica por que os técnicos acham as fontes boas.


## 11/dez/2026 — Segunda intervenção: semicondutores e teste de partida

Registro de bancada da fonte PPQ-1003D do Rafael. Esta seção complementa o histórico de recap de 8–10/dez e não substitui os registros anteriores.

| Referência relatada | Marcação | Qtd. | Função | Situação |
|---|---|---:|---|---|
| SHR1 | TL431A | 1 | Referência ajustável / regulador shunt | Substituição confirmada |
| ZD3 | 2SK2850 | 1 | MOSFET de canal N | Substituição confirmada |
| Q1 | 2SK1940 | 1 | MOSFET de canal N | Substituição relatada |
| Q4 | A1020 (2SA1020) | 1 | Transistor bipolar PNP | Substituição confirmada |
| U1 | PC123 | 1 | Optoacoplador | Intervenção relatada; conclusão individual não explicitada |
| U2 | PC123 | 1 | Optoacoplador | Intervenção relatada; conclusão individual não explicitada |
| J18 (relatado) | FAN4803 | 1 | Controlador combinado PFC/PWM | Intervenção relatada; conclusão individual não explicitada |
| U5 (relatado) | LM358N | 1 | Amplificador operacional duplo | Substituição confirmada |
| SCR1 | BT169D | 1 | Tiristor SCR | Intervenção relatada; conclusão individual não explicitada |

Total: 9 semicondutores abrangidos pela intervenção. U1: marcação do pino 1 voltada para a direita na orientação de bancada relatada; U2: orientação individual não confirmada. As referências J18/FAN4803 e U5/LM358N divergem do registro de 9/dez; conferir fisicamente a serigrafia e as fotos antes de alterar o mapa elétrico. ZD3/2SK2850 também merece conferência por ser uma referência incomum para MOSFET. Não confundir J18 relatado nesta intervenção com o conector J18 mencionado no diagnóstico do scanner sem comprovação.

### Componentes não substituídos — indisponíveis para compra

| Marcação | Qtd. | Descrição informada | Situação |
|---|---:|---|---|
| FSF05A60 | 1 | Diodo de recuperação rápida, 5 A / 600 V | Original, não substituído |
| SBL3040PT | 2 | Retificador Schottky duplo, 30 A / 40 V | Originais, não substituídos |
| BYQ28X-200 | 1 | Retificador duplo de recuperação rápida, 200 V | Original, não substituído |

Total: 4 retificadores não substituídos por indisponibilidade comercial. Referências de placa ainda não confirmadas. Características informadas devem ser confrontadas com datasheets antes da seleção de equivalentes. L7 também foi mencionado e deixado sem intervenção, com identificação da peça pendente. Não há confirmação de intervenção no regulador de 24 V nesta sessão.

### Resultado do teste

- A fonte/scanner não iniciou corretamente na primeira tentativa após a intervenção.
- Foi necessário repetir a manobra no conector de partida para iniciar, conforme relato do Rafael.
- O defeito original permanece; não há evidência de que a intervenção tenha solucionado a falha.
- Não foram registradas novas medições de ripple ou formas de onda nesta sessão.
- O resultado não prova que a fonte esteja boa nem que seja a causa única; considerar carga, sequência de alimentação, proteção e reset da placa lógica.

### Próximas etapas

- Confirmar referências e conclusão das substituições individuais pendentes.
- Inspecionar soldas, continuidade e montagem térmica com a fonte desenergizada e capacitores descarregados.
- Caracterizar partida e ripple das saídas no secundário com osciloscópio, comparando a tentativa falha e a bem-sucedida, sob carga adequada.
- Investigar a sequência de alimentação e reset da placa lógica; realizar teste A/B com fonte comprovadamente compatível.
- Testar os retificadores remanescentes antes de decidir pela substituição. Medições no primário somente por técnico qualificado com instrumentação apropriada.

## 12/dez — Busca das peças que faltaram (Brasil)
| Peça original | Achado | Observação |
|---|---|---|
| BYQ28X-200 (duplo, ultrarrápido, 200 V, 10 A, TO-220F) | **GSV Eletrônica, R$ 3,85, em estoque**: https://www.gsveletronica.com.br/diodo-byq28x-200 | É a mesma peça; não precisa de equivalente |
| SBL3040PT (Schottky duplo, 40 V, 2×15 A, TO-247, catodo comum) | Não achei loja brasileira com o código exato. Na Santa Ifigênia, perguntar por **MBR3045PT** ou **STPS30L45CW** (45 V, 2×15 A, TO-247, catodo comum) | Equivalente comum em fontes de PC; conferir a queda direta (VF) e a pinagem no datasheet antes de montar |
| FSF05A60 (ultrarrápido, 600 V, 5 A, encapsulamento isolado) | Não achei o código exato no Brasil. A Ponto da Eletrônica tem o **FSF05B60** (5 A, 600 V): https://www.pontodaeletronica.com.br/diodo-fsf05b60-5-amperes-600-volts.html | Variante B: **não confirmada** como equivalente (tempo de recuperação e queda direta podem ser diferentes). Conferir os datasheets. Precisa ser **isolado**, porque vai no dissipador |
| AN7924T | Já comprado, na bancada | Só falta instalar |

**Antes de comprar:** testar os originais em teste de diodo, fora da placa. Se medirem bem, não precisa trocar.

### 12/dez — Análise de substitutos (datasheets)
| Original | Dados do original | Substituto | Veredito |
|---|---|---|---|
| FSF05A60 (NIEC) | FRD 600 V, 5 A (Tc 107 °C), IFSM 80 A, VF 1,7 V, TO-220F de 2 pinos, isolado (digchip/NIEC) | **FSF05B60** (NIEC): 600 V, 5 A, IFSM 80 A, VF 1,7 V, trr 40 ns, TO-220F de 2 pinos (tabela NIEC de FREDs de 600 V) | **Serve.** Mesmos valores e mesmo encapsulamento isolado; o trr do A não foi confirmado, mas o do B (40 ns) é de diodo rápido, o que é igual ou melhor para o PFC |
| SBL3040PT (Vishay) | Schottky duplo, catodo comum, 40 V, 30 A (2×15 A), VF 0,55 V a 15 A por diodo, TO-247AD (datasheet Vishay) | MBR3045PT ou STPS30L45CW | **Serve**, com a mesma configuração e o mesmo encapsulamento, e 45 V. Na compra, conferir: catodo comum, pino central = catodo, e VF ≤ ~0,55–0,6 V a 15 A (a série "L" da ST tem a queda mais baixa) |
| BYQ28X-200 | Duplo ultrarrápido, 200 V, 10 A, TO-220F | O próprio, na GSV | Não precisa de substituto |
| AN7924T | — | — | **ATENÇÃO:** na série AN79xx da Panasonic, o "79" é de regulador **negativo**. A PPQ-1003D tem +24 V. Conferir a marcação da peça original na placa antes de instalar (talvez seja AN7824) |

### 12/dez — Links de compra (retificadores)
| Qtd. | Peça | Link |
|---:|---|---|
| 1 | BYQ28X-200 | https://www.gsveletronica.com.br/diodo-byq28x-200 (R$ 3,85) |
| 1 | FSF05B60 (no lugar do FSF05A60) | https://www.pontodaeletronica.com.br/diodo-fsf05b60-5-amperes-600-volts.html |
| 2 | MBR3045PT (no lugar do SBL3040PT) | https://www.pontodaeletronica.com.br/diodo-mbr-3045pt-to-247.html · https://www.mamuteeletronica.com.br/diodo-schottky-mbr3045pt-31a-45v-to-247-28583 |
| 2 | Mica isolante TO-247 (se as originais rasgarem) | https://www.pontodaeletronica.com.br/mica-isolante-to-247.html |
Nota: o MBR3045PT (onsemi) tem VF de 760 mV na ficha da Mouser, um pouco acima do SBL3040PT (0,55 V a 15 A). Ele esquenta um pouco mais, mas a regulação compensa a saída. A queda mais baixa seria a do STPS30L45CW, que não achei em loja do Brasil.

### 12/dez — "IC Power Filter" do kit HP
- **Fato (partshere):** a fonte de reposição do scanner é a peça HP **Q1278-60072** (também Q1261-60001; a Q1277-60090 é da linha 4500/820). A descrição diz "power supply and the IC Power Filter, connect your existing switch".
- **Fato (anúncios):** o filtro só aparece vendido **junto com a fonte**, como kit, e só nos EUA: LPS Computer (recondicionado), Partshere (a partir de US$ 139,93), Equipt (US$ 188,95 recondicionado, US$ 217,53 novo) e eBay (cerca de US$ 70). Não há venda no Brasil.
- **Dedução:** "IC" deve ser "IEC". É o **filtro de linha da entrada AC** (módulo de tomada IEC com filtro EMI), por isso a instrução de ligar a chave existente. Ele filtra ruído da rede; **não tem relação conhecida com a partida**. Conferir se o scanner já tem esse módulo na entrada AC.

## 14/dez — O que os relatos apontam e ainda não foi feito na nossa placa
Base: `research/psu/13-controller-startup-deep-dive.md` (casos C1–C10), `research/psu/11`, `research/noite-2026-12-06/07-ppq-conserto.md`. Uma busca nova em 14/dez não achou relato novo de PPQ-1003.
- **PPQ-1003D:** o único caso público é o tópico sueco (HP cc800ps): saídas ciclando, sem solução.
- **Culpados confirmados na família do FAN4803 que ainda NÃO foram verificados aqui:**
  1. **Resistores de alto valor do divisor do barramento do PFC (VFB) e da programação do VEAO, sob cola velha** (caso C1, Corsair CM6800): a cola ficou condutiva e eles mediam menos no circuito; limpar a cola resolveu. Ação: achar esses resistores perto do U5 (FAN4803), medir no circuito e fora dele, e raspar e limpar a cola amarelada.
  2. **Resistor da referência do regulador de 3,3 V que subiu de valor** (caso C4): o 3,3 V disparava na partida e a proteção desligava a fonte. Ação: medir fora da placa os resistores em volta do SVR2, do Q4 e de D21/D22 (R76, R77, R78, R85 e os do divisor do SVR2). Combina com a medição pendente do 3,3 V no CN3 na falha.
  3. **Zener de cerca de 15 V em curto intermitente** (caso C2): ele passava no teste de diodo. Ação: medir a tensão de zener do ZD8 e dos zeners do VCC sob corrente limitada (fonte de bancada com resistor), não só no teste de diodo.
  4. **FAN4803 falsificado** (relato Elektroda 2026): confirmar a procedência do que foi trocado em 11/dez.

## 14/dez — Lista de compra: Rua Vitória (Ponto da Eletrônica, Rua Vitória 119, tel. (11) 3337-2066)
| Qtd. | Peça | Para | Obs. |
|---:|---|---|---|
| 2 | **MBR3045PT** (TO-247, catodo comum, 45 V, 30 A), SKU 001959, R$ 28,80 | retificador do 3,3 V/5 V (no lugar do SBL3040PT), uma para cada fonte | no site havia 7 em estoque em 14/dez |
| 2 | Mica isolante TO-247 | montar os MBR3045PT | |
| 3 | **TL431** (TO-92), de preferência a versão A | **SHR2**, a referência do 3,3 V, que nunca foi trocada (+1 para a fonte do Vagner, +1 reserva) | conferir a pinagem do TO-92 contra a peça antiga antes de soldar |
| 1 | FSF05B60 (opcional) | no lugar do FSF05A60 | só se for revisar tudo |

**Achados de 14/dez na região do 3,3 V** (RELATO): havia cola sobre R76, R77, R78, D21, D22 e Q4, e ela foi removida; a referência do 3,3 V é o **SHR2 (TL431)**, diferente do SHR1, que foi trocado em 11/dez; o R76 lido pelas cores dá cerca de 5,1 Ω a 1 % (confirmar no multímetro); as cores do R78 e do R84 estão apagadas e é preciso medi-los. O toroide de 4 pernas (mag-amp ou indutor de dois enrolamentos) foi retirado sem foto: anotar a orientação antes de recolocar.

**14/dez, ~19h — Troca dos retificadores (RELATO do usuário):** os dois SBL3040PT foram trocados por MBR3045PT (Rua Vitória). Resultado: **nada mudou**, a falha de partida continua. Fica descartado o retificador Schottky de saída como causa.
- 14/dez ~19h20 (RELATO): o toroide de 4 pernas (o de núcleo verde-claro, sobre Q4/D21/D22, foto 17) voltou para a placa. A orientação não foi documentada.
- 14/dez (correção do usuário): o capacitor junto ao toroide vermelho (foto 17) hoje é de **1200 µF**. A foto de 8/dez mostra o antigo de 2200 µF, já trocado.
- 14/dez: checklist completo do circuito de 3,3 V em docs/pt-BR/fonte-3v3-checklist.md.
