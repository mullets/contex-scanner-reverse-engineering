# Medição da carta R04 com abertura circular

**Para a prova, uma abertura efetiva de 4 mm deixa pelo menos 1 mm de folga por lado a 100%, se o instrumento estiver bem centrado.** Confira se o diâmetro informado para o aparelho corresponde à região efetivamente medida. Se ele só trabalhar com uma área de 6 mm, o disco já chega à borda em quatro campos na grade nominal. A margem geométrica não cobre espalhamento de luz, textura, desfoque ou ganho de ponto.

## Os cinzas mais sensíveis

A carta contém **288 campos ao todo**, sendo 264 quadrados e 24 cinzas alongados. Os retângulos Lab de base têm 6,5 mm de largura. Filetes de 0,5 mm impressos por cima da escala de cinzas cobrem 0,25 mm de cada lado das divisões. O ensaio leu esses elementos na sequência de pintura da frente da R04. O [CSV de centros úteis](posicoes_uteis.csv) desconta as sobreposições apenas para a medição. A folha permanece inalterada.

| Campo | Largura útil | X do centro nominal | X do centro útil |
|---|---:|---:|---:|
| GS0 | 6,00 mm | 48,500 mm | 48,500 mm |
| GS1 | 6,25 mm | 55,000 mm | 55,125 mm |
| GS22 | 6,25 mm | 191,500 mm | 191,375 mm |
| GS23 | 6,00 mm | 198,000 mm | 198,000 mm |

As coordenadas partem do canto superior esquerdo da folha após o corte, com a carta à esquerda e o marcador à direita. Y permanece em 161 mm nos 24 cinzas. O deslocamento de 0,125 mm centraliza GS1 e GS22 na parte visível. Em um impresso real, confira a posição pelas próprias bordas dos campos.

| Abertura | Folga mínima na grade nominal a 100% | Campos tangentes | Campos com invasão |
|---|---:|---:|---:|
| 3 mm | 1,50 mm | 0 | 0 |
| 4 mm | 1,00 mm | 0 | 0 |
| 5 mm | 0,50 mm | 0 | 0 |
| 6 mm | 0,00 mm | 4 | 0 |
| 6,5 mm | −0,25 mm | 284 | 4 |
| 8 mm | −1,00 mm | 0 | 288 |

## Quanto uma pequena invasão pode alterar a leitura

- **GS23.** Abertura de 6 mm, 0,25 mm à esquerda do centro. O filete branco entre GS22 e GS23 ocupa 1,426% do disco. Se esse branco fosse neutro com L* igual a 95, o L* simulado do campo subiria de 4,71 para 14,19, com ΔE00 de 5,92. Com branco neutro de L* 90 a 100, o desvio varia de 5,31 a 6,56. [63 simulações de GS23](gs23.csv).
- **Quadrados.** Abertura de 6 mm com 0,50 mm de desvio em direção a um vizinho. A fração de invasão também é 1,426%. Nos 988 pares orientados que compartilham uma borda, a mediana de ΔE00 foi 0,131. O máximo foi 8,858 para L16 recebendo parte de L15. Abertura de 4 mm com o mesmo desvio permanece dentro do campo. [55.328 comparações de vizinhos](vizinhos.csv).
- **Escala do impresso.** A 99,5% nos dois eixos com abertura de 5 mm, usar as coordenadas nominais desde o canto faz o disco cruzar uma borda em 92 dos 288 campos, mesmo sem erro adicional de posicionamento. Ao recentrar individualmente, esse cenário tem zero invasões. Recentrar o instrumento ajuda a diagnosticar a cor. A folha reduzida continua geometricamente incorreta para a finalidade proposta.

O modelo integra a área de um disco com peso uniforme. Na comparação de cores, os valores Lab do PDF conferidos com R220702 são convertidos a XYZ D50, combinados em proporção à área e convertidos novamente a Lab para calcular ΔE00. Os três níveis de branco são hipóteses. Não medimos o papel, a tinta, o equipamento ou a resposta óptica do instrumento. O ensaio não fornece tolerâncias da Contex.

## Método e conferência independente

A [grade geométrica](escala.csv) combina 9 diâmetros, 13 fatores de escala em pares X/Y, três maneiras de posicionar e 169 deslocamentos nos dois eixos. São 59.319 combinações e 17.083.872 avaliações individuais de campo. A grade inclui deslocamentos intencionalmente grandes. A proporção de falhas não representa uma probabilidade de erro na gráfica.

- `canto` mantém as posições nominais desde o canto superior esquerdo.
- `meio` alinha a grade nominal no centro do retângulo da carta, em 123,25 × 118,625 mm, sem corrigir o passo.
- `individual` centra cada medição na área útil após escalar a impressão.

Em cada linha do CSV, as contagens sem desvio abrangem 288 campos. A coluna de desvios até 0,5 mm conta cada campo uma vez se alguma posição testada nesse intervalo cruzar a borda. As duas colunas finais contam todas as leituras da grade de deslocamentos, até 48.672 avaliações por linha. Tangência indica contato geométrico sem área externa. A classificação usa 10⁻⁹ mm apenas para absorver arredondamento numérico.

Na renderização a 1.016 ppi, o limite de cada faixa de RGB constante foi medido em X e Y pelo centro. A maior diferença nas 1.152 bordas foi de um pixel, 0,025 mm. Em 240 discos, a fração fora do campo medida por contagem de pixels diferiu da integral analítica em até 0,464 ponto percentual com as bordas nominais e 0,019 com as bordas do raster. A medição de RGB serviu apenas para localizar transições. [Resumo e parâmetros](resumo.json).

O teste de controle repetiu os quatro CSV, rejeitou prova A4, PDF de bobina, posição adulterada e arquivo IT8 inválido. Em 80 casos adicionais, a fração de área calculada analiticamente diferiu da integração numérica independente em menos de 10⁻⁸. A segunda execução do ensaio principal reproduziu os quatro CSV e o JSON byte a byte.

## Como repetir

Na pasta da R04, com as dependências dessa revisão e o R220702.it8 original disponível localmente, execute os comandos abaixo. A opção `--cor00` carrega o módulo Python da própria revisão. Use o código confiável do projeto.

```sh
python -B estresse/cor/abertura.py --pdf CAMP_HD_Ultra_Full_Calibration_R04.pdf --it8 R220702.it8 --posicoes dados/posicoes.csv --cor00 validacao/cor00.py --saida nova_medicao_digital
python -B estresse/cor/controles.py --r04 . --it8 R220702.it8
```
