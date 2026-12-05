# 02 - Controlador FAN4803 / ML4803 e seu circuito de aplicação (Mean Well PPQ-1003D)

English version: [02-fan4803-controller.en.md](02-fan4803-controller.en.md)

Data da pesquisa: 05/12/2026. Escopo: apenas o CI controlador (FAN4803CP-2, DIP-8) e o que a sua
documentação e os relatos de campo dizem sobre o comportamento na partida.

## Resumo (pt-BR)

- O FAN4803 (ex-Micro Linear ML4803) liga PFC **e** PWM ao mesmo tempo quando o VCC chega a 12 V e desliga em 9,1 V (histerese típica 2,9 V). Ele **não** tem "PFC OK"/VIN-OK nem soft-start do PWM: o conversor principal parte com o barramento ainda sem boost.
- A partida depende de três peças externas: resistores de partida vindos do barramento (+380 V), o eletrolítico de VCC e o enrolamento auxiliar do indutor PFC. Corrente de partida do CI: 0,2 mA típ. / 0,4 mA máx.; em operação 2,5 mA típ. / 4 mA máx. mais a carga de portão (gate).
- Se o eletrolítico de VCC perdeu capacitância ou os resistores de partida subiram de valor, o VCC cai abaixo de 9,1 V antes do auxiliar assumir: a fonte "soluça" e as saídas sobem aos trancos. Isso é coerente com um scanner que só inicia depois de reconectar o DC (hipótese, a confirmar com osciloscópio).
- A versão -2 roda o PWM a 134 kHz (PFC a 67 kHz); a -1 roda ambos a 67 kHz. Não trocar -2 por -1: o transformador e o filtro de saída foram dimensionados para 134 kHz.
- O CI está obsoleto (Digi-Key: "Obsolete", não é mais fabricado). Não achei substituto pino a pino; o CM6803 da Champion diz substituir o FAN4803, mas tem pinagem diferente e só existe em SOP. O ML4803CP-2 é o mesmo componente com a marca antiga.
- Nenhum relato de reparo encontrado fecha exatamente o nosso sintoma com causa confirmada; os relatos apontam resistores de partida, cadeia de auto-alimentação e o próprio CI morto (VCC em curto).
- Não achei aviso documentado de falsificação específico do FAN4803; como só há estoque de brokers, o risco é presumido, não comprovado.
- Antes de trocar o CI: medir VCC (pino 7) na partida, os resistores de partida fora do circuito e a capacitância/ESR do eletrolítico de VCC.

## Rótulos usados

- **VERIFICADO** = lido por mim na página/PDF obtido indicado na linha.
- **RELATO** = post de fórum ou caso anedótico, lido na página obtida; não confirmado de forma independente.
- **DEDUÇÃO** = meu próprio raciocínio ou conta a partir de números VERIFICADOS; não afirmado por nenhuma fonte.
- **NÃO VERIFICADO** = visto apenas em trecho de resultado de busca ou numa extração truncada.

## Fontes obtidas

| ID | Documento | URL |
|---|---|---|
| S1 | Datasheet Fairchild/ON FAN4803, rodapé "REV. 1.2.3 11/2/04", 15 páginas de PDF incluindo capas da ON (PDF baixado, texto extraído, página da Fig. 12 renderizada e lida) | https://www.mouser.co.uk/ds/2/308/FAN4803-1122286.pdf |
| S2 | Datasheet FAN4803, segunda cópia (só texto; sem rodapé no texto extraído, revisão desconhecida) | https://www.mouser.com/ds/2/308/FAN4803-2-1191976.pdf |
| S3 | Cópia do datasheet ML4803 hospedada pela RS (só texto) | https://docs.rs-online.com/a457/0900766b80190e88.pdf |
| S4 | Datasheet Micro Linear ML4803, página 8 de 13, rodapé "February 1999" | https://www.datasheetq.com/en/pdf-html/515969/Micro-Linear/8page/ML4803.html |
| S5 | Nota de aplicação Fairchild 42047 "Power Factor Correction (PFC) Basics" | https://www.onsemi.com/pub/Collateral/AN-42047.pdf |
| S6 | Datasheet Champion Microelectronic CM6803 | https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/196/CM6803.pdf |
| S7 | Tópico do CQHAM.RU "Ремонт ИБП Meanwell PSP 500-48" (2016-2017) | https://www.cqham.ru/forum/archive/index.php/t-34682.html |
| S8 | Tópico do forum-monitor.net.ru sobre FSP300-601U (FAN4803 + WT7510) | https://forum-monitor.net.ru/threads/588985/ |
| S9 | Tópico do EEVblog, Mean Well AD-155C sem saída (2019) | https://www.eevblog.com/forum/repair/smps-meanwell-ad-155c-buffer-psu-no-voltage-on-output/ |
| S10 | Tópico do Badcaps, Mean Well SP-100-24 | https://www.badcaps.net/forum/troubleshooting-hardware-devices-and-electronics-theory/troubleshooting-power-supplies-and-power-supply-design/47014-meanwell-sp-100-24 |
| S11 | Tópico do mydigit.cn, Mean Well LPP-100-48 sem saída (2016; respostas escondidas atrás de login) | http://bbs.mydigit.cn/read.php?tid=1819079 |
| S12 | Página de produto Digi-Key FAN4803CP2 | https://www.digikey.com.br/en/products/detail/onsemi/FAN4803CP2/480464 |
| S13 | Página de produto Digi-Key FAN4803CS2 | https://www.digikey.de/en/products/detail/onsemi/FAN4803CS2/821111 |
| S14 | Página do datasheets.com para FAN4803CP2_NA3E220 | https://www.datasheets.com/onsemi/fan4803cp2-na3e220 |
| S15 | Notícia da EEPower sobre o lançamento do ML4803 (datada de 31/01/1999) | https://eepower.com/new-industry-products/micro-linear-intros-ml4803-power-supply-chip/ |
| S16 | Folha de especificação Mean Well PPQ-1003 (arquivo datado de 14/07/2017; lida por uma ferramenta de resumo, texto parcialmente truncado) | https://media.onlinecomponents.com/productfiles/mf-mw/581ppq-1003-spec.pdf |

Obtidos, mas não tratam deste CI (mantidos só para ninguém repetir): EEVblog "old PC power supply" (UC3844), elektroda topic3888402 (FAN7554, resistor de partida de 210 kOhm aberto), Badcaps Mackie Th15 (FAN7631), endless-sphere SP-320-48 (ML4800CP).

## 1. Identidade e versões

| Afirmação | Rótulo | Fonte |
|---|---|---|
| O FAN4803 é um controlador combinado PFC + PWM de 8 pinos; o PFC é de borda de subida (leading-edge), o PWM é de borda de descida (trailing-edge) em modo corrente de pico, ambos sincronizados por um único oscilador. | VERIFICADO | S1 p.1, Functional Description |
| Os datasheets do ML4803 e do FAN4803 têm o mesmo texto, diagrama de blocos, pinagem e figuras; só muda o nome da peça. | VERIFICADO | S1 vs S3 (comparados pelo texto) |
| A Micro Linear anunciou o ML4803 em 31/01/1999 em SOIC-8 e DIP-8. | VERIFICADO | S15 |
| Uma página do datasheet Micro Linear ML4803 traz o rodapé datado de fevereiro de 1999. | VERIFICADO | S4 |
| Versão -1: PFC 67 kHz / PWM 67 kHz. Versão -2: PFC 67 kHz / PWM 134 kHz. | VERIFICADO | S1 Ordering Information; S3 Ordering Information |
| Oscilador: 60 / 67 / 74 kHz a 25 C (FAN4803); a cópia do ML4803 dá 62 / 67 / 74 kHz. | VERIFICADO | S1 Electrical Characteristics; S3 |
| Faixa de ciclo de trabalho do PWM: -2 = 0-41 % mín., 0-47 % típ., 0-50 % máx.; -1 = 0-49,5 % mín., 0-50 % máx. O mínimo do ML4803-2 é 0-43 %. | VERIFICADO | S1; S3 |
| Corrente do VEAO: FAN4803 34,0 / 36,5 / 39,0 uA; cópia do ML4803 33,5 / 35,0 / 36,5 uA. | VERIFICADO | S1; S3 |
| O ML4803 também era listado em graus de -40 a 85 C (IP/IS); o FAN4803 lista só 0 a 70 C (CP/CS). | VERIFICADO | S3; S1 |
| Motivo declarado pelo fabricante para o -2: uma frequência de PWM maior permite magnéticos e filtro de saída do PWM menores, enquanto o PFC fica em 67 kHz. | VERIFICADO | S1 General Description |
| Por que o -1 não pode substituir o -2: o transformador do PWM e os indutores de saída de um projeto -2 foram dimensionados para 134 kHz. A 67 kHz cada tempo de condução fica duas vezes mais longo, então a excursão de fluxo no núcleo e a corrente de ripple na saída aproximadamente dobram, com risco de saturação. A troca inversa reduz o tempo de condução à metade e muda o limite de ciclo de trabalho máximo (47 % típ. em vez de cerca de 50 %). | DEDUÇÃO | a partir dos números de S1 |
| FAN4803CP-2 = DIP-8, 0 a 70 C, 67/134 kHz. | VERIFICADO | S1 Ordering Information |

## 2. Funções dos pinos (S1, Pin Description e Detailed Pin Descriptions) - tudo VERIFICADO

| Pino | Nome | Função e números |
|---|---|---|
| 1 | PFC OUT | Driver de portão para o MOSFET do boost, pico de +/-1 A. Mantido em nível baixo abaixo do UVLO. |
| 2 | GND | Retorno de tudo; o datasheet insiste num terra de baixa impedância e adequado a alta frequência. |
| 3 | ISENSE | Medição de corrente do PFC, negativa em relação ao GND. O limite de pico dispara em -1 V (tabela: -0,9 / -1 / -1,15 V). O sinal é multiplicado por 4 internamente e comparado com a rampa interna. Máx. absoluto -5 V a +1 V. |
| 4 | VEAO | Amplificador de erro do PFC de um pino: um dreno de corrente de 35 uA. Os resistores de programação vão do barramento do boost a este pino. Nominal 5 V, faixa de trabalho 4 a 6 V. Acima de cerca de 6,5 V a rampa interna é anulada (o ciclo de trabalho do PFC vai a zero). |
| 5 | VDC | Entrada de realimentação do PWM, normalmente o coletor do opto. Internamente 26 kOhm para a referência de 5 V e 40 kOhm para o GND. |
| 6 | ILIMIT | Medição de corrente do primário do PWM. Limite pulso a pulso em 1,5 V (tabela: 1,4 / 1,5 / 1,6 V, atraso típ. de 150 ns). A rampa de corrente recebe um offset interno de 1,2 V e é comparada com o VDC para definir o ciclo de trabalho. |
| 7 | VCC | Alimentação. Ver a seção 3. |
| 8 | PWM OUT | Driver de portão para o conversor principal, pico de +/-1 A. Mantido em nível baixo abaixo do UVLO. |

Valor do VDC com o pino aberto: com o opto cortado, o divisor interno ficaria perto de 5 V x 40/(26+40), cerca de 3 V. DEDUÇÃO (minha conta com os dois valores de resistor de S1).

## 3. VCC, UVLO, OVP, grampeamento (S1 Electrical Characteristics e seção VCC) - VERIFICADO salvo indicação

| Parâmetro | Mín. | Típ. | Máx. | Nota |
|---|---|---|---|---|
| Limiar de ligação do UVLO | 11,5 V | 12 V | 12,5 V | |
| Histerese do UVLO | 2,4 V | 2,9 V | 3,4 V | o texto dá desligamento em 9,1 V |
| Corrente de partida (VCC = 11 V, saídas sem carga) | | 0,2 mA | 0,4 mA | a lista de características e o texto do VCC dizem 150 uA típ. |
| Corrente de operação (VCC = 15 V, saídas sem carga) | | 2,5 mA | 4 mA | o texto diz 2 mA sem carga |
| Comparador de OVP do VCC | 15,5 V | 16,3 V | 16,8 V | o texto usa 16,2 V e 16 V |
| Grampeamento interno do VCC a 10 mA | 16,7 V | 17,5 V | 18,3 V | |
| VCC máximo absoluto | | | 18,3 V | ICC médio máx. 40 mA |

- A corrente de acionamento de portão soma-se à corrente de operação: I = Qg x F por saída, mais qualquer corrente de magnetização de transformador de portão. VERIFICADO, S1 seção VCC.
- Espera-se que o VCC venha de um enrolamento no indutor de boost do PFC, de modo que o VCC seja proporcional ao barramento do boost. VERIFICADO, S1.
- Por causa dessa proporcionalidade, o comparador de OVP do VCC funciona também como uma segunda proteção de sobretensão do PFC: o exemplo do datasheet é 15 V no VCC para 400 V no barramento, e 16 V para 426 V. VERIFICADO, S1 "VCC OVP".
- Quando a OVP do VCC dispara, só o PFC para (o dreno do VEAO é desligado, o VEAO sobe, o ciclo de trabalho do PFC cai a zero); ele volta quando o VCC desce de novo. VERIFICADO, S1 "PFC Soft Recovery Following VCC OVP".
- O grampeamento interno tolera 10 mA; é necessária resistência externa em série se a fonte de polarização puder passar do grampeamento. Um grampeamento externo (dois 1N4148 mais um 1N5246B) é mostrado como opcional. VERIFICADO, S1 Fig. 1.
- O datasheet diz que um bom capacitor cerâmico de desacoplamento diretamente no pino VCC é crítico para o funcionamento correto. VERIFICADO, S1.

## 4. Sequência de partida, soft start, "PFC OK", brown-out

| Afirmação | Rótulo | Fonte |
|---|---|---|
| Os dois estágios são liberados juntos pelo UVLO do VCC: "Once VCC reaches 12V both the PFC and PWM are enabled." | VERIFICADO | S1, parágrafo UVLO |
| Não existe comparador de entrada OK / barramento OK no diagrama de blocos; a única condição para o PWM é o UVLO do VCC e o limite de ciclo de trabalho. | VERIFICADO | S1 diagrama de blocos |
| A Champion lista, como melhorias do seu CM6803 sobre o FAN4803, um comparador VIN-OK que mantém o PWM desligado até o barramento do PFC chegar perto do valor ajustado, e um soft start digital de PWM de 10 ms. Isso confirma, por um terceiro, que o FAN4803 não tem nenhum dos dois. | VERIFICADO (que a Champion diz isso) | S6, lista de melhorias sobre o FAN4803, itens 5 e 6 |
| Consequência: ao ligar, o PWM do FAN4803 parte com o barramento sem boost (pico da linha retificada), enquanto o PFC ainda está subindo. | DEDUÇÃO | a partir das duas linhas acima |
| Soft start do PFC: até o VCC chegar a 12 V o dreno de 35 uA do VEAO fica desabilitado, então o VEAO é puxado em direção ao VCC e o ciclo de trabalho do PFC é zero; depois da habilitação, o dreno descarrega lentamente a rede de compensação até cerca de 5 V. | VERIFICADO | S1 "PFC Start-Up and Soft Start", Fig. 8 |
| Regra de projeto do fabricante: o VEAO precisa conseguir chegar a 6 V antes de o VCC chegar a 12 V; caso contrário o soft start do PFC não é garantido. | VERIFICADO | S1 mesma seção |
| Grampear o VEAO externamente em 7,4 V encurta a recuperação do PFC depois de um desligamento. O circuito de aplicação mostra um zener de 7,0 V no VEAO. | VERIFICADO | S1 texto e Fig. 12 |
| O soft start do PWM não é descrito em nenhum lugar do texto do FAN4803. O diagrama de blocos tem uma caixa SOFT START apenas na área do PFC. | VERIFICADO (ausência em S1) | S1 |
| Na Fig. 12, o lado secundário tem C14 4,7 uF com R6 1,2 kOhm em torno da rede do LED do opto / TL431; isso parece um soft start no secundário. | DEDUÇÃO (minha leitura do desenho) | S1 Fig. 12 |
| "Brownout protection" aparece na lista de características, mas não existe pino, limiar nem parágrafo de brown-out. | VERIFICADO | S1 p.1 e busca no texto completo |
| Mecanismo provável: uma linha em queda abaixa o barramento, a tensão do enrolamento de bootstrap acompanha, o VCC cai a 9,1 V e o CI para, depois tenta de novo pelos resistores de partida. | DEDUÇÃO | a partir de S1 |
| Com carga leve o PFC pode disparar em modo descontínuo até a OVP do VCC pará-lo; a correção é um offset no ISENSE (Fig. 9) que força pular pulsos. | VERIFICADO | S1 "PFC Current Sense Filtering" |
| O PFC não precisa medir a tensão de linha nem de multiplicador; ele muda a inclinação de uma rampa interna a partir da tensão de erro. | VERIFICADO | S5, "Input Current Shaping" |
| O limite de potência e a banda do PFC variam com a tensão de linha; há cerca de duas vezes mais potência disponível em 220 V do que em 110 V; a potência total é limitada pelo estágio PWM. | VERIFICADO | S1 "Component Reduction" |

## 5. Circuito de partida / polarização recomendado (S1 Fig. 12, exemplo universal de 240 W com saída de 12 V)

Lido na página renderizada do esquema (página 10 do documento). Os designadores pertencem ao exemplo do datasheet, não à placa Mean Well.

| Elemento | Valor na Fig. 12 | Rótulo |
|---|---|---|
| Alimentação de partida do barramento do boost para o trilho de VCC | R27 20 kOhm 3 W em série com R26 20 kOhm 3 W | VERIFICADO |
| Eletrolítico reservatório do VCC | C11, impresso como 1000 uF | VERIFICADO (como impresso) |
| Enrolamento de bootstrap | L2, 4 espiras no indutor de boost, com C9 1 uF, C21 1 uF, CR8 e CR15 1N4148 (um arranjo de bomba de carga com acoplamento capacitivo) | VERIFICADO os valores; a descrição da topologia é minha leitura |
| Resistor em série para o trilho de VCC | R31 10 Ohm | VERIFICADO |
| Desacoplamento no pino 7 | C6 1 uF, C28 1 uF, C27 0,01 uF | VERIFICADO |
| Zener e Schottky de grampeamento do VCC | CR9 (impresso 1N52468, isto é, o 1N5246B de 16 V da Fig. 1), CR11 1N5818 | VERIFICADO como impresso |
| Cadeia de programação do VEAO | R12 5,8 MOhm + R13 5,8 MOhm para o barramento; compensação R25 390 kOhm, C8 0,15 uF, C15 0,015 uF; zener de 7,0 V | VERIFICADO |
| Medição do PWM | R10 0,75 Ohm 3 W, R11 150 Ohm, filtro C10 2,2 nF para o pino 6 | VERIFICADO |
| Realimentação VDC | coletor do opto U3 via R32 100 Ohm para o pino 5 | VERIFICADO |

Notas:
- 40 kOhm a partir de um barramento de 400 V dá cerca de 9,6 mA e cerca de 3,7 W nos dois resistores, o que bate com a especificação de 3 W deles. Então, no exemplo do datasheet, a alimentação vinda do barramento é forte o bastante para manter o CI funcionando, não só para fazê-lo partir. DEDUÇÃO (minha conta).
- As placas Mean Well usam valores próprios. Um esquema de PSP-500 discutido em S7 tem dois resistores de partida R17, R18 a partir de +380 V e uma cadeia de auto-alimentação D36, R51, C45 alimentando o CI através de R52. RELATO, S7. Os valores do PPQ-1003D não estão documentados em nenhum lugar que eu tenha encontrado.
- O datasheet não dá fórmula nem valor mínimo para o capacitor de VCC. VERIFICADO (ausência), S1.

## 6. O que acontece quando o capacitor de VCC enfraquece ou os resistores de partida sobem de valor

Todas as linhas aqui são DEDUÇÃO a partir dos números VERIFICADOS da seção 3; nenhum texto do fabricante descreve isso para o FAN4803.

1. Antes da ligação, o capacitor carrega com (tensão do barramento / resistência de partida) menos a corrente de partida do CI (0,2 mA típ., 0,4 mA máx.). Se os resistores subiram de valor, a corrente líquida de carga diminui: o atraso até a primeira tentativa cresce e, se a alimentação cair abaixo da corrente de partida mais a fuga do capacitor e de qualquer zener, o VCC nunca chega a 12 V.
2. Em 12 V o CI passa a consumir 2,5 a 4 mA mais a carga de portão de dois MOSFETs (PWM a 134 kHz no -2). Os resistores de partida não conseguem fornecer isso num projeto de alto valor, então o capacitor sozinho precisa sustentar o CI até o enrolamento de bootstrap entregar energia.
3. A janela útil é a histerese: 2,9 V típ., 2,4 V no pior caso. A energia disponível é proporcional à capacitância. Um capacitor que perdeu capacitância ou ganhou ESR deixa o VCC cair a 9,1 V antes; as duas saídas são forçadas a nível baixo, o capacitor recarrega e o ciclo se repete.
4. Resultado visível: trilhos de saída que sobem, caem e sobem de novo (hiccup), possivelmente dando certo depois de um número aleatório de tentativas. Uma carga lógica pode travar (latch-up) ou perder o reset de energização num trilho assim. Reconectar o conector DC depois de a fonte estabilizar dá à carga uma borda limpa e rápida, e uma fonte ATX dá uma subida monotônica com sinal de power-good. Isso se encaixa no sintoma relatado, mas não está provado.
5. Agravante específico deste CI: como o PWM parte antes de o barramento receber boost e não tem soft start interno (seção 4), as primeiras dezenas de milissegundos são as mais pesadas tanto para o barramento quanto para o reservatório de VCC.
6. Um caminho de bootstrap fraco dá o mesmo quadro com um capacitor bom: resistor em série aberto ou de valor alto, diodo com fuga, capacitor de acoplamento de 1 uF trincado ou zener com fuga no VCC.
7. Se o eletrolítico principal do barramento está cansado, o barramento cai mais durante a partida sem boost, o que reduz a tensão de bootstrap no pior momento.

## 7. Dicas do fabricante relevantes para o diagnóstico (S1) - VERIFICADO

- O VCC precisa de um bom desacoplamento cerâmico junto ao pino; o datasheet diz isso duas vezes.
- A qualidade do terra é chamada de crítica.
- O VEAO precisa chegar a 6 V antes de o VCC chegar a 12 V. Um capacitor de compensação ou zener com fuga no VEAO quebraria isso. (A consequência da peça com fuga é DEDUÇÃO.)
- A instabilidade do PFC com carga leve termina em disparos repetidos da OVP do VCC, a menos que a rede de offset do ISENSE esteja presente e íntegra.
- Não há seção de diagnóstico, tabela de defeitos nem lista de falhas conhecidas no datasheet ou na AN-42047.

## 8. Relatos de reparo de fontes com FAN4803 (todos RELATO)

| Unidade | Sintoma | O que foi encontrado | Desfecho | Fonte |
|---|---|---|---|---|
| Mean Well PSP-500-48 | Com os resistores do barramento levantados e 15 V aplicados externamente, os pinos 1 e 8 chaveiam normalmente. Na rede elétrica o PWM não parte direito: o pino 1 dá pulsos muito curtos em intervalos longos, a lâmpada em série pisca, o relé estala no ritmo. | Peças de potência testadas boas; CI trocado por um sabidamente bom num soquete, sem mudança. Conselho dado: medir os resistores de partida R17/R18 mesmo que pareçam bons, depois a cadeia de auto-alimentação D36, R51, C45, R52; outro membro concluiu que parte mas nunca passa para a auto-alimentação. | Não relatado | S7 |
| Mean Well PSP-500 (versões de 13,8 V), cinco unidades | Mortas | Um técnico diz que o CI controlador tinha morrido em todas as cinco; ele agora instala soquetes torneados. | Consertadas com troca do CI | S7 |
| Mean Well, observação geral | - | Um membro diz que ultimamente encontra capacitores SMD em unidades Mean Well que ficaram resistivos (com fuga). | - | S7 |
| FSP300-601U (FAN4803 + WT7510) | Uma unidade: só standby, conversor principal morto. VCC cerca de 1,5 V. | Resistência VCC-GND de 168 Ohm na placa ruim contra 23 kOhm na outra; FAN4803 considerado morto. Eletrolíticos secos da fonte de standby também foram trocados. | CI encomendado; resultado não relatado | S8 |
| Mean Well SP-100-24 | Morta | Pino 7 (VCC) medido em curto; o dono tinha instalado um soquete; uma resposta alerta que soquetes podem causar falhas de contato em fontes. | Não relatado | S10 |
| Mean Well AD-155C | Sem saída; capacitor principal carrega; CI tem alimentação; optos testam bons | Nada identificado. | Não relatado | S9 |
| Mean Well LPP-100-48 | Sem saída, transformador silencioso; mais de 300 V no capacitor principal; lado secundário comprovado bom com fonte externa | Nada visível sem login. | Desconhecido | S11 |

Leitura do conjunto: os suspeitos recorrentes são (a) resistores de partida, (b) a passagem para a auto-alimentação, (c) um CI morto que carrega o VCC. Nenhum dos tópicos documenta uma falha de partida intermitente rastreada até uma peça identificada.

## 9. Disponibilidade, substitutos, falsificações

| Afirmação | Rótulo | Fonte |
|---|---|---|
| A Digi-Key mostra o FAN4803CP2 (DIP-8) com Part Status "Obsolete" e afirma que não é mais fabricado; nenhum substituto é sugerido na parte visível da página. | VERIFICADO | S12 |
| Mesma situação para o FAN4803CS2 (SOIC-8). | VERIFICADO | S13 |
| A página de distribuidores do datasheet com marca ON lista o número de pedido FAN4803CP2_NA3E220. | VERIFICADO | S1 última página |
| Um aviso de descontinuação Fairchild P318A (março de 2013) aparece como documento relacionado ao FAN4803CP2_NA3E220; a página não diz se a peça é coberta. | VERIFICADO (o link existe) / NÃO VERIFICADO (cobertura) | S14 |
| A URL de produto da onsemi para o FAN4803 agora cai na tabela genérica de controladores PFC. | VERIFICADO | https://www.onsemi.com/products/power-management/ac-dc-power-conversion/power-factor-controllers/fan4803 |
| O ML4803CP-2 é o mesmo dispositivo com a marca anterior: mesma pinagem, limiares e frequências; pequenas diferenças em alguns limites (seção 1). Usável como substituto. | DEDUÇÃO a partir de comparação VERIFICADA dos datasheets | S1, S3 |
| O Champion CM6803 diz que foi "designed to replace FAN4803", mas não é substituto direto: pinagem 1 GND, 2 ISENSE, 3 VEAO, 4 VFB, 5 DC ILIMIT, 6 VCC, 7 PFC OUT, 8 PWM OUT; só SOP-8; 67 kHz nos dois estágios; amplificador de erro com entrada de tensão (VFB de 2,5 V) em vez do dreno de corrente de um pino; sem zener interno. | VERIFICADO | S6 |
| As peças da família FAN4800 / ML4800 / CM6800 têm 16 pinos e só são compatíveis pino a pino entre si. | NÃO VERIFICADO (trecho de busca do datasheet onsemi FAN4800AS) | https://www.onsemi.com/download/data-sheet/pdf/fan4801s-d.pdf |
| Não foi encontrada segunda fonte compatível pino a pino para o FAN4803 -2 em DIP-8. | VERIFICADO (ausência nas minhas buscas) | - |
| As peças são oferecidas por brokers e marketplaces (eBay, MercadoLivre, Ariat, Conevo e semelhantes). | NÃO VERIFICADO (apenas trechos de busca) | - |
| Não foi encontrado relato publicado de falsificação específico do FAN4803. Com uma peça obsoleta vendida só por brokers, o risco é real, mas não documentado. | VERIFICADO (ausência) + DEDUÇÃO | - |
| Teste prático de aceitação para um CI comprado, a partir dos números do datasheet: numa fonte de bancada com as saídas sem carga ele deve consumir cerca de 0,2 mA abaixo da ligação, ligar perto de 12 V, consumir cerca de 2,5 mA, desligar perto de 9,1 V e mostrar 67 kHz no pino 1 e 134 kHz no pino 8 para um -2. Um -1 remarcado mostraria 67 kHz no pino 8. | DEDUÇÃO a partir de S1 | S1 |

## 10. Contexto do PPQ-1003 que envolve o controlador (S16)

- Tempo de setup de 800 ms e tempo de subida de 50 ms em plena carga; hold-up de 18 ms típico. RELATO via ferramenta de resumo.
- Sobrecarga: 105 a 135 % da potência nominal, limitação de corrente constante com recuperação automática. Sobretensão: a saída desliga e precisa religar a rede elétrica. RELATO via ferramenta de resumo.
- As faixas de corrente extraídas dão CH1 0-15 A, CH2 2-15 A, CH3 0,2-3 A, CH4 0-1 A para os modelos C e D. Se estiver correto, o trilho de 5 V tem carga mínima de 2 A e o de 12 V, de 0,2 A. NÃO VERIFICADO: a extração estava truncada; conferir o PDF a olho. Isso importa porque um scanner no seu primeiro segundo pode carregar o trilho de 5 V abaixo do mínimo, o que piora a regulação cruzada dos outros trilhos numa fonte quádrupla de malha única (a última oração é DEDUÇÃO).

## 11. Sintoma -> peça provável -> como verificar

Segurança: o lado primário fica em cerca de 380 V e continua carregado depois de desconectado da tomada. Usar transformador isolador ou ponta de prova diferencial para qualquer medição com osciloscópio no primário; descarregar o capacitor do barramento antes de medir resistências. Os limiares abaixo são os números de S1.

| Sintoma | Peça provável | Verificação com multímetro | Verificação com osciloscópio |
|---|---|---|---|
| Trilhos sobem aos trancos ou com atraso ao ligar a rede; a carga só inicia depois de reconectar o DC | Eletrolítico reservatório do VCC (capacitância baixa / ESR alta) | Medir capacitância e ESR fora do circuito; comparar com o valor impresso. Tensão DC no pino 7 em funcionamento deve ficar entre os 12 V de ligação e os 15,5 V mínimos da OVP. | Pino 7 ao ligar a rede, disparo único, 100 a 500 ms/div: um dente de serra entre cerca de 12 V e 9 V significa hiccup. Saudável: uma subida até 12 V, uma queda leve, depois um nível estável. |
| Atraso longo ou variável antes de qualquer coisa acontecer; às vezes nunca parte | Resistores de partida do barramento subiram de valor ou abriram | Descarregar o barramento, levantar uma ponta, medir cada resistor contra o código de cores. Resistores de alto valor e alta tensão só medem certo no circuito por sorte. | Inclinação da rampa no pino 7 ao ligar a rede: comparar com a inclinação esperada por R e C; uma rampa que achata abaixo de 12 V significa que a alimentação mal supera a corrente de partida. |
| Parte, funciona uma fração de segundo, cai, repete, mesmo com capacitor de VCC novo | Caminho de bootstrap: resistor em série do enrolamento, diodos retificadores, capacitores de acoplamento | Teste de diodo nos dois retificadores; ohms no resistor em série; capacitância dos capacitores de acoplamento; continuidade do enrolamento auxiliar. | Nó do enrolamento durante uma tentativa de partida: deve haver rajadas de 67 kHz; o pino 7 deve subir com elas. Sem subida = caminho de bootstrap aberto. |
| VCC preso em nível baixo (1 a 2 V) com resistores de partida bons | CI em curto no VCC, zener de VCC com fuga ou cerâmico com fuga no pino 7 | Desligado: ohms do pino 7 ao pino 2. Um relato tinha 168 Ohm num CI morto contra 23 kOhm numa placa boa (S8). Levantar o zener e os cerâmicos um de cada vez. | Não é necessário. |
| Trilhos sobem, mas com degrau, sobressinal ou queda nos primeiros 50 a 100 ms | PWM partindo com o barramento sem boost e sem soft start; capacitor principal cansado; capacitor de soft start do secundário | Capacitância/ESR do capacitor principal e do capacitor de soft start do secundário perto do TL431/opto. | Dois canais: trilho de 5 V (ou 3,3 V) e tensão do barramento (ponta diferencial) ao ligar a rede. Procurar subida não monotônica no trilho enquanto o barramento ainda sobe do pico da linha até cerca de 380 V. |
| O PFC nunca faz boost (barramento fica no pico da linha), mas as saídas funcionam com carga leve | Rede do VEAO: cadeia de resistores de programação aberta, capacitor de compensação ou zener com fuga; caminho de portão do MOSFET do PFC | Resistores da cadeia fora do circuito; DC no pino 4 em funcionamento deve estar perto de 5 V (faixa de 4 a 6 V). Pino 4 preso acima de 6,5 V = PFC mantido desligado. | Pino 1: pulsos de 67 kHz presentes ou não. |
| Barramento sobe e desce com carga leve; tique-taque | Rede de offset do ISENSE ou ciclos da OVP do VCC | DC no pino 7 oscilando até cerca de 16 V. | Pino 7 tocando 16 V repetidamente enquanto os pulsos do pino 1 param e voltam. |
| Saída cai sob carga, boa com carga leve | Resistor de medição do PWM subiu de valor, filtro no pino 6, ou opto/VDC | Ohms do resistor de medição do primário (abaixo de 1 ohm; usar 4 fios ou comparar com uma peça conhecida). | Pico da rampa no pino 6 chegando a 1,5 V = limite ciclo a ciclo ativo. O nível do pino 5 mostra o que a malha está pedindo. |
| CI substituto errado instalado (-1 no lugar de -2) | Versão do controlador | - | Frequência do pino 8: cerca de 134 kHz para um -2, cerca de 67 kHz para um -1. O pino 1 fica em cerca de 67 kHz nos dois. |
| Tudo no primário parece certo, a carga ainda falha na primeira energização | Carga mínima ou sequenciamento do secundário de múltiplas saídas, não o controlador | Tensões dos trilhos com a carga real em repouso contra uma carga de teste no 5 V. | Os quatro trilhos ao ligar a rede numa só tela: ordem, tempo de subida, sobressinal. |

Ordem de trabalho sugerida pelo que está acima: primeiro medir no osciloscópio o pino 7 e um trilho lógico ao ligar a rede; essa única captura separa "hiccup do controlador" de "partida limpa, mas forma ruim do trilho".

## 12. Não encontrado

- Nenhuma nota de aplicação ou projeto de referência Fairchild/onsemi dedicado ao FAN4803, e nenhuma nota de aplicação ou guia de kit de avaliação Micro Linear para o ML4803. A AN-42047 só usa o FAN4803 como exemplo de PFC por modelagem da corrente de entrada; a AN-8027 é para a família FAN480X de 16 pinos.
- Nenhuma declaração do fabricante sobre dimensionamento do capacitor de VCC, capacitância mínima, valor do resistor de descarga ou tolerância permitida, além dos valores da Fig. 12.
- Nenhuma descrição da "brownout protection" declarada na lista de características.
- Nenhum texto do datasheet sobre soft start do PWM; a ausência é coerente com a lista de acréscimos da Champion, mas a Fairchild nunca afirma "não há".
- Só uma revisão do FAN4803 pôde ser datada (REV. 1.2.3, 11/2/04). A segunda cópia do Mouser e a cópia ML4803 da RS foram lidas como texto sem rodapés; não consegui determinar seus números de revisão nem montar um histórico de revisões.
- O datasheet completo Micro Linear ML4803 (13 páginas, fevereiro de 1999) foi lido só em parte (página 8) no site de imagens de páginas; a cópia da RS foi lida inteira como texto.
- Nenhum esquema do PPQ-1003D nem de qualquer modelo PPQ/PQ; nenhum designador ou valor de resistor de partida ou capacitor de VCC para esta placa.
- Nenhum relato de reparo de PPQ-1003 e nenhum relato, em lugar nenhum, que rastreie uma fonte FAN4803 com partida intermitente até uma peça confirmada.
- Nenhum caso documentado de FAN4803 falsificado; nenhum alerta de falsificação do fabricante para esta peça.
- Nenhum substituto compatível pino a pino além do próprio ML4803.
- Ciclo de vida: nenhum aviso de fim de vida datado confirmado para o FAN4803CP-2; só a situação "Obsolete" no distribuidor.
- Páginas que não puderam ser lidas: manualmachine.com (verificação anti-robô), pdf.elecfans.com (WAF), endless-sphere "repairing meanwell power supplies" (acesso negado), tópico do whirlpool.net.au mencionando FAN4803-CP1 (robots), FAQ do tw-meanwell.com (inacessível), pergunta 652964 do electronics.stackexchange com esquema de fonte FAN4803 (bloqueada), página 2 e todas as respostas do tópico mydigit.cn (login).
- O download direto de PDF por curl é bloqueado pelo proxy do ambiente; os PDFs foram obtidos pela ferramenta de scraping.

## 13. Registro de buscas (mais de 30 consultas)

Inglês: FAN4803 datasheet; ML4803 datasheet; FAN4803/ML4803 application note and reference design; -1 vs -2 difference; FAN4803 repair not starting VCC capacitor; ML4803 evaluation board; CM6803 pin compatible; FAN4803/ML4803 forum start-up resistor; Mean Well PPQ-1003D repair; "FAN4803" no start / intermittent; "ML4803" start-up problem forum; onsemi FAN4803CP-2 obsolete; FAN4803 counterfeit / fake; ML4803 evaluation kit; StackExchange FAN4803; PPQ-1003 specification; Mean Well FAN4803 start-up resistors hiccup; FAN4803 equivalent / pin compatible; site:badcaps.net FAN4803; FAN4803 lifecycle Digi-Key/Mouser; FAN4803 end of life PCN; ML4803/FAN4803 bleed resistor bootstrap; bootstrap start-up UVLO capacitor sizing; FAN4803 PWM starts before PFC; Digi-Key FAN4803CP-2 status; Mean Well intermittent start start-up resistor.
Russo: "FAN4803 ремонт блок питания не запускается"; "FAN4803 БП ремонт не стартует / дежурка"; ML4803/FAN4803 Mean Well запуск резисторы.
Chinês: "FAN4803 电源 不启动 维修 启动电阻 VCC 电容"; "FAN4803 维修 电源 无输出 / 不起振 / 打嗝"; "明纬 电源 FAN4803 启动电阻 变值".
Alemão: "FAN4803 Netzteil Reparatur startet nicht". Português: "FAN4803 fonte chaveada não liga conserto". Polonês: "FAN4803 zasilacz naprawa nie startuje".
