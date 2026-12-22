# Contex HD Ultra i3650s · Full Calibration R04

**CAMP · 22 de dezembro de 2026 · Prova experimental em escala real**

[PDF para a gráfica](CAMP_HD_Ultra_Full_Calibration_R04.pdf) · [Prévia SVG](CAMP_HD_Ultra_Full_Calibration_R04.svg) · [Ensaios digitais](testes/resultado.txt) · [Centros para medição](dados/posicoes.csv)

A R04 reconstrói a frente da folha **6779G014** do HD Ultra, família RA67G. O arquivo contém as referências Lab do lote IT8 **R220702** e o marcador da folha **Batch 180119**. O código comercial de reposição listado para o i3650s é **6798G016**, vendido como folha de 42″. A indicação de 42″ na peça também aparece no catálogo do modelo de 36″.

> **Ainda falta a prova física.** Uma impressora pode produzir um marcador legível e cores incorretas. Uma calibração com esse erro pode comprometer a reprodução de todo o acervo. Antes de usar o WIDEsystem, valide o impresso e confirme que consegue recuperar a calibração anterior. Sem uma forma de restauração, limite o ensaio à digitalização comum.

## O que mudou na R04

[Relatório de quatro páginas](testes/CAMP_HD_Ultra_Ensaios_R04.pdf) · [Prova A4](testes/CAMP_HD_Ultra_Prova_Grafica_A4_R04.pdf) · [Plotter de 24 polegadas](inspecao/CAMP_HD_Ultra_Plotter_24_R04.pdf) · [Leitor de fotos](inspecao/CAMP_HD_Ultra_Leitor_R04.html) · [Instruções e testes](inspecao/README.md)

A R04 corrige a [moldura e a escala de cinzas](inspecao/alvos.md). A altura útil da escala passou de 12,54 para 13,04 mm na renderização a 600 ppi. No TIFF ela mede 12,99 mm. Os 288 valores de referência da carta continuam iguais. Corrigimos também os blocos de mapeamento das fontes que geravam avisos ao regravar o PDF.

Para bobina de 24 polegadas, a segunda versão contém a mesma folha girada, quatro réguas no descarte e marcas de corte. Escolha apenas um dos PDFs de formato grande. No arquivo de bobina, remova as quatro margens depois da medição. Guarde as réguas para conferir a tiragem. A versão A4 serve para testar os materiais e o processamento da gráfica.

O [teste de impressão digital](inspecao/rip.md) identificou um corte da trama no PDFium ensaiado acima de 735 ppi. Os [testes ICC](inspecao/ICC.md) e as [cinco regravações](inspecao/ROTAS.md) explicam por que é importante manter a cor em Lab até o RIP e conferir o tamanho real mesmo com um marcador legível. A [medição em 110 posições](inspecao/faixas.md) levou à manutenção das duas faixas contínuas de 90 mm. [Repetição da bateria básica](testes/repeticao.json).

### Geometria mantida da R03

A R03 corrige o zigue-zague inferior. O período vertical passa de 8,33 para **8,20 mm**. Nas 219 células comparáveis, o erro absoluto mediano do período em relação ao TIFF caiu de **0,1320 para 0,0036 mm** no PDF renderizado a 1.200 ppi. Esses valores são digitais. O tamanho da folha, a carta, o marcador e as referências de branco e preto foram mantidos.

A [análise adicional](validacao/README.md) inclui 966 ensaios do [localizador automático](validacao/localizador.md), 900 cenários de descontinuidade, simulação da janela de leitura, [avaliação de cor por ΔE00](validacao/COR.md) e uma hipótese sobre o campo 0x0029. Os [11 resultados adicionais](validacao/repeticao_complementar.json) coincidiram na repetição dos ensaios. A mesma verificação reproduziu os 12 arquivos da bateria básica em uma execução separada.

### Traços mantidos desde a R02

O ajuste da posição dos traços reduziu o desvio horizontal absoluto mediano em 110 pontos da régua. Nas diagonais, passou de **0,331 para 0,024 mm**. Na trama vertical, de **0,077 para 0,012 mm**. A R02 já limitava as pontas das diagonais à faixa correta e incorporava as duas fontes ao PDF. Na borda, o recorte nominal exclui duas marcas curtas, uma barra de zigue-zague e três linhas verticais em relação ao TIFF mais largo. As marcas entre 10 e 1.100 mm estão completas. [Dados R01](testes/geometria_R01.json) · [Dados R04](testes/geometria.json)

| Ensaio | Resultado digital |
|---|---|
| [Carta](testes/carta.json) | 288 valores Lab e centros conferidos com a tabela e o desenho. O TIFF só distingue 18 cinzas. O PDF traz os 24 da tabela. |
| [Marcador](testes/marcador.md) | 800 módulos iguais ao TIFF. O leitor da CAMP identificou as 800 inversões individuais e foram comparados os 319.600 pares possíveis na matriz. |
| [Simulações](testes/marcador_ensaios.csv) | 12 resoluções limpas exatas. Entre 179 cenários, incluindo defeitos deliberados, houve 107 leituras exatas, 64 divergências e 8 rejeições. Isso não estima a taxa de sucesso no scanner. |
| [Trama](testes/trama.json) | As 3.625 linhas aparecem nos cinco programas a 600 ppi. A 1.200 ppi na largura total, dois deles perderam linhas. Os [recortes independentes](testes/setores_1200.json) recuperaram todas. |
| [Controles](testes/controles.json) | 30 verificações do PDF, da entrada de cor, da identificação de lote e da matriz. O PDF, o SVG e as posições foram regenerados de forma idêntica e os 12 resultados arquivados coincidiram na repetição. |

**Primeiro imprima a prova A4 a 100%** com a mesma tinta, papel, perfil e processamento previstos para a folha grande. Confira a régua de 100 mm, o marcador e os campos de cor. A A4 não serve para o procedimento de calibração. Dê preferência ao PDF vetorial. Se o processamento exigir rasterização, os ensaios indicam 600 ppi.

## Impressão e controle

1. Use o **PDF a 100%**, uma página de **1.105 × 593 mm**, sem ajuste, mosaico, expansão sem bordas ou correção fotográfica automática. Imprima em uma peça sobre mídia maior e refile nas dimensões da página. A rotação de 90° só é aceitável se o RIP mantiver a escala em ambos os eixos.
2. A referência física foi descrita em papel fotográfico semibrilho. Use um conjunto de impressora, tinta e papel com perfil ICC medido. Preserve Lab D50 no RIP, faça uma única conversão de cor para a saída e verifique se o papel permite reproduzir o branco. A prévia SVG usa sRGB, com recorte de cores fora da gama.
3. Confira **1.000 mm** entre as marcas **10 e 110** da régua. Confira também **60 × 30 mm** nas bordas externas do marcador e **90 mm** de altura na faixa escura. Verifique as linhas verticais com lupa. Se houver falhas ou uniões, ajuste a impressão. No verso, marque o centro da borda superior a **552,5 mm** de cada lateral. A borda superior é a que fica junto à carta e ao marcador.
4. Após estabilizar a impressão, meça os 288 campos com espectrofotômetro, em Lab D50, observador de 2° e fundo branco, com abertura menor que o campo. Use os [centros em mm](dados/posicoes.csv) a partir do canto superior esquerdo. Meça também as duas faixas em vários pontos ao longo da largura. Registre a variação espacial em separado. Compare cada série com os alvos W e B.
5. Verifique o impresso com uma captura de controle. A [ficha técnica](https://franzrepro.com/wp-content/uploads/2023/01/Contex-Datasheet_HDultra-ENG-1-1.pdf#page=2) distingue a largura de mídia de 1.120 mm da leitura comum de 914 mm. Uma janela central de 914 mm conserva apenas 196 campos completos e 36 das 40 colunas do marcador na simulação. Para inspecionar a frente inteira em leitura comum, simule ou teste primeiro a entrada pela borda de 593 mm com avanço de 1.105 mm. A rotação é exclusiva dessa inspeção. Para observar a continuidade entre câmeras, capture também a região central na orientação original. **Mantenha a folha em escala real.** O ensaio de recorte não determina a área que o assistente de manutenção usa.
6. O [manual do HD Ultra, p. 45](https://contex.com/wp-content/uploads/2018/06/UG_HD_Ultra-2.pdf#page=45) indica a face impressa para cima e a seta centralizada. O relato que acompanhou a referência indicou a face para baixo. Confira a orientação no assistente instalado no equipamento antes da alimentação. Se a instrução divergir, interrompa para esclarecer. A leitura pelo software da CAMP é independente da aceitação pelo WIDEsystem.

## Como as medidas foram escolhidas

| Elemento | Valor adotado na prova | Evidência e limites |
|---|---|---|
| Formato | 1.105 × 593 mm | RELATO de duas medições físicas, a segunda com 1.104,9 × 593,7 mm. |
| Tamanho do arquivo de referência | 26.322 × 13.992 px a 600 ppi | MEDIDO. A área de digitalização equivale a 1.114,3 × 592,3 mm e inclui sobras. A régua interna serviu para corrigir o passo horizontal. |
| Carta de cor | 22 × 12 campos de 6,5 mm e 24 cinzas | MEDIDO. Posição inicial de A1 em x 51,75 e y 69,75 mm. Fundo, tipografia e traços periféricos aproximados. |
| Marcador | 40 × 20 módulos de 1,5 mm | MEDIDO. Canto superior esquerdo adotado em x 955,5 e y 64,5 mm. |
| Branco W e preto B | y 200,25 e 303,75 mm, altura 90 mm | MEDIDO no centro e arredondado. As duas faixas recebem os valores Lab da legenda como hipótese de reprodução. |
| Trama vertical | y 416,50 mm, altura 25,4 mm | MEDIDO. O ajuste à régua resulta em passo de aproximadamente 0,30483 mm. Adotados 0,3048 mm e 50% de cobertura nominal. |
| Régua | Divisões de 1 mm, números a cada 10 mm | MEDIDO. Marcas longas de 5 mm e curtas de 2 mm. |
| Diagonais | y 465,80 mm, altura 20 mm | MEDIDO. Passo perpendicular de 1,999 mm, adotados 2 mm a 45°. |
| Zigue-zague | y 496,75 mm, células a cada 5 mm | MEDIDO. Três ciclos de 8,20 mm, com alternância entre células. Primeiro vértice teórico a 0,14 mm da origem vertical das barras. |

Os dados de [medição das fotos](dados/medidas.json) descrevem os enquadramentos, incluindo margens. O [ajuste da régua](dados/regua.csv) usa 110 marcas na vista geral e 16 no detalhe. A dispersão residual do detalhe é de cerca de 0,022 mm. Esse número descreve o ajuste à imagem e não define a tolerância da peça. O desenho retifica a inclinação e arredonda as dimensões. A ordem de precisão do arquivo vetorial supera a das observações.

## Como se identifica esta folha

A [matriz](dados/marcador.txt) tem 267 módulos pretos e 533 brancos. O TIFF e a vista geral resultaram nos mesmos 800 módulos. As duas primeiras e as duas últimas linhas são barras inteiras. As 16 linhas centrais se dividem em metades de 20 bits. Em cada metade, a hipótese de 16 bits de dados e quatro de controle reproduz os [32 campos](dados/campos.csv) com a regra `max(0, quantidade_de_uns - 1)`. O controle não detecta toda alteração possível.

| Campo | Leitura | Rótulo |
|---|---|---|
| Versão | 7 | FATO, confirmado na legenda. |
| Identificador da carta IT8 | R220702 | FATO, oito caracteres à direita incluindo o espaço final. |
| Batch da folha | 180119 | FATO, seis dígitos ASCII à esquerda. |
| Branco W em L*, a*, b* | 95,4 / −0,5 / 2,3 | FATO, uma casa decimal impressa. |
| Preto B em L*, a*, b* | 24,0 / 0,0 / −0,8 | FATO, a legenda preserva o sinal de −0,0. |
| Campo 0x0029 | 41 em decimal | HIPÓTESE. Coincide com o total de bits ativos nos sete campos de dados anteriores. Função por confirmar em outra folha. |

DEDUÇÃO. Para os seis valores Lab, o leitor toma o bit mais alto como sinal, os sete seguintes como parte inteira e o último byte dividido por 255 como fração. Os divisores de 250 a 255 reproduzem a legenda arredondada. Veja o [teste do cabeçalho](validacao/cabecalho.json). A implementação interna do fabricante permanece desconhecida.

As referências são médias do lote de julho de 2022, em papel FUJICOLOR Crystal Archive DP II. O PDF usa os valores da tabela para A1 a L22 e GS0 a GS23. Uma fotografia da carta não fornece essas medições. Não misture o marcador desta folha com tabelas de outros lotes. Para uso colorimétrico de produção, prefira uma folha original com sua tabela correspondente.

## Reprodução e ensaios

Use Python 3.12 no diretório desta pasta. Por padrão os comandos abaixo leem a tabela pública da Contex em memória e conferem seu SHA-256. Para uso local, troque `--baixar` pelo caminho do arquivo `R220702.it8`, conservando os bytes originais.

```sh
python -m pip install -r requirements.txt
python fonte/folha.py --baixar
python testes/verificar.py --baixar
python fonte/prova_a4.py
```

Para refazer a bateria, use Linux com Ghostscript, Poppler (pdftoppm), Inkscape, libtiff e as fontes Liberation Sans Regular e Bold e Liberation Mono Regular. Se necessário, defina `CAMP_FONT_DIR` com a pasta dos arquivos TTF. O ambiente de referência usa `/usr/share/fonts/truetype/liberation`. Obtenha a [tabela original](https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/it8files/R220702.it8) para a execução local. Use uma pasta de saída inexistente.

```sh
python -B testes/executar.py R220702.it8 --saida nova_verificacao
```

Quem tiver o TIFF original pode acrescentar `--tiff referencia.tif` para repetir também as comparações com a digitalização. A versão sem TIFF omite as comparações que dependem dele. Mudanças nas fontes, nas bibliotecas ou nos programas de renderização podem alterar a comparação byte a byte. O [manifesto](SHA256SUMS) registra os arquivos públicos da revisão.

A [verificação](testes/verificar.py) confere a página, as 288 amostras, as faixas, a régua e a trama. Também lê o marcador em quatro resoluções, altera um bit como controle negativo e testa o cálculo de diferença de cor com leituras simuladas. Os [resultados](testes/resultado.txt) registram o ensaio digital desta revisão. Nenhum teste gravou parâmetros em um scanner.

Para localizar a matriz sem coordenadas, use o [leitor automático](validacao/localizador.md). A opção de TIFF grande é exclusiva de arquivos próprios e confiáveis.

```sh
python -B validacao/localizar.py prova.tif --prova-grande
python -B validacao/repetir.py R220702.it8 --saida novos_testes
```

Para usar o leitor manual, recorte apenas o marcador, incluindo as duas barras externas. Alternativamente, indique os limites em pixels com `--roi x0 y0 x1 y1`. A opção `--folha-600` é exclusiva do enquadramento original. O script de metrologia das fotos espera a vista geral de 1.536 × 709 e o detalhe de 709 × 1.536 px nos enquadramentos estudados. As imagens originais permanecem privadas.

```sh
python fonte/ler_folha.py marcador_recortado.tif
python fonte/ler_folha.py referencia.tif --folha-600
python fonte/medir.py geral.webp detalhe.webp medidas_locais
```

Para avaliar a impressão, preencha uma cópia de [medicao_modelo.csv](dados/medicao_modelo.csv) com leituras reais e ponto decimal. O utilitário calcula ΔE76 por campo e separa W e B do resumo da carta. O fabricante não forneceu uma tolerância neste estudo. O relatório quantifica os desvios e não certifica o impresso.

```sh
python fonte/conferir_cor.py R220702.it8 leituras.csv > desvios.csv
```

## Referências públicas

- [Contex · arquivos IT8](https://contex.com/support/it8-data-files/) e [tabela de referência R220702](https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/it8files/R220702.it8)
- [Contex · suporte do HD Ultra](https://contex.com/support/hd-ultra-2/)
- [Optimized Imaging · peças do HD Ultra i3650s](https://optimizedimaging.com/product.php?serial=Contex-HD-Ultra-i3650s-wideformat-scanners)

Estudo independente da CAMP. A prova não tem homologação da Contex. Os arquivos públicos excluem as fotos de referência, o TIFF e dados de identificação da máquina.
