# Fonte PPQ-1003D — checklist do circuito de 3,3 V (mag-amp)

14/dez/2026. Não existe esquema oficial: as funções abaixo são **DEDUÇÃO** pela posição na placa (foto 17-IMG_5915) e pelo relato da placa irmã PPQ-1003-R4 (research/psu/14, linha da tabela "Placa irmã"). Os valores "esperados" só são FATO onde está escrito.

Segurança: fonte desligada da tomada, C5 abaixo de 1 V antes de tocar.
Método: medir primeiro no circuito. Se o valor medido for **maior** que o marcado, a peça está ruim com certeza. Se for menor, soltar uma perna e medir de novo.
Referência: os mesmos pontos na fonte do Vagner. As duas falham igual, então a comparação só pega diferenças entre elas, não um defeito que as duas tenham.

| Peça | Função provável | Valor esperado | Como checar |
|---|---|---|---|
| Toroide verde (4 pernas) | Reator do mag-amp ou indutor de saída do 3,3 V | Enrolamentos com décimos de ohm | Continuidade de cada enrolamento; sem continuidade entre enrolamentos diferentes |
| SHR2 | TL431, amplificador de erro do 3,3 V | Trocado em 14/dez (FATO) | — |
| Q4 | PNP 2SA1020, fonte da corrente de reset (FATO: trocado em 11/dez) | — | Teste de diodo: B-E e B-C ~0,6 V; C-E aberto |
| D21, D22 | Diodo de reset em série e diodo de proteção | Direta 0,5–0,7 V; reversa aberta | Teste de diodo com uma perna solta. Ler a marcação (1N4148? zener?) |
| R76 | Resistor do Q4 (emissor ou base) | ~5,1 Ω pelas cores (confirmar) | Ohmímetro |
| R77, R78 | Polarização entre TL431 e Q4 | Ler as cores; R78 está apagado | Ohmímetro com uma perna solta |
| R81, R82, R83 + SVR2 | Divisor que define o 3,3 V no pino de referência do TL431 (2,5 V) | Para 3,3 V: resistência de cima ≈ 0,32 × a de baixo | Medir cada um; SVR2: medir as pontas e ver se o cursor varia sem saltos |
| C52 | Compensação do TL431 | Ler a marcação | Capacímetro/ESR fora da placa |
| R85, D24 | Caminho da proteção (OVP) ou da pré-carga: função a confirmar | Ler as cores e a marcação | Ohmímetro e teste de diodo |
| Resistor de potência em pé, junto ao CN3 | **Pré-carga do 3,3 V** (na placa irmã: 27 Ω sobre o 3,3 V) | Ler as cores | **Prioritário.** Se estiver aberto ou alto, o mag-amp fica sem carga mínima e o 3,3 V sobe demais em vazio (medimos 3,84 V de pico sem carga) |
| R84 | Não aparece na foto 17; cores apagadas | — | Localizar e medir |
| C44, C49, C51 | Saída 3,3 V/5 V, 1200 µF | Novos (FATO) | — |

## Teste novo proposto (14/dez): carga fictícia no 3,3 V
Base: ST AN1007 (mag-amp com carga leve sobe e dá sobretensão na partida) + nossas medições (3,84 V de pico em vazio; o 3,3 V da ATX resolve).
Ligar um resistor de **10 Ω / 5 W** (fio, cerâmico) entre o 3,3 V e o COM, na saída da fonte (CN3: usar a serigrafia "3.3V" e "G" ao lado do conector; ver correção abaixo). Corrente ≈ 0,33 A, dissipação ≈ 1,1 W (aquece, não encostar). Com o scanner ligado normal, testar a partida a frio várias vezes.
- Se passar a ligar de primeira: a causa é carga mínima insuficiente no 3,3 V (resistor de pré-carga da placa aberto/alterado, ou característica do projeto com esta carga). Solução: medir/trocar a pré-carga da placa ou deixar o resistor externo.
- Se não mudar: a carga mínima fica descartada; seguir com as medições da tabela.
Não foi testado antes (conferido no registro).

## Medida rápida das pré-cargas, sem desmontar (14/dez)
FATO (RELATO do Cat6, research/psu/11, tabela D1): a placa PPQ-1003-R4 tem resistores de carga fixa de **27 Ω no 3,3 V, 51 Ω no 5 V e 270 Ω no 12 V** (2–3 W cada).
Com a fonte fora da tomada, C5 descarregado e o J18 desconectado, medir com o ohmímetro nos pinos de saída (ponta vermelha no positivo, esperar a leitura estabilizar enquanto os capacitores carregam):
- 3,3 V × G (CN3): esperado **um pouco abaixo de 27 Ω**.
- 5V × G (CN2): um pouco abaixo de 51 Ω.
- V3 (12 V) × G (CN2): um pouco abaixo de 270 Ω.
Se o 3,3 V der muito acima de 27 Ω (centenas de Ω ou kΩ), a pré-carga está aberta: é o defeito. Fazer o mesmo na fonte do Vagner para comparar.

## CORREÇÃO da numeração dos pinos (14/dez, 21h45)
FATO (manual Contex FSG/MTM/001, §3.3.2 e Fig. 3-1): CN3 pinos **6–8 = 3,3 V** e **1–5 = GND**; CN2 pinos **3–5 = 5 V**, **pino 2 = 12 V (V3)**, **pino 1 = 24 V (V4)**. É a numeração inversa da que usamos antes (datasheet/repo: CN3 1–3 = 3,3 V; CN2 1–3 = 5 V, 4 = 12 V, 5 = 24 V). Para não errar, **guiar-se pela serigrafia da placa ao lado dos conectores** ("3.3V", "G", "5V", "V3", "V4"), nunca pelo número do pino.

## Referência de mesma topologia: fonte ATX 300 W (smpspowersupply.com), bloco "MAGAMP REGULATOR FOR 3.3V" (14/dez)
Arquivo enviado pelo usuário; NÃO publicado no repositório (material de terceiros). Valores lidos por mim na imagem (FATO para aquela fonte, DEDUÇÃO o paralelo com a PPQ):

| Função | ATX (valor lido) | PPQ-1003-R4 (correspondente provável) |
|---|---|---|
| Transistor PNP de reset | Q7 2SA1273 | Q4 2SA1020 (já trocado) |
| Resistor de emissor | R33 1 Ω | R76 (~5,1 Ω pelas cores) |
| Base-emissor do PNP | R34 1 kΩ | R77 ou R78 |
| Base ← amplificador de erro | RC 33 Ω | R77 ou R78 |
| Diodos de reset (rápidos) | D18, D28, D27 = PR1003 (1 A, recuperação rápida) | D21, D22 — conferir marcação: devem ser rápidos (FR10x/PR100x/UF400x), não 1N400x |
| Referência + divisor | FB2/VREF2, R29 18 k 2 %, R35 96 k 2 %, R32 10 Ω | SHR2 (TL431) + R81/R82/R83 + SVR2 |
| Compensação | C28 1 µF | C52 |
| Snubber do retificador | R18/R19 10 Ω + C11/C12 2,2 nF, em cada metade | procurar resistor ~10 Ω + capacitor ~2,2 nF junto do retificador do 3,3 V; conferir |
| Retificador | Q11 SBL3040PT | SBL3040PT (trocado por MBR3045PT) |
| **Carga mínima no 3,3 V** | **R20 6,2 Ω 2 W (~0,53 A)** | **27 Ω (~0,12 A), segundo o Cat6** |

DEDUÇÃO: a ATX põe uma carga mínima ~4× maior no 3,3 V que a PPQ. Reforça o teste do resistor externo de 10 Ω / 5 W entre "3.3V" e "G".

## Referência MAIS PRÓXIMA: ATX 250 W com PFC + forward (Vladimir Davydov / smpspowersupply), bloco "MAGAMP REGULATOR for 3.3V OUTPUT" (14/dez 22h)
Arquivo enviado pelo usuário; NÃO publicado (material de terceiros). Mesma topologia da PPQ: PFC + forward de 1 chave + mag-amp único com TL431 discreto. Valores lidos na imagem:

| Função | Ref. ATX-PFC (lido) | PPQ-1003-R4 (correspondente provável — DEDUÇÃO) |
|---|---|---|
| Reator mag-amp | L301 (5 espiras) | toroide verde |
| PNP de reset | Q301 A673AC | Q4 2SA1020 |
| Resistor de emissor | R303 10 Ω | R76 (~5,1 Ω) |
| Base-emissor | R304 390 Ω | R77 ou R78 |
| Compensação TL431 | R305 12 kΩ + C304 1 µF (105) | R7x + **C52** |
| Referência | IC301 TL431 | SHR2 |
| Divisor | R308 560 Ω (cima), R309 2 kΩ + VR301 500 Ω + R310 2,2 kΩ (baixo), C305 100 nF, R307/R311 10 Ω | R81/R82/R83 + SVR2 |
| Diodos do circuito de reset | D301–D304 = 1N4148 (rápidos); Q302 2SB647 auxiliar com R315 390 Ω | D21, D22 (conferir se são rápidos) |
| Snubber do retificador | R301 10 Ω + C301/C307 3,3 nF | procurar na placa |
| **Carga mínima 3,3 V** | **R302 27 Ω** + C306 1 µF | **27 Ω** (mesmo valor!) |
| Saída | C302/C303 3300 µF 10 V, L303 | 1200 µF ×3 |

DEDUÇÕES:
- A carga mínima de 27 Ω é o valor de projeto normal para este tipo de circuito; o resistor externo de 10 Ω segue útil como teste, mas a expectativa baixa. O principal é confirmar que o 27 Ω da placa não está aberto.
- **C52 é forte suspeito**: na referência, o capacitor de compensação do TL431 é 1 µF. Se na PPQ for um eletrolítico pequeno (1 µF/50 V) e não estiver entre os trocados, um C52 seco deixa o laço lento na partida → sobretensão/atraso do 3,3 V. Conferir se foi trocado; se não, trocar.
- D21/D22 devem ser rápidos (tipo 1N4148), como na referência.

## Mais referências (14/dez 22h10)
- onsemi, "Inside the Power Supply" (C. Mullett), slides 63–64: circuito de reset típico com TLV431 e valores R1 24 Ω, R2 620 Ω, R3 1,3 kΩ, R4 2,05 kΩ, R5 1,25 kΩ (unidades de R1/R2 inferidas); CR8 leva a corrente de reset ao reator; **CR9 impede o transistor de reset de saturar quando CR8 não conduz**; um resistor é colocado "para deixar o circuito menos dependente das características do transistor". https://www.onsemi.com/site/pdf/inside_the_power_supply.pdf
  DEDUÇÃO: na PPQ, D21 e D22 provavelmente fazem os papéis de CR8 e CR9. Se CR9 (anti-saturação) falhar aberto, o PNP satura e o reset fica errado; um diodo com fuga muda o reset.
- smpspowersupply.com/atx-power-supply.html: ATX 450 W, forward de 2 chaves + PFC, 3,3 V por mag-amp L8 + Q15 + D14 + shunt M9. Esquema em https://www.smpspowersupply.com/powersupply_schematic.gif (bloqueado para nós; o usuário pode baixar).
- ATX 450 W (powersupply_schematic.gif, enviado pelo usuário, não publicado): só designadores, **sem valores**. Estrutura do 3,3 V: reator L8; diodos D14 (reator → circuito de reset) e D22 (para o terra), o mesmo par da PPQ (D21/D22); PNP Q15 com D40/D41 na base (proteção/anti-saturação) e R143/R115/R116/R117; shunt M9 (TL431) "3.3V error amp" com C50/C51 de compensação; **o PNP é alimentado pelo +12 V (+12V1)**, não pelo próprio 3,3 V.
  Checagem nova (DEDUÇÃO): descobrir, por continuidade com a fonte desligada, de onde vem a alimentação do emissor do Q4 (via R76): do 3,3 V, do 5 V ou do 12 V. Se vier de um trilho que sobe atrasado, o controle do 3,3 V só "acorda" depois.
- 14/dez 22h15: mais fontes de referência — (1) TI UC3838/UC3838A, controlador dedicado de mag-amp: fonte de corrente de reset de 100 mA, referência 2,5 V; o datasheet traz aplicação típica (12 V/4 A, 50 kHz) com rede de reset (valores visíveis no trecho: 5 kΩ, 1 kΩ, 20 Ω). https://www.mouser.com/catalog/specsheets/uc3838a.pdf  (2) Esquema levantado + lista de peças da Delta DPS-200PB-185A (fonte ATX com mag-amp) no fórum Badcaps, tópico 82952 — anexos exigem login no Badcaps.

## Agente 4 (14/dez 22h15): mecanismos de partida — testes NOVOS sugeridos (conferido: não constam no registro)
- **Inversão de ordem:** PPQ alimenta tudo e o 3,3 V da ATX é ligado alguns segundos DEPOIS. Se falhar → o problema é sequência (3,3 V atrasado em relação ao 5 V), não a qualidade do 3,3 V. Se ligar → é a forma/valor do 3,3 V da PPQ.
- **Retroalimentação:** com a PPQ, desconectar só o 3,3 V da placa e medir o trilho de 3,3 V do lado da placa com o 5 V ligado. Acima de ~0,5 V = a placa está sendo alimentada "por trás" pelo 5 V (diodos de proteção dos chips), o que atrapalha o reset interno.
- **Somador para o DSO152 (1 canal):** 3,3 V → 10 kΩ e 5 V → 20 kΩ no mesmo nó, 10 kΩ do nó ao GND; disparo único mostra dois degraus = ordem e atraso entre 5 V e 3,3 V.
- Fontes citadas: ADI "supervisors in multivoltage systems"; Magnetics Inc SR-6 (corridas na partida em mag-amp); US5521808 (mag-amp satura nos 1os ciclos → sobretensão); ST AN1007; Xilinx XAPP450 (FPGA precisa de rampa monotônica e corrente de surto); TI SLAA689 (retroalimentação por ESD); flash AM29LV160 opera 2,7–3,6 V, máx. absoluto 4,0 V.

## Agente 3 (14/dez 22h35): mais 4 esquemas COM valores (elmedtech.com, só links; nada publicado)
- Colors-IT 600T (PFC + forward 2 chaves, o mais parecido): PNP 2SB772, emissor 4,7 Ω; base 100 Ω ao TL431, 330 Ω catodo→3,3 V; compensação 100 nF + 1 kΩ (K–REF) e 100 nF + 1 kΩ (REF–sense); divisor 910 Ω/2,7 kΩ; diodos de reset FR104; snubber 4,7 Ω + 1 nF; carga fixa 200 Ω; saída 4700 + 3300 µF/10 V. https://elmedtech.com/schematics/power/comp/atx/Nuitek-colors_it-600t.pdf
- Sirtec HPC-360-302DF (SG6105): PNP 2SB772, emissor 1 Ω; base 1 kΩ B–E, 100 Ω ao FB2, 1 µF base→GND; compensação 0,47 µF; diodos FR103; snubber 10 Ω + 2,2 nF; carga 7,5 Ω 3 W (leitura incerta). https://elmedtech.com/schematics/power/comp/atx/Sirtec_hpc-360-302df.pdf
- Microlab 400 W (TL431): PNP 2SA928A sem resistor de emissor; base 10 Ω ao catodo, 100 Ω catodo→3,3 V; compensação 4,7 µF K–REF; diodos 1N4148 + 39 Ω; carga fixa 10 Ω. https://elmedtech.com/schematics/power/comp/atx/microlab_400w.pdf
- Colors-IT 400U: PNP 2SA733, emissor 4,7 Ω; 1 kΩ B–E; 39 Ω ao FB2; compensação 2,7 kΩ + 100 nF; diodo FR104 + 27 Ω; snubber 4,7 Ω + 10 nF. https://elmedtech.com/schematics/power/comp/atx/Nuitek-colors_it-400u.pdf

**Faixas típicas (FATO, de 6 esquemas):** resistor de emissor 0–10 Ω (R76 ~5,1 Ω ok); compensação do TL431 0,1–4,7 µF (mais comum 0,47–1 µF); diodos de reset SEMPRE rápidos (FR10x, PR100x, 1N4148, UF), às vezes com 27–39 Ω em série; snubber 4,7–10 Ω com 1–10 nF; carga fixa no 3,3 V 10–200 Ω (27 Ω da PPQ dentro da faixa); saída 1000–4700 µF low-ESR.
Outros esquemas só em imagem no índice https://elmedtech.com/schematics/power/comp.html (Delta DPS-200PB-59 forward; AcBel API4PC01 400 W e atx-300p4-pfc com PFC; FSP145-60SP) — abrir no navegador se precisar.

## Fotos de 14/dez 22h30 (hardware/photos/2026-12-14_fonte-regiao-3v3) — leitura
- FATO (foto): o lugar do **C52** (símbolo de capacitor entre R82 e R81, junto do CN3) está **vazio**, nas fotos de 14/dez e também na de 8/dez. DEDUÇÃO: provavelmente não montado de fábrica (footprint opcional). O capacitor de compensação real deve ser o **componente verde** ao lado (designador escondido, começa com "C5…").
- FATO (foto): resistor grande em pé, entre o CN3 ("3.3V") e o toroide — candidato à **carga fixa de 27 Ω**. Cores parecem vermelho-violeta-preto, mas a foto não permite confirmar.
- FATO (foto): ainda há um **bloco grande de cola antiga** sob o toroide verde, encostando na região de Q4/D21. DEDUÇÃO: o nó de reset é de alta impedância; cola envelhecida que conduz um pouco cria fuga justamente aí (culpado clássico nas fontes da família FAN4803). Remover.
- D22 tem corpo de vidro vinho/marrom (tipo não legível); o corpo do D21 fica escondido sob o Q4. Ler a marcação dos dois, do componente verde e da peça retangular branca ao lado do SVR2.

## Fotos de 14/dez 22h40 (IMG_6226–6233, mesma pasta) — leitura
- FATO (foto): o **componente verde** ao lado do SVR2/R81/R83 é uma peça **verde de corpo mergulhado, achatada, de 2 terminais**, igual ao **C56** do lado do 5 V/12 V (IMG_6232, perto do D23/R80). DEDUÇÃO: é um **capacitor de filme (poliéster)**; o designador fica escondido sob ele (C5x). Capacitor de filme quase não seca, então é suspeito **menor** que um eletrolítico; mesmo assim, ler o valor impresso (ex.: 104 = 0,1 µF, 474 = 0,47 µF) e medir no capacímetro fora da placa. O C52 continua vazio.
- FATO (foto): o núcleo do toroide "verde" é **bicolor, verde em cima e azul embaixo**. DEDUÇÃO (a confirmar): é o código de cor do pó de ferro Micrometals mistura -52, material típico de **indutor de saída**, não de reator de mag-amp (que costuma ser núcleo pequeno de ferrite/amorfo de laço quadrado). Com 4 pernas (2 enrolamentos), deve ser indutor acoplado/filtro de saída. **Corrige a descrição anterior** de que esse toroide é o reator do mag-amp. O reator real ainda precisa ser localizado (provável: núcleo pequeno junto ao retificador do 3,3 V, possivelmente sob a cola).
- FATO (foto): nas fotos com fundo de madeira (IMG_6227–6231) há capacitores de **2200 µF 16 V** junto ao toroide verde e não há cola sob o toroide; nas de fundo cinza (IMG_6220–6226, 6233) há o bloco de cola. RELATO (usuário, 22h45): as de fundo de madeira são **fotos antigas** da mesma fonte, de antes da troca para 1200 µF e da limpeza; as de fundo cinza são as atuais.
- FATO (IMG_6233): cola escura cobria Q4/D21/D22 antes da limpeza de hoje.
- RELATO (usuário, 22h49): debaixo da cola/do toroide verde há **2 anéis de metal**. DEDUÇÃO (a confirmar com foto): candidatos a **reator do mag-amp do 3,3 V** (núcleo de fita/amorfo, às vezes em caixa metálica) e/ou **contas supressoras ("spike killer")** nos terminais do retificador. Fotografar antes de mexer; não retirar sem anotar a orientação.
- RELATO (usuário, 22h50): os "2 anéis" são **2 pedacinhos de cobre** (provavelmente os jumpers de fio em U vistos perto do C49 na IMG_6222), não núcleos. O reator do mag-amp continua não localizado: procurar núcleo pequeno junto ao retificador do 3,3 V (MBR3045PT), inclusive perto do dissipador.
