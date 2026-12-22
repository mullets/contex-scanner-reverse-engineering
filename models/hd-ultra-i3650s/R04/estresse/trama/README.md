# Trama vertical da R04 · impressão e nova leitura

A prova tem 3.625 traços verticais. Cada traço mede 0,1524 mm de largura e o espaço nominal seguinte também mede 0,1524 mm. **Ainda é possível contar todos os traços quando a imagem já perdeu quase todo o contraste.** Convém examinar também os intervalos claros e a diferença de intensidade entre as áreas claras e escuras.

[Ensaio em Python](estresse_trama.py) · [Simulações por condição](trama.csv) · [Validação numérica](trama.json) · [Perfis do TIFF de referência](referencia.csv)

## O que conferir no papel

Para uma prova de controle, use o vetor a 100%. Se a gráfica precisar rasterizar, confira a faixa inteira conforme o [ensaio de renderização](../../inspecao/rip.md). Faça uma leitura comum da impressão a 600 ppi, em tons de cinza, sem ajuste automático, nitidez ou binarização. Verifique com lupa as pontas e o centro. Procure espaços fechados, intervalos irregulares e perda de contraste. Um trecho de 25 períodos entre bordas equivalentes mede 7,62 mm e corresponde a 180 pixels a 600 ppi sem mudança de escala. Use 26 bordas consecutivas do mesmo tipo para medir esses 25 intervalos.

As verificações abaixo avaliam um modelo de impressão e leitura. A resposta da máquina, a tinta e o papel da CAMP ainda precisam de medição. Os valores de expansão e desfoque não são tolerâncias do fabricante.

## Resultado na trama rasterizada a 600 ppi

Os ensaios partiram do recorte em cinza produzido pelo MuPDF. Em cada linha da tabela foram testadas 16 posições da grade de leitura em relação à trama. As contagens referem-se a uma janela periódica de 25 traços. O desfoque gaussiano foi fixado em σ de 30 µm, exceto na última linha. O ganho indica a expansão para **cada** lado de um traço.

| Ganho por borda | Leitura simulada | Traços no limiar central | Fases completas nos três limiares | Amplitude mediana |
|---|---:|---:|---:|---:|
| 0 µm | 150 ppi | 20 | 0 de 16 | 0,551 |
| 0 µm | 300 ppi | 25 | 16 de 16 | 0,848 |
| 0 µm | 600 ppi | 25 | 16 de 16 | 0,918 |
| 25,4 µm | 300 ppi | 25 | 6 de 16 | 0,741 |
| 25,4 µm | 600 ppi | 25 | 16 de 16 | 0,816 |
| 38,1 µm | 300 ppi | 15 a 20 | 0 de 16 | 0,604 |
| 38,1 µm | 600 ppi | 25 | 16 de 16 | 0,684 |
| 44,45 µm | 600 ppi | 25 | 0 de 16 | 0,600 |
| 50,8 µm | 600 ppi | 0 a 15 | 0 de 16 | 0,519 |
| 0 µm, σ de 120 µm | 600 ppi | 25 | 0 de 16 | 0,056 |

A 150 ppi há apenas 1,8 amostra por período. O subdimensionamento da amostragem cria uma frequência aparente diferente mesmo sem expansão da tinta. A 600 ppi, os 7,2 pixels por período permitem separar melhor os traços. A comparação de três limiares revela casos ocultos pela contagem central. Por exemplo, com expansão de 44,45 µm, todas as fases mostraram 25 traços no limiar central e nenhuma conservou os 25 nos três limiares simultaneamente.

A binarização prévia da impressão também pode mudar a contagem. Com rasterização a 300 ppi, leitura a 600 ppi, ganho de 25,4 µm por borda e σ de 30 µm, o sinal em cinza preservou os 25 traços no limiar central em todas as fases. A versão binarizada antes da expansão separou apenas 20. O controle vetorial sem rasterização intermediária só fecha geometricamente todo o vão com expansão de 76,2 µm por borda. Uma leitura por limiar pode juntar linhas muito antes desse fechamento físico idealizado.

## Controle com a digitalização existente

No mapa de intensidade do TIFF a 600 ppi, examinei 57 perfis horizontais entre Y de 420 e 439 mm nominais, em passos de 8 pixels. O trecho de X de 125 a 25.999 px exclui ambas as extremidades. Conte as transições de claro para escuro dentro desse trecho, sem unir as pontas. A mediana foi de 3.584 nos quatro limiares. O recorte é menor que a largura do PDF.

| Limiar de intensidade em 8 bits | Transições mínimas e máximas | Fração escura mediana |
|---:|---:|---:|
| 96 | 3.583 a 3.588 | 39,25% |
| 128 | 3.583 a 3.585 | 45,46% |
| 138 | 3.583 a 3.585 | 47,46% |
| 160 | 3.584 a 3.585 | 52,05% |

O mesmo trecho muda quase 13 pontos percentuais de ocupação aparente só pela escolha do limiar. Seria arriscado usar uma única binarização para engrossar ou afinar a arte. A digitalização existente contém os efeitos combinados da peça, da iluminação, da óptica e do processamento. A fração de pixels escuros não mede diretamente a cobertura física de tinta.

## Método e limites

1. O programa confere o SHA-256 do PDF original e extrai os 3.625 caminhos verticais e suas espessuras. A geometria medida fornece o controle vetorial. Mede também três segmentos internos de 7,62 mm na faixa entre Y de 428 e 429 mm. As intensidades dos segmentos esquerdo, central e direito coincidiram pixel a pixel em cada resolução do MuPDF. O modelo usa o central com repetição circular, evitando perder uma linha ao mudar a fase.
2. São sete entradas. O controle vetorial vem acompanhado de três rasterizações do PDF a 300, 600 e 1.200 ppi, em duas versões cada. A versão em tons normaliza o código 32 para escuro igual a 1 e o código 255 para branco igual a 0. A versão binária classifica os valores normalizados maiores que 0,50 como escuros. Cada pixel da imagem rasterizada ocupa uma célula de sinal constante. A representação de cinza serve para comparar caminhos digitais e não inclui a curva tonal de uma impressora.
3. A dilatação horizontal por máximo local simula 14 expansões de tinta, de 0 a 82,55 µm por borda em passos de 6,35 µm. Depois aplica-se desfoque gaussiano combinado, com σ de 0, 15, 30, 45, 60, 90 ou 120 µm. O sinal é integrado sobre a largura de cada pixel de leitura a 150, 200, 300, 400, 600 ou 1.200 ppi. A origem percorre 16 frações de pixel, de 0 a 15/16. Não se modelam ruído, textura, retícula bidimensional, compensações de firmware ou variações de escala.
4. Há 4.116 combinações e 65.856 leituras de fase. Para cada uma, contam-se as entradas em região escura nos limiares normalizados de 0,40, 0,50 e 0,60. Um valor exatamente no limiar pertence ao claro. Os extremos de contagem e o número de fases com 25 traços no limiar central aparecem em `n_min_50`, `n_max_50` e `fases_25_50`. O campo `fases_25_3_lim` exige 25 traços nos três limiares. A coluna `fases_escuro_total_50` identifica fases sem nenhuma amostra clara no limiar central. Os valores de `amp_min`, `amp_med` e `amp_max` resumem a diferença entre percentis 95 e 5 do sinal de cada fase. Essa amplitude não é densidade óptica nem função de transferência de modulação. A seleção inclui casos extremos deliberados. Não representa uma taxa de falha esperada.
5. A grade de cálculo de 24.000 ppi foi repetida com 48.000 ppi internos. Todas as contagens mínimas, máximas e de fases completas no limiar central se mantiveram. Em 2 das 4.116 combinações, o critério conjunto dos três limiares mudou em uma fase. A maior alteração de amplitude registrada foi 0,000129. A repetição integral com a mesma grade produziu CSV e JSON idênticos.

## Reprodução

Na raiz de R04, com as dependências de `requirements.txt`, rode o comando abaixo em uma pasta de saída nova.

```sh
python -B estresse/trama/estresse_trama.py CAMP_HD_Ultra_Full_Calibration_R04.pdf --saida novos_resultados --convergencia
```

Acrescente `--referencia referencia.tif` para produzir também o CSV da captura. A opção usa a rotina de leitura de [geometria.py](../../testes/geometria.py) e libtiff com a digitalização conhecida. Também aceita o mapa binário de intensidades correspondente, calculado como (R + 2G + B) dividido por quatro com arredondamento para baixo. O material de referência não é distribuído.
