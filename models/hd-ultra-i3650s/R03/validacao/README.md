# Ensaios adicionais da folha 6779G014

[Relatório](../testes/CAMP_HD_Ultra_Ensaios_R03.pdf) · [Dados de cor](COR.md) · [Leitor automático](localizador.md) · [Repetição](repeticao_complementar.json)

## Zigue-zague

A detecção dos eixos verticais utiliza a largura observada de cada célula e a altura de suas duas barras como referências locais de 5,0 e 25,4 mm. Dentro de cada intervalo, o programa ajusta retas aos segmentos inclinados e intersecta retas consecutivas. Uma regressão dos vértices estima o passo e o início. A escala relativa depende das medidas nominais escolhidas. A resolução e o contraste do TIFF limitam a exatidão.

O [TIFF medido](zigue.json) contém 220 células entre barras completas. O formato do PDF contém 219 comparáveis. As [medições por célula](zigue.csv) distinguem o TIFF a 600 ppi e o PDF a 600 e 1.200 ppi. A fase alterna entre uma ponta e o meio de uma diagonal. Os limites horizontais adotados passam de 0,42 e 4,58 mm para 0,45 e 4,55 mm. O eixo do primeiro vértice teórico fica 0,14 mm abaixo do início da barra. As três repetições ocupam 24,60 mm. As barras continuam com 25,4 mm. A razão entre espessuras foi mantida.

| Erro absoluto mediano sobre 219 pares | [R02 a 1.200 ppi](zigue_R02.json) | R03 a 1.200 ppi |
|---|---:|---:|
| Período | 0,132023 mm | 0,003585 mm |
| Altura de três ciclos | 0,396070 mm | 0,010754 mm |
| Última passagem pelo centro | 0,219538 mm | 0,010398 mm |

O [teste de sensibilidade](sensibilidade_zigue.json) manteve o limiar dos eixos em 138 e repetiu a segmentação interna com 110, 138 e 165 em 8 bits. No TIFF a 110 as células 166 e 183 aparecem com contagem de componentes diferente de três. Nos demais limiares do TIFF e nas seis combinações do PDF não houve esse problema. A precisão decimal expressa o cálculo digital, sem implicar tolerância de fabricação.

## Descontinuidades entre regiões da imagem

[Script](emendas.py) · [Resumo](emendas.json) · [900 ensaios](emendas.csv)

A trama vertical a 600 ppi tem período de 7,2 px. Sozinha, ela não distingue de forma confiável uma translação de outra separada por um período. A linha horizontal permite observar a variação vertical dy. Na faixa diagonal, o afastamento horizontal entre linhas é de cerca de 66,8 px. O deslocamento da diagonal fornece dx − dy. O programa soma dy, escolhe o número de ciclos da trama mais próximo dessa estimativa e calcula o salto entre dois ajustes locais. Essa interpretação é uma proposta da CAMP. Desconhecemos a implementação do scanner.

A bateria aplicou saltos artificiais a três faixas alinhadas tanto do PDF renderizado quanto da digitalização de referência. Metade dos 660 casos da grade fixa tem desfoque gaussiano de 0,85 px e ruído com desvio de 5 níveis. Há 20 controles sem salto. Outros 240 casos com ruído e desfoque usam posições e amplitudes aleatórias reproduzíveis. Os saltos aleatórios variam em X de −25 a +25 px e em Y de −3 a +3 px. A busca local examina 210 posições por janela, sem informar a posição exata do salto ao estimador. Os pares de deslocamentos são iguais nos dois conjuntos aleatórios e as texturas diferem.

| Teste | PDF | TIFF |
|---|---:|---:|
| Grade de até 3 px, erro inferior a 0,25 px no ponto de injeção | 180 / 180 | 180 / 180 |
| Grade horizontal de 4 a 27 px, só trama | 1 / 140 | 1 / 140 |
| Mesma grade com as diagonais e o separador | 140 / 140 | 134 / 140 |
| Aleatórios, erro vetorial inferior a 0,25 px no pico localizado | 120 / 120 | 115 / 120 |

O critério de 0,25 px foi escolhido para comparar métodos. A 600 ppi equivale a cerca de 0,0106 mm. As colunas de erro no ponto de injeção e no pico estimado são distintas. Os cinco erros acima desse corte na série aleatória chegaram a 0,4583 px. A busca não cobre toda possível distorção óptica, saltos de muitos ciclos, rotações relativas ou uma imagem sem enquadramento conhecido.

Na varredura do TIFF sem injeção, o programa encontrou três picos acima de meio pixel, nas colunas 675, 1.242 e 24.953, próximas às laterais. O maior foi de 1,015 px. A origem pode estar no impresso, no transporte, na captura ou no processamento. Nenhum desses pontos identifica a posição física de uma câmera da CAMP. Não aplique esses números a ajustes da máquina.

## Marcador e conteúdo do cabeçalho

O [ensaio do cabeçalho](cabecalho.json) usa os 16 bits de dados das sete primeiras palavras à esquerda. A versão e os seis valores W e B têm 3, 9, 6, 4, 11, 3 e 5 bits acesos. A soma é 41, igual ao conteúdo da oitava palavra, 0x0029. É uma hipótese de controle por contagem. A igualdade é rompida por cada uma das 128 inversões individuais testadas nos oito campos. Isso não demonstra que o fabricante a utiliza. A confirmação exigiria ao menos outra folha com dados de referência diferentes.

O teste de divisores inteiros de 1 a 1.024 mostrou que 250 a 255 reproduzem os seis valores impressos arredondados a uma casa. O divisor 256 falha em a* do branco. Manteve-se a interpretação provisória com 255 e os valores impressos no PDF. Nenhum bit foi alterado.

O [ensaio auxiliar de imagem reduzida](foto.json) avaliou a vista geral e o recorte enviado. A matriz é pequena demais para o localizador padrão na vista geral. Em quatro malhas de amostragem, a comparação numérica encontrou os 800 módulos sem diferenças. Uma leitura marcou três módulos incertos. O recorte sem marcador foi rejeitado em todos os casos. A interpolação não cria detalhe óptico. Os resultados do TIFF têm prioridade.

## Janela de leitura

Na [simulação de 914 mm](janela.json), a folha horizontal centralizada perdeu parte dos dois alvos. Para inspecionar o impresso inteiro em leitura comum, oriente a borda de 593 mm ao longo da entrada e preveja 1.105 mm de avanço. A folha continua a 100%. A simulação cobre 0°, 90°, 180° e 270° em 150, 300 e 600 ppi. Variação de largura, tração, recorte automático e perda na borda não foram medidos fisicamente.

A inspeção com giro troca os eixos do padrão em relação às câmeras. Para estudar as transições na direção original, use uma segunda leitura horizontal da região central. Para calibrar, siga a orientação do assistente específico do HD Ultra. A simulação com giro não se aplica ao modo Full Calibration.

## Como reproduzir

A partir da raiz da revisão, use uma pasta de saída que não exista. A execução exige o IT8 original e as bibliotecas indicadas no README principal. A comparação com Little CMS 2 requer a biblioteca compartilhada.

```sh
python -B validacao/repetir.py R220702.it8 --saida rodada_extra
python -B validacao/repetir.py R220702.it8 --tiff referencia.tif --lcms --baixar-vetores --saida rodada_completa
python -B validacao/foto.py geral.webp detalhe.webp --saida rodada_fotos
```

A primeira opção dispensa o TIFF privado, os vetores externos e Little CMS. Testes sem os respectivos dados de entrada são omitidos ou executados parcialmente e não entram na comparação byte a byte. O teste fotográfico é separado. O programa não acessa a máquina nem altera sua configuração.
