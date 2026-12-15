# 5 — Base de conhecimento oficial Contex e parceiros (FireWire / GB67M / HP 815mfp)

Pesquisa somente leitura feita em 15/12/2026. Nada foi baixado nem executado. Os PDFs e as páginas foram lidos como texto (Firecrawl e Wayback Machine).

## Resumo
- O material oficial da Contex sobre FireWire é **genérico**. Não há nota técnica de chipset recomendado (TI ou outro), de comprimento máximo de cabo nem de "FireWire troubleshooting" específico. A busca do FAQ antigo (Atomz, depois ASP) não foi arquivada. Só 5 FAQs isoladas sobreviveram, e nenhuma trata de FireWire.
- O que existe é coerente nos guias de operador de 2003, 2004 e 2007: instalar o WIDEsystem **antes** de ligar o scanner; remover a entrada amarela do Gerenciador de Dispositivos e reinstalar; cartão Smart Card no lugar; reiniciar numa ordem definida; o WIDEsystem precisa ser igual ou mais novo que o modelo; atualizar o firmware pela bandeja do WIDEsystem; usar o modo BOOT se a atualização for interrompida.
- **Contradição oficial sobre a ordem de ligar**: a instalação (2004/2007) manda ligar o scanner e **depois** o PC. A tabela de troubleshooting manda ligar o PC, esperar o Windows carregar e **só então** o scanner.
- Achado prático mais relevante, que não é da Contex: um passo a passo público (copytechnet) mostra que no Win7 o 815mfp aparece como **"Contex hp815mfp IEEE 1394 SBP2 Device"**. O driver correto só se liga trocando o driver à mão para *Imaging devices → Contex A/S → "HP Scanner (1394)"*, depois de instalar o WIDEsystem 3.9.1.

## FATOS (com URL)

### A. Guias de operador da Contex (oficiais)
1. **Guia de 2004** ("Operators Guide – 2004 generation", modelos GQ67D/GR67D/GM67D/GL67D/GK67D/HA68A/HB68A/GN67D/GP67D/GH67D), seção 3.6:
   - "Make sure you have installed WIDEsystem on your PC before you connect the scanner."
   - A sequência é: desligar o PC → conectar o cabo FireWire → "Connect the power cable to your scanner and turn the scanner on" → "Turn on the PC" (**scanner antes do PC**).
   - Se aparecer "Unknown device", desligar tudo, "Wait a few minutes, reconnect the scanner, restart the PC and turn on the scanner" (aqui o **PC vem antes**).
   - "The extra FireWire connector is for daisy-chaining another device … not for interfacing with another PC."
   - "A FireWire card is supplied with the scanner." Para conformidade EMC, usar só os cabos que vêm com o scanner (EN55022/FCC 15). O guia **não fala de comprimento máximo**.
   - Aterramento: o scanner tem plugue de 3 pinos e "Make sure the PC connected to the scanner is likewise power-connected to a grounding-type power outlet".
   - Seção 8.1 "Unknown device": (1) interface não habilitada, conferir se o Gerenciador de Dispositivos lista a controladora; (2) WIDEsystem instalado depois do scanner; (3) cabo frouxo; (4) Smart Card mal inserido (contatos para baixo, até o fim); (5) "turn on the PC and when Windows is loaded, turn on the scanner".
   - Se o scanner foi instalado sem o WIDEsystem, ele aparece com ícone amarelo e "must be removed from the Device manager before re-installing".
   - "Out-of-date versions of WIDEsystem software may not detect your scanner model."
   - Firmware (7.5): a versão aparece em WIDEsystem → aba Info. A atualização é feita em "Advanced Options → Update Scanner Firmware" com o .exe, e o ícone pisca vermelho. O modo BOOT (4.5) se força segurando a tecla Power quando o LED Power fica verde no fim do Init. Também dá pela chave DIL 7 ("Force boot start up").
   - URL: https://web.archive.org/web/20060323232137id_/http://www.contex.com/manuals/opguides/Opguide_wfs_edition2004.pdf
2. **Guia de 2003** (6.ª geração; COUGAR/CHAMELEON 25 e 36): "FireWire is not supported on Windows NT". Usar "only shielded … FireWire (FW) interface cables". Para "Unknown device": desconectar o cabo, tirar a tomada do scanner, desligar o PC, reconectar e reiniciar a instalação do driver. Não fala de ordem de ligar nem de chipset.
   - URL: https://web.archive.org/web/20040806060830id_/http://contex.com/manuals/opguides/Opguide_wfs.pdf
3. **Guia de 2007** (G600/GX67D…): o texto de FireWire e a tabela 8.1 são idênticos aos de 2004.
   - URL: https://contex.com/wp-content/uploads/2018/06/Opguide_WFS_600-Ge-28feb_2007.pdf
   - A ManualsLib traz o mesmo texto: https://www.manualslib.com/manual/883454/Contex-Gx67d.html?page=61 e https://www.manualslib.com/manual/698694/Contex-Hd5450.html?page=58
4. **Guia do Scanner Maintenance e do WIDEsystem 1.1** (2001): modos de status do WIDEsystem. "" (vazio) significa "WIDEsystem has not (yet) detected the scanner". "Programming Mode. Firmware may be downloaded." significa scanner em modo de download. Erro "Invalid Smart Card for this scanner type". A aba Info mostra "Boot Code Revision … cannot be erased (not even by new firmware downloads)".
   - URL: https://web.archive.org/web/20060323232730id_/http://www.contex.com/manuals/usersguides/sm_and_drivers_usersguide.pdf
5. **Oce CS4300** (OEM Contex), troubleshooting com texto idêntico, inclusive "turn on the PC and once Windows has loaded, turn on the scanner": https://www.manualslib.com/manual/1053192/Oce-Cs4300.html?page=109

### B. Site de suporte da Contex arquivado
6. Tabela de SO de 2004: Cougar/Chameleon Tx 36 e outros têm FireWire em "Windows ME, 2000, XP". O suporte "will follow the Microsoft Support Lifecycle Policy". https://web.archive.org/web/20041210000405id_/http://www.contex.com/OScompatibility/default.htm
7. FAQ de 2004: só uma caixa de busca Atomz, que não foi arquivada. https://web.archive.org/web/20041209225505id_/http://www.contex.com/FAQs/default.htm
8. support.contex.com, de 2008 a 2016: a lista CDX mostra apenas as FAQs 0270, 0274, 0281, 0305 e 0307. São sobre o erro 30 de câmera, SCSI Adaptec 2930 no NT, SCSI no XP detectado 8 vezes, rede iJET e JPEG2000. **Nenhuma trata de FireWire.** https://web.archive.org/web/2008id_/http://support.contex.com/FAQ/ e https://web.archive.org/web/20080409111140id_/http://support.contex.com/FAQ/0274.htm
9. Release notes do WIDEsystem 3.9.1 (lista de mudanças de 3.0.x a 3.9.1): o SO é XP, Vista ou 7 (32/64 bits). Os drivers são STI/WIA. Inclui o utilitário **SCANdump**, que grava a NVRAM do scanner num arquivo em %TEMP% para o suporte. Há uma variável IP_TIMEOUT_SECS na seção [IP] de "ctx_scan_200.log" (sic). Outras entradas: "Generic scanner ID for more better install process", "driver … robust towards scanner reboots" (WinXP/Me). **Nenhuma entrada fala de FireWire ou 1394.** https://web.archive.org/web/20150208201243id_/http://support.contex.com/withoutdesign/support/release_notes/widesystem/widesystem_3.9.1.aspx (as notas de 3.4, 3.6.3 e 4.7.0 também foram lidas e também não falam de FireWire)
10. Página de download do WIDEsystem (2009): COUGAR 36 = **GB67D**, CHAMELEON 36 = GD67D, COUGAR 25 = GA67D. A versão para esses modelos é o WIDEsystem NET 3.6.3. O README de 3.4.6 e 3.4.8 é citado ("See the README file"), mas não foi arquivado como página. https://web.archive.org/web/20090213224631id_/http://support.contex.com/software/WIDEsystem/default.htm
11. Página do COUGAR 36: "Model ID: GB67D … **USB 1.1 and SCSI Interfaces**". Não tem FireWire. https://web.archive.org/web/20071009194939id_/http://support.contex.com/productsupport/cougar36/
12. Firmware (2009): para GB67D, GD67D, GA67D etc., a última versão é a **release 79 (build 1345, jun/2008)**. As instruções são "Make sure you scanner is powered on" e "Always run Scanner Maintenance after upgrading". **GB67M não aparece em nenhuma lista.** https://web.archive.org/web/20090213224309id_/http://support.contex.com/firmware/default.htm
13. WIDEsystem 4.5 e 5.4.1 já não listam os modelos G*67D antigos (só SD, HD e IQ). https://web.archive.org/web/20141026064755id_/http://support.contex.com/withoutdesign/support/supported_scanners/widesystem_4.5_supported_scanners.aspx
14. FAQ atual (contex.com/support-faq): instalar o WIDEsystem como **administrador local**. Nada sobre FireWire. https://contex.com/support-faq/

### C. HP e comunidades
15. Guia do HP Designjet 4200 / 815mfp, "no scanner was found": verificar a energia, verificar o cabo FireWire até a touch screen e apertar Rescan. https://www.manualowl.com/m/Hewlett-Packard/Designjet-4200/Manual/95000?page=55
16. Passo a passo para Win7 64 com WIDEsystem 3.9.1 build 38072: o dispositivo aparece como **"Contex hp815mfp IEEE 1394 SBP2 Device"**. É preciso atualizar o driver manualmente, escolhendo na lista Imaging devices → fabricante **Contex A/S** → modelo **HP Scanner (1394)**, e aceitar o aviso de driver não recomendado ou não assinado. https://www.copytechnet.com/forum/technical-forums/fax-printer-technical-discussion/hp/99971-how-to-install-an-hp4200-815mfp-scanner-on-windows-7?p=99971
17. Outro relato: o SBP2port.sys dá tela azul no XP, Vista e 7. O WIDEsystem "does not actually contain drivers for the scanner". Funcionou uma vez, por acaso, num Vista antigo. A Contex sugeriu o driver do "Crystal Tx 40", que não funcionou. https://www.copytechnet.com/forum/technical-forums/fax-printer-technical-discussion/hp/99935-hp-815mfp
18. HP: o software era o CD Q1279-61001, já descontinuado, e a HP manda procurar a Contex. https://h30434.www3.hp.com/t5/DesignJet-Large-Format-Printers-Digital-Press/Designjet-4200-wide-format-scanner-drivers/m-p/5601535
19. Thread do próprio caso (Code 10): já foram feitos troca de cabo, segunda placa FireWire, driver mais recente, bateria do BIOS e medição da fonte (3,3 V lendo 2,9 V). Um técnico sugere verificar o Smart Card e diz que as portas FireWire do scanner são frágeis. Os P/N citados para a placa de comunicação são Q1277-60004 (FireWire) e Q1278-60015 (supostamente USB). https://www.copytechnet.com/forum/technical-forums/fax-printer-technical-discussion/hp/1588840-issue-connect-with-hp-designjet-815mfd-scanner-scanner-4200?p=1589099 e https://h30434.www3.hp.com/t5/DesignJet-Large-Format-Printers-Digital-Press/Problem-with-DesignJet-815MFD-Scanner-4200-Device-Recognized/m-p/9241764
20. Revendedor de outra marca (ScanPro/e-ImageData, não Contex): exige **chipset Texas Instruments** ("Texas Instruments 1394 OHCI Compliant Host Controller") e a placa Unibrain FireBoard. Também recomenda desligar C-states e S-states no BIOS. Serve como referência indireta. https://www.qmsscanners.com/firewirenotes

### Não encontrado (buscado e sem resultado)
- Nenhuma nota oficial da Contex, Colortrac, Ideal/ROWE, Graphtec, Vidar, Océ, Wide Format Imaging, IMS ou Scan-Graphics sobre chipset FireWire recomendado, comprimento máximo de cabo, aterramento específico do 1394 ou necessidade de atualizar firmware para o FireWire funcionar.
- Readme e known issues do WIDEsystem 3.4.x: citados, mas não arquivados em HTML (só os .exe).
- O fórum da Canon (Océ TDS450 no XP) exige login, então não foi lido.
- Os FAQs dinâmicos (search.asp e support_faq.aspx) não foram arquivados.

## DEDUÇÕES (não confirmadas)
- **GB67M** provavelmente é a variante OEM, com sufixo "M", do COUGAR 36 (GB67D). O GB67D de varejo é USB 1.1/SCSI. A versão HP recebeu a placa de comunicação FireWire (Q1277-60004). Por isso o GB67M não aparece nas listas de firmware e de WIDEsystem da Contex, e o suporte vinha pelo pacote HP (Q1279-61001).
- O Code 10 é compatível com o Windows ter ligado o nó SBP-2 ao **sbp2port.sys** genérico (armazenamento), que falha ao iniciar num dispositivo que não é disco, em vez de ligá-lo ao driver de imagem da Contex. O item 16 mostra que o driver certo só se liga por **troca manual** para "HP Scanner (1394)". Se isso não foi feito no XP, é o primeiro suspeito do lado do software. *Conferir no registro do repositório se essa troca manual já foi testada no XP; o item 19 cita apenas "latest driver".*
- A contradição sobre a ordem de ligar sugere que a Contex não considerava a ordem crítica. O mais seguro é seguir a tabela 8.1 (PC primeiro, scanner depois que o Windows carregar) e comparar com a ordem inversa.
- O 3,3 V lendo 2,9 V (item 19) está fora de tolerância para um PHY 1394, cuja faixa típica é de 3,0 a 3,6 V. Isso pode fazer o nó enumerar (Config ROM lida) mas falhar no login SBP-2, o que também resulta em Code 10. É um ponto de hardware que nenhuma documentação oficial cobre.
- Smart Card ausente ou inválido: os guias dizem que o scanner "will function correctly only with a Smart Card inserted". O provável é o erro aparecer no WIDEsystem e não como Code 10, mas vale confirmar o estado do LED.
