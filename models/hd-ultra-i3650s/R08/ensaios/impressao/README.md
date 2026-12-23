# Renderização, cor e digitalização de referência

## Trama e escala

O [teste de impressão digital](rip.csv) repetiu linha a linha a matriz de 144 contagens da R07, em dois sentidos e três janelas. Houve 138 contagens integrais e 44 de 48 na faixa inteira. O PDFium perdeu traços na faixa inteira a 1.200 e 1.440 ppi. O Ghostscript sem suavização perdeu traços em um dos setores a 300 ppi. A [varredura adicional](rip_limites.csv) detectou o primeiro traço perdido no PDFium entre 735 e 736 ppi nas resoluções amostradas. O Ghostscript com suavização de quatro bits manteve as 36 contagens.

A 600 ppi e sem giro, a cobertura na faixa inteira foi de 49,99% com MuPDF e Poppler, 48,19% com PDFium e 61,11% com Ghostscript padrão. Com suavização no Ghostscript chegou a 50,00%. Assim, contar 3.625 traços não basta para garantir a densidade impressa. O [teste complementar com Inkscape](../classicos/resultados/testes/trama.json) também perdeu a faixa inteira a 1.200 ppi. A resolução em ppi é a do raster de teste, independente da configuração de gotas em dpi da impressora.

A [imposição temporária](plotter.json) conservou o conteúdo, os 800 módulos e os 290 pontos. A [prova A4 anterior](../../../R07/folhas/CAMP_HD_Ultra_Prova_Grafica_A4_R07.pdf) continua útil para medir os mesmos campos. A folha a alimentar no equipamento é a R08 integral.

## Controle de cor

Os [50 ensaios ICC](icc_resumo.csv) cobriram 14.500 comparações com cinco perfis genéricos. As tabelas cadeia_P01 e cadeia_P02 exploram conversões intermediárias. Nas [cinco conversões do Ghostscript](rotas_gs.json) os módulos do marcador permaneceram corretos, mas a conversão direta em CMYK mudou até 51 níveis de um canal da prévia. Preferir o PDF original e conferir a conversão para o perfil real da mídia uma única vez. Os [34 controles de Rochester](ciede2000.json) reproduziram as diferenças ΔE00 a quatro casas decimais.

A digitalização histórica de referência é RGB de 8 bits e não tem ICC. A [carta](carta_rgb.json) apresentou correlação de postos média de 0,98732 entre os canais de 264 campos coloridos e a arte na orientação direta. Só 18 das 24 medianas de cinza foram distintas. Nas [110 estações](faixas.json), as medianas do início das faixas branca e preta foram 200,51 e 303,86 mm, contra 200,25 e 303,75 mm no PDF. São estimativas feitas sobre uma digitalização anterior, com as deformações desse processo.

No [confronto adicional](comparar_rgb.json), os recortes de 8 × 7 polegadas do PDF e do TIFF passaram pelas mesmas rotinas em 200, 300, 400 e 600 ppi. A segunda passagem usa a primeira imagem com a matriz calculada. Ao supor sRGB e aplicar a conversão para RGB linear, a R08 concluiu as quatro resoluções com média ΔE76 de 1,532. O TIFF histórico chegou ao fim com médias entre 12,02 e 12,14. Sem conversão, a R08 parou na primeira detecção em todas as quatro. O TIFF parou na primeira detecção a 200 ppi e excedeu o limite de 20 nas outras três. Os dois arquivos têm origens diferentes. Esses valores não medem a qualidade relativa de duas impressões.

## Reprodução

Executar desta pasta com as dependências de R04 e R07. O primeiro comando aceita --cinza e --tiff para incluir referências históricas. Os perfis padrão estão em repetir.py e podem ser substituídos em conjunto por --icc. O leitor HTML requer Chromium e Playwright. Os dois últimos comandos precisam do TIFF original. A última comparação exige também a DLL x86.

```sh
python -B repetir.py novos
python -B checar_centros.py novos
R04=../../../R04
IT8=../../../R07/r06/r05/entradas/R220702.it8
PDF=../../CAMP_HD_Ultra_Full_Calibration_R08.pdf
python -B "$R04/validacao/cor00.py" "$IT8" "$PDF" --baixar-vetores
python -B "$R04/testes/carta.py" "$TIFF" "$IT8" "$PDF" --saida novos/carta_rgb.json
python -B comparar_rgb.py "$DLL" "$TIFF" novos/comparar_rgb.json
```
