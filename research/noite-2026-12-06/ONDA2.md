# Onda 2 (madrugada de 6/dez): pensar fora da caixa

Leia também REGRAS.md (valem todas) e, se o seu tema tiver relação, os relatórios 01–28 já prontos nesta pasta, para NÃO repetir o que eles acharam. O objetivo desta onda é achar caminhos não óbvios: soluções de outras áreas, gambiarras bem pensadas, pessoas e instituições, dinheiro, ferramentas. Ideias sem prova são bem-vindas, desde que marcadas como DEDUÇÃO ou IDEIA, com o primeiro teste barato que as confirmaria. Entregue em /home/claude/agents/noite/NN-tema.md.

## FireWire, Code 10 e computador
29 **pi-firewire** — Um computador pequeno com Linux e FireWire (Raspberry Pi 5/CM4 com PCIe, mini PC antigo, ThinkPad com ExpressCard) como "servidor de digitalização" em rede: viabilidade, placas FireWire TI vendidas no Brasil, custo, software (firewire-sbp2 + programa próprio ou VM).
30 **vm-passthrough** — Rodar o Windows 2000/XP original do painel HP (a CAMP tem os CDs de recuperação) numa máquina virtual com a placa FireWire repassada (Proxmox/VFIO, VMware ESXi, Hyper-V DDA). Funciona com 1394? Relatos? Passo a passo.
31 **recovery-cds** — Os CDs de recuperação do PC do painel HP 815mfp: o que contêm, em que hardware restaurar (driver de disco, chipset), como extrair os drivers e o INF do scanner sem restaurar (montar a imagem), cuidados (partição D:\Images).
32 **mac-rosetta** — Usar o scanner no macOS: WIDEsystem para Mac PowerPC (10.2.8–10.4) rodando no iMac Intel com Rosetta (10.5/10.6)? Drivers kext PPC não carregam, mas a Contex usava kext ou só IOKit em espaço de usuário? Há software HP para Mac? Alternativas (Mac PPC G4/G5 usado no Brasil como estação).
33 **nosy-sniffer** — Farejar o barramento FireWire durante o Code 10: driver Linux `firewire-nosy` (placas TI PCILynx TSB12LV21), analisadores baratos, captura com dois computadores; o que procurar na captura (self-ID, leitura da Config ROM, LOGIN ORB, resposta de status).
34 **sbp2-login-params** — Detalhes do login SBP-2 que mudam entre pilhas (Windows sbp2port, Linux firewire-sbp2, Apple IOFireWireSBP2): tamanho de ORB, max_payload, timeouts de login (mgt_ORB_timeout na Config ROM), reconnect; como cada pilha reage a um alvo que demora a responder. Cruzar com a Config ROM do firmware (relatório 14 e analysis/).
35 **config-rom-inf** — Montar a Config ROM real do scanner a partir do firmware e comparar com o que o INF da Contex/HP espera (IDs de hardware "SBP2\HP______&SCANNER_________&CMDSETID104D8"), explicando por que o Windows não instala sozinho e se isso pode causar Code 10.
36 **windows-tracing** — Ferramentas da Microsoft para ver por que um dispositivo 1394 dá Code 10: logs do setupapi (setupapi.log no XP, setupapi.dev.log no 7+), WPP/ETW do 1394ohci, Driver Verifier, `devcon status`, "Problem status" no Windows 8+. Roteiro para colher evidência no PC VIA e no XP do iMac.
37 **xp-legacy-stack** — Windows 7/10 32 bits com a pilha 1394 "legacy" + WIDEsystem 3.9.1/4.3.1/5.0.1: relatos de scanners SBP-2 funcionando assim; o que muda em relação ao XP; dá para ter uma estação moderna?
38 **ieee1394-over-usb** — Existe adaptador USB↔FireWire que funcione com SBP-2 (ex.: Unibrain, Firewire-USB bridges, "USB to 1394" de captura de vídeo)? Thunderbolt↔FireWire da Apple em Windows (Boot Camp em Mac com Thunderbolt)? Resposta honesta.

## Placa de interface e barramento interno
39 **j21-bus-capture** — Como capturar o barramento entre a SUC e a IMDB (conector J21/J1) com analisador lógico barato (clones Saleae 24 MHz, DSLogic, Pico como analisador): canais, velocidade necessária, como identificar sinais (CS, RD/WR, DMA, IRQ) sem esquema; o que isso permitiria (placa USB própria).
40 **usb-bridge-design** — Desenho conceitual de uma placa que substitua a IMDB01 imitando o TSB43AA82 para o firmware e falando USB/Ethernet com o PC (FPGA barata, RP2040/RP2350 com PIO, iCE40): o que o firmware espera do chip (registradores usados, a partir do firmware em /home/claude/fw e do datasheet do TSB43AA82), esforço, riscos.
41 **imda-donor** — Onde aparecem placas IMDA/IMEA/IMFA (Contex Tx, XL, Sx) no mundo e no Brasil (eBay, leilões, sucatas de órgãos públicos), preços históricos, e como pedir a um vendedor fotos que confirmem o ID da placa.
42 **scsi-path-cheap** — Se a IMDA aparecer: placas SCSI para PC no Brasil (Adaptec 29160/39160, LSI), cabos HD50, terminadores, Windows XP/7 com SCSI e WIDEsystem; custo total do caminho SCSI.

## Partida e fonte
43 **delay-relay-kit** — Montagem do "relé de partida atrasada" (relatório 24, teste T8) com peças vendidas no Brasil: módulo temporizador, relé de 30 A para 5 V/3,3 V, ou MOSFET de baixo Rds; esquema simples, custo, cuidados com o mag-amp sem carga.
44 **atx-adapter-product** — Transformar a "solução barata" (ATX + módulos) numa placa adaptadora aberta para a comunidade (outros donos de 815mfp/4200/Contex Tx no mundo): requisitos, custo na PCBWay, publicação no Hackaday/GitHub/Tindie.
45 **server-psu** — Fontes de servidor usadas (HP DPS-xxx, Dell) de 12 V, baratas no Brasil, + módulos DC-DC para 5,3/3,3/24 V: viabilidade, ruído, conector, custo comparado à HRP-150-24.
46 **thermal-inspection** — Câmera térmica barata (acessório de celular, InfiRay P2, Hikmicro) ou emprestada para achar conector/peça esquentando na partida e sob carga; onde alugar/emprestar em São Paulo; o que procurar na PPQ e no J18.
47 **auto-replug** — Gambiarra elegante: um ESP32 (já existe tools/esp32-monitor) + MOSFET que corta e religa o 5,3 V/3,3 V do J18 automaticamente quando a partida falha (detecta pelo LED/console). Riscos e quando NÃO fazer.
48 **reset-supervisor-mod** — Modificação mínima na SUCF01: supervisor de reset externo somado ao RESET (pino 110) por diodo, sem cortar trilha. Peças no Brasil, como achar o ponto de solda seguro, como desfazer.
49 **common-cause-hawk** — Comparar SUC (815mfp) e SUF (Hawk) para achar o circuito de reset/partida em comum (manuais FSG/MTM/001 e FSH/TSG/001 no ManualsLib/Scribd); se houver, uma correção serve para os dois.

## Câmera, calibração, HD Ultra, outros scanners da CAMP
50 **open-next-eval** — Avaliar o Open.NEXT (github Axotopia/contex_scanner_open) a fundo: o que já faz, com quais modelos, se o HD Ultra i3650 da CAMP tem Ethernet, riscos (bloqueio de gravação na flash), como testar só em leitura, e se o autor aceitaria ajuda.
51 **diy-it8-target** — Calibração do HD Ultra com alvo IT8 comprado (fabricantes de alvos IT8.7/2 e Q-60, preço, entrega no Brasil) ou impresso, via Open.NEXT ou outro fluxo; limites de qualidade para acervo.
52 **it8-lots** — A lista oficial de arquivos .it8 por lote de folha de calibração Contex: onde está, como identificar o lote numa folha, e se uma folha de outro scanner Contex (HD Ultra emprestada) serve com o .it8 dela.
53 **sd-one-flex** — Os outros dois scanners da CAMP: Contex SD One Plus 36 e Contex Flex A2 (ou similar). Interface, software, problemas típicos, folhas de calibração, peças; o que verificar primeiro.
54 **hawk-usb-test** — Roteiro para ligar o Hawk-Eye G36 por USB 2.0: qual Windows (32 bits), WIDEsystem 3.6.3 .zip, driver, firmware v79, cuidados para não gravar nada; o que o resultado diz sobre o problema de partida e câmera.
55 **ccd-reuse** — Se o 815mfp não tiver conserto: reaproveitar câmeras CCD, lentes, motor e chassi num scanner aberto (projetos como Project Gigapixel, scanners de livros, OpenFlexure), viabilidade realista.

## Firmware e console
56 **readonly-tests-map** — Mapear, no firmware (/home/claude/fw), todos os testes do menu oculto e comandos `show` que só leem e que ajudam no diagnóstico (versões, status de placas, erros, contadores), com a mensagem que cada um imprime. Lista branca para o j12_console.py.
57 **model-id-table** — Tabela de modelos do firmware 6G (GB67M, HC68A etc.): o que muda entre modelos (interfaces, câmeras), se o 815mfp poderia se apresentar como um Contex Tx comum (só pesquisa; NÃO propor gravar nada), e o que isso mudaria nos drivers.
58 **boot-without-imdb** — O que o firmware faz se a placa de interface não estiver presente ou falhar (erros, laço de inicialização, o que aparece no console). Ajuda a saber se tirar a IMDB é um teste seguro e útil.
59 **error-list-console** — Como obter a lista de erros ativos pelo console (comandos, formato), e o significado de cada código de erro do 6G (40-xx, 60-xx, 30-xx, 204, 220...) a partir do firmware e dos manuais.

## Pessoas, instituições, dinheiro
60 **contex-denmark** — A Contex é dinamarquesa (Allerød): ex-engenheiros, fóruns e grupos dinamarqueses, a Global Scanning (dona atual), arquivos públicos da Dinamarca com Contex; existe alguém ou algum documento técnico interno público? (só identificar, sem contato)
61 **sp-hackerspaces** — Hackerspaces, fab labs e laboratórios em São Paulo (Garoa Hacker Clube, Fab Lab Livre SP, laboratórios de eletrônica de FATEC/SENAI/Poli-USP/Mackenzie) que emprestem osciloscópio, analisador lógico, câmera térmica ou ajudem como projeto de alunos; contato público.
62 **university-project** — Transformar o conserto num projeto de extensão/TCC com universidade (engenharia elétrica, computação) ou curso técnico; modelos de parceria que já existem com acervos/museus; como propor.
63 **funding-heritage** — Editais e fundos para equipamento de digitalização de acervo no Brasil (Lei Rouanet/plano anual, ProAC, Fapesp, BNDES/Fundo Cultural, Iphan, Funarte, fundações privadas, embaixadas como a da Dinamarca, Fundação Getty/Mellon "archives"), prazos 2027, o que pode ser comprado.
64 **equipment-donation** — Como receber scanners de grande formato doados: empresas de engenharia/arquitetura trocando equipamento, órgãos públicos (doação de bens inservíveis: Decreto 9.373/2018, Reuse.gov/Doações), Receita Federal (mercadorias apreendidas), universidades; como a CAMP se habilita.
65 **brazil-archives-contex** — Arquivos, bibliotecas e museus no Brasil que usam ou usaram scanners Contex (Arquivo Público do Estado de SP, Biblioteca Nacional, FAU-USP, Arquivo Nacional, prefeituras): quem poderia trocar experiência, emprestar folha de calibração ou peças.
66 **global-owners** — Comunidade mundial de donos de HP 815mfp/4200/Contex Tx ainda ativos (Reddit, Copytechnet, VCFed, grupos de digitalização, archive.org): quem resolveu o Code 10 ou a partida e poderia ser consultado (pgodfrey, Kiran Otter, Plotterguy...). Só identificar e resumir.
67 **rental-service** — Alternativa temporária: alugar scanner ou contratar digitalização de grande formato em São Paulo enquanto o conserto não sai (Fast Scan, birôs), preço por prancha, para não parar o acervo.

## Ferramentas e método
68 **cheap-logic-analyzer** — Analisador lógico barato vendido no Brasil (clone Saleae 8 ch, DSLogic, Pico+sigrok) e como usar no J12 (via MAX3232/FTDI) e no RESET; vale comprar junto com o osciloscópio?
69 **bench-jig** — Montar a SUCF01 fora do scanner na bancada (com ATX, ventilação, sem câmeras/motores) para depurar partida e console mais rápido: o que a placa exige para ligar (ID switch, painel, smart card), riscos.
70 **xray-netlist** — Serviços em São Paulo para raio-X de placa (inspeção de BGA, laboratórios, até radiologia odontológica) e para levantar trilhas internas da SUCF01/IMDB01 sem destruir; custo e utilidade.
71 **phone-slowmo** — Usar câmera lenta do celular para registrar a sequência de LEDs do painel e da SUC na partida boa e na ruim (método, o que comparar).
72 **decision-tree** — Juntar todos os relatórios 01–28 numa árvore de decisão única para a bancada de segunda (cada teste → resultado → próximo passo), com custo e risco de cada ramo.

## Fora da caixa de verdade
73 **ai-vision-board** — Usar visão computacional nas fotos que já temos para montar um mapa das placas (identificação de componentes, leitura de marcações borradas com super-resolução), e quais ferramentas grátis fazem isso.
74 **acoustic-diagnosis** — Diagnóstico pelo som (bobinas cantando, ventoinha, relés, motores na partida boa vs ruim) e pelo cheiro/visual de capacitores; relatos em fontes chaveadas e scanners.
75 **firmware-emulator** — Emular o 386EX com o firmware 6G (QEMU/Bochs/Unicorn) para ver a inicialização e o que ele espera dos periféricos, sem tocar no scanner. Viabilidade e esforço (sem publicar o firmware).
76 **contex-api-modern** — A Contex/Global Scanning oferece hoje algum SDK, driver TWAIN/WIA genérico ou programa de "legacy support"/troca com desconto (trade-in) que valha pedir? Condições para instituições sem fins lucrativos.
77 **insurance-warranty** — Algum programa de garantia estendida, revenda com troca ou leasing de scanners de grande formato no Brasil que faça sentido para a CAMP comparado ao conserto.
78 **press-story** — A história (instituição sem verba recuperando scanners com IA e engenharia reversa) como pauta: veículos e programas que poderiam divulgar e atrair doação de equipamento ou peças (Hackaday blog, Olhar Digital, Folha, revistas de arquitetura).
