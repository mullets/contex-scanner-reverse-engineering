# 14 - Pós-regulador mag-amp, carga mínima / regulação cruzada e a trava de OVP: estudo aprofundado (rodada 2)

English version: [14-magamp-minload-ovp-deep-dive.en.md](14-magamp-minload-ovp-deep-dive.en.md)

Escopo: Mean Well PPQ-1003D (3,3 V 10 A, 5 V 10 A, 12 V 2 A, 24 V 0,3 A; unidade de 2005) alimentando a placa digital do scanner. Causas candidatas 2 (carga mínima / regulação cruzada), 3 (anomalias de rampa) e 4 (trava de OVP) do `README.md`, vistas pela peça que a rodada 1 não estudou: o pós-regulador por amplificador magnético (reator saturável) na saída de 3,3 V.
Data da pesquisa: 2026-12-05. 47 buscas distintas na web em inglês, português, alemão, russo, polonês, chinês e japonês (registro na seção 10).

## Resumo (pt-BR)

1. O 3,3 V desta fonte sai de um **regulador magnético (mag-amp)**: um indutor saturável que atrasa a borda de subida de cada pulso do secundário. Ele **só consegue subtrair** tensão do que o enrolamento entrega; quem define a largura do pulso é a malha principal, que regula o 5 V.
2. Consequência direta: se o **5 V está pouco carregado** (abaixo dos 2 A mínimos), o pulso fica estreito e o 3,3 V perde "folga" e **cai sob carga**. Há um relato lido por inteiro (Corsair CX600) em que o 3,3 V desabava acima de 200 mA com a placa-mãe "pelada" e ficava firme ao carregar o trilho principal; a Supermicro documenta um servidor que não dava boot por faltar carga mínima de 3 A no 5 V.
3. O mag-amp também se comporta mal **com pouca carga na própria saída e na partida**: a ST escreve que ele perde regulação em corrente baixa, que a saída sobe, e que partir com pouca carga dá sobressinal; uma patente da Alcatel descreve esse sobressinal disparando proteções de sobretensão na partida. A margem aqui é pequena: OVP do 3,3 V a partir de 3,6 V (9 % acima do nominal).
4. **3,3 V medindo 2,9 V não é "só trimpot"**: a faixa de ajuste da ficha vai de 3,14 a 3,63 V. Causas possíveis: excesso de "reset" (TL431, transistor PNP, resistores, limite de corrente), falta de folga (5 V sem carga mínima, ou ondulação de 120 Hz por capacitor primário cansado: caso do EEVblog, 2,7 V curado trocando os capacitores primários), diodo/núcleo, queda em contatos, ou o multímetro lendo a média de uma saída que oscila. O osciloscópio separa essas hipóteses (seção 8).
5. Trava de OVP: num exemplar irmão (relato romeno) há um segundo optoacoplador alimentado por zeners de 3,6 V e 5,4 V que dispara um tiristor BT169D no primário. Isso combina com "só volta religando a rede". Continua valendo a objeção da rodada 1: uma fonte travada não mostra 4,95 V na saída.
6. O LM358 (U5): no mesmo relato, um "358" aciona o LED do optoacoplador de realimentação; a literatura mostra o duplo amp-op em fontes com mag-amp como amplificador de erro mais limite de corrente/proteção. O papel exato na nossa placa não está confirmado.
7. Carga de teste: 2 A em 5,3 V pede no máximo 2,65 Ω; com 2,5 Ω são 2,12 A e 11,2 W contínuos. Usar resistor de alumínio de 50 W parafusado em chapa (o de 25 W só vale 12,5 W sem dissipador) ou 4 x 10 Ω 5 W em paralelo. Para o 12 V: 56 Ω, 5 W.
8. Ordem sugerida na bancada: (a) fonte sozinha com cargas resistivas, com e sem a carga de teste do 5 V; (b) forma de onda depois do indutor saturável; (c) 30 partidas a frio com o scanner, com e sem a carga de teste (A-B-A). Tudo no lado secundário.

## 0. Como ler este arquivo

Rótulos:

- **VERIFICADO** - li no documento baixado. Foram usados dois modos de leitura, marcados por fonte na seção 9: *bruto* (texto completo extraído e lido por mim) e *resumo* (a ferramenta de captura devolveu uma extração da página escrita por um modelo; os números vêm dessa extração e detalhes de redação podem se perder).
- **RELATO** - relato de fórum ou blog; li a página, mas o fato é a afirmação de uma pessoa.
- **NÃO VERIFICADO** - não confirmado por uma fonte baixada.
- **DEDUÇÃO** - meu raciocínio a partir dos fatos acima; não é afirmação de fonte.

As seções 2 a 6 são teoria geral e fontes de outras pessoas, a menos que uma linha diga "PPQ". **Não temos esquema da PPQ-1003D.** Tudo sobre o interior dela vem do diagrama de blocos do datasheet (relatório 01), das fotos (relatórios 05 e 15) e de uma descrição num fórum romeno de uma placa irmã (relatório 11, seção D1), que é RELATO.

No máximo uma citação curta por fonte é usada; todo o resto é paráfrase.

## 1. O que se sabe sobre a própria PPQ-1003D

| Fato | Rótulo | Fonte |
|---|---|---|
| Faixa de corrente 3,3 V: 0 a 15 A; 5 V: 2 a 15 A; 12 V: 0,2 a 3 A; 24 V: 0 a 1 A | VERIFICADO (rodada 1) | Especificação Mean Well PPQ-1003, https://media.onlinecomponents.com/productfiles/mf-mw/581ppq-1003-spec.pdf ; ver `01-ppq-1003d-datasheet-family.md` |
| Faixa de ajuste 3,14 a 3,63 V (3,3 V) e 4,75 a 5,5 V (5 V); OVP 3,6 a 4,3 V e 5,75 a 6,75 V, desligamento, recupera religando | VERIFICADO (rodada 1) | idem |
| Diagrama de blocos: bloco "MA & CONTROL" antes do retificador/filtro do 3,3 V; um circuito de detecção no 3,3 V / 5 V aciona um optoacoplador; um bloco "O.V.P." aciona um segundo optoacoplador | VERIFICADO (rodada 1) | idem, página 3; `01-...md` seção 4 |
| Fotos: U5 = LM358P no lado secundário; SCR1 no lado primário ao lado do FAN4803, marcação coerente com BT169D (lida em parte) | VERIFICADO / PARCIAL (relatório irmão da rodada 2) | `15-photo-inventory-and-part-datasheets.md` |
| Placa irmã marcada PPQ-1003-R4: o 3,3 V é tirado do mesmo enrolamento do 5 V e controlado por um TL431 mais um PNP 2SA1020; um amp-op duplo "6358" aciona o LED do optoacoplador de realimentação; um segundo optoacoplador é alimentado a partir dos trilhos de 3,3 V e 5 V através de zeners de 3,6 V e 5,4 V e dispara um tiristor BT169D no primário; há resistores de carga fixos de 27 ohm (3,3 V), 51 ohm (5 V) e 270 ohm (12 V) | RELATO | tópico do elforum.info, https://www.elforum.info/topic/33851-fan4803-ml4803/ , conforme lido em `11-threads-read-in-full.md` seção D1 (não reli) |
| Leitura do dono em 2024: trilho de 3,3 V em 2,9 V, trilho de 5 V em 5,5 V antes do ajuste; ponto de medição não informado | RELATO | `11-threads-read-in-full.md` seção A2 |
| Alvos do manual de serviço do scanner: 3,3 V +/-0,1 e 5,3 V +0/-0,1 | VERIFICADO (rodada 1) | `04-contex-scanner-psu-reports.md` |

Contas sobre os resistores de carga fixos RELATADOS (minhas):

- Trilho de 5 V em 5,3 V: 5,3 / 51 = 0,104 A, 5,3 x 0,104 = 0,55 W.
- Trilho de 3,3 V: 3,3 / 27 = 0,122 A, 0,40 W.
- Trilho de 12 V: 12 / 270 = 0,044 A, 0,53 W.

DEDUÇÃO: se esses valores valem para a nossa placa, a carga embutida no 5 V é cerca de um vigésimo do mínimo de 2 A, e a carga embutida no 12 V cerca de um quinto do mínimo de 0,2 A. Os mínimos do datasheet são, portanto, exigências externas reais, não algo que a fonte já satisfaz internamente. Um TL431 com um transistor PNP ao lado de um trilho tirado do enrolamento de 5 V é o circuito de reset de mag-amp dos livros (seção 2.2), o que concorda com o diagrama de blocos.

## 2. Pós-reguladores mag-amp (teoria geral)

### 2.1 Princípio de funcionamento

| Afirmação | Rótulo | Fonte |
|---|---|---|
| O dispositivo é uma bobina num núcleo de laço quadrado usada como chave: não saturada, bloqueia o pulso do secundário; saturada, deixa-o passar. Atrasa a borda de subida de cada pulso; um filtro LC faz a média do restante. | VERIFICADO (bruto) | B. Mammano, "Magnetic Amplifier Control for Simple, Low-Cost, Secondary Regulation", Unitrode SEM-500 Topic 7 (TI SLUP129), seção "Magnetic Amplifiers", pp. 7-2 a 7-3 - https://www.ti.com/lit/pdf/slup129 |
| Por ser um estágio do tipo buck, só pode tirar da forma de onda que chega: a saída nunca pode exceder o que seria com o reator em curto (contornado). | VERIFICADO (bruto) | idem |
| O atraso é igual aos volt-segundos aplicados ao núcleo durante o intervalo desligado anterior ("reset"). Exemplo resolvido: 4 V durante 10 microssegundos de reset dão um atraso de 4 microssegundos num pulso de 10 V. | VERIFICADO (bruto) | idem, "Mag Amp Operation" |
| O reset é definido pelo núcleo e pelas espiras, não pela corrente de carga, então alguns miliampères controlam muitos ampères. | VERIFICADO (bruto) | idem |
| A Magnetics Inc. dá a mesma imagem com um exemplo de conversor forward: o PWM do primário sensoria a saída de 5 V; sem o núcleo saturável, a segunda saída seria só semirregulada. | VERIFICADO (bruto) | Magnetics Technical Bulletin SR-4, "Mag Amp Cores and Materials", seção "Output Regulators for Switch-Mode Power Converters" - https://electronix.org.ru/datasheet/Magnetics/sr-4%20-%20MAGNETICS%20-%20mag%20amp%20cores%20and%20materials.pdf |
| O projetista precisa deixar folga: o SR-4 sugere uma tensão de secundário pelo menos 20 % acima do que seria necessário sem o reator, mais cerca de 1 microssegundo para a subida da corrente depois da saturação. | VERIFICADO (bruto) | idem, passo de projeto 1 |
| Existe um controlador dedicado (UC1838/UC3838): referência de 2,5 V, dois amp-ops e uma fonte de corrente tipo PNP capaz de fornecer até 100 mA de corrente de reset com excursão de até -120 V; destinado a saídas de 2 a 20 A. | VERIFICADO (bruto) | Datasheet TI UC2838A/UC3838A SLUS221A, pp. 1-3 - https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/2182/UC2838(A)_3838(A)_Rev_Mar_2017.pdf |
| A Hitachi Metals descreve o arranjo padrão de PC: +5 V regulado pelo PWM do primário, +3,3 V regulado no secundário por um reator saturável, um diodo e um amplificador de erro. | VERIFICADO (resumo) | US 6,504,737 B2 (Hitachi Metals), Background - https://patents.google.com/patent/US6504737B2/en |
| Núcleos amorfos à base de cobalto (Metglas 2714A): temperatura de Curie 225 °C, serviço contínuo abaixo de 120 °C; núcleos de mag-amp revestidos são listados com temperatura máxima de operação contínua de 90 °C; a quadratura cai um pouco com a temperatura (0,93 a 25 °C para 0,87 a 125 °C na curva típica). | VERIFICADO (bruto) | Metglas Technical Bulletin, núcleos de laço quadrado MAGAMP - https://www.mouser.com/datasheet/2/957/magamp_opt-1509990.pdf |

### 2.2 O circuito de reset

| Afirmação | Rótulo | Fonte |
|---|---|---|
| Circuito típico de 3,3 V em PC: um TL431 é referência e amplificador de erro; um transistor PNP acionado por ele funciona como fonte de corrente controlada que faz o reset do núcleo; um comparador de sobrecorrente com saída em coletor aberto pode saturar esse PNP, o que atrasa os pulsos ao máximo e assim limita a saída. | VERIFICADO (bruto) | C. Adragna, ST AN1007, "L6561-based switcher replaces mag amps in silver boxes", p. 2 e Fig. 3 - https://www.st.com/resource/en/application_note/an1007-l6561--based-switcher-replaces-mag-amps-in-silver-boxes-stmicroelectronics.pdf |
| No UC1838 o driver é ligado puxando a entrada dele para baixo, e mais reset significa saída do regulador mais baixa. Duas entradas são combinadas por diodos (OU) para que qualquer dos amplificadores possa desligar a saída. | VERIFICADO (bruto) | Mammano SEM-500, "The UC1838 Mag Amp Controller", p. 7-4 |
| Os dois amp-ops existem para que um feche a malha de tensão e o outro faça uma função de proteção, como limite de corrente ou desligamento por sobretensão. | VERIFICADO (bruto) | idem |
| O reset pode vir de uma fonte de corrente ou de uma fonte de tensão; o reset por fonte de corrente acrescenta menos atraso de fase. O atraso de fase do modulador cresce com a frequência porque a saída só aparece depois de aplicado o reset. | VERIFICADO (bruto) | idem, "Additional Phase Shift of the Modulator", p. 7-6; SR-4, texto sob a Fig. 3 |
| O circuito alternativo da Magnetics tira o reset da própria saída do regulador, e chama isso de "preload" (pré-carga), que impede a corrente de magnetização do reator de levantar a saída com carga zero. | VERIFICADO (bruto) | SR-4, "An alternative control circuit ... Figure 3" |
| A Magnetics também mostra uma versão com dois amp-ops (U1A amplificador de erro de tensão, U1B amplificador de corrente, referência de 2,5 V, transistor de reset Q1) com limite de corrente embutido. | VERIFICADO (bruto) | SR-4, "Current Mode Control", Fig. 5 |
| Circuitos "Tipo B" tiram a tensão de reset de outra saída (muitas vezes o 5 V principal). São usados quando o mag-amp também precisa dar proteção contra curto-circuito, e trazem interferência cruzada dessa outra saída. | VERIFICADO (bruto) | C. Jamerson e A. Hosseini, "Techniques for Reduction of Control-Loop Interactions in Magamp Supplies" (reimpressão Magnetics SR-6), "Source #2" - https://bitsavers.mirrorservice.org/components/magneticsInc/SR-6v5G_Techniques_for_Reduction_of_Control-Loop_Interactions_In_Magamp_Supplies.pdf |
| A corrente de recuperação reversa do diodo de reset pode chegar ao amplificador de erro pela junção coletor-base diretamente polarizada do transistor de reset e confundir o controle; as soluções são um diodo extra do anodo do diodo de reset para o retorno, ou um capacitor pequeno na saída do amplificador de erro. | VERIFICADO (bruto) | idem, seção "Oscillations", Fig. 5 |
| No circuito convencional de um transistor, a recuperação reversa do diodo em série (25 ns a 200 ns ou mais, pior quando quente) aplica um reset indesejado ao núcleo, o que limita o ciclo de trabalho máximo, de modo que a saída cai e perde a regulação. | VERIFICADO (resumo) | US 6,147,476 (Deltron), Background - https://patents.google.com/patent/US6147476 |
| A saída do secundário pode cair abaixo do valor ajustado à medida que a corrente de carga sobe, mesmo com corrente de reset zero, por causa da excursão de fluxo residual do núcleo e da corrente de recuperação do diodo em série. | VERIFICADO (resumo) | US 6,504,737 B2, Background |

### 2.3 Carga leve, carga mínima, pré-carga

| Afirmação | Rótulo | Fonte |
|---|---|---|
| A ST lista entre as desvantagens: "the system loses regulation at light output current", e a saída deriva para cima. Um consumo mínimo, que pode estar na casa das centenas de mA, tem de ser garantido, com um núcleo maior ou com uma carga de teste. | VERIFICADO (bruto) | ST AN1007, p. 3 |
| A corrente de magnetização do reator é o que levanta a saída com carga zero; uma pré-carga impede isso. | VERIFICADO (bruto) | SR-4, texto da Fig. 3 |
| Um mag-amp só continua regulando com o indutor de saída em condução descontínua se o reator foi projetado para encurtar o pulso o suficiente; a resposta a transitórios piora. | VERIFICADO (bruto) | Mammano SEM-500, "Continuous vs. Discontinuous Conduction of the Output Inductor", p. 7-9 |
| Um reator dimensionado "só para regulação" suporta muito menos volt-segundos que um dimensionado para desligamento total (60 contra 200 volt-microssegundos no exemplo do SR-4), então não consegue manter a saída totalmente desligada. | VERIFICADO (bruto) | SR-4, passo de projeto 1 |
| O limite oposto também existe: quando a saída *mestre* está pouco carregada e a saída do mag-amp muito carregada, o pulso definido pela malha mestre pode ser curto demais para manter a saída do mag-amp. A patente cita uma carga de teste ou uma carga mínima imposta na saída mestre como as respostas usuais e rejeita as duas por razões de eficiência. | VERIFICADO (resumo) | US 6,501,666 B1 (System General), Background - https://patents.google.com/patent/US6501666B1/en |
| O catálogo de núcleos amorfos da Toshiba contrapõe um projeto com regulação cruzada, que precisa de carga mínima no circuito principal, a um projeto "full mag-amp", em que cada saída tem seu próprio reator e regula desde carga zero. | VERIFICADO (resumo; catálogo só parcialmente extraído) | Catálogo de peças magnéticas amorfas da Toshiba Materials, p. 6 - https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/6165/e_amo02_2014.pdf |
| Em fontes ATX antigas, um resistor de valor baixo fica permanentemente sobre a saída de 3,3 V (4,7 ohm no esquema discutido); membros do fórum com experiência em conserto dizem que ele está lá para o mag-amp funcionar e o trilho ficar estável com carga leve. | RELATO | EEVblog, "ATX PSU 3.3V rail too low - dead dual diode?", postagens 2, 11, 22, 23 - https://www.eevblog.com/forum/repair/atx-psu-3-3v-rail-too-low-dead-dual-diode/?wap2 |

DEDUÇÃO para a PPQ: o datasheet permite 0 A na saída de 3,3 V, e há RELATO de um resistor de 27 ohm (0,12 A) sobre ela. Essa é a pré-carga que a literatura descreve. Ela está no limite inferior das "centenas de mA" que a ST menciona, então vale capturar, e não supor, o comportamento do trilho de 3,3 V quando o scanner não puxa quase nada dele (placa em reset).

### 2.4 Partida

| Afirmação | Rótulo | Fonte |
|---|---|---|
| Um regulador mag-amp que parte com carga leve tem sobressinal, o que a ST chama de arriscado para a carga. | VERIFICADO (bruto) | ST AN1007, p. 3 |
| Mecanismo: o amplificador de erro não consegue comandar o reset enquanto seus próprios trilhos de alimentação não existem e sua saída não terminou de excursionar; enquanto isso o reator satura nos primeiros um ou dois ciclos e, sem reset, deixa passar o pulso inteiro. A patente cita desligamentos espúrios por sobretensão na partida como uma consequência. | VERIFICADO (resumo) | US 5,521,808 (Alcatel), Background e Summary - https://patents.google.com/patent/US5521808A/en |
| Condições de corrida na partida ou depois de uma falha são comuns quando o reset é tirado de outra saída; um amplificador de erro não satisfeito excursiona até um trilho, e voltar do trilho leva tempo. Um grampo na saída do amplificador de erro reduz o sobressinal. | VERIFICADO (bruto) | Jamerson e Hosseini, "Large scale transients" |
| Sobressinal depois de um degrau grande de carga é comum mesmo com boa margem de fase, pela mesma razão de excursão até o trilho; acrescentar uma espira ao transformador (mais folga) muitas vezes ajuda mais do que mudar a compensação. | VERIFICADO (bruto) | idem |

### 2.5 Interação com a malha principal que regula o 5 V

| Afirmação | Rótulo | Fonte |
|---|---|---|
| O mag-amp está "inseparavelmente" ligado à saída principal para obter sua energia; tudo o que o PWM principal faz ao pulso chega até ele. | VERIFICADO (bruto) | Jamerson e Hosseini, "Large scale transients" e Source #5 |
| Com controle por corrente de pico que sensoria a corrente do primário, mudanças de carga no mag-amp alteram a forma de onda da corrente do primário e assim perturbam a malha principal; o ganho da malha principal afunda perto da frequência de cruzamento do mag-amp. Manter as duas frequências de cruzamento pelo menos uma oitava separadas. | VERIFICADO (bruto) | idem, Source #1 e Summary |
| Numa fonte em modo corrente, uma oscilação numa malha quase certamente produz uma oscilação simpática na outra; tremulação (jitter) da borda de subida no degrau do mag-amp na corrente do primário é o sinal de que a malha do mag-amp é a culpada. | VERIFICADO (bruto) | idem, "Oscillations" |
| Em fontes com PFC, o estágio boost pode interferir no conversor a jusante: falhas de cerca de meio milissegundo num ritmo de 240 Hz nas saídas de baixa tensão, com leve sobressinal depois. | VERIFICADO (bruto) | idem, Source #4 |
| Limitar corrente estreitando o pulso do PWM principal com um mag-amp presente produz oscilação violenta: a saída principal cai antes da saída do mag-amp. | VERIFICADO (bruto) | idem, "Interaction in current limiting" |
| Afirmação anterior, mais otimista, de Mammano: se as duas malhas são estáveis individualmente, elas não se perturbam. O artigo de Jamerson foi escrito justamente para corrigir essa visão. | VERIFICADO (bruto) | Mammano SEM-500, p. 7-9; Jamerson, Introduction |
| A seção PWM do FAN4803 é em modo corrente de pico (rodada 1). | VERIFICADO (rodada 1) | `06-optocoupler-tl431-feedback.md` seção 1 |

DEDUÇÃO para a PPQ: o controlador é um combinado PFC mais PWM em modo corrente, e o trilho de 3,3 V é um mag-amp, que é a combinação que Jamerson trata como a difícil. Isso não mostra um defeito; diz que o projeto tem menos margem contra capacitores de saída envelhecidos (eles definem a dinâmica das duas malhas) do que uma fonte de malha única.

### 2.6 Modos de falha do caminho de reset (teoria, com as fontes de onde decorrem)

| Defeito | Efeito esperado na saída do mag-amp | Base |
|---|---|---|
| Caminho de reset aberto (diodo de reset aberto, PNP aberto, TL431 nunca conduzindo, trilha rompida) | Sem reset, o reator deixa passar o pulso inteiro, a saída sobe até o valor não regulado definido pelo enrolamento e pelo ciclo de trabalho principal. Numa saída de 3,3 V tirada do enrolamento de 5 V isso fica bem acima de 3,3 V e deveria disparar um OVP de 3,6 a 4,3 V. | DEDUÇÃO a partir de Mammano (só pode subtrair; mais reset baixa a saída) e de US 5,521,808 (sem reset o pulso passa) |
| Caminho de reset preso ligado (PNP em curto ou com fuga coletor-emissor, TL431 em curto ou com fuga, saída do comparador de proteção presa em nível baixo) | Reset máximo, pulsos atrasados tanto quanto o núcleo permite, saída baixa ou colapsando sob carga | DEDUÇÃO a partir de ST AN1007 (o comparador de sobrecorrente limita a saída saturando o PNP) |
| Deriva da referência ou do divisor, resistência do cursor do trimpot | A saída regula, mas na tensão errada; estável com carga | DEDUÇÃO |
| Ruptura da isolação do enrolamento do reator | Saída puxada para a tensão do enrolamento de 5 V; no único relato encontrado o capacitor de saída estufou e o OVP disparou | RELATO: All About Circuits, "Magnetic amplifier I found in a SMPS released in 2013", postagem 10 (página 1 de 2 lida) - https://forum.allaboutcircuits.com/threads/magnetic-amplifier-i-found-in-a-smps-released-in-2013-modern.211146/ |
| Perda de folga (pulso principal estreito demais, ou ripple na tensão do barramento) | A corrente de reset cai a zero e a saída ainda afunda, normalmente dependendo da carga e possivelmente com ripple na frequência da rede | Mecanismo VERIFICADO (US 6,501,666; regra de folga do SR-4); casos RELATADOS na seção 6 |
| Diodo em série lento ou com oscilação, núcleo com grande excursão de fluxo residual | A saída cai com a carga mesmo com reset zero; pior quando quente | VERIFICADO (resumo): US 6,504,737; US 6,147,476 |

### 2.7 O que sugere uma saída de 3,3 V que lê 2,9 V (DEDUÇÃO, a testar)

Fatos de partida: a faixa de ajuste do datasheet para em 3,14 V, então uma unidade saudável não deveria conseguir ficar em 2,9 V só pela posição do trimpot; 2,9 V é 12 % abaixo, contra uma tolerância de +/-3 %; o ponto de medição da leitura de 2024 é desconhecido.

| Hipótese | O que se veria na bancada (lado secundário) |
|---|---|
| A. Leitura feita na placa sob carga, com tensão perdida no JST VH + chicote + Mini-Fit | 3,3 V correto no CN3 da fonte, baixo no J18. Queda de milivolts em cada par de contatos. |
| B. O multímetro fez a média de um trilho oscilando | O osciloscópio mostra uma grande oscilação de baixa frequência. Precedente: 2,7 V no multímetro eram na verdade 1,8 a 4 V a 100 Hz (tópico do EEVblog, postagem 4). |
| C. Reset demais (PNP, TL431, seus resistores, um estágio de proteção puxando o reset) | O nó depois do reator mostra um atraso de bloqueio longo enquanto a saída está baixa; pino de referência do TL431 abaixo de cerca de 2,5 V e mesmo assim corrente de reset fluindo significa que o controle está com defeito, não o ponto de ajuste. |
| D. Sem folga porque o trilho de 5 V está abaixo da carga mínima, então o pulso principal é estreito | Atraso de bloqueio perto de zero e a saída ainda baixa; o 3,3 V se recupera quando se puxam 2 A do 5 V. Precedente: tópico do Corsair CX600 (seção 6). |
| E. Sem folga por ripple do capacitor principal ou por um estágio primário fraco | Ripple na frequência da rede (120 Hz no Brasil) no 3,3 V, que cresce com a carga; 5 V também ruidoso. Precedente: tópico do EEVblog, consertado pelos capacitores primários. Nossa unidade tem um capacitor principal Rubycon de 85 °C (relatório 15) e há RELATO de que passou por manutenção e troca de capacitores por um profissional até janeiro de 2026 (relatório 11); quais capacitores foram trocados não está registrado. |
| F. Retificador em série ou reator (recuperação, fluxo residual, tipo de diodo trocado) | A saída cai com a carga e com a temperatura embora o reset seja zero. Precedente: depois de colocado um retificador de outro tipo, um trilho de 3,3 V passou de cerca de 3,35 V para 3 V (tópico AXP do Badcaps, postagem 1). |
| G. Ponto de ajuste realmente errado (referência, divisor, cursor do SVR2) | Saída estável, limpa e independente da carga no valor errado; pino de referência do TL431 em 2,5 V. |
| H. A malha principal sensoria uma mistura de 3,3 V e 5 V (o diagrama de blocos desenha o circuito de detecção nos dois) | Um 3,3 V baixo faria a malha principal subir o 5 V. O par de 2024 (2,9 V baixo, 5,5 V alto) se encaixa nisso, mas também se encaixa num SVR1 simplesmente mal ajustado. Teste: carregar só a saída de 3,3 V e observar a leitura do 5 V. |

## 3. Regulação cruzada e carga mínima na saída principal

### 3.1 O que os outros trilhos fazem quando o trilho principal está abaixo do mínimo

| Afirmação | Rótulo | Fonte |
|---|---|---|
| Só o canal principal é sensoriado; os outros seguem a largura de pulso que a carga do canal principal determina. Carga principal leve dá um pulso muito estreito e os auxiliares caem, tanto mais quanto mais carregados (exemplo: uma saída de 12 V em 8 V). Carga principal pesada com auxiliares sem carga os empurra para cima (12 V acima de 14 V). | VERIFICADO (resumo; também lido na rodada 1) | Blog da TDK-Lambda Americas, "Minimum loads and cross-regulation on multiple output power supplies", 9 abr. 2012 - https://www.us.lambda.tdk.com/resources/blogs/20120409.html |
| Funcionar abaixo da carga mínima normalmente não danifica a fonte, mas as excursões podem estressar o equipamento conectado. As soluções que a TDK cita são de projeto (dois conversores, ou um pós-regulador em cada saída); o artigo não manda o usuário acrescentar um resistor. | VERIFICADO (resumo) | idem |
| FAQ da Mean Well: cada saída de uma unidade de várias saídas pode precisar de carga mínima, lida na linha "current range"; sem ela a saída pode ficar instável ou fora da tolerância. A página não menciona cargas de teste. | VERIFICADO (resumo; também rodada 1) | https://www.meanwell.com/qa.aspx?c=9 , Q3 |
| Goldwasser: uma SMPS típica quer de 5 a 20 % da carga total pelo menos na saída principal; uma fonte com pouca carga pode ciclar por sobretensão sem nada com defeito. Para uma fonte de PC ele sugere um resistor de 2 ou 3 ohm 15 W no +5 V como carga de teste. | VERIFICADO (resumo; página truncada depois de cerca da metade) | S. Goldwasser, "Notes on the Troubleshooting and Repair of Small Switchmode Power Supplies", seções "General SMPS troubleshooting approach", "Initial post-repair testing", "Periodic power cycling problems" - https://repairfaq.org/sam/smpsfaq.htm |
| Numa fonte com mag-amp, carga principal baixa deixa sem energia justamente a saída do mag-amp (seção 2.3, US 6,501,666). | VERIFICADO (resumo) | https://patents.google.com/patent/US6501666B1/en |
| Num projeto do tipo forward com indutor de saída, alguma corrente mínima tem de circular no indutor para a regulação funcionar; projetos LLC com modo de pulo de ciclos toleram carga quase zero. | RELATO | Tópico CX600 do Badcaps, postagem 7 (URL na seção 6) |

### 3.2 Casos documentados em que uma carga digital não parte porque a fonte está abaixo da carga mínima

| Caso | Rótulo | Fonte |
|---|---|---|
| Supermicro: uma fonte redundante de 400 W (PWS-029) com uma placa P4DCE+II, só CPU e memória, não parte; outra fonte funciona. Causa dada pelo fabricante: a fonte precisa de "minimum load of 3 Amps for 5V"; acrescentar um disco rígido e placas PCI resolve. Datado de 04/04/03. | VERIFICADO (resumo) | Supermicro FAQ 560 - https://www.supermicro.com/es/support/faqs/faq.php?faq=560 |
| Corsair CX600 (forward de duas chaves, ponto de regulação no 12 V, 3,3 V por mag-amp a partir do enrolamento de 5 V): uma placa-mãe sem CPU, RAM ou GPU liga e é desligada depois de cerca de 1 s porque o 3,3 V cai e o power-good desarma. Com o trilho principal sem carga o ciclo de trabalho é baixo e errático e o 3,3 V colapsa acima de 200 mA; um resistor de 22 ohm no 12 V torna o chaveamento limpo e o 3,3 V aguenta vários ampères. Com CPU, GPU e RAM instaladas a mesma placa funciona. Uma fonte LLC com pós-reguladores buck parte a placa pelada sem problema. | RELATO (bruto, 8 postagens, tópico inteiro) | Badcaps, "Weird behavior on 3.3V rail of a CORSAIR CX600", fev. 2025 - https://www.badcaps.net/forum/troubleshooting-hardware-devices-and-electronics-theory/troubleshooting-power-supplies-and-power-supply-design/3570600-weird-behavior-on-3-3v-rail-of-a-corsair-cx600 |
| Mesmo tópico, membro experiente: uma placa-mãe pelada desativa a maioria dos seus trilhos e consome muito pouco, por isso é uma carga de teste ruim; fontes ATX antigas, com mais carga no 5 V, tipicamente queriam 0,5 a 1 A no 5 V e 0,1 a 0,5 A no 12 V. | RELATO | idem, postagens 3 e 5 |
| Mean Well QP-320D: com o canal 3 quase sem carga e 0,5 A no canal 2, o canal 2 ficava em 9 V e não podia ser ajustado para cima; o engenheiro da DigiKey chama isso de comportamento normal de regulação cruzada e recomenda uma carga de teste no canal 1. | RELATO (resumo) | DigiKey TechForum, "DC Supply Complexity: Regulation Limitations", 22 dez. 2025 - https://forum.digikey.com/t/dc-supply-complexity-regulation-limitations/63568 |
| Fonte da classe Mean Well RD-50A: saída de 5 V em 8 a 9 V e 12 V em 18 a 19 V porque o circuito puxava menos que o mínimo de 0,3 A por saída. | RELATO (resumo) | DigiKey TechForum, "AC-DC converter incorrect output voltage", dez. 2021 - https://forum.digikey.com/t/ac-dc-converter-incorrect-output-voltage/18339 |
| Uma fonte Fujitsu com um capacitor ressecado deixava o 5 V subir a cerca de 6 V sem carga e disparava o OVP; uma carga de 100 ohm curou o sintoma. | RELATO | Tópico do EEVblog, postagem 18 |
| Unidades Mean Well RSP-750-24 que não dão saída no comando remoto de ligar depois de dias desligadas e funcionam depois de tirar a rede por 30 s; um membro do fórum suspeita de OVP disparando ao ligar e sugere uma pequena carga estática. Sem solução. | RELATO (resumo; só hipótese) | All About Circuits, jul. 2022 - https://forum.allaboutcircuits.com/threads/mean-well-rsp-psus-not-working-on-startup-work-fine-on-restart.187889/ |

Não encontrei documento que descreva exatamente esta cadeia para uma placa embarcada classe 386 ("abaixo da carga mínima só enquanto a placa está em reset"). Os casos Supermicro e CX600 são os mais próximos: uma carga digital num estado de baixo consumo, uma fonte com mínimo no trilho principal, falha na partida, curada com mais carga. DEDUÇÃO: o mecanismo está estabelecido; se ele se aplica aqui depende de um número desconhecido, a corrente de 5 V do scanner durante o reset.

### 3.3 Prática com resistor de carga de teste (pré-carga)

Fontes de fabricantes e distribuidores:

| Afirmação | Rótulo | Fonte |
|---|---|---|
| Uma carga de teste é um resistor de potência escolhido para puxar a corrente mínima especificada; custa eficiência e sua dissipação tem de ser incluída no projeto. | VERIFICADO (resumo) | P. Ebbert (Riedon), "High performance resistors for custom power supplies" - https://riedon.com/media/pdf-tech/Resistor_-_Power_Supplies.pdf |
| Exemplo resolvido por um engenheiro da DigiKey para um mínimo de 0,3 A no 5 V: qualquer valor abaixo de 16,7 ohm; 15 ohm 3 W dá cerca de 0,33 A e 1,67 W. Para o 12 V: 40 ohm ou menos, 4 W ou mais. | RELATO (resumo) | Tópico do DigiKey TechForum de dez. 2021 acima, postagem 5 |
| Projetistas de mag-amp tratam a pré-carga como custo: a ST lista a carga de teste como prejudicial à eficiência; a patente da System General diz o mesmo. | VERIFICADO | ST AN1007 p. 3; US 6,501,666 |
| Resistores com carcaça de alumínio só aguentam a potência nominal no dissipador especificado: série HS da TE, o HSA25 é 25 W no dissipador e 12,5 W sem; o HSA50 é 50 W e 20 W. | VERIFICADO (resumo) | Datasheet da série HS da TE Connectivity 1773035 rev. F - https://www.mouser.lt/datasheet/3/80/46/ENG_DS_1773035_F.pdf |

Contas para esta fonte (minhas; mostradas por inteiro):

| Trilho | Exigência | Resistor | Corrente | Potência |
|---|---|---|---|---|
| 5 V ajustado em 5,3 V | pelo menos 2 A, então R no máximo 5,3 / 2 = 2,65 ohm | 2,5 ohm | 5,3 / 2,5 = 2,12 A | 5,3 x 2,12 = 11,2 W |
| idem | | 2,2 ohm | 5,3 / 2,2 = 2,41 A | 5,3 x 2,41 = 12,8 W |
| 5 V em 5,0 V | R no máximo 5,0 / 2 = 2,5 ohm | 2,5 ohm | 2,00 A | 10,0 W |
| idem | | 2,2 ohm | 2,27 A | 11,4 W |
| 12 V | pelo menos 0,2 A, então R no máximo 12 / 0,2 = 60 ohm | 56 ohm | 12 / 56 = 0,214 A | 12 x 0,214 = 2,57 W |

Realizações práticas: quatro resistores de 10 ohm 5 W em paralelo (2,5 ohm; cada um dissipa 5,3 ao quadrado / 10 = 2,8 W); ou dois de 4,7 ohm 10 W em paralelo (2,35 ohm; cada um 5,3 ao quadrado / 4,7 = 6,0 W); ou um único de 2,2 a 2,5 ohm 50 W com carcaça de alumínio parafusado numa chapa metálica (classe de 20 W sem dissipador pela tabela da TE, então com cerca de 60 % de carga a 12,8 W). Um de 25 W com carcaça de alumínio sem dissipador tem especificação de 12,5 W e trabalharia no limite. Para o 12 V: 56 ohm, 5 W.

Prós: barato; teste direto da causa candidata 2; elimina a dependência do que a placa consome em reset; dá ao mag-amp sua folga. Contras: 11 a 13 W de calor contínuo dentro ou perto do scanner, cerca de um décimo dos 114 W nominais da fonte; consome parte da redução de 70 % para convecção natural anotada no relatório 01; mascara, e não conserta, uma fonte envelhecida; a superfície do resistor fica quente o bastante para queimar.

### 3.4 Afirmações da própria Mean Well sobre acrescentar uma carga de teste

- FAQ Q3 (https://www.meanwell.com/qa.aspx?c=9): declara a exigência e a consequência, não diz nada sobre resistor. VERIFICADO (resumo).
- Existe um aviso intitulado "Product Upgrade Notice: No More Minimum Load Limit & 62368-1 standard replacement For G3 Family" em https://www.meanwell.com/newsInfo.aspx?c=2&i=758 . A página agora devolve "content not found"; só o título foi visto nos resultados de busca. NÃO VERIFICADO.
- Um distribuidor Mean Well descreve essa mudança: para RD/RID/RT/RQ-50 a -125 e RD-35 fabricados antes da revisão (primeiro código de lote revisado Y1909B, 2019), toda saída tem de ser carregada dentro da sua faixa de corrente listada, senão a unidade não funciona corretamente; em alguns modelos revisados o canal 1 ainda deve levar pelo menos 10 %. VERIFICADO (resumo): https://power-supplies-australia.com.au/blog/important-information-about-using-multi-rail-power-supplies
- A atual PPT-125 (mesmo estilo de família de quadro aberto, sem mag-amp visível nos rótulos extraídos do diagrama de blocos) ainda lista correntes mínimas: 1 A no canal 1, 0,25 a 0,8 A no canal 2, 0,05 A no canal 3; datasheet datado de 2024-10-30. VERIFICADO (resumo; tabela parcialmente embaralhada): https://www.power-supplies-australia.com.au/sites/default/files/specifications/MEAN%20WELL%20PPT-125%20DATA%20SHEET.pdf
- Não encontrei documento da Mean Well que recomende um resistor de carga de teste específico para a série PPQ. Não encontrado.

## 4. A trava de OVP

### 4.1 Tipos e como rearmam (geral)

| Afirmação | Rótulo | Fonte |
|---|---|---|
| OVP rearmável em fontes CA-CC usa um segundo optoacoplador atravessando a barreira de isolação, separado do de regulação, para mandar o controle do primário parar. Tipos com trava são comuns e são rearmados tirando a rede por um instante; a TDK recomenda esperar alguns minutos porque os capacitores principais precisam descarregar. | VERIFICADO (resumo) | Blog da TDK-Lambda Americas, "How does a power supply output overvoltage protection work?", 25 out. 2023 - https://www.us.lambda.tdk.com/resources/blogs/20231025.html |
| Causa mais comum de disparo de OVP: a saída foi ajustada alta demais. Outras: compensação de sensoriamento remoto ou de queda no cabo, e picos devolvidos por cargas indutivas. | VERIFICADO (resumo) | idem |
| Trava no lado primário montada como SCR discreto (PNP + NPN): zeners da saída acionam um optoacoplador em caso de sobretensão, o optoacoplador dispara a trava, a trava descarrega o capacitor de polarização do controlador e o controlador para no seu bloqueio por subtensão. Se a unidade depois tenta de novo ou fica desligada depende dos resistores que alimentam a trava: com corrente suficiente para mantê-la, é preciso ciclar a energia. | VERIFICADO (resumo) | R. Kollman (TI), "Power Tip 38: Simple latch circuit protects power supplies", 2011 - https://www.eenewseurope.com/en/power-tip-38-simple-latch-circuit-protects-power-supplies/ |
| Crowbar com SCR no secundário: um SCR sobre a saída a puxa para perto de zero; uma vez disparado, fica travado até a fonte ser ciclada. Sensoriamento rápido dispara em transitórios inofensivos, sensoriamento lento deixa passar os danosos; projetos práticos acrescentam um atraso (um RC no acionamento do portão, no exemplo de Billings). | VERIFICADO (resumo) | K. Billings, "Crowbar Methods Protect Overvoltage Transients", Electronic Design, 1 jun. 2002 - https://www.electronicdesign.com/content/article/21186267/crowbar-methods-protect-overvoltage-transients |
| Um pico momentâneo de sobretensão ao ligar pode disparar um crowbar; Goldwasser o associa a um circuito limitador de taxa de subida (partida suave) com defeito. Um circuito de sensoriamento ou um SCR com defeito também pode produzir saída baixa com chiado, ou ciclagem. | VERIFICADO (resumo) | Notas de SMPS de Goldwasser, "Components > SCRs", "Most Common Problems" |
| Sobressinal na partida quando a realimentação demora a assumir o controle, e capacitores de partida suave na referência como a solução usual, foram cobertos na rodada 1. | VERIFICADO (rodada 1) | `06-optocoupler-tl431-feedback.md`, `07-startup-minload-protections.md` |
| Saídas mag-amp têm sobressinal na partida com carga leve, e esse sobressinal é citado como causa de desligamento espúrio por sobretensão. | VERIFICADO | ST AN1007 p. 3 (bruto); US 5,521,808 (resumo) |

### 4.2 Particularidades da PPQ

- Arranjo RELATADO na placa irmã: zeners de 3,6 V (trilho de 3,3 V) e 5,4 V (trilho de 5 V) alimentam o segundo optoacoplador; o transistor dele dispara um BT169D no primário (seção 1). É o tipo optoacoplador-para-trava-no-primário, não um crowbar no secundário. A posição de SCR1 e a marcação parcial na nossa placa concordam (relatório 15).
- BT169D: portão sensível, corrente de disparo máxima de 200 microampères, corrente de manutenção máxima de 5 mA. VERIFICADO no relatório 15 (anúncio da DigiKey).
- DEDUÇÃO: o "circuito de partida ativa" continua fornecendo corrente a partir da rede retificada enquanto há CA presente, e é isso que mantém uma trava dessas e explica o "re-power on" do datasheet. Retirar ou reconectar a carga CC não consegue liberá-la (a conclusão da rodada 1 se mantém). Se o circuito de partida mal consegue fornecer a corrente de manutenção, a trava poderia se soltar sozinha e a unidade tentaria de novo; isso pareceria um hiccup lento, não uma fonte morta.
- DEDUÇÃO sobre os limiares: uma soma simples da tensão do zener com a queda do LED do optoacoplador (cerca de 1 V a corrente baixa; valor do LED NÃO VERIFICADO) dá uns 6,4 V para o trilho de 5 V, dentro da janela de 5,75 a 6,75 V, mas uns 4,6 V para o trilho de 3,3 V, acima da janela de 3,6 a 4,3 V. Então, ou o joelho suave de zeners de baixa tensão ou peças adicionais definem o limiar real do 3,3 V; a descrição RELATADA está incompleta. Não confie num ponto de disparo calculado.

### 4.3 Um evento de OVP é plausível aqui?

Margens a partir dos números do datasheet (minhas contas):

| Trilho | Ponto de ajuste | Menor limiar de OVP possível | Margem |
|---|---|---|---|
| 5 V nos 5,3 V do manual | 5,3 V | 5,75 V | 0,45 V = 8,5 % |
| 5 V como encontrado em 2024 | 5,5 V | 5,75 V | 0,25 V = 4,5 % |
| 3,3 V nominal | 3,3 V | 3,6 V | 0,30 V = 9,1 % |
| 3,3 V no topo da faixa de ajuste | 3,63 V | 3,6 V | nenhuma: as faixas se sobrepõem em 0,03 V |

DEDUÇÃO:

1. Um trilho de 3,3 V parado em 2,9 V está longe do seu limiar de OVP, então "3,3 V no valor errado" sozinho não causa disparo. O risco está na correção: se os 2,9 V foram causados por falta de folga (hipótese D ou E) e alguém girou o SVR2 para compensar, o mag-amp ficaria comandado para reset zero; quando a folga voltar (placa sai do reset, carga do 5 V sobe) a saída de 3,3 V pode saltar para o topo da sua faixa, onde a faixa de ajuste e a janela de OVP se encontram.
2. Com o 5 V em 5,5 V a unidade tinha só 0,25 V de margem garantida contra sobressinal de partida. Em 5,3 V são 0,45 V. O limiar de uma unidade individual pode estar em qualquer ponto até 6,75 V, então esta é uma afirmação de pior caso.
3. Sobressinal de partida do trilho mag-amp com carga leve é um comportamento documentado (seção 2.4), e a janela do 3,3 V começa 9 % acima do nominal. Este é um caminho novo e específico para a causa candidata 4.
4. Contra a candidata 4, sem mudança desde a rodada 1: uma partida falha com 4,95 V presentes significa que a fonte estava funcionando, então aquela falha não foi um OVP travado. A candidata 4 continua possível só para falhas em que todas as saídas são encontradas em zero.

### 4.4 Como reconhecer um disparo no osciloscópio

- As saídas sobem, um trilho cruza seu limiar (pico acima de 5,75 V ou acima de 3,6 V), depois todos os trilhos decaem juntos no ritmo definido pelos capacitores de saída e pelas cargas e ficam em zero com a CA ainda aplicada. Sem nova tentativa. DEDUÇÃO a partir de 4.1.
- Hiccup vindo da alimentação do controlador (candidata 1) tem outra cara: rampas parciais repetidas (a unidade sueca: cerca de dois terços do nominal, cerca de 70 ciclos por minuto, RELATO no relatório 11).
- Confirmação no lado secundário sem tocar no primário: medir nos pinos do LED do optoacoplador de OVP (lado secundário da peça) com um segundo canal do osciloscópio em disparo único. Mais de cerca de 1 V ali durante a partida significa que o caminho de OVP conduziu. DEDUÇÃO.
- Teste de recuperação: depois de um evento sem saída, tirar a CA até o capacitor principal descarregar (minutos, segundo a TDK) restaura o funcionamento, enquanto deixar a CA ligada e reconectar o lado CC não.

## 5. O LM358 no lado secundário

| Afirmação | Rótulo | Fonte |
|---|---|---|
| Controladores de mag-amp juntam uma referência com dois amp-ops: um para a malha de tensão, o outro para limite de corrente ou desligamento por sobretensão. | VERIFICADO (bruto) | Mammano SEM-500 p. 7-4; datasheet UC3838A |
| O circuito mag-amp em modo corrente da Magnetics usa um amp-op duplo: amplificador de erro de tensão mais amplificador de corrente acionando o transistor de reset. | VERIFICADO (bruto) | SR-4, Fig. 5 |
| Em mag-amps de 3,3 V de PC, a malha de tensão normalmente é um TL431 e a segunda função é um comparador de sobrecorrente com coletor aberto atuando no PNP de reset. | VERIFICADO (bruto) | ST AN1007, Fig. 3 |
| Numa Mean Well S-350 (saída única, TL494) um LM358 fica na seção de sensoriamento de corrente e proteção. | VERIFICADO (resumo; só o texto da página, imagens de esquema não lidas) | https://320volt.com/en/meanwell-s-350-24-guc-kaynagi-semasi/ |
| Na irmã PPQ-1003-R4, um amp-op duplo "6358" aciona o LED do optoacoplador de realimentação; o controle do 3,3 V é um TL431 com um 2SA1020. | RELATO | tópico do elforum.info via relatório 11 |
| Limites do LM358: faixa de modo comum de entrada desde o trilho negativo até V+ menos 1,5 V a 25 °C (menos 2 V na faixa de temperatura); a excursão alta da saída para cerca de 1,5 V abaixo de V+ com alimentação de 5 V; offset de entrada de até 7 mV (9 mV na faixa de temperatura); com a saída perto do trilho negativo, a capacidade de drenar corrente é só de dezenas de microampères (12 típico, 30 máximo a 200 mV). | VERIFICADO (resumo) | Datasheet TI LM158/LM258/LM358 SLOS068, características elétricas - https://www.ti.com/lit/gpn/lm358 |
| Se as duas entradas estão fora da faixa de modo comum válida, a fase da saída é indefinida; pelo menos uma entrada tem de estar dentro dela. As entradas podem ser excitadas antes da alimentação estar presente, sem dano. | VERIFICADO (resumo) | idem, seções 7.3.3 e 8.1 |
| Caso de campo: a saída de um LM358B foi para o trilho errado quando um sinal de sensoriamento chegou antes dos trilhos de alimentação; comportou-se normalmente quando sinal e alimentação subiam juntos. Engenheiro da TI: o comportamento com entradas fora da faixa difere entre projetos e normalmente se recupera quando as entradas voltam à faixa. | RELATO (resumo) | TI E2E, "LM358B bad behavior when signal to input comes before power supply goes up" - https://e2e.ti.com/support/amplifiers-group/amplifiers/f/amplifiers-forum/909667/lm358b-bad-behavior-when-signal-to-input-comes-before-power-supply-goes-up |

DEDUÇÃO para a PPQ:

- Papéis mais prováveis do U5, em ordem: (1) amplificador de erro da malha principal de 5 V (ou 5 V + 3,3 V) acionando o optoacoplador de realimentação, como RELATADO na irmã; (2) a segunda metade como amplificador de limite de corrente (o comportamento de sobrecarga em corrente constante do datasheet precisa de um) ou como parte do circuito do mag-amp/OVP. O relatório 15 supôs "amplificador de erro do mag-amp e/ou comparador de OVP" só pela posição; a descrição da irmã torna o papel na malha principal mais provável. Rastrear os pinos 1 e 7 na placa resolve isso em minutos.
- Assinaturas de falha a procurar se o U5 for o amplificador de erro principal: saída presa em alto ou baixo dá saída descontrolada (disparo de OVP) ou nenhuma saída; um estágio de entrada degradado dá um ponto de ajuste deslocado em *ambos* os trilhos regulados, se eles compartilham a referência; mau comportamento na partida é possível no intervalo em que a alimentação dele ainda está subindo e suas entradas estão fora da faixa válida (fase indefinida), o que apareceria como um sobressinal diferente de uma partida para outra. Nenhum desses foi encontrado documentado para esta fonte.
- Uma peça tipo 358 é barata e pode ir em soquete; trocá-la só é razoável depois de registradas as tensões dos pinos nos estados bom e ruim, senão a evidência se perde.

## 6. Relatos de conserto de fontes reguladas por mag-amp, lidos por inteiro

| # | Tópico | Lido | Fonte e sintoma | Achados | Resultado |
|---|---|---|---|---|---|
| 1 | EEVblog, "ATX PSU 3.3V rail too low - dead dual diode?", mar. 2023 - https://www.eevblog.com/forum/repair/atx-psu-3-3v-rail-too-low-dead-dual-diode/?wap2 | Todas as 25 postagens (modo resumo, três capturas sobrepostas concordam) | ATX de 300 W, 3,3 V por mag-amp. O multímetro mostra 2,7 V com e sem carga; outros trilhos "bons" no multímetro. | Osciloscópio: o 3,3 V oscila de cerca de 1,8 a 4 V a exatamente 100 Hz; o power-good nunca sobe; outros trilhos também ruidosos. Transistor de reset Q7 (8550), seus diodos e resistores testam bons. Os eletrolíticos do secundário tinham sido trocados 1,5 ano antes; os dois capacitores principais do primário não. | Os dois capacitores do primário tinham vazado. Trocá-los deu um 3,3 V limpo e correto com ou sem carga. RELATO. |
| 2 | Badcaps, "AXP AXP-500P12P 3.3V line issue", nov.-dez. 2021 - https://www.badcaps.net/forum/troubleshooting-hardware-devices-and-electronics-theory/troubleshooting-power-supplies-and-power-supply-design/89106-axp-axp-500p12p-3-3v-line-issue | Todas as 3 postagens (bruto) | ATX, 3,3 V em 3,55 a 3,6 V, as placas apitam e desligam; às vezes cerca de 3,4 V. Depois a unidade funciona 1 a 2 s e desliga. | Trocar os capacitores duas vezes não mudou nada. Trocar o retificador do 3,3 V por outro tipo fez o trilho partir em 3,35 V e cair para 3 V. "Brincaram" com um resistor de carga de 50 ohm no 3,3 V. | Consertado trocando o TL431, o PNP 2SA1015 e um zener suspeito próximo; o dono não sabe dizer qual dos dois primeiros estava ruim. RELATO. |
| 3 | Badcaps, "Weird behavior on 3.3V rail of a CORSAIR CX600", fev. 2025 (URL em 3.2) | Todas as 8 postagens (bruto) | O 3,3 V colapsa acima de 200 mA, a placa-mãe pelada desliga depois de 1 s. | Todas as peças do mag-amp testaram boas. O comportamento desaparece quando o trilho principal é carregado. | Declarado não-defeito: carga mínima. RELATO. |
| 4 | Badcaps, "Excellent power model IT ATX 300w - shuts down after a split second", 2024-2025 - https://www.badcaps.net/forum/troubleshooting-hardware-devices-and-electronics-theory/troubleshooting-power-supplies-and-power-supply-design/3563679-excellent-power-model-it-atx-300w-shuts-down-after-a-split-second | Postagens 1 a 20 (resumo); páginas seguintes não confirmadas | Os trilhos sobem em parte e a unidade desliga; 3,3 V cerca de 0,5 V, 5 V cerca de 1 V. | Peças do mag-amp conferidas: PNP 8550 bom, diodos D25/D26 bons, resistor de 100 ohm bom; o resistor de carga fixo no 3,3 V é de 6,8 ohm (cerca de 0,48 A). Alerta de que resistores de carga fazem leituras de retificadores no circuito parecerem em curto. | Nenhum conserto relatado. RELATO. |
| 5 | elektroda.pl, "ENlight ATX-3001-200 - brak napiecia 3.3V", ago.-set. 2003 - https://www.elektroda.pl/rtvforum/topic64742.html | Todas as 6 postagens (resumo) | Nenhum 3,3 V; a unidade só parte com carga; um capacitor de 100 microfarads 35 V perto da saída de 3,3 V parece escurecido. | Os participantes apontam para o estágio de 3,3 V; um o identifica como um indutor saturável controlado por um TL431 e cita uma série de artigos de revista. | Nenhum conserto relatado. RELATO. |
| 6 | All About Circuits, "Magnetic amplifier I found in a SMPS released in 2013 (modern)", set.-out. 2026 (URL em 2.6) | Página 1 de 2 (resumo); página 2 não lida | FSP350-60APN, mag-amp de 3,3 V. | A isolação entre os terminais do indutor saturável rompeu e ligou o pulso do enrolamento de 5 V ao trilho de 3,3 V; o capacitor de filtro estufou e o OVP disparou. | Indutor novo, normal depois de três testes. RELATO. |
| 7 | elforum.info, PPQ-1003-R4 com saídas baixas, 2011 | Via relatório 11 (não relido) | **Irmã da PPQ-1003D**: todas as saídas baixas, estáveis e ruidosas; nenhuma potência para a carga. | TL431 + 2SA1020 no 3,3 V; todas as peças medidas boas; nenhum capacitor trocado; controlador trocado sem efeito. | Abandonado. RELATO. |
| 8 | Svenska ElektronikForumet, hiccup da PPQ-1003D, 2013 | Via relatórios 04 e 11 | **PPQ-1003D**: saídas ciclam até dois terços e caem. | Eletrolíticos de saída trocados; ciclagem mais lenta. | Sem solução. RELATO. |

Padrões (DEDUÇÃO a partir de oito relatos, uma amostra pequena):

- Um trilho mag-amp baixo ou colapsando foi causado por perda de folga em dois dos três casos resolvidos (capacitores do primário; trilho principal com pouca carga) e pelos semicondutores do reset em um. Em nenhum o próprio núcleo saturável estava envelhecido; o único defeito ligado ao núcleo foi dano na isolação.
- Leituras de multímetro esconderam oscilação no caso 1. Uma leitura do trilho de 3,3 V no osciloscópio é obrigatória antes de qualquer conclusão a partir de "2,9 V".
- Trocar só os capacitores do secundário não curou os casos 1 e 2.

## 7. O que isto muda para as causas candidatas 2, 3 e 4 (DEDUÇÃO)

| Candidata | Situação na rodada 1 | Depois desta rodada |
|---|---|---|
| 2. 5 V abaixo do mínimo de 2 A enquanto a placa está em reset | Plausível, não medida | Reforçada e tornada mais específica. Com um mag-amp, um trilho principal com pouca carga não perturba só o 12 V e o 24 V: ele tira a folga do trilho de 3,3 V. O trilho de que as FPGAs e a flash dependem é o que sofre. Duas falhas de partida documentadas de cargas digitais têm esta causa (3.2). A pré-carga interna relatada no 5 V é de cerca de 0,1 A. Também oferece uma explicação para a leitura de 2,9 V. Ainda depende da corrente de 5 V do scanner, não medida. |
| 3. Anomalias de rampa | Capacitores de saída envelhecidos como causa suspeita | Existe uma segunda fonte de anomalias de rampa que os capacitores não explicam: a malha do mag-amp na partida (sem reset até seu amplificador de erro estar vivo, excursão até o trilho, sobressinal com carga leve) e sua interação com uma malha principal em modo corrente. Esperar a anomalia no 3,3 V e não no 5 V, e esperar que ela varie conforme a carga do 5 V sobe. Um degrau ou recuo no 3,3 V quando a placa sai do reset violaria a exigência de rampa "monotônica" das FPGAs do relatório 08. |
| 4. Trava de OVP | Enfraquecida pela leitura de 4,95 V e pela cura com reconexão CC | Mecanismo agora concreto (zener + optoacoplador + BT169D relatados numa irmã) e um novo caminho de disparo identificado (sobressinal do mag-amp contra um limiar que pode ser tão baixo quanto 3,6 V; a margem no 5 V era só 0,25 V enquanto ele estava em 5,5 V). A objeção da rodada 1 continua intacta: ela não explica uma partida falha em que os trilhos estão presentes. Manter como explicação só para eventos de "tudo em zero até ciclar a rede", se ocorrerem. |

Uma medição decide a maior parte disto: capturar 5 V, 3,3 V e 12 V na placa em partidas boas e ruins, com e sem uma carga de teste de 2 A no 5 V.

## 8. Lista de verificação de bancada (só lado secundário)

Regras de segurança para todos os passos: terra do osciloscópio e comum do multímetro só nos pinos COM da saída; nada no lado primário do rasgo de isolação (FAN4803, SCR1, capacitor principal, dissipador HS1) deve ser sondado; os dois dissipadores não podem ser interligados (nota do datasheet); CA desligada e saídas descarregadas antes de mudar uma garra de sonda; sondas x10; resistores sobre uma chapa metálica, nunca sobre a bancada ou encostados em plástico. Não conectar nem desconectar os conectores CC com a fonte ligada.

**Passo 0 - Preparação**

1. Cargas de teste: 5 V: 2,5 ohm (quatro de 10 ohm 5 W em paralelo) ou 2,2 ohm 50 W com carcaça de alumínio sobre uma chapa. 12 V: 56 ohm 5 W. 3,3 V: 3,3 ohm 10 W (1 A, 3,3 W) para os ensaios de bancada. 24 V: nenhuma necessária (mínimo de 0 A).
2. Montar um chicote curto com as carcaças JST VH correspondentes para que os resistores se liguem no CN2/CN3 da fonte e o scanner possa ser conectado em paralelo. Confirmar as funções dos pinos com o multímetro (o relatório 01 observa que a numeração dos pinos difere entre documentos).
3. Ler e anotar as marcações das peças tipo TL431, do PNP perto da seção de 3,3 V, dos zeners perto do U2 e dos resistores de carga fixos; comparar com a descrição da irmã (27, 51, 270 ohm; 2SA1020; zeners de 3,6 V e 5,4 V).

**Passo 1 - Fonte sozinha, carga mínima satisfeita (referência)**

1. Scanner desconectado. As três cargas de teste instaladas.
2. Multímetro no conector da fonte: trilho de 5 V, trilho de 3,3 V, 12 V, 24 V. Esperado se saudável: 3,3 V dentro de 3,2 a 3,4 V, 5 V no valor ajustado, 12 V dentro de 11,76 a 12,84 V (relatório 07).
3. Osciloscópio, acoplamento CC, limite de 20 MHz: 3,3 V e 5 V. Procurar oscilação na frequência da rede (120 Hz) ou de baixa frequência (hipóteses B e E). Depois acoplamento CA para o ripple contra o limite de 100 mV.
4. Ainda não mexer no SVR1 nem no SVR2.

**Passo 2 - Igual, com a carga de teste do 5 V retirada (testa diretamente a candidata 2 e a hipótese D)**

1. Retirar só o resistor do 5 V; manter o 3,3 V e o 12 V com carga.
2. Repetir as leituras de multímetro e osciloscópio. Registrar quanto o 3,3 V e o 12 V se movem.
3. Leitura passa/falha: se o 3,3 V cai (em direção aos 2,9 V de 2024) ou fica ruidoso sem a carga do 5 V e se recupera com ela, a carga mínima no 5 V governa o trilho de 3,3 V nesta unidade.
4. Opcional: carregar mais só o 3,3 V (dois de 3,3 ohm em paralelo, 2 A) e observar o 5 V (hipótese H).

**Passo 3 - Forma de onda do mag-amp (testa as hipóteses C, D, F)**

1. Achar o retificador do 3,3 V (diodo duplo no dissipador do secundário) e o reator saturável (toroide pequeno com poucas espiras de fio grosso em série com ele).
2. Canal 1 no lado do enrolamento do reator, canal 2 no lado do retificador, ambos referenciados ao COM. Esperar dezenas de volts pico a pico e uma excursão negativa; pôr a sonda em x10 e começar em 10 V/div.
3. Imagem saudável: o canal 2 repete o canal 1 com a borda de subida de cada pulso positivo atrasada; o atraso diminui à medida que se acrescenta carga no 3,3 V.
4. Leitura: atraso longo enquanto a saída está baixa significa que o controle está pedindo reset demais (hipótese C; então medir o pino de referência do TL431: cerca de 2,5 V em regulação; menos que isso com reset ainda fluindo aponta para o PNP, o TL431 ou um estágio de proteção). Atraso perto de zero enquanto a saída está baixa significa falta de folga (D ou E) ou perda no diodo/núcleo (F). Tremulação na borda de subida significa que a malha do mag-amp está instável (seção 2.5).
5. Repetir com e sem a carga de teste do 5 V.

**Passo 4 - Capturas de partida, fonte sozinha (testa as candidatas 3 e 4)**

1. Quatro canais: 5 V, 3,3 V, 12 V e os pinos do LED do optoacoplador de OVP (lado secundário; identificá-lo como aquele cujo LED vai aos zeners, não ao amp-op). Disparo único, disparo no 5 V subindo através de 1 V, 20 ms/div, depois 200 ms/div.
2. Dez partidas a frio com todas as cargas de teste; dez só com as cargas internas (todos os resistores externos retirados, carga mínima violada de propósito; só cargas resistivas, nunca com o scanner).
3. Registrar em cada uma: pico do 5 V contra 5,75 V; pico do 3,3 V contra 3,6 V; qualquer degrau ou recuo; tempo de 10 % a 90 %; se todos os trilhos colapsam e ficam em zero.
4. Se ocorrer um evento de trava: deixar a CA ligada por um minuto e confirmar que as saídas ficam em zero; depois tirar a CA por cinco minutos e confirmar a recuperação. Essa é a assinatura do OVP (seção 4.4).

**Passo 5 - Experimento seguro de carga de teste com o scanner (A-B-A)**

1. Primeiro medir a corrente real de 5 V e de 3,3 V do scanner, no primeiro segundo e em funcionamento: um alicate amperímetro CC nos fios de 5 V, ou a queda num shunt de 10 miliohms no chicote. Se a corrente de 5 V durante o reset já está acima de 2 A, a candidata 2 está encerrada e o resistor é inútil.
2. Conferir o total: corrente de 5 V do scanner mais 2,1 a 2,4 A tem de ficar abaixo dos 10 A nominais (e abaixo de 70 % da potência nominal sem ventilação forçada, conforme o relatório 01).
3. A: 30 partidas a frio (CA desligada pelo menos 5 minutos entre partidas, ou o intervalo em que o defeito normalmente aparece) sem a carga de teste. Contar as falhas; em cada falha capturar os quatro canais no conector da placa.
4. B: 30 partidas a frio com o resistor de 2,5 ohm no 5 V no conector da fonte (e o de 56 ohm no 12 V, se a corrente de 12 V medida ficou abaixo de 0,2 A).
5. A de novo: 30 partidas sem. O defeito deve voltar se o resistor foi a cura.
6. Leitura do resultado: zero falhas em 30 partidas só limita a taxa de falha abaixo de cerca de 3 / 30 = 10 % (regra de três, 95 %). Se a taxa de falha de referência em A está abaixo de cerca de uma em cinco, 30 partidas são poucas; estender B até que sua contagem seja claramente diferente da de A.
7. Durante B, conferir a temperatura do resistor depois de 15 minutos e não deixar a bancada sem supervisão. Isto é um dispositivo de teste, ainda não um conserto permanente: uma pré-carga permanente precisa de um resistor montado, com folga de potência e ventilação, e deve vir depois, não no lugar, do conserto do que envelheceu.

**Passo 6 - Só depois dos passos 1 a 5: ajuste**

1. Com a carga mínima satisfeita e o scanner conectado, ajustar primeiro o 5 V (manual: 5,3 V +0/-0,1, medido na placa), depois o 3,3 V. Girar devagar, observando os dois trilhos; cada trilho move o outro se o circuito de detecção os mistura.
2. Manter o 5 V em 5,3 V ou menos e o 3,3 V em 3,4 V ou menos. Se o SVR2 tiver de ficar perto do fim de curso para chegar a 3,3 V, pare: isso é um defeito a encontrar (seção 2.7), e girar mais leva o trilho para a janela de OVP quando as condições mudarem.
3. Nunca testar o OVP girando os trimpots para cima com o scanner conectado: o limiar do 3,3 V pode chegar a 4,3 V, e o relatório 08 dá 4,6 V como máximo absoluto das FPGAs.

## 9. Fontes: como cada uma foi lida, e o que não foi lido

Lidas como texto bruto extraído (por mim, completas): Mammano SEM-500 Topic 7 (11 páginas); artigo SR-6 de Jamerson e Hosseini, incluindo o Apêndice I até o corte da extração perto do fim; Magnetics SR-4 (12 páginas, tabelas puladas); ST AN1007 (6 páginas); datasheet UC2838A/UC3838A; boletim Metglas MAGAMP; tópico AXP do Badcaps; tópico CX600 do Badcaps; primeira visualização de página do tópico do EEVblog.

Lidas por meio de uma extração escrita por modelo (modo "resumo"): todas as patentes (US 6,501,666; 5,521,808; 6,147,476; 6,504,737); catálogo da Toshiba (parcial: as páginas de circuito de reset e de precauções não estavam na extração); blogs da TDK-Lambda; FAQ da Mean Well; FAQ da Supermicro; tópicos do DigiKey TechForum; Power Tip 38 de Kollman; artigo de Billings; notas de Goldwasser (primeiros 100.000 de cerca de 189.000 caracteres); datasheet TI LM358 (primeiros 100.000 caracteres); datasheet TE HS; artigo da Riedon; datasheet da PPT-125; tópico do elektroda; tópicos do All About Circuits; tópico "Excellent Power" do Badcaps; tópico do TI E2E.

Não lidas ou com falha:

- Aviso da Mean Well "No More Minimum Load Limit ... G3 Family": página removida (só o título). NÃO VERIFICADO.
- Dica técnica da Jameco sobre carga mínima (https://www.jameco.com/Jameco/workshop/techtip/fullload.html): captura falhou.
- Tópico de esquema da Mean Well NES no endless-sphere.com: bloqueado por proteção contra robôs. Um esquema da Mean Well obtido por engenharia reversa mostrando a trava de OVP e a ligação do LM358 teria sido a melhor comparação; não obtido.
- Tópico de mag-amp do All About Circuits, página 2.
- mikrocontroller.net "Der magnetische Verstaerker": só a página 3 de 4 foi aberta; trata de transdutores na frequência da rede e não era relevante.
- Série de consertos da Tom's Hardware (as páginas abertas tratavam do trilho de standby de 5 V, não do mag-amp); ON Semi TND359, Fairchild AN-4134, TI SLYT105, tópico do fórum da Power Integrations: abertos e vistos como não cobrindo mag-amps.
- Notas de aplicação da Vacuumschmelze sobre indutores de mag-amp: a busca devolveu só páginas de produto; nada lido. Não encontrado.
- Artigos de conferência citados por Jamerson (Lee/Chen/Jamerson APEC 1988 sobre condições extremas de carga; Tedder 1988 sobre limitações do mag-amp): não encontrados online.
- Os tópicos do elforum.info e do Svenska ElektronikForumet não foram relidos; este relatório depende dos relatórios 04 e 11 para eles.
- Nenhum esquema, nota de serviço ou desmontagem da seção mag-amp da PPQ-1003 foi encontrado.

## 10. Registro de buscas (47 consultas distintas)

Inglês: artigo do seminário Unitrode sobre mag-amp SLUP129; aplicação do UC3838 e comportamento com carga leve; guia de projeto de mag-amp da Magnetics Inc.; guia de aplicação Metglas MAGAMP; FAQ da Mean Well sobre carga mínima e carga de teste; boletim SR-4 da Magnetics; notas de mag-amp MS/MT amorfos da Toshiba; indutores de mag-amp Vacuumschmelze 6025Z; conserto de trilho de 3,3 V mag-amp baixo em ATX (Badcaps); 3,3 V de ATX alto demais sem carga; projeto de referência ATX da ON Semi com mag-amp; notas de distribuidores Mean Well sobre carga mínima; carga mínima não atendida durante o reset da placa; regulação cruzada em conversor forward de várias saídas; trava de OVP com optoacoplador versus crowbar com SCR; LM358 no secundário de SMPS com OVP/SCR; Mean Well G3 "no more minimum load"; relatos de conserto de mag-amp em fontes industriais de várias saídas; modos de falha de pós-regulador por reator saturável; artigo de Lee/Chen/Jamerson sobre carga extrema; notas de aplicação de mag-amp da Fairchild; projetos de referência de mag-amp da TI; esquemas de fontes Mean Well de várias saídas com mag-amp; explicações de circuito de trava de OVP com LM358; disparo de OVP da Mean Well depois de ajuste; sobressinal de partida disparando OVP com capacitor de partida suave envelhecido; 3,3 V de ATX em 2,9 V com fio de sensoriamento; LM358 como amplificador de erro de mag-amp; esquemas da Mean Well obtidos por engenharia reversa com LM358; notas de aplicação sobre resistor de pré-carga (XP, Cosel, Artesyn); falha de boot de placa embarcada e carga mínima; modos de falha do LM358 em fontes; limitações de mag-amp de Tedder; crowbar de OVP de Billings; redução de potência de resistores com carcaça de alumínio; envelhecimento de núcleos amorfos; defeitos de cursor de trimpot; guias de projeto de sangria/pré-carga de mag-amp; folga do TL431 em circuitos mag-amp de 3,3 V.
Russo: três consultas sobre o amplificador magnético de 3,3 V em fontes ATX (conserto, relatos de fórum, princípio de funcionamento). Chinês: saída de 3,3 V de mag-amp baixa, conserto. Alemão: Magnetverstaerker / Transduktor, pós-regulação e carga mínima. Português: amplificador magnetico em fonte ATX 3,3 V, conserto. Japonês: carga mínima e circuito de reset de mag-amp de 3,3 V. Polonês: indutor saturável de 3,3 V em ATX, conserto.
As buscas em outras línguas que não o inglês produziram um tópico utilizável (elektroda.pl) e, fora isso, artigos gerais ou resultados sem relação.
