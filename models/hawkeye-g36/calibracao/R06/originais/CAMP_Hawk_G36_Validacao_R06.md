# CAMP — Hawk-Eye G36 (HC68A) | revisão G01 e validação R06
23/12/2026 | DECISÃO: liberar provas de impressão e ensaios passivos; não liberar fabricação definitiva de substituto OEM.

## 1. Revisão do desenho
A HAWK-G01 R06 substitui a G01 R01 no kit experimental, não a folha OEM. Dimensões 1000 × 150 mm, campo nominal 914,4 mm. Os centros das novas três faixas A estão em X=42,8 e 957,2 mm, 13 barras em cada extremidade de cada faixa (78 barras ao todo). Barras e espaços de 0,5; 0,9144; 1,0 mm, centrados exatamente sobre cada limite, espelhados. A largura 0,9144 mm é hipótese diagnóstica derivada de 0,1% do campo, não especificação SWU do HC68A; não usar 6±1 SWU como meta do G36. Não se sabe a posição absoluta da folha OEM na área de leitura.

As duas escadas B contêm 16 barras cada, alturas de 1,5 a 3,75 mm, incremento 0,15 mm, amplitude 2,25 mm, base comum e espelhamento exato. As 8 barras correspondem à faixa de alturas de corte entre 2,55 e 2,70 mm acima da base no desenho; a altura OEM permanece desconhecida. O manual FSH/TSG/001 confirma 0,15 mm e 8 barras nas duas pontas para HC68A. Incluímos referências de medição de 100 mm em X e Y, duas colunas Y e faixa C de foco relativo em três posições. A, B e C são regiões independentes do protótipo, não um sinal simultâneo igual ao de fábrica.

F01, P01 e C01 foram preservadas da R01. A C01 é pesquisa de uniformidade, não alvo de cores IT8; não utilizar no Scanner Maintenance.

## 2. Ensaios efetivos
Reextração local dos instaladores 7.9.3 build 33937 e 7.9.6 build 44461, sem iniciar os executáveis. O CAB Microsoft externo foi lido com cabarchive; o CAB InstallShield interno com unshield. SHA-256 de cada Cam_Ajst.dll e INI em qa/installer_evidence.json. A emulação isolada x86 com Unicorn mapeia o PE original no endereço preferencial; nenhuma DLL, driver, firmware ou programa foi alterado. Não é execução completa do SCANtest em Windows.

| Grupo | Execuções | Resultado |
|---|---:|---|
| Verificação de cabeçalho nativa (0x10006120) | 44 | 44 resultados esperados; 30 referências genuínas aceitas, 8 PDFs rejeitados como CON, 6 controles |
| Separação RGB nativa (7.9.6 0x10015d05–0x10015d45, 7.9.3 -0x10) | 342 | 342 correspondências byte a byte |
| Detecção nativa de centro/largura de linha (7.9.6 0x10021320, 7.9.3 0x100213b0), sinais binários | 1.528 | 1.528 resultados esperados |
| Mesma rotina, sinais cinza originais e perturbações | 1.032 | 1.032 coincidiram com interpolação independente (erro < 1e-6 pixel) |
| **Total ensaios novos** | **2.946** | todos coincidiram com o oráculo local |
| Resolução INI original repetida R03 | 80 | concluídos |
| Caminho de erro na falta de .CON repetido R03 | 4 | retorna AL=0 em cada caso |
| **Total de execuções nativas R06** | **3.030** | não são digitalizações |
| Contagem independente das escadas no raster | 112 | 112 conforme previsto |
| Inspeção vetorial e dimensões | 4 PDFs | todos passaram nos critérios do script |

A rotina RGB foi exercitada com 30 referências dos instaladores (15 por build) e 312 perfis de rasterização das folhas (156 por build). A rotina de centro recebeu amostras da própria rasterização dos PDFs em 200, 600, 1200, 2400 dpi, limiar 128, modo cinza e canal verde RGB, e controles sem barras; a comparação binária é contra a posição e largura dos pixels já discretizados, não contra a impressão física. Nos ensaios adicionais usamos cinza do raster, convolução [0,2;0,6;0,2], ruído normal σ=8 em 255 e contraste reduzido entre 80 e 176; as janelas só são testadas quando há um par completo de transições. Ausência de barras ou aliasing não pode ser reinterpretada como aprovação. Perfil C01 uniforme não apresenta barra isolada; suas 40 negativas foram esperadas, e os 8 casos cinza com transições por perturbação não são medição de cor. O código do cabeçalho aceita a presença de [Oscilloscope] no trecho inicial, portanto não certifica nem a estrutura inteira nem a validade de um CON.

### Contagem do subpadrão B
Rasterização dos recortes reais do PDF, limiar 128, 7 alturas × 2 lados × 4 resoluções × 2 builds (contagem Python, não algoritmo completo do SCANtest). Em todos os quatro DPI e nos dois lados: 
| Altura acima da base (mm) | Barras |
|---:|---:|
| 1,425 | 16 |
| 1,575 | 15 |
| 2,025 | 12 |
| 2,625 | 8 |
| 3,225 | 4 |
| 3,675 | 1 |
| 3,825 | 0 |

O teste não prova a tolerância de posição em Y do detector físico; pitch de 200 dpi é 0,127 mm, comparável ao passo de 0,15 mm. Oito barras são uma contagem no nosso raster em corte nominal, não um alinhamento real.

## 3. Bloqueio de validação OEM
Ambos os INI originais resolvem o identificador 0x47 para G6C1W36_OpticalAdjustpattern.CON (MTF_Limit=20, MTF_MaxDiff_Limit=17, sem Stitch.dll), mas o arquivo continua ausente. O código neste caminho tenta abrir o arquivo em modo rb e retorna AL=0 quando fopen falha. As rotinas estudadas e seus endereços não são prova de aceitação no Teste 9, Teste 27 nem no Scanner Maintenance. Não houve cálculo do MTF OEM completo, ajuste físico da câmera, leitura do scanner ou gravação de parâmetros. Não substituir o CON por PDF, não renomear CON de outra câmera, não fabricar referência de fábrica sintética.

## 4. Liberação e sequência de produção
P01: aprovada para uma prova de impressão a 100%. F01 e G01 R06: arquivos digitais aptos para provas em tamanho integral após P01 passar. C01: apenas se houver objetivo de uniformidade tonal; não gastar com produção como folha de calibração automática. Nenhum alvo autorizado como equivalente OEM.
- Preferir 2400 dpi efetivos na impressão; ver R05 para quantização das barras finas. Usar mídia fosca, plana, sem emendas, sem laminado ou escalonamento automático. Não definir espessura definitiva enquanto a original/material não for conhecida. Checar compatibilidade física com scanner.
- Medir prova P01 com régua rastreável e microscópio: 100 mm ±0,10 mm e largura/espaço ±10% (metas CAMP, não OEM). Conferir barras de 0,1 e 0,15 mm, passo da escada.
- Para a G01 física, medir 914,4 mm entre centros, 100 mm em X e nas duas colunas Y, e posições/larguras dos padrões nas bordas e os 0,15 mm dos degraus. Meta inicial de pesquisa para 914,4 mm ±0,25 mm, para 100 mm ±0,10 mm; não são limites OEM. Medir planicidade e repetibilidade; não ajustar câmera para corrigir erro de gráfica.
- Digitalizar três vezes a 200 dpi, TIFF, sem realce ou binarização, após reconhecimento do scanner e aquecimento conforme manual. Guardar TIFFs e medidas rastreáveis. Não confiar na faixa 5 lp/mm como métrica de foco a 200 dpi (Nyquist 3,94 lp/mm); usar bandas abaixo do limite e comparar canais. SCANtest Teste 1 e visualização não destrutiva do Teste 9 somente se o software permitir; não acionar gravação/ajuste. Parar se faltar referência.
- Somente depois de validação física e referência adequada, liberar produção definitiva ou calibração.

## 5. Reprodução
Com Python moderno (não XP): reportlab, fitz/PyMuPDF, numpy, pefile, unicorn; usar pastas de extração nomeadas SCANtest793-33937/inner e SCANtest796-44461/inner, cada uma com TargetDir/Cam_Ajst.dll e SCANtst6.ini e referências originais. source/build_g01.py gera G01. source/native_and_geometry.py recebe raiz de extração e produz CSV. source/emulate.py e missing_ref.py recebem raiz e caminho de JSON. Nenhum binário proprietário novo ou CON sintético está neste ZIP. As folhas, CSVs, JSON e fontes são incluídos para revisão. R01 G01 fica preservada no kit anterior.

Fontes: FSH/TSG/001, 10/07/2006, seção 3.2.5 e figuras 3-9/10, https://manualzilla.com/doc/7248806/fsh-tsg-001-prepared-by ; suporte oficial https://contex.com/support/hawkeye/ ; kit e auditorias CAMP R01–R05.
