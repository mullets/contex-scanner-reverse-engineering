# 09 - Fontes em inglês, com foco em nomes equivalentes e rebrands (Vidar, Contex, HP, OEMs)

English version: [09-ingles-rebrands.en.md](09-ingles-rebrands.en.md)

Data da pesquisa: 2026-12-05. Escopo: fontes em inglês sobre os rebrands e os irmãos do scanner HP Designjet 815mfp (etiqueta Contex GB67M) e sobre as duas falhas. Nada do que já está no brief comum é repetido.

Rótulos: **FATO** = lido na página ou no documento obtido. **RELATO** = caso contado por alguém num fórum, lido na página. **NÃO VERIFICADO** = só trecho de busca, ou dedução minha (marcada "dedução").

## Resumo (pt-BR)

- **FATO, novo e importante para a "identidade" do scanner:** o manual de serviço HP (cc800ps/815mfp/4200) traz a chave DIP de ID no painel do operador com um valor diferente para cada modelo HP: cc800ps `00011000`, 815mfp `00011011`, 4200 `00100101`. O manual Contex local diz que, se a chave mudar, o scanner apaga stitching e calibrações na próxima partida, e que um valor indefinido dá "Invalid Scanner ID" (Ready pisca 3 vezes). Ninguém deve mexer nessa chave sem anotar a posição atual.
- **FATO, contradiz uma equivalência do brief:** o Vidar Atlas 36 / Contex Cougar 36 (GB67D) tem só **USB 1.1 e SCSI**, sem FireWire. Os modelos com placa IEEE 1394 (IMDA) são só os "Tx" e "XL" (Cougar/Chameleon/Premier Tx 36, Chroma/Crystal Tx 40, Magnum XL 54). A letra "GB" em GB67M não prova equivalência com GB67D: o HP 4200 é **GC67M**, e GC67D é o Chameleon 25 (25"). Dedução: o parente mais próximo do 815mfp é a família Tx (técnicos dizem Chroma ou Crystal Tx 40), não o Cougar 36.
- **FATO:** as placas do nosso aparelho (SUCF01 e IMDB01) **não aparecem** na tabela de variantes do manual Contex (que lista SUCA/B/C/D/G/H e IMDA). Dedução: são variantes exclusivas HP; uma placa IMDA de um Vidar/Contex Tx pode não servir direto no lugar da IMDB.
- **FATO (manual HP):** "No scanner found" → cabo e depois placa de interface; erro 60-xxx (29 a 34, 82, 83) = "touch screen does not detect the scanner" (a tela de toque não detecta o scanner) → rodar SCANtest 6 teste 7 e trocar a placa de interface. Scanner morto (sem LED, sem ventilador) → fonte e depois Driver Board (LME). O número Q1278-60044 do manual é a fonte do **PC do painel**, não do scanner.
- **FATO:** os boletins técnicos Contex desta família (FSG/TSB/001 a 004) tratam de correia da câmera, ajuste do driver da lâmpada, ATAC e placa de câmera. **Nenhum** é sobre fonte ou FireWire.
- **FATO, ferramenta útil (Vidar):** "Continuous Self-Test mode" (Forward + Reverse durante o Init) faz o scanner reiniciar e se autotestar em laço até achar um erro, que o WIDEsystem mostra. Serve para pegar falhas intermitentes de partida na bancada. Vale para os modelos Tx/XL da Vidar; para o HP é dedução.
- **FATO (Vidar):** suporte 64 bits só para as séries e/SD/HD; os Tx e os HP OEM ficaram só com drivers de 32 bits (até Vista/XP).
- **FATO:** os OEMs que de fato venderam Contex: HP, Vidar, Ideal, Océ e GTCO/CalComp. **KIP usava scanners Graphtec** e Colortrac é fabricante concorrente; Xerox e Ricoh: nada achado. O GTCO CalComp ScanPlus IV 436CX (CCD 7.500 px RGB+P, placa FireWire, smart card, 12 mm) tem a ficha de um Tx 36 (dedução).
- **Substituto da PPQ-1003D:** nenhum substituto documentado pela Contex ou pela HP. O único número de peça Contex achado para a fonte "ajustada" é **0080A058R01** (lista de descontinuados), e só um trecho de busca o liga ao fusível F4A do manual técnico. Ninguém no eBay vende a PPQ-1003D hoje; a Q1278-60072 recondicionada da LPS aparece no eBay por US$ 89,06.

---

## Falha 1: partida da fonte

### 1.1 Manual de serviço HP (cc800ps / 815mfp / 4200), capítulo de diagnóstico
Fonte: cópia no Scribd do "hp designjet scanner series service manual" (162 páginas). Li o texto que o Scribd mostra na página. Não baixei o arquivo. https://www.scribd.com/document/518970983/cc800-815-4200-series

- **FATO** - Problema 19 "The system does not power up" (o sistema não liga), Q5: "Is the Scanner dead, that is, no fan noise and no LEDs lit?" (o scanner está morto, isto é, sem ruído de ventilador e sem LEDs acesos?). Se sim: "Check, and if necessary replace: 1 - Power Supply Unit 2 - Driver Board" (verifique e, se necessário, troque: 1 - fonte 2 - Driver Board). Q6: se o scanner trava com todos os LEDs acesos, apagar o parameter block, atualizar o firmware e depois trocar a placa principal. https://www.scribd.com/document/518970983/cc800-815-4200-series
- **FATO** - Problema 20 (o original não carrega): tentar trocar Driver Board, fonte, motor de alimentação e placa principal, nessa ordem. https://www.scribd.com/document/518970983/cc800-815-4200-series
- **FATO** - A seção da lâmpada manda verificar se a Driver Board está ligada à fonte quando a lâmpada não funciona. https://www.scribd.com/document/518970983/cc800-815-4200-series
- **FATO** - "No Power Output from Power Supply Unit → Replace the Power Supply Unit (P/N Q1278-60044)" (sem saída na fonte → trocar a fonte, P/N Q1278-60044) fica dentro da seção **Panel PC (Touch Screen) Problems** (problemas do PC do painel / tela de toque), ao lado de falhas de SDRAM, CD-ROM e disquete. Portanto a Q1278-60044 é a fonte do PC do painel, não a SMPS do scanner (Q1278-60072). https://www.scribd.com/document/518970983/cc800-815-4200-series
- **FATO** - Um anúncio no eBay vende "Q1278-60008 Designjet 815mfp, 4200 Scanner PC Power Supply", então existe ainda um terceiro número de peça de fonte para o PC do painel. Não confundir com a SMPS do scanner. https://www.ebay.com/sch/i.html?_nkw=815mfp+power+supply
- Dedução: o fluxo da HP coloca a "Driver Board" LME logo depois da fonte quando o scanner está morto. Isso combina com o caso de 2023 no Copytechnet (já conhecido), em que ventilador e lâmpada, que são cargas da LME, só ligavam com o conector da SUC desligado.

### 1.2 Guia do painel do operador da Vidar: Continuous Self-Test e modo Boot
Fonte: PDF de FAQ da Vidar "Scanner Operation - Panel and Indicators" (2006), arquivado. https://web.archive.org/web/20070306044454id_/http://support.vidar.com/FAQ/FAQ_oppanel.pdf

- **FATO** - Escopo: IDs de modelo GQ67D, GR67D, GM67D, GL67D, GK67D (25" FireWire/USB e 36" FireWire/SCSI), HA68A, GN67D, GP67D, GH67D. https://web.archive.org/web/20070306044454id_/http://support.vidar.com/FAQ/FAQ_oppanel.pdf
- **FATO** - Sequência de partida: todos os LEDs acesos (Init), depois o LED Power fica verde (o painel fica habilitado por pouco tempo), depois Power verde + Wait amarelo (autoajuste), depois só Power verde (pronto). https://web.archive.org/web/20070306044454id_/http://support.vidar.com/FAQ/FAQ_oppanel.pdf
- **FATO** - Modo Continuous Test: apertar Paper Forward e Paper Reverse juntos durante a sequência de Init. O scanner então reinicia e repete o Init em laço. Ele para no primeiro erro, que o WIDEsystem informa. Sai-se desse modo pela chave da tomada traseira. https://web.archive.org/web/20070306044454id_/http://support.vidar.com/FAQ/FAQ_oppanel.pdf
- **FATO** - Modo Firmware Boot: segurar a tecla Power na mesma janela. O LED Power fica vermelho e os outros piscam. Serve para recuperação depois de uma atualização de firmware interrompida. https://web.archive.org/web/20070306044454id_/http://support.vidar.com/FAQ/FAQ_oppanel.pdf
- NÃO VERIFICADO (dedução): o painel HP tem os mesmos LEDs Diagnostic/Wait/Ready/Power (tabela de LEDs do manual HP, 1.3 abaixo), então a combinação de teclas provavelmente funciona também no 815mfp. O Continuous Test seria uma forma de fazer uma falha intermitente de partida ou de init se repetir na bancada, com o WIDEsystem registrando o erro.

### 1.3 A mesma SMPS em mais um irmão: scanners de cartão-janela (aperture card) Contex ACS
- **FATO** - O manual de manutenção do scanner de cartão-janela Contex ACS (ASG/MTM/001, 2003-11-28) tem a mesma seção de SMPS do manual de grande formato: CN3 pinos 6-8 em 3,3 V ±0,1, CN2 pinos 3-5 em 5,3 V +0/-0,1, 12 V +1/-0, 24 V ±1. Tem os mesmos trimpots SVR1/SVR2 e o mesmo fusível F1 F4A. https://manualzilla.com/doc/5999655/cover-page---contex-support
- Dedução: os scanners de cartão-janela ACS 4200/4600 (a Vidar também vendeu um "ACS 4600") quase certamente usam a mesma fonte Mean Well. Isso faz deles mais uma fonte possível de uma PPQ-1003D usada.

### 1.4 Relatos de fóruns e sites de perguntas em inglês (novos nesta série)
- **RELATO** - Copytechnet, HP 4200 (Q1280A, "Contex Model GC67M"), erro 50-195 "stitch write failed" mais "SM firmware error". Kiran Otter culpa um O-ring de borracha ressecado usado como correia do motor de ajuste da câmera, que ele diz ser encontrado em loja de ferragens. O dono diz que o problema começou depois que alguém deixou as câmeras soltas. Não é falha de fonte, mas dá o código do 4200. https://www.copytechnet.com/forum/tech-support/hp/132620-system-error-50-195-on-hp-designjet-scanner-4200-and-sm-firmware-error-etc
- **RELATO** - Copytechnet "designjet 815mfp error07144" (2011): só a pergunta, sem respostas. https://www.copytechnet.com/forum/tech-support/hp/57395-designjet-815mfp-error07144
- NÃO VERIFICADO - Título no Fixya "I have a Contex Chameleon TX 36" scanner that will not power up...no response of any kind" (tenho um scanner Contex Chameleon TX 36" que não liga... nenhuma resposta). A página devolveu HTTP 406 e não pôde ser lida. https://www.fixya.com/support/t8688668-contex_chameleon

## Falha 2: FireWire Código 10

### 2.1 Só os modelos Tx/XL têm FireWire; o Cougar/Atlas 36 não tem
- **FATO** - Página de suporte da Vidar "Atlas 36": Model ID GB67D, "USB 1.1 and SCSI Interfaces". Lista de sistemas: USB 1.1 ou SCSI no Windows 2000/XP/Vista; Mac só com USB. Sem FireWire. https://web.archive.org/web/20091124035030/http://support.vidar.com/productsupport/atlas36
- **FATO** - Contex TSM FSG/TSM/001: GB67D = Cougar 36 com interface USB e SCSI; GD67D = Chameleon 36 só com USB; GE67D/GF67D (Chroma/Crystal Tx 40) com IEEE 1394 e SCSI (IMDA); GK67D/GL67D/GM67D (Tx 36) com IEEE 1394 e SCSI (IMDA). https://www.scribd.com/document/252620203/FSG-TSM-001-2-4
- **FATO** - Manual Contex local FSG/MTM/001, marcações das placas de interface: IMBA (Cougar 25/36), IMBB (Chameleon 25/36/Premier 36), IMDA para todos os Tx 36, Tx 40 e Magnum XL 54. Placas controladoras: SUCA (Cougar/Chameleon 25/36), SUCD (Premier 36), SUCB (Chroma Tx 40, Cougar Tx 36), SUCC (Crystal Tx 40, Chameleon Tx 36), SUCG (Premier Tx 36), SUCH (Magnum XL 54); SUCL/SUCM no adendo Sx 25/XL 42. Arquivo local `/home/claude/agents/placa/man.txt`, seções 3.7-3.9, e https://www.scribd.com/document/252620203/FSG-TSM-001-2-4 para a tabela de modelos.
- Dedução: as placas **SUCF01** e **IMDB01** do nosso aparelho não aparecem em nenhuma tabela de varejo da Contex, então provavelmente são variantes exclusivas HP. Uma placa IMDA da Vidar ou da Contex é o parente elétrico mais próximo, mas nada confirma que seja intercambiável.

### 2.2 A chave de ID decide qual modelo o scanner diz que é
- **FATO** - Manual de serviço HP, erro de sistema 08-147 (Diagnostic piscando, Ready pisca 3 vezes): "Error related to the switch setting on the Operators Panel" (erro relacionado à posição da chave no painel do operador). Posições da chave de ID (0=OFF, 1=ON): cc800ps `00011000`, 815mfp `00011011`, scanner 4200 `00100101`. Erro 08-149 (Ready pisca 5 vezes) = Smart Card inválido, mal encaixado, ou leitor mal ligado à placa controladora. https://www.scribd.com/document/518970983/cc800-815-4200-series
- **FATO** - Manual Contex local, seção 3.10.4: DIP SW1 a SW8 no painel do operador SKD. Cougar 25 = 0x10, Cougar 36 = 0x11, Chameleon 25 = 0x12, Chameleon 36 = 0x13, Premier 36 = 0x19, Chroma Tx 40 = 0x20, Crystal Tx 40 = 0x21, Magnum XL 54 = 0x22, Cougar Tx 36 = 0x23, Chameleon Tx 36 = 0x26, Premier Tx 36 = 0x27. "An undefined switch setting may cause the 'Invalid Scanner ID' Error Code" (uma posição indefinida da chave pode causar o código de erro "Invalid Scanner ID"). O valor fica gravado na flash da placa SUC. Se ele mudar, "all other stored scanner parameters (including Stitching, Basic Calibration and Color Calibration) will be cleared" (todos os outros parâmetros gravados no scanner, incluindo Stitching, Basic Calibration e Color Calibration, serão apagados). Arquivo local `/home/claude/agents/placa/man.txt`, seção 3.10.4.
- Dedução (ordem dos bits tirada da tabela Contex, em que SW1 é o bit mais significativo): HP 815mfp = 0x1B, cc800ps = 0x18, 4200 = 0x25. Nenhum desses está na lista de varejo da Contex, o que combina com as placas SUCF/IMDB exclusivas HP.
- Dedução, ligação com o Código 10: outro relatório desta série descobriu que o INF da Contex casa o aparelho 1394 pelo texto de nome que o scanner informa (`SBP2\Contex__&HP_815MFP_______...`). Nossa unidade mostra o nome correto no Gerenciador de Dispositivos, então a chave de ID e o firmware da SUC estão dando uma identidade válida. O Código 10 vem então depois da enumeração (start/login), não de um ID de modelo errado.
- Aviso prático (dedução): fotografar a chave de ID antes de qualquer trabalho no painel ou nas placas. Uma chave esbarrada apaga a calibração sem aviso (ver as notas dos erros 30/40).

### 2.3 Fatos sobre drivers e sistemas da HP e da Vidar
- **FATO** - Documento HP c00014045: "No scanner was found" (nenhum scanner encontrado) → verificar se o scanner está ligado e se o cabo FireWire está conectado nas duas pontas, depois apertar Rescan. Erro (13496) = "initializing or warming up" (inicializando ou aquecendo); esperar até só a luz de power ficar acesa. Erro (-6) = nenhum scanner selecionado ou presente. https://support.hp.com/us-en/document/c00014045
- **FATO** - Manual de serviço HP: "No scanner found" Q2-Q3: os cabos USB ou FireWire estão conectados? Já rodou o Rescue Disk? Se sim: 1 - trocar o cabo de interface, 2 - trocar a placa de interface. Erro de sistema 60-xxx (29 a 34, 82, 83), com Ready piscando 4 vezes = "The touch screen does not detect the Scanner" (a tela de toque não detecta o scanner): rodar SCANtest 6 Test 7 (Complete Hardware Test) para confirmar, depois trocar a placa de interface. https://www.scribd.com/document/518970983/cc800-815-4200-series
- **FATO** - Tabela de sistemas da Vidar (captura de 2011): suporte 64 bits só para os modelos SD, HD, FLEX e da série e (ex.: Atlas 600e GU67D). Os modelos Tx não estão nessa lista. Plug-ins antigos do WIDEsystem só para Windows XP 32 bits e 2000. https://web.archive.org/web/20110214172004/http://support.vidar.com/swcompatibility/default.htm
- **FATO** - Página Contex "XL & TX Series": último WIDEsystem 3.6.3 build 26795 (janeiro de 2009), firmware "Version 60 Build 1094", só Windows 32 bits (Vista, XP, Server 2003, 2000), Mac PowerPC só com FireWire. A página também lista todos os pares de nomes Contex/Vidar. https://contex.com/support/xl-tx-series/
- **RELATO** - Copytechnet (2016): um técnico atualizou o PC original do painel, Pentium III 850 MHz / 256 MB, do Windows 2000 OEM para o Windows XP de varejo. Foi preciso o driver de toque ELO 5.5.3 (serial). Scanner Maintenance e digitalização então "works perfectly" (funcionam perfeitamente). Ele chama o scanner de "the equivalent of a Contex Crystal Tx 40" (o equivalente a um Contex Crystal Tx 40). https://www.copytechnet.com/forum/tech-support/hp/105925-designjet-815mfp-designjet-4200-touchscreen-pc
- **RELATO** - Reddit (2026): um dono que está restaurando um Contex Chameleon Tx 36 (GL67D) o usa por **SCSI** no Windows XP, onde o WIDEsystem e o Scanner Maintenance o enxergam. https://www.reddit.com/r/ScanSnap/comments/1wzqn46/looking_for_photos_and_a_few_details_on_a_contex/
- **RELATO** - Mesmo dono, outro post: duas placas FireWire PCIe (TI TSB43AB23 atrás de uma ponte PCIe-para-PCI ASMedia ASM1083) impediram um Dell OptiPlex 7010 de completar o POST. Ele encomendou uma placa PCI convencional com controlador LSI/Agere para o Contex. Nenhum sucesso com FireWire relatado ainda. https://www.reddit.com/r/SleepingOptiplex/comments/1wki8wc/dell_optiplex_7010_tower_project_reverse/
- Dedução: a família Tx tem uma porta SCSI na placa IMD (Kiran Otter também sugeriu SCSI, já conhecido). Se a nossa IMDB01 tiver o conector SCSI montado, o SCSI é um jeito de testar a saúde da SUC e do firmware sem envolver o chip 1394.

## Outros (câmera/perfil, equivalentes, fontes de peças)

### 3.1 Erros de câmera / perfil de luz 30 e 40 (manual HP)
- **FATO** - Erro 30-xxx: se limpeza e Scanner Maintenance já foram feitos → verificar o ajuste da câmera e trocar a placa da câmera se preciso. Erro 32-xxx: atualizar o firmware, verificar o fio de stitching, verificar o ajuste da câmera, trocar a placa principal. Erro 40-xxx: se a lâmpada não acende → lâmpada, depois driver board, depois placa principal; se acende → limpar e rodar o Scanner Maintenance, depois lâmpada, depois placas de câmera. Erro 50-17 a 50-99 → Scanner Maintenance; 50-100 a 50-217 → apagar o parameter block, atualizar o firmware, rodar o Scanner Maintenance, trocar a placa principal. https://www.scribd.com/document/518970983/cc800-815-4200-series
- **FATO** - Erros de correção da câmera: rodar SCANtest 6 Test 9 e olhar o perfil de luz. Entre as causas listadas estão "Corrupted Basic Calibration - Erase the parameter block and run the Scanner Maintenance" (Basic Calibration corrompida - apague o parameter block e rode o Scanner Maintenance) e a troca da placa da câmera. https://www.scribd.com/document/518970983/cc800-815-4200-series
- Dedução: uma chave de ID do scanner alterada (2.2) também apaga a Basic Calibration, o que daria o mesmo quadro de erro 30/40 até rodar de novo o Scanner Maintenance com uma folha válida.

### 3.2 Tabela de equivalência de modelos (pares verificados)
| Contex | Vidar | Model ID | Interface | Fonte |
|---|---|---|---|---|
| Cougar 25 | Atlas 25 | GA67D | USB + SCSI | https://contex.com/support/xl-tx-series/ |
| Chameleon 25 | Select 25 | GC67D | USB | https://contex.com/support/xl-tx-series/ |
| Cougar 36 | Atlas 36 | GB67D | USB 1.1 + SCSI | https://web.archive.org/web/20091124035030/http://support.vidar.com/productsupport/atlas36 |
| Chameleon 36 | Select 36 | GD67D | USB | https://contex.com/support/xl-tx-series/ |
| Chameleon Premier 36 | Select M36 | GG67D | USB | https://contex.com/support/xl-tx-series/ |
| Chroma Tx 40 | Atlas 40 | GE67D | 1394 + SCSI (IMDA) | https://contex.com/support/xl-tx-series/ |
| Crystal Tx 40 | Select 40 | GF67D | 1394 + SCSI (IMDA) | https://contex.com/support/xl-tx-series/ |
| Cougar Tx 36 | Atlas P36 | GK67D | 1394 + SCSI (IMDA) | https://contex.com/support/xl-tx-series/ |
| Chameleon Tx 36 | Select P36 | GL67D | 1394 + SCSI (IMDA) | https://contex.com/support/xl-tx-series/ |
| Premier Tx 36 | Select MP36 | GM67D | 1394 + SCSI (IMDA) | https://contex.com/support/xl-tx-series/ |
| Magnum XL 54 | Atlas P54 | GH67D | 1394 + SCSI | https://contex.com/support/xl-tx-series/ |
| Chroma XL 42 | Atlas P42 | GN67D | 1394 + USB | https://contex.com/support/xl-tx-series/ |
| Crystal XL 42 | Select P42 | GP67D | 1394 + USB | https://contex.com/support/xl-tx-series/ |
| Cougar Sx 25 | Atlas SP25 | GQ67D | 1394 + USB | https://contex.com/support/xl-tx-series/ |
| Chameleon Sx 25 | Select SP25 | GR67D | 1394 + USB | https://contex.com/support/xl-tx-series/ |
| (só Vidar) | Atlas H42 / Select H42 | GS67D / GT67D | - | https://contex.com/support/xl-tx-series/ |
| Cougar G600 | Atlas 600e | GU67D | série 600e (drivers 64 bits) | https://contex.com/support/g600-series/ |

A coluna de interface das linhas 12-15 vem da tabela de ícones do guia do painel da Vidar (1.2). A tabela da página da Contex não informa as interfaces.

- **FATO** - HP Scanner 4200 42" Q1280A = "Contex Model GC67M" (afirmação de quem postou no fórum sobre a etiqueta). https://www.copytechnet.com/forum/tech-support/hp/132620-system-error-50-195-on-hp-designjet-scanner-4200-and-sm-firmware-error-etc
- Dedução: GC67D é o Chameleon de 25", então os códigos "M" da HP são uma numeração à parte. GB67M ≠ GB67D.
- **RELATO, conflitante:** Kiran Otter chama o scanner do 815mfp de Chroma Tx 40 (já conhecido). pgodfrey o chama de Crystal Tx 40 (2.3). Em 2017 Kiran também escreveu "GTCO/Calcomp made the scanner on the HP CC800PS/815MFP/820MFP/4200/4500/4520/T1100MFP/T1200 HD & SD scanners" (a GTCO/Calcomp fez o scanner dos HP CC800PS/815MFP/820MFP/4200/4500/4520/T1100MFP/T1200 HD & SD). Isso bate de frente com a etiqueta Contex da nossa unidade. https://www.copytechnet.com/forum/tech-support/hp/119069-maintenance-calibration-sheets-for-hp-designjet-scanner-4200-and-if-possible-4500-too

### 3.3 Quais marcas OEM de fato venderam scanners Contex
- **FATO** - Digital Engineering 24/7: "Contex scanners are sold under a variety of names, including Ideal/Contex, Océ, HP, GTCO/CalComp, and Vidar" (scanners Contex são vendidos sob vários nomes, incluindo Ideal/Contex, Océ, HP, GTCO/CalComp e Vidar). O mesmo artigo: "Graphtec scanners are included as part of scan/print/copy systems from KIP and Paradigm Imaging" (scanners Graphtec fazem parte dos sistemas de digitalização/impressão/cópia da KIP e da Paradigm Imaging). A Colortrac é descrita como fabricante separada. https://www.digitalengineering247.com/article/large-format-scanners-suited-for-engineering
- **FATO** - Linha do tempo da Contex: Vidar Systems adquirida em 2002; Ideal Scanners and Systems adquirida em 2007. https://contex.com/insights/contex-100-years-of-inventions
- **FATO** - Relatório FLAAR: os scanners Contex eram vendidos nos EUA pela Ideal e na Europa pela HP; a HP começou com o combo cc800ps (um scanner Contex sobre uma Designjet 800ps). Os scanners XES/Xerox levavam o nome "Synergix". O relatório não diz quem os fabricava. http://www.wide-format-printers.org/2FLAAR_reports/free/fineart/705732_Wide_Format_Scanners_G_VI.pdf
- **FATO** - Ficha técnica do GTCO CalComp ScanPlus IV 436CX (rev. 3/05): 36", um único CCD 4-linear com 7.500 pixels (trios RGB + pancromático P&B), FireWire e USB 2.0, placa de interface FireWire incluída, kit WIDEsystem, upgrade por Smart Card, mídia de 0,47" (12 mm), 180 W. https://cdn.thomasnet.com/ccp/01057019/132596.pdf
- NÃO VERIFICADO (dedução): o CCD 7500 x (3+1), o upgrade BASIC/PLUS por smart card e a placa 1394 batem com a descrição do Contex Tx 36 no FSG/MTM/001, então o 436CX provavelmente é uma unidade da classe Tx 36 com outra marca.
- **FATO** - contexparts.com vende peças "for your Contex, Vidar, GTCO/Calcomp, IDEAL or Oce scanner" (para o seu scanner Contex, Vidar, GTCO/Calcomp, IDEAL ou Océ). https://www.contexparts.com/
- **RELATO** - O dono do Chameleon Tx 36 no Reddit diz que a folha de calibração P/N 6779D126 "appears to have also been used with some HP DesignJet and Océ" systems (parece ter sido usada também com alguns sistemas HP DesignJet e Océ); a Contex embalava os P/N 6799D116 / 6799D116R01. https://www.reddit.com/r/ScanSnap/comments/1wzqn46/looking_for_photos_and_a_few_details_on_a_contex/
- Não encontrado: nenhum modelo Ricoh, KIP ou Xerox confirmado como Contex Cougar/Chameleon/Tx com outra marca. Outro relatório desta série (05) achou um tópico polonês sobre um Océ TCS 400 (fabricado pela Contex) com sintoma parecido no Gerenciador de Dispositivos.

### 3.4 Boletins de serviço
- **FATO** - O FSG/TSM/001 rev. 2.4 (2006-05-11) lista os boletins técnicos de serviço da família: FSG/TSB/001 Camera Alignment (Camera Motor Drive Belt), FSG/TSB/002 Lamp Driver Adjustment, FSG/TSB/003 ATAC Calibration on XL 42, FSG/TSB/004 Camera Spare Part Board 6735D001R01. Não há nenhum sobre a fonte ou a placa de interface. https://www.scribd.com/document/252620203/FSG-TSM-001-2-4
- **FATO** - A lista de peças de reposição da família é a SOG/PLS/013 rev. 1.8 (cobre Cougar/Chameleon 25/36, Premier 36, Tx 40, Tx 36, Magnum XL 54, Sx 25). Não encontrada online. https://www.scribd.com/document/252620203/FSG-TSM-001-2-4
- Dedução: o TSB/001 (correia do motor da câmera) combina com a explicação do O-ring de Kiran para o erro 50-195 no 4200 (1.4).

### 3.5 Substituto da PPQ-1003D e números de peça Contex
- **FATO** - A lista de descontinuados do contexparts.com inclui "Switch Mode Power Supply, Adjusted | 0080A058R01", "85W SMPS, Triple Output | 0080A062R01" e "Power Supply (SMPS) – 1 | 0080A074R01". Também lista "IMGA, Interface Module, IEEE 1394 and USB | 6841A001R01", "IMHA ... IEEE 1394 and USB | 6746D001R01", IMBA 6734D001R01, IMBB 6734D002R01, SUCA 6732D001RA1, SUCD 6732D004RA1, LMEA 6741A001R01. https://www.contexparts.com/discontinued-model/
- NÃO VERIFICADO (só trecho de busca) - Um trecho do Scribd do FSG/TSM/001 mostra "SMPS (0080A058R01) F4A, IEC127-2/2, UL R/C, 5 x 20 mm. 0177A060202" e "Switch Mode Power Supply, Adjusted CTX-Z07H, 68W SMPS, Triple Output". As páginas de peças de reposição não carregaram na cópia raspada. https://www.scribd.com/document/252620203/FSG-TSM-001-2-4
- Dedução: a 0080A058R01 ("Adjusted", fusível F4A) muito provavelmente é o número de peça próprio da Contex para a PPQ-1003D ajustada de fábrica usada nesta família. Está descontinuada. Nenhum documento da Contex ou da HP encontrado indica outra fonte como substituta direta.
- **FATO** - A LPS anuncia a Q1278-60072 recondicionada no eBay por US$ 89,06, com notas do vendedor "Refurbished and tested" (recondicionada e testada), especificações do item "Country of Origin: China" e devolução em 30 dias. https://www.ebay.com/itm/377694347677
- **FATO** - Um vendedor do eBay britânico anuncia a Q1278-60072 como "New" (nova) por US$ 70 ou melhor oferta, com compatibilidade cc800ps, 4200 e "DesignJet 4500 Series" e "Country of Origin: Denmark". A afirmação sobre o 4500 contradiz as listas de revendedores do relatório psu/04 (o 4500 usa a Q1277-60090). https://www.ebay.co.uk/itm/167979655856
- **FATO** - Um anúncio no eBay dos EUA vende um "HP CAMERA Mother Board Fire Wire Power Supply Etc Parts Lot DESIGNJET 815 MFP" como "For parts or not working" (para peças ou sem funcionar), US$ 299, sem devolução. https://www.ebay.com/itm/256269054186
- **FATO** - Busca no eBay.com por "PPQ-1003D": 0 resultados em 2026-12-05. https://www.ebay.com/sch/i.html?_nkw=PPQ-1003D
- **FATO** - A Hess Computers anuncia a placa LMEA (6741A001R01) como compatível com Contex Cougar/Chameleon 25/36, Premier 36, Magnum 54, Crystal/Chroma 40 e Vidar Atlas/Select 25/36/40/54. É mais uma confirmação entre marcas de que a LME é compartilhada. https://www.hesscomputers.com/Contex_ideal_wide_format_large_format_scanners_parts_consumables.html

## Buscas feitas

Todas em inglês, salvo indicação. Ferramentas: busca e raspagem do Firecrawl, Wayback Machine via Firecrawl, ScrapeCreators Reddit, provedores do eBay.

1. `site:copytechnet.com 815mfp`
2. `Vidar "Atlas 36" scanner power supply` (0 resultados)
3. `"Vidar" "Select 36" OR "Atlas P36" OR "Select P36" OR "Atlas 600e" scanner`
4. `"Cougar 36" OR "Chameleon 36" Contex scanner problem` (0 resultados)
5. `site:copytechnet.com "4200" scanner designjet`
6. `site:copytechnet.com contex scanner`
7. `site:copytechnet.com "cc800ps" OR "cc800" OR "vidar" OR "chroma tx"` (0 resultados)
8. `copytechnet "Designjet 815mfp / Designjet 4200 Touchscreen PC"`
9. `"GB67M" OR "GC67M" Contex HP scanner` (0 resultados)
10. `"Q1278-60072" OR "Q1278-60015" power supply scanner`
11. `Contex OEM scanner Océ Xerox KIP rebrand wide format "Contex" manufactured`
12. `Vidar Systems IDEAL Scanners Contex acquisition history`
13. `Océ "TC4" OR "CS4036" OR "CS4042" scanner Contex`
14. `site:contexparts.com power supply`
15. `Contex scanner "power supply" "6799D" OR "6700D" OR "0040D" Chameleon Cougar`
16. `"0080A058" OR "0080A058R01" Contex`; `"0080A058R01"`; `Scribd FSG/TSM/001 "0080A058R01" SMPS F4A`
17. `"PPQ-1003D" OR "PPQ-1003" scanner replacement OR substitute OR equivalent`
18. Wayback: vidar.com → /wideformat/ → sitemap → support.vidar.com → FAQ → FAQ_oppanel.pdf → productsupport/atlas36, atlasp36 (não arquivada), atlas40 (não arquivada) → swcompatibility
19. `"support.vidar.com" FAQ firewire OR 1394 OR "power supply"`
20. `Contex scanner FireWire "IEEE 1394" troubleshooting "WIDEsystem" not detected driver`
21. `"815mfp" OR "scanner 4200" firewire "code 10" OR "yellow exclamation" OR "not recognized"`
22. Reddit (ScrapeCreators): `815mfp scanner`, `Contex scanner firewire`, `Designjet 4200 scanner`, mais dois tópicos lidos por inteiro
23. `Océ scanner "made by Contex" OR "manufactured by Contex" OR "Contex OEM"`
24. `Xerox wide format scanner Contex OEM "Xerox" "Contex" 6204 OR 8825 OR "Wide Format Scan System"`
25. `"IDEAL Scanners" "Contex" OEM history "Ideal" wide format scanner brand`
26. `Océ scanner "Contex" Chroma OR Crystal OR Cougar OR Chameleon OR "Tx 40" rebadged`
27. `GTCO CalComp wide format scanner Contex "ScanPlus" OR "Cougar" OR "Chameleon"`
28. `ebay "PPQ-1003D" OR "PPQ-1003" Mean Well power supply`
29. `ebay Contex scanner power supply "Chroma" OR "Crystal" OR "Cougar" OR "Chameleon" OR "Vidar" SMPS`
30. Provedor eBay UK/DE: `PPQ-1003D` (UK, DE), `Q1278-60072`, `Q1278-60015`, `Contex scanner power supply`; páginas do eBay.com `PPQ-1003D`, `815mfp power supply`
31. `site:eevblog.com OR site:badcaps.net Contex scanner OR "815mfp" OR "PPQ-1003"` (0 resultados)
32. `site:fixya.com OR site:ifixit.com "815mfp" OR "scanner 4200" OR "cc800ps" OR "Contex" scanner`
33. `support.hp.com "Designjet 815mfp" scanner troubleshooting document power firewire`
34. `site:widescansystems.com power supply OR SMPS OR "815mfp" OR "4200"` (0 resultados)
35. `"Contex" wide format scanner power supply repair not starting forum`
36. `"Vidar" scanner "firewire" OR "1394" not detected "Atlas" OR "Select" OR "Titan" driver problem`

## Não encontrado

- Nenhum tópico em inglês de fórum, EEVblog, Badcaps, iFixit ou Reddit sobre falha de partida da PPQ-1003D num scanner com marca Vidar, GTCO/CalComp, Océ ou Ideal.
- Nenhum relato em inglês de FireWire Código 10 num Vidar Atlas P36 / Select P36 / Atlas 40 / Select 40, ou num GTCO ScanPlus IV.
- Artigos da base de conhecimento da Vidar: o FAQ era um formulário de busca, e as entradas individuais (support.vidar.com/FAQ/NNNN.htm) não eram acessíveis sem a busca.
- Páginas "Technical Restricted Support" da Vidar e páginas de "service information" ou "error codes" da Contex: protegidas por senha.
- Páginas arquivadas de suporte da Vidar para Atlas P36 e Atlas 40: não estão na Wayback Machine.
- A lista de peças de reposição Contex SOG/PLS/013 e o texto dos TSB/001-004.
- Um substituto direto documentado para a PPQ-1003D em qualquer documento da Contex, da Vidar ou da HP.
- Nenhum produto Ricoh, KIP ou Xerox confirmado como Contex Cougar/Chameleon/Tx com outra marca (a KIP usava Graphtec).
- A resposta do Fixya "Chameleon TX 36 will not power up": a página devolveu HTTP 406.
- Nenhum anúncio atual no eBay de uma PPQ-1003D avulsa (EUA, Reino Unido, Alemanha).
