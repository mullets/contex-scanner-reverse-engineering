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

## Análise completa (15/dez 18h50)

### Formato das capturas (fato, conferido)
- Arquivos `Oscil_*.con` de cor: por câmera, 32 040 bytes = **10 680 pixels × RGB intercalado**; câmera A primeiro, depois B. `*_Gray.con`: 10 680 pixels por câmera.
- Pixels válidos: câmera **A 676–9713** (9 038 px), câmera **B 966–10 033** (9 068 px); o resto vem zerado.

### Perfil de luz sem correção (Oscil_unadjust, 15:23:46)
- R, G e B das duas câmeras: **mediana 15, 1 % = 13, 99 % = 18, máximo 19 (de 255)**, **plano de ponta a ponta**, sem a curva que a lâmpada produz (mais claro no meio, mais escuro nas pontas).
- **Dedução forte:** isso é o **nível de escuro (offset)** do sensor, não luz. Na hora do dump as câmeras não estavam vendo a faixa iluminada: lâmpada apagada nesse momento, caminho óptico bloqueado ou fora de posição (espelhos, câmeras), ou lâmpada muito fraca. As duas câmeras iguais apontam para causa comum.
- Cinza sem correção: câmera A mediana 10; **câmera B mediana 0** (99 % ≤ 1).

### Perfil corrigido (Oscil_adjust, 15:26:03)
- Mediana 236–239, 1 % ≈ 199, máximo 255, nas três cores e nas duas câmeras: é o ruído do escuro multiplicado pelo ganho da correção (~15×). **Nenhum vale** (< 60 % da mediana) nos 400 px das bordas de cada câmera: a imagem do fio de costura não aparece.

### Statistics.txt
| Item | Valor | Observação |
|---|---|---|
| Varreduras | 2 513 (48 de espessura extra) | |
| Comprimento escaneado | 23 468 | **em polegadas** (= 59 608 cm no WIDEsystem), rótulo errado |
| Movimento total | 52 209 | polegadas (= 132 610 cm) |
| Motor ligado | 55 502 s ≈ 15,4 h | |
| Lâmpada acesa | 44 443 598 s ≈ **12 345 h** | contador não zerado; a lâmpada foi trocada (relato) |
| Scanner ligado | 69 927 244 s ≈ 19 424 h | |
| Em espera | 1 733 373 s ≈ 481 h | |
| Erros | 207 197 (+7 entre os dois dumps) | |
| Gravações nos blocos de parâmetros | 3 150 | |
| Calibrações | 102, **última em 4/12/2017 21:26:26** | o WIDEsystem mostra "Not yet adjusted" e calibração "Not available" |
| Boots | 598 (12 frios, 155 quentes; +1 quente entre 15:23 e 15:27) | |
| Tabela "Length = 121" | índices 89–94 = ASCII **"161799"**; 109 = 35; 113 = 161; 117 = 175 | o WIDEsystem mostra Service ID 16179; significado dos outros: não verificado |

**Dedução:** a calibração de 2017 consta do histórico, mas os parâmetros atuais estão no padrão ("Not yet adjusted"). Coerente com o que já se sabia do console: o PMB desta unidade está com os **valores padrão de fábrica** (mudança de formato 3→2, research/noite-2026-12-07/04-cameras-alinhamento.md), ou seja, stitching e calibração foram restaurados ao padrão em algum momento.

### LastError.txt
Histórico do **PC** (programa da Contex), não da memória do scanner: "No supported scanner was found" (5 e 12/jan/2026) e "CBx board error 0xB008" (17/jul/2026, cinco vezes). O fim do arquivo é lixo de memória. Não dá para atribuir esses erros a este scanner sem saber qual scanner estava ligado nessas datas.
