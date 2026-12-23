# R07 em Epson SureColor P8000

**Conclusão de bancada.** A impressora tem formato e resolução para a prova. Para decidir sobre a tiragem, medir a escala impressa e conferir o conjunto de papel, tinta e perfil. Foram testados os PDFs e quatro programas de rasterização. Nenhuma impressora ou digitalização física entrou no ensaio.

[Prova A4](../folhas/CAMP_HD_Ultra_Prova_Grafica_A4_R07.pdf) · [PDF horizontal](../folhas/CAMP_HD_Ultra_Full_Calibration_R07.pdf) · [PDF para bobina de 24″](../folhas/CAMP_HD_Ultra_Plotter_24_R07.pdf) · [Pontos de medição](../medicao/centros.csv)

## Escolha do papel e da impressão

A P8000 é uma impressora de jato de tinta pigmentada UltraChrome HD. O Fujicolor Crystal Archive DP II da referência é um papel fotossensível para exposição e processamento fotográfico. Para a P8000, pedir **papel RC para jato de tinta, semimate ou semibrilho fino, cerca de 240 g/m²**. Uma referência é o Epson Standard Proofing Paper (240) em largura de 24 ou 44 polegadas. Para outra mídia, confirmar a existência de perfil ICC específico para a impressora, papel, tinta e qualidade escolhida.

Uma prova em papel fosco liso de 210 g/m² pode revelar erros de escala, falhas de traço ou alimentação. Para decidir entre esse papel e o semimate, medir em ambos a reprodução dos cinzas escuros, da faixa W e da carta de cores. Evitar extrapolar de uma prova em um papel para outro. O papel de prova Epson tem Lab nominal 95,0 / 0,0 / −2,0. O alvo W é cerca de 95,44 / −0,45 / +2,30. A diferença de 4,30 no eixo b* é motivo para medir a amostra e o fundo. A ficha do fabricante não substitui a medição sob condições idênticas.

## Orientação e margens

A largura real da bobina e as margens configuradas no trabalho determinam se a arte cabe. Medidas em milímetros. Os exemplos assumem margens laterais de 3 mm.

| Bobina | Largura útil teórica | Arte | Resultado |
|---|---:|---:|---|
| 44″ = 1.117,6 | 1.111,6 | 1.105 na transversal | Cabe por 6,6 mm no total, sem sangria extra |
| 1.110 medidos | 1.104 | 1.105 na transversal | Falta 1 mm. Girar 90° |
| 24″ = 609,6 | 603,6 | 593 na transversal | Cabe por 10,6 mm no total, na orientação girada |

A largura mínima para a arte horizontal com essas margens é 1.111 mm. Em 44″ nominais podem sobrar apenas 3,3 mm de cada lado dentro da área imprimível para eventuais marcas. Em caso de dúvida, girar o PDF horizontal uma vez, ficando com 593 mm na largura e 1.105 mm no avanço. O PDF de 24″ já está girado e inclui marcas de corte. O documento desse PDF mede 609,6 × 1.145 mm. Verificar no programa se a área útil mantém a arte e as marcas. Caso o programa tente reduzir o documento para encaixar toda a mídia, usar o Full girado sobre mídia maior.

Reservar área além da arte para as margens de início e fim do rolo conforme o tipo de papel selecionado. No padrão de 15 mm em cada ponta, a arte girada de 1.105 mm requer pelo menos 1.135 mm de avanço. Com 20 mm em cada ponta requer 1.145 mm, antes de folgas de acabamento. A prova A4 pode ser posicionada na bobina e refilada. Imprimir sem ajuste à página, sem expansão sem bordas e sem redimensionamento pelo aplicativo ou driver.

## Precisão e resolução

A precisão nominal publicada pela Epson é ±0,2% do comprimento, com mínimo de ±0,26 mm. Em 1.105 mm isso equivale a ±2,21 mm, em 593 mm a ±1,19 mm e na régua de 1.000 mm a ±2,00 mm. Trata-se de especificação da impressora. A tolerância da Contex para a folha reconstruída permanece desconhecida. Uma prova de régua de 100 mm não mede o erro acumulado no metro inteiro.

Para a primeira prova, conferir os jatos, o alinhamento do cabeçote e o avanço no papel escolhido. Usar modo de qualidade alta, com Alta velocidade desligada. Preservar o PDF vetorial, aplicar uma única gestão de cor e conferir o arquivo processado antes de imprimir. Se o fluxo exigir rasterizar, verificar a imagem a 600 ou 720 ppi no tamanho final, preferencialmente em TIFF com perfil incorporado. Os 2.880 × 1.440 dpi máximos da impressora se referem a pontos de tinta. Não especificam a amostragem que o programa deve usar para o arquivo.

## Teste digital de 3.625 traços

Rasterizei uma faixa de 1.105 × 4 mm no interior da trama dos dois PDFs R07. A largura nominal de cada traço é 0,1524 mm, com período de 0,3048 mm. A 600 ppi, cada traço ocupa 3,6 pixels e cada período 7,2 pixels. A 720 ppi, ocupam 4,32 e 8,64 pixels.

| Programa | Traços 0° e 90° a 600 ppi | Fração escura a 600 ppi, 0° e 90° | Traços 0° e 90° a 720 ppi |
|---|---:|---:|---:|
| MuPDF | 3.625 e 3.625 | 49,99% e 47,22% | 3.625 e 3.625 |
| Poppler | 3.625 e 3.625 | 49,99% e 49,99% | 3.625 e 3.625 |
| PDFium | 3.625 e 3.625 | 48,19% e 48,18% | 3.625 e 3.625 |
| Ghostscript padrão | 3.625 e 3.625 | 61,11% e 61,11% | 3.625 e 3.625 |

A fração escura conta os pixels abaixo de 128 em uma linha da imagem em cinza. O desenho tem proporção próxima de 50%. A variação mostra por que contar os traços só é parte da inspeção. Esses números não equivalem à cobertura física de tinta. Nas resoluções de 1.200 e 1.440 ppi, o PDFium testado truncou a trama completa em ambos os sentidos. Não usar a prévia do navegador como arquivo de produção.

O ensaio completo cruzou seis resoluções, quatro programas, dois sentidos e três janelas. Houve 138 contagens integrais em 144 casos, incluindo 44 de 48 faixas inteiras. Quatro falhas vieram das faixas completas no PDFium e duas de meias faixas a 300 ppi no Ghostscript. Não há informação sobre o programa usado na impressora que executará o trabalho.

## Como repetir

Executar a partir de models/hd-ultra-i3650s no repositório, com as dependências de R04, Poppler e Ghostscript. O script recebeu os PDFs R07 como entradas explícitas. Este ensaio usou PyMuPDF 1.26.6, pypdfium2 5.13.0, pypdf 6.21.4, Pillow 13.0.0, NumPy 2.3.5, Poppler 26.05.0 e Ghostscript 10.05.1.

```sh
python -B R04/inspecao/rip.py --pdf R07/folhas/CAMP_HD_Ultra_Full_Calibration_R07.pdf --plotter R07/folhas/CAMP_HD_Ultra_Plotter_24_R07.pdf --saida conferencia
```

[Contagens detalhadas](rip.csv) · [Resumo por orientação e resolução](rip.json) · [Medições da impressão e alvos W, B, GS0, GS23](../IMPRESSAO.md)

## Fontes dos dados do equipamento

- [Epson SureColor P8000 · especificações de resolução e precisão linear](https://epson.com/For-Work/Printers/Large-Format/Epson-SureColor-P8000-Standard-Edition-Printer/p/SCP8000SE)
- [Epson · área imprimível e margens](https://files.support.epson.com/docid/cpd5/cpd50229/source/pro_graphics/source/specifications/reference/scp6000_9000/spex_printable_area_scp6000_9000.html) e [manual em português](https://files.support.epson.com/docid/cpd5/cpd50229.pdf)
- [Epson Standard Proofing Paper (240) · bobina de 44″](https://epson.com/For-Work/Paper/Pro-Imaging/Standard-Proofing-Paper-%28240%29/m/S045114)
