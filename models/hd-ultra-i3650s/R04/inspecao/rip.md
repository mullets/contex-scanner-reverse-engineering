# Trama do HD Ultra em duas orientações · R04

**A rotação sozinha não resolveu o truncamento no PDFium.** A 1.200 e 1.440 ppi os dois PDFs mantiveram as 3.625 linhas da faixa inteira no Poppler, MuPDF e Ghostscript. No PDFium testado, parte da faixa ficou em branco. O mesmo conteúdo funcionou nesse motor quando rasterizado em duas janelas menores.

Para a prova de impressão, use uma só peça a 100%. Se a gráfica puder conferir a saída do RIP antes de imprimir, peça a faixa contínua de 1.105 × 4 mm no centro da trama. Verifique a presença das duas extremidades, a contagem e o equilíbrio entre preto e branco. Se houver corte, confira as opções do RIP e o antisserrilhamento. As janelas menores deste ensaio servem exclusivamente para diagnóstico digital. Não imprima nem emende setores.

## Ensaios principais

Cada célula da tabela contém as contagens de linhas de 0° e 90°, nessa ordem, no centro da faixa inteira. As contagens se mantiveram em toda a metade central dos 4 mm, nos limiares 96, 128 e 160.

| ppi | MuPDF | PDFium | Poppler | Ghostscript padrão |
|---:|---:|---:|---:|---:|
| 300 | 3625 / 3625 | 3625 / 3625 | 3625 / 3625 | 3625 / 3625 |
| 360 | 3625 / 3625 | 3625 / 3625 | 3625 / 3625 | 3625 / 3625 |
| 600 | 3625 / 3625 | 3625 / 3625 | 3625 / 3625 | 3625 / 3625 |
| 720 | 3625 / 3625 | 3625 / 3625 | 3625 / 3625 | 3625 / 3625 |
| 1200 | 3625 / 3625 | 2223 / 2222 | 3625 / 3625 | 3625 / 3625 |
| 1440 | 3625 / 3625 | 1853 / 1852 | 3625 / 3625 | 3625 / 3625 |

O ensaio cruzou 4 motores, 6 resoluções, 2 orientações e 3 regiões. Houve **138 contagens completas em 144 rasters**, incluindo 44 de 48 faixas inteiras e 94 de 96 janelas parciais. As três regiões são a faixa toda e duas janelas que a particionam no intervalo branco de X = 552,2214 mm. As janelas A e B têm 1.812 e 1.813 linhas.

- **PDFium** perdeu parte da largura em quatro faixas inteiras. A 1.200 ppi o último traço visível no PDF horizontal terminou em X = 677,42 mm. Na impressão simulada girada, o primeiro traço visível começou em X = 427,59 mm após desfazer o giro. O recorte ocorre nas pontas opostas. As duas janelas menores recuperaram todas as linhas em ambas as resoluções altas.
- **Ghostscript padrão** produziu 1.451 traços separados na janela B a 300 ppi em ambas as orientações. A tinta simulada atingiu 77,75% da linha central. Essa falha dependeu da posição da janela na grade de pixels. A faixa inteira do mesmo ensaio contabilizou os 3.625 traços, mas a cobertura binária chegou a 72,22%. A contagem sozinha não comprova a fidelidade da largura das linhas.
- **Poppler** manteve as 3.625 linhas e uma fração de pixels escuros de aproximadamente 50% nas 12 faixas inteiras. A fração escura é uma medida binária da linha central no limiar 128. Não equivale à densidade óptica do impresso.

## Localização da falha e antisserrilhamento

O teste adicional gerou 52 rasters. Em 16 deles, varreu a região do truncamento no PDFium nas duas orientações. A 730 e 735 ppi as contagens estavam completas. A 735 ppi o comprimento era de 31.976 pixels. A 736 ppi, com 32.019 pixels, apareceram 3.624 traços na horizontal e 3.623 na vertical. As condições restantes de 737, 738, 740, 752 e 768 ppi mostraram perda progressiva. Isso localiza um limite próximo de 32 mil pixels nessa configuração. A evidência não permite generalizar o limite a todas as versões, nem aos equipamentos de impressão.

Nos outros 36 rasters, o Ghostscript com a opção `-dGraphicsAlphaBits=4` recuperou a contagem correta em todas as regiões, resoluções e orientações, nos três limiares. A cobertura binária central nas 12 faixas inteiras ficou entre 49,9952% e 49,9968%. O resultado justifica conferir o antisserrilhamento da gráfica quando a trama sair escura demais.

## Reprodução

As entradas são o PDF de 1.105 × 593 mm a 0° e o PDF para plotter de 609,6 × 1.145 mm a 90°. A região usada no original fica entre Y = 426 e 430 mm medidos do topo. No plotter a mesma região fica entre X = 434,3 e 438,3 mm e entre Y = 20 e 1.125 mm. Os scripts recortam as caixas da página em cópias temporárias antes de renderizar a 100%. As coordenadas voltam à orientação do original antes da medição. O maior raster individual tem 62.646 × 227 amostras de oito bits em cinza ou a matriz transposta.

Ferramentas utilizadas nesta execução incluem PyMuPDF 1.26.6, pypdfium2 5.13.0 com PDFium 153.0.7999.0, Poppler 26.05.0 e Ghostscript 10.05.1. Rode os comandos a partir da pasta da R04. Para especificar os arquivos, use `--pdf` e `--plotter`.

```sh
python inspecao/rip.py --saida resultados
python inspecao/rip_limites.py --saida resultados
```

Os arquivos `rip.csv` e `rip.json` registram o ensaio principal. O complemento fica em `rip_limites.csv`. A simulação usa faixas estreitas com o conteúdo vetorial real e altera a origem do raster no recorte. Ela não substitui a saída do RIP da gráfica, a prova física ou a calibração no scanner.
