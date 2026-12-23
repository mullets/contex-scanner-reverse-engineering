# R08 com seta · Verificações clássicas do PDF

As 27 rotinas distintas terminaram sem erro de execução. Isso inclui controles deliberadamente negativos e condições que perderam dados. Nenhuma dessas rotinas abre o WIDEsystem ou o scanner. Os arquivos em [resultados](resultados) registram os testes, incluindo valores fora da faixa nominal.

## Página final e suas renderizações

- [Estrutura e marcador](resultados/testes/resultado.txt) — 1.105 × 593 mm, 288 referências Lab e centros, mais branco e preto. Os 800 módulos coincidiram a 150, 200, 300 e 600 ppi. A distância de 1.000 mm na régua resultou em 999,998 mm no raster de 600 ppi.
- [Página inteira](resultados/testes/motores.json) — MuPDF, PDFium, Poppler, Ghostscript e Inkscape via importação de PDF com Poppler, a 100, 200 e 300 ppi. Em todas as 15 imagens, 800 módulos corretos e cinzas ordenados. A interseção dividida pela união entre a seta escura e o polígono nominal variou de 0,951 a 1. A máscara usa o eixo x = 552,5 mm, ponta a 3 mm e base a 22 mm do topo. O programa procura pixels com média RGB menor que 128. A medida descreve o desenho renderizado, sem indicar reconhecimento da seta pelo scanner.
- [Trama](resultados/testes/trama.json) — a 600 ppi os cinco caminhos mantiveram 3.625 linhas nos limiares 96, 128 e 160. A 1.200 ppi, na faixa inteira de 1.105 × 4 mm, o PDFium contou 2.223 e o Inkscape via PDF contou zero. Os outros três mantiveram 3.625. Ao [separar em duas janelas](resultados/testes/setores_1200.json), todos somaram 3.625. Conferir a saída do RIP antes de imprimir.
- [Localização](resultados/validacao/localizador.json) — em 966 casos, o localizador acertou os 82 positivos (81 do PDF e recortes, um da digitalização original a 600 ppi), recusou os 827 negativos e encontrou a matriz exata em 44 de 57 condições exploratórias. A [leitura de recortes](resultados/testes/marcador_resumo.json) teve 107 retornos 0, 64 retornos 1 e oito retornos 2 em 179 variações. Os controles de inversão de bits são independentes.
- [Janela hipotética de 914 mm](resultados/validacao/janela.json) — no recorte central sem giro ou a 180°, sobraram 196 campos inteiros e perdeu-se o marcador. Com giro de 90° ou 270°, ficaram 288 e a matriz exata. Este teste geométrico não define o sentido de alimentação do assistente ou a largura interna do perfil ToW42.
- [Leitores HTML](resultados/estresse/leitor/resumo_leitor.json) — os sufixos R04 e R04B identificam os leitores. Ambos receberam o marcador da R08 a 508 ppi. O R04B localizou os 1.440 riscos simulados, nenhuma das 120 manchas de 0,15 mm e 100 das 120 manchas de 0,30 mm. Os arquivos digitalizacao_* medem a referência histórica.
- A [bobina temporária](resultados/estresse/geometria/bobina_temporaria.json) preservou o conteúdo da página e os pontos amostrados. O [A4 temporário](resultados/testes/prova_a4_temporaria.json) reproduziu 288 campos e 800 módulos. Esses ensaios usaram os recortes e a imposição da R04 sobre o PDF da R08, em arquivos temporários.

## Simulações e referências

A trama extraída da R08 alimentou 65.856 leituras simuladas e uma segunda grade de controle. A ferramenta de [abertura](resultados/estresse/cor/resumo.json) avaliou 17.083.872 combinações de campo, escala, deslocamento e diâmetro. Os 8.424 cenários de geometria da bobina, os 1.200 da calculadora HTML, as trocas de bits e as 290 comparações com Little CMS são controles de modelos ou leitores. O cabeçalho é um ensaio histórico sobre a matriz de referência. A hipótese da soma de bits foi posteriormente descartada na investigação da R05.

A comparação geométrica usou o mapa de intensidade da digitalização original. O [zigue-zague](resultados/validacao/zigue.json) teve 219 pares comparáveis e erro absoluto mediano do período de 0,003585 mm a 1.200 ppi. Os arquivos foto.json e fonte/metrologia descrevem apenas fotografias históricas. As fotos, o mapa e o TIFF privado ficam fora deste diretório. O leitor e o localizador também reconheceram a matriz completa do TIFF original de 26.322 × 13.992 pixels, sem divergências. As comparações RGB da [carta](../impressao/carta_rgb.json) e das [faixas](../impressao/faixas.json) estão em impressao. O controle numérico de ΔE00 usou 290 pares com Little CMS. O [controle de Rochester](../impressao/ciede2000.json) confirmou os 34 pares a quatro casas decimais. A R08 não tem SVG. No caminho Inkscape foi importado o PDF real.

## Repetir

Usar Python 3.12 em Linux, as dependências de R04/requirements.txt, Playwright Python, Chromium, Little CMS, Poppler, Ghostscript, Inkscape e as fontes Liberation. O programa procura o ZIP R04B em pacotes e a folha no diretório R08. O argumento --base também aceita uma pasta R04 completa com estresse e R220702.it8. A pasta de saída deve ser nova. O processamento edita apenas cópias temporárias dos scripts antigos.

```sh
python -B repetir.py --saida nova_rodada
```

Defina CHROMIUM com o caminho do executável se necessário. Para repetir os controles privados, adicione --referencia intensidades.bin, --tiff original.tif e --fotos geral.webp detalhe.webp. O parâmetro opcional --vetores ciede2000testdata.txt acrescenta o teste de Rochester se o arquivo estiver disponível. O mapa privado de 26.322 × 13.992 amostras é o descrito em testes/geometria.py. Sem essas opções, os confrontos externos são omitidos. Os arquivos estado_*.json separam os grupos executados. O grupo extra repetiu os três ensaios de renderização incluindo Inkscape e é o que consta nas tabelas finais. A execução padrão já usa os cinco caminhos.
