# 24 — Teoria da partida: por que o scanner só liga reconectando o conector

Noite de 5→6/dez/2026. Só leitura e pesquisa. Nada foi medido na unidade da CAMP.
Base lida antes: `research/psu/` (README, 07, 08, 13, 14), `design/psu-v2/01-requirements.md`, relatórios 07, 13, 16 e 20 desta pasta, `analysis/links/05` e `06`, `analysis/pt-BR-raw/componentes.md`, `docs/pt-BR/hp815mfp-registro-de-testes.md`.
Não repito o que esses arquivos já explicam; cito onde está.

Rótulos: **FATO** = lido na fonte citada. **DEDUÇÃO** = raciocínio meu. **NÃO VERIFICADO** = não consegui confirmar.

## Resumo

1. A explicação mais simples que cobre os dois scanners: a placa controladora (SUC no 815mfp, SUF no Hawk) precisa de uma **subida de tensão rápida e limpa** para sair bem do reset. Reconectar o conector com a fonte já ligada dá essa subida; a fonte ATX também; a PPQ (50 ms, sem garantia de forma) às vezes não.
2. Isso é dedução apoiada em datasheets (ATX exige subida de 0,1–20 ms sem degrau; CPLD e FPGAs Altera exigem subida monotônica; RC de reset falha com subida lenta), não está medido. Carga mínima, contato ruim (boletim FSF/TSB/002) e ordem 3,3/5 V continuam possíveis.
3. As FPGAs (FLEX, APEX) são **suspeitas fracas**: o firmware as recarrega e avisa se falhar. O que trava sem aviso é a CPU 386EX, o seu reset e o CPLD não volátil.
4. Um teste separa quase tudo: **relé que liga o J18 2 s depois da fonte**, sem mexer no conector. Se o scanner partir sempre assim, a causa é a forma da subida, não o contato. O mesmo relé já é a correção barata (~R$ 50–80).
5. No Hawk, saber **qual conector** é reencaixado aponta qual trilho o circuito de reset vigia (3,3 V da LMF ou 5,3 V da fonte).

---

## Achados

### A. O que já se sabe do sintoma (FATO, arquivos do repositório)

| Fato | Fonte |
|---|---|
| Partida falha com a PPQ: +5 = 4,95 V presente, painel apagado. Partida boa: +5 = 5,03 V | `docs/pt-BR/hp815mfp-registro-de-testes.md`, linhas 1-2 |
| Com fonte ATX parte de primeira, mesmo com +5 = 4,65 V e +3 = 3,16 V (abaixo do manual) | idem, linha 3 |
| Reencaixar o J18 várias vezes faz partir | idem, linha 5 |
| Duas placas principais testadas; fonte já recapada em parte por técnico, sem efeito | idem, linha 16 |
| PPQ-1003D: liga em 800 ms, subida de 50 ms, carga mínima 2 A no 5 V, sem linha de power-good, 3,3 V por mag-amp | `research/psu/README.md`; `research/psu/07` |
| Firmware sem watchdog: CPU que sai mal do reset fica parada até desligar | `analysis/links/05`, seção 2.4; `design/psu-v2/01-requirements.md`, seção 6 |
| FLEX e APEX são carregados pelo firmware a cada partida, com 3 tentativas e erro informado | `analysis/links/05`, linhas 188-214 |
| Gerador do RESET não identificado (IC57, IC12, IC73 ou CPLD) | `analysis/pt-BR-raw/componentes.md`, linha 81 |
| O +5 da CPU é o 5V_CAM menos ~0,24 V, provável diodo Schottky em série | `analysis/pt-BR-raw/componentes.md`, linha 53 |
| A placa de interface recebe 3,3 V direto da fonte, por cabo próprio | `design/psu-v2/01-requirements.md`, tabela da seção 3 |
| Hawk G36: fonte "SMPS tipo 2" com 5,3/12,5/24 V; o 3,3 V vem da placa LMF; mesmo sintoma | relatórios 13 (B3) e 16 |
| Boletim Contex FSF/TSB/002 (2003, família anterior, outra fonte): solda do conector de saída P2 trinca por crimpagem frouxa; dá tensão instável | relatório 13 (B2); https://archive.org/details/manualzilla-id-7248958 |

### B. O que os datasheets e notas de aplicação dizem

**B1. Fonte ATX: forma da subida é exigida (FATO)**
- O guia ATX exige subida de 10 % ao nominal entre 0,2 ms e 20 ms (0,1 ms nas versões antigas). Exige também uma rampa "suave e contínua", com inclinação mínima de Vnominal/20 por ms em todo o trecho. https://xdevs.com/doc/Standards/ATX/ATX12V_Power_Supply_Design_Guide_Rev1.1.pdf (seção 3.3.5); versão atual: https://edc.intel.com/content/www/us/en/design/products-and-solutions/processors-and-chipsets/alder-lake-s/atx12vo-12v-only-desktop-power-supply-design-guide/2.0/rise-time-required/
- O guia ATX exige que o 12 V e o 5 V fiquem **sempre iguais ou acima do 3,3 V** na partida e em operação (seção 3.2.10). https://xdevs.com/doc/Standards/ATX/ATX12V_Power_Supply_Design_Guide_Rev1.1.pdf ; https://edc.intel.com/content/www/us/en/design/ipla/software-development-platforms/client/platforms/alder-lake-desktop/atx-version-3-0-multi-rail-desktop-platform-power-supply-design-guide/2.0/-5v-dc-3-3v-dc-power-sequencing-required/
- A PPQ-1003D só promete "50 ms de subida". Não promete forma, ordem dos trilhos nem power-good (FATO, `research/psu/07`, seção 1; `design/psu-v2/01`, seção 6).

**B2. Intel386 EX (FATO, datasheet 272420, cópia Rochester)** — https://datasheet.octopart.com/FA80386EXTC33-Rochester-Electronics-datasheet-181209561.pdf
- RESET é entrada Schmitt ("ST" na tabela de pinos).
- Versão de 5 V: o nível alto válido do RESET é **VCC − 0,8 V** (4,2 V com VCC = 5 V). As entradas comuns aceitam 2,0 V. Ou seja, o RESET pede nível CMOS, não TTL.
- Tensão em qualquer pino: no máximo **VCC + 0,5 V**. Sinal de 3,3 V chegando à CPU enquanto o +5 dela ainda está abaixo de ~2,8 V passa do limite.
- Corrente da CPU segurada em reset: até 250 mA a 25 MHz.
- O manual pede RESET alto por pelo menos 16 ciclos de CLK2 (já em `analysis/links/05`).

**B3. Reset feito com resistor e capacitor (RC) falha com subida lenta (FATO)**
- Analog Devices: com subida lenta, a tensão do capacitor de reset acompanha o VCC e o processador pode sair do reset antes de o VCC estar na faixa. Um RC lento também dá borda lenta na entrada de reset, com risco de estado indefinido. Supervisores dedicados resolvem. https://www.analog.com/en/resources/technical-articles/keep-the-product-working8212microprocessor-supervisors-offer-big-insurance-in-small-packages.html
- ST AN1772: "Slow VCC slew rate gives shorter Reset delay" (subida lenta encurta o reset). https://www.st.com/resource/en/application_note/an1772-how-to-control-powerupreset-and-monitor-the-voltage-in-microprocessor-systems-using-st-reset-circuits-stmicroelectronics.pdf
- Analog Devices: limiares de POR variam 20 % ou mais entre peças; a mesma rampa pode funcionar numa unidade e falhar noutra; carga residual acima do limiar inferior impede um reset correto (já em `research/psu/07`, seção 4).

**B4. Lógica Altera (FATO)**
- FLEX 6000 e APEX 20KE: VCC deve subir em no máximo 100 ms e de forma monotônica; qualquer ordem VCCINT/VCCIO é aceita; aceitam sinais antes de serem alimentados (já em `research/psu/08`, seção 1).
- Se o VCC "começa a falhar", a FPGA para e só volta reconfigurada. Em configuração passiva, quem reconfigura é o processador (AN 116, já em `research/psu/08`, seção 1.3).
- MAX 7000 (CPLD não volátil da Altera, família provável do IC4/IC36, NÃO VERIFICADO): "VCC must rise monotonically" (nota 4 das condições de operação). https://edg.uchicago.edu/~bogdan/l1aux/doc/parts/m7000.pdf

**B5. Alimentação reversa por pinos de E/S (FATO)**
- SRAM ISSI de 3,3 V (família da placa, IS61LV5128 e IS63LV1024): tensão em qualquer terminal de −0,5 V até VDD + 0,5 V. Exemplo da mesma família: https://www.issi.com/WW/pdf/61-64WV51216EDBLL.pdf (o datasheet exato das peças da placa não foi lido: NÃO VERIFICADO).
- Lógica LCX: entradas e saídas em alta impedância quando desligadas; aceita inserção a quente. https://www.mouser.com/datasheet/2/149/74LCX245-21038.pdf
- Analog Devices: sinal presente num CI sem alimentação liga as estruturas de proteção e pode alimentar o CI pelos pinos (já em `research/psu/07`, seção 6).
- Inserção a quente: a indutância do cabo com os capacitores da placa gera pico e oscilação (TI SLUAAL8, já em `research/psu/07`, seção 6).

**B6. Mag-amp do 3,3 V na partida (FATO, já em `research/psu/14`, seção 2.4)**
- Até o amplificador de erro do mag-amp estar alimentado, o núcleo não recebe reset e deixa passar o pulso inteiro: sobressinal na partida, pior com pouca carga (ST AN1007; patente Alcatel US 5,521,808).

### C. As hipóteses, uma a uma

Para cada uma: mecanismo, o que ela prevê, e se bate com os quatro fatos-chave: (1) PPQ falha às vezes; (2) ATX liga sempre; (3) reencaixar com a fonte ligada faz ligar; (4) o Hawk, com outra fonte, faz o mesmo.

**H1. Subida lenta + reset por RC (ou supervisor fraco)** — favorita
- Mecanismo (DEDUÇÃO, com B2 e B3): se o RESET vem de um RC, a subida de 50 ms da PPQ encurta ou apaga o pulso de reset. O RESET do 386EX é ativo em alto e precisa de VCC − 0,8 V. Sem watchdog, a CPU fica parada e o painel apagado.
- Conta ilustrativa (minha; o circuito real é desconhecido). Num RC "capacitor do VCC para o RESET, resistor para o terra" (o jeito usual de fazer reset ativo em alto), o pico do RESET numa rampa linear de duração T é V·(τ/T)·(1 − e^(−T/τ)):

| Constante τ do RC | Subida 1 ms (reencaixe) | Subida 10 ms (ATX típica) | Subida 50 ms (PPQ) |
|---|---|---|---|
| 10 ms | 4,76 V (passa de 4,2 V) | 3,16 V (não passa) | 0,99 V (não passa) |
| 50 ms | 4,95 V (passa) | 4,53 V (passa) | 3,16 V (não passa) |

- Bate com os 4 fatos: sim. Reencaixe e ATX dão borda rápida; a PPQ, lenta. No Hawk, a fonte é outra, mas também de quadro aberto e sem power-good (DEDUÇÃO).
- "Às vezes várias vezes": o reencaixe à mão faz o contato bater várias vezes em poucos ms. Algumas vezes a borda sai limpa, outras não (DEDUÇÃO).
- Envelhecimento: se o capacitor do RC é eletrolítico ou de tântalo, ele perde capacitância com os anos; τ cai e a margem some. As duas placas SUC têm a mesma idade (DEDUÇÃO, NÃO VERIFICADO: o tipo do capacitor é desconhecido).
- Contra: se o IC57 for um supervisor de verdade, ele tolera subida lenta por projeto, e H1 enfraquece. Detalhe: um supervisor de 4,63 V no +5 ficaria no limite com a ATX (+5 = 4,65 V), e a ATX liga sempre. Então, se houver supervisor no +5, o limiar dele é mais baixo, ou ele vigia outro trilho (DEDUÇÃO).

**H2. Subida com degrau ou soluço (não monotônica)**
- Mecanismo: degrau no 3,3 V do mag-amp (B6), capacitores de saída velhos ou partida em soluço do primário (relatório 07, seção C). O CPLD (B4) e qualquer POR interno podem ficar num estado errado; se o CPLD gera o RESET ou decodifica a flash, a CPU não parte.
- Bate com 1, 2 e 3. Para o 4, só se a fonte do Hawk também tiver subida ruim (NÃO VERIFICADO).
- As FPGAs também exigem rampa monotônica, mas o firmware as recarrega (ver H6). O que importa aqui é o CPLD não volátil e a CPU.

**H3. Carga mínima (5 V abaixo de 2 A com a placa em reset)**
- Mecanismo: já explicado em `research/psu/14` (3,3 V perde folga; sobressinal do mag-amp).
- Bate com 1 e 3 (no reencaixe, os capacitores da placa puxam corrente grande por um instante; `research/psu/07`, seção 3). Bate com 2 (a ATX não depende de 2 A). **Não explica o Hawk** (fonte de outro modelo, sem mag-amp de 3,3 V). Pode existir junto com H1.

**H4. Ordem 3,3 V / 5 V e alimentação reversa pelos pinos**
- Mecanismo (DEDUÇÃO, com B1, B2 e B5): na PPQ, o mag-amp pode deixar o 3,3 V subir rápido demais no começo (B6). O +5 da CPU fica sempre ~0,24 V abaixo do 5V_CAM (diodo). Durante a rampa, o 3,3 V pode passar do +5. Aí as saídas de 3,3 V que chegam à CPU passam do limite VCC + 0,5 V e alimentam a CPU pelos pinos. A CPU fica "meio ligada" antes do reset.
- A ATX garante 5 V ≥ 3,3 V (B1). Isso bate com 2.
- No reencaixe, 3,3 e 5,3 chegam juntos e rápidos pelo J18: bate com 3.
- No Hawk, o 3,3 V (LMF) e o 5,3 V (fonte) vêm de **duas fontes diferentes**. A ordem é aleatória. Bate com 4, e é o caso em que essa hipótese é mais forte (relatório 16).
- Caminho extra no 815mfp (DEDUÇÃO): a placa de interface recebe 3,3 V direto da fonte. Com o J18 fora e a fonte ligada, ela pode pré-alimentar a SUC pelos pinos do cabo J21. Isso é testável com multímetro (teste T3).

**H5. Carga residual**
- Mecanismo: trilho que não descarrega abaixo do limiar inferior do POR impede o reset seguinte (B3).
- Prevê que **religar rápido falha mais**. O sintoma diz o contrário: reencaixar logo em seguida faz partir. Então H5 fica **fraca** como causa principal. Pode explicar só as falhas depois de desligar e religar pela tomada em poucos segundos (DEDUÇÃO).

**H6. POR das FPGAs FLEX/APEX** — fraca
- O firmware recarrega FLEX e APEX a cada partida, com 3 tentativas, e mostra erro 50-77/50-78 se falhar (`analysis/links/05`). FPGA mal iniciada daria código de erro com a CPU rodando, não painel apagado (DEDUÇÃO).
- Ressalva: se o painel depender do FLEX para acender, uma CPU rodando com FLEX falho pareceria "morta". O console serial diria (NÃO VERIFICADO).

**H7. Contato ruim / solda trincada (boletim FSF/TSB/002)**
- Mecanismo: solda trincada ou terminal frouxo dá resistência alta e intermitente. Na corrente de partida, a tensão na placa afunda e a subida fica não monotônica (vira H2). Reencaixar raspa o óxido e mexe no chicote (relatório 13, B2; `research/psu/07`, seção 5).
- Bate com 3. Com 2, só se a ATX tiver usado outro caminho de contatos. A montagem da ATX usou "adaptadores de pinos nos conectores originais" (`docs/pt-BR/solucao-barata-fonte.md`, linha 40): se o plugue do J18 foi mantido, o lado da placa fica **inocentado** e sobra o lado da PPQ (CN2/CN3), justamente o do boletim (DEDUÇÃO; perguntar ao Rafael).
- Contra: um defeito de contato daria também **reinícios e erros em operação** (o boletim cita erros e diferença de cor entre câmeras). E o Hawk teria de ter o mesmo defeito por acaso. Possível em máquinas de 20 anos, mas menos simples que H1/H4.
- A medição 4,95 V numa falha vai no sentido errado para queda resistiva (placa parada puxa menos corrente; `research/psu/07`, seção 5).

**H8. Trava de sobretensão** — descartada para a falha medida
- Com a trava disparada, a saída seria 0 V e só voltaria tirando da tomada. Mediu-se 4,95 V (`research/psu/07` e 14).

**H9. Estado de soft-power** — conferir, custa zero
- Nos Contex dessa geração, a chave traseira faz o Init completo; a tecla do painel só alterna ligado/desligado por software; LED Power vermelho = desligado por software (relatório 16, seção 3; relatório 20, tabela).
- Se, na falha, o LED Power estiver **vermelho**, a CPU partiu e o problema é de lógica de energia do firmware, não de reset (DEDUÇÃO). Se tudo estiver apagado, volta para H1–H4.

### D. PPQ-1003D x ATX, item por item

| Item | PPQ-1003D | ATX | Peso na partida |
|---|---|---|---|
| Tempo de subida | 50 ms (FATO, datasheet) | 0,1/0,2 a 20 ms (FATO, guia) | Alto (H1) |
| Forma da subida | Não garantida | "Suave e contínua", inclinação mínima (FATO) | Alto (H2) |
| Ordem 5 V x 3,3 V | Não garantida; 3,3 V por mag-amp | 5 V ≥ 3,3 V sempre (FATO) | Médio no 815mfp, alto no Hawk (H4) |
| Carga mínima no 5 V | 2 A (FATO) | Não conferi a tabela da versão usada (NÃO VERIFICADO) | Médio (H3) |
| Power-good | Não tem | Tem PWR_OK, mas o scanner não o usa (DEDUÇÃO) | Nenhum |
| Tempo até ligar | 800 ms (FATO) | Até 500 ms no guia (não conferido nesta rodada) | Baixo |
| Rampa real da ATX usada | — | **Não medida** (item OD-8 de `design/psu-v2/01`) | Medir antes de concluir |

Observação (NÃO VERIFICADO): muitas ATX antigas também usam mag-amp no 3,3 V. Se a ATX da bancada for desse tipo, o mag-amp sozinho não é a diferença; a ordem e a forma da subida continuam sendo.

### E. O que o Hawk G36 acrescenta

- **FATO**: fonte diferente, sem 3,3 V; 3,3 V gerado na LMF; mesma família de controladora e de firmware (relatório 16).
- **DEDUÇÃO**: o que é comum aos dois é a controladora (SUC/SUF), o tipo de fonte (quadro aberto, sem power-good) e a idade. Isso favorece H1, H2 (do lado da placa) e H4, e enfraquece H3 e qualquer defeito exclusivo da PPQ.
- **DEDUÇÃO útil**: o conector que "conserta" o Hawk diz qual trilho o reset vigia.
  - Se for o da fonte (TB2 ou a entrada de 5,3 V na SUF): o 3,3 V da LMF já está lá, e o que chega rápido é o 5,3 V. Aponta para reset no +5 (H1) ou para ordem 3,3-antes-de-5 (H4).
  - Se for o da LMF (3,3 V): aponta para reset ou CPLD no 3,3 V.
  - Se for o cabo da tomada: tudo sobe junto, e o Hawk é menos parecido com o 815mfp do que parece.
- **NÃO VERIFICADO**: qual conector o Rafael reencaixa no Hawk.

### F. O boletim FSF/TSB/002 no lugar certo

- **FATO**: vale para outra família (Chroma/Magnum/Panorama) e outra fonte (conector P2). A Contex mandou refazer todas as soldas do conector e trocar o cabo (relatório 13, B2).
- **DEDUÇÃO**: o mecanismo vale para qualquer conector estanhado de 20 anos, inclusive CN2/CN3 da PPQ e o TB2 do Hawk. Como correção é barata, vale fazer de qualquer forma. Mas sozinho ele não explica bem a ATX "sempre liga" nem o Hawk; tratar como causa que **agrava** H2, não como a única.

---

## Testes que separam as hipóteses

Ordem: do mais barato para o mais caro. Tudo no secundário. Regras de segurança do relatório 20 valem para todos. Partidas sempre pela chave traseira/tomada (cenário A do relatório 20), salvo onde dito.

| # | Teste | Custo | Resultado → hipótese |
|---|---|---|---|
| T0 | Na falha, olhar o LED Power. Se vermelho, apertar a tecla Power do painel | 0 | Vermelho e liga pela tecla → H9. Apagado → seguir |
| T1 | Perguntar ao Rafael: a ATX usou o mesmo plugue do J18? | 0 | Sim → contato do lado da placa inocentado (H7 só do lado da PPQ) |
| T2 | Tempo desligado antes de religar: 5 s, 1 min, 10 min (5 partidas cada). Medir com multímetro quanto tempo o +5 e o +3 levam para cair abaixo de 0,3 V | 0 | Falha só com 5 s → H5. Igual em todos → H5 fora |
| T3 | J18 desconectado, fonte ligada, demais cabos no lugar: medir +3 e +5 nos laços da SUC (contra GND5) | 0 | Acima de ~0,5 V → existe pré-alimentação pelos pinos (H4). Perto de 0 → caminho descartado |
| T4 | Osciloscópio: RESET (pino 110, confirmar) com 5V_CAM, 5 boas + 5 ruins (relatório 20, versão 2, linhas 1-2) | 0 (osciloscópio chega) | RESET baixo ou curto nas ruins e normal nas boas → H1. RESET normal nas duas → H1 fora; olhar H2/H4/H9 |
| T5 | Osciloscópio: 5V_CAM com +3, depois +5 com +3, boas e ruins | 0 | +3 acima do +5 no início da rampa → H4. Degrau ou recuo → H2. Rampas iguais nas boas e ruins → problema na placa (H1) |
| T6 | Mesmas capturas T4/T5 com a ATX | 0 | Dá a referência "boa" de verdade (tempo de subida e ordem reais) |
| T7 | Carga de teste 2,5 Ω/25 W no 5,3 V (e 56 Ω/5 W no 12 V), 20 partidas com e 20 sem (`research/psu/14`) | ~R$ 30 | Passa a partir sempre → H3 |
| T8 | **Relé de partida atrasada**: relé(s) entre a PPQ e o J18 (3,3 V, 5,3 V e 12 V; terra direto), bobina de 12 V acionada por módulo temporizador ~2 s, alimentado pelo 12 V da própria PPQ. 20 partidas pela tomada, sem tocar no conector | ~R$ 50–80 | Parte 20/20 → a causa é a forma/ordem da subida (H1, H2, H4); contato (H7) e carga residual saem. Continua falhando → H7 ou H9 sobem |
| T9 | Queda em mV em cada pino de CN2/CN3 e J18 com a placa rodando; lupa nas soldas de CN2/CN3 (escurecimento, anel de trinca); mexer no chicote com o scanner rodando | 0 | Queda de dezenas de mV num pino, solda trincada ou reinício ao mexer → H7 |
| T10 | Hawk: descobrir qual conector é reencaixado; capturar LMF TP8 (3,3 V) com 5V_CAM ou TP9 (5,3 V) na partida fria | 0 | Ver seção E |

Notas sobre o T8:
- Feche os trilhos juntos: um relé de vários contatos, ou relés em paralelo na mesma bobina. Ligar o terra primeiro e não chavear o terra (a SUC tem outros caminhos de terra pelos outros cabos; chavear o terra cria caminhos de retorno pelos sinais) (DEDUÇÃO).
- O relé abre e fecha corrente CC de alguns ampères: use contato de relé automotivo (30–40 A), não micro-relé de módulo para Arduino (DEDUÇÃO).
- Enquanto o relé está aberto, a PPQ fica quase sem carga no 5 V. Pelo `research/psu/14`, o mag-amp pode ter sobressinal e disparar a sobretensão com pouca carga. Por isso, faça o T8 **com a carga de teste do T7 ligada** do lado da fonte (DEDUÇÃO).
- Pinagem do J18 continua NÃO VERIFICADA: confirme por continuidade antes.

---

## Correção barata para cada hipótese

| Hipótese | Correção | Custo aproximado | Observação |
|---|---|---|---|
| H1 subida lenta / RC de reset | (a) Relé de partida atrasada do T8, deixado fixo. (b) Ou um supervisor de reset ativo em alto (classe MAX810, saída push-pull) somado ao RESET por diodo, depois de achar o gerador (OD-9 de `design/psu-v2/01`) | (a) R$ 50–80; (b) ~R$ 10 + solda fina | (a) não exige mexer na placa. (b) exige saber o que já aciona o pino 110: se for saída push-pull, não ligar outro driver em paralelo |
| H2 subida com degrau | Relé de partida atrasada (a placa só vê a tensão já firme). Depois, se a captura mostrar degrau na fonte sozinha: trocar eletrolíticos de saída e revisar o mag-amp (relatório 07, etapa 1) | R$ 50–80; recap ~R$ 40 | O relé resolve o sintoma; o recap ataca a causa na fonte |
| H3 carga mínima | Resistor de carga fixo no 5,3 V (ex.: 2,5 Ω/25 W em dissipador, ~11 W) | ~R$ 30 | Esquenta; precisa de ventilação. Medir antes a corrente real (OD-1) para usar o menor resistor que resolva |
| H4 ordem 3,3/5 V | Relé de partida atrasada (3,3 e 5,3 chegam juntos). Se a captura mostrar +3 acima do +5 de forma repetida: diodo Schottky de +3 (anodo) para +5 (catodo) na placa | R$ 50–80; diodo ~R$ 3 | O diodo é prática comum, mas **não achei nota de aplicação que o confirme** nesta rodada (NÃO VERIFICADO). Só com captura que justifique |
| H5 carga residual | Esperar 1 min antes de religar; ou resistor de descarga pequeno em cada trilho | 0 a R$ 5 | Provavelmente desnecessário (seção C) |
| H6 FPGAs | Nada | 0 | O firmware já recarrega |
| H7 contato / solda | Refazer todas as soldas de CN2/CN3 da PPQ (como no boletim) e crimpar terminais novos (JST VH na fonte, Mini-Fit Jr no J18), em loja no Brasil | R$ 20–40 + alicate | Vale fazer mesmo que não seja a causa principal |
| H9 soft-power | Usar a tecla Power do painel; desativar timer/tempo ocioso no WIDEsystem | 0 | Relatório 16, ação 4 |

Correção que cobre H1, H2 e H4 de uma vez: o relé de partida atrasada. Ele só copia, de forma controlada, o que o reencaixe já faz. Ressalva: é paliativo; a placa psu-v2 (rampa 2–20 ms monotônica, 5 V ≥ 3,3 V, RESET_HOLD) é a solução definitiva já especificada em `design/psu-v2/01-requirements.md` (R-RAMP-01, R-SEQ-01, R-PG-03).

---

## O que isso muda para a CAMP

1. **Segunda-feira, antes de qualquer compra**: T0 (LED Power), T1 (perguntar como a ATX foi ligada), T2 (tempo desligado), T3 (pré-alimentação com J18 fora). Custam zero e cortam hipóteses.
2. **Com o osciloscópio**: prioridade T4 (RESET + 5V_CAM) e T6 (mesma captura com a ATX). É a medida que decide entre "placa sensível" (H1) e "fonte com rampa ruim" (H2/H4).
3. **Comprar só depois**: carga de teste (T7) e o kit do relé de partida atrasada (T8), em loja no Brasil: 1 a 3 relés automotivos 12 V/30 A, 1 módulo temporizador 12 V, fusíveis de lâmina, fio 18 AWG. Se o T8 der 20/20, deixar montado como correção provisória.
4. **No Hawk**: anotar qual conector é reencaixado e repetir T0, T4/T5 (3,3 V da LMF com 5,3 V). Isso diz qual trilho o reset vigia nas duas controladoras.
5. **Refazer as soldas de CN2/CN3 da PPQ** (boletim FSF/TSB/002) de qualquer forma; é barato. Mas não esperar que isso sozinho resolva.
6. **Parar de usar o reencaixe do J18 como rotina**: gasta o estanho e dá picos (`research/psu/07`). Para os testes, ligar pela tomada; o reencaixe só nas capturas do cenário B.
7. **Para a psu-v2**: nenhuma mudança de requisito. Este relatório reforça R-RAMP-01, R-SEQ-01 e R-PG-03. Acrescentar como dado em aberto: "trilho que o reset vigia" (T4 + T10).

---

## Fontes

Web (lidas em 5/dez/2026):
- ATX/ATX12V Power Supply Design Guide rev. 1.1 (subida 3.3.5; sequência 3.2.10): https://xdevs.com/doc/Standards/ATX/ATX12V_Power_Supply_Design_Guide_Rev1.1.pdf
- Intel ATX12VO 2.0, "Rise Time (Required)": https://edc.intel.com/content/www/us/en/design/products-and-solutions/processors-and-chipsets/alder-lake-s/atx12vo-12v-only-desktop-power-supply-design-guide/2.0/rise-time-required/
- Intel ATX 3.0, "+5V DC / +3.3V DC Power Sequencing": https://edc.intel.com/content/www/us/en/design/ipla/software-development-platforms/client/platforms/alder-lake-desktop/atx-version-3-0-multi-rail-desktop-platform-power-supply-design-guide/2.0/-5v-dc-3-3v-dc-power-sequencing-required/
- Intel386 EX, datasheet (cópia Rochester; pinos, RESET Schmitt, VIHC, máximos, ICC em reset): https://datasheet.octopart.com/FA80386EXTC33-Rochester-Electronics-datasheet-181209561.pdf
- Analog Devices, "Keep the Product Working — Microprocessor Supervisors...": https://www.analog.com/en/resources/technical-articles/keep-the-product-working8212microprocessor-supervisors-offer-big-insurance-in-small-packages.html
- ST AN1772, reset e supervisão de tensão: https://www.st.com/resource/en/application_note/an1772-how-to-control-powerupreset-and-monitor-the-voltage-in-microprocessor-systems-using-st-reset-circuits-stmicroelectronics.pdf (só o trecho da busca; não li o PDF inteiro)
- Altera MAX 7000 datasheet (VCC monotônico): https://edg.uchicago.edu/~bogdan/l1aux/doc/parts/m7000.pdf (só o trecho da busca)
- ISSI IS61/64WV51216EDBLL (máximo VDD + 0,5 V nos terminais; família, não a peça exata): https://www.issi.com/WW/pdf/61-64WV51216EDBLL.pdf
- 74LCX245 (desligado em alta impedância, inserção a quente): https://www.mouser.com/datasheet/2/149/74LCX245-21038.pdf
- Contex FSF/TSM/001 com boletim FSF/TSB/002: https://archive.org/details/manualzilla-id-7248958

Já citadas no repositório e usadas aqui (não relidas):
- FLEX 6000 e APEX 20K, datasheets; Altera AN 116 — `research/psu/08`, seção 1
- Analog Devices, "Powering ICs On and Off"; TI SLUAAL8; Rubycon; AMP "Tin Commandments" — `research/psu/07`
- ST AN1007; Unitrode SLUP129; patente US 5,521,808 — `research/psu/14`
- Contex FSH/TSG/001 (Hawk) — relatórios 13 e 16

Arquivos locais:
- `/home/claude/repo/docs/pt-BR/hp815mfp-registro-de-testes.md`
- `/home/claude/repo/docs/pt-BR/solucao-barata-fonte.md`
- `/home/claude/repo/analysis/links/05-boot-flash-reset-serial.md`, `06-falha-de-inicializacao.md`
- `/home/claude/repo/analysis/pt-BR-raw/componentes.md`
- `/home/claude/repo/research/psu/README.md`, `07-startup-minload-protections.md`, `08-load-requirements-and-ripple-measurement.md`, `14-magamp-minload-ovp-deep-dive.md`
- `/home/claude/repo/design/psu-v2/01-requirements.md`
- `/home/claude/agents/noite/07-ppq-conserto.md`, `13-manuais-erros.md`, `16-hawk-g36.md`, `20-osciloscopio-partida.md`

Buscas sem resultado útil: nota de aplicação que recomende diodo Schottky entre 3,3 V e 5 V para sequência (só blogs genéricos); regra explícita de reset na energização no datasheet do 386EX (além dos 16 ciclos de CLK2 do manual).
