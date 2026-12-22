# HP 815mfp • SCANtest 02746 e 02885, Scanner Maintenance 02747 e firmware 6G 1335

**[Folhas de impressão e manual técnico · Print sheets and technical manual](../../HP-815mfp/)** · [Português](../../HP-815mfp/pt-BR/) · [English](../../HP-815mfp/en/) · R03 / R01 / R24 / M03

22 de dezembro de 2026 • Estudo de bancada • A validação física no equipamento continua pendente.

**[R24 de 42″ e R25 de 40″](largura815)** · A R24 foi escolhida para a prova física. O 815mfp aceita originais de 43″. A comparação preservou os ajustes do 27 e do 9, repetiu o teste 11 e executou a manutenção com duas sequências. Consulte os [48 registros](largura815/resultados.csv) e os [limites da simulação](largura815/README.md).

A [revisão M02 do teste 9](foco815) corrige o resultado anterior. O cálculo contínuo das barras da R01 expôs duas falhas em AB. O refinamento pelo contraste de A e a releitura do 27 levaram os oito pares a 0,990741. O teste 9 passou em 520 variações de posição e escala e as duas vias concluíram em memória virtual. [Registros por cenário](foco815/resultados.csv).

O [kit 815-M01](kit815) reúne as três provas numeradas, os testes 27, 9, 10 e 11 e o Scanner Maintenance com e sem o 11 prévio. Em oito estados por percurso, a emulação preservou os ajustes e completou as duas gravações de cor em RAM virtual. Em dois pares, a transição AB ficou no limite. O teste 10 é visual. Consulte a [guia de pressão e a ordem dos alvos](kit815/BANCADA.md) e os [resultados por cenário](kit815/resultados.csv).

O [estudo de gama do 1335 e SM 02747](gamma815) atualiza o ensaio anterior. O programa pede gama 1,0, marcador a 200 ppi e carta a 424 ppi. Com os coeficientes das portas do firmware, a R24 com perfil sRGB incorporado atingiu ALE 2,061 e 9,016 em emulação. A curva real da unidade e a impressão continuam sem medição.

A [simulação com estado preservado](integrada) liga o teste 27, o alinhamento da R24 e as duas verificações de cor. O firmware 1335 declara capacidade 3. O RGB direto parou no ALE NTSC de 20,174. A resposta linearizada passou nos dois modos em emulação. A validação da impressão no aparelho continua pendente.

O [roteiro de bancada](sequencia815) resume a ordem do teste 27, a troca de padrões e a manutenção após o reinício. A nova rodada inclui os três alvos, controles de inclinação e o efeito da redução indevida para 40 polegadas.

A [revisão R24 e os ensaios de cor do Scanner Maintenance](sm02747) documentam a falha da R20, a regressão da R23, a nova moldura e o reteste da R03. A R24 é uma prova de alinhamento e leitura. A calibração de cor permanece sem validação física.

A [bateria conjunta da 02885](bateria02885) reúne os ensaios de foco, ajuste óptico e emenda e a identificação da R20 no Scanner Maintenance. Com o ajuste fino simulado, o teste 11 atingiu o critério de bancada em 20 de 20 combinações. A calibração de cor e o equipamento real seguem sem validação.

A [comparação das builds 02746 e 02885](par27) corrige a conclusão anterior sobre o índice zero. O atalho da imagem HP abre a 02885. Em bancada, a R03 com foco R01 atingiu o resultado positivo para A e B na etapa 54 após ajuste óptico simulado. A verificação física segue pendente.

A [análise de buffers e comandos](fw27) documenta 28 execuções e 928 comandos simulados. A [comparação dos dumps 1523 e 1527](dumps27) documenta 69 execuções e o efeito das 30 amostras no SWU de B. A [análise dos originais do CD 1](hp27) documenta 32 execuções com o firmware 1335 e trechos dos drivers originais. A [inicialização pelo SCANtst6.exe](exe27) documenta o despacho do teste 27 e a verificação nativa da câmera A. A [análise dos estados de A e B](estados27) documenta o cálculo de FF/02 pelo firmware 1335 e o pedido de ajuste da etapa 17. A [análise do índice zero](zero27) documenta o buffer de marcadores e a seleção depois da etapa 17. A [análise da etapa 17](fase17) acompanha a decisão da DLL, os limites e os retestes da R03. O [ensaio com firmware e transporte SBP-2](transporte27) identifica a opção 83/04 e distingue a base de A do início ativo. No teste 27 da 02746, a análise local sai ao verificar a origem zero de A, inclusive com a referência HP. O assistente continua. Consulte a [inicialização e os controles do teste 27](inicializacao27). Os [ensaios das etapas 13 e 14](etapas13-14) reproduzem o falso positivo de fios e o diagnóstico de SWU inválido em 17. O [rastreamento de SWU e VPU](swu-vpu) distingue o percurso original do ensaio que substitui a origem em memória. A R20 tem um marcador decodificável em condições simuladas. A leitura de um nome IT8 ou o encerramento do teste 11 não demonstram uma calibração válida. Não usar estes PDFs para gravar parâmetros de cor, mover câmeras ou autorizar produção em série.

| Prova experimental | Formato em mm | O que foi medido |
|---|---|---|
| [Foco R01](provas/CAMP_HP815_Foco_R01.pdf) | 1066,8 × 240 | 126 de 135 perfis deram retorno 1 na rotina de contraste |
| [Ajuste R03](provas/CAMP_HP815_Ajuste_Optico_R03.pdf) | 1100 × 120 | 45 de 45 no cálculo de contraste. Os 324 ensaios anteriores da 02746 falharam. [A 02885 reconheceu as marcas e chegou à etapa 54](par27) |
| [Calibração R20](provas/CAMP_HP815_4200_Contex_R20.pdf) | 1066,8 × 600 | 45 leituras completas do marcador em 63 simulações, incluindo controles negativos |

Usar escala física de 100% em ambos os eixos, sem expansão automática. Na R20 a entrada é pela seta. R03 é molde de comparação para peça rígida Q1261-60038. Não alimentar solto. As três provas estão em versões diferentes e têm finalidades distintas.

## Comunicação e câmera B

O inventário do INI do 815 inclui 11 módulos. [Importações e hashes](bancada/modulos.csv) e [694 referências estáticas](bancada/chamadas.csv) cobrem também o executável, a biblioteca de transporte e SM.exe. São referências a endereços de importação, incluindo cargas de ponteiro. Não equivalem a execuções. ScnDmpTs.dll contém o nome SCANdump.exe. Módulos de ruído, painel, reinício, movimento e comunicação não tiveram suas funções de hardware validadas.

1. Em CamAdjWz.dll, 1001FC50 lê a imagem via scanRead em 1001FC6E. Se a largura ainda não está preenchida, 10028350 pede 8 bytes com parâmetros FF e 02. O código lê quatro inteiros de 16 bits em ordem de byte mais significativo primeiro. Para o modo RGB usado, a soma é dividida por três. 100209FC separa os canais.
2. O scanRead de ctx_scan_2000.dll em 1000C040 repassa seis parâmetros pela tabela virtual +58. No caminho NT descrito em ctxhp.inf a identificação SBP2 do HP_815MFP seleciona Ctx.SBP2, STI, CtxScsi.dll e scsiscan.sys. CtxScsi em 100031E2 usa 190012h com DeviceIoControl. O despachante de scsiscan em 115CC chega a 116D1. Para comandos de dez bytes, 11707 chama 1083C. As imagens da recuperação não provam quais versões estavam carregadas na máquina em dezembro.
3. Em [nove comprimentos](transporte/limites.txt) a rotina 1083C com CDB 28h preservou os tamanhos em bytes, inclusive 64080 → 00 FA 50. Ensaio isolado de codificação, sem simular a pilha inteira, ORBs SBP-2, pacotes IEEE 1394 ou DMA. A opção de log da biblioteca está descrita no ctx_scan_2000.ini da instalação.
4. [Dois dumps](../../dumps/scandump-2026-12-15) informam 32040 bytes por câmera em RGB. Os perfis têm 10680 posições por câmera. Nas quatro leituras RGB o suporte não nulo de A vai de 676 a 9713 e o de B de 966 a 10033, índices locais inclusivos. O firmware nos dois descritores candidatos prevê B até 10003. A diferença ocupa 30 posições já existentes, ou 90 bytes RGB. Não há aumento do tamanho do arquivo ou do campo CameraBPix.
5. [Análise da cauda](transporte/cauda.csv) usa arquivo 0 para 1523 e 1 para 1527. Os trinta trios ajustados são distintos em cada captura. Nenhum se repete na posição correspondente da outra captura. Nos não ajustados uma posição coincide. Não há cópia exata do bloco inteiro em outra posição RGB alinhada. O cinza ajustado também termina em 10033. O cinza bruto é esparso e não confirma o limite. Isso enfraquece a hipótese de preenchimento fixo, sem provar origem óptica.
6. O firmware 1335 anuncia máscaras em 4A9914, 4A9CEB e 4AA093. A seleção do fim da última câmera em 4A99DB e 4AA156 recorre a 48A5C. O +30 de 495E4C usa 48A50, para a última câmera do tipo interno 7. O log associado chama essa região de Stitchwire Area. O descritor A9FFC dá 1030 + 30 = 1060, na borda interna de B. Isso não explica estender a extremidade oposta de 10003 a 10033. Os limites auxiliares em limites.py usam valores sintéticos. Há outros +30 em 4988E0 e 498A03 sem encadeamento demonstrado até a saída. A mensagem em 47DDAC sobre pixels ausentes recebe uma diferença variável. Não identificamos uma regra fixa de guarda no FireWire.

## Teste 27 sem alteração do código

[369 execuções](transporte/replay.csv) usam a seção de código original em memória sem permissão de escrita. A DLL em disco e a seção de código foram verificadas. Há simulação de APIs, objeto do scanner e respostas de scanRead. A leitura foi executada antes da análise no mesmo contexto. Os três vetores foram comparados integralmente ao RGB de entrada antes da decisão. Nenhuma divergência.

A bateria cruza duas projeções, 600/1200/2400 dpi, seis condições de B, três entradas e três divisões do buffer. Apenas 32040/32040 consta nos dumps. As outras duas repartições deslocam artificialmente 90 bytes entre câmeras para controle. Das 324 execuções da R03, 108 usam a divisão documentada. Os 45 controles usam quatro perfis RGB de SCANdump e a referência HP. Não são 369 aquisições independentes.

Em todos os casos +34 recebeu zero, +3C recebeu 676, a condição em 1001A5DC desviou para 1001A89E e os estados terminaram em 7/7. O retorno 1 do invólucro não certifica uma medição. Não corrigir o PDF acrescentando 30 pixels. A falha ocorre antes da avaliação completa. Ainda é preciso separar o estado de inicialização do assistente de uma limitação da própria rotina. [Histórico do índice](historico/IndiceZero.txt).

## Foco e osciloscópio

[180 perfis](bancada/opt.csv) com escalas 99,8%, 100% e 100,2%, três resoluções de impressão e cinco valores de desfoque. A coordenada y parte do topo. O teste 9 chama 11057DC0 e 11058C60. As nove falhas de cálculo ocorreram na R01 com sigma de 0,18 mm. Retorno 1 só indica que houve cálculo. O teste 10 reproduz a cópia em 1105A670 de um buffer com capacidade 65532, comparando as 21360 posições do perfil. Zero divergências. Esse trecho não aprova foco nem ajuste automaticamente.

## R20 e falsos positivos

- [Teste 11](bancada/st.csv) com 144 cenários. Nas quatro resoluções de 200 a 600 ppi a janela nominal mostrou três marcas por lado e resíduo zero. A janela de reserva foi testada separadamente com duas. Das 144 execuções, 84 chegaram a 1ACE, 36 a 1AA8, 12 a 606E e 12 falharam na linha inicial. Não somar 1ACE como aprovação.
- [Controles](bancada/controles.csv) mostram que sem verticais as contagens ficam zeradas. Sem diagonais, a medição inválida em 765D devolve a constante 0,0 em 111F8800. Ambos podem chegar a 1ACE. Exigir contagens, diagonais válidas, resíduo e nova aquisição após a correção.
- [Emenda](bancada/borda.csv) simula +1, +2 e +4 pixels na metade direita. Usar colunas vizinhas pediu repetição em 12/12. Repetir a primeira coluna de B levou a 1ACE em 12/12. Preencher de branco ou preto perdeu a medição em 24/24. Essa diferença é do modelo de entrada. Não há evidência de que o driver real repita a coluna.
- [Identificação](bancada/sm.log) em janela direita a 200 ppi, três alturas e três posições horizontais. Normal, desfoque, ruído, rotação de 0,4 grau e escala simulada leram versão 2, quatro indicadores, IT8DATA.it8 e os dois trios Lab em 45/45. Branco e contraste reduzido falharam em 18/18. O nome não comprova leitura do arquivo, perfil ICC nem correspondência ao lote original.
- [35 pares de níveis](bancada/faixa.log) na janela de 1600 linhas. O marcador foi decodificado em 14. Para limite escuro 40, houve leitura com limite claro 185 a 255 e falha em 155. Com escuro 60 ou mais, nenhuma leitura nos níveis testados. São transformações de imagem de oito bits, sem equivalência direta com densidade de tinta.
- [Firmware 1335](transporte/pontos.csv) em 43CFB8 e 43D078. Cada rotina teve 982 trios, 888 no ramo válido e 94 no inválido. Branco rejeita canal zero e preto rejeita 255. O ensaio termina na seleção do ramo antes do log e da gravação. Não confirma qual versão do marcador saiu de fábrica. O IT8 recuperado é Agfa C40209xx. As 288 cores reproduzidas e os Lab da prova não foram medidos na impressão.

## Próxima verificação no equipamento

Preservar a calibração existente. Obter versão e hashes da estação, log do SCANtest e cópia dos perfis de referência antes de qualquer ajuste. Usar a captura de diagnóstico documentada no INI apenas em sessão controlada, pois pode mudar o tempo de comunicação. Comparar a resposta inicial, os oito bytes de tamanhos e os 90 bytes de B com o arquivo CON da mesma aquisição. Se o bloco já estiver no retorno bruto, rastrear firmware e aquisição. Se surgir depois, comparar o processamento e a serialização. Conferir a inicialização do objeto em 10019B00 e os campos +34 e +3C no programa instalado. Não substituir a DLL, forçar sucesso, alterar firmware ou gravar ajustes para testar uma hipótese.

[Como reproduzir](REPRODUCAO.md) • [Estudos anteriores](historico) • [Provas experimentais](provas)
