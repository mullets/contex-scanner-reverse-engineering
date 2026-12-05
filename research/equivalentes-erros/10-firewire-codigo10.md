# 10 — FireWire Código 10 e erro de câmera

English version: [10-firewire-codigo10.en.md](10-firewire-codigo10.en.md)

## Resumo (pt-BR)

- **FATO, o mais importante:** a Contex lista a família GB67D (Cougar 36 = Vidar Atlas 36, Chameleon 36, Tx, Sx, XL) como "descontinuada e sem suporte". O último pacote para ela é o **WIDEsystem 3.6.3 build 26795 (jan/2009)**, só para **Windows de 32 bits: 2000, XP, Server 2003 e Vista**. O Windows 7 não aparece na lista. A família irmã G600 recebeu o 3.9.1 com Windows 7, mas a GB67D não. O WIDEsystem atual (5.3.4, de 2017, ou o 7.x) não traz nenhum Cougar ou Chameleon na lista de scanners suportados.
- **FATO:** o driver Contex (`ctxwia.inf`) reconhece o scanner por IDs que contêm o texto da Config ROM: `SBP2\CONTEX__&SCANNER_00______&CMDSETID104D8`, `...SCANNER_BOOT...` e `SBP2\WFS_____&SCANNER...`. São os textos-padrão do firmware ("Contex", "Scanner 00", Command_Set 0x0104D8). **Dedução:** se a unidade HP anunciar "hp"/"815mfp", o INF da Contex não casa com ela, e quem instala é o INF do software HP 3.0.1. Ter os dois pacotes instalados cria dois candidatos para o mesmo aparelho. Vale conferir em Detalhes → IDs de hardware qual texto aparece e qual INF foi usado.
- **FATO (Microsoft):** o Código 10 quer dizer que um driver *foi carregado e falhou ao iniciar*. Driver ausente dá Código 28. A receita da Contex ("ícone amarelo porque conectou antes de instalar") é para o caso de driver ausente. Por isso pode não ser a mesma falha.
- **FATO (KB 894480):** no XP SP1/SP2, aparelhos 1394 podem dar Código 10 ao ligar o PC, quando há um *bus reset* durante a enumeração. A correção é o `sbp2port.sys` 5.1.2600.2650. **Dedução:** o firmware do scanner provoca um bus reset a cada ~20 s quando não recebe comandos, o que combina com esse mecanismo. Há também a KB 319274 (Win2000: Código 10 ao conectar com o PC já ligado; corrigida no `ohci1394.sys` 5.0.2195.5032) e a KB 303382 (o `sbp2port` do Win2000 não tem Unsolicited Status Register).
- **FATO (data manual TI SGLS221, §14.2):** o TSB43AA82A pede **VCC de 3,0 a 3,6 V** (nominal 3,3 V), /RESET em nível baixo por **≥ 2 ms** depois de ligar, e cristal de 24,576 MHz com ±100 ppm no total (recomenda-se cristal de ±30 ppm). Os **2,9 V já medidos ficam abaixo do mínimo**. Ainda não se sabe se esse valor chega ao chip na placa IMDB.
- **FATO:** a TI marca o TSB43AA82A como **obsoleto**. A única errata (SLLZ012) é um travamento do PHY que causa uma *tempestade de bus resets* e derruba o barramento. Isso não combina com uma ROM que é lida normalmente.
- **FATO:** o Linux (`firewire-sbp2`, kernel atual) se liga a qualquer unidade com Unit_Spec 0x609E / SW 0x010483, que é o que este scanner anuncia. Ou seja, o Linux tenta o login sem precisar de driver de fabricante, o que serve de teste. O SANE não tem backend para Contex, Vidar ou HP Designjet.
- **FATO:** no Mac, a Contex teve driver próprio (`ContexSBP2.kext`, dentro do WIDEcapture 2.0 para Photoshop 7), só para **PowerPC com OS X 10.2.8 a 10.4**. O macOS 26 (Tahoe) removeu o FireWire. O último que ainda tem é o macOS 15.
- **FATO (notas do Scanner Maintenance):** a versão 2.1.2 corrigiu "o scanner não era detectado depois de *Erase Parameter Block*". A versão listada para a GB67D é a 2.1 build 3185, anterior a essa correção. Para o erro 30, um guia Contex de família irmã aponta, nesta ordem: vidro ou fundo branco sujos, posição vertical da câmera, lâmpada apagada, calibração básica corrompida (Erase Parameter Blocks) e placa CBx.

---

Rótulos usados abaixo: **FATO** = lido na página ou no documento obtido. **RELATO** = caso de fórum ou de usuário, lido na página. **NÃO VERIFICADO** = só trecho de busca, ou dedução minha (marcada "dedução").

Escopo: só a Falha 2 (FireWire Código 10) e o erro de câmera/perfil. Itens que o brief lista como conhecidos não são repetidos. Quando um item já estava no repositório (`research/psu/10-firewire-and-supply-noise.md`, `analysis/links/03-firewire-imdb-sbp2.md`), só faço a referência cruzada.

## Falha 1: partida da fonte

Fora do escopo deste relatório. Só uma ligação: a tensão mínima de 3,0 V do TSB43AA82A (Falha 2, seção 2.5) significa que a leitura de 2,9 V feita pelo dono no trilho de 3,3 V está abaixo da faixa recomendada do chip, *se* esse trilho alimentar a placa IMDB sem outra regulação (dedução; o caminho de alimentação local da placa não está documentado).

## Falha 2: FireWire Código 10

### 2.1 Situação do suporte Contex para esta família exata (novo)

- **FATO.** A página de suporte Contex "XL & TX Series" lista, sob "These models are discontinued and no longer supported" (estes modelos estão descontinuados e não têm mais suporte): Contex COUGAR 36 / Vidar Atlas 36 (GB67D), CHAMELEON 36 (GD67D), COUGAR/CHAMELEON 25, Tx 36, Sx 25, Tx 40, XL 42/54 e os modelos Premier. A página oferece firmware "Version 60 Build 1094", Scanner Maintenance 2.1 build 3185 (out/2005) e **WIDEsystem 3.6.3 build 26795 (jan/2009)**. Sistemas operacionais: "Windows 32-bit only: Windows Vista, Windows XP, Windows Server 2003, Windows 2000" (só Windows 32 bits: Windows Vista, Windows XP, Windows Server 2003, Windows 2000). Mac: "Power PC Macintosh: 10.2.8, 10.3, 10.4 (Firewire Only)" (Macintosh PowerPC: 10.2.8, 10.3, 10.4, só FireWire). https://contex.com/support/xl-tx-series/
- **FATO.** Para comparar, a página da série irmã G600 (GU67D etc.) traz o WIDEsystem 3.9.1 (abr/2011) e lista Windows 7 32/64 bits, Vista e XP. https://contex.com/support/g600-series/
- **NÃO VERIFICADO (dedução).** A Contex nunca publicou suporte a Windows 7 ou 64 bits para a família GB67D. Testes em PCs com Windows 7/10 rodam, portanto, fora de tudo o que o fabricante validou, mesmo antes da mudança da pilha 1394. O PC original com Windows 2000 é o único hospedeiro com suporte completo no conjunto do dono.
- **FATO.** O firmware "Version 60 Build 1094" dessa página corresponde ao firmware 6G_1094 da unidade (o repositório já usa esse nome). Então a unidade roda o último firmware público da família. https://contex.com/support/xl-tx-series/
- **FATO.** As notas de versão do WIDEsystem 5.3.4 listam os scanners suportados (IQ, SD, HD, HD Ultra, CG...). Nenhum Cougar, Chameleon, G600 ou outro modelo GB67x está na lista. https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/widesystem/Release%20Notes/Version%205.3.4%20Build%2075330.pdf
- **FATO.** As mesmas notas, mudança 23294 na versão 4.0: "Unsupported scanners will not be recognized by the software" (scanners sem suporte não serão reconhecidos pelo software). Então instalar qualquer WIDEsystem da 4.0 em diante no PC do painel pode não ajudar este scanner. Fonte: a mesma acima.

### 2.2 Notas de versão do WIDEsystem: o que dizem sobre FireWire/drivers

Li as notas de versão da 3.2.4 (que trazem o histórico desde a 2.0), da 3.8.0, da 5.0.1 ("Final XP Edition") e da 5.3.4.

- **FATO.** Nenhuma entrada em nenhuma delas menciona FireWire, IEEE 1394, SBP-2 ou IMDB. https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/widesystem/Release%20Notes/Version%203.2.4%20Build%203129.pdf
- **FATO.** A 3.2.4 roda em Windows 2000, XP e Server 2003. Seus drivers são compatíveis com STI/WIA. Fonte: a mesma acima.
- **FATO.** Entradas sobre drivers que importam aqui (mesmo documento): 126 (3.0) "Firmware download ... prevents potential Windows deadlocks!" (o download de firmware ... evita possíveis travamentos do Windows!); 249 (3.1) "driver is made robust, towards scanner reboots when the scanner is use by an application. WinXP and Win Me only" (o driver ficou robusto contra reinícios do scanner quando ele está em uso por um aplicativo; só WinXP e Win Me); 251 (3.2) "handles critical situations around scanner reboots (eg. after leaving standby mode)" (trata situações críticas em torno de reinícios do scanner, ex.: ao sair do modo de espera); 313 (3.4) "We now handle PC standby/hibernate situations" (agora tratamos situações de espera/hibernação do PC).
- **FATO.** A 3.8.0 lista XP, Server 2003 e Vista. O Windows 2000 saiu. A 3.4.7 acrescenta "Verying that OS is the correct match for the scanner" (verificando se o sistema operacional é o adequado para o scanner) (11893). https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/widesystem/Release%20Notes/Version%203.8.0%20Build%2030112.pdf
- **NÃO VERIFICADO (dedução).** As entradas 249 e 251 mostram que os primeiros drivers Contex no Windows 2000 eram frágeis quando o scanner reiniciava por baixo deles. Isso pode incluir uma reinicialização do chip comandada pelo firmware e um bus reset. Não achei nada mais específico.

### 2.3 Como o Windows nomeia este aparelho, e o INF da Contex (novo)

- **FATO (Microsoft).** Para um aparelho no driver de porta SBP-2, o Windows monta os IDs de hardware/compatíveis `SBP2\VendorName&ModelName&CmdSetIdn`, `SBP2\Gen`, `Gen` e `SBP2\n&d`. O tipo de aparelho 6 corresponde a `GenScanner`. No barramento 1394 os IDs são `1394\VendorName&ModelName` e `1394\UnitSpecId&UnitSwVersion`. https://learn.microsoft.com/en-us/windows-hardware/drivers/install/identifiers-for-1394-devices
- **FATO.** Um banco de dados de drivers lista o "1394 Scanner" da Contex sob `SBP2\CONTEX__&SCANNER_00______&CMDSETID104D8`, INF `ctxwia.inf`, versão 4.4.0.49877 (2 de janeiro de 2013). https://treexy.com/products/driver-fusion/database/imaging-and-cameras/contex/1394-scanner/
- **FATO.** O mesmo banco de dados lista, também sob `ctxwia.inf`, o "Scanner in Boot Mode": `SBP2\CONTEX__&SCANNER_BOOT____&CMDSETID104D8`, `1394\CONTEX__&SCANNER_BOOT____&CMDSETID104D8`, as formas com texto em branco `SBP2\&&CMDSETID104D8` / `1394\&&CMDSETID104D8`, e USB `VID_0CEF&PID_0000`. https://treexy.com/products/driver-fusion/database/imaging-and-cameras/contex/scanner-in-boot-mode/
- **FATO.** Lista também o "Wide Format Scanner": `SBP2\WFS_____&SCANNER_________&CMDSETID104D8`, USB `VID_0CEF&PID_0055`. https://treexy.com/products/driver-fusion/database/imaging-and-cameras/contex/wide-format-scanner/
- **NÃO VERIFICADO (dedução).** Esses textos batem com a análise de firmware em `analysis/links/03-firewire-imdb-sbp2.md` §3: folha de fabricante padrão "Contex  ", folha de modelo padrão "Scanner 00      ", Command_Set 0x0104D8, sobrescritos a partir da tabela de modelos. Então:
  1. Um driver Contex se liga pelo *texto* de fabricante/modelo. Uma unidade com marca HP cuja ROM diga algo como "hp"/"815mfp" não vai casar com esses IDs (exceto pela forma com texto em branco, se os textos estiverem vazios). Ela precisa ser ligada por um INF do pacote HP 3.0.1.
  2. Com HP 3.0.1 e WIDEsystem instalados juntos, dois INFs podem reivindicar o aparelho, pelo ID específico da HP e pelas formas genéricas `GenScanner`/`SBP2\&&...`. O Windows dá prioridade a casamentos por ID de hardware sobre casamentos por ID compatível; isso é comportamento geral do Windows que não reli aqui. Qual dos dois vence depende do que o INF da HP lista.
  3. No Gerenciador de Dispositivos, **Detalhes → IDs de hardware** e **Detalhes do driver** (quais arquivos .sys) do nó com o ponto de exclamação amarelo mostram (a) quais textos a ROM de fato anuncia e (b) qual pacote é dono do aparelho. Se os textos forem `CONTEX__&SCANNER_00`, a tabela de modelos/smart card não foi aplicada. Isso combinaria com o comentário anterior no copytechnet de que o smart card fornece a designação do modelo (já no repositório).
- **FATO (Microsoft).** Código 28 = "The drivers for this device are not installed" (os drivers deste dispositivo não estão instalados). https://learn.microsoft.com/en-us/windows-hardware/drivers/install/cm-prob-failed-install . Código 10 = um driver da pilha falhou ao iniciar (já no repositório, `research/psu/10`, §3.1).
- **NÃO VERIFICADO (dedução).** O caso do guia Contex "ícone amarelo, sem drivers funcionais" (conhecido) é a situação do Código 28. O dono vê Código 10, então um driver *foi* ligado e falhou ao iniciar. Remover e reinstalar (a receita da Contex) ainda pode ajudar se o driver ligado for do pacote errado, mas não resolve uma falha de login.

### 2.4 KBs da Microsoft que produzem Código 10 em 1394/SBP-2 (novo)

- **FATO.** KB 894480: "A code 10 error occurs in Device Manager when you restart a Windows XP-based computer that is connected to an external 1394 device" (ocorre um erro código 10 no Gerenciador de Dispositivos quando você reinicia um computador com Windows XP ligado a um aparelho 1394 externo). Alguns aparelhos 1394 não são enumerados corretamente na partida. O problema "occurs when the IEEE 1394 bus is reset" (ocorre quando o barramento IEEE 1394 é resetado). Corrigido pelo hotfix `sbp2port.sys` 5.1.2600.2650 (8 de abril de 2005), para XP SP1/SP2. https://ftp.zx.net.nz/pub/archive/ftp.microsoft.com/MISC/KB/en-us/894/480.HTM
- **NÃO VERIFICADO (dedução).** A análise de firmware (repositório, §4.2) diz que o scanner reinicializa o chip e força um bus reset a cada cerca de 20 s enquanto não chega nenhum ORB de comando. Um driver do hospedeiro sensível a resets durante a partida (a classe de bug da KB 894480) falharia então repetidamente. Isso só vale para o XP. Qualquer máquina de teste com XP deve ter o SP3 ou esse hotfix.
- **FATO.** KB 319274 (Windows 2000): "A 1394 device does not start if you plug in device after the computer starts" (um aparelho 1394 não inicia se você o conectar depois que o computador já ligou). O Gerenciador de Dispositivos mostra código 10 "(failed start)", com mais chance depois de conexões repetidas. Causa: o `Ohci1394.sys` "does not correctly allocate requested Isoch resources" (não aloca corretamente os recursos isócronos pedidos). Correção: `Ohci1394.sys` 5.0.2195.5032 (6 de março de 2002). https://ftp.zx.net.nz/pub/archive/ftp.microsoft.com/MISC/KB/en-us/319/274.HTM
- **NÃO VERIFICADO (dedução).** O scanner é só assíncrono (o link do TSB43AA82A "does not support isochronous service", isto é, não suporta serviço isócrono, data manual §5), então a causa de alocação isócrona provavelmente não se aplica. Mas "conectar depois da partida, Código 10" é exatamente o cenário do Windows 2000. Conferir a versão do `ohci1394.sys` no PC do painel e testar com o scanner ligado *antes* do Windows dar partida (o próprio guia da Contex diz: ligue o PC e, quando o Windows tiver carregado, ligue o scanner; https://contex.com/wp-content/uploads/2018/06/Opguide_WFS_600-Ge-28feb_2007.pdf).
- **FATO.** KB 303382: o `Sbp2port.sys` do Windows 2000 não suporta o Unsolicited Status Register do SBP-2 (confirmado no SP1/SP2). O firmware do aparelho precisa contornar isso. https://ftp.zx.net.nz/pub/archive/ftp.microsoft.com/MISC/KB/en-us/303/382.HTM
- **FATO.** KB 329847: o `Sbp2port.sys` do Windows 2000 trata mal aparelhos de armazenamento removidos durante S1/S3. Corrigido no SP4 (`sbp2port.sys` 5.0.2195.6103). Não é Código 10, mas o SP4 é uma base que vale conferir. https://ftp.zx.net.nz/pub/archive/ftp.microsoft.com/MISC/KB/en-us/329/847.HTM
- **FATO.** KB 811048 (XP): aparelhos SBP-2 não conectados depois de reiniciar; correção no `1394bus.sys`, incluída no XP SP2. https://ftp.zx.net.nz/pub/archive/ftp.microsoft.com/MISC/KB/en-us/811/048.HTM
- **FATO.** KB 233307 (diagnóstico geral de 1394 no Windows 2000): só controladores OHCI funcionam nativamente; cabeamento em laço causa tempestades de bus reset; "Device appears, then disappears" (o aparelho aparece e depois some) geralmente é o gerenciamento de energia do próprio aparelho. https://ftp.zx.net.nz/pub/archive/ftp.microsoft.com/MISC/KB/en-us/233/307.HTM
- **FATO.** Para o Windows 8/8.1 a Microsoft fornece o `1394_ohci_legacydriver.msi`, porque o 1394bus.sys/ohci1394.sys foram removidos. Passos: instalar o MSI, instalar o `Legacy1394.inf` e, no Gerenciador de Dispositivos, escolher "Generic 1394 OHCI compliant host controller (Legacy)". https://support.microsoft.com/en-us/kb/2970191
- **RELATO.** O mesmo MSI legado fez um Hasselblad Flextight (FireWire) funcionar no Windows 10 Pro com uma placa de chipset TI. O autor desaconselha adaptadores USB-para-FireWire. https://richardman.photo/2020/05/using-hasselblad-flextight-scanners-on-windows-10/

### 2.5 TSB43AA82A (iSphynx II): alimentação, clock, reset, errata, situação (valores novos)

Fonte dos cinco primeiros itens: TI, *TSB43AA82A-EP Data Manual*, SGLS221, dez/2003 (a variante -EP; mesmo núcleo). https://datasheet.octopart.com/V62/04650-01XE-Texas-Instruments-datasheet-11551861.pdf

- **FATO.** §14.2 Recommended Operating Conditions (condições de operação recomendadas): tensão de alimentação VCC **3 / 3,3 / 3,6 V** (mín./nom./máx.). Máximo absoluto VDD de −0,3 V a 4 V (§14.1).
- **FATO.** §14.2: "Power-up reset time, tpu, XRESETP input: **2 ms** min" (tempo de reset na energização, tpu, entrada XRESETP: 2 ms mín.). XRESETP VIH = 0,6 × VDD, VIL = 0,3 × VDD.
- **FATO.** Tabela de pinos (XI/XO): "a 24.576-MHz parallel resonant fundamental mode crystal" (um cristal de 24,576 MHz, ressonância paralela, modo fundamental). §12.2: a variação total deve ficar abaixo de ±100 ppm; recomenda-se cristal de ±30 ppm; o EVM da TI usa um cristal especificado para carga de 20 pF.
- **FATO.** TPBIAS de 1,86 V nominal, cada porta usada desacoplada com 1,0 µF. FILTER0/1 precisa de um capacitor de 0,1 µF ±10 % para o PLL.
- **FATO.** §5: o núcleo do link "does not support isochronous service" (não suporta serviço isócrono).
- **NÃO VERIFICADO (dedução).** A leitura de 2,9 V do dono fica 0,1 V abaixo do VCC mínimo. Operar fora da faixa pode fazer o chip funcionar, mas com comportamento errado. Nenhum documento da TI diz *como* ele falha em 2,9 V. Um trilho de 2,9 V também muda o limiar do XRESETP (0,6 × VDD ≈ 1,74 V) e deixa mais lento qualquer reset RC. O `research/psu/10` do repositório já cobre o resto do argumento sobre ruído/reset.
- **FATO.** Página do produto na TI: situação do TSB43AA82A **OBSOLETE** (obsoleto); LQFP de 144 pinos. Errata listada: SLLZ012 "Errata For the 1394 Physical Layer Devices" (jan/2002). https://www.ti.com/product/TSB43AA82A
- **FATO.** A SLLZ012 cobre o TSB43AA82 (SLLS461B) e o TSB43AA82A (SLLS512). Uma errata: um PHY receptor pode travar se um par for desligado ou desconectado enquanto transmite. O nó travado "does not complete the collection of valid SelfID's" (não completa a coleta de SelfIDs válidos), outro nó "continuously issue[s] bus resets" (emite bus resets continuamente), e a rede inteira para até um reset forçado (/RESET, PD ou desligar e ligar). A TI diz que isso "has never been reported in normal use" (nunca foi relatado em uso normal). https://www.ti.com/lit/pdf/sllz012
- **NÃO VERIFICADO (dedução).** A assinatura do travamento (sem self-IDs válidos, resets sem fim) não combina com "ROM lida OK, nome mostrado em 3 PCs". Mesmo assim, desligar e ligar totalmente scanner e PC entre testes descarta essa hipótese sem custo.
- **FATO.** Os data manuals completos SLLS461B (TSB43AA82) e SLLS512 (TSB43AA82A) existem pelo número (citados na SLLZ012). Buscar `ti.com/lit/pdf/slls512` falhou (erro do site). A folha pública SLLA205 diz "For a complete datasheet ... contact support@ti.com" (para o datasheet completo ... contate support@ti.com). https://www.ti.com/lit/ds/symlink/tsb43aa82a.pdf
- **FATO.** Um engenheiro da TI no E2E (tópico sobre outra peça 1394): "The TSB43AA82 is a very complex device and if they do not have 1394 experience, this device is not one we would recommend." (o TSB43AA82 é um dispositivo muito complexo e, se não tiverem experiência com 1394, não é um dispositivo que recomendaríamos). https://e2e.ti.com/administrators1/f/1/t/31346 . Trocar o chip é um trabalho em LQFP de 144 pinos, e peças novas são estoque obsoleto (dedução).

### 2.6 HP Q1278-60015 e a placa de interface

- **FATO.** Uma lista de peças HP chama a Q1278-60015 de "PC Board - Interface Board For ... DesignJet 815 MFP Printer/ DesignJet Scanner 4200". Não diz se é USB ou FireWire. https://www.partshere.com/hppartslist/hpparts.asp?part=Q1279A
- A afirmação do copytechnet de que a Q1278-60015 é a placa USB e a Q1277-60004 a placa FireWire já está no repositório (`research/psu/11`). A lista de peças acima não confirma nem desmente.
- **FATO.** As notas de compatibilidade Mac da Contex listam COUGAR 36 / CHAMELEON 36 / CHAM. PREMIER 36 / COUGAR 25 / CHAMELEON 25 com interface **USB 1.1** (e o Cougar 36 mais antigo com SCSI), enquanto os modelos G600, Tx, Sx e XL aparecem com FireWire. https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/WIDEcapture/Mac%20Compatability%20Notes.pdf
- **NÃO VERIFICADO (dedução).** Então a plataforma GB67D saiu de fábrica com módulos de interface USB 1.1 ou SCSI, além de FireWire. O firmware também traz drivers USB e SCSI (repositório, `analysis/links/03`, §1.3: porta 0x17FA usada "only by the USB/SCSI drivers", isto é, só pelos drivers USB/SCSI). Uma placa IM USB 1.1 contornaria totalmente a pilha 1394, se for possível achar uma e se o firmware a aceitar. Não verificado para uma unidade com marca HP.
- **FATO.** Um anúncio no eBay vende uma "HP DESIGNJET 815 MFP 4200 firewire PCI card" (placa PCI com três portas USB e um conector interno de alimentação). Não foi possível obter as fotos, então o chipset é desconhecido. https://www.ebay.com/itm/257196652734

### 2.7 Controladores do hospedeiro: TI vs VIA vs Agere/LSI vs NEC

- Nenhum documento da Contex ou da HP encontrado indica um chipset recomendado.
- **FATO.** A Kodak Alaris só dá suporte a duas placas para seus scanners FireWire da série i: uma Koutech KEC 1582T personalizada (PCI, peça 4F5114) e uma SIIG v2.0 (PCIe). "Other cards may not work reliably with Kodak iSeries scanners." (outras placas podem não funcionar de forma confiável com os scanners Kodak da série i). https://www.kodakalaris.com/en/document/7906
- **RELATO.** Flextight no Windows 10: o autor recomenda chipset TI, 1394a. https://richardman.photo/2020/05/using-hasselblad-flextight-scanners-on-windows-10/
- **FATO.** Bug 8404 do Linux, "SBP2 data corruption on VIA controller" (VT6307 rev 46): muitas falhas de transporte de baixo nível, "Serial EEPROM has suspicious values" (max packet size lido como 2 bytes). Fechado como WILL_NOT_FIX; o mantenedor aconselhou trocar a placa. https://bugzilla.kernel.org/show_bug.cgi?id=8404
- **NÃO VERIFICADO (dedução).** Para testes de bancada, preferir uma placa TI (TSB43AB2x / XIO2213) ou Agere/LSI FW32x. Evitar VIA VT630x para trabalho com SBP-2. O PC original com Windows 2000 já falha, então a placa não é a causa raiz (concorda com `research/psu/10`, §3.5).

### 2.8 Linux, SANE, macOS (detalhe novo)

- **FATO.** O `drivers/firewire/sbp2.c` atual do Linux casa unidades com `specifier_id = 0x0000609e` e `version = 0x00010483` (linhas 1254-1262 do torvalds/master, obtido em 5 de dezembro de 2026). https://raw.githubusercontent.com/torvalds/linux/master/drivers/firewire/sbp2.c
- **NÃO VERIFICADO (dedução).** A ROM do scanner anuncia Unit_Spec_ID 0x00609E e Unit_SW_Version 0x010483 (repositório §3), então o `firewire-sbp2` se liga e faz o login sozinho. Um LUN do tipo 6 aparece então só como nó SCSI genérico (`/dev/sgN`). O plano com `sg_inq`/`sg_turs` do repositório (§6.2) portanto não precisa de driver de fabricante.
- **FATO.** A lista de aparelhos suportados do SANE (sane-mfgs) não tem entrada para scanners Contex, Vidar, Colortrac ou HP Designjet. http://www.sane-project.org/sane-mfgs.html
- **FATO.** O projeto de código aberto "contex-scanning" controla um Contex moderno (IQ FLEX) no Linux só via WINE e a `ctx_scan_2000.dll` da própria Contex. Não há driver nativo do protocolo. https://github.com/MerlijnWajer/contex-scanning
- **FATO.** O Contex WIDEcapture 2.0 para Mac (plug-in do Photoshop 7, "Contex Wide Format Scanning 2.0") instala o `ContexAPI.Bundle` e o **`/System/Library/Extensions/ContexSBP2.kext`**. Requisitos: OS X 10.2/10.3 com FireWire ou USB. Verificação: o nome do modelo do scanner tem de aparecer no Apple System Profiler, em FireWire. https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/WIDEcapture/Installation_instr_WideCapture_2-0.pdf
- **FATO.** As notas de compatibilidade acrescentam: só Macs PowerPC, OS 10.2.8, 10.3 e 10.4, USB 2.0 sem suporte; o Scanner Maintenance para Mac roda por USB e FireWire. https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/WIDEcapture/Mac%20Compatability%20Notes.pdf
- **NÃO VERIFICADO (dedução).** Um Mac PowerPC (G4/G5) com 10.4 e esse kext é uma segunda pilha SBP-2 do hospedeiro, totalmente independente, com driver do fabricante. Se ele fizer login e digitalizar, o scanner está saudável. Se falhar do mesmo jeito, a culpa é do lado do scanner. O MacBook Pro 2011 que já reconheceu o aparelho (repositório) é Intel e não carrega um kext PPC.
- **FATO.** A Apple removeu o FireWire do macOS 26 Tahoe. Para aparelhos FireWire "you'll need to keep a Mac running macOS 15 Sequoia or earlier" (você vai precisar manter um Mac com macOS 15 Sequoia ou anterior). https://tidbits.com/2025/09/19/support-for-firewire-removed-from-macos-26-tahoe/

### 2.9 Outros fabricantes de scanner sobre Código 10 / FireWire

- **FATO.** Artigo de suporte da Sony sobre "This device cannot start. Code 10" (este dispositivo não pode ser iniciado. Código 10): atualizar o driver; "This issue has been known to occur when using lesser quality cables" (este problema costuma ocorrer com cabos de qualidade inferior), então tentar "a different, higher quality i.Link® cable" (um cabo i.Link® diferente, de melhor qualidade). https://www.sony.ca/en/electronics/support/articles/00024853 (O dono já trocou os cabos, então aqui isso pesa pouco.)
- **FATO.** Scanners FireWire da Microtek: instalar primeiro o driver do scanner, desligar o scanner, conectar um único cabo FireWire, ligar e esperar as luzes pararem de piscar; o aparelho deve então aparecer em Dispositivos de imagem. https://manualmachine.com/microtek/firewireinterfacescanners/10161727-troubleshooting-tips
- **FATO.** Diagnóstico de scanner da Epson (página em pt-BR): verificar se o scanner não aparece *mais de uma vez* no Gerenciador de Dispositivos; desinstalá-lo em Dispositivos de imagem, desconectar e reinstalar o software de digitalização. https://files.support.epson.com/htmldocs/ex10kg/ex10kgrf7/trble_4.htm (Relevante para a instalação dupla HP 3.0.1 + WIDEsystem.)
- **RELATO.** OSR NTDEV, 2001: um desenvolvedor de um fabricante de scanner (assinado "Sune") diz que o scanner SBP-2 deles "installs fine under Win2000" (instala bem no Win2000) como aparelho de imagem (`\\.\SCANNER0`), mas o `IOCTL_SCSI_GET_INQUIRY_DATA` falha com ERROR_NOT_SUPPORTED; por SBP-2 funcionava no Mac OS 9. https://community.osr.com/t/sbp2-scanner-under-win2000/6754 . Se era a Contex (uma empresa dinamarquesa, e "Sune" é nome dinamarquês) é pura especulação (dedução).
- **RELATO.** OSR NTDEV, 2003: uma câmera SBP-2 registrada na classe Imaging com um INF carrega o `scsiscan.sys` em cima do `sbp2port.sys`, sem precisar de driver de pass-through. https://community.osr.com/t/sbp2port-sys-sbp2-device-the-final-straw/17078
- **NÃO VERIFICADO (dedução).** No Windows 2000/XP a pilha provável para este scanner é OHCI → 1394bus → sbp2port → (scsiscan.sys ou um .sys do fabricante vindo do INF). Um Código 10 no nó da classe Imaging quer dizer que a partida do driver de cima falhou. Isso pode ser porque o login do sbp2port falhou por baixo dele, ou porque o driver do fabricante rejeitou o aparelho. A lista de arquivos do driver no Gerenciador de Dispositivos mostra qual dos dois.

## Outros (câmera/perfil, equivalentes, fontes de peças)

### Erro de câmera / perfil de luz (30-xx / 40-xx)

- **FATO.** *Technical Service Guide* Contex FSH/TSG/001 (scanners HA68A/HB68A/HC68A, uma família posterior com a mesma nomenclatura de erro "100-30140"): "Error 100-30140, Light Profile Correction Failed (Color Channels) / 100-30240 (B/W Channel). Error 30 is displayed if a larger number of pixels cannot be adjusted up to the required White-Signal Level." (Erro 100-30140, falha na correção do perfil de luz, canais de cor / 100-30240, canal P&B. O erro 30 aparece se um número maior de pixels não pode ser ajustado até o nível de sinal de branco exigido.) Causas, na ordem do guia: sujeira no vidro ou na placa de fundo branco (limpar primeiro); depois perfis de luz no SCANtest Test 9; posicionamento vertical incorreto; lâmpada não acende; "Corrupted Basic Calibration. Try to Erase Parameter Blocks ... Remember to run Scanner Maintenance after" (Basic Calibration corrompida. Tente Erase Parameter Blocks ... Lembre-se de rodar o Scanner Maintenance depois); placa CBx defeituosa. https://www.scribd.com/document/272729363/FSHTSG1-1-0-contex-scanner-sm (lido na página; não baixado)
- **FATO.** Notas de versão do Scanner Maintenance (2.4.2, histórico desde a 1.6): 2.1.2 mudança 331 "Fix: 'Erase Parameter Block. The scanner was not detected after erase was performed.'" (correção: Erase Parameter Block; o scanner não era detectado depois de feito o apagamento); 1.8 mudança 185 "'Missing Light Profiles' problem fixed by rescanning" (problema "Missing Light Profiles" resolvido com nova varredura); 1.8 mudança 190 "New White/Black point for Chameleon Basic and Premiere scanners. Important if firmware is newer than Release 42" (novo ponto de branco/preto para scanners Chameleon Basic e Premiere; importante se o firmware for mais novo que o Release 42); 2.4.0 mudança 17618 "Suggest erasing Parameter block (Old calibration) if SM fails" (sugerir apagar o Parameter block, calibração antiga, se o SM falhar). https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/Scanner%20Maintenance/ScanMaint%20Release%20Notes/Version%202.4.2%20Build%2044461.pdf
- **NÃO VERIFICADO (dedução).** A página da GB67D oferece o Scanner Maintenance 2.1 build 3185 (out/2005), ou seja, *antes* da correção 2.1.2 para "não detectado depois do apagamento". Se alguém rodou Erase Parameter Blocks nesta unidade com o SM 2.1 ou anterior, um problema de detecção depois disso é um efeito colateral documentado. Perguntar ao dono se algum apagamento já foi feito. As notas dizem que a 2.4.2 roda do XP ao Windows 7; se ela suporta a GB67D não está dito.
- **FATO.** Documento HP TWI, System Error 32-144 (stitching): o processador não consegue detectar exatamente uma imagem do fio de stitching; "Possible causes are a dirty glass plate or one of the cameras is out of adjustment" (causas possíveis são um vidro sujo ou uma das câmeras fora de ajuste). http://www.computercareonline.com/TWI_Docs/bpp90182/default.html
- **FATO.** O guia de referência rápida da HP lista os códigos de erro da tela de toque. "No scanner was found" (nenhum scanner encontrado) → verificar a alimentação e o cabo FireWire nas duas pontas, depois Rescan. "If the light continues to flash, there may be camera position errors. In this case, contact HP Support." (se a luz continuar piscando, pode haver erros de posição da câmera; nesse caso, contate o suporte HP). https://h10032.www1.hp.com/ctg/Manual/bpp03938.pdf
- Referência cruzada: a análise de firmware do repositório (§4.6) diz que um erro de hardware ativo com key 4 **não** bloqueia LOGIN, INQUIRY nem TEST UNIT READY, só comandos posteriores. Um 30-141 travado não deveria, então, dar sozinho um Código 10 no login; poderia dar numa etapa posterior do driver (dedução já no repositório, hipótese H4).

### Equivalentes

- **FATO.** Mesma página da Contex: lista completa de modelos/rebrands da plataforma da geração GB67D, com códigos GA..GR67D, mais Vidar Select M36 (GG67D) e Vidar Select MP36 (GM67D), que não estão na lista do brief. https://contex.com/support/xl-tx-series/
- **FATO.** Rebrands da família G600: Vidar Atlas/Select/Flash/Spectra/Surveyor/Latitude 600e, Toucan G25 = Lynx 25e. https://contex.com/support/g600-series/

### Fontes de peças e software

- Referência cruzada: o documento HP c00264132 (um bug de "Scanner not found" específico do HP 3.0.1, com a alternativa "use a previous recovery CD version (prior to 3.0.1)", isto é, usar uma versão anterior do CD de recuperação, antes da 3.0.1) foi achado pelo agente do Leste Europeu (`07-europa-leste-turco.md`). Importa porque o dono tem o 3.0.1 instalado.
- **FATO.** A Contex ainda hospeda nas suas páginas de suporte o último conjunto de software da GB67D (WIDEsystem 3.6.3, Scanner Maintenance 2.1, firmware 60/1094) e o pacote WIDEcapture 2.0 para Mac (links acima). Os arquivos não foram baixados.

## Buscas feitas

| # | Consulta | Idioma | Ferramenta | Resultado útil |
|---|---|---|---|---|
| 1 | Contex WIDEsystem release notes FireWire IEEE 1394 driver | EN | WebSearch | nenhum |
| 2 | Contex scanner FireWire card recommended Texas Instruments chipset | EN | WebSearch | notas genéricas de fabricantes |
| 3 | "sbp2port" scanner "code 10" FireWire | EN | WebSearch | só código-fonte do Linux |
| 4 | Contex WIDEsystem readme FireWire "IEEE 1394" scanner driver Windows | EN | Firecrawl | nenhum |
| 5 | Contex scanner "yellow" exclamation Device Manager FireWire WIDEsystem | EN | Firecrawl | guias Contex (conhecidos) |
| 6 | Contex Chameleon OR Cougar FireWire card troubleshooting "WIDEsystem" PDF | EN | Firecrawl | página antiga do WIDEsystem, guia de operação de 2006 |
| 7 | Vidar Atlas OR "Vidar Select" scanner FireWire driver Windows | EN | Firecrawl | página de suporte XL & TX |
| 8 | site:contex.com Cougar Chameleon 36 support WIDEsystem discontinued | EN | Firecrawl | páginas XL&TX, G600, HD |
| 9 | Contex scanner Macintosh FireWire driver OS X 10.4 TWAIN Mac | EN | Firecrawl | repositório contex-scanning |
| 10 | SANE backend Contex wide format scanner Linux FireWire sbp2 | EN | Firecrawl | listas do SANE, página do WIDEcapture |
| 11 | "815mfp" OR "Scanner 4200" FireWire card panel PC HP Designjet scanner software 3.0 | EN | Firecrawl | referência rápida HP, listas de peças, placa no eBay |
| 12 | TSB43AA82A errata OR "known issues" OR problem iSphynx | EN | Firecrawl | 0 resultados |
| 13 | Windows 2000 SBP-2 hotfix sbp2port.sys device "Code 10" IEEE 1394 KB | EN | WebSearch | KB 894480, 303382, 329847, 811048 |
| 14 | Nikon Coolscan IEEE1394 "code 10" device manager FireWire driver | EN | WebSearch | sevenforums (não aberto; uma busca anterior falhou, segundo o repositório) |
| 15 | Imacon Flextight FireWire Windows "code 10" OR "cannot start" scanner | EN | WebSearch | Flextight Win10, dicas Microtek |
| 16 | "scsiscan" 1394 scanner SBP-2 Windows still image driver "sbp2" | EN | WebSearch | tópicos OSR, treexy Contex 1394 |
| 17 | site:ftp.zx.net.nz sbp2port 1394 Windows 2000 hotfix device not start | EN | WebSearch | KB 319274, 233307 |
| 18 | Microsoft SBP-2 device identification "SBP2\" "CmdSetId" hardware ID format | EN | WebSearch | página de identificadores da MS |
| 19 | site:e2e.ti.com TSB43AA82 | EN | Firecrawl | E2E 31346 |
| 20 | TSB43AA82A data manual SLLS512 recommended operating conditions crystal 24.576 MHz reset | EN | Firecrawl | nenhum (usei o SGLS221) |
| 21 | Contex scanner "error 30" OR "30-141" OR "30-140" camera correction profile | EN | Firecrawl | TSG Contex FSH |
| 22 | HP Designjet 815mfp OR "scanner 4200" OR cc800ps camera error calibration light profile | EN | Firecrawl | HP TWI 32-144, documentos HP |
| 23 | FireWire Scanner "Code 10" Gerätemanager "kann nicht gestartet werden" 1394 SBP2 | DE | WebSearch | genérico |
| 24 | escáner FireWire "código 10" administrador de dispositivos 1394 "no se puede iniciar" | ES | WebSearch | Sony, Epson genéricos |
| 25 | IEEE1394 スキャナ "コード 10" デバイスマネージャ SBP-2 開始できません | JA | WebSearch | genérico (Sony) |
| 26 | scanner FireWire "código 10" "não pode ser iniciado" 1394 gerenciador de dispositivos | PT | WebSearch | tópicos do próprio dono (conhecidos) |
| 27 | VIA VT6306 OR VT6307 FireWire card SBP-2 scanner problem not recognized TI chipset works | EN | WebSearch | bug 8404 do kernel |
| 28 | Hasselblad Flextight FireWire card recommendation Texas Instruments chipset Windows 7 legacy | EN | WebSearch | Flextight Win10 de novo |
| 29 | Contex Großformatscanner FireWire Treiber Gerätemanager gelbes Ausrufezeichen | DE | WebSearch | nada específico |
| 30 | Contex スキャナ IEEE1394 ドライバ 認識しない WIDEsystem | JA | WebSearch | IDs treexy Contex boot-mode / WFS |
| 31 | сканер Contex FireWire "код 10" OR "запуск этого устройства невозможен" 1394 | RU | WebSearch | nada específico |
| 32 | scanner Contex FireWire "code 10" "ce périphérique ne peut pas démarrer" 1394 traceur HP 815mfp | FR | WebSearch | nada novo |
| 33 | macOS Tahoe 26 FireWire support removed IOFireWireFamily | EN | WebSearch | TidBITS |

Páginas abertas por inteiro (além dos trechos de busca): as páginas Contex XL&TX, G600, HD, WIDEsystem (atual e antiga) e WIDEcapture; notas de versão do WIDEsystem 3.2.4, 3.8.0, 5.0.1 e 5.3.4; notas do Scanner Maintenance 2.4.2; instruções de instalação do WIDEcapture 2.0 e notas de compatibilidade Mac; Contex UG12198 (sem conteúdo sobre FireWire); KBs da MS 894480, 319274, 303382, 329847, 811048, 233307 e 2970191; MS Learn identifiers-for-1394 e Código 28; página do produto na TI, SLLZ012, SLLA205 e SGLS221; TI E2E 31346; três páginas do treexy; dois tópicos da OSR; o tópico 1588840 do copytechnet (relido; nada novo além do repositório); sbp2.c do Linux; o bug 8404 do kernel.org; a página "about" do linux1394; a lista de fabricantes do SANE; richardman.photo; Kodak 7906; Sony 00024853; dicas Microtek; a página Epson ex10kg; a referência rápida HP bpp03938; HP TWI 32-144; a página do Scribd do TSG FSH; o anúncio do eBay; TidBITS.

## Não encontrado

- Nenhum documento da Contex/HP que indique um chipset de controlador 1394 recomendado ou proibido para a família Cougar/Chameleon/815mfp.
- Nenhuma nota de versão do WIDEsystem ou do Scanner Maintenance que mencione FireWire, IEEE 1394, SBP-2 ou IMDB.
- O INF do software HP 3.0.1, seus IDs de hardware, ou notas de versão HP para o 3.0.1 (a página de drivers HP é um aplicativo dinâmico e não devolveu lista de arquivos).
- Os data manuals completos do TSB43AA82 / TSB43AA82A simples (SLLS461B / SLLS512): o link da TI falhou e não se achou espelho. Os valores acima vêm do manual -EP SGLS221.
- Nenhum relato, em qualquer idioma, de FireWire Código 10 em Contex/Vidar/HP 815mfp além dos próprios tópicos do dono no HP Community e no copytechnet (outros agentes acharam o mesmo).
- O chipset da placa PCI FireWire original da HP (não foi possível obter as fotos do eBay).
- Tópico sobre Nikon Coolscan no Windows 7 no sevenforums: não aberto (uma busca anterior falhou, segundo o repositório); página de diagnóstico Contex Gx67D no manualslib: bloqueada ("Your ip blocked").
- Buscas em japonês, alemão, russo, francês e espanhol só trouxeram páginas genéricas sobre Código 10, sem nada sobre Contex, iSphynx ou scanners SBP-2.
