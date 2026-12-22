# Avaliação de cor da prova R03

**Use o PDF em Lab para imprimir.** Uma conversão intermediária para sRGB de 8 bits recortou 37 das 288 amostras na simulação. O maior desvio ocorreu em L13, com ΔE00 de 9,37. Na simulação de limitação dos tons escuros, as faixas W e B permaneceram exatas e o erro chegou a 12,60 em GS23. A medição apenas dessas duas faixas deixaria essa falha passar.

As simulações descrevem erros possíveis. O efeito real depende da impressora, das tintas, do perfil e do papel. Não há dados de uma impressão medida neste ensaio.

## Referência e consistência

O arquivo [R220702.it8 da Contex](https://contex.com/support/it8-data-files/) declara a média do lote em papel FUJICOLOR Crystal Archive DP II de julho de 2022, D50, observador de 2° e fundo branco. Contém 288 registros com nove colunas, correspondentes a identificador, XYZ, L*, a*, b*, croma e ângulo de matiz. Não informa espectros, variação entre folhas, incerteza, geometria do instrumento, modo de medição M0/M1/M2 ou limites de aprovação.

- Conferi os 288 valores Lab do PDF diretamente contra o arquivo do lote. Todos coincidem.
- Calculei croma e matiz usando a* e b*. As diferenças máximas foram 0,004995 em C* e 0,004979° em h, compatíveis com arredondamento a duas casas.
- Recalculei Lab a partir de XYZ usando o branco declarado no PDF, com Xn 96,42, Yn 100 e Zn 82,49. Em relação aos Lab publicados, a média foi 0,0462 em ΔE76 e 0,0346 em ΔE00. Os máximos foram 0,3096 em L21 e 0,3739 em GS22, respectivamente. A tabela registra XYZ e Lab com duas casas decimais e não indica todas as constantes usadas na conversão. As diferenças numéricas não medem a dispersão do lote. Mantive os valores Lab publicados.

## Simulações em CIEDE2000

A média, o percentil 95 e o máximo resumem as 288 amostras. Os campos W e B representam as faixas da folha e ficam fora dessas estatísticas. Os números dos cenários são perturbações deliberadas, sem valor de tolerância do fabricante.

| Hipótese aplicada aos alvos | Média | P95 | Máximo | Campo | W | B |
|---|---:|---:|---:|---|---:|---:|
| Sem alteração | 0 | 0 | 0 | — | 0 | 0 |
| L* acrescido de 3 | 2,33 | 2,92 | 3,00 | E20 | 1,76 | 2,20 |
| b* acrescido de 2 | 1,22 | 1,89 | 1,96 | GS23 | 1,75 | 1,97 |
| Redução de a* e b* em 10% | 1,15 | 1,79 | 1,89 | L15 | 0,22 | 0,08 |
| L* mínimo de 24 | 0,88 | 6,19 | 12,60 | GS23 | 0 | 0 |
| L* máximo de 90 | 0,05 | 0 | 1,86 | GS0 | 3,30 | 0 |
| Ida e volta via sRGB de 8 bits | 0,57 | 3,29 | 9,37 | L13 | 0,23 | 0,31 |

Na simulação sRGB, uma matriz adaptada a D50 transforma XYZ em canais lineares. Há recorte no intervalo de 0 a 1, codificação sRGB, arredondamento para 8 bits por canal e conversão inversa. Este ensaio não usa um perfil de impressora.

## Validação do cálculo

O avaliador usa CIEDE2000 com fatores kL, kC e kH iguais a 1. Foram verificados os 34 pares suplementares de [Sharma, Wu e Dalal, 2005](https://hajim.rochester.edu/ece/sites/gsharma/ciede2000/), incluindo casos de croma nulo e mudança de ramo no cálculo do matiz. Os resultados coincidiram nas quatro casas publicadas. Houve também verificação de simetria e identidade. Os vetores ficam na fonte externa.

Uma segunda comparação com a função cmsCIE2000DeltaE da biblioteca Little CMS 2.16 usou cada um dos 290 alvos contra outro da mesma lista, com deslocamento cíclico de 23 posições. A maior diferença entre as implementações foi de 3,6 × 10⁻¹⁴. O leitor de medições aceitou os dois casos válidos simulados e rejeitou os seis inválidos.

[Resultados numéricos](cor00.json) · [Controles de entrada e Little CMS](teste_cor00.json)

## Execução

Na raiz da revisão, com o IT8 original, o PDF e as dependências Python instaladas, execute os comandos abaixo. Para trabalhar offline, substitua a opção de download por `--vetores ciede2000testdata.txt` com o [arquivo de Rochester](https://hajim.rochester.edu/ece/sites/gsharma/ciede2000/dataNprograms/ciede2000testdata.txt). Omitir as duas opções pula somente os 34 pares externos. A segunda linha aceita a retirada de `--lcms` se o sistema não tiver a biblioteca compartilhada Little CMS 2.

```sh
python validacao/cor00.py R220702.it8 CAMP_HD_Ultra_Full_Calibration_R03.pdf --baixar-vetores
python validacao/teste_cor00.py R220702.it8 CAMP_HD_Ultra_Full_Calibration_R03.pdf --lcms
```

Para conferir uma prova física, faça uma cópia do modelo de medição. Use Lab D50/2° e fundo branco, vírgula entre colunas e ponto decimal. Indique os 288 IDs e os dois campos W e B uma única vez. Documente instrumento, configuração e posições das leituras. Para avaliar uniformidade, registre mais de uma posição ao longo das faixas e mantenha cada série em separado. Escolha um arquivo de saída novo.

```sh
python validacao/cor00.py R220702.it8 CAMP_HD_Ultra_Full_Calibration_R03.pdf --leituras leituras.csv --csv desvios00.csv
```

O CSV informa diferenças de L*, a*, b*, ΔE76 e ΔE00 por campo. A saída em tela separa as leituras fornecidas das simulações. Nenhum cálculo certifica a impressão nem substitui a verificação no scanner.
