# Captura de branco e preto em CalibrateBasic

**A rotina x86 de captura terminou com retorno 0 a 600 e 1.200 ppi nos dois cenários de referência.** Também terminou com 0 quando lhe fornecemos uma faixa branca no lugar da preta. Esse controle impede usar o retorno como prova da aceitação da folha. Os quatro perfis dessas três execuções estão disponíveis para testar o cálculo seguinte.

## Alcance

O emulador executa a função ScanBlackWhiteArea da ScanTrustWorker.dll x86 5.7.4 build 97539 da entrada 0x101137E0 até a instrução de retorno 0x10114DF9. A pilha e o endereço de retorno são conferidos. Ele executa o seletor nativo, SetUpScan (0x10116300), Read_BW_Area (0x1010BC90, com a leitura em 0x1010BCB0), CScan::Scan (0x100F7650) e Scan_Do (0x100F7C20). O código original avalia os sinais e acumula os valores. O programa não atribui um resultado à função de captura. Em três controles o código pede repetição pela segunda vez. O ensaio interrompe nesse ponto e registra retorno nulo.

O perfil é o FullCalib ToW42 com os campos das duas faixas fornecidos em memória. A inicialização dos objetos de entrada é parcial. O teste mantém a escolha automática de método, LightProfileMethod igual a −1, filtro com largura 1, referência escura máxima de 50, família 5, geração 9, cinco câmeras e largura de 50.400 unidades de 1/1.200 pol. As últimas quatro características correspondem aos dois diagnósticos históricos. O valor de C1[8] é 1 no cenário de referência. Isso habilita **RGB e depois cinza**. A R06 isolou o caminho RGB. O campo ColorScanner verdadeiro no diagnóstico não distingue o valor 1 do 2, que suprime a segunda passagem. Testamos as duas escolhas.

A leitura de cada uma das faixas utiliza uma linha central do PDF R04 em escala nominal, rasterizada pelo MuPDF e reamostrada em cinco segmentos iguais conforme o tamanho dos perfis históricos. A linha se repete em toda a altura. A faixa de branco vai de 219,6 a 270,4 mm e a de preto de 337,3 a 362,7 mm. Ambas ficam dentro dos retângulos uniformes da arte. Em cinza foi usada a média RGB arredondada. A primeira região de 24 ou 48 pixels por segmento reproduz uma **referência de sensor hipotética** de nível 2. A faixa impressa e a referência interna têm funções distintas. Não foram simulados resposta espectral, tinta, brilho, sujeira, sobreposição, desalinhamento ou transporte.

| Aquisição com as faixas da R04 | 600 ppi | 1.200 ppi |
|---|---:|---:|
| Pixels brutos por câmera | 5.368 | 10.736 |
| Linhas de branco por modo | 1.200 | 2.400 |
| Linhas de preto por modo | 600 | 1.200 |
| Total de bytes de imagem entregues | 193.248.000 | 772.992.000 |
| RGB central do branco | 240, 241, 237 | 240, 241, 237 |
| RGB central do preto | 56, 57, 58 | 56, 57, 58 |

## O que os controles mudaram

O emulador registra em resultados o valor devolvido em EAX, o campo de erro interno em +0x788, os retornos intermediários, os tamanhos das transferências e a contagem de entradas em pontos da DLL. Os nove controles adicionais usaram 600 ppi.

| Ensaio | Alteração | Resultado |
|---|---|---|
| sem_preto | Branco substitui o preto | 0, com valores de branco nos dois perfis |
| somente_rgb | C1[8] igual a 2 | 0, sem adquirir cinza |
| falha_rgb | Referência escura RGB em 51 | 0x843703DE na primeira transferência |
| falha_cinza | Referência escura em cinza em 58 | 0x843703DE na leitura do branco em cinza. O programa repetiu o ciclo e voltou a pedir repetição |
| cinza_transitorio | 58 somente no primeiro ciclo em cinza | 0 após nova captura. O campo interno +0x788 ainda tinha 0x843703DE |
| sem_branco | Nível 30 no lugar do branco | Contagem de branco RGB zerada. Segunda repetição solicitada |
| erro_leitura | Falha artificial 0x1234 na segunda transferência de branco | Retorno 0x1234 |
| erro_preto | Mesma falha na segunda transferência de preto | Retorno 0x1234 |
| fim_com_dados | Fim do branco no último bloco com dados | Nenhuma linha branca acumulada. Segunda repetição solicitada |

O controle de cinza em 58 ilustra a sensibilidade aos níveis vistos no começo dos segmentos históricos. As posições reais e os sinais atuais são desconhecidos. Nenhum erro desta tabela foi observado no aparelho durante o estudo.

## Como o periférico foi representado

A rotina recebe respostas simuladas de INQUIRY, de scanRead em 0x100302A0 e de scanReadBuffer em 0x100302F0. Os campos C1[4], bit zero de C1[0x7C] e C6[0x54] foram mantidos em zero. C6[0x0F,0x11,0x13,0x15] recebe o tamanho em pixels por segmento. C1[0x18] limita os blocos ao equivalente a 48 linhas RGB. O pedido FF,2 recebe cinco comprimentos em bytes. A resposta ao pedido de referência escura contém cinco pares de início e comprimento. As chamadas de interface relativas a gama, matriz, janela, posição, início e fim da captura, tempo e status são simuladas. As funções de sistema, memória, log e salvamento de imagens de erro são locais ou omitidas. O dicionário de periféricos e os endereços de importação estão no código. Nada é enviado a dispositivos.

No cenário de referência, o branco entrega o último bloco com código 0 e sinaliza 0x3B09 na próxima leitura vazia. A captura separada de preto informa 0x3B09 junto com o último bloco de dados. Essa convenção é uma hipótese testável. O controle fim_com_dados evidencia como ela afeta o resultado. O x86 recebe só as duas polegadas solicitadas do branco, sem fluxo contínuo até a faixa seguinte. A função LineIsBlack testada na R06 em estado Seek não foi alcançada aqui. O pedido de preto ocorre separadamente. Permanece desconhecido o fluxo efetivamente entregue pelo firmware.

## Reprodução

A partir da raiz da R07, com as dependências da R05 e DLL apontando para o binário verificado, o primeiro comando Python verifica os resultados arquivados e todos os elementos úteis dos quatro vetores de cada NPZ. O segundo executa a captura principal. O último repete os onze ensaios, o que pode levar vários minutos e exigir memória para as imagens de alta resolução.

```sh
KIT=r06/r05/entradas/CAMP_HD_Ultra_Full_Calibration_R04B.zip
python -B basico/conferir.py
python -B basico/captura.py "$DLL" "$KIT" --ppi 600 --somas repeticao.npz > repeticao.json
python -B basico/conferir.py --repetir "$DLL" "$KIT"
```

As chaves 0x1518, 0x151c, 0x1520 e 0x1524 dos NPZ contêm, na ordem, somas de preto RGB, branco RGB, preto em cinza e branco em cinza. As chaves 0x20e8, 0x20ec, 0x20f0 e 0x20f4 contêm os respectivos números de linhas. O campo 0x2110 é a largura bruta útil em pixels e 0x210c inclui oito posições adicionais de alocação. Os arquivos contêm somente séries sintéticas derivadas da arte. Não substituem dados de calibração do equipamento.
