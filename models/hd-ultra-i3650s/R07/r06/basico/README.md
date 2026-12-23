# CalibrateBasic no HD Ultra i3650s

**Resultado parcial.** As duas faixas do PDF R04 incluído no kit R04B cobrem as áreas de captura solicitadas pela DLL nos cenários abaixo. Os oito perfis RGB históricos passaram por duas verificações x86 de sinal sob uma hipótese de posição do sensor. Eles foram produzidos antes da folha. O teste não determina a resposta do scanner à impressão.

## O que foi executado

O script usa o motor Unicorn da R05 e a DLL x86 de build 97539, com verificação de hash. A seleção do método em 0x10113836 foi executada para a família 5, com LightProfileMethod padrão de −1. O caminho observado chega a ScanBlackWhiteArea. O teste fornece os campos WhitePatch e BlackPatch transcritos do FullCalib.ini ToW42, respectivamente início e comprimento de 200 e 90 mm, e de 310 e 80 mm. Foram simuladas as resoluções de 600 e 1.200 ppi. Em ambas, a largura corresponde a 50.400 unidades de 1/1.200 pol., ou 1.066,8 mm.

| Referência | Faixa no PDF em mm | Janela x86 em mm | Folga inicial e final em mm |
|---|---|---|---|
| Branco | 200,25–290,25 | 219,60–270,40 | 19,35 e 19,85 |
| Preto | 303,75–393,75 | 337,30–362,70 | 33,55 e 31,05 |

A origem de alimentação é a borda inicial do PDF. A folga lateral de 19,10 mm em cada lado pressupõe centralização na largura de 1.105 mm. Os números valem para escala 1:1, sem rotação ou desvio de transporte. A análise lê os retângulos vetoriais da arte e os argumentos nos pontos de chamada 0x10113DFB e 0x101144C3. A largura útil registrada nos diagnósticos pode diferir da resposta a um comando real.

A página INQUIRY não está integralmente disponível. Usam-se família 5, cinco câmeras e modo de cor. O bit 0 de C1[0x7C] fica desligado. Na comparação de C1[0x04] com 7 e 8, usamos 0 como representante dos demais valores. No controle com valor 7 e C1[0x7D] padrão 1, o código em 0x100A5D08 ativa o campo 0x14B0. A segunda captura então recai na faixa branca, de 232,30 a 257,70 mm. O controle investiga a seleção da janela. As verificações de sinal abaixo usam somente a primeira hipótese, com C1[0x04] igual a 0.

## Sinais e controles

O teste fornece uma linha de osciloscópio por vez. Executa a seleção por família em 0x1010BE3A, o teste da referência escura em 0x1010C786 e o teste do branco em 0x1010CB94. Com sinal suficiente, executa também o acumulador até 0x1010D63F. As comparações e os somatórios foram conferidos com NumPy. O teste para nos desvios de erro e não reproduz o tratamento posterior.

- Na aquisição do branco, a rotina pede 22 bytes por scanReadBuffer, com identificador 00 06 e cinco pares de início e comprimento. Essa resposta específica não foi localizada nos diagnósticos. O ensaio fornece os primeiros 24 ou 48 pixels de cada segmento, respectivamente a 600 e 1.200 ppi, como **hipótese**. O limite máximo de 50 por média de canal se aplica a essas referências. Usá-lo no RGB do preto impresso seria incorreto.
- As médias da referência nos oito perfis RGB ficaram entre 0 e 0,6042. Os 100 pixels no centro do primeiro segmento tiveram médias inteiras de 134 a 214 por canal. O mínimo exigido nesse teste foi 50. Os três intervalos testados dentro da região inicial passaram em todos os oito perfis. Deslocar o início pela largura inteira daquela região levou os oito ao ramo de erro. A posição fornecida pelo dispositivo é decisiva.
- Nos oito perfis em cinza houve desvio de erro na primeira câmera para a mesma hipótese. O caminho RGB selecionado não usa essas linhas em cinza. O teste em cinza serve de contraste e não diagnostica uma falha do scanner.
- Os 38 controles sintéticos incluem a cor da faixa branca convertida pelo PyMuPDF para RGB aproximado, com referência escura artificial igual a 2, uma referência deslocada, seis valores de fronteira e 30 alterações isoladas por câmera e canal. Todos os 15 aumentos para 51 na referência foram detectados. Apenas as três quedas para 49 no centro da câmera A acionaram o teste de branco. Os demais sensores podem ser avaliados em estágios posteriores.
- Os dois arquivos contêm oito linhas cada, abrangendo dados com e sem correção da mesma máquina. São observações relacionadas e não se conhece a superfície então lida. As resoluções são inferidas pelos tamanhos dos segmentos, conforme os dados técnicos da R05.

## Limites físicos

A emulação conecta trechos de cálculo com estados de entrada simulados. O equipamento executaria operações como Set Gamma em 0x10116703, Set Window em 0x10116824, MovePaperToWindow em 0x1011692D, envio da ordem de captura em 0x10116AF0 e leitura da imagem em 0x1010BEF4. Nenhum comando foi enviado. Continuam sem prova a captura física da folha, a resposta do preto impresso, os coeficientes finais e a gravação em memória flash. Os retornos auxiliares emulados não indicam aprovação do equipamento.

## Reprodução local

Na raiz da R06, com as dependências da R05, use a variável DLL apontando para o arquivo extraído e verificado. Os arquivos .con são privados e opcionais. O primeiro comando reproduz a geometria e os 38 controles. O segundo inclui também a análise de perfis se os arquivos estiverem disponíveis.

```sh
KIT=r05/entradas/CAMP_HD_Ultra_Full_Calibration_R04B.zip
python -B basico/basico.py "$DLL" "$KIT" > teste.json
python -B basico/basico.py "$DLL" "$KIT" --con primeiro.con segundo.con > teste_com_perfis.json
```
