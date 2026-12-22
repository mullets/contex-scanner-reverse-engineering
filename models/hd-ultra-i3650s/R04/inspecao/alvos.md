# Carta, cinzas e marcador · inspeção geométrica

O ensaio mede os pixels da frente da folha de referência e dos PDFs renderizados a 600 ppi. A comparação principal usa dois sistemas locais. A régua inteira localiza a carta e o marcador na página. A grade da própria carta serve para medir sua moldura e as marcas internas.

## O que mudou na R04

| Grandeza | TIFF | R03 | R04 |
|---|---:|---:|---:|
| Altura útil dos campos GS, mm | 12,99 | 12,54 | 13,04 |
| Centro útil dos cinzas em Y, a partir do topo de A1, mm | 91,280 | 91,225 | 91,235 |
| Desvio RMS das duas quinas pretas externas em X / Y, mm | referência | 0,305 / 0,274 | 0,072 / 0,029 |
| Desvio RMS das quatro quinas brancas internas em X / Y, mm | referência | 0,276 / 0,160 | 0,053 / 0,018 |
| Maior diferença nas quatro bordas externas da moldura, mm | referência | 0,40 | 0,15 |
| Maior diferença nas quatro bordas internas da moldura, mm | referência | 0,38 | 0,13 |

A diferença de altura útil dos cinzas caiu de 0,45 para 0,05 mm. Na R03 o traço preto superior invadia a primeira metade de milímetro. A R04 centraliza esse traço em Y = 84,50 mm relativamente ao topo da grade, deixando 13 mm nominais de área útil.

## Sistema local da carta

O script detecta transições de alto contraste nas duas direções. Um ajuste afim com rejeição de valores discrepantes retém 124 transições em X e 90 em Y no TIFF. A dispersão dos resíduos corresponde a cerca de 0,058 e 0,045 mm, respectivamente. O canto superior esquerdo de A1 é a origem. Os vetores de passo medem 154,18 e 153,75 pixels. Para comparar as proporções internas, atribuem-se 6,5 mm a cada vetor. Essa normalização remove inclinação, anisotropia e cisalhamento lineares locais. Ela não verifica sozinha o tamanho físico de 6,5 mm.

No TIFF retificado, os limites externos da moldura preta são X de −6,725 a 149,755 e Y de −6,745 a 98,355 mm. Os internos são X de −6,175 a 149,135 e Y de −6,225 a 97,775 mm. A linha superior dos cinzas ocupa Y de 84,215 a 84,785 mm nos campos claros. As linhas de baixo contraste dos campos escuros não serviram para estimar a altura.

O separador **preto** fica entre GS0 e GS1, no extremo claro. Seu centro no TIFF fica em X = −0,020 mm. O separador **branco** fica entre GS22 e GS23, no extremo escuro, em X = 143,005 mm. A R04 reproduz os centros em aproximadamente 0 e 142,990 mm. Larguras aparentes a 600 ppi dependem do limiar e do ganho óptico. O TIFF apresentou 0,53 e 0,46 mm contra 0,47 e 0,51 mm da R04.

Os centros GS no CSV incluem a fração útil dos campos de ponta. Os limites que não podem ser resolvidos diretamente no preto foram interpolados pelo passo da grade. Esses 24 valores são estimativas geométricas parcialmente dependentes do mesmo modelo, e não 24 medições independentes.

## Registro na página e incerteza

As 110 marcas de centímetro fornecem uma escala horizontal média de 23,66907 px/mm no TIFF. A escala de 600 ppi equivaleria a 23,62205 px/mm. O erro RMS de um ajuste global em X chega a 0,123 mm, por isso a medição usa interpolação entre marcas vizinhas. O eixo Y local usa a linha dos centros das marcas longas, com Y adotado de 458,3 mm.

| Ponto ou distância | X, mm | Y, mm |
|---|---:|---:|
| Canto de A1 projetado na régua | 51,872 | 69,615 |
| Quina preta externa esquerda | 34,052 | 55,775 |
| Quina preta externa direita | 214,910 | 55,783 |
| Distância entre as quinas externas | 180,857 | 0,008 |
| Marcador em relação a A1 | 903,658 | −5,747 |
| Marcador a partir da origem do TIFF, a 600 ppi nominais | 957,644 | 64,643 |
| Marcador projetado diretamente sobre a régua | 955,530 | 63,869 |
| Mesmo marcador, adotando o avanço vertical estimado pela grade | 955,530 | 64,407 |

As inclinações medidas na grade, na régua e no marcador são +0,150°, +0,056° e −0,093°. Não existe uma rotação única que endireite os três ao mesmo tempo. Se a rotação média da régua for estendida até o topo, a posição X estimada para o marcador muda de 955,530 para 955,146 mm. As duas estimativas do avanço vertical deslocam Y em 0,54 mm. São testes de sensibilidade, sem interpretação de intervalo de confiança. As margens do TIFF incluem uma borda truncada. As coordenadas de corte exatas ainda dependem da folha física.

A largura medida do marcador pela régua é 59,998 mm, e a altura a 600 ppi nominais é 29,972 mm. A posição de projeto de 955,5 × 64,5 mm e o tamanho de 60 × 30 mm permanecem compatíveis com os dados. A diferença de orientação entre elementos e a incerteza de projeção desaconselham copiar a deformação da digitalização.

## Como repetir

Execute na pasta da revisão, uma vez por PDF. A opção de referência aceita o TIFF original ou o mapa de intensidades documentado em `testes/geometria.py`. A leitura do TIFF usa libtiff. A tabela CSV apresenta cada medida e a diferença assinada PDF menos TIFF. No JSON, SE significa superior esquerdo e ID significa inferior direito.

```sh
python inspecao/alvos.py referencia.tif --pdf CAMP_HD_Ultra_Full_Calibration_R04.pdf --saida resultados_R04
```

A precisão numérica dos arquivos facilita comparações repetidas. A imagem observada tem cerca de 0,042 mm por pixel e os parâmetros de ajuste são estimados. O ensaio não fornece tolerâncias de fábrica, reprodução física das densidades ou confirmação de leitura pelo scanner.
