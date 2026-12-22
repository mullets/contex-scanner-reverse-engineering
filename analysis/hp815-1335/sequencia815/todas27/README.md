# SCANtest 02885 · Nova leitura do teste 27

Foram executados 32 percursos com as rotinas x86 de SCANtst6.exe e CamAdjWz.dll, sem modificar o código ou definir a origem da câmera A. A etapa 54 indica conclusão. Exigimos também que os dois recursos fossem 0x18A6, indicação OK. Cada ID termina na seleção solicitada, A ou B. Antes da etapa 17 o assistente ainda não selecionou a câmera. Nesses casos, os registros A e B são repetições da mesma verificação inicial.

| IDs T27 | Montagem | Resultado |
|---|---|---|
| 01 a 04 | R01 no foco e R03 no suporte óptico, nas quatro posições finais simuladas | 8/8 em 54 com OK/OK. Foco A, B e transição OK no teste 9 e zero divergências de traçado no teste 10 |
| 05 | R01 e R03 em condição nominal com regulagem | A e B em 54 com OK/OK. B precisou de 6 incrementos de 0,01% na ampliação da projeção |
| 06 | R01 e R03 nominais, movimentos desabilitados | A chegou a 54. B aguardou ajuste em 48 |
| 07 e 13 | R01 no lugar do alvo óptico, com foco R01 ou R03 | Etapa 46 com código 4 |
| 08 a 11 | R24 no lugar do alvo óptico, linhas a 340, 508, 528 e 560 mm | Etapa 13 antes de ler o foco |
| 12 | Branco no suporte óptico | Etapa 13 |
| 14 | R03 nas duas posições, geometria pp já regulada | A e B chegaram a 54 sem exigir novo ciclo de foco 43–45. Resultado insuficiente para recomendar R03 como folha de foco |
| 15 e 16 | R03 no suporte e diagonal da R24 ou branco no lugar da R01 | O simulador esgotou o limite de iterações em 15 após 1.027 leituras de foco por percurso |

As releituras usam os parâmetros físicos virtuais de finopp, finopn, finonp e finonn de re27/resultados.csv. Os parâmetros de posição, inclinação, ampliação e desfoque são mantidos sem ajuste adicional. O sinal é gerado novamente a partir dos PDFs. As 24 sequências comparáveis aos ensaios de re27 tiveram hashes idênticos. A indicação OK não certifica a impressão nem a resposta mecânica do aparelho. A R24 destina-se à etapa de alinhamento, fora deste teste.

Execute a partir da pasta de trabalho com os insumos e pastas irmãs de re27. A conferência dos CSVs funciona sem os originais.

    EDICAO=02885 OPENBLAS_NUM_THREADS=1 python todas27/repetir.py
    python todas27/conferir.py
