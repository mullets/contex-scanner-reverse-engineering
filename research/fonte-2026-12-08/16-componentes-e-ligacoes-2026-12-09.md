# 16 — PPQ-1003D: análise por componente e plano de fechamento das ligações
Data: 9/dez/2026. Base: 5fcd1bf3dd8e39491a8a66a28d901b5797896f29.

**Escopo:** inspeção das 15 fotos IMG_5857–5871, detalhes IMG_5914/5915, recorte do verso disponível, esquema reconstruído e circuitos de referência. Nenhuma continuidade nova foi medida. As ligações propostas neste documento NÃO são uma netlist confirmada da PPQ.

## 1. O que esta rodada acrescenta

O esquema HTML do projeto declara que as conexões ainda não foram rastreadas. Não basta ampliar aquele desenho e chamá-lo de circuito real. O caminho útil é identificar quais componentes pertencem ao mesmo nó e depois escolher o teste. A [matriz de ligações](ligacoes-a-confirmar.csv) contém os pares específicos; todos começam sem resultado.

Três prioridades surgem:
1. Fechar a alimentação do controlador: R17/2SC4242/ZD8, grupo D6/D7/C20/C21 e o capacitor realmente ligado ao VCC.
2. Descobrir a alimentação do CI secundário e onde C40 e C43 estão ligados. Eles não podem ser classificados pela capacitância ou pelo nome da posição.
3. Fechar o ramo de SVR2/Q4 e o caminho de realimentação, antes de trocar optos ou presumir defeito no mag-amp.

## 2. Âncoras primárias de circuito

### FAN4803: mapa funcional, sem usar U3/U5 como identidade
Fonte F1: datasheet Fairchild, p.2, 8–10. Pinos: 1 PFC OUT; 2 GND primário; 3 ISENSE; 4 VEAO; 5 VDC; 6 ILIMIT; 7 VCC; 8 PWM OUT. Não existe pino VREF externo.

Na Fig.12, o auxiliar do indutor boost alimenta uma rede de dois diodos e dois capacitores pequenos, seguida de reservatório. A mesma figura possui capacitor de compensação em VEAO. Seus designadores não são os designadores da PPQ. O CI usa UVLO e uma proteção interna por VCC alto que reduz o PFC; essa proteção não é a mesma trava de sobretensão das saídas.

### Dois circuitos de comparação, com papéis diferentes
F2, FEB107-001: placa Fairchild de 12 V/240 W. Serve para examinar a alimentação e os sinais do mesmo controlador, não para copiar potência, capacitâncias, número de chaves ou retificadores para a PPQ.
F3, manual técnico Mean Well: §1.10, Fig.1.13 e texto, páginas PDF 18–19. Mostra realimentação e OVP por caminhos ópticos separados. É um exemplo genérico, não o esquema da PPQ. A descrição de derrubar a referência de outro CI não determina qual pino do FAN4803 o SCR desta placa aciona.

### Limites do controle secundário
F4, TI LM358: dois amplificadores, com alimentação e faixas de entrada/saída próprias; não é rail-to-rail. Entradas aproximadamente iguais só são esperadas quando há operação linear com realimentação negativa.
F5/F6, TI TL431 e SLVA482A: a estabilidade depende da corrente, tensão e carga capacitiva; acrescentar capacitância ou reduzir ESR indiscriminadamente pode prejudicar o circuito. Isso só se aplica ao SHR1 se a identificação como TL431 for confirmada.

## 3. R17 → 2SC4242 → polarização por ZD8 → VCC: como esse grupo pode falhar

**Fatos do projeto:** R17 mediu 14,75 kohm; houve teste de junções do 2SC4242 e reparo de perna do ZD8. O registro de remontagem não elimina todas as dúvidas sobre qual transistor voltou. Não há medição que demonstre o caminho completo até o pino 7.

**Primeiro fechamento:** confirmar o negativo do reservatório candidato no mesmo nó do pino 2 do FAN4803 e seu positivo no pino 7, diretamente ou através de elemento identificável. C19 é candidato por relato, não âncora de netlist. Seguir o emissor do transistor e o caminho de polarização da base; confirmar se ZD8 pertence a ele.

**Defeitos possíveis deste grupo:**
- Ilha ou emenda interrompida: o componente pode medir bom fora do circuito e estar eletricamente desconectado depois de montado.
- R17/terminais com intermitência térmica: uma resistência correta a frio não encerra a hipótese, mas também não a torna provável sem evidência.
- Junções do transistor boas no multímetro não certificam ganho sob a carga real, fuga em tensão elevada ou integridade da solda.
- Zener conduzindo no teste de diodo não confirma sua tensão de avalanche nem seu comportamento sob polarização inversa.
- Capacitor de reserva inadequado ou desconectado: corrente de gate e consumo do CI podem descarregar o nó antes de o auxiliar assumir.
- Um curto/fuga em outro consumidor do mesmo VCC pode imitar “capacitor fraco”. Confirmar cargas desse nó antes de condenar o FAN4803.

**Teste que distingue, reservado a técnico com instrumentação apropriada:** VCC não atinge habilitação versus atinge e cai versus permanece sustentado com saídas ausentes. São três diagnósticos diferentes. Não orientar medição energizada no primário com garra comum, ESP32 ou divisor improvisado.

## 4. D6/D7 + C20/C21: prioridade maior que outra rodada de troca de capacitores grandes

A Fig.12 de F1 contém uma rede auxiliar que pode explicar a presença de dois capacitores pequenos e diodos próximos do indutor. Na PPQ, a associação D6/D7/C20/C21 continua por confirmar.

**Hipótese de falha:** a etapa ativa fornece energia inicial, mas o auxiliar não passa a sustentar o controle. Isso combina com partida intermitente e tentativas, sem exigir que o FAN4803 esteja queimado.

**O que rastrear:** terminal do enrolamento auxiliar → capacitor/diodo → nó retificado → reservatório/VCC. Registrar a orientação de cada diodo e se cada capacitor é de acoplamento ou de reserva. Não presumir que todos os negativos dos eletrolíticos desse grupo vão ao mesmo terra.

**O que conferir:** continuidade das ilhas depois de ressoldar; valor efetivamente instalado dos dois capacitores; polaridade conforme o circuito real; terminais do indutor; fugas/aberturas nos diodos. A identificação como 1N4148 não pode ser deduzida só do tamanho do corpo.

Um diodo pode passar no teste de junção e falhar sob outra solicitação; contudo, sem anomalia ou rastreamento, não há motivo para substituí-lo por tentativa. Não instalar “um diodo mais forte” sem verificar velocidade, tensão e função.

## 5. C9, C14, C32, C40: primeiro classificar os nós

A lista tem correções posteriores e mistura identificação por foto com componentes soltos. O C40 passou de 1 para 4,7 uF na documentação. Não se pode inferir seu papel por analogia com o “C40” de outra fonte.

Para cada um: registrar foto da posição, valor instalado, negativo ligado a GND primário ou COM secundário, e destino do positivo. Se for ligado a VEAO, pode integrar compensação; se a VCC, reserva/filtro; se à alimentação do CI secundário, controle de saída. Essas são hipóteses mutuamente distinguíveis por rastreamento.

**C9:** a solda rachada documentada é a evidência física mais concreta. Medir a continuidade da perna até o próximo componente do mesmo nó, não apenas entre perna e sua própria ilha. Um anel de solda visualmente bom não prova que a ilha ainda toca a trilha.

**C40:** mudar 1 para 4,7 uF altera uma constante RC por fator 4,7 se a resistência e a topologia forem as mesmas. Isso pode afetar atraso ou compensação, mas ainda não sabemos qual. O teste decisivo é identificar a rede, não atribuir o chiado ao valor.

**C32:** pode ser útil compará-lo à mesma posição da outra placa, com revisão conferida. Não copiar valor de uma peça solta identificada apenas na conversa.

## 6. C43 e a alimentação do CI secundário: investigação específica

Há registro de fonte desarmando quando C43 estava ausente, mas R17 e ZD8 também foram esquecidos na primeira montagem. Não houve ensaio controlado de C43 sozinho: a observação não isola sua função.

**Ligação de maior valor agora:** procurar se C43+ alcança a alimentação do CI secundário e C43− alcança COM. Se isso ocorrer, o capacitor pode sustentar a eletrônica que governa a regulação, em vez de ser apenas filtro de uma saída. Se estiver ligado a outro trilho, reclassificar.

Hipótese: alimentação do controle secundário sobe tarde ou com interrupções, tornando a referência/erro indisponível e perturbando a partida. Outra hipótese: C43 pertence ao regulador de 24 V. O esquema HTML não resolve essa diferença.

Trocar 25 por 50 V mantendo 22 uF restaura margem de tensão, mas não demonstra conserto. Conferir o valor de tensão do nó e a especificação original. Não aumentar capacitância para “segurar a partida” sem saber se ali existe temporização/compensação.

## 7. SVR2 → Q4 → reator saturável/retificador de 3,3 V

**Fotos:** Q4 e SVR2 estão no secundário, próximos de D21/D22 e R76–R78. Isso localiza candidatos, mas não confirma Q4 como PNP nem sua pinagem.

Prioridade de rastreamento:
- extremidades/cursor de SVR2 até o divisor que lê o 3,3 V;
- cada terminal de Q4 até resistores, diodos e enrolamento de controle;
- relação com o CI secundário e a referência;
- ponto de amostragem: antes ou depois dos filtros/retificadores de saída.

**Possibilidades concretas:** cursor com contato intermitente; solda de Q4; resistência aberta no comando de base; diodo de reset com fuga/abertura; trilha danificada; capacitor de compensação alterado. Um reator saturável pode ter continuidade DC normal e comportamento magnético errado; não o condenar por resistência, nem por ruído.

**Separação útil:** 5 V estável na fonte e 3,3 V variando na própria fonte favorecem investigar esse ramo. 3,3 V estável na fonte e ruim na IMDB favorecem chicote/conector/retorno. Se os dois trilhos variam, investigar também o controle comum. Correlacionar as medidas: multímetros em momentos diferentes não provam simultaneidade.

Não girar SVR2 para mascarar uma queda variável; registrar a posição antes de qualquer ajuste autorizado.

## 8. SHR1, CI secundário, optos: fechar a realimentação

Confirmar marcação do CI e orientação do pino 1. Somente se LM358 for confirmado, usar pinos 4/8 como alimentação; saídas 1/7 e pares de entrada 2–3/5–6. A serigrafia U3/U5 diverge entre documentos: usar identidade funcional até resolver.

**Hipóteses para SHR1:**
- referência comum que alimenta uma entrada do amplificador;
- regulador que atua no ramo do Q4;
- controle direto da corrente no LED do opto.
Seguir seus três terminais e identificar a peça para distinguir. TO-92 e serigrafia SHR não são identificação de código.

**Teste de diagnóstico, apenas no secundário já validado:** observar alimentação do CI, referência e saída dos amplificadores durante o sintoma. Se a referência cai junto da alimentação do CI, suspeitar da alimentação desse bloco. Referência estável com realimentação fora de controle aponta para divisor, estágio de erro, opto ou percurso correspondente. Saída saturada do amplificador pode ser uma resposta correta a outro defeito, não prova de CI ruim.

Não afirmar que queda de CTR do opto sempre melhora ou piora o amortecimento: o efeito depende da malha. Um teste DC do opto não avalia toda a resposta dinâmica. Confirmar código/rank e resistores de corrente antes de comparar ou substituir.

Os capacitores de filme em torno do amplificador são candidatos a compensação: verificar soldas e valores contra marcação, sem substituí-los por outro valor para eliminar o chiado.

## 9. SCR1 e opto de OVP: descobrir o nó que ele realmente prende

A cadeia genérica Mean Well justifica procurar um caminho separado de proteção. Não confirma que o SCR curto-circuite o VCC do FAN4803 desta PPQ.

Rastrear anodo/catodo/gate após identificação correta do BT169D e do encapsulamento: destino ao VCC, VDC, VEAO ou outro nó? Cada possibilidade muda a assinatura de falha. O FAN4803 não tem VREF externo; não transportar literalmente a frase do manual genérico para sua pinagem.

Investigar corrente de gate indevida por componentes ao redor, contaminação ou ligação errada só se o comportamento sustentar disparo da trava. Não desativar SCR, opto ou zener para ver se a fonte “volta”; isso retiraria a proteção. A foto antiga com posição aparentemente vazia não comprova que a montagem final esteja sem SCR.

## 10. Retificadores, filtros e capacitor que ficou sem identificar

Registrar em que trilho cada positivo de C44/C49/C51/C54 e do capacitor deitado termina. Não presumir que os três grandes estejam todos no 3,3 V ou todos no 5 V: o próprio esquema reconstruído tem atribuições ainda não verificadas.

Para retificadores do dissipador: ler código e pinagem de diodo simples/duplo antes de interpretar o teste de diodo. Uma leitura em circuito pode passar por enrolamento ou outro diodo. Curto é informação; queda aparentemente normal não demonstra fuga reversa em operação.

Para o capacitor deitado: identificar valor e função antes de remover. Pertencer ao mesmo recap é motivo para verificar, não laudo de defeito.

Se a capacitância de um filtro mudou de 1200 para 2200 uF, a frequência característica de um LC ideal cai por fator sqrt(1200/2200) ≈ 0,74, mantendo o indutor. É cálculo ilustrativo: não demonstra instabilidade da malha real. O zero de ESR também depende de C e da ESR; “mais capacitância” não equivale a “menos problema”.

## 11. Ordem de trabalho por ganho de informação

1. **Montagem/conexão:** fechar C9 e ilhas reparadas, emenda de ZD8, presença de R17/SCR, valores corrigidos. Não trocar nada antes de atualizar saiu/voltou.
2. **Fechar VCC:** determinar reservatório real, cadeia auxiliar e consumidor do nó. Encaminhar o diagnóstico energizado desse grupo ao técnico.
3. **Fechar C43/C40:** distinguir reserva de controle, compensação e filtro de saída.
4. **Ramo de 3,3 V:** SVR2/Q4/referência, se as medidas localizarem a instabilidade nesse canal.
5. **Optos/SCR/semicondutores de potência:** testar com hipótese de nó definida; ficam depois de ligações e montagem.

A [matriz](ligacoes-a-confirmar.csv) permite registrar esta rodada sem inventar resultados. Resistência numérica e comportamento nos dois sentidos são mais úteis que “bipou”. Não chamar uma ligação de aberta só porque o multímetro não bipou: pode existir resistor, diodo ou enrolamento entre os pontos.

**Limite real:** falta uma foto ortogonal completa do verso, correspondente à mesma montagem e orientação das fotos de cima. O recorte disponível mostra trilhas e retrabalho, mas não permite numerar com confiança todos os terminais. Não foi gerado esquema com conexões fictícias. Os trabalhos a frio no primário exigem confirmação de condição segura por pessoa habilitada; as linhas da matriz desse domínio são para esse técnico, não para medição energizada improvisada.

## Fontes primárias e material do projeto

- F1: [Fairchild FAN4803, Fig.12 e descrição do controlador](https://media.digikey.com/pdf/Data%20Sheets/Fairchild%20PDFs/FAN4803.pdf). Figura inspecionada visualmente; circuitos/valores de referência não transferidos para a PPQ.
- F2: [Fairchild FEB107-001, esquema e BOM, páginas PDF 5 e 8–10](https://www.hestore.hu/prod_getfile.php?id=5118).
- F3: [Mean Well Switching Power Supply Technical Manual](https://www.adminstrumentengineering.com.au/sites/default/files/mean-well-user-technical-manual.pdf), §1.10/Fig.1.13, PDF 18–19. Documento primário em espelho.
- F4: [TI LM358, conferir a variante antiga realmente identificada](https://www.ti.com/lit/ds/symlink/lm358.pdf).
- F5: [TI TL431/TL432](https://www.ti.com/lit/ds/symlink/tl431.pdf).
- F6: [TI SLVA482A, estabilidade e carga capacitiva](https://www.ti.com/lit/an/slva482a/slva482a.pdf).
- Projeto: [lista de componentes](../../docs/pt-BR/fonte-ppq-lista-componentes.md), [esquema reconstruído, ainda não traçado](../../hardware/maps/fonte/esquema-fonte-ppq1003d.html), [análise crítica](../../docs/pt-BR/fonte-analise-critica-2026-12-09.md), fotos em hardware/photos/2026-12-08_psu-rafael-desmontada/ e recorte hardware/photos/psu-crops/solder-side_reworked-joints-burnt-flux_spark-gap.jpg.

Não foram confirmadas nesta rodada as fotografias antigas externas ou o esquema perdido do fórum romeno; seus relatos não foram promovidos a ligação comprovada.
