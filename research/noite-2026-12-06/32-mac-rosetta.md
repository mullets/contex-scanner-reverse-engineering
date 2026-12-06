# 32 — Scanner no macOS: Rosetta, kext da Contex e Mac PowerPC (6/dez/2026)

## Resumo
1. Não existe "WIDEsystem para Mac". No Mac, a Contex tinha o **WIDEcapture 2.0**, um plug-in do **Photoshop 7**, mais o **Scanner Maintenance para Mac**. Os dois só rodam em **Mac PowerPC com OS X 10.2.8 a 10.4**.
2. O pacote instala um driver de kernel (`ContexSBP2.kext`). O Rosetta **não roda kext** nem aplicativos que dependem de kext só para PowerPC. Então, no iMac Intel, o caminho "Rosetta" quase certamente falha. Falta conferir uma coisa: se esse kext tem código PPC ou só uma lista de "casamento" (kext sem código).
3. O HP 815mfp **não está** na lista de modelos do software Mac da Contex. Mesmo num Mac PPC, pode não ser reconhecido.
4. Não achei software da HP para Mac. O software da HP é o do PC do painel, com Windows XP.
5. Saída barata e útil: um **Mac mini G4 ou Power Mac G4/G5 usado** (cerca de R$ 650 no Mercado Livre) como **segundo teste independente** de FireWire. Como estação de produção, não recomendo.

## Achados

### A. O que a Contex oferecia para Mac
- **FATO.** A página WIDEcapture da Contex ainda tem o download da versão Mac 2.0 (`WFS_and_Drivers_2_0.dmg`) e da 1.2 (`wfs.sit`). https://contex.com/support/widecapture/
- **FATO.** O disco traz dois pacotes: o plug-in (`ContexOSX`, na pasta de plug-ins do Photoshop 7.0) e os drivers. Os drivers são `ContexAPI.Bundle` (em `/Library/Application Support/Contex`) e `ContexSBP2.kext` (em `/System/Library/Extensions`). O Mac reinicia depois de instalar. Requisito declarado: OS X 10.2 ou 10.3 e Photoshop 7.0. https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/WIDEcapture/Installation_instr_WideCapture_2-0.pdf
- **FATO.** As notas de compatibilidade dizem: só Macs PowerPC, OS X 10.2.8, 10.3 e 10.4. A tabela de FireWire lista Chroma/Crystal Tx 40, Cougar/Chameleon/Premier Tx 36, Hawk-Eye G36, G600 e outros. **Não cita HP.** O Scanner Maintenance para Mac roda por FireWire e USB. https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/WIDEcapture/Mac%20Compatability%20Notes.pdf
- **FATO (já no repositório).** A página XL & TX Series diz "Power PC Macintosh: 10.2.8, 10.3, 10.4 (Firewire Only)". `research/equivalentes-erros/10-firewire-codigo10.md`.
- **DEDUÇÃO.** O Hawk-Eye G36 da CAMP **está** na lista Mac. Para ele, um Mac PPC seria um caminho oficial (ver relatório 16).

### B. Rosetta no iMac branco
- **FATO.** Pela Apple, o Rosetta não traduz "Kernel extensions" nem "Applications that depend on one or more PowerPC-only kernel extensions". Apple, *Universal Binary Programming Guidelines*, cap. Rosetta (cópia): https://leopard-adc.pepas.com/documentation/MacOSX/Conceptual/universal_binary/universal_binary_exec_a/universal_binary_exec_a.html ; resumo em https://everymac.com/mac-answers/macintel-faq/what-is-rosetta-what-does-it-support.html
- **FATO.** O iMac branco Core 2 Duo (iMac5,1, fim de 2006) vai até o OS X 10.7.5. https://everymac.com/systems/apple/imac/specs/imac-core-2-duo-2.0-17-inch-specs.html
- **FATO.** No 10.6 o Rosetta é instalação opcional. No 10.7 a Apple o removeu. https://www.macluxpro.com/compatability.html ; https://www.experts-exchange.com/questions/27240730/Rosetta-for-Mac.html
- **DEDUÇÃO.** Para tentar Rosetta, o iMac teria de estar no 10.5 ou no 10.6 (com Rosetta instalado do DVD). No 10.7, impossível.
- **DEDUÇÃO.** O plug-in roda dentro do Photoshop. Se o Photoshop 7 (PPC) abrir no Rosetta, o plug-in PPC vai junto, no mesmo processo. **NÃO VERIFICADO:** se o Photoshop 7 roda bem no Rosetta. Não achei relato confiável. E a CAMP precisaria de uma licença do Photoshop 7.

### C. O kext: a pergunta que decide
- **FATO.** A Apple tem, desde o OS X 10.0, uma biblioteca de espaço de usuário para SBP-2 (`IOFireWireSBP2Lib`). Ela faz login, logout, reconexão e envio de comandos (ORBs) a partir de um aplicativo comum. https://developer.apple.com/documentation/iokit/iofirewiresbp2libluninterface e https://developer.apple.com/documentation/iokit/iofirewiresbp2liblogininterface
- **FATO.** É comum usar um "kext sem código" (só o Info.plist) para tirar o aparelho do driver padrão da Apple, com prioridade de casamento maior. https://stackoverflow.com/questions/33545656/codeless-kext-for-usb-storage-device
- **DEDUÇÃO.** O `ContexSBP2.kext` pode ser de dois tipos:
  - **com código PPC:** não carrega no Intel. Fim do caminho Rosetta.
  - **sem código** (só Info.plist): carrega em qualquer processador. Aí o trabalho real estaria no `ContexAPI.Bundle`, em espaço de usuário, e o Rosetta poderia traduzi-lo.
- **NÃO VERIFICADO.** Qual dos dois é. Não consegui baixar o .dmg daqui (o proxy bloqueia o servidor S3 da Contex).
- **DEDUÇÃO.** Mesmo no melhor caso, sobra o problema do item A: o software precisa aceitar o ID do 815mfp. O nome que o Mac lê na Config ROM é o da HP, não o de um Contex Tx.

### D. HP
- **FATO.** A HP documenta o software do scanner como "Windows XP Based Scanner Software", do PC com tela de toque. https://support.hp.com/dk-da/document/c00690973
- **NÃO VERIFICADO.** Não achei nenhum software da HP para Mac para o 815mfp/4200. Pela arquitetura (PC próprio no painel), é provável que nunca tenha existido.

### E. Mac PowerPC usado no Brasil
- **FATO.** No Mercado Livre há Power Mac G4 Quicksilver usado por R$ 649,90, e anúncios de Mac mini G4 1,33 GHz com OS X 10.4.11 e Power Mac G5. https://lista.mercadolivre.com.br/cpu-power-mac-g5-apple ; https://www.mercadolivre.com.br/apple-mac-mini-g4-133-ghz/up/MLBU3930365705
- **DEDUÇÃO.** Todos têm FireWire 400. Mac mini G4 e Power Mac G4 rodam o 10.4, que está dentro da lista da Contex. Preço de um teste: R$ 400 a 900, mais o Photoshop 7 (usado, licença antiga) para escanear. Para o Scanner Maintenance, o Photoshop não é necessário.
- **DEDUÇÃO.** Emuladores de PPC (QEMU, SheepShaver, PearPC) não repassam FireWire. Não servem.

## O que isso muda para a CAMP
1. **Não gastar tempo com Rosetta antes de um teste de 5 minutos.** No iMac, baixar `WFS_and_Drivers_2_0.dmg` (link no item A) e abrir sem instalar. Abrir o pacote `ContexDrivers.pkg` com o Pacifist ou com `pkgutil --expand` (10.6+). Olhar se o kext tem a pasta `Contents/MacOS`. Se tiver, rodar `file` (ou `lipo -info`) no binário dela. "ppc" sozinho = caminho morto no Intel. Sem a pasta = kext sem código, vale continuar. Fazer o mesmo com o `ContexAPI.Bundle`.
2. **Antes disso, o teste mais valioso no iMac continua sendo o `ioreg`** do relatório 03, Passo 1. Ele diz se o macOS faz login SBP-2 sozinho. Se fizer, o caminho bom no Intel é um programa próprio em espaço de usuário (relatório 04, seção D), não o software antigo da Contex.
3. **Mac PPC só como ferramenta de diagnóstico, e de preferência pensando no Hawk-Eye G36**, que está na lista Mac da Contex. Se surgir um Mac mini G4 com 10.4 barato (até ~R$ 500), rodar o Scanner Maintenance para Mac no Hawk e depois no 815mfp. Se o Hawk funcionar e o 815mfp não for listado, é o ID da HP, não o FireWire.
4. **Não adotar Mac PPC como estação de produção:** OS X 10.4 sem atualizações de segurança, Photoshop 7, peças velhas. A estação de produção deve ser o XP no iMac (kit do repositório) ou Linux.
5. **Para o kit do repositório (sessão principal):** acrescentar uma nota curta em `docs/pt-BR/kit-xp-imac.md`: "Rosetta não roda kext; o software Mac da Contex é só PowerPC 10.2.8–10.4 e não lista o 815mfp."

## Fontes
- Contex, página WIDEcapture: https://contex.com/support/widecapture/
- Contex, instruções do WIDEcapture 2.0 para Mac (PDF): https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/WIDEcapture/Installation_instr_WideCapture_2-0.pdf
- Contex, notas de compatibilidade Mac (PDF): https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/WIDEcapture/Mac%20Compatability%20Notes.pdf
- Apple, Universal Binary Programming Guidelines, Rosetta (cópia): https://leopard-adc.pepas.com/documentation/MacOSX/Conceptual/universal_binary/universal_binary_exec_a/universal_binary_exec_a.html
- EveryMac, o que é o Rosetta: https://everymac.com/mac-answers/macintel-faq/what-is-rosetta-what-does-it-support.html
- EveryMac, iMac Core 2 Duo 2.0 17" (iMac5,1): https://everymac.com/systems/apple/imac/specs/imac-core-2-duo-2.0-17-inch-specs.html
- Rosetta opcional no 10.6 / removido no 10.7: https://www.macluxpro.com/compatability.html ; https://www.experts-exchange.com/questions/27240730/Rosetta-for-Mac.html
- Apple, IOFireWireSBP2Lib: https://developer.apple.com/documentation/iokit/iofirewiresbp2libluninterface ; https://developer.apple.com/documentation/iokit/iofirewiresbp2liblogininterface
- Kext sem código: https://stackoverflow.com/questions/33545656/codeless-kext-for-usb-storage-device
- HP, software do scanner baseado em Windows XP: https://support.hp.com/dk-da/document/c00690973
- Mercado Livre: https://lista.mercadolivre.com.br/cpu-power-mac-g5-apple ; https://www.mercadolivre.com.br/apple-mac-mini-g4-133-ghz/up/MLBU3930365705
- Repositório: `research/equivalentes-erros/10-firewire-codigo10.md`, `docs/pt-BR/hp815mfp-registro-de-testes.md` (linhas 15 e 17); relatórios desta pasta 03, 04 e 16.
