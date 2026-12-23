# CAMP — Hawk-Eye G36 — validação digital das folhas R01 (R05)
23/12/2026 | HC68A / VIDAR Nova 36e

## Parecer
Quatro PDFs originais R01 foram abertos, medidos diretamente em seus objetos vetoriais, renderizados e inspecionados visualmente. Todos têm uma página, nenhuma imagem raster incorporada, nenhum texto ou caminho vetorial fora da página. Não houve teste físico, impressão ou comunicação com o scanner. Não alteramos as folhas, o SCANtest ou equipamento.

| Folha | Dimensões medidas (mm) | Uso liberado condicionalmente | Equivalência OEM |
|---|---|---|---|
| P01 | 209,999994 × 297,000002 | Prova de gráfica, após medir impressão | Não aplicável |
| F01 | 1020,000186 × 159,999999 | Pesquisa de foco por digitalização comum, após medir | Parcial, não certificada |
| G01 | 1000,000115 × 150,000017 | Medição independente de escala e simetria, após medir | Reprovada como substituta do alvo óptico |
| C01 | 1066,800000 × 219,999987 | Pesquisa de uniformidade tonal | Reprovada para Scanner Maintenance |

Todas as larguras integrais ficam abaixo do máximo nominal de mídia de 1117,6 mm (44"), distinto da largura de captura de 914,4 mm. Isso não certifica material, espessura, planicidade ou transporte.

## Resultados da inspeção geométrica
- F01: 4.572 barras de 0,10 mm, 3.048 de 0,15 mm, 1.371 de 1/3 mm, 1.143 de 0,40 mm (10.134 barras). Erro de largura dos retângulos <= 0,000034 mm; erro de espaçamento <= 0,000351 mm, incluindo precisão numérica da leitura PDF.
- P01: 2.258 barras nos sete grupos; 32 degraus em duas sequências. Erro de largura dos grupos <= 0,000005 mm; erro de espaçamento <= 0,000041 mm.
- G01: distância vetorial entre marcas: 914,400070 mm. Duas escadas de 16 barras cada, 15 incrementos de 0,15 mm; amplitude 2,25 mm. Erro máximo nos incrementos 0,000012 mm. As duas escadas têm a mesma linha de base, a 26 mm da borda de baixo. O perfil de oito barras surge idealmente para uma interseção a 2,55–2,70 mm acima dessa linha de base; esta é a geometria do protótipo, não a posição OEM.
- G01: barras de sub-padrão A começam 6 mm para dentro do limite esquerdo e terminam aproximadamente 9,25–10 mm antes do direito, dependendo da faixa; não atravessam as bordas nominais do campo. A posição das barras, largura SWU, orientação e distância à borda de alimentação da peça original não estão confirmadas. Não interpretar as contagens do Teste 9 como equivalentes às OEM. A tabela de 6 ± 1 SWU do manual nomeia HA68A e HB68A, não HC68A.
- Réguas horizontais: 100,000020 mm nas duas P01, 100,000141 na F01, 99,999839 na G01, 99,999968 na C01 (valores digitais, não medições do papel). Uma régua horizontal não valida a escala no eixo Y.
- C01: cinco níveis RGB nominais sem referência espectral/reflectância; espaço IT8 não contém alvo. Não serve para calibrar cores.

## Comparação com a documentação técnica
FSH/TSG/001 (10/07/2006), secções 3.2.3–3.2.5 e figuras 3-9, 3-10: para HC68A, subpadrão B do 6879A107 confirma 16 barras, incrementos de 0,15 mm, amplitude 2,25 mm e objetivo de oito barras nas duas extremidades. O manual dá 0,10 mm/5 lp/mm, 0,15 mm/3,33 lp/mm e 0,40 mm/1,5 lp/mm para a folha de foco 6779D216. Há uma inconsistência: 0,40 mm preto + 0,40 mm branco = 1,25 pares/mm; 1,5 pares/mm exigiria 0,333333 mm. A F01 cobre ambas hipóteses sem escolher uma como original.

## Rasterização experimental (não é impressão)
PyMuPDF, escala física 600, 1200 e 2400 dpi; recorte 30 x 1 mm interno a cada banda da F01; perfil horizontal mediano, limiar de luminância 128, excluindo corridas cortadas pelas bordas. Maior erro relativo de largura negra discretizada dentro do recorte:

| DPI | 0,10 mm | 0,15 mm | 0,333 mm | 0,40 mm |
|---:|---:|---:|---:|---:|
| 600 | 27,0% | 15,3% | 11,1% | 5,8% |
| 1200 | 15,3% | 12,9% | 4,7% | 4,8% |
| 2400 | 5,8% | 5,8% | 1,6% | 2,1% |

2400 dpi efetivos é a resolução testada que atende a meta digital de 10% para todas as faixas no recorte. A gráfica deve provar a resolução física e medir ganho de ponto; DPI de marketing ou interpolação não basta.
A 200 dpi nominais (pitch 0,127 mm), Nyquist é 3,937 pares/mm. A faixa 5 pares/mm ultrapassa esse limite para a imagem entregue a 200 dpi e pode sofrer aliasing, não se deve concluir falta de foco por isso. A frequência real de amostragem interna do SCANtest ainda não foi medida.

## Compatibilidade do software e limites
A auditoria anterior R04 do código original SCANtest 7.9.3 e 7.9.6 identifica 0x47 -> G6C1W36_OpticalAdjustpattern.CON. O arquivo de referência falta nos dois instaladores. O carregador falhou nos ensaios isolados R03; nenhuma folha foi submetida ao equipamento. A aprovação do Teste 9, dos limites MTF ou do Scanner Maintenance não pode ser afirmada. Não utilizar CON de outros modelos e não alterar o programa para ocultar a falha.

## Próximo ensaio não destrutivo
1. Imprimir P01 a 100%, preferencialmente 2400 dpi efetivos; sem ajuste de página, nitidez artificial, retícula grosseira ou laminação. Usar mídia fosca, plana, apropriada ao transporte, sem emendas.
2. Medir as réguas: meta de pesquisa CAMP +/-0,10 mm em 100 mm. Medir barras e espaços em vários locais com microscópio de escala calibrada; meta +/-10%, incluindo 0,10 e 0,15 mm. Conferir escadas de 0,15 mm. Metas internas, não tolerâncias OEM.
3. Só depois imprimir F01/G01 integralmente. Medir separação de 914,4 mm e dimensões X/Y com instrumentos rastreáveis, em mais de um ponto. Não compensar erros de gráfica alterando ótica.
4. Digitalizar em 200 dpi nativos, TIFF sem compressão destrutiva e, se possível, sem correções automáticas/realce; repetir três vezes, arquivando as imagens e configurações. Testar F01 e G01 em leitura passiva, nunca para gravar calibração. Medir contraste por faixa, perfis esquerda/centro/direita, escala e deslocamento. Usar C01 somente para uniformidade relativa. A escala Y requer padrão independente rastreável.
5. Enviar TIFFs e medidas da impressão; avaliar antes de qualquer intervenção. Para ajuste/calibração definitiva, recuperar a referência .CON e o alvo original ou um substituto validado por referência independente.

## Fontes
- FSH/TSG/001, 2006: https://manualzilla.com/doc/7248806/fsh-tsg-001-prepared-by
- Folheto de especificações: https://www.cadservices.co.uk/moreinfo/contex-hawk-eye-g36-flyer.pdf
- Suporte OEM: https://contex.com/support/hawkeye/
- R03 e R04 de engenharia reversa CAMP, PDFs R01 e medições desta auditoria.

## Identidade SHA256 dos PDFs inspecionados
820fae65ad0667c98506056a2a8b3359f12bbb32dfe26932d76fe62e84b96e3b  hawk_r01/targets/HAWK-C01_Pesquisa_Tonal_1066p8x220_R01.pdf
20c16d3a01e43e8392d68fc4c15b0865451e4e2c78c13340713a8ca4c2f5fcb8  hawk_r01/targets/HAWK-F01_Foco_1020x160_R01.pdf
ab25ee45123adab8178cfb703a03b5c3895703075bfa1e816f016b1dac280fdb  hawk_r01/targets/HAWK-G01_Geometria_1000x150_R01.pdf
3ea6f8998d3bbbc5e82e0317a9fcaf0bea012ed0672db7fc1ee93b0e1da44b87  hawk_r01/targets/HAWK-P01_Prova_Grafica_A4_R01.pdf
