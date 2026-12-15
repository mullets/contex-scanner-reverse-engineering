# SCANdumps do HP Designjet 815mfp — 15/dez/2026

Feitos no Windows XP do iMac, pela primeira vez com o scanner comunicando por FireWire (ohci1394.sys alterado para S100, ver tools/xp-ohci1394-s100). IMDB do Vagner instalada. Publicados com o número de série por decisão do dono (registro, 15/dez 15h29).

| Arquivo | MD5 | Conteúdo |
|---|---|---|
| SCANdump-1523.con | 5e9607ce8672234bb3700639f94c8fef | dump de 15:23:39 (175 597 bytes) |
| SCANdump-1527.con | 8fb560ba731547678f54d5500992a521 | dump de 15:27:04 (175 597 bytes) |
| SCANdump-antigo-julho.con | 997025477d5ce62a5549f543e87faaba | dump velho que estava na pasta TEMP (erros "CBx board error" de 17/7, sem dados do scanner); 1 496 bytes |

## Formato (fato, conferido nos três)

Texto `[SCANdump]`, depois `DataPointer=<n>` e uma linha `nome=tamanho` por arquivo; os arquivos vêm em sequência a partir de `DataPointer`. Desempacotar: `python3 tools/scandump_unpack.py SCANdump-1523.con pasta/`.

Conteúdo dos dumps de hoje: LastError.txt (log de erros do PC, com lixo de memória no fim), Oscil_adjust/unadjust (.con, cor e cinza: capturas de osciloscópio das câmeras, dados ao vivo), SCANdump.txt e Statistics.txt.

## Dados do scanner (Statistics.txt, 15:23)

Firmware revision 77, build 1335. 2 513 varreduras; 23 468 cm de documentos; 102 calibrações, **a última em 4/12/2017**; 3 150 gravações nos blocos de parâmetros da flash; 207 190 erros; 597 boots (12 frios, 154 quentes).

## Comparação dos dois dumps

As diferenças são as esperadas de dados ao vivo: tempos de luz e de energia, contadores, as capturas de osciloscópio e o lixo de memória no fim do LastError.txt. Entre 15:23 e 15:27 o número de boots quentes passou de 154 para 155 e o de erros de 207 190 para 207 197 (o scanner teve um reinício quente nesse intervalo; causa não verificada). O nome "hp 815mfp" e as revisões vieram corretos nos dois. Como o conteúdo é ao vivo, a comparação **não prova** que nenhum byte foi afetado pelo D8 instável da IMDB do Vagner.
