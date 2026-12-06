# Catálogo de eletrônica, conectores e engenharia reversa (5/dez/2026)

Catálogo compilado pelo Rafael em outra conversa (43 entradas), guardado aqui como referência. Conferências feitas nesta conversa, em 5/dez:

- **Flux MCP (entrada 05): CONFERIDO.** A documentação oficial dá o servidor `https://app.flux.ai/mcp` e os passos para o Claude.ai: Configurações → Conectores → Adicionar conector personalizado, nome "Flux", login com a conta Flux. Ler projetos é grátis; pedir trabalho ao agente do Flux gasta créditos (ACUs). Fonte: https://docs.flux.ai/account/flux-mcp-server
- **Contex Scanning de MerlijnWajer (entrada 16): CONFERIDO.** Roda o código de exemplo do SDK da Contex no WINE para digitalizar pela linha de comando no Linux, só com o IQ FLEX. Não fala de FireWire, SCSI, Cougar/Chameleon nem 815mfp. Fonte: https://github.com/MerlijnWajer/contex-scanning
- **Entrada 43:** o repositório pode ser lido normalmente; a observação original ("não pôde ser lido") ficou desatualizada.
- **Contex Scanner Parts (entrada 42): CONFERIDO em 5/dez.** Contato: sales@cadcam.org, telefones 800-938-7226 e +1 972-978-4288, formulário em https://www.contexparts.com/contact-us/ (Celina, Texas). A loja vende **folhas de calibração**: "Calibration Sheet, 42\" HD Ultra" (SKU 6798G016, US$ 534,00, e outra sem SKU a US$ 481,58) e "Calibration Sheet, 36\" packed" (SKU 2852D112, US$ 466,80, sem modelo indicado). Nenhuma folha diz "HD Ultra 36" ou "i3650". A página de modelos descontinuados lista HD3630/HD3650 e RA67G/RB67G/RC67G e diz ter fontes ("85W SMPS, Triple Output") e placas controladoras (SUCA, SUFA, SULA), mas não cita GB67M, 815mfp, PPQ-1003D nem SUCF01. Preços e compatibilidade precisam ser confirmados por e-mail. Fontes: https://contexparts.com/product-category/consumable/calibration-sheets/ e https://www.contexparts.com/discontinued-model/
- **PCB Retrace (entrada 12): AVALIADO em 5/dez, não aplicado.** Todas as fotos da SUCF01 são da face de cima. O caminho do J12 até o IC48 passa por baixo do corpo do J5 e das redes de resistores, então está nas camadas internas ou no verso. Sem foto do verso, a ferramenta só daria palpite. Fica para quando houver fotos das duas faces; até lá, a continuidade com multímetro (research/j12-console/01, passo 2) resolve a pinagem.
- As demais entradas não foram conferidas aqui.

---

Catálogo de eletrônica, conectores e engenharia reversa
Data da compilação: 05/12/2026
Total: 43 entradas
Contexto: recuperação dos scanners HP 815mfp/Contex e Hawk, com interesse em soluções econômicas e integração de IA.

Escopo e verificação
As descrições resumem páginas dos projetos e documentação encontradas nesta conversa. Nenhum conector foi instalado e nenhum circuito foi montado ou testado por nós. Dados de corrente e desempenho são declarações dos autores ou do fabricante, quando identificados. Não foi encontrada uma substituição pronta e comprovada para a fonte do HP 815mfp. Os conectores MCP foram conferidos na etapa de compilação; os demais itens vêm das buscas anteriores.

Como usar
Plataforma: local para procurar e publicar projetos.
Conector MCP: integração entre um cliente de IA e um programa/serviço.
Plugin Claude Code: extensão específica do Claude Code; não implica instalação no Claude Desktop.
Projeto eletrônico: arquivos e documentação de um circuito; precisa de revisão antes da montagem.
Referência do fabricante: projeto documentado para estudo e adaptação; o preço da placa de avaliação pode diferir muito do custo dos componentes.

Prioridades sugeridas para a CAMP
1. Catalogar fotos e medições das placas com PCB Retrace.
2. Avaliar UM conector KiCad com documentação para Claude Desktop/Mac, começando pelo fsbondtec ou pela Seeed Studio. Conferir requisitos antes de instalar.
3. Avaliar UM conector de simulação SPICE, conforme o simulador disponível no Mac.
4. Estudar red-scorp/DC-DC, TPS51397AEVM e LM3150-500EVAL para a arquitetura da alimentação.
5. Confirmar tensões nominais, corrente por saída, ruído, sequência de partida e sinais de controle antes de selecionar uma fonte substituta. Uma leitura de multímetro não determina sozinha a tensão nominal exigida.

PLATAFORMAS PARA ENCONTRAR E COMPARTILHAR PROJETOS

01. GitHub
Tipo: Repositórios
Link / fonte: https://github.com/
Finalidade: Código, esquemas, PCB, documentação e controle de versões.
Observações: Consultar licenças e arquivos de cada projeto; a plataforma também hospeda hardware.

02. Hackaday.io
Tipo: Comunidade de hardware
Link / fonte: https://hackaday.io/
Finalidade: Projetos, registros de desenvolvimento, reparos e engenharia reversa.
Observações: Útil para publicar a recuperação dos scanners e encontrar colaboradores.

03. OSHWLab
Tipo: Projetos eletrônicos / EasyEDA
Link / fonte: https://oshwlab.com/
Finalidade: Biblioteca de projetos com esquemas, placas e, conforme o autor, materiais e arquivos de fabricação.
Observações: Disponibilidade dos arquivos e validação prática variam por projeto.

04. Flux
Tipo: Editor e comunidade de eletrônica
Link / fonte: https://www.flux.ai/
Finalidade: Desenho colaborativo de esquemas e PCB no navegador, com histórico de versões.
Observações: Possui integração MCP; conferir condições e recursos do plano antes de adotar.

CONECTORES MCP E PLUGIN PARA TRABALHAR COM IA

05. Flux MCP
Tipo: MCP remoto oficial do Flux
Link / fonte: https://docs.flux.ai/account/flux-mcp-server
Finalidade: Permite ler projetos, componentes, conexões e imagens de PCB e solicitar alterações ao agente Flux.
Observações: Servidor documentado: https://app.flux.ai/mcp . Usa autenticação. A documentação lista Claude.ai, Claude Code e outros clientes remotos; suporte específico no aplicativo Desktop não foi testado nesta pesquisa.

06. KiCad MCP Server — Seeed Studio
Tipo: MCP para KiCad
Link / fonte: https://github.com/Seeed-Studio/kicad-mcp-server
Finalidade: Análise de esquemas e PCB, rastreamento de conexões por pino e automação de edição.
Observações: Publicado pela Seeed Studio; não equivale a uma integração oficial do projeto KiCad. Instalação e compatibilidade no Mac ainda não testadas.

07. KiCad MCP — fsbondtec
Tipo: MCP local para KiCad
Link / fonte: https://github.com/fsbondtec/kicad-mcp
Finalidade: Integração declarada para Mac, Windows e Linux.
Observações: O README usa exemplos com Claude Desktop. Candidato para avaliar no Mac; instalação não realizada.

08. MCP-Kicad — unmateria
Tipo: MCP para esquemas KiCad
Link / fonte: https://github.com/unmateria/MCP-Kicad
Finalidade: Propõe criar e editar esquemas usando um cliente de IA.
Observações: O autor declara testes em Claude Desktop e Claude Code. Projeto comunitário; não testado por nós.

09. LTspice MCP — Cognitohazard
Tipo: MCP para simulação SPICE
Link / fonte: https://github.com/Cognitohazard/ltspice-mcp
Finalidade: Integra projeto, simulação e análise de circuitos usando LTspice ou ngspice.
Observações: Requer conferir o simulador instalado e a configuração do cliente. Compatibilidade prática no Mac não validada nesta pesquisa.

10. spicelib-mcp — lucasgerads
Tipo: MCP para simulação SPICE
Link / fonte: https://github.com/lucasgerads/spicelib-mcp
Finalidade: Expõe simulações ao Claude por meio da biblioteca spicelib.
Observações: Alternativa ao LTspice MCP. Requer um simulador compatível; não instalado ou testado.

11. PCB Reverse Engineering — ShadowsKeep
Tipo: Plugin para Claude Code
Link / fonte: https://github.com/ShadowsKeep/pcb-reverse-engineering
Finalidade: Propõe juntar fotos de placas, identificar elementos, acompanhar trilhas e exportar para KiCad.
Observações: Documentado como plugin do Claude Code. Não assumir instalação direta como extensão do Claude Desktop. Resultados precisam de conferência elétrica.

FERRAMENTAS DE RECONSTRUÇÃO DE PLACAS E ANÁLISE

12. PCB Retrace — dev-lab
Tipo: Engenharia reversa de PCB no navegador
Link / fonte: https://github.com/dev-lab/pcb-retrace
Finalidade: Mapeamento de componentes e conexões a partir de fotografias, união de imagens e exportação para KiCad.
Observações: Candidato prioritário para documentar as placas Contex. Não testado com nossas fotografias.

13. PCBRE
Tipo: Reconstrução manual e semiautomática de PCB
Link / fonte: https://github.com/pcbre/pcbre
Finalidade: Ferramentas para auxiliar a reconstrução de conexões de placas.
Observações: Encontrado na pesquisa; requisitos e instalação atuais ainda precisam de avaliação.

14. re:trace — ericrihm
Tipo: Engenharia reversa de PCB com IA
Link / fonte: https://github.com/ericrihm/retrace
Finalidade: O repositório propõe análise de fotos, identificação de interfaces e orientação de investigação.
Observações: Achado complementar. Capacidades anunciadas pelo autor não foram verificadas em bancada.

15. PulseView / sigrok
Tipo: Análise de sinais
Link / fonte: https://sigrok.org/wiki/PulseView
Finalidade: Interface para aquisição e análise com instrumentos compatíveis, incluindo analisadores lógicos.
Observações: Repositório: https://github.com/sigrokproject/pulseview . Exige hardware compatível e níveis elétricos adequados; não substitui osciloscópio para medir ripple da fonte.

PROJETOS RELACIONADOS A SCANNERS

16. Contex Scanning — MerlijnWajer
Tipo: Digitalização Contex em Linux/Wine
Link / fonte: https://github.com/MerlijnWajer/contex-scanning
Finalidade: Usa bibliotecas do fabricante e código do SDK para digitalização por linha de comando, com foco no IQ FLEX.
Observações: O README indica documentação em outra branch. Não comprova suporte ao HP 815mfp ou solução para a placa FireWire.

17. Project Gigapixel — Linear CCD Camera
Tipo: Engenharia reversa de sensor de scanner
Link / fonte: https://hackaday.io/project/202945-project-gigapixel-linear-ccd-camera
Finalidade: Controle direto de sensores e eletrônica de scanners Epson para construir uma câmera de varredura linear.
Observações: Referência de método para estudar sensores e temporização. O hardware é diferente das câmeras Contex/Hawk.

FONTES, CONVERSORES E PROJETOS DE REFERÊNCIA

18. DC-DC Step Down on XL4016
Tipo: OSHWLab / conversor DC-DC
Link / fonte: https://oshwlab.com/alikut99/dc-dc-step-down-on-xl4016
Finalidade: Projeto com esquema, PCB e lista de componentes.
Observações: A página não comprova corrente contínua, estabilidade ou adequação ao scanner. Precisa de revisão e teste sob carga.

19. XL4016 — modelo de simulação
Tipo: OSHWLab / simulação
Link / fonte: https://oshwlab.com/andyfierman/xl4016
Finalidade: Circuito de teste e modelo SPICE do XL4016.
Observações: Referência de simulação, não uma fonte pronta validada para o HP 815mfp.

20. STM32 Buck-Boost Digital Power Source
Tipo: OSHWLab / fonte digital
Link / fonte: https://oshwlab.com/hawaii0707/stm32-based-synchronous-rectific
Finalidade: Autor disponibiliza esquema, PCB, firmware e modelo de gabinete; declara limites de até 48 V e 10 A.
Observações: Confirmar combinações de tensão, corrente e potência possíveis. Complexidade maior que uma substituição simples e econômica.

21. Smart Stepdown Converter with ESP32
Tipo: OSHWLab / controle de alimentação
Link / fonte: https://oshwlab.com/isnannabawi/esp32-10a-dc-power-controller
Finalidade: Conversor programável com monitoramento de tensão e corrente e controle por ESP32.
Observações: Corrente útil e desempenho não validados nesta pesquisa. Conferir permissões de reprodução e licença na página.

22. Smart Battery, Smarter Power Pack
Tipo: Hackaday.io / estágio LM3150
Link / fonte: https://hackaday.io/project/5770/logs
Finalidade: Registro de um conversor configurado para 5 V e 6,6 A.
Observações: A publicação daquele estágio descreve desenvolvimento; não usar como comprovação de uma placa final testada a 10 A.

23. ATX Power Supply Conversion for Bench Usage
Tipo: Hackaday.io / reaproveitamento de fonte
Link / fonte: https://hackaday.io/project/1168/instructions
Finalidade: Conversão de fonte de computador em alimentação de bancada com acesso a várias saídas.
Observações: Pode orientar testes econômicos. Saídas ATX nominais não garantem compatibilidade com tensões e partida do scanner.

24. LM2596 Buck Converter 5V
Tipo: Flux / conversor 12 V para 5 V
Link / fonte: https://www.flux.ai/vasy_skral/lm2596-buck-converter-5v
Finalidade: Projeto público com esquema, PCB e lista de materiais.
Observações: O LM2596 é um regulador de 3 A; não atende a uma saída que exija 10 A. Referência do fabricante: https://www.ti.com/product/LM2596 .

25. DC-DC — red-scorp
Tipo: GitHub / família de conversores
Link / fonte: https://github.com/red-scorp/DC-DC
Finalidade: Projetos LM3150 para 5 V e 3,3 V e versões ajustáveis, com esquemas, placas, materiais e arquivos de fabricação.
Observações: Autor declara 5 A com pico de 10 A nas versões citadas. Prioridade alta para estudar arquitetura modular; pico de 10 A não significa 10 A contínuos.

26. PSU DC 12V to 3V3-5V Ver2.1
Tipo: GitHub / alimentação com duas saídas
Link / fonte: https://github.com/anguyen2057/PSU_DC_12V_to_3V3-5V_Ver2.1
Finalidade: Conversão de 12 V para 5 V e 3,3 V, com filtros pi e reguladores adicionais para circuitos sensíveis.
Observações: Referência para filtragem; corrente disponível e desempenho prático não confirmados.

27. TPS51397AEVM
Tipo: Texas Instruments / referência de 10 A
Link / fonte: https://www.ti.com/tool/TPS51397AEVM
Finalidade: Placa de avaliação com saída de 5 V e documentação de esquema, layout, lista de componentes, partida e ripple.
Observações: Faixa de saída ajustável do dispositivo até 5,5 V. O projeto exige layout e montagem adequados; custo de reprodução não cotado. Manual: https://www.ti.com/lit/ug/sbvu066a/sbvu066a.pdf .

28. LM3150-500EVAL
Tipo: Texas Instruments / referência 3,3 V e 10 A
Link / fonte: https://www.ti.com/tool/LM3150-500EVAL
Finalidade: Projeto com entrada de 6–24 V, saída de 3,3 V e corrente de 0–10 A.
Observações: PCB original de quatro camadas. Prioridade alta como referência elétrica. Manual: https://www.ti.com/lit/pdf/SNVA371 .

29. Power Supply 5V — MP1584
Tipo: OSHWLab / conversor auxiliar
Link / fonte: https://oshwlab.com/aikopras/power-supply-mp1584
Finalidade: Projeto de saída 5 V criado para testar o MP1584 e a montagem pela JLCPCB.
Observações: Não comprova capacidade para alimentar o scanner completo.

30. TPS54331 Buck Converter 3.3V
Tipo: Flux / conversor auxiliar
Link / fonte: https://www.flux.ai/vasy_skral/tps54331-buck-converter-3p3v~hwt
Finalidade: Esquema, PCB e lista de materiais para saída de 3,3 V.
Observações: Referência editável; capacidade e adequação devem ser conferidas no conjunto de componentes e no datasheet.

31. 12VAC Dual-Output Buck Power Supply PCB
Tipo: GitHub / fonte dupla de baixa corrente
Link / fonte: https://github.com/tb8-5/12VAC-Dual-Output-Buck-Power-Supply-PCB
Finalidade: Saídas de 5 V e 3,3 V; arquivos KiCad, simulações e registros de bancada.
Observações: Autor estima teto prático de 0,75–1 A por saída. Validação publicada em carga leve; não serve como referência de 10 A.

32. SMPS Reverse Engineering
Tipo: GitHub / esquemas reconstruídos de fontes
Link / fonte: https://github.com/atechofficials/smps-reverse-engineering
Finalidade: Coleção de fotos e esquemas de fontes AC-DC; inclui pasta de fonte 24 V e 10 A.
Observações: Referência para reconstrução e documentação da fonte original. Não é esquema confirmado da fonte Contex.

33. 2-Phase Synchronous Digitally Controlled Buck Converter
Tipo: GitHub / protótipo com STM32
Link / fonte: https://github.com/Blaze-Pascal/EKA-PiF-MCU_PSU
Finalidade: Conversor de duas fases com arquivos KiCad e firmware e testes descritos pelo autor.
Observações: O próprio README registra queda de tensão sob carga e melhorias pendentes de controle e proteção. Referência experimental, não substituição pronta.

34. 24V to 5V 50W Buck Converter — HakanD1
Tipo: GitHub / projeto simulado
Link / fonte: https://github.com/HakanD1/24v-to-5v-50w-buck-converter-stm32
Finalidade: Projeto com KiCad, firmware e simulação, com meta de saída 5 V e 10 A.
Observações: O autor informa que os arquivos NÃO foram fabricados; verificados apenas por projeto e simulação. Prioridade baixa para obter uma solução imediata.

35. WD2002SJ Bench Power Supply
Tipo: Hackaday.io / módulo LTC3780
Link / fonte: https://hackaday.io/project/109222-wd2002sj-bench-power-supply
Finalidade: Documentação e referências para adaptar módulo buck-boost comercial à bancada.
Observações: Projeto suspenso pelo autor. Valores antigos na página são históricos; não representam preço atual nem validação do nosso uso.

INSTRUMENTOS E PROJETOS PARA DIAGNÓSTICO

36. ATX Power Supply Tester
Tipo: Hackaday.io / testador de fontes
Link / fonte: https://hackaday.io/project/174062-atx-power-supply-tester
Finalidade: Mede e exibe várias saídas de fonte ATX; inclui arquivos e lista de componentes.
Observações: Útil como referência de monitoramento. Medir tensão média não caracteriza sozinho ripple ou transientes de partida.

37. Electronic Load — Dominik Workshop
Tipo: GitHub / carga eletrônica
Link / fonte: https://github.com/Dominik-Workshop/electronic-load
Finalidade: Projeto aberto com modos de corrente, potência, resistência, degrau de carga e teste de bateria, além de aplicativo para PC.
Observações: Autor especifica até 8 A e 200 W contínuos. Bom candidato para estudar testes de queda de tensão; não testa 10 A dentro do limite declarado.

38. Dynamic Electronic Load
Tipo: Hackaday.io / carga eletrônica
Link / fonte: https://hackaday.io/project/195380-dynamic-electronic-load
Finalidade: Projeto de até 10 A na faixa de baixa tensão, com esquema e referências de fabricação.
Observações: Autor relata teste até 185 W e estima cerca de US$ 200 na página. Esse valor é do projeto, não cotação atual; avaliar custo antes de reproduzir.

39. eload2 — shufps
Tipo: GitHub / carga eletrônica
Link / fonte: https://github.com/shufps/eload2
Finalidade: Arquivos KiCad, Gerbers, firmware e ferramentas Python; autor relata teste de 12 V e 10 A por aproximadamente 15 minutos.
Observações: Repositório arquivado. Há erro conhecido no ajuste de corrente; exige calibração e revisão.

40. UARTfind
Tipo: GitHub / identificação de saída serial
Link / fonte: https://github.com/kittennbfive/UARTfind
Finalidade: Hardware e software para localizar possíveis sinais UART e estimar baud rate em placas sem documentação.
Observações: O autor exige verificar níveis de tensão com osciloscópio antes de conectar um adaptador. Não comprova que o J12 do scanner seja UART TTL.

SUPORTE E PONTO DE PARTIDA DO PROJETO

41. Contex Technical Support
Tipo: Suporte oficial
Link / fonte: https://contex.com/technical-support/
Finalidade: Ponto de consulta a documentação, firmware e suporte de modelos legados.
Observações: Identificar o modelo exato antes de aplicar instruções de outro scanner.

42. Contex Scanner Parts
Tipo: Fornecedor de peças
Link / fonte: https://www.contexparts.com/
Finalidade: Fornecedor que anuncia peças de scanners Contex e marcas relacionadas, incluindo equipamentos legados.
Observações: Disponibilidade e preço precisam de consulta; nenhum orçamento ou contato foi enviado.

43. Contex Scanner Reverse Engineering — projeto do Rafael
Tipo: Repositório informado pelo usuário
Link / fonte: https://github.com/mullets/contex-scanner-reverse-engineering
Finalidade: Ponto de referência para organizar medições, fotos, esquemas e resultados da recuperação.
Observações: URL fornecida pelo Rafael. O conteúdo atual desse repositório não pôde ser lido na pesquisa web desta conversa.


