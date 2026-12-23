# Como testamos duas matrizes de folhas 6779G014

O [PDF de impressão R04](https://github.com/mullets/contex-scanner-reverse-engineering/blob/e2439f94460ae458dd55d608fe670bf3ecb88823/models/hd-ultra-i3650s/R04/CAMP_HD_Ultra_Full_Calibration_R04.pdf) foi confrontado com [uma imagem publicada pelo Open.NEXT](https://github.com/Axotopia/contex_scanner_open/blob/9ecc5b402099dbbd6429aded382bf60083fe8d9f/docs/images/calibration_sheet.jpg). O JPEG contém duas vistas da mesma captura de outro lote, antes e depois da correção. O autor informa que usou um [HD Ultra i4250s](https://github.com/Axotopia/contex_scanner_open/blob/9ecc5b402099dbbd6429aded382bf60083fe8d9f/README.md). O ensaio avalia o formato do marcador. Não executa o WIDEsystem nem verifica uma folha impressa no i3650s.

| Medição | PDF R04 | Exemplo externo |
|---|---:|---:|
| Referência IT8 | R220702 | R170829 |
| Versão da matriz | 7 | 7 |
| Batch | 180119 | 180119 |
| Módulos pretos entre 800 | 267 | 271 |
| Controles de meia linha compatíveis com a regra proposta | 32/32 | 32/32 |
| Bits ativos das primeiras sete palavras à esquerda | 41 | 40 |
| Oitava palavra à esquerda, em decimal | 41 | 41 |

A [hipótese anterior](https://github.com/mullets/contex-scanner-reverse-engineering/blob/e2439f94460ae458dd55d608fe670bf3ecb88823/models/hd-ultra-i3650s/R04/validacao/cabecalho.py) de que a oitava palavra contém a soma das sete contagens de bits encontra um contraexemplo. Aplicar essa igualdade como requisito excluiria a amostra R170829. O confronto das imagens por si só não determina a função de 0x0029. A análise do código na [nota da R05](../README.md) identifica sinalizadores.

Cada matriz tem 20 linhas e 40 colunas. O programa amostra os 46% centrais de cada eixo do módulo, ponderando os pixels pela área de interseção. Usa como limiar a média das medianas da primeira e da antepenúltima linha. O PDF foi renderizado a 254 ppi, com 15 pixels por módulo. No JPEG há cerca de 2,4 pixels por módulo. As duas vistas concordam em 800 de 800 posições. Entre os lotes há 62 diferenças. Nas 16 linhas internas, cada meia linha foi interpretada como 16 bits seguidos de quatro bits de controle. A regra examinada para esses quatro bits usa a contagem de bits ativos dos 16 anteriores menos um, com mínimo zero.

A posição da barra superior foi estimada com 106 traços da régua impressa na vista corrigida do JPEG, de 20 a 1.070 mm. A barra começa cerca de 6,7 mm à esquerda da posição nominal da R04 e mede aproximadamente 60,1 mm. A comparação está sujeita à redução da imagem, inclinação e costura. O valor não estabelece uma tolerância e não justifica mover o marcador de outro lote.

## Reprodução

O ensaio foi executado com Python 3.12.16, NumPy 2.3.5, Pillow 13.0.0 e PyMuPDF 1.26.6. Na pasta deste arquivo, execute com as duas entradas locais.

```sh
python confrontar.py --pdf CAMP_HD_Ultra_Full_Calibration_R04.pdf --jpg calibration_sheet.jpg > repeticao.json
```

Para obter em memória os dois arquivos públicos com as revisões fixadas, use a opção abaixo em uma máquina com acesso à internet.

```sh
python confrontar.py --baixar > repeticao.json
```

O programa verifica o SHA-256 das duas entradas antes da leitura. O resultado de referência está em [resultado.json](resultado.json). As contagens podem ser verificadas com as palavras hexadecimais registradas. As imagens externas ficam fora do pacote.
