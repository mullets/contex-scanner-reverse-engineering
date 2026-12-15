# 12 - Busca de esquema, irmãs de plataforma e circuitos de referência (Mean Well PPQ-1003D / placa PPQ-1003-R4)

English version: [12-schematic-hunt-and-siblings.en.md](12-schematic-hunt-and-siblings.en.md)

Data da pesquisa: 2026-12-05 (rodada 2). Escopo: só informação em nível de circuito.
Rótulos: **VERIFICADO** = lido por mim na página/PDF obtido; **RELATO** = afirmação de alguém num fórum, lida por mim na página obtida, não confirmada de forma independente; **NÃO VERIFICADO** = só título/trecho de resultado de busca, ou conteúdo que não consegui abrir; **DEDUÇÃO** = meu raciocínio, não afirmação de uma fonte.
Nada aqui foi medido na nossa unidade. Valores de uma irmã, de uma placa de avaliação ou da placa de outro dono nunca são valores da nossa unidade até serem lidos na bancada.

## Resumo (pt-BR)

- Continua não existindo esquema oficial, manual de serviço ou BOM públicos da PPQ-1003. Mas achei uma **descrição textual, peça por peça, de uma placa PPQ-1003-R4 / PPQ-1003D** feita por um técnico romeno (elforum.info, 2011). É a melhor fonte de circuito encontrada até agora; o desenho que ele anexou só abre com login no fórum.
- Segundo esse relato, o "active start circuit" é um **regulador série**: um resistor de 15 kΩ vindo da tensão retificada pulsante (antes do diodo do boost), um transistor **2SC4242** com **zener de 13,6 V na base**, e o emissor alimentando o capacitor de VCC. Depois o enrolamento auxiliar do **indutor do PFC** assume. VCC medido em funcionamento: 14,6 V.
- Eletrolíticos pequenos citados na alimentação do CI: **dois de 1 µF/50 V, um de 4,7 µF/50 V e um de 470 µF/25 V**. Um membro experiente manda trocar os quatro sem confiar no capacímetro; os dois de 1 µF são os mais suspeitos.
- A proteção de sobretensão usa o segundo optoacoplador e um **tiristor BT169D** no primário (bate com o "SCR1" da serigrafia). O laço principal usa um amplificador operacional duplo ("6358") acionando um **PC123**; o **TL431 fica no regulador de 3,3 V** junto com um 2SA1020.
- Um blog espanhol (2013) consertou quatro PPQ-1003-R4 de HP 815mfp e lista como defeitos mais comuns: não liga, tensões erradas e **partida aleatória ou dependente da temperatura**. Não diz quais peças trocou.
- Irmãs de plataforma confirmadas por evidência: **LPP-150-12** (FAN4803 + 2SK1940 + 2SK2850 + LM358 + optos 817 + transistor de partida TT2146 em TO-220) e as séries com a assinatura 67/134 kHz (LPP-100, SP-100, SP-150, AD-155). A PPT-125 **não** é irmã (100 kHz).
- Referências com valores: nota AN-42043 da Micro Linear e a placa de avaliação FEB107 da Fairchild (240 W). Nelas a partida é só por resistores (2 × 20 kΩ 3 W) e os capacitores do enrolamento auxiliar são cerâmicos; na Mean Well são eletrolíticos, que envelhecem.
- Hipótese minha (não é fonte): zener de 13,6 V menos a queda base-emissor dá cerca de 13 V, só uns 0,5 V acima do limiar máximo de partida do CI (12,5 V). Tolerância do zener e temperatura podem deixar a partida marginal. A confirmar medindo.
- Fotos: encontrei endereços de fotos de revendedores, mas este ambiente não conseguiu abrir nenhuma imagem; nada foi lido delas.

## 1. Achado direto: descrição do circuito de uma PPQ-1003-R4 / PPQ-1003D escrita pelo dono

Fonte: elforum.info (romeno), tópico "FAN4803 (ML4803)", 3 páginas, posts do usuário Cat6 entre 2011-03-25 e 2011-05-03.
- Página 1: https://www.elforum.info/topic/33851-fan4803-ml4803/
- Página 2: https://www.elforum.info/topic/33851-fan4803-ml4803/page/2/
- Página 3: https://www.elforum.info/topic/33851-fan4803-ml4803/page/3/

Identificação (VERIFICADO que quem postou diz isso): saídas 3,3 V 10 A, 5 V 10 A, 12 V 2 A, 24 V 0,3 A; "PPQ-1003-R4" impresso no lado dos componentes, no lado da solda e numa etiqueta no capacitor de 400 V C1; quem postou depois achou a folha de especificação e chama o modelo de PPQ-1003D. Mesmo nome de placa que a nossa (nossa serigrafia: PPQ-1003-R4, 2001-11-02). O código de data da placa e o equipamento não são informados, então não se podem excluir diferenças de revisão em nível de componente em relação à nossa unidade de 2003.

Quem postou descreve o circuito comparando-o com o desenho de aplicação da datasheet do FAN4803 ("page 10"), então vários designadores abaixo (C11, R26, R27, CR1, Q3, Q5, L2, U3) são **designadores da datasheet usados como vocabulário, não designadores da serigrafia da PPQ**.

### 1.1 Partida e alimentação de VCC ("active start circuit") - tudo RELATO

| Item | O que quem postou afirma | Nota |
|---|---|---|
| Resistores de partida da datasheet (dois em série a partir do barramento do boost) | Não existem nesta placa | |
| Alimentação da partida | Um único resistor de 15 kΩ, alimentado pela tensão retificada pulsante de 100 Hz, tomada antes do diodo do boost | Então o circuito de partida vê a rede retificada, não o barramento de 380 V |
| Transistor de passagem | 2SC4242, descrito como ligado em "base comum" | Uma base referenciada por zener com a carga no emissor é, eletricamente, um seguidor de emissor (DEDUÇÃO) |
| Referência | Zener de 13,6 V na base do transistor | |
| Saída do regulador | O emissor fornece a tensão estabilizada ao capacitor de reserva do VCC (a posição do C11 da datasheet) | |
| Alimentação em funcionamento | O MOSFET do PFC aciona o indutor do boost, cujo enrolamento secundário alimenta o CI depois da partida | Mesmo princípio da datasheet |
| VCC medido em funcionamento (pino 7) | 14,6 V, estável, mas ruidoso | Numa unidade com defeito e saídas baixas |
| Pino 6 (ILIMIT) | Nenhuma tensão vista | Mesma unidade com defeito |
| Eletrolíticos pequenos na alimentação do CI | Dois de 1 µF/50 V, um de 4,7 µF/50 V, um de 470 µF/25 V | Valores citados pelo membro danb1974 a partir do desenho da alimentação postado e confirmados pelo dono, que os mediu bons só com capacímetro |
| Esquema da alimentação desenhado à mão | Postado como anexo em 2011-04-08 | Não visível para visitantes; conteúdo NÃO VERIFICADO |
| Esquema completo da placa, levantado à mão | O dono diz em 2011-05-03 que o desenhou | Não postado no tópico |

Dados do 2SC4242: NPN, 450 V VCBO, 400 V VCEO, 7 A, 40 W, TO-220. VERIFICADO numa página de resumo de datasheet: https://www.datasheetcafe.com/2sc4242-datasheet-pdf/

Conselho dado no tópico por danb1974 (RELATO): sem medidor de ESR, trocar todos os eletrolíticos menos o grande de reserva; trocar primeiro os dois de 1 µF/50 V e o de 4,7 µF/50 V, depois o de 470 µF/25 V; as duas peças de 1 µF são as principais suspeitas quando a alimentação do CI se comporta mal; uma leitura de capacitância perto do nominal não prova nada se o ESR subiu dez vezes. Ele também pede para ver no osciloscópio se o pino 7 oscila entre os limiares de liga e desliga, e se há picos no pino 6.

### 1.2 Estágio de potência e secundário - tudo RELATO

| Função | Peça citada |
|---|---|
| Chave do conversor principal (estágio forward com um MOSFET) | 2SK2850 |
| Chave do PFC | 2SK1940 |
| Retificadores de 3,3 V e 5 V | 2 × SBL3040PT (Schottky duplo, 30 A, 40 V) |
| Retificador de 12 V | BYQ28X-200 (duplo, 10 A, 200 V) |
| Trilho de 24 V | Regulador de três terminais AN7924, ligado com o pino de saída no terra e o pino de terra na saída de +24 V |
| Dissipador | As quatro peças acima o compartilham |
| Regulação do 3,3 V (tirado do mesmo enrolamento que o 5 V) | PNP 2SA1020 mais um TL431 |
| Regulação principal | Um amplificador operacional duplo marcado "6358" (pinagem do LM358) acionando o LED de um optoacoplador PC123 |
| Proteção de sobretensão | Um segundo optoacoplador alimentado através de dois zeners, dados como 3,6 V (no 3,3 V) e 5,4 V (no 5 V); ele só conduz quando um trilho passa do seu zener |
| OVP no primário | O transistor do segundo opto dispara um tiristor BT169D |
| Resistores de descarga (carga de teste) | 27 Ω no 3,3 V, 51 Ω no 5 V, 270 Ω no 12 V, cada um de 2-3 W |
| Snubber do primário | Um resistor em série com um diodo, com 10 nF em paralelo com o diodo |
| Transformador principal | Primário de 36 espiras, cerca de 0,6 Ω; secundários em fita de cobre (uma larga, uma estreita) |

Correspondência com a nossa serigrafia (DEDUÇÃO): SCR1 = a trava de OVP BT169D; U1/U2 = os dois optoacopladores; U5 = o amplificador operacional duplo; SHR1 = o TL431; SVR1/SVR2 = os dois trimpots. Isso precisa ser confirmado lendo as peças.

Consequências para o plano do README (DEDUÇÃO):
- O TL431 fica no pós-regulador de 3,3 V (o "MA & CONTROL" do diagrama de blocos; um PNP acionado por um TL431 é o estágio de reset de mag-amp usual). O amplificador de erro do laço de 5 V é o amplificador operacional. "Trocar o TL431", portanto, mira o trilho de 3,3 V, não o laço principal.
- Um SCR com trava no primário explica o "re-power on to recover" da datasheet: o regulador de partida continua fornecendo ao SCR sua corrente de manutenção enquanto houver rede elétrica.
- Os resistores de descarga dissipam cerca de 0,4 W, 0,5 W e 0,5 W continuamente (conta minha a partir dos valores acima); os eletrolíticos ao lado deles trabalham mornos.

### 1.3 Histórico de defeito daquela unidade (RELATO)

- Sintoma: todas as saídas baixas e ruidosas, sem potência disponível; transformador trabalhando morno. Não é o mesmo sintoma do nosso.
- FAN4803 trocado: sem mudança. Todos os passivos e semicondutores testados fora do circuito: nada encontrado. Transformador rebobinado/inspecionado: bom.
- O dono viu 33 kHz no transformador onde esperava 134 kHz e suspeitou de espiras em curto; quem ajudava suspeitou do CI funcionando em rajadas por falta de filtragem do VCC.
- Desfecho: abandonado em 2011-05-03, sem solução. Os eletrolíticos pequenos nunca foram trocados, só tiveram a capacitância verificada.
- Posts posteriores (2013): outro membro, com um FAN4803 morto, ouve que resistência muito baixa entre os pinos de alimentação do CI significa que o CI se foi, e que deve trocar ou testar o ESR de todos os eletrolíticos pequenos durante o conserto.

## 2. Segundo achado direto: post de oficina sobre quatro PPQ-1003-R4 de HP 815mfp

Fonte: blog Electronica Pascual (Espanha), post de 2013-06-04: http://electronicapascual.com/blog/?p=2133 (texto VERIFICADO).
- Uma oficina consertou quatro destas fontes vindas de scanners de grande formato HP 815mfp.
- Lista os defeitos mais frequentes: não liga, tensões de saída erradas e partida aleatória ou dependente da temperatura.
- Nenhuma peça, valor ou causa é informada.
- Suas cinco imagens estavam em links públicos do Dropbox, que não abrem mais (ver seção 6).

Por que isso importa: uma fonte independente descreve exatamente o nosso sintoma como defeito típico deste modelo.

## 3. Irmãs de plataforma: o que tem evidência, o que não tem

### 3.1 Tabela de evidências

| Modelo | Evidência de plataforma compartilhada | Rótulo | URL |
|---|---|---|---|
| LPP-150-12 (placa aberta, saída única, PFC) | FAN4803 em DIP-8; chaves principais 2SK1940 e 2SK2850 (o mesmo par do relato da PPQ-1003-R4); LM358 para proteção de corrente/curto; optoacopladores tipo 817; um transistor TO-220 TT2146M ao lado dos resistores R16 e R17 | RELATO | http://monitor.espec.ws/section31/topic203580next.html (post de 2013-08-25) |
| LPP-150-12 | FAN4803; TT2146 em TO-220 na área do PFC com um resistor de 8,7 kΩ 1 W no coletor | RELATO | Cópia arquivada do tópico do rom.by (2011-12-05): http://web.archive.org/web/20200222004713/http://www.rom.by/forum/Promyshlennyj_BP_Mean_Well_LPP-150-12_resheno |
| LPP-150, LPP-100, SP-100, SP-150, AD-155 | Os diagramas de blocos das datasheets imprimem PFC 67 kHz e PWM 134 kHz, a assinatura do FAN4803-2 que a folha da PPQ-1003 também imprime | VERIFICADO (frequências); o compartilhamento do controlador é DEDUÇÃO | https://www.meanwell.com/Upload/PDF/LPP-150/LPP-150-SPEC.PDF ; https://www.meanwell.com/Upload/PDF/LPP-100/LPP-100-SPEC.PDF ; https://www.meanwell.com/Upload/PDF/SP-100/SP-100-SPEC.PDF ; https://www.meanwell.com/Upload/PDF/SP-150/SP-150-SPEC.PDF ; https://www.meanwell.com/Upload/PDF/AD-155/AD-155-SPEC.PDF |
| SP-150, AD-155 | O diagrama de blocos tem um bloco que combina limitação de corrente constante com um circuito de partida | VERIFICADO (extração de texto) | mesmas URLs da SP-150 e AD-155 |
| SP-100-24 | U3 é um FAN4803; o pino 7 daquela unidade foi medido em curto; sem detalhes do circuito de partida | RELATO | https://www.badcaps.net/forum/troubleshooting-hardware-devices-and-electronics-theory/troubleshooting-power-supplies-and-power-supply-design/47014-meanwell-sp-100-24 |
| AD-155C | FAN4803; o tópico tem fotos da placa, mas sem detalhes do circuito e sem conserto | RELATO | https://www.eevblog.com/forum/repair/smps-meanwell-ad-155c-buffer-psu-no-voltage-on-output/ |
| Fonte chaveada Mean Well sem nome, com 2SK2850 e um AZ431 | Sem saída; os dois eletrolíticos pequenos do primário mediram 7 Ω e 20 Ω de ESR; o dono informa que resolveu: "Problem erledigt, es waren beide kleinen Elkos in Primärkreis hochohmig." Um moderador acrescenta que capacitores pequenos assim tipicamente causam falta de partida, partida atrasada ou partida só quando quente | RELATO; modelo desconhecido, então pertencer à plataforma é DEDUÇÃO a partir do MOSFET | https://forum.electronicwerkstatt.de/phpBB/topic134860_f23_bxtopic_timexDESC_by1_bz0_bs0.html |
| PPT-125 | O diagrama de blocos imprime uma única frequência de 100 kHz; sem bloco de "active start" nem de mag-amp | VERIFICADO: **não** é a mesma plataforma de controlador | https://www.meanwell.com/Upload/PDF/PPT-125/PPT-125-spec.pdf |
| ASP-150 | Sem frequências no diagrama de blocos extraído | Indeterminado | https://www.meanwell.com/Upload/PDF/ASP-150/ASP-150-SPEC.PDF |
| PPQ-100 (sem 3,3 V) | A rodada 1 leu uma única frequência de 70 kHz na folha dela | Indeterminado (pode ser uma versão -1 ou outro CI) | ver relatório 01 |
| PPS-125, PPD-100/125, PPS-200, PD/PT/PQ | Nada encontrado sobre controlador ou circuito | Não encontrado | - |

### 3.2 O que os relatos da LPP-150-12 acrescentam sobre o regulador de partida (RELATO)

- rom.by, 2011: o terminal não partia com esta fonte. O transistor TO-220 esquentava muito; foram medidos 180 V sobre o resistor de coletor de 8,7 kΩ. Isso dá cerca de 21 mA e 3,7 W num resistor de 1 W (conta minha). O conserto foi concluído e devolvido ao cliente, mas quem postou nunca disse o que trocou.
- rom.by, 2016 (página 2, http://web.archive.org/web/20200205113604/http://www.rom.by/forum/Promyshlennyj_BP_Mean_Well_LPP-150-12_resheno?page=1): um técnico que faz manutenção em terminais de pagamento diz que toda unidade deste modelo superaquece o R17 até a placa embaixo dele esfarelar, e que o T1 apita.
- espec.ws, 2013: o TT2146M mediu cerca de 10 Ω entre todos os pinos (em curto) e os R16, R17 ao lado dele estavam abertos, depois de contaminação por líquido no primário.
- Dados do TT2146: NPN Sanyo, 500 V VCBO, 400 V VCEO, 7 A, 40 W, TO-220. VERIFICADO numa página de resumo: https://www.datasheetcafe.com/tt2146-datasheet-transistor-sanyo/
- DEDUÇÃO: um NPN de 400 V em TO-220 com um resistor de coletor na faixa de kΩ é o mesmo regulador série de partida que o estágio com 2SC4242 descrito para a PPQ-1003-R4. Calor contínuo nesse estágio significa que ele ainda está carregando a alimentação do CI quando já deveria ter sido desligado pelo enrolamento auxiliar, ou que o transistor tem fuga. Designadores e valores da LPP-150 (R16, R17, 8,7 kΩ) **não** são valores da PPQ-1003.

## 4. Circuitos de referência publicados com valores (FAN4803 / ML4803)

Fontes (todas VERIFICADAS, texto extraído dos PDFs):
- Nota de aplicação 42043 da Micro Linear (também intitulada "Application Note 75"), março de 1999, "ML4803 240W Off-Line Power Supply with PFC": http://u.dianyuan.com/bbs/u/70/2323271225283294.pdf
- Guia do usuário Fairchild FEB107-001, "240W PFC/PWM Combo Evaluation Board", produto em destaque FAN4803, PCB "FAN4803EVAL Rev B": https://www.hestore.hu/prod_getfile.php?id=5118 (existe uma segunda cópia, Rev 2.0 de 2005-03-02, em https://datasheet.octopart.com/FEB107-Fairchild-datasheet-164850.pdf, mas ela recusa obtenção automatizada: NÃO VERIFICADO)
- Fig. 12 da datasheet do FAN4803: já tabelada no relatório 02, seção 5.

Os três documentos descrevem o mesmo projeto de 12 V 20 A; o guia do usuário afirma que o FAN4803 substitui o ML4803 e que qualquer um dos dois CIs funciona na placa. É uma unidade de 240 W, saída única, com controlador -1 e estágio forward de duas chaves: **uma referência de princípios, não de valores da PPQ-1003**.

### 4.1 Rede de VCC e de partida do projeto de referência

| Função | Ref. | Valor / peça conforme impresso na lista de peças da FEB107 |
|---|---|---|
| Resistores de partida, do barramento do boost ao VCC | R26, R27 | 20 kΩ, 5 %, 3 W, filme de óxido metálico, dois em série |
| Reserva do VCC | C11 | 1000 µF, 25 V, eletrolítico (Panasonic ECA-1EM102) |
| Enrolamento auxiliar no indutor do boost | L2 | indutor de 1,7 mH (Premier Magnetics TSD-1274); a AN-42043 dá a relação de espiras como 102 : 4 |
| Capacitores de acoplamento / bomba a partir do enrolamento | C9, C21 | 1 µF, 50 V, cerâmico Z5U |
| Diodos da bomba | CR8, CR15 | 1N4148 |
| Resistor em série para o VCC | R31 | 10 Ω, 0,25 W |
| Desacoplamento do VCC | C6, C22 (1 µF Z5U), C28 (1 µF 25 V 1206), C27 (cerâmico) | |
| Zeners | CR5, CR9 | 1N5246B, 16 V, 0,5 W |
| Schottkys | CR7, CR10, CR11, CR12 | 1N5818 |
| Controlador | U1 | FAN4803CP-1 |
| Referência e opto | U2, U3 | TL431CLP; MOC8102 (alt. MOC8112) |
| Capacitores de reserva e de saída | C1, C2 | 220 µF 450 V; 2200 µF 16 V |
| Transistor pequeno | Q1 | 2N3906 |
| MOSFETs de potência | Q2-Q5 | classe IRF840B, 500 V (quatro peças: PFC e forward de duas chaves) |
| Diodo do boost, retificador de saída | CR1, CR2 | ISL9R460P2 (600 V, 4 A); MBR3060PT |

O que a nota de aplicação diz sobre o VCC (VERIFICADO, parafraseado):
- Ela defende tirar o VCC do indutor do boost e não do transformador principal: depois de uma retirada brusca de carga, o ciclo de trabalho do PWM despenca, então um enrolamento do transformador não conseguiria levar o VCC até o ponto de VCC-OVP, enquanto um enrolamento do indutor acompanha o barramento e consegue.
- O R31 é escolhido para que o VCC-OVP (15,5 a 16,5 V) corresponda a um barramento entre 426 V e 450 V.
- O grampo interno (16,7 a 18,3 V, abaixo de 10 mA) é o que limita o VCC enquanto o CI é alimentado só pelos resistores de partida de alta impedância; uma fonte de VCC de baixa impedância precisa ficar abaixo de 16,7 V.
- As redes de compensação e de VCC precisam deixar o VEAO chegar a 6 V antes de o VCC chegar a 12 V, senão o soft-start do PFC se perde.
- O guia do usuário repete a regra de layout de um cerâmico de 1 µF direto entre o VCC e o terra do CI.

### 4.2 Equipamentos de terceiros que usam este CI

| Unidade | O que é público | Rótulo | URL |
|---|---|---|---|
| FSP300-601U (FSP Group, FAN4803 + WT7510) | Tópico pedindo um esquema; nenhum link. Número útil: resistência entre os pinos de alimentação do CI de cerca de 168 Ω no CI morto, contra dezenas de kΩ numa placa boa | RELATO | https://forum-monitor.net.ru/threads/588985/ |
| Fonte chinesa sem marca de 230 V para 48 V (quem abriu o tópico do elforum) | Marcação do CI lixada, identificado como FAN4803 pela pinagem; morreu depois que o calor acabou com todos os eletrolíticos pequenos e médios | RELATO | https://www.elforum.info/topic/33851-fan4803-ml4803/ |
| Qualquer manual de serviço de monitor / TV / impressora com esquema de ML4803 ou FAN4803 | Nenhum encontrado | Não encontrado | - |

## 5. O que é um "active start circuit" típico, e o que envelhece nele

### 5.1 Dois estilos de partida comparados

| | Partida por resistor (datasheet, AN-42043, FEB107) | Partida ativa (PPQ-1003-R4 conforme RELATO; LPP-150 conforme RELATO) |
|---|---|---|
| Origem | Barramento do boost (cerca de 380 V em funcionamento) | Rede retificada sem filtragem, antes do diodo do boost |
| Elemento | 2 × 20 kΩ 3 W, cerca de 3,7 W perdidos continuamente | NPN de alta tensão em TO-220 como regulador série referenciado por zener; um resistor de potência na faixa de kΩ |
| Tensão de partida no VCC | Sobe até o liga de 12 V do CI, grampeada pelo CI em cerca de 17,5 V | Fixa na tensão do zener menos uma queda base-emissor |
| Passagem de controle | Não é necessária; os resistores ficam no circuito | Quando o enrolamento do indutor leva o VCC acima do nível definido pelo zener, a junção base-emissor fica reversamente polarizada e o transistor para de conduzir (DEDUÇÃO a partir da topologia) |
| Vantagem | Simples | Partida rápida com rede baixa e quase nenhuma perda permanente |

### 5.2 Cálculo de margem para os valores relatados da PPQ (DEDUÇÃO, conta minha)

- Zener de 13,6 V menos cerca de 0,6 a 0,7 V dá aproximadamente 12,9 a 13,0 V no emissor.
- O limiar de liga do FAN4803 é 11,5 / 12 / 12,5 V (relatório 02). A margem nominal sobre o pior caso do limiar é, portanto, de só cerca de 0,4 a 0,5 V.
- Uma tolerância de 5 % no zener dá cerca de ±0,7 V; um zener operando com corrente baixa fica abaixo da sua tensão nominal; a queda base-emissor cresce cerca de 2 mV por °C conforme a placa esfria. Qualquer um desses fatores, ou uma fuga carregando o nó, pode deixar a saída do regulador no limiar de liga ou abaixo dele.
- Nesse estado, o CI ou nunca parte, ou parte atrasado e de forma errática, com dependência da temperatura. Isso combina com a lista de defeitos da oficina espanhola e com o nosso sintoma, mas não está provado, e o valor de 13,6 V é a leitura de uma única pessoa.
- Com rede de 100 a 127 V, a corrente disponível pelo resistor de alimentação é cerca de metade da corrente em 230 V, então o regulador tem menos folga para sustentar o CI (2,5 a 4 mA mais a carga de portão de dois MOSFETs) até o enrolamento do indutor assumir. A Mean Well especifica o tempo de partida (set-up time) em 230 V.

### 5.3 Peças que envelhecem, em ordem de suspeita (DEDUÇÃO, salvo quando uma fonte é citada)

1. Os dois eletrolíticos de 1 µF/50 V. Se estiverem onde o projeto de referência tem C9 e C21, eles conduzem a corrente de 67 kHz do enrolamento do indutor que alimenta o VCC; o projeto de referência usa cerâmicos ali. Eletrolíticos de lata pequena secam mais rápido. Apontados como principais suspeitos por quem ajudava no fórum (RELATO, seção 1.1) e coerente com o caso alemão de dois eletrolíticos pequenos do primário com 7 Ω e 20 Ω (RELATO, seção 3.1).
2. A reserva de VCC de 470 µF/25 V: segura o CI desde o liga (12 V) até o desliga (9,1 V) enquanto o enrolamento não entrega.
3. O de 4,7 µF/50 V: posição desconhecida (soft-start do VEAO, desacoplamento do VCC ou filtro do portão do SCR são todos plausíveis); uma peça com fuga no VEAO quebraria a regra de "6 V antes de 12 V" da seção 4.1.
4. O zener da base: fuga ou um joelho suave baixam diretamente a tensão de partida.
5. O resistor de alimentação (15 kΩ relatado): resistores de potência de filme metálico e de óxido metálico derivam para cima ou abrem depois de anos de calor; na LPP-150 o resistor equivalente carboniza a placa (RELATO).
6. O transistor de passagem: perda de ganho ou fuga; achado em curto numa LPP-150 (RELATO).
7. Os diodos da bomba (classe 1N4148 na referência) e qualquer resistor em série para o VCC.
8. O BT169D e sua rede de portão: um SCR de portão sensível (anúncios de distribuidores dão 400 V, 0,8 A, corrente de portão de cerca de 0,2 mA: trecho NÃO VERIFICADO, https://www.digikey.co.uk/en/products/detail/ween-semiconductors/BT169D-112/1155208) pode ser disparado por ruído ou fuga se o capacitor de filtro do portão tiver perdido capacidade; isso pareceria uma recusa aleatória de partir que some ao desligar e religar a rede.
9. As soldas das peças quentes (resistor de alimentação, terminais dos TO-220, resistores de descarga).

### 5.4 Verificações de bancada que isso sugere (lado primário: transformador isolador obrigatório, ver relatório 07)

- Ler e registrar os designadores e valores reais do regulador de partida: resistor de alimentação, marcação do transistor, marcação do zener e todos os eletrolíticos até 470 µF no primário.
- A frio, sem energia: medir o resistor de alimentação fora do circuito, o zener com uma fonte com limite de corrente através de 10 kΩ, e o ESR das peças de 1 µF, 4,7 µF e 470 µF.
- Energizado através de transformador isolador: tensão CC no zener e no pino 7 antes de o CI partir (esperado cerca de 13,6 V e cerca de 13 V, se o relato valer para a nossa placa) e depois (cerca de 14,6 V relatados). Uma tensão no pino 7, antes da partida, igual ou abaixo de 12,5 V confirmaria o problema de margem.
- Ver no osciloscópio o pino 7 durante uma partida falha: dente de serra entre cerca de 12 V e 9 V = a autoalimentação não está assumindo; plano abaixo de 12 V = regulador baixo demais; colapsado perto de 1 V = SCR travado ou CI em curto.
- Resistência entre os pinos 7 e 2 sem energia: uma leitura muito baixa condena o CI (regra prática RELATO, seções 1.3 e 4.2).

## 6. Fotos de PCB encontradas online

Este ambiente não conseguiu abrir nenhum arquivo de imagem (downloads diretos de imagens são bloqueados pela política de rede da sessão, a ferramenta de obtenção web falhou nas URLs de imagem e o scraper não devolve pixels). **Nenhuma marcação foi lida de nenhuma foto online.** As URLs estão listadas para poderem ser abertas à mão.

| Imagem / página | O que deveria mostrar | Marcações legíveis |
|---|---|---|
| https://www.snshipspare.svship.com/data/products/648077f934ba9-1686140921.jpg (página https://www.snshipspare.svship.com/productDesc.php?pid=14042) | "Mean Well PPQ-1003-R4 Power Supply PCB Q1277-60090", nova em caixa aberta, descrita como fonte para Q1277A/Q6685A Rev A (texto da página VERIFICADO) | Não vista |
| https://www.thebestpartinc.com/image/cache/catalog/products/ppq-1003-r4-800x800.jpg (página https://www.thebestpartinc.com/ppq-1003-r4.html) | Anúncio intitulado PPQ-1003-R4 / PPQ-1003A; a própria página avisa que a foto pode ser ilustrativa e descreve a variante "A" (3,3/5/12/-5 V) | Não vista; pode não ser uma D |
| https://wideimagesolutions.com/cdn/shop/files/3274_large_405b418b-cbb9-4b50-8879-51633acb5f2f.webp (página https://wideimagesolutions.com/products/power-supply-unit-for-the-hp-designjet-820mfp-815mfp-4500-4520-5500mfp-t1120-t1100-series-q1277-60090-refurbished) | Fonte de scanner HP recondicionada Q1277-60090, 500 × 484 px, provavelmente o conjunto com gaiola | Não vista; pequena demais para marcações |
| Imagens do post da Electronica Pascual, por exemplo .../Fuente%20PPQ-1003-R4_1.JPG (vista de cima e de baixo) e .../Fuente%20PPQ-1003-R4.JPG (quatro unidades na bancada), em https://dl.dropboxusercontent.com/u/25013786/Blog/Fuente%20PPQ-1003-R4/ | Lado de cima e de baixo de uma PPQ-1003-R4 | Links mortos (antiga pasta pública do Dropbox); não foi encontrada cópia arquivada |
| Anexos do tópico do elforum (oscilogramas, traços do pino 7, circuito de alimentação do FAN4803 da PPQ-1003-R4 desenhado à mão) | O único desenho conhecido do circuito de partida | Login exigido no elforum.info; a única captura arquivada (2025-01-24) é a visão de visitante |
| https://forum.electronicwerkstatt.de/phpBB/thumb.php?img=120410_1393961607x156672_mw1.JPG (também ..._mw2.JPG, ..._mw3.JPG) | Mean Well sem nome com 2SK2850 | Não vista |
| https://i.imgur.com/Jdb4jnX.jpg , https://i.imgur.com/3LRjfAH.jpg , https://i.imgur.com/3RPJ0GY.jpg | Placa AD-155C (irmã, layout diferente) | Não vista |
| https://www.ebay.de/itm/175631194610 | Anúncio do eBay intitulado PPQ-1003-R4 | Anúncio encerrado (404) |

## 7. Pistas que valem ser seguidas à mão

1. Registrar-se no elforum.info e abrir o anexo de 2011-04-08 no tópico da seção 1; mandar mensagem ao usuário Cat6 pedindo o esquema completo levantado à mão que ele menciona em 2011-05-03.
2. Escrever para a Electronica Pascual (contato mostrado no blog) e perguntar quais peças eles trocam nas unidades PPQ-1003-R4.
3. Abrir as fotos dos revendedores da seção 6 num navegador e comparar as posições dos capacitores com a nossa placa.
4. Pedir ao suporte técnico da Mean Well o esquema da PPQ-1003 ou, pelo menos, a lista de peças do circuito de partida; não existe cópia pública.

## 8. Conflitos e cuidados

- A descrição do elforum é a leitura de uma pessoa sobre uma placa, em parte expressa com designadores da datasheet. Os valores dos zeners em particular (13,6 V, 3,6 V, 5,4 V) são medições ou leituras dele e são valores padronizados incomuns.
- A unidade dele nunca foi consertada, então nada naquele tópico é uma solução confirmada.
- A solução alemã dos "dois eletrolíticos pequenos do primário" é num modelo Mean Well não identificado.
- Os relatórios 02 e 07 supuseram partida por resistores a partir do barramento; se a descrição do elforum valer para a nossa placa, a alimentação da partida vem da rede retificada sem filtragem através de um regulador série, e o cenário de "resistores de partida derivando para cima" passa a ser "saída do regulador perto demais do limiar de liga".
- Esquisitices da lista de peças da FEB107 (uma linha de capacitor impressa em nF com part number de µF) foram copiadas como impressas onde usadas; não afetam a tabela de VCC.

## Buscado e não encontrado

Ferramentas: busca web nativa (padrão e estendida), busca e scrape do Firecrawl (incluindo páginas da Wayback Machine), obtenção web, fetch do TinyFish. Cerca de 50 consultas distintas em inglês, chinês, russo, alemão, polonês, resultados em romeno/espanhol, japonês, coreano, mais termos mistos em espanhol/francês/italiano.

Famílias de consulta testadas:
- "PPQ-1003D" / "PPQ-1003" / "PPQ-1003-R4" com schematic, circuit diagram, service manual, teardown, repair, photos, PCB (EN); com fuente/reparar, sursa, Netzteil/Reparatur, alimentation, zasilacz (ES, RO, DE, FR, PL); com 维修 / 拆解 / 不启动 / 电路图 / 原理图 (ZH); com ремонт / схема / не запускается (RU).
- Part numbers HP "Q1277-60090", "Q1277-60057" com power supply, PSU, photo; reparo, recapeamento e valores de capacitores da fonte do scanner HP Designjet 815mfp / cc800ps / 4500; fonte Mean Well de scanner Contex intermitente.
- Irmãs: PPQ-100 (A/B/C/D), PPT-125, PPS-125, PPS-200, PPD-100/125, LPP-100, LPP-150, SP-100, SP-150, SP-200, AD-155, ASP-150 com schematic / FAN4803 / ML4803 / repair em EN, RU (схема, ремонт, запуск, транзистор, стабилитрон), ZH (明纬, 电路图, 启动电路, 三极管, 稳压管), PL (naprawa, schemat, nie startuje), DE (Schaltplan, startet nicht), JA (ミンウェル 電源 修理 回路図), KO (민웰 파워서플라이 수리 회로도).
- Direcionadas a sites: elektrotanya, consultas de "service manual" do tipo eserviceinfo/manualslib, forum-monitor.net.ru, radiokot, remont-aud, rom.by, espec.ws, elektroda, mikrocontroller.net, electronicwerkstatt, badcaps, EEVblog, mydigit, dianyuan, 51hei, elecfans, endless-sphere.
- Impressões digitais de componentes: "2SC4242", "BT169", "2SK2850" + "2SK1940", "TT2146", R16/R17 com FAN4803 ou Mean Well.
- Projetos de referência: guia do usuário e BOM da placa de avaliação Fairchild FEB107 / FAN4803; kit de avaliação Micro Linear ML4803 / AN-42043; fontes de monitor, TV, impressora ou industriais de terceiros com esquemas de ML4803/FAN4803.
- Anúncios: páginas do eBay / de revendedores para PPQ-1003A/B/C/D e PPQ-1003-R4.
- Datasheets da Mean Well obtidas para comparação dos diagramas de blocos: LPP-150, LPP-100, SP-100, SP-150, AD-155, ASP-150, PPT-125.

Não encontrado:
- Nenhum esquema, manual de serviço ou BOM oficial ou vazado para PPQ-1003, PPQ-100, PPT-125, PPS-125/200, PPD-100/125, LPP-100/150, SP-100/150 ou AD-155.
- Nenhum desenho completo, por engenharia reversa, da PPQ-1003; o único desenho conhecido é o anexo que exige login, da seção 1.
- Nenhum artigo ou vídeo de desmontagem de uma PPQ-1003x.
- Nenhuma marca/valor de capacitor, tipo de optoacoplador ou tipo de referência legível a partir de uma foto (nenhuma imagem pôde ser aberta aqui).
- Posts de fóruns chineses, taiwaneses, japoneses ou coreanos sobre PPQ/PPT/PPD; os resultados chineses eram artigos genéricos de conserto da Mean Well.
- O CI controlador de PPS-125, PPD-100/125, PPS-200 e ASP-150.
- Uma solução declarada para o caso da LPP-150-12 do rom.by, ou o documento da página 10 escondido no tópico da FSP300-601U.
- Páginas que não puderam ser lidas: site ao vivo do rom.by (502/522, lido pelo arquivo em vez disso), página de conserto de PFC Mean Well do xunsouzaixian.com (403), cópia da FEB107 no octopart (robots), páginas arquivadas do elforum anteriores a 2025, busca de domínio no CDX da Wayback (serviço temporariamente fora do ar).

## Atualização 14/dez/2026
Nova busca rápida (inglês, russo, "PPQ-1003-R4", elektrotanya): só datasheets, nenhum esquema novo. As pistas continuam as do item "o que falta": anexos do elforum (exigem conta), o autor Cat6 (desenhou a placa inteira, não postou) e a Electronica Pascual (consertou 4 PPQ-1003-R4 de HP 815mfp).
- 14/dez 19h34: o usuário enviou o e-mail à Electronica Pascual (info@electronicapascual.com) perguntando que peças trocam e pedindo esquema (pago, se for o caso). Falta: mensagem ao Cat6 no elforum (texto pronto no chat; exige conta).
- 14/dez ~20h: conta criada no elforum (usuário RafaelDAndrea). FATO: mesmo logado, as 3 páginas do tópico 33851 não têm mais nenhum anexo (só emoticons); o desenho de 2011 se perdeu. Perfil do Cat6 mostra registro e última visita em 15/jun/2009 (dado incoerente do fórum; provavelmente inativo). Mensagem privada para ele preenchida, aguardando aprovação do usuário para enviar.
- 14/dez ~20h: busca extra em russo (rom.by, kazus, radiokot, espec, cxem), chinês e polonês: nada sobre PPQ-1003/PPQ-100 além de datasheets e catálogos. O rom.by tem um tópico de pedidos de esquema ("Розыск схем БП") onde dá para pedir.
- 14/dez ~20h17: mensagem privada ao Cat6 ENVIADA (elforum, conversa 97860). Aguardando resposta.
- 14/dez ~21h30: mais buscas (alemão, húngaro, francês, polonês, "PPQ-100", HP 815mfp + PPQ): nenhum esquema. Achado útil: nota de aplicação ST AN1007 (https://www.st.com/resource/en/application_note/an1007-l6561--based-switcher-replaces-mag-amps-in-silver-boxes-stmicroelectronics.pdf), Fig. 3 = regulador mag-amp de 3,3 V com TL431 + PNP de reset, a mesma topologia da PPQ (sem valores). FATO da nota: com carga leve o mag-amp perde a regulação e a saída sobe; partir com carga leve causa sobretensão de saída; é preciso garantir uma carga mínima (centenas de mA) ou um resistor de carga.
- 14/dez ~21h45: mais buscas (reparos de PPQ-1003D em fóruns em inglês, badcaps/eevblog, Contex + PPQ): nada de esquema. FATO (manual Contex, pág. 203 do manualslib): a PPQ-1003D é a fonte de vários modelos Contex (Cougar/Chameleon Sx 25 etc.), então há oficinas Contex com experiência nela (ex.: Reprotec, Reino Unido; Paradigm Imaging, EUA). O arquivo Wayback do elforum está bloqueado para nós.
- 14/dez ~22h: rodada final (marcação do transformador TF-662, Scribd/Docin/道客巴巴, QP-100/QP-150, russo "не запускается"): nenhum esquema. FATO (TME, ficha da PPQ-1003C/D): "multi output power supply - for operating properly, each channel must be loaded within specified range". A Mouser indica o QP-150-3D como substituto, mas ele tem -12 V no lugar de +12 V (não serve direto).
- O Wayback Machine (onde poderia estar o anexo de 2011 do elforum) não é acessível por nós; o usuário pode abrir ele mesmo: web.archive.org com elforum.info/index.php?showtopic=33851 (formato de URL do fórum em 2011).
- 14/dez 21h49 (RELATO): o usuário procurou no Wayback Machine o tópico de 2011 do elforum; nada encontrado.
- 14/dez ~22h: FATO (anúncios de peças): a mesma placa PPQ-1003-R4 aparece como fonte de scanner HP Q1277-60090 (DesignJet 820mfp, T1100/T1120mfp, 4500mfp/4500 scanner; "PSU SV for Q1277A/Q6685A Rev A") e Q1261-60001 (scanner da DesignJet 800ps/CC800PS e 5500mfp). Mais gente com esta fonte, mas nenhum esquema. As fotos do blog da Electronica Pascual (Dropbox público antigo) dão 404.
- 14/dez ~22h: rodada com outro motor de busca (Firecrawl, multilíngue): só resultados já conhecidos (elektronikforumet sueco, elforum, catálogos, datasheets TRUMPower/Jin-Hua). Nenhum esquema.
- 14/dez ~22h: busca por esquemas de IRMÃS Mean Well (QP-100/QP-150/PQ-100/LPP-100/150) em russo e inglês: nenhum esquema publicado. Referência de mesma topologia achada: esquema de fonte ATX com "MAGAMP REGULATOR FOR 3.3V" em https://www.smpspowersupply.com/ATX_power_supply_schematic.pdf (PDF só imagem; o domínio é bloqueado para nós, o usuário pode abrir no navegador dele). Serve como referência de valores típicos do circuito de reset (TL431 + PNP), não como esquema da PPQ.
- Usuário escolheu "desenhar nós mesmos": instruções de fotos (frente, verso, verso com lanterna atrás) passadas no chat em 14/dez 21h55.
- 14/dez ~22h: referência mais próxima da PPQ achada: esquema de fonte ATX 250 W COM PFC + conversor FORWARD + mag-amp 3,3 V (engenharia reversa de Vladimir Davydov), https://www.smpspowersupply.com/atx-power-supply-pfc-schematic.pdf (domínio bloqueado para nós; pedir ao usuário). Coleção de esquemas ATX: danyk.cz/s_atx_en.html.
- 14/dez ~22h20 (agente 1): nenhum esquema/relato novo da PPQ. Achados de apoio: manual Contex FSG/TSM/001 2.4 no Scribd (https://www.scribd.com/document/252620203/FSG-TSM-001-2-4) confirma SVR2 = "+3.3V Adjust", SVR1 = "+5.3V Adjust", 5 V nominal 5,3 V (máx. 5,3 na fonte, mín. 5,1 nas CBE/CBF). Anúncio eBay de PPQ-1003-R4 boa (de uma 820mfp), https://www.ebay.ca/itm/117440058035 — vi as 8 fotos de 1600 px pelo Chrome: a placa está dentro da blindagem; só o verso (solda, verde) aparece inteiro, sem detalhe suficiente para ler valores ou seguir as trilhas da região do 3,3 V.
- 14/dez ~22h30 (agente 2, scanners HP/Contex/Océ): nenhum relato de "só liga na 2ª vez" nem conserto de componente da PPQ-1003-R4. Apoio: manuais de serviço HP CC800PS/815/4200 e Scanner 4500 v3 (fonte = Q1261-60001; "scanner trava com todos os LEDs acesos" → apagar parameter block, atualizar firmware, trocar main board — sem ligação à fonte; sem tensões nem teste da fonte). Não lidos: copytechnet 1588840 (815mfp/4200, site recusou), manual de serviço T1100/4500/820mfp em laserexpressinc.com.
- 14/dez ~22h40 (agente 5, documentação Mean Well e fotos): nenhum valor de peça, esquema ou foto legível. FATO (datasheet PPQ-1003 2012-06-28, intertrafo.fi): CH1 3,3 V faixa 0–15 A (sem carga mínima externa exigida → coerente com carga fixa interna), ajuste 3,14–3,63 V, OVP 3,6–4,3 V com trava. NÃO VERIFICADO: a distribuidora chinesa Wellforces/maidianyuan teve "电磁兼容EMC认证报告(PPQ-1003)" (relatório EMC, costuma ter fotos internas dos dois lados da placa) — páginas hoje 404. Pista: pedir esse relatório EMC/CB à Mean Well ou à Wellforces. Foto "ramautomations" 1200 px aberta no Chrome: é só o logotipo da loja.
