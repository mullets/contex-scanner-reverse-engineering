# Continuidade do projeto Scanners Contex

**Atualização inicial: 23/12/2026.** Índice operacional para retomar qualquer sessão sem depender da memória da conversa. Leia também [AGENTS.md](AGENTS.md).

## Fonte principal

Repositório: https://github.com/mullets/contex-scanner-reverse-engineering — branch `main`.
Diretório local é descartável: se estiver vazio, recupere do GitHub. O inventário remoto anterior a este registro continha 2474 arquivos, 2736 entradas ao todo (árvore 2c5274ad06007dbca1403a53b11690e3c2fbf9b6, sem truncamento). Os arquivos existentes não foram movidos ou excluídos na criação deste registro.

## Situação por equipamento

| Modelo | Hardware / software | Calibração | Próximo marco |
|---|---|---|---|
| HP Designjet 815mfp | [índice do modelo](models/hp-designjet-815mfp/) · [histórico](docs/pt-BR/estado-atual.md) · [FireWire Código 10](docs/pt-BR/firewire-codigo-10-como-resolvemos.md) | [kit M03, R03, R01 e R24 PT/EN](HP-815mfp/) | **Funciona desde 18/dez** ([estado atual](docs/pt-BR/estado-atual.md)). Próximo: medir o TIF da 1ª digitalização, ajustar câmera A, recalibrar com a folha do 815, montar placa de reguladores v5 |
| Hawk-Eye G36 / HC68A | [índice](models/hawkeye-g36/README.md) · [hardware](models/hawkeye-g36/01-hardware.md) · [software](models/hawkeye-g36/02-software.md) · [diário](models/hawkeye-g36/registro-de-testes.md) | [calibração](models/hawkeye-g36/03-calibracao.md) | [R08 / Teste 9](models/hawkeye-g36/calibracao/R08/) publicada; identificar chicote 6833A106 e diagnosticar alimentação/câmera; validar fisicamente |
| HD Ultra i3650s | [índice do modelo](models/hd-ultra-i3650s/) | [R08 com seta](models/hd-ultra-i3650s/R08/) · [ensaios](models/hd-ultra-i3650s/R08/ensaios/) | Validar impressão física e procedimento no aparelho; registrar resultados |

### Constatações verificadas no remoto

- HP: o README registra solução do Código 10 em XP utilizando uma cópia modificada de driver para S100. As cartas R24/R03/R01 e manual M03 estão listadas no kit. A calibração física não está comprovada pelo kit.
- Hawk: o registro documenta USB reconhecida e erros 100-40076 e 100-40035. A R08 está publicada no commit `e591f8ce15b73ff2be8f73394117a291648e06b9`; ZIP original e relatório incluídos. As revisões R01–R07, mapas de hardware e pacotes de software foram recuperados. Três binários grandes são preservados em 20 partes, com reconstrução verificável. A R08 do HD Ultra é outro material.
- HD Ultra: o README da R08 descreve uma folha de 1.105 × 593 mm, escala 100%, seta central, ensaios digitais repetidos e validação física pendente.

## Pendências de continuidade

- [x] Recuperar e inventariar as entregas identificadas do Hawk G36 R01–R08 (incluindo Teste 9, pacotes ZIP, mapas anotados e documentação); comparar hashes e publicar. Imagens genéricas ainda sem identificação não integram este inventário.
- [ ] Consolidar a organização de hardware, software e calibrações dos três modelos sem perder conteúdo nem quebrar links.
- [x] Atualizar README principal e índice do Hawk após o inventário; índices HP e HD Ultra permanecem nos caminhos existentes.
- [ ] Registrar testes físicos de impressão/calibração quando realizados, separadamente de simulações.
- [ ] Ao final de cada etapa, indicar commit remoto, arquivos, evidências, estado e próximo passo.

## Registro de retomadas

| Data | Etapa concluída | Próxima ação |
|---|---|---|
| 2026-12-23 | Acesso GitHub e árvore remota conferidos; criado protocolo de retomada. Nenhum arquivo técnico foi removido. | Recuperar o pacote R08 do Hawk e reconciliar o inventário com o remoto. |
| 2026-12-24 | Tradução completa de `docs/pt-BR` para `docs/en` (36 notas; o registro de testes inteiro, ~25 mil palavras) e índice `docs/en/README.md`, ligado no `README.en.md`. O português continua sendo a cópia mestre. | Manter `docs/en` em dia quando entrarem notas novas em `docs/pt-BR`. |
| 2026-12-24 | Revisão geral do repositório: índices do 815 atualizados (funciona), resumo em inglês `docs/en/hp815mfp-status-2026-12.md`, avisos de histórico em hipóteses/perguntas/achados/árvore, placa de reguladores v5, instaladores duplicados do Hawk R01 removidos (cópia única em XP32/R04). | Pendências do 815 em `docs/pt-BR/estado-atual.md` (item 0 a 5). |
| 2026-12-23 | R01–R08 do Hawk recuperadas; R08 publicada no commit `e591f8ce15b73ff2be8f73394117a291648e06b9`; partes de arquivos grandes verificadas e reconstruídas localmente. | Identificar imagens genéricas, confirmar topologia de câmeras e validar alvos e chicotes na bancada. |

### 23/12/2026 — Hawk Full Calibration R09 LAB

- Criado [protótipo vetorial R09](models/hawkeye-g36/calibracao/Full-Calibration/R09/) da 6799D171, separado de R08 Teste 9 e HD Ultra. Layout confrontado com FSH/TSG/001 fig. 4-1; largura nominal 42″, altura 600 mm assumida. Marcador V3 do ensaio HP R19 reposicionado na janela nominal 36″; alvo de cores HP R24 preservado.
- Recuperado instalador 3185 com hash confirmado; CAB externo extraído, nomes internos identificados. CAB InstallShield interno extraído em segunda etapa: quatro arquivos, MD5 e tamanhos conferidos.
- Ensaios digitais: 7 × 800 módulos sem divergência, 18 leituras com ROI conhecida sem divergência, 288 centros RGB idênticos, cinco bandas uniformes. Não houve nova execução da rotina OEM, calibração física nem confirmação de valores colorimétricos.
- Próximo: executar leitor original com a folha R09, medir/digitalizar folha original CAMP e confirmar lote; R10 depois dessas evidências. Não gravar parâmetros.
- Segunda etapa: análise x86 estática confirmou constantes Lab e nome padrão, campos V3; decodificador independente R09 retornou V3, branco 95/0/0, preto 21/0/0 e IT8DATA.it8; três negativos rejeitados. Lotes C40209xx e C90701xx: ΔE76 médio 3,286 e máximo 12,054. IT8sheet.bmp é somente ilustração 145×100. Código, hashes, offsets e resultados registrados na R09. Validação nativa nova continua pendente.

### 23/12/2026 — Hawk Full Calibration R10 LAB

- [R10](models/hawkeye-g36/calibracao/Full-Calibration/R10/) corrige recorte lateral IT8 e remove registro da faixa branca. R09 preservada. PDF SHA-256 2c45ea1885dc2e428ad9cabed299170027183bd1ec1740ef34a494f5282b07c9.
- SM 3185 original em emulação x86: identificação 24/25 positivos e 4/4 negativos em cada revisão; contraste comprimido falha. Janela IT8 nativa 36″ [0,67; 1; 8; 7]″. R10 corrige falha do R09 na janela com origem no início nominal; 11/11 positivos R10, branco rejeitado, espelhado localizado (controle GS independente identifica inversão). Na janela crua original R10 288/288 amostras coincidem com centros digitais.
- Simulação independente de branco/preto, ganho, cinza e matriz: holdout 58 campos RMSE 5,81 → 0,38 níveis/255; não é calibração OEM, nem resultado físico. Todos os passos identificados foram classificados no relatório; basic firmware, alimentação, stitching (aplicabilidade pendente), cálculo/perfis/verificação OEM sRGB/NTSC e gravação faltam. Nenhuma gravação.
- Próximo: fonte e câmera funcionais, confirmar topologia, obter alvo físico/lote medido, guardar backup restaurável, capturar logs e imagem em bancada somente leitura. Não operar com a folha LAB como referência certificada.

### 23/12/2026 — Hawk Full Calibration R11 LAB

- [R11](models/hawkeye-g36/calibracao/Full-Calibration/R11/) corrige falha IT8 a -10 mm lateral (X=99, largura 180 mm); 19/19 positivos IT8, 16/19 marcador (três contrastes severos ainda falham), 2/2 negativos rejeitados por ambos. 288/288 RGB iguais à R10. PDF SHA-256 469dfb7e9129122b6117ea84ba6eb525c46f06eae9577f6fe95c9535e0ee4913.
- SM3185 nativo em emulação: matriz NTSC/sRGB e Delta E76 (108 registros selecionados), 14 ajustes concluídos e dois casos planos atingem ramo singular; 10 comparações de verificação com limiares injetados; quatro cenários de transporte com wrappers nativos e ctx_ldr simulado. Dispatcher identificou 51 estados, sem executar integralmente o assistente MFC.
- SCANtest 7.9.3 Cam_Ajst.dll original: controle G02 aceito em duas configurações simuladas, 14 perfis Full Calibration rejeitados; regiões de R10/R11 digitalmente idênticas. Medição nativa da régua X=914,4 mm. Modelo independente: oito condições de sinal e cinco deslocamentos de stitching hipotético; não equivale ao firmware.
- Não houve acesso físico ao Hawk, gravação, restauração, parâmetros certificados ou execução completa do wizard. Pendentes ACS/Basic/Gray/Check Calibration completos, transporte real, limites OEM, lote físico calibrado e validação óptica da máquina. R08 dedicada continua separada.
- Próximo: reparar fonte/câmera, confirmar topologia, preservar backup restaurável, capturar logs e parâmetros no scanner somente em leitura. Não utilizar LAB como referência de produção.

### 23/12/2026 — Hawk Full Calibration R12 LAB

- [R12](models/hawkeye-g36/calibracao/Full-Calibration/R12/) corrige 3/3 falhas de contraste R11 (50–205, 60–192, 70–180 DN). O marcador R11 era DN32 e tinha junção DN84. Variante intermediária preto 0 mas barras separadas: junção DN60, terceira falha. Unir cada barra 60 × 3 mm elimina junção (DN0); no caso 70–180, espessura nativa 10,9467 → 22,5038 px (limite 20), identificação bem-sucedida.
- 21 cenários: marcador e IT8 19/19 positivos, 2/2 negativos rejeitados. 800 módulos preservados em 7 resoluções; 288/288 amostras RGB idênticas R11/R12; 8 linhas ópticas têm raster idêntico. PDF SHA-256 d73fc424e2027d3e493b96d89ca40fc6363c6fe05f30e6a2df354464a551e996. Nenhum código OEM alterado. Ensaios digitais, não certificação.
- Próximo: continuar tentativa do handler OnNext original e validar assistente na bancada com backup, fonte/câmera reparadas e alvo medido.

### 23/12/2026 — Hawk R12: tentativa OnNext / replay LAB

- [WIZARD.md](models/hawkeye-g36/calibracao/Full-Calibration/R12/WIZARD.md): handler original SM3185 0x44e9e0, 29 entradas independentes (28 falhas explícitas, 1 negativo folha ausente concluído com log OEM). Caminho nominal de carga chegou a scanInquiryPage com handle nulo; demais dependem de MFC, objetos OEM ou scanReadBuffer não modelados. Nenhum assistente completo executado, nenhuma escrita real.
- Replay CAMP sobre R12 executado em sequência (transporte simulado, marcador/IT8 originais, 288 RGB, modelo de sinal/registro, matriz/Delta E nativos NTSC e sRGB). NTSC 21,3759193 → 20,0988864; sRGB 20,1626206 → 19,7510071, entrada/releitura digitais. Final bloqueado, sem aprovação de referência colorimétrica e sem gravação.
- Próximo: obter a estação Windows/SM3185 com Hawk funcional ou captura real de scanner equivalente inicializado, backup restaurável, lote medido e instrumentação inquiry/ReadBuffer; validar todas as etapas na bancada.

### 23/12/2026 — Hawk R12: regressão histórica

- Repetida a bateria original R10 de 29 cenários marker_suite.py sobre R12: 25/25 positivos reconhecidos, 4/4 negativos rejeitados, zero regressões. Inclui desfoque, ruído, inclinação, contraste e três alturas de aquisição. [Resultados](models/hawkeye-g36/calibracao/Full-Calibration/R12/marker_suite_r12.json). Não altera a ressalva de assistente completo e validação física pendentes.

### 23/12/2026 — HP 815mfp R01: inspeção fotográfica da prova impressa

- Fotografia enviada pelo operador: faixas A (4,00 pl/mm), B (3,33 pl/mm, foco fino, azul corrigido) e C (2,50 pl/mm), compatíveis com a carta R01 do [kit HP](HP-815mfp/). Identificação da revisão por rótulos; arquivo de origem da impressão não confirmado.
- Inspeção visual apenas: linhas visíveis, mas contraste, largura e uniformidade não quantificados; moiré/aliasing aparente, sobretudo em B; imagem não permite distinguir defeito de impressão de amostragem da câmera. Não é teste físico de foco no scanner nem aprovação metrológica.
- Próximo: confirmar mídia, escala de 100% e referência impressa de 100 mm após secagem; inspecionar B com lupa ou macro (período nominal ~0,30 mm; 10 pares em ~3 mm). Confirmar que não há linhas fundidas ou falhas de tinta. Preservar parâmetros antes do ajuste; usar B somente após conferência física. R03 e R24 não avaliadas nesta fotografia.

### 23/12/2026 — Hawk G36: câmera única e Scanner Maintenance reconhece unidade

- [Diário de bancada](models/hawkeye-g36/registro-de-testes.md): fotos do operador confirmam uma montagem óptica central, uma câmera e etiqueta CBMB01(C); SUF com etiqueta SUFD01(B) sobre FPGA Altera APEX e chips SUF 001-2, 002-1, 003-1. Hipótese de duas câmeras nos ensaios R08 é mantida como histórico, não configuração da unidade.
- Foto do Scanner Maintenance: aviso 55-105, reconhecimento há 2 minutos e aquecimento mínimo recomendado de 1 hora. Não prova aquisição, eliminação dos erros 100-40076/100-40035, estabilidade elétrica ou calibração física. A configuração real do software e pinagem continuam a verificar.
- Próximo: remontagem desligada, aquecimento com equipamento fechado, registrar WIDEsystem Status/versões, diagnóstico SCANtest somente leitura e backup restaurável antes de ajustes; R12 LAB continua sem autorização de gravação.

### Modelo para novas entradas

- Data e responsável:
- Equipamento / revisão:
- Objetivo e alterações (caminhos):
- Teste / método / evidências:
- Resultado e limitações:
- Commit remoto verificado:
- Próximo passo:
