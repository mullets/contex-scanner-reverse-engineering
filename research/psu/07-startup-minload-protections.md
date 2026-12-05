# 07 - Partida, carga mínima e comportamento das proteções (Mean Well PPQ-1003D alimentando a placa principal de um scanner)

English version: [07-startup-minload-protections.en.md](07-startup-minload-protections.en.md)

## Resumo (pt-BR)

- O datasheet da PPQ-1003D confirma carga mínima de 2 A no +5 V e 0,2 A no +12 V; a proteção de sobrecarga é por **corrente constante com retorno automático** (não é "hiccup"), e a de sobretensão (3,3 V e 5 V) **desliga as saídas até religar a rede**.
- Consequência lógica: se o defeito some ao reconectar apenas o conector DC, com a rede ligada, um travamento de OVP é improvável, porque tirar a carga não rearma uma trava que exige desligar a rede. Isso é dedução, a confirmar no osciloscópio.
- As hipóteses mais fortes são: (a) a placa do scanner puxa menos de 2 A no +5 V enquanto está em reset, deixando a fonte fora da faixa garantida e os trilhos de 12 V/24 V fora de tolerância; (b) rampa lenta ou não monotônica (a fonte especifica 50 ms de subida, contra 0,1 a 20 ms de uma ATX), que o circuito de reset da placa não tolera; (c) contato ruim em terminais estanhados (Mini-Fit e também o JST VH da própria fonte).
- 4,95 V e 5,10 V estão ambos dentro de ±3 %; medições únicas com multímetro não distinguem nada. O sinal da diferença (tensão menor com a placa parada) não combina com queda em contato.
- Capacitores eletrolíticos envelhecidos (ESR alto, pior a frio) e o capacitor de VCC do FAN4803 podem causar tentativas repetidas de partida; isso aparece como dente de serra nas saídas.
- Reconectar o conector com a fonte ligada é arriscado: contatos estanhados não devem abrir/fechar corrente, a ordem dos pinos não é controlada e há sobretensão por ressonância.
- O plano de teste no final usa 4 canais no lado da placa, disparo único na subida do +5 V, e a mesma captura com a fonte ATX como referência.

## 0. Como ler este arquivo

Rótulos:

- **VERIFICADO**: lido numa página baixada nesta sessão. Duas fontes foram lidas em texto completo (PDF do datasheet da PPQ-1003, o artigo TDK-Lambda/Power Electronic Tips). As outras foram lidas por uma ferramenta de download que devolve uma extração da página, então detalhes de redação podem ter se perdido; os números citados aqui estavam nessas extrações.
- **RELATO**: visto apenas num resultado de busca ou afirmado por uma fonte que não abri.
- **NÃO VERIFICADO / DEDUÇÃO**: raciocínio de engenharia meu, não encontrado em fonte. Trate como hipótese.

As seções "Geral" são teoria válida para qualquer fonte off-line de várias saídas. As seções 1 e 7 são os únicos lugares com afirmações sobre este modelo específico ou este sintoma específico.

## 1. Fatos específicos do modelo (PPQ-1003D)

Fonte: especificação da série Mean Well PPQ-1003, título do arquivo "PPQ-1003-20150717", <https://media.onlinecomponents.com/productfiles/mf-mw/581ppq-1003-spec.pdf> (lido por inteiro).

| Item | Valor | Rótulo |
|---|---|---|
| CH1 3,3 V | nominal 10 A, faixa de 0 a 15 A, tolerância ±3 %, ajuste de 3,14 a 3,63 V | VERIFICADO |
| CH2 5 V | nominal 10 A, faixa de **2** a 15 A, tolerância ±3 % (4,85 a 5,15 V), ajuste de 4,75 a 5,5 V | VERIFICADO |
| CH3 12 V | nominal 2 A, faixa de **0,2** a 3 A, regulação de carga ±6 %; tolerância impressa como "+7,0, -2.0%" (muito provavelmente +7,0 / -2,0 %, ou seja, 11,76 a 12,84 V) | VERIFICADO (a leitura da tolerância é minha interpretação de uma célula truncada) |
| CH4 24 V | nominal 0,3 A, faixa de 0 a 1 A, tolerância ±6 % | VERIFICADO |
| Estabelecimento / subida | 800 ms / 50 ms, declarados a plena carga | VERIFICADO |
| Sobrecarga | 105 a 135 % da potência nominal, **limitação por corrente constante, recuperação automática** | VERIFICADO |
| Sobretensão | CH1 3,6 a 4,3 V, CH2 5,75 a 6,75 V; desliga as saídas, religar a alimentação para recuperar | VERIFICADO |
| Conectores DC na fonte | barras de pinos JST VH (carcaça de encaixe VHR, terminal SVH-21T-P1.1); 5 V nos pinos 1-3 de uma barra, 3,3 V nos pinos 1-3 e COM nos pinos 4-8 da outra | VERIFICADO |
| Saída de power-good | nenhuma listada | VERIFICADO (ausência) |
| Potência nominal, resfriamento | 114,2 W com ar forçado de 17 CFM; 70 % com convecção natural até 40 °C | VERIFICADO |

Notas que decorrem da tabela:

- O datasheet não cita modo hiccup para sobrecarga. Um padrão repetitivo de liga/desliga nesta unidade apontaria, portanto, para outra coisa que não a proteção de sobrecarga documentada, como um problema na alimentação do controlador (VCC). DEDUÇÃO.
- Os conectores DC da própria fonte são JST VH, então o Molex Mini-Fit 2x4 está no chicote ou no lado do scanner. Há pelo menos dois conjuntos de contatos encaixados em série por trilho, e os dois merecem o teste de queda em milivolts da seção 5. DEDUÇÃO.
- As duas leituras pontuais (4,95 V na falha, 5,10 V no sucesso) ficam dentro da faixa de ±3 %, então nenhuma delas é indicação de defeito por si só. Faixa VERIFICADA, conclusão por DEDUÇÃO.
- Um produto diferente, a PPQ-100 (B/C/D), tem proteção de sobrecarga por hiccup e trilhos diferentes; não misture os dois datasheets. VERIFICADO em <https://www.meanwellaustralia.com.au/sites/default/files/2024-09/MEAN%20WELL%20PPQ-100%20DATA%20SHEET.pdf>.

Controlador (FAN4803, datasheet Fairchild/onsemi, <https://www.mouser.co.uk/ds/2/308/FAN4803-1122286.pdf>), tudo VERIFICADO por extração:

- As seções de PFC e PWM partem ambas quando VCC chega a cerca de 12 V (11,5 a 12,5 V) e param em cerca de 9,1 V; histerese de cerca de 2,9 V.
- Comparador de sobretensão de VCC em cerca de 16,2 V para o acionamento do PFC e se rearma sozinho, não trava. VCC é usado como indicador indireto do barramento do PFC (cerca de 15 V em VCC para 400 V).
- O limite de corrente do PWM ("DC ILIMIT") é pulso a pulso, em cerca de 1,5 V; nenhum temporizador de hiccup é descrito.
- A versão "-2" roda o estágio PWM com o dobro da frequência do PFC (134 kHz contra 67 kHz).
- O esquema de exemplo do datasheet tem retificadores no secundário mais um indutor de saída, o que parece um estágio forward. O datasheet não nomeia a topologia, e não tenho esquema da PPQ-1003, então a topologia desta unidade é NÃO VERIFICADA.

Como a Mean Well implementa a OVP de saída com trava nesta unidade (SCR no secundário, opto para uma trava no primário etc.) é NÃO VERIFICADO; o próprio FAN4803 não tem OVP de saída com trava.

## 2. Geral: carga mínima e regulação cruzada

- O FAQ da Mean Well diz que unidades de várias saídas têm uma carga mínima por canal, listada como o limite inferior de "current range", e que sem ela a saída pode ficar instável ou sair da sua faixa de tolerância. VERIFICADO: <https://www.meanwell.com/qa.aspx?c=9> (Q3).
- Explicação da TDK-Lambda (lida por inteiro): só o canal principal é medido e realimentado pelo optoacoplador; os outros são "semirregulados". Com pouca carga no canal principal, a largura de pulso do conversor fica muito estreita e os trilhos auxiliares caem, mais ainda quando esses trilhos estão carregados; o exemplo deles é um trilho de 12 V caindo para cerca de 8 V. O padrão de carga oposto (principal com plena carga, auxiliares vazios) empurra um trilho de 12 V acima de 14 V. VERIFICADO: <https://www.powerelectronictips.com/helpful-tips-about-minimum-load-cross-regulation-specs/>. O mesmo artigo no blog da própria TDK-Lambda é RELATO: <https://www.us.lambda.tdk.com/resources/blogs/20120409.html>.
- Mesma fonte: operar abaixo da carga mínima normalmente não danifica a fonte, mas "can stress the user's equipment". VERIFICADO, mesma URL.
- A indutância de dispersão é a raiz usual da regulação cruzada ruim em flybacks de várias saídas; uma saída sem carga ao lado de uma com plena carga tende a subir. Os remédios são pré-cargas, pós-reguladores ou shunts ativos, ao custo de eficiência. VERIFICADO: ideia de circuito da Power Integrations <https://www.power.com/sites/default/files/documents/circuit-idea_20031104.pdf>; TI Power Tips (Brian King) <https://www.ti.com/lit/pdf/ssztcw3>, em que uma saída simulada com 10 mA sobe bastante em relação a uma irmã com 1 A.
- Uma revisão de projeto clássica da Unitrode acrescenta que mudar a carga numa saída do flyback desloca a outra pela energia da indutância de dispersão. VERIFICADO: <https://edgeworker.ti.com/lit/pdf/slup072>.
- Em conversores forward, o efeito equivalente é um indutor de saída entrando em modo descontínuo com carga leve, deixando aquela saída subir em direção à tensão de pico do secundário. NÃO VERIFICADO nesta sessão (minha busca por uma fonte primária não devolveu uma que eu conseguisse abrir); é material padrão de livro-texto.

O que isso significa durante a própria partida da carga (DEDUÇÃO, geral):

1. Uma placa digital mantida em reset, ou com seus conversores a jusante ainda não habilitados, pode puxar bem menos do que a corrente em funcionamento. Se isso estiver abaixo do mínimo da fonte, a fonte fica fora da sua faixa garantida justamente no intervalo em que os supervisores da placa decidem se a alimentação está boa.
2. Qual trilho se comporta mal depende de qual é medido. Auxiliares carregados caem quando o trilho medido está leve; auxiliares sem carga sobem quando o trilho medido está pesado.
3. Um degrau grande de carga (placa saindo do reset, motores ou lâmpada sendo ligados) move os trilhos semirregulados no outro sentido em milissegundos.

## 3. Geral: partida com cargas difíceis, tipos de proteção, trava contra recuperação automática

Tipos de proteção:

- A Mean Well lista proteção de sobrecarga por foldback, corrente constante, sobrepotência, hiccup e desligamento, e dois estilos de recuperação: automática, ou reaplicação manual da CA. VERIFICADO: <https://www.meanwell.com/qa.aspx?c=9> (Q13).
- A Mean Well afirma que motores, lâmpadas e cargas muito capacitivas puxam um surto ao ligar que pode fazer a partida falhar, e recomenda fontes com limitação por corrente constante para elas. VERIFICADO: <https://www.meanwell.com/qa.aspx?c=10> (Q9).
- Modo hiccup significa que a unidade desliga, espera e tenta de novo até a sobrecarga sumir, sem reset manual; esse é o contraste com a trava. VERIFICADO: <https://forum.digikey.com/t/what-is-hiccup-mode-hiccup-protection/4212>; um distribuidor da Mean Well descreve o intervalo entre tentativas como cerca de um segundo: <https://www.power-supplies-australia.com.au/blog/mean-well-power-supply-hiccup-mode>.

Conversores a jusante como cargas:

- O FAQ da Mean Well sobre drivers de LED DC-DC descreve a armadilha da potência constante: um driver tipo boost parte com cerca de metade da tensão nominal e então precisa de cerca do dobro da corrente nominal; se a fonte não consegue fornecer, o driver nunca parte. VERIFICADO: <https://www.meanwell.com/qa.aspx?c=10> (Q20). A mesma lógica vale para reguladores de ponto de carga numa placa lógica (DEDUÇÃO).
- White paper da TDK-Lambda sobre cargas não lineares: a corrente de inrush durante o próprio soft-start da fonte é curta e inofensiva, enquanto um banco de capacitores descarregado ligado a uma saída já regulada é o caso difícil; no exemplo deles, o repique de contato de um relé fez a fonte reiniciar três vezes. VERIFICADO: <https://emea.lambda.tdk.com/at/KB/How-to-handle-non-linear-loads-on-a-power-supply.pdf>.

Hiccup da alimentação do controlador (VCC), que não é uma proteção de sobrecarga:

- Nota de diagnóstico da TI para controladores off-line: o CI parte quando VDD passa o limiar de ligar e para quando VDD cai até o limiar de desligar; se o enrolamento auxiliar ainda não assumiu até lá, a unidade cicla. Mais capacitância em VDD, menos capacitância de saída ou uma subida mais rápida da saída ajudam. Plena carga em modo de corrente constante é chamada de caso de partida mais difícil. VERIFICADO: <https://ti.com/lit/SLUA783>.
- Aplicado a um projeto com FAN4803, o ciclo ficaria entre cerca de 12 V e 9,1 V em VCC. DEDUÇÃO a partir dos limiares do datasheet na seção 1.

Trava de sobretensão:

- A OVP com trava fica desligada até a alimentação de entrada ser removida e reaplicada. VERIFICADO na nota de projeto 012 da Flex: <https://flex.com/downloads/dn012-ouput-overvoltage-protection>; o FAQ da TDK sobre uma OVP externa tipo trava diz que a entrada precisa ser derrubada por um instante para liberá-la e avisa que oscilação da entrada ao ligar pode causar disparos falsos: <https://product.tdk.com/de/contact/faq/power-supplies-0047.html>.
- A TDK lista gatilhos típicos de OVP: saída ajustada alta demais, linhas de medição abertas, ou tensão injetada de fora. VERIFICADO: <https://product.tdk.com/en/contact/faq/power-supplies-0094.html>.
- O Switchmode Power Supply Handbook de Billings tem um capítulo sobre sobressinal ao ligar: a saída pode passar do ponto de ajuste antes de a malha assumir o controle, mesmo com soft-start, por "race conditions in the control circuit". VERIFICADO (só trecho): <https://www.globalspec.com/reference/78996/203279/chapter-10-turn-on-voltage-overshoot-prevention>. Que esse sobressinal é maior com carga leve é conhecimento comum, mas NÃO VERIFICADO aqui.

Reconectar o lado DC liberaria uma trava de OVP? (DEDUÇÃO)

- Uma trava que o datasheet diz precisar de "re-power on" mantém seu estado com energia do lado CA (VCC do primário mantido vivo pelo resistor de partida, ou um SCR no secundário segurado por um trilho ainda alimentado). Tirar a carga não remove essa energia. Então, com a CA ligada, reconectar o conector DC não deveria trazer as saídas de volta.
- Portanto: se o scanner volta a funcionar só com a reconexão DC, sem a CA ter sido interrompida, uma OVP travada é causa improvável. Se as saídas forem encontradas em 0 V e só um desliga/liga da CA as restaurar, a trava de OVP vira a principal suspeita.
- Exceção a ter em mente: se a chave da rede fica no scanner e a pessoa também a aciona enquanto reconecta, as duas ações se confundem. A matriz de teste da seção 8 as separa.

Por que reconectar o conector DC com a fonte ligada pode fazer um sistema marginal partir (DEDUÇÃO, salvo indicação):

- A fonte já está regulada e o soft-start dela já terminou, então a placa vê uma borda rápida em vez de uma rampa de 50 ms. Uma placa que faz reset errado numa rampa lenta ou não monotônica pode fazer reset certo numa rápida.
- A capacitância descarregada da placa é uma carga momentânea grande. Isso satisfaz a carga mínima por um instante, e o white paper da TDK mostra que essa capacitância chaveada pode até forçar a fonte a reiniciar (VERIFICADO acima).
- O repique dos contatos dá vários ciclos de liga/desliga em poucos milissegundos; um deles pode cair na janela que o circuito de reset aceita.
- A raspagem nova nos terminais reduz a resistência de contato por um tempo (seção 5).

## 4. Geral: rampas não monotônicas, soft-start, capacitores envelhecidos

- Analog Devices sobre power-on reset: as rampas de alimentação devem ser monotônicas; quedas perto de um limiar de POR causam falhas, e como os limiares variam 20 % ou mais entre peças, a mesma rampa pode funcionar numa unidade e falhar noutra. Rampas lentas, de cerca de 100 ms, também podem ser um problema. Carga residual que mantém o trilho acima do limiar inferior de POR impede um reset adequado na tentativa seguinte. VERIFICADO: <https://www.analog.com/en/resources/analog-dialogue/articles/powering-ics-on-and-off.html>.
- O ponto da carga residual importa nas novas tentativas: um desliga/liga rápido pode falhar onde um tempo desligado mais longo funciona. DEDUÇÃO.
- Referência do que a placa do scanner aceita da fonte de PC: o guia de projeto Intel ATX12V exige que cada saída suba em 0,1 a 20 ms, com inclinação positiva suave de 10 % a 90 %, sobressinal ao ligar abaixo de 10 %, e um sinal PWR_OK atrasado 100 a 500 ms depois de os trilhos estarem bons. VERIFICADO: <https://www.manualsdir.com/manuals/128310/intel-atx12v.html?page=25> e <https://www.manualslib.com/manual/77811/Intel-Atx12v.html?page=23>.
- Comparação (DEDUÇÃO): a subida de 50 ms da PPQ-1003D é 2,5 vezes mais lenta que a rampa ATX mais lenta permitida e não tem garantia de monotonicidade nem linha de power-good. Uma placa projetada para alimentação tipo ATX pode depender de propriedades que a unidade de quadro aberto nunca prometeu.
- Capacitores eletrolíticos: as notas técnicas da Rubycon dizem que o fim de vida aparece como capacitância caindo e tan delta/ESR subindo, causados principalmente por perda de eletrólito pela vedação e acelerados pelo calor (a vida cerca de dobra a cada 10 °C a menos); em temperatura baixa, a capacitância cai e a ESR sobe ainda mais. VERIFICADO: <https://www.mouser.com/pdfDocs/al-technical-note_en.pdf>.
- Efeitos de capacitores envelhecidos na partida (DEDUÇÃO): ESR alta nos capacitores de saída acrescenta ripple e falhas em forma de degrau na rampa e muda o amortecimento da malha, o que pode acrescentar sobressinal ou oscilação. Um capacitor de VCC seco armazena energia de menos para levar o controlador do limiar de partida até o ponto em que o enrolamento auxiliar o alimenta, dando o ciclo de VCC da seção 3. Os dois pioram a frio, o que combina com "falha na primeira energização, funciona depois de várias tentativas", conforme as peças esquentam um pouco. A unidade trabalha a 70 % do nominal sem ar forçado (seção 1), então o histórico de temperatura dos capacitores é relevante.

## 5. Geral: contatos Mini-Fit Jr, fretting, queda em milivolts

Especificação de produto Molex PS-5556-001 (Mini-Fit Jr), VERIFICADO: <https://www.farnell.com/datasheets/328793.pdf>:

- Resistência de contato de 10 mΩ máxima quando novo, 20 mΩ máxima após os testes de durabilidade e ambientais.
- O teste de durabilidade é de apenas 30 ciclos de encaixe.
- Corrente nominal para 7 a 10 circuitos: 7 A por circuito com fio 16 ou 18 AWG e terminais de latão (6 A de bronze fosforoso), 5 A com 20 AWG, 4 A com 22 AWG; o critério é uma elevação de temperatura de 30 °C.
- Teste de resistência em baixo nível: 20 mV máximo, 100 mA, descontada a resistência do fio.

Comportamento do estanhado:

- A corrosão por fretting é descrita como o principal mecanismo de degradação de conectores estanhados: micromovimentos por vibração ou ciclagem térmica quebram o óxido, o estanho novo reoxida, os detritos se acumulam, e a resistência sobe de cerca de um miliohm para dezenas de miliohms, ohms, ou circuito aberto. Picos curtos de resistência alta aparecem antes de a média mudar. VERIFICADO: <https://www.connectorsupplier.com/?p=7033>.
- "Tin Commandments" da AMP: pelo menos 100 g de força normal, raspagem no encaixe para quebrar o óxido, lubrificar quando a estabilidade não for garantida, o desgaste vira preocupação por volta de 50 ciclos, e contatos de estanho não devem abrir nem fechar corrente, porque o estanho não resiste a arco. VERIFICADO: <https://www.mikrocontroller.net/attachment/388232/Amp_-_Zinnkontakte_sncomrep.pdf>.
- Que reencaixar restaura temporariamente um contato de estanho com fretting decorre do mecanismo de raspagem, mas não estava afirmado numa fonte que li. DEDUÇÃO.

Contas para este caso (DEDUÇÃO):

- Com 20 mΩ, 5 A num contato derrubam 100 mV. Os caminhos de ida e de retorno se somam, e o conjunto JST VH na fonte soma de novo.
- Um Mini-Fit 2x4 levando 10 A num trilho precisa de pelo menos dois pinos por trilho para ficar dentro dos 7 A nominais; um único pino frouxo sobrecarrega o vizinho.
- Porém, as leituras relatadas vão no sentido errado para uma simples queda no contato: uma placa parada puxa menos corrente, então uma queda resistiva seria menor e a tensão, maior. A leitura menor nas partidas com falha aponta mais para um efeito de regulação/estado da carga do que para resistência de contato, a menos que o contato esteja tão ruim que a placa sofra subtensão durante a corrente de inrush. Onde as pontas do multímetro foram colocadas (lado da fonte ou lado da placa) decide isso.

Como medir a queda em milivolts por contato:

1. Faça o scanner funcionar (ou uma carga resistiva) para que passe uma corrente estável conhecida; meça a corrente com um alicate ou um shunt em série.
2. Meça milivolts DC do barril de crimpagem do fio de um lado até o pino da placa ou a crimpagem do outro lado do mesmo contato, medindo por trás sem desconectar. Faça isso em cada pino de alimentação e em cada pino COM.
3. R = V / I. Compare com 10 mΩ (novo) e 20 mΩ (limite envelhecido). Pinos do mesmo trilho devem marcar parecido; o que destoar é o ruim.
4. Repita mexendo suavemente no chicote. Uma leitura que salta indica um terminal frouxo ou com fretting.
5. Faça o mesmo nas barras de pinos JST VH da fonte.

## 6. Geral: riscos de reconectar o conector DC com a fonte ligada

- Nota de aplicação TI SLUAAL8: ligar uma fonte energizada numa placa forma um circuito RLC entre a indutância do cabo e a capacitância de entrada, gerando picos e oscilação que podem passar dos limites dos pinos; cabos mais longos pioram, e só resistência em série (snubber) ou grampeadores (TVS/Zener) controlam. VERIFICADO: <https://ti.com/lit/pdf/sluaal8>.
- Analog Devices: as sequências de alimentação recomendadas devem ser respeitadas; sinais ou trilhos presentes num CI sem alimentação podem ligar estruturas de proteção e fazer correntes grandes passarem por outros pinos, com possível dano. VERIFICADO: <https://www.analog.com/en/resources/analog-dialogue/articles/powering-ics-on-and-off.html>.
- Uma carcaça Mini-Fit não tem pinos escalonados, então a ordem em que 3,3 V, 5 V, 12 V, 24 V e COM fazem contato durante uma inserção com a fonte ligada é aleatória. Um trilho chegando antes do terra, ou 12 V/24 V antes dos trilhos lógicos, é exatamente a violação de sequência acima. DEDUÇÃO.
- Arco nos terminais de estanho desgasta o revestimento (Tin Commandments, VERIFICADO acima), então cada reconexão com a fonte ligada piora o contato; 30 ciclos é a durabilidade testada (Molex, VERIFICADO acima).
- No lado da fonte, um banco de capacitores descarregado chaveado numa saída regulada pode levar a fonte à proteção e fazê-la reiniciar (white paper da TDK, VERIFICADO acima). Com uma OVP de trava, qualquer sobressinal durante a recuperação desse degrau é uma possível fonte de disparo. DEDUÇÃO.

Consequência prática: pare de usar a reconexão com a fonte ligada como contorno. Se for preciso reiniciar, desligue a CA, espere os trilhos caírem para perto de 0 V e então ligue.

## 7. Mecanismos candidatos para este sintoma (DEDUÇÃO, ordenados pelo encaixe com as evidências até agora)

| # | Mecanismo | Encaixa | Não encaixa / ponto em aberto |
|---|---|---|---|
| 1 | 5 V abaixo do mínimo de 2 A enquanto a placa está em reset, então os trilhos semirregulados ficam fora da faixa no momento em que a placa os verifica | A ATX funciona; cargas mínimas do datasheet; a reconexão a quente dá uma carga momentânea | Precisa da corrente em repouso da placa no 5 V; desconhecida |
| 2 | Rampa lenta ou não monotônica que o circuito de reset da placa trata mal | Subida de 50 ms contra 0,1 a 20 ms na ATX; sem power-good; a reconexão a quente dá uma borda rápida | Precisa de prova no osciloscópio |
| 3 | Sensibilidade a reset/sequenciamento no lado da carga (ordem relativa de 3,3 V, 5 V, 12 V) | A ATX tem temporização definida e PWR_OK | Pode ser a mesma coisa que o 2, vista pela placa |
| 4 | Capacitores envelhecidos: ciclagem de VCC ou rampa irregular, pior a frio | Padrão de "várias tentativas" | Normalmente falharia também sem reconexão, só esperando |
| 5 | Contato do conector (Mini-Fit e JST VH) | Reconectar ajuda; terminais de estanho; contagem de ciclos já alta | Leitura de tensão vai no sentido errado; o teste com a ATX pode ter usado o mesmo Mini-Fit no lado da placa |
| 6 | Trava de OVP por sobressinal na partida | A trava existe; carga leve aumenta o risco de sobressinal | Só a reconexão DC não deveria liberá-la; 4,95 V presentes numa partida com falha significam que a fonte não estava travada desligada naquele momento |

O ponto 6 merece destaque: uma leitura de 4,95 V no +5 V durante uma partida com falha significa que a fonte estava funcionando. Uma OVP travada mostraria cerca de 0 V. Então, pelo menos aquela partida com falha não foi uma trava de OVP. (Com base numa única leitura relatada.)

## 8. Plano de teste com osciloscópio

Montagem comum:

- Meça apenas o lado secundário (DC) com um osciloscópio aterrado. O primário desta fonte fica na rede retificada e em cerca de 380 a 400 V no barramento do PFC. A linha H abaixo precisa de uma ponta diferencial isolada; pule-a se não tiver uma.
- Pontas 10:1, fio de terra mais curto (mola), limite de banda de 20 MHz, acoplamento DC, aquisição em detecção de pico ou alta resolução, maior profundidade de memória.
- Meça no lado da placa do scanner do Mini-Fit, salvo quando a linha disser outra coisa. Todos os terras no pino COM da placa.
- Disparo único, 10 a 20 % de pré-disparo. Registre pelo menos 10 partidas a frio (unidade desligada por 10 minutos ou mais) e salve toda partida com falha mais duas boas.
- Primeiro capture os mesmos canais com a fonte ATX. Essa é a referência de forma de rampa, ordem dos trilhos e temporização que a placa sabidamente aceita.
- Limites de aprovação do datasheet: 5 V 4,85 a 5,15 V; 3,3 V 3,20 a 3,40 V; 12 V cerca de 11,76 a 12,84 V; 24 V 22,56 a 25,44 V; zonas de OVP de 5,75 V e 3,6 V para cima.

Matriz de bancada antes do trabalho com o osciloscópio (separa a trava do resto):

| Ação após uma partida com falha | As saídas voltam? | Significado |
|---|---|---|
| Medir os trilhos na barra de pinos da fonte, sem tocar em nada | todos em cerca de 0 V | a fonte está desligada: trava (OVP) ou não está partindo |
| Medir os trilhos na barra de pinos da fonte, sem tocar em nada | trilhos presentes e na faixa | a fonte funciona; o defeito é rampa, regulação cruzada, contato ou reset da placa |
| Ciclar só a CA, conector DC intocado, 30 s desligada | parte | trava ou temporização de reset; não é contato |
| Reconectar só o DC, CA nunca interrompida | parte | não é trava de OVP; rampa/carga mínima/contato/placa |
| Deixar tudo quieto por 1 a 2 minutos | parte sozinha | ciclagem de tentativas (hiccup de VCC) ou efeito térmico/de capacitor |

Plano do osciloscópio:

| Linha | Mecanismo testado | Canais (ponto de medição) | Disparo | Base de tempo | Assinatura que confirma | Assinatura que exclui | Verificação cruzada |
|---|---|---|---|---|---|---|---|
| A | Referência, todos os mecanismos | CH1 +5 V, CH2 +3,3 V, CH3 +12 V, CH4 +24 V (25 V na tela exige 5 V/div) | Único, CH1 subindo, 1 V | 200 ms/div, depois zoom para 10 ms/div | Qualquer diferença entre partidas com falha e boas, e em relação à captura da ATX | Partidas com falha e boas idênticas nos quatro trilhos: o problema não está nos trilhos | Sobrepor com a referência ATX |
| B | Trava de OVP | CH1 +5 V, CH2 +3,3 V, CH3 +12 V; detecção de pico ligada | Único, CH1 subindo 1 V; segunda rodada: CH1 subindo em 5,6 V e CH2 subindo em 3,55 V, para pegar só sobressinais | 20 ms/div para a borda; 500 ms/div para ver o que vem depois | Pico acima de 5,75 V no 5 V ou 3,6 V no 3,3 V, e então todos os trilhos caem juntos a 0 V e ficam lá até a CA ser ciclada | Trilhos ficam na faixa numa partida com falha; ou as saídas voltam só com a reconexão DC | Repetir com um resistor de 2,2 Ω 25 W no 5 V (cerca de 2,3 A): o sobressinal deve diminuir |
| C | UVLO / hiccup de VCC (visão pelo secundário) | CH1 +5 V, CH2 +12 V | Auto, modo rolagem; ou único no CH1 subindo 0,5 V | 500 ms/div a 1 s/div, janela de 10 s | Dente de serra repetitivo: trilhos sobem parte do caminho, desabam, tentam de novo num período constante (décimos de segundo a segundos) | Uma subida limpa e uma linha reta depois | Contar as tentativas; aquecer a fonte com um secador de cabelo (sem deixar quente) e ver se as partidas a frio melhoram; testar a ESR dos capacitores de saída e de VCC com a fonte desligada e descarregada |
| D | Rampa lenta ou não monotônica | CH1 +5 V, CH2 +3,3 V, CH3 linha de reset da placa ou saída do supervisor, se acessível | Único, CH1 subindo 0,5 V | 10 ms/div (5 ms/div para detalhe) | Patamar, queda ou degrau entre 10 % e 90 %; tempo de 10 a 90 % bem acima de 20 ms; reset liberado antes de os trilhos estarem na faixa; ordem de 3,3 V/5 V diferente da ATX | Subida suave e monotônica nas partidas com falha, mesma ordem de trilhos da ATX | Medir 10 a 90 % com cursores em cinco partidas boas e cinco com falha |
| E | Regulação cruzada / carga mínima | CH1 +5 V, CH2 +12 V, CH3 +24 V, CH4 corrente no fio de 5 V (ponta de alicate) ou tensão sobre um shunt de 10 mΩ | Único, CH1 subindo 1 V | 100 ms/div, janela de 2 s | Corrente de 5 V fica abaixo de 2 A enquanto a placa espera; 12 V ou 24 V fora da faixa ou derivando nesse intervalo; trilhos entram na faixa de repente quando a corrente sobe | Corrente de 5 V acima de 2 A dentro do tempo de subida e todos os trilhos na faixa | Acrescentar pré-cargas: 2,2 Ω 25 W no 5 V e 56 Ω 5 W no 12 V (cerca de 0,21 A). Se as falhas pararem em 20 partidas a frio, esta linha está confirmada |
| F | Contato do conector | CH1 +5 V no pino da barra da fonte, CH2 +5 V no pino da placa do scanner; função matemática CH1 menos CH2. Depois o mesmo para COM (COM da fonte contra COM da placa) | Modo normal, CH2 descendo em 4,6 V (queda); ou traço matemático acima de 150 mV | 1 ms/div para falhas rápidas; 200 ms/div para a partida | O traço matemático mostra degraus, picos ou mais de cerca de 20 mV por ampère por par de contatos; quedas no lado da placa que não aparecem no lado da fonte; mudanças quando se mexe no chicote | Os dois lados acompanham com diferença de poucas dezenas de milivolts durante o inrush e ao mexer | Método de queda DC em milivolts da seção 5 em todos os pinos; inspecionar os terminais em busca de marcas escuras de fretting, descoloração por calor, soquetes abertos |
| G | Problema de reset no lado da carga | CH1 +5 V, CH2 +3,3 V (lado da placa), CH3 linha de reset, CH4 saída de um regulador a jusante ou o clock da CPU | Único, CH1 subindo 1 V | 50 ms/div, depois zoom | Trilhos limpos, monotônicos e na faixa, e mesmo assim o reset nunca é liberado, é liberado cedo demais, ou o regulador a jusante fica desligado; o comportamento difere da captura da ATX só na temporização | Reset e trilhos a jusante se comportam igual nas partidas com falha e boas | Segurar a placa em reset à mão (se houver um pino de reset) e liberar 1 s depois da alimentação: se aí ela sempre inicializar, a placa precisa de um supervisor ou de um atraso de power-good |
| H | Hiccup de VCC, confirmação no primário (opcional, só com ponta diferencial) | CH1 VCC do FAN4803 contra o terra do primário por uma ponta diferencial isolada; CH2 +5 V | Único, CH2 subindo 0,5 V, ou modo rolagem | 200 ms/div | VCC sobe até cerca de 12 V, cai até cerca de 9 V, repete; as saídas acompanham cada tentativa | VCC sobe uma vez a 12 V ou mais e fica entre cerca de 12 V e 16 V | Trocar o eletrolítico de VCC e repetir |
| I | O próprio evento de reconexão a quente (uma captura só, para documentar o risco) | CH1 +5 V, CH2 +3,3 V, CH3 +12 V na placa | Único, CH1 subindo 1 V | 100 µs/div a 1 ms/div | Repique (várias bordas em milissegundos), oscilação acima do trilho, trilhos chegando em ordem aleatória | n/a | Comparar a velocidade da borda com as linhas A e D: se só uma borda rápida faz a placa inicializar, as linhas D e G são a causa |

Ordem de decisão depois das capturas (DEDUÇÃO):

1. Trilhos em 0 V depois de uma falha e sobressinal visto na linha B: trava de OVP. Direção do remédio: pré-carga no 5 V, verificar o ajuste dos trimpots, verificar os capacitores de saída.
2. Dente de serra na linha C: alimentação do controlador ou capacitores de saída. Direção do remédio: trocar os eletrolíticos (VCC primeiro).
3. Linha E confirmada: resistores de pré-carga permanentes ou uma fonte sem carga mínima.
4. Linha F confirmada: terminais e carcaça novos, número correto de pinos por trilho, nada mais de reconexão com a fonte ligada.
5. Linhas D ou G confirmadas com comportamento limpo da fonte: acrescentar um supervisor de reset ou um enable atrasado na placa, ou usar uma fonte com rampa definida e power-good.

## Apêndice: buscas feitas (22)

FAQ de carga mínima da Mean Well; datasheet da PPQ-100; datasheet da PPQ-1003D; regulação cruzada e indutância de dispersão em flyback de várias saídas; partida com carga capacitiva/motor na Mean Well; datasheet do FAN4803; especificação de produto Molex Mini-Fit Jr; carga mínima e regulação cruzada na TDK-Lambda; rampa não monotônica e power-on reset; envelhecimento de eletrolíticos e falha de partida; cargas de potência constante e foldback; corrosão por fretting de contatos de estanho; sobressinal na reconexão a quente; trava de OVP e sobressinal na partida; pré-carga em várias saídas da Power Integrations; regulação cruzada com indutor acoplado em conversor forward; hiccup do capacitor de bootstrap de VCC; fim de vida de eletrolíticos e ESR a frio; PWR_OK e tempo de subida na ATX; diretrizes de estanho Molex/AMP; OVP da Mean Well "re-power on"; sobressinal na partida com carga leve.

Fontes procuradas mas não abertas ou não encontradas: uma fonte primária para a subida da saída em modo descontínuo em conversores forward de várias saídas; um documento da Mean Well descrevendo como a trava de OVP da PPQ-1003 é construída; a cópia no blog da TDK-Lambda do artigo sobre carga mínima (texto idêntico lido em outro lugar).
