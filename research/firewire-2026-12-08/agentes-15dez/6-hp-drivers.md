# 6 — Pacotes de driver e software da HP para os scanners Designjet com FireWire

Data: 15/12/2026. Pesquisa só de leitura (WebSearch, WebFetch, Firecrawl e Wayback via Firecrawl). Nada foi baixado nem executado.
Não repito o que já se sabe: a linha 2.1→4.0, o CD Q1279-61001, o Rescue Disk, o roteiro do pgodfrey com o WIDEsystem 3.9.1, os KBs 894480 e 904412 e o INF Ctx.SBP2.No.Wia.

## Resumo

Não encontrei nenhum pacote de driver FireWire próprio da HP para o 815mfp/4200, nem para o 4500/4520/T1100 MFP. A HP nunca publicou driver avulso: o software ia na imagem do PC de painel (PPC/touch screen) e no DVD/CD de recuperação. Os sites atuais da HP dizem "There is no software or drivers available" (4200) ou não oferecem nenhum sistema operacional (4500). Também não achei "known issues" nem notas de versão que falem de 1394. Não aparece em lugar nenhum qual chip FireWire a placa do PPC usava.

## FATOS (com URL)

### 1. Página de downloads antiga do HP Designjet 4200 Scanner (Wayback, 24/04/2012)
- URL: https://web.archive.org/web/20120424174923/http://h20000.www2.hp.com/bizsupport/TechSupport/DriverDownload.jsp?prodNameId=298995&lang=en&cc=us&taskId=135&prodClassId=-1&prodTypeId=18972&prodSeriesId=298993
- O Wayback tem 6 capturas, de 18/09/2006 a 24/04/2012. Captura de jan/2009: https://web.archive.org/web/20090116052053/http://h20000.www2.hp.com/bizsupport/TechSupport/DriverDownload.jsp?prodNameId=298995&lang=en&cc=us&taskId=135&prodClassId=-1&prodTypeId=18972&prodSeriesId=298993
- Sistemas listados: Windows 2000 (swEnvOID=181), 98 (20), ME (209), Vista (2093), Vista 64-bit (2100) e XP (228). IDs: prodNameId=298995 e prodSeriesId=298993.
- "Hot topics" da página: c01093569 ("Software and CDs no longer available for Windows 98, 98SE, and ME").
- As páginas de lista SoftwareIndex.jsp de cada sistema (XP, Vista e 2000) **não foram arquivadas** no Wayback. Conferi pela API de histórico: zero capturas. Por isso não dá para ver os nomes e versões dos pacotes de XP e Vista. A presença de "Vista" e "Vista 64-bit" sugere que existia algum item ali, mas o conteúdo não foi recuperado.

### 2. Páginas atuais da HP
- 4200 Scanner: "There is no software or drivers available for your product." https://support.hp.com/us-en/drivers/selfservice/hp-designjet-4200-scanner/298993
- 4500 Scanner series: nenhum sistema operacional disponível. https://support.hp.com/us-en/drivers/selfservice/hp-designjet-4500-scanner-series/1143093
- 815mfp: a página de troubleshooting só traz documentos sem relação com o problema (bpp03810, sobre o alinhamento da caneta da touch screen; bpp03075). https://support.hp.com/us-en/product/troubleshooting/hp-designjet-815mfp/297079

### 3. Documentos c00xxxxx que tratam de FireWire
- **c01404263**, "HP Designjet Scanner Series – Connectivity Options Between Scanner PC and Designjet Printers": a ligação FireWire do PPC para a **impressora** 4500ps usa TCP/IP sobre 1394, com IP automático 169.254.x.x que não pode ser alterado. O menu da impressora é Setup > I/O Setup > Select IP Interface > Automatic/1394 FireWire. O documento é sobre FireWire entre PPC e impressora, não entre PPC e scanner. https://support.hp.com/us-en/document/c01404263
- **c00602180**, "HP Designjet 4000 and 4500 Printers – Connectivity Options with the 4500 Scanner": no modo standalone, o scanner liga-se à impressora por FireWire. https://support.hp.com/us-en/document/c00602180
- **c00123715**, "HP Designjet cc800ps, 815mfp and 4200 Copiers – General Scanner Troubleshooting": manda olhar os códigos de erro no "Wide System" e usar o Scan Test 6 (#1 System information, #20 Noise test). Diz ainda: "Firmware older than 2.6.4 did not display the preventative maintenance message". Nada sobre 1394. https://support.hp.com/gb-en/document/c00123715
- **c01956401**: DVD de software dos scanners HD/MFP posteriores, versão 17, P/N **CM770-60006**. É de uma geração mais nova. https://support.hp.com/gr-el/document/c01956401
- Não achei nenhum documento HP com títulos como "supported FireWire cards", "IEEE 1394 card" ou "Windows XP SP2 FireWire" para esta família. Os c00112060 e c01269802 que apareceram na busca são de ScanJet e não têm relação.

### 4. Manuais e guias
- Guia do usuário do 4200, p. 55–56, erro "No scanner found": verificar se o scanner está ligado e se o cabo FireWire entre o scanner e a touch screen está bem conectado, depois apertar **Rescan**. Não há passo nenhum sobre driver. https://www.manualowl.com/m/Hewlett-Packard/Designjet-4200/Manual/95000?page=55 e ?page=56
- Manual de serviço do 820/4500/4520/T1100/T1120:
  - O erro 600xx/"No scanner found" pergunta se os cabos USB/FireWire estão ligados ao Panel PC. A correção é trocar o cabo e depois a **Interface Board (Q1277-60004)**.
  - O erro "The driver for the scanner cannot be found" (51-12/51-19) manda fazer "system recovery using the System Recovery DVD".
  - Peças: cabo FireWire do scanner Q1277-60092, cabo FireWire da impressora Q1276-60003.
  - O firmware upgrade "will not detect the necessary connection without the use of the FireWire".
  - Não há peça "FireWire card" listada para o PPC dos 4500/T1100. https://manualmachine.com/hp/designjet820/195460-service-manual e https://manualmachine.com/hp/designjett1100mfp/7310654-service-manual/
- Ficha do 4500 Scanner: o PPC tem Pentium 4 de 2,6 GHz, 1 GB de RAM, HD de 40 GB e "embedded operating system", e vem com 2 cabos FireWire. https://impredu.com/wp-content/uploads/2017/02/HP-PLOTTER-DESIGNJET-4500-SCANNER.pdf
- Datasheet preliminar (draft) do 815mfp: não fala de CPU nem de placa 1394. https://mail.barrister.com/tf/HP/Designjet%20-%20Large%20Format%20Printers/Learning%20Materials/bigcoco/bcc5/datasheet_dj815_(DRAFT_VERSION).pdf

### 5. A placa FireWire do PC de painel do 815mfp/4200
- Peça HP **Q1279-60034**: "Original HP PPC, FIREWIRE CARD and RISER CAR[D]". A placa FireWire do PPC era uma peça de reposição, montada num riser. A página não diz o chip. https://store.emprgroup.com.au/p-294306-q1279-60034.aspx
- PC touch screen original (CopyTechNet): Pentium III de 850 MHz, 256 MB de RAM, touch screen ELO e Windows 2000 Pro OEM. O autor instalou um XP retail e diz que a manutenção e a digitalização funcionaram. Não cita o chip FireWire. https://www.copytechnet.com/forum/technical-forums/fax-printer-technical-discussion/hp/105925-designjet-815mfp-designjet-4200-touchscreen-pc?p=860145
- **Chip: não encontrado** em nenhuma fonte (HP, peças, fóruns).

### 6. Fóruns
- h30434, 815mfp/4200: PPC original com Win2000 e software HP 3.0.1, **Code 10** no Gerenciador de Dispositivos. Já trocaram cabo, bateria e fonte, e estavam esperando uma placa FireWire nova. Sem solução. https://h30434.www3.hp.com/t5/DesignJet-Large-Format-Printers-Digital-Press/Problem-with-DesignJet-815MFD-Scanner-4200-Device-Recognized/m-p/9241764
- h30434, "Designjet 4200 wide format scanner drivers" (2016): um funcionário da HP diz que não há drivers e manda procurar a Contex para a licença do software. Cita o CD Q1279-61001 (link oid=298994, swEnvOid=228). https://h30434.www3.hp.com/t5/DesignJet-Large-Format-Printers-Digital-Press/Designjet-4200-wide-format-scanner-drivers/m-p/5601535
- h30434, "HP Designjet 4200 Scanner Driver": pedido de driver para Vista 64, com o link do Wayback do item 1. Sem resposta. https://h30434.www3.hp.com/t5/DesignJet-Large-Format-Printers-Digital-Press/HP-Designjet-4200-Scanner-Driver/m-p/8825794
- h30434, T1200 HD MFP (Win7 64): o PPC não achava o scanner. Um funcionário da HP apontou cabo FireWire, placa de interface ou a placa principal do PPC. A solução aceita foi **desligar o scanner da tomada por cerca de 5 minutos**, e depois disso ele conectou na hora. https://h30434.www3.hp.com/t5/Scanning-Faxing-Copying/Designjet-T1200-Scanner/m-p/5773570
- h30434, 4500/4520 Upgrade to Windows 10: o software do DJ4200 para XP "never worked" no 7 ou em sistemas posteriores. As imagens do PPC são personalizadas e não existe pacote de upgrade de sistema. https://h30434.www3.hp.com/t5/DesignJet-Large-Format-Printers-Digital-Press/HP-Designjet-4500-Scanner-Upgrade-terminal-to-Windows-10/m-p/8064309
- h30434, 4500 q1277a + HD: software 24.1 no XP. O problema era de nome de impressora longo, sem relação com 1394. https://h30434.www3.hp.com/t5/DesignJet-Large-Format-Printers-Digital-Press/HP-Designjet-4500-q1277a-and-HD-cq654a-Scanners-lose-printer/td-p/6929715
- CopyTechNet 99935 (815mfp): a placa FireWire do PC original foi passada para outra máquina. O **SBP2port.sys deu tela azul** em XP, Vista e 7 (32 e 64 bits). A Contex sugeriu o driver do Crystal Tx40, que não funcionou. O scanner funcionou uma única vez, num Vista antigo, sem conseguir repetir. https://www.copytechnet.com/forum/technical-forums/fax-printer-technical-discussion/hp/99935-hp-815mfp
- ITRC (itrc.hp.com) e o h30499 da época: nenhum resultado sobre esses scanners.

## DEDUÇÕES (sem fonte direta)
1. A HP nunca teve um "HP Designjet 815mfp scanner driver" separado. O driver 1394 era o da Contex (SBP-2 + INF), dentro da imagem do PPC e do CD/DVD de recuperação. Por isso as páginas mostram "no drivers" e os funcionários mandam procurar a Contex.
2. Como o PPC tinha uma placa FireWire própria como peça (Q1279-60034), a HP provavelmente usou um controlador OHCI comum. É mais provável um TI (TSB43AB22/23) ou um VIA VT6306/6307, mas **não há confirmação**. Se o PPC original ainda existir, vale ler o chip na placa ou o PCI VEN/DEV (TI = 104C, VIA = 1106, NEC = 1033, Agere/Lucent = 11C1).
3. O relato de BSOD com sbp2port no CopyTechNet e o Code 10 no fórum da HP batem com o que se vê aqui: o sbp2port da Microsoft trava antes ou durante o login. O caso do T1200, resolvido tirando o scanner da tomada, sugere que o estado do firmware do scanner pode bloquear o login. Isso é só uma hipótese, e não proponho teste porque ele precisa ser conferido no registro do repositório.
4. A página Vista/Vista-64 do 4200 (swEnvOID 2093/2100) pode ter tido um item que hoje se perdeu. Uma busca pelo número do produto (298995) em espelhos de drivers seria o próximo passo de pesquisa, mas este relatório não o fez.

## O que não foi possível
- Abrir as listas SoftwareIndex.jsp de XP e Vista do 4200 (não arquivadas) e fazer o WebFetch direto no web.archive.org (bloqueado; usei o Firecrawl).
- Achar o chip FireWire do PPC, notas de versão com "known issues" de 1394 e páginas de driver dos 820mfp, CC800ps e T1120 com conteúdo próprio.
