# Faixas de branco e preto da folha R220702

[Resultados completos](faixas.json) · [110 estações](faixas.csv) · [Código de inspeção](faixas.py)

**O branco W é distinguível do papel adjacente. O preto B perdeu detalhes na digitalização.** Ambos formam regiões praticamente contínuas ao longo da largura. A inspeção compara a digitalização de referência a 600 ppi com a prova vetorial R04. Os dados descrevem a imagem de referência. Não houve teste do equipamento da CAMP.

## Geometria observada

O programa estimou quatro transições em janelas de 190 px de largura centradas a cada 10 mm, de 10 a 1.100 mm na régua. Usou o gradiente médio de vermelho e verde para W e dos três canais para B. No eixo vertical, adotou a escala nominal de 600 ppi. A posição do topo varia com a inclinação e o avanço na digitalização. O método mede cada intervalo na mesma vertical, o que reduz o efeito dessa variação.

| Medida | Mediana no TIFF | Mínimo a máximo | PDF R04 |
|---|---:|---:|---:|
| Início de W a partir do topo da imagem | 200,51 mm | 200,23 a 201,68 mm | 200,25 mm |
| Altura de W | 89,66 mm | 89,62 a 89,70 mm | 90,00 mm |
| Intervalo claro entre W e B | 13,70 mm | 13,56 a 13,83 mm | 13,50 mm |
| Início de B a partir do topo da imagem | 303,86 mm | 303,68 a 304,97 mm | 303,75 mm |
| Altura de B | 90,22 mm | 90,12 a 90,32 mm | 90,00 mm |

Na esquerda, a imagem já começa com as tonalidades das faixas. Na direita, a transição para a sobra do enquadramento aparece perto de x 26.211 px em W e 26.202 px em B. O alcance aparente a partir de x 0 equivale a cerca de 1.107 mm pelo passo da régua, ou 1.109 a 1.110 mm pelos metadados. O início físico do papel à esquerda é incerto. Esses números não substituem a medida direta para refilar a folha.

As regiões cobrem a largura útil de 1.105 mm na prova. O TIFF mostra uma faixa clara entre elas, sem evidência de uma moldura escura adicional ou de uma lacuna lateral interna. As duas transições de W são compatíveis tanto com uma mudança de material quanto com uma camada impressa. Uma digitalização frontal de uma única folha não identifica relevo, emenda, espessura ou adesivo. A confirmação exigiria observar a peça sob luz rasante e inspecionar as bordas.

## Intensidades e uniformidade

Cada faixa foi avaliada em uma janela de 25.918 × 1.800 px, excluídas as bordas. As margens e o intervalo são controles locais em alturas próprias. O JSON registra as janelas em pixels, com início inclusivo e fim exclusivo. As médias são códigos RGB de 8 bits na ordem vermelho, verde, azul.

| Região | Média RGB | Mediana RGB |
|---|---|---|
| Antes de W | 241,78 / 239,68 / 237,98 | 242 / 240 / 238 |
| Branco W | 244,70 / 243,91 / 237,82 | 245 / 244 / 238 |
| Intervalo | 239,29 / 237,95 / 237,72 | 239 / 238 / 238 |
| Preto B | 0,76 / 0,24 / 2,66 | 0 / 0 / 0 |
| Depois de B | 239,18 / 237,56 / 236,85 | 239 / 238 / 237 |
| Cinza GS0 da carta | 231,25 / 231,28 / 233,60 | 231 / 231 / 234 |
| Cinza GS23 da carta | 0,02 / 0,00 / 0,02 | 0 / 0 / 0 |

- **Branco.** Em W, 4,13% dos pixels atingem 255 em pelo menos um canal. A média dos três canais variou 3,37 níveis entre as estações, com mínimo em 170 mm. Esse valor mistura as propriedades da folha, a iluminação e o processamento da digitalização.
- **Preto.** Em B, 91,46% dos pixels têm os três canais em zero e 99,99% têm ao menos um canal em zero. O intervalo entre estações é de 0,49 nível. A perda de sinal nas sombras impede concluir que a densidade física seja uniforme.
- **Carta.** As medianas de GS17 a GS23 são idênticas a B, embora os alvos do lote distinguam sete valores de cinza. As médias ainda diferem. O programa usa janelas centrais de 70 × 70 px nas posições nominais da fileira GS. Os números não equivalem a medições espectrofotométricas.

## Estrias e limites da reprodução

O teste compara a intensidade média de cada linha ou coluna com a mediana local em 47 posições. Adotou diferença absoluta maior que dois níveis para destacar ocorrências. Esse limiar é uma escolha de diagnóstico. Não foi encontrada coluna persistente acima desse limiar nas janelas. Houve cinco linhas destacadas em cada faixa.

- W apresenta a maior queda em y 5.177 px, aproximadamente 219,16 mm, com −10,80 níveis em relação à mediana local.
- B apresenta uma estria especialmente clara entre y 7.939 e 7.942 px, aproximadamente 336,1 mm. Na linha 7.941, a média do vermelho chegou a 65,03. A média dos três canais ficou 21,48 níveis acima da mediana local. A variação aparece nos cinco setores da largura inspecionada.

**Preservar os campos uniformes no vetor.** A origem das estrias é indeterminada. Copiá-las para a prova introduziria uma irregularidade sem evidência de função geométrica. O TIFF não traz perfil ICC, e os códigos saturados perderam informação. A leitura não permite recuperar o Lab de B, calcular ΔE da impressão ou deduzir um percentual de tinta. O PDF adota a legenda da folha como hipótese para W e B. Confirme os valores em vários pontos de uma prova impressa com instrumento de medição.

## Repetição

O comando abaixo requer o TIFF original, a revisão em análise, a biblioteca compartilhada libtiff e as dependências do projeto. O JSON inclui o nome da revisão efetivamente aberta. O CSV identifica cada estação em milímetros. As posições verticais partem do quadro do TIFF.

```sh
python inspecao/faixas.py referencia.tif CAMP_HD_Ultra_Full_Calibration_R04.pdf --saida leitura_local
```
