# CAMP — Contex Hawk-Eye G36 / HC68A
## Auditoria de compatibilidade R02 — 22/12/2026

**Resultado: compatibilidade de driver confirmada estaticamente; aprovação óptica bloqueada.** Não houve execução no Windows XP, comunicação com scanner físico, gravação de firmware, ajustes mecânicos ou validação metrológica de impressão.

### Identificação do produto
Contex Hawk-Eye G36 / VIDAR Nova 36e, HC68A (Base ou Plus), CCD único de quatro linhas, largura nominal 36" (914,4 mm), resolução nominal 200 dpi, USB 2.0 e FireWire. Fontes: folheto Contex de 2006 e página de suporte. A etiqueta e o número de série da unidade CAMP ainda precisam ser registrados.

### Auditoria dos pacotes
Extração por CAB externo e InstallShield interno (unshield 1.5.1); pacote firmware pelo ZIP autoextraível. SHA-256, análise de cabeçalhos PE, INI, INF e CON, sem execução de conteúdo. 539 arquivos internos nos quatro InstallShield + 11 arquivos do pacote firmware = 550. 184 binários PE válidos (182 x86, 1 x64, 1 IA64); 24 placeholders vazios de engine InstallShield, não carregados como PE na auditoria. Não implicam, por si, ausência de componente após instalação. Não houve validação de assinatura digital nem dependências efetivamente carregadas no XP.
- WIDEsystem 3.6.3 build 26795: versão oficial; INF XP reconhece USB VID_0CEF PID_0027 (HC68A), PID_0028 (HC68A+); FireWire SBP2 identifica HC68A e HC68A+. PASSA identificação estática.
- Scanner Maintenance 2.1 build 3185: versão oficial; 148 arquivos internos, incluindo SM.exe e recursos de folha. A execução e seleção automática de folha dependem do scanner. SheetLayout.txt descreve uma pequena folha de teste de cor (8,2 × 10,6 pol.), não estabelece as dimensões do alvo óptico/SM largo. NÃO usar como padrão físico do HC68A.
- SCANtest 7.9.3 build 33937 e 7.9.6 build 44461: ambas com o mesmo mapa relevante. As notas mencionam Hawk-Eye em Teste 9. NÃO aprovadas para ajuste óptico sem teste dinâmico.
- Firmware 79 build 1345: versão oficial; todas referências .fir/.fpg de sixth.tbl presentes. A seleção depende do código real da eletrônica/identidade. NÃO executar apenas para experimentar; não alterar DIP, memória ou identificação.

### Divergência no SCANtest
Ambos os SCANtst6.ini contêm:
| ID | Alias | Referência | MTF_Limit | Stitch |
|---|---|---|---|---|
| HC68A e HC68A+ | HAWKEYE C2 | G6_H_C2W42_OpticalAdjustpattern.CON | 25 | sim |
| HAWK-EYE G36/G36+ e Nova 36e/36e+ | HAWKEYE Cx 36+ | G6C1W36_OpticalAdjustpattern.CON | 20 | não |

As duas referências faltam nos dois CABs internos. Os nomes sugerem perfis de capacidades ópticas incompatíveis entre si. A aplicação pode selecionar pelo nome comercial, pelo ID ou por lógica complementar; não foi observada em execução. Não editar o INI, forçar perfil ou renomear um CON de outro scanner.
Os 15 CON de cada versão são capturas de referência do osciloscópio; o campo DataPointer separa cabeçalho textual de bytes de amostra. Em todos os 30 arquivos, tamanho do payload = campo Width. Nenhum tem CameraCount=1 e ScannerWidth=43200 (36 pol. em unidades de 1/1200 pol.). Exemplos alternativos rejeitados: COUGAR 25+ tem uma câmera e 25 pol.; COUGAR Tx 36+ tem duas câmeras e 36 pol.; hp 800mfp tem duas câmeras e 42 pol. O arquivo CON correto não foi recuperado. Imagens pequenas no assistente (One_Camera_OAP.bmp, FocusPattern.bmp e CalibrationSheet_Scanned.bmp) servem de ilustração, sem geometria rastreável; não são matriz de impressão.

### Folhas R01
- G01 (1000 × 150 mm): dimensões do PDF passam; 914,4 mm nominal e duas escadas de 16 barras com passos de 0,15 mm e amplitude de 2,25 mm foram verificados. Manual FSH/TSG/001 confirma 8 barras por extremidade para posicionamento vertical de HC68A. A tabela de largura e centralização do manual consultado lista HA68A/HB68A, não comprova a aplicação dos mesmos SWU ao HC68A. O padrão A original, passo, origem física e fixação não foram reproduzidos/validados. Apenas diagnóstico, não ajuste automático.
- F01 (1020 × 160 mm): quatro grupos de barras em escala nominal; 10.134 barras verificadas (4.572/3.048/1.371/1.143). Desvio máximo do passo vetorial <0,0004 mm (não é tolerância de impressão). 4.096 combinações de fase de amostragem no modelo ideal de 200 dpi; 0,10 mm preto/branco equivale a 5 pares/mm, acima de Nyquist de 3,937 pares/mm. As barras 0,15, 0,333 e 0,40 mm ficam abaixo do limite. Simulação de abertura ideal não mede MTF do CCD real. NÃO representa a folha OEM de foco certificada.
- C01 (1066,8 × 220 mm): dimensões passam; NÃO aprovado para SM. Cinzas digitais não são reflectâncias medidas, alvo IT8/arquivo de referência autênticos ausentes, geometria original ainda não comprovada.
- P01 (210 × 297 mm): dimensões passam; somente controle da impressão. Medir fisicamente antes de avançar.

### Ferramentas originais a localizar/medir
Referências encontradas no guia FSH/TSG/001: 6879A107R01 (padrão óptico 36 pol. / 1 cam.), 6779D216R01 (foco 40 pol.), 6799D171 (manutenção 42 pol.), 0008V354 (chave específica Torx 20), 6775A252 (mola de tensionamento). Confirmar lista exata por revisão/serial e dimensões com uma peça original; não fabricar ferramenta ou alvo por escala de ilustração.

### Aceitação física (a executar)
1. Fotografar etiqueta e registrar serial, versão do firmware, ID e estado de LEDs no WIDEsystem. Instalar WIDEsystem oficial no XP de 32 bits offline.
2. Testar comunicação USB e FireWire separadamente, sem alterar identificação; registrar estabilidade, erros e logs.
3. Instalar uma versão do SCANtest por vez (7.9.3 primeiro é uma preferência de teste, não prova de superioridade). Registrar Teste 1 e SCANdump antes de outras operações.
4. Abrir Teste 9 apenas para observação, registrar quantidade de câmeras, nome, largura, lista de Detail View, perfil não corrigido/verde/azul e referência carregada. Se duas câmeras, 42 pol., falha CON ou botão de stitching indevido, parar ajuste.
5. Verificar com original 6879A107R01. Ajuste mecânico por técnico após documentação das posições; verificar foco e geometria sem usar protótipo como padrão de aceitação. Não abrir equipamento energizado.
6. Scanner Maintenance somente com folha correta e referência validada, após aquecimento segundo procedimento AKAD; confirmar resultado e reescaneamento de padrão rastreável.
7. Comparar com a segunda versão do SCANtest em instalação limpa se necessária; não atualizar firmware ou gravar EEPROM para resolver uma divergência de perfil.

### Fontes
- Contex: https://contex.com/support/hawkeye/
- Folheto Contex (2006), p. 2: https://www.cadservices.co.uk/moreinfo/contex-hawk-eye-g36-flyer.pdf
- FSH/TSG/001: https://www.scribd.com/document/272729363/FSHTSG1-1-0-contex-scanner-sm
- Procedimento AKAD: https://suporte.akad.com.br/suporte/procedimentos/contex/Como-calibrar-e-alinhar-HAWK-EYE-G36-CHAMELEON-G600-COUGAR-G600.pdf
- Evidência primária: arquivos extraídos dos instaladores do kit R01, com SHA-256 em evidence.json. Ver arquivos aliases.csv, profiles.csv, focus_geometry.csv, focus_phase_sweep.csv e scripts de auditoria. Os executáveis originais não foram alterados.
