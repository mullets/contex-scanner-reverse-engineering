# 07 — Europa do Leste e Turquia (romeno, tcheco, eslovaco, húngaro, búlgaro, sérvio/croata, grego, turco)

English version: [07-europa-leste-turco.en.md](07-europa-leste-turco.en.md)

## Resumo (pt-BR)

- **O tópico romeno do elforum foi lido inteiro (3 páginas, 2010–2013).** O esquema que o usuário "Cat6" desenhou da PPQ-1003-R4 foi postado só como imagem. O texto, porém, descreve quase toda a placa: Q3 2SK2850 (PWM), Q5 2SK1940 (PFC), 2SC4242 de partida, 2x SBL3040PT (3,3/5 V), BYQ28X200 (12 V), **AN7924 montado "invertido" para gerar os 24 V**, 2SA1020 + TL431 no 3,3 V, LM358 ("6358"), dois PC123S, BT169D e resistores de carga mínima interna (27 Ω / 51 Ω / 270 Ω). **FATO/RELATO**
- **O FAN4803 é alimentado por um enrolamento auxiliar do indutor PFC (L2)**, depois da partida pelo 2SC4242 (15 kΩ + zener 13,6 V). O datasheet diz que esse é o arranjo típico do FAN4803. O mesmo datasheet dá o UVLO: liga em 12 V (11,5–12,5) e desliga em 9,1 V. **FATO**
- **Dedução nova:** a partida pelo 2SC4242 entrega cerca de 13,0 V, só 0,5 a 1,5 V acima do UVLO. Com zener derivado, 2SC4242 fraco ou capacitores de 1 µF/4,7 µF/470 µF ruins, a fonte pode ficar na beira da partida, o que bate com o "só liga depois de replugar o J18". **NÃO VERIFICADO (dedução)**
- **A sobretensão (OVP) trava a fonte por tiristor (BT169D)** e só rearma com corte da rede AC. Limiares do datasheet: 3,6–4,3 V no 3,3 V e 5,75–6,75 V no 5 V. Os 5,5 V medidos ainda ficam abaixo do disparo. Os 2,9 V medidos ficam fora da tolerância de ±3% (3,2–3,4 V). **FATO (datasheet) + dedução**
- **Lista de capacitores do relato romeno:** um moderador mandou trocar os dois 1 µF/50 V, o 4,7 µF/50 V e o 470 µF/25 V da alimentação do CI antes de qualquer outra coisa. O autor não trocou (mediu com capacímetro e achou "bons"), não consertou e comprou outra fonte (Tailândia, 250 lei). **RELATO**
- **Equivalente: o Contex Cougar 36 usa outra fonte, a "LME BOARD 6741A-3/-4".** Num relato de 2024, um Cougar trava na inicialização com erros na placa SUC e na de câmera, com tensões OK e capacitores já trocados. **RELATO**
- **Documento HP c00264132 (software 3.0.1, a mesma versão do usuário):** "scanner not found" aparece se o JetImage estiver aberto quando a lâmpada desliga pelo agendamento. A correção é fechar o software ou voltar para um CD de recuperação anterior ao 3.0.1. O documento está em inglês, fora do idioma do meu escopo, mas não consta da lista do que já se sabe. **FATO**
- **Fontes de reposição na região:** a Mean Well eslovaca diz que a PPQ-1003D "não é mais vendida". Uma loja tcheca ainda lista a peça (919 Kč, prazo sob consulta), mas a descrição do anúncio é de outro modelo (PPQ-100D, com saídas diferentes). **Cuidado para não confundir PPQ-100D com PPQ-1003D.** **FATO**
- **Húngaro, tcheco, búlgaro, sérvio/croata, grego e turco:** nenhum tópico sobre PPQ-1003, FAN4803 em scanner, Contex ou 815mfp, nem sobre Código 10 FireWire em scanner (lista de buscas abaixo).

---

## Defeito 1: partida da fonte

### 1.1 elforum.info — tópico "FAN4803 (ML4803)", lido inteiro (páginas 1–3)

Tópico: https://www.elforum.info/topic/33851-fan4803-ml4803/ (35 respostas, de 2010-04 a 2013-12). A placa é identificada como **PPQ-1003-R4** ("scrie de 3 ori… pe condensatorul C1", isto é, está escrito 3 vezes no capacitor C1) e depois como **PPQ-1003D**. Saídas conforme postado: 3,3 V/10 A, 5 V/10 A, 12 V/2 A, 24 V/0,3 A.

O autor ("Cat6") desenhou o esquema e anexou, mas **só como imagens** ("I-am facut si schema de pe placa", fiz também o esquema da placa, 2011-05-03; a foto do circuito de partida foi postada em 2011-04-08). As imagens não são acessíveis como texto. Tudo o que vem abaixo é o que os posts dizem **em texto**.

**Primário / partida (RELATO, página 1, post de 2011-03-28 com comment id 456327 e post id 456507):**
- A partida não usa os R26/R27 do datasheet. Um único **resistor de 15 kΩ**, alimentado pela tensão retificada pulsante de 100 Hz *antes do diodo CR1*, aciona um transistor (**2SC4242**) cuja base fica num **zener de 13,6 V**. A saída do emissor vai para o **C11** (o capacitor do VCC). https://www.elforum.info/topic/33851-fan4803-ml4803/?do=findComment&comment=456327
- "2SC4242 … que alimenta o FAN4803 no início, montado em base comum" (como escrito pelo autor). **Q3 = 2SK2850** é o MOSFET de PWM que aciona o transformador principal, em single-ended. **Q5 = 2SK1940** é o MOSFET do PFC que aciona o indutor **L2**, "que pelo seu secundário alimenta o FAN4803". https://www.elforum.info/topic/33851-fan4803-ml4803/?do=findComment&comment=456507
- Depois da partida, o CI passa a ser alimentado por um enrolamento auxiliar no **indutor PFC**. O moderador "danb1974" chamou isso de "forma interessante, normalmente se usa um enrolamento dedicado do transformador principal". https://www.elforum.info/topic/33851-fan4803-ml4803/?do=findComment&comment=461279 — **Contradição (FATO):** o datasheet do FAN4803 diz "VCC is typically produced by an additional winding off the boost inductor or PFC Choke, providing a voltage that is proportional to the PFC output voltage" (o VCC normalmente vem de um enrolamento adicional no indutor boost ou choke do PFC, com tensão proporcional à saída do PFC). Então esse é o projeto de referência, não uma esquisitice. https://www.mouser.com/ds/2/308/FAN4803-1-1191942.pdf

**Secundário / realimentação (RELATO, post id 456507):**
- 2x Schottky **SBL3040PT** (30 A/40 V) para 3,3 V e 5 V; **BYQ28X200** (10 A/200 V) para 12 V. Todos no dissipador.
- **Os 24 V vêm de um AN7924** (um regulador negativo) ligado com a saída no terra e o pino de terra no +24 V.
- **O 3,3 V sai do mesmo enrolamento do 5 V**, com um **PNP 2SA1020 + TL431**. Dedução: esse par é o driver clássico de reset de mag-amp, então isso confirma o "pós-regulador mag-amp" que já está nas nossas notas. **NÃO VERIFICADO (dedução)**
- Um amplificador operacional duplo marcado "**6358**" (pinagem de LM358) aciona o LED de um **PC123S** (U3), o optoacoplador de regulação.
- Um **segundo optoacoplador** é alimentado pelos trilhos de 3,3 V e 5 V através de dois zeners (**3,6 V** e **5,4 V**). Ele só conduz quando os trilhos sobem acima desses valores, então é um sensor de OVP. https://www.elforum.info/topic/33851-fan4803-ml4803/?do=findComment&comment=456507
- No primário, o transistor desse segundo optoacoplador dispara um **tiristor BT169D**, ou seja, um desligamento com trava. https://www.elforum.info/topic/33851-fan4803-ml4803/?do=findComment&comment=459322
- **Cargas de teste embutidas:** 27 Ω no 3,3 V, 51 Ω no 5 V, 270 Ω no 12 V, todos de 2–3 W. https://www.elforum.info/topic/33851-fan4803-ml4803/?do=findComment&comment=456507 — Dedução: cerca de 0,12 A, 0,1 A e 0,044 A. Isso fica muito abaixo do mínimo de 2 A no 5 V do datasheet, então a fonte depende da placa principal do scanner para a maior parte da sua carga mínima. **NÃO VERIFICADO (dedução)**

**Medições relatadas nessa unidade (com defeito) (RELATO):**
- VCC (pino 7) **14,6 V, estável mas com muito ruído**. Nenhuma tensão no pino 6 (ILIMIT). Saídas estáveis, baixas e com ruído. https://www.elforum.info/topic/33851-fan4803-ml4803/?do=findComment&comment=459322
- Frequência do PWM medida em **33 kHz**. O autor observou que o CP-2 deveria rodar o PWM a 134 kHz. https://www.elforum.info/topic/33851-fan4803-ml4803/page/2/
- Transformador: primário com 0,6 Ω, 36 espiras, secundários em fita de cobre. O autor desenrolou e declarou que estava bom. https://www.elforum.info/topic/33851-fan4803-ml4803/?do=findComment&comment=462709

**Conselhos dados (RELATO):**
- danb1974: sem medidor de ESR, trocar todos os eletrolíticos pequenos, menos o C1. Olhar o pino 7 no osciloscópio para ver se ele oscila entre os limiares de liga/desliga do CI. Verificar se há picos no pino 6 que disparem a proteção, verificar o snubber do primário e depois a realimentação. https://www.elforum.info/topic/33851-fan4803-ml4803/?do=findComment&comment=458445
- danb1974: suspeita do capacitor de filtro do CI e do chip "funcionando em rajadas". https://www.elforum.info/topic/33851-fan4803-ml4803/?do=findComment&comment=460450
- danb1974: "Eu trocaria **os dois 1 µ/50 V e o 4µ7/50 V** antes de começar a depurar uma coisa dessas; aliás também o **470 µ/25 V**. Os dois 1 µ são os mais suspeitos se houver algo errado na alimentação do CI." https://www.elforum.info/topic/33851-fan4803-ml4803/?do=findComment&comment=461279
- danb1974: leituras de capacitância não significam nada aqui; trocar de qualquer jeito, porque o ESR pode estar 10x mais alto com capacitância normal. https://www.elforum.info/topic/33851-fan4803-ml4803/?do=findComment&comment=463245
- nostrom: verificar os capacitores de saída, os optoacopladores e o circuito de OVP. https://www.elforum.info/topic/33851-fan4803-ml4803/?do=findComment&comment=457025

**Resultado (RELATO):** não consertada. "Incrível, todas as peças verificadas… nenhuma com defeito. Fiz o esquema da placa. Desisto." https://www.elforum.info/topic/33851-fan4803-ml4803/page/2/ O autor tinha encomendado uma unidade nova da Tailândia (cerca de 2 meses, 250 lei). https://www.elforum.info/topic/33851-fan4803-ml4803/?do=findComment&comment=459862 Ele nunca trocou os eletrolíticos; só mediu com um capacímetro (comentário 462709).

**Página 3 (2013) (RELATO):** outro usuário tem uma fonte com o FAN4803 morto. Conselho: um CI morto mostra resistência muito baixa no pino de alimentação; o FAN4803 se acha no eBay (cerca de US$ 6, da China); trocar todos os eletrolíticos pequenos. A peça oferecida era "FAN4803CP1". **Dedução:** a PPQ usa o CP-2; o CP-1 roda o PWM a 67 kHz em vez de 134 kHz e **não** é substituto direto. https://www.elforum.info/topic/33851-fan4803-ml4803/page/3/

### 1.2 Como esses fatos se ligam ao nosso sintoma

- **FATO (datasheet do FAN4803):** UVLO liga em 11,5–12,5 V (típ. 12 V) e desliga em 9,1 V (histerese de 2,4–3,4 V). Corrente de partida de 150–400 µA. VCC-OVP de 15,5–16,8 V desliga o PFC. Grampo interno de 16,7–18,3 V. Pino 7 = VCC, pino 6 = ILIMIT (1,5 V), pino 5 = VDC (realimentação pelo opto). https://www.mouser.com/ds/2/308/FAN4803-1-1191942.pdf
- **FATO (datasheet da Mean Well, coluna PPQ-1003D):** 3,3 V 0–15 A, **5 V 2–15 A**, 12 V 0,2–3 A, 24 V 0–1 A. Tolerância de ±3 % no 3,3 V/5 V. Faixa de ajuste 3,14–3,63 V e 4,75–5,5 V. **OVP CH1 3,6–4,3 V, CH2 5,75–6,75 V, "shut down o/p voltage, re-power on to recover"**. Setup time de 800 ms. https://www.meanwell.com/Upload/PDF/PPQ-1003/PPQ-1003-SPEC.PDF
- **NÃO VERIFICADO (dedução) — margem de partida.** Zener de 13,6 V menos Vbe (cerca de 0,6 V) dá cerca de 13,0 V no C11. Isso fica só 0,5–1,5 V acima do limiar de liga do UVLO. Um zener que derivou para baixo, um C11 com fuga ou um caminho 2SC4242/15 kΩ fraco podem deixar o VCC rondando o limiar. Isso daria partida aleatória ou "na segunda tentativa", e dependência de temperatura, o que bate com a nota da oficina espanhola que já está na nossa lista. Medir o pino 7 ao ligar (ele chega a 12 V? faz dente de serra entre 9 e 12 V?) testaria isso diretamente.
- **NÃO VERIFICADO (dedução) — passagem de alimentação.** Depois que a fonte está rodando, o VCC vem do enrolamento auxiliar do indutor PFC. Com carga leve o ciclo de trabalho do PFC cai, e o FAN4803 também corta o PFC numa queda brusca de carga. Se os capacitores do retificador desse enrolamento (os de 1 µF/4,7 µF citados por danb1974) tiverem ESR alto, o VCC pode cair abaixo de 9,1 V logo depois da partida. Replugar o J18 muda a carga no instante em que a fonte sobe, e uma fonte ATX (sem VCC tirado de indutor PFC, com trilho de standby) não mostraria isso.
- **NÃO VERIFICADO (dedução) — trava da OVP.** A trava do BT169D se mantém até a rede AC ser cortada. Se o estado "não parte" fosse uma trava de OVP, replugar só o J18 **não** deveria liberá-la. Então o comportamento com o J18 aponta mais para um problema de partida/passagem de alimentação do que para a OVP. Os 5,5 V medidos estão abaixo do disparo mínimo de 5,75 V, e o limiar zener + LED (5,4 V + cerca de 1 V) também fica acima disso.
- **NÃO VERIFICADO (dedução) — 2,9 V no 3,3 V.** Está fora da tolerância (3,2–3,4 V), enquanto o 5 V está alto. Esse padrão combina com um ramo mag-amp/2SA1020/TL431 fraco, ou com uma malha de realimentação que força o 5 V para cima tentando levantar o 3,3 V. Vale verificar o par 2SA1020/TL431 e seus capacitores.

### 1.3 Outras regiões
- Húngaro (busca interna do hobbielektronika.hu): "PPQ-1003", "PPQ" e "815mfp" não dão resultados. "FAN4803" retorna só o tópico geral de fontes chaveadas, com uma menção sem relação à SP-200. https://www.hobbielektronika.hu/forum/index.php?sf=FAN4803
- Tcheco/eslovaco, búlgaro, sérvio/croata, grego, turco: nenhum tópico sobre PPQ-1003 ou partida de FAN4803 (ver "Buscas feitas").

---

## Defeito 2: Código 10 do FireWire

- Não achei tópico em romeno, tcheco, eslovaco, húngaro, búlgaro, sérvio/croata, grego ou turco sobre Código 10 ("cod 10", "kód 10", "10-es kód", "kod 10", "κωδικός 10") em scanner Contex/HP ou em dispositivos com TSB43AA82.
- **Fora do escopo de idioma, mas não está na lista do "já conhecido" (FATO):** documento HP c00264132, "HP Designjet cc800ps, 815mfp and 4200 Scanner – Scanner not Found Message". Vale **só para o software versão 3.0.1**: se o JetImage estiver aberto quando acontece o desligamento agendado da lâmpada, aparece "scanner not found" e é preciso reiniciar a tela sensível ao toque. Correção: sair do JetImage antes de deixar o aparelho, ou "use a previous recovery CD version (prior to 3.0.1)". https://support.hp.com/ee-en/document/c00264132 — Isso não é o Código 10, mas é uma falha de detecção específica da 3.0.1 no mesmo sistema, e a alternativa da HP (CD de recuperação mais antigo) é relevante.
- Equivalente relacionado (RELATO): em 2024, um dono de Contex Cougar 36 relata que o scanner "fica na sequência de inicialização com erros na placa SUC e na placa de câmera" depois de um longo tempo parado. Ele tinha trocado os capacitores da fonte (LME 6741A-4) e achou as tensões OK; ninguém respondeu. https://www.elforum.info/topic/120185-service-manual-contex-cougar-36/?do=findComment&comment=2207740

---

## Outros (câmera/perfil, equivalentes, fontes de peças)

**Equivalentes**
- **O Contex Cougar 36 / Cougar Tx 36 usa outra fonte: "LME BOARD 6741A-3"** (2016) e "6741A-4" (2024). O dono de 2016 tinha peças queimadas com marcações ilegíveis e resolveu comprando outra fonte. **RELATO** https://www.elforum.info/topic/120185-service-manual-contex-cougar-36/ — Então o que se descobriu sobre a PPQ-1003 pode não valer para unidades com marca Cougar, e LME 6741A é uma segunda chave de busca para unidades Cougar/Vidar Atlas. **NÃO VERIFICADO (dedução)**

**Fontes de peças (Europa Central / Turquia)**
- JDC, distribuidora eslovaca da Mean Well: PPQ-1003D "**Tento produkt sa už nepredáva**" (este produto não é mais vendido). A linha de especificação bate com a variante D (3,3 V 0–15 A, 5 V 2–15 A, 12 V 0,2–3 A, 24 V). **FATO** https://www.meanwell.sk/napajacie-zdroje/open-frame/open-frame-standard/ppq-100/show/ppq-1003d-open-frame
- A czech-meanwell.cz (MI6 s.r.o.) lista "PPQ-1003D", 919 Kč com IVA, disponibilidade "Poptat termín" (consultar prazo). **Mas a descrição é da PPQ-100D** (5 V/8 A, 24 V/2 A, 12 V/0,6 A, −12 V/0,6 A), com pinagem e saídas diferentes. Confirme a peça exata antes de comprar. **FATO** https://www.czech-meanwell.cz/meanwell/PPQ-1003D-Mean-Well-Spinany-zdroj-otevreny-ctyrhlad-d4976.htm
- A TME (site eslovaco) ainda tem uma página de produto da PPQ-1003D; o estoque não aparecia no que li. **FATO (a página existe) / estoque NÃO VERIFICADO** https://www.tme.eu/sk/details/ppq-1003d/otvorene-zdroje/mean-well/
- O anúncio da Mouser Turquia para a PPQ-1003D mostra status de ciclo de vida "Geçersiz" (inválido). **NÃO VERIFICADO (só trecho de busca)** https://www.mouser.com.tr/tr/ProductDetail/MEAN-WELL/PPQ-1003D?qs=V9a8iPeg90z%2FAhuwNVkZ8A%3D%3D
- Substituto do FAN4803CP2: um tópico no TI E2E pede uma alternativa ao FAN4803CP2 (67/134 kHz) e cita o UCC28516 como candidato, observando que ele está em LTB (última compra). **NÃO VERIFICADO (só trecho de busca)** https://e2e.ti.com/support/power-management-group/power-management/f/power-management-forum/1364547/ucc28516-alternative-to-fan4803cp2

**Erros de câmera / perfil (30/40):** nada encontrado nos meus idiomas.

---

## Buscas feitas

| # | Consulta | Idioma / site | Resultado |
|---|---|---|---|
| 1 | `site:elforum.info PPQ-1003` | RO | 0 |
| 2 | `"PPQ-1003" sursa Mean Well` | RO | só datasheets |
| 3 | `"PPQ-1003D"`, `"PPQ-1003-R4"`, `"PPQ-1003" forum` | qualquer | 0 relevantes |
| 4 | `elforum.info PPQ-1003 sursa` (WebSearch) | RO | 0 relevantes |
| 5 | `elforum mean well PPQ-1003 2SC4242 pornire` | RO | 0 relevantes |
| 6 | `elforum.info sursa Mean Well nu porneste scanner HP Designjet` | RO | tópicos genéricos do elforum |
| 7 | busca interna do elforum `?q=PPQ-1003` | RO | bloqueada (exige login) |
| 8 | `site:elforum.info "PPQ"` | RO | **tópico 33851 (FAN4803)** |
| 9 | `site:elforum.info "Mean Well" sursa nu porneste` | RO | sem relação |
| 10 | `site:elforum.info FAN4803` | RO | tópico 33851, tópico 77118 (genérico, lido), tópico de montagem de fonte chaveada |
| 11 | `site:elforum.info Contex scanner` | RO | **tópico 120185 (Cougar 36)** |
| 12 | `site:elforum.info Designjet sursa plotter`, `… scanner A0 plotter HP sursa` | RO | 0 |
| 13 | `site:elforum.info "LME" 6741A sursa` | RO | só o tópico 120185 |
| 14 | `site:elforum.info firewire cod 10 dispozitiv nu poate porni` | RO | sem relação |
| 15 | `site:forum.softpedia.com Contex scanner OR "Designjet 815"` | RO | 0 |
| 16 | `Contex skener zdroj nestartuje` | CS | só páginas oficiais da Contex |
| 17 | `site:forum.hw.cz Mean Well zdroj nenaběhne`, `site:forum.hw.cz FAN4803` | CS | 0 |
| 18 | `forum.hw.cz zdroj Mean Well nenaběhne po zapnutí PFC` (WebSearch) | CS | sem relação |
| 19 | `site:elweb.cz PPQ zdroj Mean Well` | CS | 0 |
| 20 | `velkoformátový skener Contex FireWire chyba ovladač` | CS | guias da Contex (EN) |
| 21 | `"Contex" skener "FireWire" ovladač "kód 10"` (WebSearch) | CS | sem relação |
| 22 | `"Designjet 815" skener`, `"Designjet 815" OR "Designjet 815mfp" fórum oprava skener` | CS/SK | só páginas da HP/manuais |
| 23 | `"FAN4803" zdroj nestartuje oprava` (WebSearch) | CS/SK | elektroda (PL, fora do escopo) |
| 24 | `site:hobbielektronika.hu PPQ-1003` / `FAN4803` / `Contex szkenner` | HU | FAN4803 → tópicos genéricos de fonte chaveada/ATX |
| 25 | busca interna do hobbielektronika: `PPQ-1003`, `PPQ`, `FAN4803`, `Contex`, `Designjet`, `815mfp` | HU | nenhum resultado relevante ("Nincs találat", nenhum resultado, para PPQ-1003, 815mfp) |
| 26 | `elektrotanya PPQ-1003 OR "Mean Well PPQ" schematic` | HU | 0 |
| 27 | `Contex tarayıcı arıza güç kaynağı` | TR | genérico |
| 28 | `HP Designjet 815 tarayıcı firewire hata kodu 10` | TR | páginas de códigos de erro da HP (EN) |
| 29 | `Mean Well PPQ-1003 güç kaynağı çalışmıyor` | TR | páginas da Mean Well |
| 30 | `site:donanimhaber.com Contex tarayıcı` | TR | 0 relevantes (falsos positivos com "context") |
| 31 | `site:elektroniksohbet.com FAN4803` | TR | 0 |
| 32 | `plotter tarayıcı Designjet 815mfp scanner 4200 forum` (localização TR) | TR | **HP c00264132** |
| 33 | `"FAN4803" besleme arıza forum` (WebSearch) | TR | sem relação |
| 34 | `geniş format tarayıcı Contex arıza firewire sürücü` | TR | sites de drivers |
| 35 | `Contex скенер захранване не тръгва` | BG | só páginas da Contex |
| 36 | `FAN4803 захранване не тръгва форум` | BG | tópicos genéricos de fonte de PC, datasheet do FAN4803 |
| 37 | `site:hardwarebg.com Contex скенер OR плотер Designjet 815` | BG | 0 |
| 38 | `Contex skener napajanje ne radi Designjet 815` | SR/HR | sem relação |
| 39 | `"FAN4803" napajanje ne pali forum` (WebSearch) | SR/HR/SL | pcekspert (PC, sem relação, lido) |
| 40 | `site:hlektronika.gr FAN4803 OR "Mean Well" τροφοδοτικό δεν ξεκινάει` | EL | sem relação |
| 41 | `Contex σαρωτής plotter HP Designjet 815 επισκευή` | EL | só páginas da HP |
| 42 | `site:insomnia.gr Contex scanner OR σαρωτής Contex` | EL | só lista de preços |
| 43 | `"PPQ1003" OR "PPQ-1003D" OR "PPQ-1003-R4"` + palavras regionais para fonte | vários | anúncios de distribuidores (CZ/SK/TR) |
| 44 | `Q1278-60072 OR Q1278-60015 OR "Contex GB67M"` | qualquer | 0 |
| 45 | `WIDEsystem Contex driver FireWire "cod 10" OR "kód 10" OR "kod 10" OR "10-es kód"` | vários | 0 |

Páginas abertas: elforum tópico 33851 p. 1–3, tópico 120185, tópico 77118; PDF de especificação da Mean Well PPQ-1003; datasheet do FAN4803 (Mouser, pp. 1–4); HP c00264132; meanwell.sk PPQ-1003D; czech-meanwell.cz PPQ-1003D; TME (sk) PPQ-1003D; busca interna do hobbielektronika (6 consultas); tópico do pcekspert (resumo).

## Não encontrado

- **A imagem do esquema** desenhado por "Cat6" no elforum (anexos ilegíveis; a busca do fórum exige login). A descrição em texto da seção 1.1 é tudo o que estava disponível.
- Qualquer outro tópico de conserto da PPQ-1003 / PPQ-1003D / PPQ-1003-R4 em RO, CS, SK, HU, BG, SR/HR, EL ou TR.
- Qualquer tópico nesses idiomas sobre HP Designjet 815mfp / cc800ps / Scanner 4200, ou sobre Código 10 FireWire em Contex Chameleon/Cougar, TSB43AA82, IMDB01 ou SUCF01.
- Qualquer página com os part numbers HP Q1278-60072 / Q1278-60015 nesses idiomas.
- Qualquer coisa sobre os erros 30/40 de câmera/perfil de luz nesses idiomas.
- forum.hw.cz e elweb.cz: nenhum resultado pela busca externa, e a busca interna deles não foi acessível de forma útil.
