# CAMP — reconstrução experimental do CON e teste de carregamento SCANtest R07
23/12/2026 | Hawk-Eye G36 (HC68A) | exclusivamente laboratório

## Resultado
A referência original G6C1W36_OpticalAdjustpattern.CON continua ausente. Construímos cinco arquivos experimentais com a estrutura dos CON genuínos, preservando identificações LAB e sem o nome OEM, e 23 perfis adicionais temporários derivados das folhas. O mais promissor na simulação foi LAB_G02_N7500.con, com 7.500 tripletos RGB, 22.500 bytes de sinal e cabeçalho com DataPointer calculado. Não é arquivo OEM, não instalar no SCANtest físico nem usar para gravar parâmetros; nenhum scanner ou firmware foi acessado.

## Evidência de formato e hipóteses
Foram examinadas 15 referências em cada instalador. Formato: cabeçalho textual [Oscilloscope], DataPointer com deslocamento em bytes até os dados, Width e CameraAPix em bytes, payload em tripletos RGB de 8 bits. A referência G6C1W25_OpticalAdjustpattern.CON é monocâmera geração 6 (Cougar 25+, 10.680 tripletos, 32.040 bytes). G6C2W36_OpticalAdjustmentPattern.con é geração 6 e nominal 36", mas duas câmeras, 7.500 tripletos por câmera. O folheto G36 informa CCD único de quatro linhas e 30.000 elementos; 7.500 por linha é inferência plausível, enquanto 36" a 200 dpi = 7.200 amostras ativas. Não sabemos a contagem real do Teste 9 nem a área de overscan.

O cabeçalho experimental conserva chaves e formato do 25" original, mas declara uma câmera, geração 6, largura 43.200 unidades de 1/1200", contagem em bytes coerente com o payload, modelo CAMP LAB HC68A, dados de firmware zerados e CenterLines hipotéticos (centro N/2, demais 0). A resposta tonal foi aproximada com percentis 1/99 dos canais do sinal 25" original. Uma variante inverte a polaridade; outra apenas reamostra horizontalmente o sinal 25" para 7.500 pixels, controle comparativo sem validade geométrica para o G36. As imagens das folhas foram rasterizadas a 2400 dpi; simulamos a integração de abertura de cada pixel com 16 subamostras na largura. P01 A4 é artificialmente centralizada sobre branco até a largura de ensaio, não um alvo integral.

## Nova folha G02 R07
1000 × 150 mm, campo nominal de 914,4 mm. Complementar à G01 R06, não sua substituição: A/B/C atravessados ao mesmo tempo por Y=75 mm. A usa 13 barras de 0,9144 mm de cada lado centradas sobre limites nominais; B contém 16 degraus de 0,15 mm em cada lado, base Y=72,375 mm, oito barras na interseção Y=75; C contém faixas de 0,3333, 0,4 e 0,5 mm. Marca de linha de referência exclusivamente nas margens. A disposição e dimensão SWU OEM seguem desconhecidas e não se afirma correspondência à folha 6879A107R01. As outras quatro folhas foram preservadas; C01 não é referência IT8.

## Execução do carregador original
Usamos Unicorn x86 e as duas Cam_Ajst.dll dos instaladores OEM 7.9.3/33937 e 7.9.6/44461. A execução inicia após a seleção INI no trecho de 0x100159af (7.9.6) ou -0x10 (7.9.3), passa pelo teste de cabeçalho, leitura do deslocamento, CameraCount, CameraAPix, cálculo de fronteiras, tamanho e separação RG(B), e termina antes do epílogo. Simulamos chamadas CRT de arquivos, alocação, destruição, CString/CRT e interface gráfica. As alocações de laboratório são zeradas, com pequenas margens, para evitar leituras de lixo; isso não reproduz todos os comportamentos reais do heap Windows. A função de exibição é interceptada, não desenha UI. Comparamos dados dos três buffers RGB e o buffer verde encaminhado à exibição byte a byte ao payload original. Não se trata de rodar o Teste 9 inteiro.

| Casos | Quantidade | Resultado |
|---|---:|---|
| Referências genuínas de outros modelos | 30 | 30 carregadas, RGB idênticos |
| Perfis sintéticos (5 LAB + 23 temporários) × 2 builds | 56 | 56 carregados, RGB idênticos, AL=1 |
| PDFs crus oferecidos ao carregador | 10 | 10 sem perfil/sem handoff, AL=1 |
| Mutações de cabeçalho × 2 | 14 | 10 carregam RGB, 2 corrompem a separação, 2 não exibem perfil; AL=1 nos 14 |
| Referência ausente | 2 | AL=0 e erro de arquivo ausente |
| Total | 112 | todos completaram o trecho, 96 perfis com os três buffers exatos |
| Detecção de centro/largura G02 pela rotina nativa | 3.098 | 3.098 coincidiram com oráculo de interpolação por limiar |

O retorno AL=1 não significa aceitação: até os PDFs crus retornam 1 sem exibir perfil. Os controles de geração, largura em polegadas, campo Width e contagem de câmera incorretos podem carregar. A mutação CameraAPix=21000 carrega o sinal integral, mas muda a fronteira interna de 7500 para 7000; omitindo CameraAPix houve aviso de informação ausente e sinal diferente. Isso indica que o carregador não é verificador metrológico de modelo ou de alvo. Não foi alcançado um cálculo MTF completo, comparação real das cores, ação do assistente ou calibração do G36.

## Comparação das 3 hipóteses G02 (por build, mesmos resultados nas duas versões)
| Perfil | Barras A E/D | B E/D | C1/C2/C3 | Zonas corretas |
|---|---|---|---|---|
| N7200 | 7/7 | 8/8 | 195/162/130 | 5/7, bordas A cortadas |
| N7500 | 13/13 | 8/8 | 195/162/130 | 7/7 |
| N10680 | 13/13 | 8/8 | 194/162/130 | 6/7, uma barra C1 não contada |

A contagem foi obtida por limiar 128 sobre o sinal sintético; para cada barra completa selecionada, executou-se a rotina original de detecção de centro, em 7.9.6 0x10021320 e 7.9.3 0x100213b0. 3.098/3.098 correspondem ao cálculo independente de interpolação dos cruzamentos no raster, não a uma medição de scanner. Erro geométrico máximo dos centros B contra vetor do G02: 0,01219 mm, em todas as hipóteses simuladas. O N7500 apresenta melhor contagem para nosso próprio desenho, não prova que o G36 fornece 7.500 pixels. O N10680 usou a mesma extensão de 952,5 mm e pitch ajustado, hipótese comparativa. 36/42 verificações de contagem coincidiram com número integral esperado nas 3 hipóteses; o N7500 acertou 14/14.

## Uso recomendado
Próximo passo: coletar um perfil verdadeiro do Teste 9 em XP, sem gravar alterações, com folha protótipo após prova gráfica aprovada. O perfil real deve revelar N, cor/ganho, polaridade, overscan, disposição e escala. Se a referência ausente bloquear leitura, coletar TIFFs em 200 dpi e SCANdump somente pelos modos de leitura permitidos, ou aguardar arquivo OEM. Não copiar LAB para pasta do SCANtest, não substituir CON, não executar ajustes automáticos; C01 não calibra cor. As condições de impressão R05/R06 (2400 dpi efetivos, escala 100%, medição rastreável, mídia plana e fosca) continuam válidas. Apenas provas experimentais, não produção definitiva OEM.

## Arquivos
- folhas/: PDFs vetoriais G01, G02, F01, P01, C01. Prévia PNG é apenas visualização reduzida.
- LAB_NAO_INSTALAR/: cinco arquivos CON experimentais, nomes explicitamente distintos do OEM.
- qa/: CSV dos layouts e perfis de R07, rastros JSON de emulação do carregador, contagens e resultados de cada centro.
- source/: construção do G02, perfis, teste do carregador e teste geométrico. Não contém executáveis OEM. A reprodução requer Python moderno com numpy, PyMuPDF, reportlab, Pillow, pefile, Unicorn e as extrações originais dos instaladores (estrutura R06). 
  1. python build_g02.py
  2. python build_profiles.py EXTRACTED_ROOT DELIVER TEST_CORPUS
  3. python loader_lab.py EXTRACTED_ROOT DELIVER TEST_CORPUS
  4. python test_g02_geometry.py EXTRACTED_ROOT DELIVER
  5. python preview.py
Os 23 perfis QA temporários são gerados pelo passo 2; não há necessidade de instalá-los ou reenviá-los. Os caminhos devem ser absolutos ou relativos ao ambiente moderno, não ao Windows XP.

## Fontes
https://www.cadservices.co.uk/moreinfo/contex-hawk-eye-g36-flyer.pdf
https://manualzilla.com/doc/7248806/fsh-tsg-001-prepared-by
https://contex.com/support/hawkeye/
Instaladores OEM já obtidos R01; auditorias CAMP R03, R04, R05 e R06.
