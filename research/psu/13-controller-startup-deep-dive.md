# 13 - Partida do controlador e alimentação do VCC: estudo aprofundado (FAN4803 e a família de controladores combinados PFC/PWM)

English version: [13-controller-startup-deep-dive.en.md](13-controller-startup-deep-dive.en.md)

Data da pesquisa: 2026-12-05. Rodada 2, somente a causa candidata nº 1. Nada aqui foi medido na nossa unidade e nenhuma causa é afirmada para ela.

## Resumo (pt-BR)

- Achei um segundo tópico sobre a **mesma fonte** (placa "PPQ-1003-R4", FAN4803CP2), num fórum romeno, que descreve o circuito de partida ativa: um resistor de 15 kΩ vindo da tensão retificada, um transistor 2SC4242 com zener de 13,6 V na base, e depois a alimentação pelo secundário do indutor do PFC. É relato de fórum, a conferir na placa.
- A segunda página do tópico sueco (PPQ-1003D) dá a assinatura mais útil: todas as saídas sobem a cerca de 2/3 e caem a zero, sem parar, cerca de 70 vezes por minuto, com ou sem carga; depois da troca de eletrolíticos o ritmo ficou bem mais lento. Sem solução.
- Nos relatos com controladores da família (CM6800, ML4800, FAN4800, FAN4801, FAN4803), **nenhum** confirmou o eletrolítico do VCC como culpado de partida intermitente. Os culpados confirmados foram outros: resistores do divisor do PFC com cola condutiva, zener de 15 V em curto, eletrolítico do secundário, resistor do regulador de 3,3 V, o próprio CI.
- Em fontes com outros controladores e o mesmo esquema de partida, o eletrolítico do VCC e o resistor de partida aparecem como culpados confirmados, mas também há casos em que trocar o capacitor não resolveu.
- A literatura dá a conta: C = I × t / ΔV. Para o FAN4803 a janela é 2,4 a 3,4 V e o consumo 2,5 a 4 mA mais a carga de portão; os fabricantes da família recomendam 47 a 330 µF.
- Carga no instante da partida importa nos dois sentidos: carga pesada ou muito capacitiva atrasa a subida e o VCC acaba antes; carga leve demais deixa o enrolamento auxiliar sem energia. No FAN4803 o auxiliar fica no indutor do PFC, que para de chavear com carga leve.
- Dá para separar quase tudo pelo secundário com o osciloscópio (tabela abaixo). Medir o VCC no primário só com sonda diferencial ou transformador de isolamento; a alternativa barata é injetar 15 V externos no VCC com a rede desligada.

## Rótulos e profundidade de leitura

- **VERIFICADO**: lido por mim no texto completo da página ou PDF baixado (salvo localmente e pesquisado).
- **VERIFICADO-X**: lido por meio de uma ferramenta de busca de páginas que devolve uma extração da página; a redação e os detalhes podem estar incompletos.
- **RELATO**: história de fórum, lida na página; não confirmada de forma independente.
- **NÃO VERIFICADO**: visto só num trecho de resultado de busca.
- **DEDUÇÃO**: meu raciocínio ou minha conta a partir de números lidos.

## 1. Família de controladores: números de partida lidos nos datasheets

| CI | UVLO liga | Histerese / desliga | Corrente de partida | Grampo / OVP do VCC | Outros | Fonte |
|---|---|---|---|---|---|---|
| FAN4803 / ML4803 | 12 V (11,5-12,5) | 2,9 V (2,4-3,4), desliga em 9,1 V | 0,2 mA típ., 0,4 máx. | OVP 16,3 V (15,5-16,8); grampo 17,5 V a 10 mA (16,7-18,3) | sem VIN-OK, sem partida suave do PWM | Datasheet Fairchild FAN4803 REV 1.2.3, Electrical Characteristics e "Generating VCC": https://www.mouser.co.uk/ds/2/308/FAN4803-1122286.pdf (VERIFICADO) |
| ML4824 | 13 V (12-14) | 3,0 V (2,7-3,3) | 0,7 mA típ., 1,0 máx. | shunt interno 13,5 V (12,8-14,4), máx. 55 mA | componente alimentado por corrente; pino de partida suave do PWM, VIN-OK | Datasheet Fairchild ML4824 REV 1.0.6, "Generating VCC": https://www.mouser.com/datasheet/2/149/ML4824-1-1010935.pdf (VERIFICADO) |
| ML4800 | 13 V (12,4-13,6) | 2,8 V (2,5-3,1) | 200 µA típ., 350 máx. | nada interno; precisa de regulador externo de 15 V ou zener | componente alimentado por tensão | Datasheet Fairchild ML4800, "Generating VCC": https://www.mouser.com/datasheet/2/149/fairchild%20semiconductor_ml4800-320583.pdf (VERIFICADO) |
| CM6800U / 02U / 62U | 13 V (12,5-13,5) | desliga em 10 V (9,5-10,5) | 50 µA típ., 65 máx. | zener de 17 V (16,15-17,85) a 20 mA | funciona de 10 a 17,9 V | Datasheet da família Champion CM6800U Rev 1.0 (2014), "Generating VCC": https://www.kediman.com/attaches/2017/04/908-0n4C6q.pdf (VERIFICADO) |
| CM6803 | 15 V (14,7-15,3) | 5 V | 100 µA típ., 150 máx. | OVP do VCC 17,9 V, rearma em 16,4 V; sem zener interno | VIN-OK, partida suave do PWM de 10 ms | Datasheet Champion CM6803: https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/188/CM6803.pdf (VERIFICADO) |

Os datasheets do FAN4800, CM6802, CM6805 e ML4841 não foram abertos nesta rodada (os links do FAN4800 devolveram 404 ou uma página de documento inexistente), então nenhum número é dado para eles.

O que os fabricantes dizem sobre a rede do VCC (tudo VERIFICADO, mesmas fontes):

- FAN4803: o grampo interno deve ser protegido por um resistor em série com a alimentação de polarização (tipicamente 14 a 18 V), dimensionado para os 4 mA máximos do CI mais as duas correntes de acionamento de portão; o grampo tolera 10 mA. O comparador de OVP atua só no PFC e se rearma sozinho; o exemplo do datasheet associa 15 V no VCC a 400 V no barramento e 16 V a 426 V.
- FAN4803: espera-se que o VCC venha de um enrolamento no indutor do boost. Com carga leve o PFC pode disparar até que o OVP do VCC o pare, e a solução mostrada (Fig. 9) é um offset no ISENSE que força o ciclo de trabalho do PFC a zero com carga leve.
- ML4824: exemplo resolvido para o resistor em série, RBIAS = (20 V - 14,6 V) / (19 mA + 11 mA) = 180 Ω; a verificação no VCC mínimo dá 42,2 mA contra o limite de 55 mA; diz-se que um eletrolítico de 100 a 330 µF é necessário na maioria das aplicações, também como parte do bootstrap de partida.
- ML4800: RBIAS = (20 V - 15 V) / (6 mA + 9 mA + 5 mA) = 250 Ω, escolhido 240 Ω; eletrolítico de 47 a 220 µF.
- CM6800U: o enrolamento de bootstrap pode ficar no indutor do PFC ou no transformador do conversor CC-CC; a tensão do enrolamento deve ficar entre 15 e 18 V; filtro RC entre o enrolamento e o VCC com R × IVCC de cerca de 2 V; eletrolítico de 47 a 220 µF.
- CM6803: um filtro RC entre o enrolamento de bootstrap e o VCC é dito necessário. A lista da Champion de melhorias sobre o FAN4803 inclui o comparador VIN-OK e a partida suave de 10 ms, o que confirma que o FAN4803 não tem nenhum dos dois.

## 2. O circuito de partida da PPQ-1003D conforme descrito num fórum (RELATO)

Fonte: elforum.info, "FAN4803 (ML4803)", 3 páginas, todas lidas: https://www.elforum.info/topic/33851-fan4803-ml4803/ (páginas /page/2/ e /page/3/). Um participante conserta uma fonte marcada "PPQ-1003-R4" na placa e em C1, identificada por ele como PPQ-1003D, com 3,3 V 10 A, 5 V 10 A, 12 V 2 A, 24 V 0,3 A.

| Item relatado | Detalhe |
|---|---|
| Alimentação de partida | Um único resistor de 15 kΩ alimentado pela tensão retificada pulsante de 100 Hz, tomada antes do diodo CR1 |
| Regulador de partida | Transistor 2SC4242 com um zener de 13,6 V na base; a tensão regulada no emissor alimenta C11 (o trilho do VCC) |
| Alimentação em funcionamento | Secundário do indutor do PFC (L2); MOSFET do PFC 2SK1940, MOSFET do PWM 2SK2850 (chave única) |
| Capacitores perto da alimentação do CI (nomeados por quem respondeu, a partir do desenho do participante) | dois de 1 µF / 50 V, um de 4,7 µF / 50 V, um de 470 µF / 25 V |
| Secundário | 2 x SBL3040PT (3,3 V e 5 V), BYQ28X200 (12 V), AN7924 para 24 V, 2SA1020 + TL431 para 3,3 V, amp-op "6358", optoacoplador PC123 |
| Pré-cargas | 27 Ω no 3,3 V, 51 Ω no 5 V, 270 Ω no 12 V, 2-3 W |
| OVP | segundo optoacoplador acionado através de zeners de 3,6 V e 5,4 V a partir dos trilhos de 3,3 V e 5 V; no primário, o transistor dele dispara um tiristor BT169D |
| Sintoma daquela unidade | todas as saídas baixas, estáveis mas ruidosas, sem potência disponível; conversor medido em 33 kHz |
| Medições | pino 7 estável em 14,6 V com muito ruído, sem ciclagem; pino 6 sem tensão; CI trocado sem mudança; capacitores conferidos só por capacitância |
| Conselho dado | trocar primeiro os dois de 1 µF e o de 4,7 µF (e o de 470 µF), qualquer que seja a leitura de capacitância, porque o que importa é a ESR; olhar o pino 7 no osciloscópio procurando ciclagem entre os limiares de ligar e desligar |
| Resultado | sem solução; o dono desistiu depois de não achar nenhuma peça ruim |

DEDUÇÃO a partir desta descrição mais os números do datasheet (a conferir na placa; os valores vêm de uma única postagem de fórum):

- A saída do regulador é cerca de 13,6 V menos uma queda base-emissor, uns 13 V. O CI precisa de 11,5 a 12,5 V para partir, então a margem é pequena: um zener que lê baixo, um capacitor de VCC com fuga ou um transistor fraco poderiam deixar o VCC parado abaixo do limiar de partida.
- Ao contrário de um simples resistor de sangria, este regulador fica acima do nível de parada de 9,1 V. Ele pode manter o CI vivo sozinho sempre que os 15 kΩ conseguirem fornecer a corrente de funcionamento: 4 mA exigem cerca de 73 V de tensão retificada instantânea (4 mA × 15 kΩ + 13 V), antes de somar a corrente de acionamento de portão. Se o trilho cai a 9,1 V depende, portanto, da carga de portão e de a alimentação pelo indutor do PFC assumir.
- A pré-carga de 51 Ω no 5 V puxa cerca de 0,1 A, muito abaixo da carga mínima de 2 A do datasheet.

## 3. Mecanismos de falha documentados, com fontes

### 3.1 Eletrolítico do VCC: capacitância e ESR

- Mecanismo (VERIFICADO): o CI parte no limiar superior e para no inferior; se o enrolamento auxiliar não assumiu, a unidade fica ciclando. A TI lista as soluções: mais espiras no auxiliar, mais capacitância no VDD, menos capacitância na saída, menor resistência em série no caminho do diodo auxiliar. TI SLUA783 "Troubleshooting TI PSR Controllers", seção 2.1: https://www.ti.com/lit/pdf/slua783
- Cálculo resolvido (VERIFICADO-X): onsemi AND8069/D, seção "Reducing the Burst in Overload Mode", pp. 11-12, usa C × V = I × T. Com 22 µF, 1,5 mA e uma janela de 12 V a 10 V obtém 29 ms de tempo de funcionamento; acrescenta que esse tempo deve exceder o tempo de subida da saída. https://onsemi.com/download/application-notes/pdf/and8069-d.pdf
- Exemplo de projeto resolvido (VERIFICADO-X): datasheet TI UCC28C4x SLUS458I, seção 8.2.2.9 "Start-Up Circuit": resistência de partida de 420 kΩ dando 250 µA em rede baixa, um capacitor de VDD de 120 µF, tempo de partida de cerca de 7 s. https://ti.com/document-viewer/UCC28C45/datasheet/GUID-45491580-EBE7-4979-B9B6-47B46ED75213
- Método (VERIFICADO-X): datasheet TI UCC28740 SLUSBF3D, seção 8.2.2.8, dimensiona CVDD como o maior de três resultados: partida até a saída atingir o alvo, um transitório de retirada de carga e o ripple sem carga. https://ti.com/document-viewer/UCC28740/datasheet/vdd-capacitance-cvdd-slusbf33440
- Aplicado ao FAN4803 (DEDUÇÃO): o tempo de sustentação por microfarad é ΔV / I. O típico 2,9 V / 2,5 mA dá cerca de 1,2 ms por µF; o pior caso 2,4 V / 4 mA dá 0,6 ms por µF; ambos encolhem quando se soma a corrente de acionamento de portão (Qg × f para dois MOSFETs, PWM a 134 kHz no -2). Cobrir a subida de saída de 50 ms do datasheet exigiria mais de cerca de 83 µF no pior caso, mesmo sem corrente de portão. Um capacitor que perdeu metade do valor reduz o tempo à metade.
- ESR (DEDUÇÃO): as saídas são especificadas para picos de 1 A, então 1 Ω de ESR sem um bom cerâmico em paralelo dá quedas perto de 1 V a cada borda; é por isso que o datasheet chama o desacoplamento cerâmico de crítico.
- Não existe no datasheet do FAN4803 fórmula do fabricante para o capacitor do VCC (ausência VERIFICADA); as notas da família só dão faixas (seção 1).

### 3.2 Resistores de partida / de sangria

- Afirmação genérica (VERIFICADO-X): resistores de partida costumam abrir sem sinal visível; uma leitura no circuito maior que o valor marcado indica peça ruim. Notas de SMPS do repairfaq.org: https://www.repairfaq.org/sam/smpsfaq.htm (foram cobertos os primeiros 100.000 caracteres da página).
- Caso confirmado: ver G1 na seção 7.

### 3.3 Circuitos de partida ativa (transistor + zener)

- Não foi encontrada nota de aplicação descrevendo modos de falha de um regulador de partida discreto com transistor e zener. Evidência de campo: um zener de 15 V em curto numa fonte com FAN4800 (caso C2), um transistor mais zeners no ramo de proteção do VCC de uma fonte com NCP1203 (rodada 1, relatório 03, caso 12).
- Para o nosso modelo, as peças a testar são o resistor de 15 kΩ, o zener de 13,6 V e o 2SC4242 (seção 2, RELATO).

### 3.4 Retificador do bootstrap, resistor em série, capacitores de acoplamento

- Mean Well PSP-500 (FAN4803): conselho de conferir os resistores de partida R17/R18 mesmo que pareçam bons, depois a cadeia de autoalimentação D36, R51, C45 e R52; um membro conclui que a unidade parte mas nunca passa para a autoalimentação. Tópico lido por inteiro (uma página), sem solução. RELATO. https://www.cqham.ru/forum/archive/index.php/t-34682.html
- No tópico da PPQ, os dois eletrolíticos de 1 µF e o de 4,7 µF em volta da alimentação do CI foram apontados como os primeiros suspeitos (seção 2). RELATO.

### 3.5 Região do grampo / OVP do VCC

- Texto e números do FAN4803 na seção 1. O PFC fica parado enquanto o VCC está acima de cerca de 16,2 V e volta abaixo disso; não é uma trava. VERIFICADO.
- DEDUÇÃO: um resistor em série ausente ou em curto deixa o bootstrap empurrar mais de 10 mA para o grampo; um zener de grampo externo com fuga carrega o VCC durante a partida.

### 3.6 PFC que não eleva a tensão

- Família CM6800: o PWM fica bloqueado até a realimentação do barramento atingir cerca de 2,3 a 2,5 V (VIN-OK), então um PFC que não eleva dá uma fonte que não parte ou parte atrasada. Confirmado em campo no caso C1 e descrito num teste de bancada (PWM liberado perto de 360 V no barramento). RELATO, vlab.su: https://vlab.su/viewtopic.php?p=766359 (VERIFICADO-X).
- FAN4803: sem VIN-OK, então o PWM funciona a partir do barramento não elevado; mas a alimentação em funcionamento vem do indutor do boost. DEDUÇÃO: se o PFC não está chaveando, esse enrolamento não entrega nada e o VCC depende só do regulador de partida.

### 3.7 Subtensão de rede (brown-out)

- O FAN4803 lista proteção contra subtensão de rede sem nenhum limiar (rodada 1). Nenhuma fonte nova encontrada.

### 3.8 Outras peças que produziram os mesmos sintomas na família

Cola condutiva sobre resistores de alto valor (C1), CI controlador com defeito (C6, C7), um resistor de regulador do secundário (C4), um eletrolítico do secundário (C3). Ver seção 7.

## 4. Assinaturas no lado secundário

Todas as linhas são DEDUÇÃO construída sobre as fontes citadas; "peça a conferir" lista as peças na ordem sugerida pelos relatos.

| Assinatura no lado secundário (osciloscópio nas saídas) | Mecanismo | Peça a conferir | Base |
|---|---|---|---|
| Todos os trilhos sobem juntos até uma fração (cerca de 2/3 relatado), caem a zero, repetem num ritmo constante (cerca de 70 por minuto relatado), idêntico com e sem carga; tique audível no mesmo passo | Tentativas de partida repetidas; ou o VCC ciclando entre 12 V e 9,1 V ou uma proteção cortando cada tentativa | Eletrolítico do VCC e os eletrolíticos pequenos ao lado do CI; diodo do bootstrap e resistor em série; depois o caminho de realimentação e de OVP | Tópico sueco da PPQ-1003D, página 2 (S2); SLUA783 seção 2.1 |
| Mesmo padrão, e o ritmo de repetição muda quando os eletrolíticos são trocados | Período definido pelo tempo de carga de um capacitor (reservatório do VCC ou rede de partida suave do PFC) | Igual ao acima; anotar qual capacitor foi trocado | S2 (ritmo caiu depois da troca de capacitores); quem respondeu associa o período à partida suave do PFC |
| Duração do surto quase constante de uma tentativa para outra e próxima de C × ΔV / I | Reservatório do VCC descarregando sem que o auxiliar assuma | Caminho do bootstrap, atividade do estágio PFC | AND8069 pp. 11-12 |
| Nenhuma subida por segundos ou minutos, depois uma partida normal; ou morta até que se toque em algo | VCC parado logo abaixo do limiar de partida | Resistor de partida, zener e transistor do regulador de partida, fuga no VCC (capacitor, CI, grampo) | G1, G2, G4 |
| Falha a frio, parte depois de aquecer (secador de cabelo, ou depois de ficar ligada) | ESR ou capacitância do eletrolítico piorando com a temperatura | Eletrolítico do VCC; eletrolíticos auxiliares do secundário; eletrolíticos do standby | G3; rodada 1, relatório 03, casos 3 e 13; artigo do habr (C12) |
| Um pulso curto em todos os trilhos, depois nada até ciclar a rede | Proteção com trava; neste modelo o optoacoplador do OVP dispara um tiristor no primário | Sobressinal do 3,3 V e do 5 V, os zeners de 3,6 V e 5,4 V, as peças do regulador de 3,3 V | Tópico do elforum (seção 2); C4 para o caso ATX análogo |
| Um trilho muito acima do nominal durante o pulso enquanto os outros estão normais | Defeito no próprio regulador daquele trilho; o supervisor ou o OVP desliga | Resistores de referência, TL431, pós-regulador | C4 |
| Trilhos presentes mas baixos, ruidosos, sem potência disponível; ripple numa frequência menor que a esperada | Conversor funcionando num modo limitado | Sem solução no único relato | Tópico do elforum |
| Trilhos partem, mas uma saída nunca aparece ou a fonte para sob carga | Defeito em retificador ou eletrolítico do secundário | Diodos de saída, eletrolíticos do secundário | C5; rodada 1, relatório 03, casos 3 e 4 |
| Partida bem-sucedida depois que a carga é retirada e reconectada | Ver seção 5 | Capacitância de saída e corrente de carga no instante da partida, reservatório do VCC, caminho do bootstrap | SLUA783; AND8069; relatos de fórum na seção 5 |
| Degrau ou patamar na rampa no mesmo nível a cada vez | PWM funcionando com o barramento não elevado enquanto o PFC parte (sem partida suave neste CI) | Comparar com uma partida na outra tensão de rede, se disponível; capacitor principal | Datasheet do FAN4803, lista de melhorias do CM6803 |

Discriminadores úteis só no secundário: (a) período de repetição e se ele é constante; (b) nível de pico atingido em cada tentativa; (c) tempo entre ligar a rede e a primeira subida, comparado com o tempo de estabelecimento de 800 ms do datasheet; (d) a mesma captura só com as pré-cargas internas, depois com uma carga resistiva de 2 A no 5 V.

## 5. Por que retirar e reconectar a carga poderia deixar uma fonte dessas partir

Afirmações documentadas:

- Carga pesada ou de corrente constante na partida é o caso mais difícil para um controlador autoalimentado; reduzir a carga ou a capacitância de saída, ou aumentar o capacitor do VDD, ajuda. VERIFICADO, SLUA783 seção 2.1.
- O tempo de funcionamento com o reservatório deve exceder o tempo de subida da saída; caso contrário, ocorre uma falsa falha na energização. VERIFICADO-X, AND8069 p. 12.
- Um capacitor de saída grande pode impedir que o enrolamento auxiliar alimente o CI antes que o reservatório se esgote; a fonte então nunca parte e fica tentando de novo. RELATO, All About Circuits: https://forum.allaboutcircuits.com/threads/how-smps-starts-up-auxiliary-winding.179881/ (VERIFICADO-X).
- Cargas não lineares que puxam um surto na partida impedem a saída de atingir a regulação dentro do tempo permitido. VERIFICADO-X, Power Integrations PIU-106 (Rev. 11/09), causa "load characteristics": https://www.power.com/sites/default/files/PIU-106_FailsToReachRegulation.pdf
- Com carga de menos, a alimentação auxiliar pode colapsar porque a energia dos surtos é baixa. VERIFICADO-X, AND8069 p. 3.
- A TI observa que um resistor menor em série com o diodo auxiliar eleva o VDD por recolher mais energia de dispersão quando há alguma carga. VERIFICADO, SLUA783 seção 2.1.
- Um técnico relata que algumas fontes ATX não partem sem uma carga adequada e só fazem os ventiladores darem um tranco. RELATO, tópico do Badcaps C4.
- Uma fonte com pouca carga pode ficar fazendo tique repetidamente sem nada de errado. VERIFICADO-X, repairfaq.org.
- No tópico da PSP-500, um membro diz que a partida deve acontecer quase sem carga e que uma carga de lâmpada pode impedir a unidade de chegar ao modo de operação. RELATO, cqham.ru.
- No caso sueco da PPQ-1003D, o comportamento era o mesmo com e sem o scanner conectado. RELATO, S2.

DEDUÇÃO para um projeto com FAN4803:

1. Carga pesada demais no instante da partida (capacitância da placa mais conversores de ponto de carga puxando potência constante enquanto o trilho ainda está baixo): a subida da saída dura mais que o reservatório do VCC e a tentativa é abandonada. Desconectar a carga deixa a tentativa seguinte ter sucesso com as pré-cargas internas; reconectar então carrega uma fonte que já está funcionando com seu bootstrap.
2. Carga leve demais: o ciclo de trabalho do PWM é pequeno e, neste CI, o PFC vai a ciclo zero com carga leve; a alimentação em funcionamento é um enrolamento no indutor do PFC, então ela pode não entregar nada até aparecer carga real. Um degrau de carga na reconexão faz o PFC chavear.
3. Os dois sentidos preveem imagens diferentes no osciloscópio: o caso 1 mostra subidas parciais repetidas com a carga conectada e uma subida limpa sem ela; o caso 2 mostra o inverso.
4. Uma reconexão não consegue rearmar uma trava de tiristor no primário; se uma reconexão cura a falha, a trava não era o estado em que a fonte estava (mesmo argumento da rodada 1).

## 6. Medição no lado primário, se tiver de ser feita

- O primário não tem referência de terra; uma garra de sonda aterrada num nó do primário o coloca em curto e pode destruir peças do primário e o osciloscópio. Um transformador de isolamento permite pôr a garra num nó do primário; um autotransformador variável não isola. O capacitor principal continua carregado depois de desligar da tomada. VERIFICADO-X, Digi-Key, "Safely Test Line-Powered Switched Mode Power Supplies" (artigo coberto em parte): https://www.digikey.com/en/articles/safely-test-line-powered-switched-mode-power-supplies
- EEVblog, "Probing SMPS with oscilloscope" (3 páginas; página 1 lida, VERIFICADO-X): a maioria dos participantes recomenda uma sonda diferencial de alta tensão; um transformador de isolamento no equipamento em teste é dito útil mas não suficiente; deixar o osciloscópio flutuando é rejeitado; um osciloscópio portátil a bateria com sonda 100x é oferecido como outro caminho; diz-se que um multímetro cobre a maior parte da busca de defeitos. Produtos citados: Micsig DP10013, EEVblog HVP70, uma sonda passiva 100x P2301C. https://eevblog.com/forum/testgear/probing-smps-with-oscilloscope
- EEVblog, "HV differential probe versus isolation transformer" (1 página, VERIFICADO-X): um transformador de isolamento junto com um osciloscópio aterrado é descrito como perigoso porque um DR (dispositivo diferencial residual) pode não desarmar; sondas diferenciais são chamadas de ferramenta adequada, com limites na rejeição de modo comum e na faixa de atenuação. https://www.eevblog.com/forum/testgear/hv-differential-probe-versus-isolation-transformer/
- repairfaq.org: recomenda-se um transformador de isolamento para qualquer trabalho no lado da rede. VERIFICADO-X.

Alternativas baratas encontradas nos tópicos de conserto:

- Com a rede desconectada e o capacitor principal descarregado, injetar 15 V de uma fonte de bancada entre VCC e GND e procurar pulsos de portão; feito numa PSP-500 (resistores do barramento levantados, pinos 1 e 8 passaram então a chavear) e proposto para uma HRP-600. RELATO, cqham.ru e https://forum.allaboutcircuits.com/threads/meanwell-hrp-600-36-no-dc-output.209303/ (VERIFICADO-X). Isso testa o CI e o acionamento, não o caminho de partida.
- Verificações fora do circuito com a energia desligada: valor do resistor de partida, tensão do zener com uma fonte de bancada com limite de corrente, capacitância e ESR de cada eletrolítico pequeno perto do CI, resistência VCC-GND do CI (leituras de curto foram o achado em dois relatos de FAN4803/ML4800 da rodada 1).
- Um multímetro a bateria no VCC mostra um trilho parado ou ciclando bem o bastante para uma primeira resposta (DEDUÇÃO).

## 7. Relatos de conserto

### 7.1 Fontes com controlador combinado (a família)

| # | Unidade, CI | Sintoma | Culpado | Situação | Fonte |
|---|---|---|---|---|---|
| C1 | Corsair CX600, CM6800 | Power-good ausente de forma intermitente; barramento preso perto de 340 V em vez de cerca de 380 V | R2 e R3 (820 kΩ, divisor do barramento) liam 750 kΩ e 732 kΩ no circuito, dentro da tolerância fora do circuito; resíduo de cola limpo | Confirmado, parte todas as vezes | Badcaps (2026), tópico lido por inteiro, VERIFICADO: https://www.badcaps.net/forum/troubleshooting-hardware-devices-and-electronics-theory/troubleshooting-power-supplies-and-power-supply-design/3944678-corsair-cx600-power-supply-issues-no-power-good-intermittently-all-other-voltages-were-good-resolved |
| C2 | ATX de 750 W, FAN4800 | Morta; depois passou a parar de forma intermitente após alguns minutos | Zener de 15 V ZD3 em curto (tinha passado num teste de diodo antes) | Confirmado | jestineyong.com, VERIFICADO-X: https://jestineyong.com/750-watt-pc-power-supply-repaired/ |
| C3 | Mean Well SP-320-24, FAN4801 | Funciona menos de 1 s e para; parte quando quente | Eletrolítico C29 do secundário, na alimentação do ventilador; saída também ajustada alta demais | Confirmado | rodada 1, relatório 03, caso 3 |
| C4 | YL ATX-0200, CM6800 | Todos os trilhos por uma fração de segundo, depois desliga; VCC no pino 13 só momentaneamente | Resistor de 820 Ω numa referência TL431 tinha subido para quilo-ohms; o trilho de 3,3 V foi a 9,2 V e o supervisor desligou | Confirmado | Badcaps (2025), lido por inteiro, VERIFICADO: https://www.badcaps.net/forum/troubleshooting-hardware-devices-and-electronics-theory/troubleshooting-power-supplies-and-power-supply-design/3615924-computer-smps-has-voltages-from-a-moment-and-then-disapear |
| C5 | Zalman ZM600-HP, CM6800 | Não parte; 310 V no capacitor principal | MBR3045 em curto no trilho de 12 V | Confirmado | Badcaps (2012), lido por inteiro, VERIFICADO: https://www.badcaps.net/forum/troubleshooting-hardware-devices-and-electronics-theory/troubleshooting-power-supplies-and-power-supply-design/20982-zalman-zm600-hp-don´t-start |
| C6 | Fonte ATX, CM6800UX | Não parte; VCC estável em 14,6 V; VREF oscilando entre 7,5 e 3,5 V; sem pulsos no PFC | CI controlador (uma primeira troca não funcionou, uma segunda sim) | Confirmado | vlab.su, 26 postagens numa página, VERIFICADO: https://vlab.su/viewtopic.php?f=46&t=121795 |
| C7 | Mean Well PSP-500, cinco unidades, FAN4803 | Morta | CI controlador nas cinco, segundo um técnico | Relatadas como consertadas | cqham.ru (rodada 1 e relido) |
| C8 | Liteon PA-4291, ML4800 | Sem saídas | Eletrolítico C206 medindo 26 µF e um resistor de sensoriamento do PFC em curto | Funcionou sem carga depois da troca; depois danificada de novo por um valor errado de resistor de sensoriamento | EEVblog (uma postagem), VERIFICADO: https://www.eevblog.com/forum/repair/liteon-pa-4291-smps-repair-gone-wrong-after-a-complete-reverse-engineering/ |
| C9 | AOpen FSP375-60GCU, CM6800G | Morta depois de uma falha grave | Dois 1N4002, resistor de sensoriamento R18, R80, o MOSFET | Confirmado | pigoo.com, página 2 de 2, VERIFICADO-X: https://bbs.pigoo.com/thread-13186-2-1.html |
| C10 | Mean Well SP-320-48, ML4800 | Morta | Pino VCC do CI com cerca de 18 Ω para a terra | Medido, resultado não visto | rodada 1, relatório 03, caso 10 |
| C11 | FSP300-601U, FAN4803 | Só o standby | VCC do CI para a terra 168 Ω | Medido, resultado não relatado | rodada 1, relatório 02, seção 8 |
| C12 | FSP Epsilon 1010, CM6800G (artigo) | Lista geral do autor: parte de forma intermitente ou só depois de cerca de 5 minutos ligada | Eletrolíticos do standby ressecados C43, C44, C45, C49; neste projeto o controlador é alimentado pelo trilho de standby de +15 V através de um optoacoplador e de R82 | Regra do autor, não um conserto documentado específico | habr.com, VERIFICADO-X: https://habr.com/post/149259 |

Casos da família sem solução lidos: PPQ-1003D Suécia (S2), PPQ-1003D Romênia (seção 2), PSP-500-48 (cqham.ru), quatro Mean Well HRP-600-36 com FAN4800A mostrando 4,8 V no VDD e sem partida do PFC (All About Circuits), Thermaltake TR2 750W com CM6800 (Badcaps, página 1 de 2 lida), uma segunda unidade no tópico do vlab que só parte depois de 1 a 5 minutos, quando o barramento por acaso passa de 380 V, uma fonte com CM6800 com pulsos no PFC mas sem saída de PWM (página do overclockers.ru: https://forums.overclockers.ru/viewtopic.php?f=26&t=66131&start=2760).

S2 = Svenska ElektronikForumet, "Nätdel Mean Well PPQ-1003D", 26 postagens em 2 páginas, página 2 lida por inteiro nesta rodada (VERIFICADO): https://elektronikforumet.com/forum/viewtopic.php?t=64015&start=15. Acréscimos à rodada 1: os CIs são FAN4803CP2 e HA17358A, optoacopladores PC123; todos os eletrolíticos de 3,3 V e 5 V trocados sem efeito; todas as saídas sobem até cerca de dois terços e caem a zero num ciclo sem fim; LED e tique são síncronos, a cerca de 70 por minuto; o ritmo ficou claramente mais lento depois da troca dos eletrolíticos; igual com ou sem carga; o tópico termina sem conserto.

### 7.2 Outros controladores com o mesmo esquema de partida resistor mais reservatório

| # | Unidade, CI | Sintoma | Culpado | Situação | Fonte |
|---|---|---|---|---|---|
| G1 | Placa de acionamento de ventilador, CR6224T | Parte só às vezes, sobretudo quando os capacitores estão totalmente descarregados; 3-5 V restantes no capacitor do VDD | Resistor de partida aberto; o capacitor do VDD (10 e depois 47 µF) e o CI tinham sido trocados antes, sem efeito | Confirmado, colocado 1,8 MΩ | mikrocontroller.net, 15 postagens, VERIFICADO-X: https://www.mikrocontroller.net/topic/413133 |
| G2 | Fonte de NAS | Não parte até que se toque no capacitor principal com a ponta do multímetro | C107 de 47 µF media 27 µF com ESR fora da escala, trocado; soldas refeitas; resistor de partida de 1,2 MΩ trocado por 1 MΩ sem efeito | Funciona; causa única não isolada | mikrocontroller.net, VERIFICADO-X: https://www.mikrocontroller.net/topic/481512 |
| G3 | Modem DSL (história dentro de um tópico sobre driver de servo) | Não parte depois de esfriar; parte depois de aquecida com secador de cabelo | Eletrolítico da alimentação do controlador | Relatado como curado pela troca | mikrocontroller.net, lido por inteiro, VERIFICADO: https://www.mikrocontroller.net/topic/485317 |
| G4 | Monitor, UC3842 | Não parte com rede de 118 V; pino 7 em cerca de 15,25 V, abaixo do limiar de 16 V; parte quando se toca no pino 7 | NTC e um resistor de partida trocados | Consertado; qual peça importou não está definido | All About Circuits, VERIFICADO-X: https://forum.allaboutcircuits.com/threads/solved-smps-uc3842-ulvo-issue.203135/latest |
| G5 | Fonte de PC gamer | Morta; às vezes funcionava alguns segundos depois de ficar um tempo desligada da tomada | Dois capacitores de partida estufados | Consertado, sem valores informados | História no iFixit, VERIFICADO-X: https://ru.ifixit.com/Story/26451/The_Case_of_the_Shy_Power_Supply:_A_Resurrection_Story |
| G6 | Antec SL300 | Não parte | Capacitor de 47 µF 25 V do trilho auxiliar medindo 112 pF | Consertado provisoriamente | Estudo de caso da Tom's Hardware, página 11, VERIFICADO-X: https://www.tomshardware.com/reviews/psu-repair,4147-11.html |
| G7 | Astec LPT42, AS3842 | Tentativas de reinício contínuas | Resistor de source de 0,47 Ω aberto | Confirmado | EEVblog, página 2 de 2, VERIFICADO-X: https://www.eevblog.com/forum/repair/smps-keeps-cycling/25/ |
| G8 | Fonte de monitor, NCP1203 | VCC só 4 V | Transistor e zeners do ramo de proteção do VCC; um capacitor de VCC novo sozinho não bastou | Confirmado | rodada 1, relatório 03, caso 12 |

Capacitor trocado sem cura, ou sem prova: fonte de máquina de costura, UC3842B (3 páginas; página 2 pesquisada localmente e página 3 lida por extração nesta rodada; o capacitor do VCC foi trocado por um aproveitado de sucata e a unidade funcionou, como também funcionava antes; https://www.eevblog.com/forum/repair/why-smps-takes-20-minutes-to-power-up/50/); fonte de geladeira Peltier fazendo tique a cada 0,7 s, todos os eletrolíticos trocados, o defeito continuou (https://www.mikrocontroller.net/topic/300894); placa Astec com AS2333, um capacitor lendo 10 µF trocado, o defeito voltou (https://www.elektroda.pl/rtvforum/topic398011.html); placa com KA3842 com resistor de partida de 180 kΩ aberto e capacitor auxiliar com ESR alta, ambos trocados, e ainda sem partida (https://eevblog.com/forum/repair/smps-troubleshooting-about-to-give-up). Todos VERIFICADO-X.

### 7.3 Contagem de casos com culpado confirmado, por peça

Contados sobre C1-C9 e G1-G8 (17 casos com resultado declarado). Um caso com duas peças conta nas duas linhas.

| Peça | Família de controlador combinado | Outros controladores | Casos |
|---|---|---|---|
| Eletrolítico do VCC / de partida do controlador | 0 | 3 (G2 compartilhado, G3, G5) | G2, G3, G5 |
| Outro eletrolítico pequeno (trilho auxiliar do secundário, posição não identificada) | 2 | 1 | C3, C8, G6 |
| Resistor de partida aberto ou alto (NTC em série contado aqui) | 0 | 2 | G1, G4 |
| Resistores de divisor de alto valor com cola condutiva | 1 | 0 | C1 |
| Zener ou transistor na alimentação do VCC ou na sua proteção | 1 | 1 | C2, G8 |
| CI controlador | 2 relatos (6 unidades) | 0 | C6, C7 |
| Diodo retificador do secundário | 1 | 0 | C5 |
| Resistor de regulador / referência do secundário | 1 | 0 | C4 |
| Resistor de sensoriamento de corrente ou de source | 2 | 1 | C8, C9, G7 |
| MOSFET de potência e peças afetadas junto | 1 | 0 | C9 |
| Diodo do bootstrap ou resistor em série | 0 | 0 | só suspeito (cqham.ru) |
| Soldas | 0 | 0 confirmados | refazer soldas foi uma de duas ações em G2 |

Leitura da tabela: na família de controladores combinados as causas confirmadas estão bem espalhadas e nenhuma é o eletrolítico do VCC; na população mais ampla, o eletrolítico do VCC e o resistor de partida são as peças confirmadas clássicas, e quatro relatos mostram troca de capacitor que não curou o defeito. O VCC do controlador foi medido estável em dois casos da família sem solução ou ligados ao CI (14,6 V na PPQ romena e em C6).

## 8. Não encontrado

- Nenhum esquema da PPQ-1003D; a única descrição do circuito é a postagem de fórum da seção 2.
- Nenhum relato, em nenhuma língua, de uma fonte com FAN4803/ML4803 cuja partida intermitente tenha sido atribuída ao eletrolítico do VCC, ao diodo do bootstrap ou ao resistor em série.
- Nenhuma nota do fabricante sobre carga mínima para o bootstrap do FAN4803, e nenhuma nota de aplicação sobre modos de falha de reguladores de partida com transistor e zener.
- Nada confirmado em fóruns chineses, portugueses ou espanhóis para esta família; uma legenda de vídeo chinês (NÃO VERIFICADO) menciona uma fonte com CM6800TX com controlador e transistores de acionamento com defeito e optoacoplador de realimentação aberto: https://m.douyin.com/share/video/7301965169595354402
- As notas de aplicação da Micro Linear para o ML4824 não estavam acessíveis; o manual da Micro Linear de 1995 é anterior a ele e só o índice foi devolvido.

## 9. Método e limites

- 43 buscas distintas (inglês, russo, chinês, alemão, polonês, português, espanhol) em duas ferramentas de busca; páginas lidas por meio de duas ferramentas de captura. Temas buscados: partida intermitente de fontes com CM6800/ML4800/ML4824/FAN4800/FAN4803 em cada língua; dimensionamento do capacitor do VCC e exemplos resolvidos; enrolamento de bootstrap e carga mínima; hiccup sob carga capacitiva; circuitos de partida ativa; segurança na medição do lado primário.
- Não foi possível capturar: tópicos do rom.by sobre CM6800 (erros de servidor), página 25 do forum.ixbt.com (um trecho menciona uma unidade que parte depois de 10-15 tentativas, NÃO VERIFICADO), tópico da FSP no hardforum.com, TI SLUP392 e SLUP398 (exigem login), datasheet do FAN4800 da onsemi (removido), mouser.com por download direto (bloqueado pelo proxy da sessão; lido por meio de uma ferramenta de raspagem).
- Tópicos lidos só em parte das páginas: Badcaps Tagan TG480 (página 1 de 5; os controladores lá são TL3842 e L6561, não da família), Badcaps Thermaltake TR2 750W (página 1 de 2), tópico de sondagem do EEVblog (página 1 de 3), pigoo.com (página 2 de 2), overclockers.ru (uma página de um tópico muito longo).
- Leituras baseadas em extração (VERIFICADO-X) podem perder postagens; trate as contagens como limites inferiores.
