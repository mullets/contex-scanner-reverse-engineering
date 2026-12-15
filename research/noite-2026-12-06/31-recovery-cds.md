# 31 — CDs de recuperação do PC do painel (HP80_CD1 / HP80_CD2)

## Resumo
- A CAMP já tem as duas imagens ISO (HP80_CD1 e HP80_CD2). Elas restauram o PC da tela de toque (Advantech PPC-153T) com Windows 2000 e o software HP/Contex.
- Ninguém descreve em público **o que tem dentro** das ISOs (tipo de imagem, lista de arquivos). Não consegui baixar para olhar: a rede desta sessão bloqueia o Dropbox. O primeiro passo é abrir as ISOs no Mac, sem gravar nada (roteiro abaixo, 15 min).
- Para tirar o INF e o driver do scanner existem dois caminhos: (a) se a imagem for aberta ou um formato conhecido, extrair direto; (b) restaurar numa máquina virtual sem rede e sem scanner, e copiar os arquivos. O caminho (b) sempre funciona (relato do Kiran Otter).
- Atenção: os CDs **não resolvem o Code 10 sozinhos**. O mesmo scanner já dava Code 10 no PC de painel original, com Windows 2000 (post da HP Community, nov/2024).

## Achados

### 1. O que são os CDs
- **FATO.** São 2 ISOs, uma por CD, que restauram o PC da tela de toque ao estado de fábrica com Windows 2000. Fonte: Copytechnet, tópico 90383, post de pgodfrey (mar/2022). https://www.copytechnet.com/forum/tech-support/hp/90383-hp-designjet-4000-scanner-recovery-system-software
- **FATO.** Há CDs físicos de 2004 e de 2005 com o título "HP DESIGNJET 815MFP / HP DESIGNJET SCANNER 4200 SYSTEM RECOVERY CD-ROM" (usuário wav, out/2023). Mesma fonte, página 2.
- **FATO.** O Rafael recebeu os links em 20/nov/2024 e confirmou que funcionam. Mesma fonte, página 2. (Os links não são repetidos aqui, regra 5.)
- **FATO.** Kiran Otter: dá para restaurar a imagem num disco vazio de **outro PC**, e ele já fez numa **máquina virtual**. O PC precisa ter driver de Windows 2000 para a placa FireWire. Mesma fonte, post #10 (ago/2020).
- **FATO.** As versões do software do sistema citadas pela HP vão de 2.1 a 6.0 (relatório 21). **NÃO VERIFICADO:** qual versão está nas ISOs da CAMP. A HP diz que a 3.0.1 tem uma falha de "scanner not found" e sugere um CD anterior a ela (relatório 21, c00264132).
- **NÃO VERIFICADO.** O formato interno (Norton Ghost, PowerQuest DriveImage, cópia de arquivos com instalação automática, etc.). Nenhuma fonte pública diz. Tentei baixar as ISOs para conferir: o proxy desta sessão recusou o Dropbox (HTTP 403). Não forcei.

### 2. Em que hardware a imagem foi feita
- **FATO.** O PC do painel é a peça HP **Q1278-60008**, "modelo PPC-153T": computador + tela de toque, com disco, CD e disquete. Fonte: LPS Computer (vende recondicionado por US$ 491). https://www.lpscomputer.com/products/q1278-60008-designjet-815mfp-4200-scanner-pc-touch-screen
- **FATO.** O PPC-153T é um painel Advantech de 15" com CPU Intel soquete 370, BIOS Award, chipset Intel, IDE PCI (dois conectores), disco de 2,5", um slot PCI/ISA e Ethernet 10/100. Fontes: manual Advantech (ManualsLib, p. 23) https://www.manualslib.com/manual/3393345/Advantech-Ppc-153t.html?page=23 e loja Advantech https://buy.advantech.eu/PPC-153T-308/PPC-153T/PPC-153T/system-308.htm
- **FATO (repositório).** A placa FireWire desse PC é PCI, VIA VT6306, de 2005 (foto; `docs/pt-BR/hp815mfp-atualizacoes-2026-12-05.md` §4). Ela ocupa o único slot.
- **NÃO VERIFICADO.** O modelo exato do chipset Intel. Um anúncio no eBay cita a placa-mãe PCM-9571, mas não conferi.
- **DEDUÇÃO.** A imagem traz drivers de vídeo, rede e tela de toque desse painel, e a pilha FireWire padrão do Windows 2000 (o VT6306 usa o driver OHCI genérico da Microsoft, relatório 27). Então o disco precisa ser IDE comum (ou emulado como IDE). Num PC moderno com SATA em modo AHCI, o Windows 2000 costuma travar na partida (tela azul de disco). Em máquina virtual com controlador IDE isso não acontece.

### 3. Onde está o INF do scanner
- **FATO (repositório).** O ID de hardware que o INF da Contex/HP espera é `SBP2\HP______&SCANNER_________&CMDSETID104D8`, no arquivo `ctxwia.inf` ("HP Scanner (1394)") (`docs/pt-BR/kit-xp-imac.md`; relatório 02).
- **DEDUÇÃO.** No Windows 2000 não existe "DriverStore". Depois de instalado, o INF fica copiado como `C:\WINNT\inf\oemN.inf` (mais um `.pnf`), e o driver em `C:\WINNT\system32\drivers\`. O registro do Windows 2000 fica em `C:\WINNT\setupapi.log`. O original costuma estar também numa pasta do programa (Program Files).
- **DEDUÇÃO.** Procurar o texto `CMDSETID104D8` acha o INF certo em segundos, qualquer que seja o nome do arquivo.

### 4. Cuidados
- **FATO.** A HP manda não formatar o disco do PC do painel e não mexer na segunda partição (`D:\Images`) (c00700927, relatório 21). Se a CAMP tiver o disco original, fazer uma imagem dele inteira antes de qualquer coisa.
- **FATO.** Se o CD de recuperação não der partida, a HP manda ver se há senha na BIOS (c00046654, relatório 21).
- **FATO.** O disco de 2,5" desse PC costuma falhar por calor (Kiran, 2014, tópico 90383).
- **FATO.** O software usa um usuário padrão "BCC" sem direito de administrador (c01371327; relatório 01 A3/A4).
- **DEDUÇÃO.** Os pacotes de sistema da HP podiam atualizar o firmware do scanner a partir do painel (relatório 21). **Não ligar o scanner** à máquina restaurada até saber se há rotina de firmware automática. Nosso firmware é 6G_1094; não arriscar troca.
- **DEDUÇÃO.** Windows 2000 sem atualizações: **nunca** ligar à internet. Rede só se for isolada.
- **FATO (repositório).** O Code 10 já aparecia no PC de painel original com Windows 2000 (`research/psu/10-firewire-and-supply-noise.md`, post HP Community de 19/nov/2024). Então restaurar o painel não é a cura do Code 10. Serve para (1) ter o driver e o INF certos e (2) comparar com uma placa FireWire TI.

## O que isso muda para a CAMP

1. **Abrir as ISOs sem restaurar (Mac ou Linux, 15 min, custo zero).** Só leitura:
   - Conferir o tamanho e o tipo: `file HP80_CD1.iso` e `hdiutil imageinfo` (Mac).
   - Listar o conteúdo: dar dois cliques na ISO (o Mac monta como CD), ou `7z l HP80_CD1.iso`, ou `isoinfo -l -i HP80_CD1.iso`.
   - Teste rápido: `grep -a -c CMDSETID104D8 HP80_CD1.iso HP80_CD2.iso`. Se der mais que zero, o INF está aberto dentro da ISO e dá para extrair direto.
   - O que procurar na lista: arquivos `.GHO`/`.GHS` (Ghost), `.PQI`/`.002` (PowerQuest), `.TIB` (Acronis), pastas `I386` e `$OEM$` (instalação automática), ou pastas com `.inf`. Anotar e trazer a lista (sem número de série) para o repositório.
2. **Se for Ghost ou PowerQuest:** procurar no próprio CD o programa de explorar imagem (o Ghost tinha o "Ghost Explorer"). **NÃO VERIFICADO** se vem no CD; não baixar de sites duvidosos.
3. **Caminho que sempre funciona: restaurar numa VM (1–2 h).** VirtualBox ou QEMU no Mac/PC, disco virtual de 20 GB, controlador IDE, sem rede, sem USB, sem scanner. Dar partida pela ISO 1 e seguir. Depois, desligar a VM e abrir o disco virtual (7-Zip lê VDI/VHD) para copiar: `C:\WINNT\inf\oem*.inf`, os `.sys` citados no INF, `C:\WINNT\setupapi.log`, a pasta do programa HP/Contex, e a versão do sistema mostrada na área de trabalho.
4. **Usar o que sair daí:** comparar o INF do painel com o `ctxwia.inf` do WIDEsystem 3.9.1 (mesmo ID? mesmo driver?). Esse INF vira o "pacote certo" para o XP do iMac e para os testes dos temas 30, 35 e 37.
5. **Só depois, se quiser uma estação Windows 2000 real:** PC antigo com IDE (ou SATA em modo IDE na BIOS) e placa FireWire com chip TI que tenha driver de Windows 2000. Não usar a placa VIA.
6. **Guardar as ISOs** no QNAP com hash (sha256) e não publicar em lugar nenhum (regra 5).

## Fontes
- Copytechnet, tópico 90383, páginas 1 e 2: https://www.copytechnet.com/forum/tech-support/hp/90383-hp-designjet-4000-scanner-recovery-system-software e .../page2
- LPS Computer, Q1278-60008 (PPC-153T): https://www.lpscomputer.com/products/q1278-60008-designjet-815mfp-4200-scanner-pc-touch-screen
- Advantech PPC-153T, manual (ManualsLib p. 23): https://www.manualslib.com/manual/3393345/Advantech-Ppc-153t.html?page=23
- Advantech eStore, PPC-153T: https://buy.advantech.eu/PPC-153T-308/PPC-153T/PPC-153T/system-308.htm
- Manual de serviço HP CC800ps/815mfp/4200 (só a parte que o leitor de PDF extraiu; traz uma tabela de erros de BIOS da tela de toque, sem procedimento de recuperação): https://cdn.shopify.com/s/files/1/1083/1086/files/cc800ps_cc815mfp_4200_Service_Manuals.pdf
- Documentos HP já citados no relatório 21: c00700927, c00046654, c00264132, c01371327
- Repositório: `docs/pt-BR/hp815mfp-atualizacoes-2026-12-05.md` §4; `docs/pt-BR/kit-xp-imac.md`; `research/psu/10-firewire-and-supply-noise.md`; relatórios 01, 02, 21, 27 desta pasta

## Atualização 14/dez/2026 23h — busca mundial (agente das línguas não inglesas)
- FATO: elektroda.pl, tópico 4122165 (16/05/2025), https://www.elektroda.pl/rtvforum/topic4122165.html — o usuário **ABLublin** ("Photocopiers specialist") responde "Mam System Recovery cena to 1500,-" (tem o System Recovery, preço 1500, provavelmente PLN). Em 2013 vendia discos prontos para a DesignJet 800ps (topic2605882). Contato só por mensagem privada (exige conta). NÃO VERIFICADO: versão, se é CD original ou imagem.
- FATO: forum.ixbt.com topic 13:51471 — usuário roman4116 (Moscou, dez/2025) tem um 815mfp funcionando e um T1100. Possível contato para comparar versão/imagem do disco do painel.
- Sem achado em russo (rom.by, printeros, cartridge.ru, ru-board), alemão, espanhol, português, italiano, francês, chinês, japonês, coreano, turco; nenhum anúncio do CD em Mercado Livre, Avito, Allegro.
- Pista para a frente inglesa: HP h30434 "System Recovery DVD T1100 MFP".
- 14/dez 23h (agente das lojas): FATO — eBay EUA, loja EVM Co, https://www.ebay.com/itm/297618605837 : "HP Designjet 815MFP scanner hard drive for PPC-153T computer p/n Q1277-60056", US$ 159,99 (aceita oferta), anúncio ativo (18/09/2025 a 18/12/2026), Win2000, "tested on original 815MFP". NÃO VERIFICADO: versão do software (perguntar ao vendedor), se Q1277-60056 é o número certo para o 815mfp (PartsHere lista para 4500/820mfp/T1100mfp, "Discontinued"). LPS Q1278-60008 hoje US$ 491,36 (PC com HD e software, versão não informada). Número de peça do CD de recuperação: não achado (guia bpp03946 cita "system recovery CD-ROM" sem número). Contex/Global Scanning: nada.
- 14/dez 23h (agente dos fóruns em inglês): nenhuma versão nova nem link. Pistas: Copytechnet 105925 (pgodfrey, 2016: PC original Win2000 Pro, P3 850 MHz, 256 MB; passou para XP com driver ELO serial 5.5.3); Copytechnet 99935 (Kiran Otter passou imagens de disco do Win2000 original; versão desconhecida); HP Community 5484238 (2016): CD "HP Designjet Scanner Software" **part number Q1279-61001** (loja de peças HP; HP manda procurar a Contex); doc HP **c00042766** "815mfp and Scanner 4200 – New Software Update Version 2.4.3" (não lido; abrir no navegador); PartsHere Q1280A: touch screen Q1278-60008 / Q1278-69066 (troca).
- 14/dez 23h (agente da documentação oficial): FATO — versões do sistema: 2.1 (fábrica) → 2.4.3 (c00042766: japonês/coreano, correções de JI.exe, corte 42", perfis, autosize) → 2.5 (a partir daqui o firmware do scanner é atualizado pelo "Update System CD") → 2.6.4 (contador da lâmpada) → 3.0.1 (falha "scanner not found", c00264132) → 4.0+ (c00504828) → versão "Windows XP based" (2006, c00690973). Nenhum documento diz qual versão corrige o "scanner not found" nem qual WIDEsystem vem em cada uma. Atualizações eram pelo "HP Update CD" (antigo designjet.hp.com, link morto); nada em ftp.hp.com.
- Procedimento oficial (c00014033; guia bpp03938, Q1279-90011): CD "system recovery cd-rom hp designjet 815mfp hp designjet scanner 4200", inserir e religar o painel; opção 1 reinstala sem apagar imagens (perde rede/impressora). Manual de serviço "hp designjet scanner series" 2ª ed. fev/2004 (Scribd 518970983): para "No scanner found" → conferir cabo, rodar o **"Rescue Disk"**, depois trocar cabo e placa de interface; touch na COM4; senha do BIOS consta no manual (não reproduzida aqui). Peças do painel: placa-mãe Q1278-60034, HDD Q1278-60032, FDD Q1278-60035, SDRAM Q1278-60042, touch Q1278-60043, fonte Q1278-60044, placa PCI/ISA Q1278-60048. PN do CD: não achado (estaria na p. 3-26 do manual).
- **ATENÇÃO (dedução):** versões ≥2.5 podem atualizar o firmware do scanner a partir do CD — não ligar o scanner a um painel restaurado/atualizado sem saber disso (regra: não gravar firmware).
- Contex: contex.com/support/software-widesystem-older/ publica WIDEsystem 3.1.1 a 5.3.4 (5.0.1 = "Final XP Edition"); nada específico da HP.
- 14/dez 23h10 (agente dos arquivos): nenhuma imagem nova. Wayback/CDX de ftp.hp.com e contex.com sem nada do 815mfp; archive.org bloqueado no proxy. Copytechnet 90383 p.2 #18: usuário "wav" tem os CDs originais de 2004 e 2005 (perguntar versão/rótulo). Sugestão: CDX do Wayback com prodSeriesId=297079 pelo navegador.
- 14/dez 23h20 (busca direta no archive.org pelo Chrome, advancedsearch): termos 815mfp, "scanner 4200", "designjet 4200", Q1279-61001, HP80_CD1, contex+scanner/widesystem/wideimage, widesystem, jetimage, "815 mfp", "designjet scanner", cc800ps, "4500 scanner" → só manuais (815mfp, T1100/4500, Chameleon G600, ACS 4600, cc800ps printer service manual sem menção a recovery). **Nenhuma imagem de CD/software no archive.org.**
