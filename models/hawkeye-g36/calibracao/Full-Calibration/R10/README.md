# Hawk-Eye G36 — Full Calibration R10 LAB (23/12/2026)

Protótipo experimental da folha 6799D171; substitui R09 para ensaios digitais, não para gravação de parâmetros. Não é a folha original certificada Contex. 1066,8 × 600 mm (altura assumida), campo nominal central de 914,4 mm, seta de entrada; escala 100%.

## Revisão

- O alvo IT8 foi movido de X=105 para 93 mm e reduzido horizontalmente de 196,6 para 186 mm, preservando altura 112,64 mm e todos os 288 centros RGB. A R09 falhava na aquisição de 8″ com origem no começo nominal do campo; a R10 reconhece tanto essa hipótese como a janela original.
- Removidas marcas de registro da faixa branca (transferidas para Y175–179 mm); faixas branca/preta/cinza integralmente utilizáveis na área medida.
- Marcador V3 mantido, geometria confirmada em sete resoluções de renderização. Não há alteração baseada em contraste extremo: o detector falha em ambas as versões quando o preto/branco é comprimido digitalmente para 60–192 níveis em 8 bits; melhorar qualidade óptica/impresso, validar na bancada.
- Emulou-se **código x86 original** do SM 2.1 build 3185 (SHA-256 aa18b952b3f8cb5307de1ee82ab98610ad8e21bcb1a8f80802984aa39e4385cc), com entrada de pixel sintetizada, sem hardware. CRT, alocador e logs substituídos; sem alteração nas instruções dos localizadores.

## Cobertura, resultados e limites

| Etapa | Método | Resultado |
|---|---|---|
| Identificação da folha | Nativa, 0x425729–0x425ad3; busca/decodificação 0x40dfa0 | R09 e R10: 24/25 positivos; 4/4 negativos rejeitados. V3, classe 2, flags 1111, IT8DATA.it8, Lab W95/0/0, B21/0/0. Um teste de contraste severo falhou. |
| Janela do alvo | Nativa, 0x410250 | 36″: [0,67; 1; 8; 7]″, antes de quantização SET WINDOW; offset/centralização física ainda a verificar. |
| Localização IT8 / aquisição RGB | Nativa, construtor 0x4103f0; 0x412e20 chama 0x410350, 0x412310 e fallback 0x411890 | R09: 10/11 positivos; R10: 11/11. Branco rejeitado; espelhado localizado (ambas revisões); localizador não certifica orientação. |
| Amostragem IT8 | Nativa em janela crua 0,67″ × 1″, 8 × 7″, 200 dpi, R10, pixels lineares | 288/288 campos finais (264 + 24) iguais ao centro digital independente; erro máximo 0 nível/255. |
| Orientação | Controle independente CAMP sobre sequência GS0–GS23 | Correlação -0,9949 normal, +0,9949 espelhada. Não é teste OEM. |
| Alimentar/remover folha | Inspeção estática do assistente | Pendente sensor e motorização. |
| Basic Calibration steps 1/2 (DAC, offset, ganho, offset de pixel) | Modelo de sensor simulado, branco/preto e ganho por coluna | Faixas uniformes; calibração física/firmware não executada. |
| Gray insert/scan/calculate | Simulação independente das três faixas | RMSE normalizado 0,0850/0,1511/0,2177 → 0,00302/0,00303/0,00302. |
| RGB scan/calculate | Extração nativa; ajuste digital por regressão independente | 230 campos de ajuste, 58 de verificação: RMSE 5,81 → 0,38 níveis/255. Matriz não é matriz OEM, nem perfil físico. |
| Single camera sRGB/NTSC load, scan, calculate, verify | Strings e chamadas originais de localização identificadas no código; não executado o restante do assistente | Verificação digital em holdout somente; perfis OEM e avaliação com alvo físico pendentes. |
| Stitch wizard/alinhamento | Não executado | Aplicabilidade depende da quantidade de câmeras real; R08 separada. |
| DONE/WRITE | Bloqueado | Nenhum parâmetro gravado; sem acesso a scanner, sem aprovação da calibração completa. |

A folha digital não substitui referência IT8 com lote medido. R09 já registrou 34 campos fora do gamut sRGB e diferença entre C40209xx e C90701xx. Não imprima como referência final de cor nem execute gravação em máquina de produção. A orientação incorreta pode passar no localizador IT8 isolado; verificar a seta e ordem do GS independentemente.

## Arquivos e reprodução

- PDF vetorial, PNG de inspeção, gerador e QA geométrica.
- marker_native.py, marker_suite.py e JSON dos 29 casos de cada revisão.
- window_native.py e JSON da janela nativa; it8_native.py, it8_suite.py e it8_results.json.gz (26 ensaios, matrizes e coordenadas); complete_sim.py/json da simulação independente.
- Dependências: Python 3, numpy, scipy, PyMuPDF, reportlab, pefile, unicorn; use SM.exe e IT8DATA.it8 obtidos via R09/extract_sm.py. Não há necessidade de copiar executável para este diretório.
- Gerar: python build.py CAMINHO_HP_R24.pdf CAMINHO_HP_R19.pdf
- Reproduzir: python marker_suite.py SM.exe CAMP_Hawk_G36_Full_Calibration_R10.pdf marker_r10.json
- python window_native.py SM.exe
- python it8_suite.py SM.exe ../R09/CAMP_Hawk_G36_Full_Calibration_R09.pdf CAMP_Hawk_G36_Full_Calibration_R10.pdf it8_results.json
- python complete_sim.py SM.exe CAMP_Hawk_G36_Full_Calibration_R10.pdf IT8DATA.it8 complete_sim.json

PDF SHA-256: 2c45ea1885dc2e428ad9cabed299170027183bd1ec1740ef34a494f5282b07c9.

## Próximo passo indispensável

Depois do reparo da fonte e erros de câmera: preservar backup restaurável, conferir topologia e estado, medir dimensão impressa, coletar captura somente leitura de marcador e IT8, verificar sinal, densidade e lote do alvo real. Antes de autorizar qualquer gravação, instrumentar o SM 3185 para registrar janelas, passos e comandos do firmware e comparar captura de bancada. As etapas dependentes de hardware e a verificação final do assistente continuam abertas.
