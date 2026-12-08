# 10 — Como o WIDEsystem fala com scanners FireWire, outros Contex com Código 10, firmware e placa de interface

Pesquisa de 7→8/dez/2026. Só leitura: nada foi gravado no scanner, nada foi enviado a ninguém, nenhum arquivo do fabricante foi publicado.

Rótulos: **[fato, fonte]** = lido na fonte citada; **[fato, análise local]** = lido em arquivo do fabricante que já estava em `/home/claude/fw/` ou em `/mnt/user-data/uploads/` (o arquivo não vai para o Git); **[relato, fonte]** = dito por terceiro num fórum; **[dedução]** = conclusão minha.

Não repete o que já está em `research/noite-2026-12-06/02, 03, 34, 35, 37, 57, 58`, `research/equivalentes-erros/10` e `docs/pt-BR/hipoteses.md`. Usa esses textos e acrescenta o que é novo.

## Resumo

1. **Achado mais importante: há um caso público quase igual ao nosso, com um Contex Chameleon Tx 36.** Windows XP 32 bits, placa FireWire PCI LSI/Agere, WIDEsystem instalando `scsiscan.sys`. Resultado: Código 10, evento do `sbp2port` com status final **0xC0000185**, igual ao da CAMP. O autor capturou o Windows montando **INQUIRY (0x12)** e, em algumas tentativas, **MODE SENSE(6) (0x1A)** na partida. Reinstalar WIDEsystem não resolveu. Uma das duas portas FireWire do scanner não era detectada. O scanner só funcionou pela **placa SCSI** [relato, Reddit r/SleepingOptiplex, u/BobVA69, set–nov/2026].
2. **O WIDEsystem não tem driver 1394 próprio.** A pilha é a da Microsoft: `ohci1394` → `1394bus` → `sbp2port` (cria o nó SBP2\…) → `scsiscan.sys` (driver de imagem SCSI da Microsoft), com o minidriver WIA da Contex (`ctxwia.inf` + DLLs) em modo usuário [fato: relato acima + documentação da Microsoft; dedução sobre os nomes exatos das DLLs].
3. **Os IDs de hardware reais** de um Contex FireWire no Windows estão publicados (máquina com HP T1100 MFP): `SBP2\CONTEX__&HP_DJ_T1100_MFP_&CMDSETID104D8&GENSCANNER`, `…&CMDSETID104D8`, `…&LUN0`, `SBP2\GENSCANNER`, `GENSCANNER`, e compatível `SBP2\24734&66776&6`. 24734 = 0x609E, 66776 = 0x104D8, 6 = scanner. Para o 815mfp devem trocar só o texto do modelo [fato, driveridentifier; dedução para o 815mfp].
4. **Correção de peça:** a **Q1278-60015 é a placa FireWire do 815mfp/4200** (a nossa IMDB). A **Q1277-60004** é da geração seguinte (4500, 820mfp, T1100, T1200, HD Scanner) e é "Firewire only, no USB port". Não é placa USB, nem placa para o 815mfp [fato, manual de serviço HP e LPS]. A placa de interface do **cc800ps** é a **Q1261-60015** (pela tabela de modelos do firmware, IMBB, USB 1.1) [fato, manual HP; dedução sobre o tipo].
5. **Firmware:** o scanner roda **Executable 1335 (nov/2007)**. O pacote público da Contex (`fw60060-1094`) traz **Revision=1094 (set/2005)** [fato, análise local do cabeçalho do `.fir`]. O instalado é mais novo que o público, então gravar o 1094 seria um rebaixamento. Não achei "R61 B1172" nem nenhum outro firmware HP publicado.
6. **Teste mais decisivo continua o mesmo, com um detalhe novo:** no XP, ligar o rastreio e ver **se o Windows chega a mandar INQUIRY/MODE SENSE**. Se chegar, o login SBP-2 passou e a falha é a resposta SCSI (o firmware em erro devolve CHECK CONDITION a quase tudo). Se não chegar, a falha é no login. O Linux no iMac, com o console gravando, responde a mesma pergunta sem rastreio do Windows.

---

## 1. Como o WIDEsystem fala com scanners FireWire

### 1.1 A pilha de drivers

- [fato, [Microsoft, WIA Architecture Overview](https://github.com/MicrosoftDocs/windows-driver-docs/blob/staging/windows-driver-docs-pr/image/wia-architecture-overview.md)] A Microsoft fornece drivers de imagem em modo kernel para USB, SCSI e IEEE 1394. O fabricante só escreve um driver de kernel se o aparelho não funcionar com os da Microsoft. O minidriver WIA do fabricante roda em modo usuário e fala com o kernel por CreateFile/ReadFile/WriteFile/DeviceIoControl.
- [fato, [Microsoft, INF files for still image devices](https://learn.microsoft.com/en-us/windows-hardware/drivers/image/inf-files-for-still-image-devices)] O INF de scanner inclui `sti.inf` e pede `STI.USBSection` (→ `usbscan.sys`) ou `STI.SCSISection` (→ `scsiscan.sys`). Não existe uma seção "1394" separada.
- [fato, [Microsoft, SCSI Driver](https://learn.microsoft.com/en-us/windows-hardware/drivers/image/scsi-driver)] O driver SCSI de imagem transforma ReadFile/WriteFile em comandos SCSI READ/WRITE e aceita CDBs próprios do fabricante por DeviceIoControl.
- [relato, Reddit, u/BobVA69, Chameleon Tx 36] "WIDEsystem installs `scsiscan.sys`, Device Manager reports Microsoft components in the stack." https://www.reddit.com/r/SleepingOptiplex/comments/1wki8wc/dell_optiplex_7010_tower_project_reverse/
- [relato, OSR, 2003, já citado em `equivalentes-erros/10` §2.9] Câmera SBP-2 na classe Imaging carrega `scsiscan.sys` sobre `sbp2port.sys`.
- [fato, [Microsoft, KB 2516445](https://support.microsoft.com/en-us/servicing/os/windows/2018/11/blocking-the-sbp-2-driver-and-thunderbolt-controllers-to-reduce-1394-dma-and-thunderbolt-dma-threats)] Quando o Windows vê um ID de hardware SBP-2, carrega o `sbp2port.sys` e libera o DMA físico 1394 para o aparelho. O DMA físico vem desligado por padrão. A classe de instalação do SBP-2 é `{d48179be-ec20-11d1-b6b8-00c04fa372a7}`, e ela pode ser bloqueada por política de grupo.
- [dedução] Então a pilha do 815mfp no XP é: `ohci1394.sys` → `1394bus.sys` (nó `1394\609E&10483`, `sbp2.inf` da Microsoft) → `sbp2port.sys` (cria o nó filho `SBP2\Contex__&hp_815mfp…`) → `scsiscan.sys` (ligado pelo `ctxwia.inf` da Contex) → minidriver WIA da Contex (DLL em `system32`) → `ctx_scan_2000.dll` → WIDEsystem/Nextimage. A Contex **não** tem driver 1394 nem filtro próprio nessa pilha, até onde as fontes mostram. Falta confirmar com `devcon stack` e a lista de arquivos do driver (seção 5).
- [fato, [MerlijnWajer/contex-scanning](https://github.com/MerlijnWajer/contex-scanning)] O driver de baixo nível da Contex é a `ctx_scan_2000.dll` (com `ScanWing.dll`), instalada pelo WIDEsystem. Ela exige o `Settings.ini` em `C:\ProgramData\Contex\WIDEsystem\` e um `CtxWia64.dll` em `System32`. O exemplo de `Settings.ini` traz `USBdriverVersion=49877`, o mesmo número da versão 4.4.0.49877 do `ctxwia.inf`.
- [fato, análise local de `CtxPrgm.exe`, o programa de firmware do pacote 6G_1094] O gravador de firmware também usa a `ctx_scan_2000.dll` (funções `scanOpenScanner`, `scanGetNextScanner`, `scanRescanScsiBus`, `scanSendDiagnostic`) e mostra o scanner como "%s (1394)", "(SCSI)" ou "(USB)". Tem mensagens "Please un-plug the 1394/firewire cable for 10 seconds…" e "Windows did not detect the scanner after switching it to boot mode."
- [dedução] Consequência prática: **atualizar firmware também depende do FireWire funcionando** (e de o Windows reconhecer o scanner de novo em Boot Mode, outro ID). Não há rota de firmware que contorne o Código 10.

### 1.2 Quando o login acontece e por que isso vira Código 10

- [dedução, apoiada em KB 943104 e no relato do Chameleon] O `sbp2port` só tenta o login quando o nó SBP2 recebe a ordem de partida do PnP. Isso só ocorre depois que algum INF foi ligado ao nó (sem INF fica Código 28, e nem há tentativa). Se o login, o INQUIRY ou outro comando da partida falham, o `sbp2port` recusa a partida, grava o evento com o status (aqui C0000185) e o Gerenciador mostra Código 10.
- [relato, Chameleon Tx 36] O rastreio dele mostra o Windows **montando INQUIRY e, às vezes, MODE SENSE(6)** na partida, antes do Código 10.
- [dedução] Isso dá um teste novo para o nosso caso. O relatório 14 (`noite-2026-12-06/14`) mostra que, com erro de inicialização, o firmware aceita LOGIN e responde INQUIRY, TEST UNIT READY e REQUEST SENSE, mas devolve CHECK CONDITION aos outros comandos. Se o Windows exige MODE SENSE na partida e o scanner está em NOT_READY, a partida pode falhar **mesmo com o login funcionando**. Contra isso, no nosso caso o console com sci=3 não mostrou linha de login (`estado-atual.md` §2). Os dois casos se separam olhando se o Windows chega a mandar comandos (seção 5, item 6) ou pelo Linux.
- [fato, Microsoft KB 2516445] Se alguma política de "impedir instalação de drivers desta classe" estiver ativa para a classe SBP-2, o `sbp2port` não carrega. [dedução] No XP do iMac isso é improvável. Num Windows 10 corporativo, vale olhar.

### 1.3 IDs de hardware: o que o Windows gera e o que o INF espera

- [fato, [driveridentifier, máquina anônima com HP Designjet T1100 MFP](https://www.driveridentifier.com/scan/hp-designjet-t1100-mfp-1394/driver-detail/7612DC23ECB24F49BE939401E082137D/452959/37a2f1da2cca65680f5adde83806a1ac/1021401547/SBP2%5CContex__%26HP_DJ_T1100_MFP_%26CmdSetId104d8)] IDs de hardware de um scanner Contex FireWire real: `SBP2\CONTEX__&HP_DJ_T1100_MFP_&CMDSETID104D8&GENSCANNER`, `SBP2\CONTEX__&HP_DJ_T1100_MFP_&CMDSETID104D8`, `SBP2\CONTEX__&HP_DJ_T1100_MFP_&LUN0`, `SBP2\GENSCANNER`, `GENSCANNER`. Compatível: `SBP2\24734&66776&6`. Classe "image", fabricante Contex A/S.
- [dedução] 24734 = 0x609E (Unit_Spec_ID), 66776 = 0x104D8 (Command_Set), 6 = tipo scanner. Bate com a Config ROM do nosso scanner (`estado-atual.md` §3, item 8). Para o 815mfp o esperado é `SBP2\CONTEX__&HP_815MFP_______&CMDSETID104D8` e irmãos (relatório 35).
- [fato, mesma página] O mesmo INF Contex (data declarada 19/fev/2002, mas lista o T1100, que é de ~2007; [dedução] a data é fixa no INF, não a da versão) cobre SCSI, USB e 1394 num arquivo só. Entradas 1394 relevantes: "hp 815 mfp (1394)", "hp scanner 4200", "HP 4500 Scanner (1394)", "hp Great Wall (1394)" (GD67M), "hp cc800ps+ (1394)", todas as Contex Tx 36/40 (Cougar, Chameleon, Chroma, Crystal, Premier, Magnum), Sx 25, XL 42, HS 36/42, Hawkeye, "Vidar Scanner (1394)", Océ CS 4032/4033/4037/4038/4044/4045/4054/4055, MS 4037/4038, e "Scanner in Boot Mode (1394)" com `SBP2\&&CmdSetId104d8` e `1394\Contex__&SCANNER_BOOT____&CmdSetId104d8`.
- [fato, mesma página] Lado USB do mesmo INF: Chroma Tx 40 (PID 0012), Crystal Tx 40 (0018), Magnum Tx 50 (001C), Cougar/Chameleon 25/36 (0001–0008), hp cc800ps (0011), hp 820 mfp (0061), "Hp Scanner (USB)" (0053), Boot Mode USB (0000). **Não há "hp 815mfp (USB)"** nem "Cougar/Chameleon Tx 36 (USB)".
- [fato, Treexy, já em `02-widesystem.md`] A versão 4.4.0.49877 (jan/2013) do `ctxwia.inf` traz "HP Scanner (1394)" = `SBP2\HP______&SCANNER_________&CMDSETID104D8`. É um texto que o nosso scanner não anuncia, por isso a escolha manual.

### 1.4 O que muda entre versões

| Versão | O que importa para o 815mfp | Rótulo |
|---|---|---|
| INF "2002" (pacote antigo, provavelmente 3.x) | Linha exata "hp 815 mfp (1394)" | fato (driveridentifier); dedução sobre qual pacote |
| 3.6.3 (jan/2009) | Pacote oficial da família Tx; 2000/XP/2003/Vista 32 bits | fato (`02-widesystem.md`) |
| 3.9.1 (abr/2011) | Relato de funcionamento com "HP Scanner (1394)" escolhido à mão (Windows 7 64) | relato (pgodfrey, Copytechnet 99971) |
| 4.0.x em diante | Mudança 23294: o programa recusa scanners sem suporte | fato (notas 4.0.1/5.3.4) |
| 4.3.1 / INF 4.4.0.49877 (jan/2013) | "HP Scanner (1394)" com ID genérico `HP______&SCANNER` | fato (Treexy/DriverMax) |
| 5.0.1 (jan/2015, "Final XP Edition") | É o que está no iMac; não sei se o INF ainda tem a linha HP | não verificado |

- [dedução] Em nenhuma versão o arquivo de kernel muda: é sempre o `scsiscan.sys` do próprio Windows. O que muda é o INF (quais IDs casam), o minidriver WIA e a aceitação do modelo pelo programa. **Trocar de versão do WIDEsystem não mexe no login SBP-2.** Isso bate com o relato do Chameleon ("endlessly reinstalling WIDEsystem probably isn't going to magically fix this").
- [fato] O instalador da Contex no S3 está bloqueado para este ambiente (o proxy recusa `s3.eu-central-1.amazonaws.com`). Não havia instalador nem INF do WIDEsystem em `/home/claude/` nem em `/mnt/user-data/uploads/`. O que existe localmente é o Scanner Maintenance 2.1 build 3185 e o pacote de firmware `fw60060-1094`. [fato, análise local] O Scanner Maintenance **não traz INF nem `.sys`**: só DLLs de aplicativo (`ctx_x.dll`, `ctx_ldr.dll`, `hpldrlgl.dll`, `CtxCoMgr.dll` etc.). Ele depende do driver instalado pelo WIDEsystem.

### 1.5 Qual software a HP mandava no PC de painel

- [fato, relatório 21] Versões do software de sistema HP: 2.1 → 2.4.3 → 3.0.1 → 4.0 → 6.0, mais o CD único "Windows XP based" (Q1279-61001). Nenhum arquivo foi arquivado na web.
- [fato, relatório 35 + INF acima] O INF Contex com "hp 815 mfp (1394)" é o que casa com a ROM do scanner. [dedução] É provável que o software HP do painel trouxesse esse INF (ou um equivalente), com o mesmo `scsiscan.sys`. Não achei o nome do pacote HP nem a versão exata do INF dele.
- [dedução] O PC de painel Win2000 SP4 + VIA VT6306 + software original **também** dá erro (`estado-atual.md` §2). Isso pesa contra "driver errado" e a favor de falha no login ou na resposta do scanner.

## 2. Outros scanners Contex FireWire com Código 10 ou falha de login

| Caso | Hardware | Sintoma | O que resolveu | Rótulo |
|---|---|---|---|---|
| u/BobVA69, Reddit, set–nov/2026 | **Contex Chameleon Tx 36** (placa IMDA, SCSI + FireWire, segundo `noite-2026-12-06/06`), XP 32, PCI LSI/Agere; antes, placas PCIe TI TSB43AB23 com ponte ASM1083 nem davam POST no Dell | Enumera, depois **Código 10**; `sbp2port` evento 262148, status **0xC0000185**; INQUIRY e MODE SENSE(6) montados; **uma das duas portas FireWire do scanner não detecta nada** | **Nada no FireWire.** Funcionou pela **placa SCSI**: o WIDEsystem viu o scanner, que pediu calibração. Lâmpada com 14.570 h | relato ([link](https://www.reddit.com/r/SleepingOptiplex/comments/1wki8wc/dell_optiplex_7010_tower_project_reverse/)) |
| pgodfrey, Copytechnet 99935/99971 | HP 815mfp | SBP2port com tela azul no XP/Vista/7; driver do Crystal Tx 40 indicado pela Contex não serviu | WIDEsystem 3.9.1 + escolha manual "HP Scanner (1394)" no Windows 7 64 | relato (já em `02-widesystem.md`) |
| Kiran, Copytechnet 1588840 | HP 815mfp/4200 | parou de comunicar | sucateou; a placa de E/S tinha falhado | relato (já em `foruns/copytechnet-casos-4200`) |
| Elektroda 2623297 (2013) | Océ TCS400 (Contex) | aparece e some no FireWire | sem solução; suspeita da placa de interface | relato (já em `foruns/README.md`, F09) |

- [dedução] Dois aparelhos diferentes (Chameleon Tx 36 com IMDA e o nosso 815mfp com IMDB), mesmo chip de interface TSB43AA82 nas duas placas (`noite-2026-12-06/06`, coluna "chips que o firmware procura"), mesmo status C0000185 no XP. No Chameleon, o caminho SCSI do **mesmo scanner** funcionou. Isso aponta para a **parte FireWire da placa de interface** (porta, PHY, conector) e não para placa principal, câmeras ou WIDEsystem. O detalhe "uma porta não detecta nada" lembra os relatos de conector frágil do Kiran.
- [dedução] Diferença que pesa: o nosso caso falhou com **duas** IMDBs (rev. 3h e 4h). Dano igual em duas placas seria coincidência (hipótese F5). Também não sabemos se a IMDA do Chameleon tinha defeito, nem a qualidade da fonte dele.
- Não achei relato público de Código 10 com Vidar, HP 4500 ou Océ CS40xx em FireWire. As buscas em fóruns de outros idiomas já foram feitas (`equivalentes-erros/01–09`), sem resultado.

## 3. Firmware do scanner

- [fato, análise local, cabeçalho de `6G_1094.fir`] `Scanner generation=6`, `Min. hardware revision=@00`, `Min. boot code revision=0030`, **`Revision=1094`**. Data dos arquivos no pacote: 23/set/2005.
- [fato, logs do console] O scanner roda **Boot 0041, Firmware 0077, Executable 1335 (05/nov/2007)**, nas duas SUCF (RAFA e VAGNER) (`hardware/inventario-placas.md`).
- [dedução] O Executable 1335 é **mais novo** que o 1094 público da Contex. Ele deve ter vindo de um pacote de sistema da HP (v4.0 ou v6.0, gravado a partir do PC de painel), nunca publicado na web (relatório 21). Corrige a frase "a unidade roda o último firmware público" (`equivalentes-erros/10` §2.1 e `01-copytechnet`): ela roda um firmware **mais novo** que o público.
- [dedução] **Não gravar o 6G_1094** esperando melhora no FireWire. Seria um rebaixamento de dois anos, e a análise estática do 1094 pode não valer igual para o 1335 (`docs/pt-BR/hp815mfp-firewire-alimentacao-2026-12-07.md`, já avisa disso). O próprio `CtxPrgm.exe` precisa do FireWire funcionando.
- [fato] Não achei "Executable R61 B1172", nem outro número de firmware HP do 815mfp/4200, em HP, Contex, archive.org ou fóruns. As notas do WIDEsystem não citam FireWire em nenhuma versão (`equivalentes-erros/10` §2.2).
- [relato, Copytechnet, já em `01-copytechnet`] Houve atualização de firmware HP que "curava" desligamentos do 815mfp. Versão não informada.
- [fato, manual de serviço HP cc800ps/815mfp/4200, [cópia LPS](https://cdn.shopify.com/s/files/1/1083/1086/files/cc800ps_cc815mfp_4200_Service_Manuals.pdf)] Para erros 50-100 a 50-214 ("firmware related"), a HP manda primeiro "Upgrade the Firmware". Para **60-xxx (29 a 34, 82, 83)**, "The touch screen does not detect the Scanner": rodar SCANtest 6 teste 7 e **trocar a placa de interface**. Os LEDs Diagnostic piscando + Ready piscando 4 vezes = "Error on Interface Board".
- [fato, mesmo manual] Chave de ID do painel: 815mfp = 00011011, scanner 4200 = 00100101, cc800ps = 00011000. [dedução] 00011011 = 1Bh, o "KBD 1Bh" do nosso log: a chave está certa.

## 4. Placa de interface alternativa (USB/SCSI)

### 4.1 Números de peça HP (corrigidos)

| Peça HP | O que é | Serve no 815mfp? | Preço/onde | Rótulo |
|---|---|---|---|---|
| **Q1278-60015** | Placa de interface do **815mfp e do Scanner 4200**: "the board with the Firewire I/O ports" (= IMDB) | Sim, é a original | LPS: US$ 159,55, recondicionada, 12 meses, **esgotada** ([link](https://www.lpscomputer.com/products/q1278-60015-designjet-815mfp-scanner-interface-board)). Wide Image Solutions: US$ 158,50 recondicionada; anúncio no Equipt cita a mesma loja (nova, valor não conferido) | fato (manual HP p. de peças; LPS; busca) |
| **Q1277-60004** | "Interface Board SV", **só FireWire, sem USB**, para 820mfp, Scanner 4500 (Q1277A), 4500mfp, HD Scanner, T1100/T1120/T1200 MFP, T2300 | **Não** (outra geração: placa SUEA, IMEB, segundo `noite-2026-12-06/57`) | LPS US$ 209,60, esgotada ([link](https://www.lpscomputer.com/products/q1277-60004-hp-designjet-820mfp-t1120mfp-4500mfp-interface-card-refurb)); Wide Image Solutions US$ 218,60 | fato (LPS, WIS); dedução sobre incompatibilidade |
| **Q1261-60015** | Placa de interface do **cc800ps** | Talvez, ver 4.2 | não achei à venda | fato (manual HP); dedução: IMBB (USB 1.1), pela tabela de modelos |

- [fato] O Kiran (Copytechnet 1588840) disse que a Q1278-60015 seria USB e a Q1277-60004 FireWire. **Está errado nas duas**: a Q1278-60015 é a FireWire do 815mfp, a Q1277-60004 é da família 4500/T1100.
- [fato, mesmo manual] Na mesma tabela: placa principal 815mfp/4200 = Q1278-60002 (cc800ps = Q1261-60002); smart card 815mfp/4200 = Q1261-60045 (cc800ps = Q1261-60032); leitor de cartão = Q1261-60046.

### 4.2 Placas Contex que o firmware aceita

- [fato, relatórios 06, 57 e 58] O firmware reconhece IMBA (SCSI + USB 1.1), IMBB (USB 1.1), IMDA (SCSI + FireWire), IMDB (FireWire), IMEA/IMFA (FireWire + USB 2.0). A checagem de modelo (passada 1) **não confere a placa IM**. O `sci` carrega o driver pelo ID da placa.
- [dedução] Então, no papel, uma **IMDA** (Tx 36/40) dá ao 815mfp uma porta **SCSI**, o caminho que salvou o Chameleon. Uma IMBB (cc800ps, Q1261-60015, ou Chameleon 25/36) daria USB 1.1, e uma IMEA/IMFA, USB 2.0. Riscos: (a) o INF não tem "hp 815mfp (USB)", e o PID USB que o firmware usaria para o 815mfp não é conhecido; (b) com SCSI, o ID seria `SCSI\ScannerCONTEX__HP_815MFP…`, que também não está no INF (há "hp cc800ps (SCSI)", o que sugere que a escolha manual funcionaria); (c) ninguém relata essa troca num HP; (d) placa SCSI no PC exige PCI (o iMac não tem).
- [fato, relatório 08] No Brasil não achei Q1278-60015, Q1261-60015, IMDA, IMBB, IMEA nem IMFA à venda (Printertec, Mercado Livre, busca geral). A busca desta noite também não achou nada.
- [dedução] Preço de referência fora: ~US$ 160 a 220 por placa recondicionada nos EUA, quando há estoque, mais frete e importação. A placa de outro modelo Contex (IMDA) aparece mais em sucata de Tx 36/40 (contexparts, wholesalescanners; `noite-2026-12-06/41-imda-doadoras.md`).

## 5. O que pedir ao Rafael (para comparar com o caso do Chameleon e entre PCs)

No **XP do iMac** (e, se der, no Win2000 do PPC-153T). Nada disso grava no scanner. Não publicar números de série nem o GUID completo.

1. **Gerenciador de Dispositivos, nó com o ponto amarelo** ("Contex hp815mfp IEEE 1394 SBP2 Device" ou o nome que aparecer): Propriedades → Detalhes → **IDs de hardware**, **IDs compatíveis**, **Serviço** e **Nome do INF/seção**. Comparar com a lista da seção 1.3. No XP, a aba Detalhes mostra esses campos; se não mostrar, usar o `devcon` do item 4.
2. **Detalhes do driver** desse nó: lista de arquivos com versão (esperado: `scsiscan.sys` e, embaixo, `sbp2port.sys`; anotar se aparece algum `.sys` da Contex).
3. **Versões dos arquivos** em `C:\WINDOWS\system32\drivers\`: `sbp2port.sys`, `1394bus.sys`, `ohci1394.sys`, `scsiscan.sys` (botão direito → Propriedades → Versão). Referências: KB 894480 pede `sbp2port.sys` ≥ 5.1.2600.2650 no XP; no Win2000 SP4, `sbp2port.sys` 5.0.2195.6710 (lista de arquivos do SP4 em hotfix.jp) e `ohci1394.sys` ≥ 5.0.2195.5032 (KB 319274).
4. **`devcon`** (Microsoft, do DDK/WDK): `devcon hwids "SBP2\*"`, `devcon stack "SBP2\*"`, `devcon driverfiles "SBP2\*"` e o mesmo para `"1394\*"`. Mostra pilha e filtros (UpperFilters/LowerFilters) sem mexer em nada.
5. **`C:\WINDOWS\setupapi.log`**: copiar o trecho a partir da última instalação do scanner (procurar "SBP2\" e "ctxwia"). Mostra qual INF venceu, qual seção e se houve aviso de driver não recomendado. No Win2000 o arquivo tem o mesmo nome.
6. **Visualizador de Eventos → Sistema**: o evento do `sbp2port` (ID e **dados em hexadecimal**, palavra por palavra). O caso do Chameleon registrou o evento 262148 (0x40004) com C0000185. Comparar o ID e as palavras de dados com o nosso.
7. **INF instalado**: procurar em `C:\WINDOWS\inf\oem*.inf` o que contém "Contex" e anotar a linha `DriverVer`, se há "hp 815 mfp (1394)", "HP Scanner (1394)" e qual `Needs=STI.…Section` ele usa. Copiar só essas linhas (não publicar o arquivo).
8. **Controlador 1394**: nome e ID PCI (`PCI\VEN_11C1&DEV_5811` no iMac; VIA no PPC-153T). Se o PPC-153T tiver outra placa, anotar.
9. **Ao mesmo tempo, o console J12 gravando** (sci=3, já ligado): marcar a hora de cada "Habilitar" do nó no Gerenciador. Se o Windows não gerar nenhuma linha no console, a escrita do login não chega. É o mesmo teste do Linux, visto pelo lado do Windows.
10. **Portas do scanner**: testar uma vez em cada porta FireWire da IMDB (com tudo desligado ao trocar), anotando se o nome aparece nas duas. O Chameleon tinha uma porta morta.

## 6. O que isso muda para a CAMP

1. [dedução] O caso do Chameleon Tx 36 reforça F5/F2 (lado FireWire da placa de interface e conector) e enfraquece F7 (lado do Windows/WIDEsystem). Mesmo assim, as duas IMDBs falhando igual ainda pedem a medição elétrica e o Linux.
2. [dedução] **Parar de trocar a versão do WIDEsystem.** O kernel é sempre `scsiscan.sys` + `sbp2port.sys`.
3. [dedução] Caminho alternativo com precedente: uma **IMDA** (SCSI + FireWire) e um PC com SCSI. É o que fez o Chameleon funcionar. Depende de achar a placa e de um PC com PCI.
4. [fato] Não gravar firmware 1094: o scanner já tem um mais novo (1335).
5. [dedução] Corrigir no repositório a ideia de que a Q1278-60015 seria USB e de que a Q1277-60004 serviria no 815mfp.

## Fontes

- Reddit r/SleepingOptiplex, u/BobVA69, "Dell Optiplex 7010 Tower Project…", comentários de out–nov/2026: https://www.reddit.com/r/SleepingOptiplex/comments/1wki8wc/dell_optiplex_7010_tower_project_reverse/
- Microsoft: WIA Architecture Overview (GitHub MicrosoftDocs); INF files for still image devices; SCSI Driver; Access Kernel-Mode Drivers for Still Image Devices; KB 2516445 (bloqueio do SBP-2): https://support.microsoft.com/en-us/servicing/os/windows/2018/11/blocking-the-sbp-2-driver-and-thunderbolt-controllers-to-reduce-1394-dma-and-thunderbolt-dma-threats
- driveridentifier, INF Contex com IDs SBP2/SCSI/USB (HP T1100 MFP): link na seção 1.3
- Treexy, "HP Scanner (1394)", `ctxwia.inf` 4.4.0.49877: https://treexy.com/products/driver-fusion/database/imaging-and-cameras/contex/hp-scanner/
- MerlijnWajer/contex-scanning: https://github.com/MerlijnWajer/contex-scanning
- Manual de serviço HP cc800ps/815mfp/4200 (cópia LPS): https://cdn.shopify.com/s/files/1/1083/1086/files/cc800ps_cc815mfp_4200_Service_Manuals.pdf
- LPS Computer, Q1278-60015 e Q1277-60004 (links na seção 4.1); Wide Image Solutions, Q1277-60004: https://wideimagesolutions.com/products/q1277-60004-interface-board-sv-fit-for-hp-designjet-4500mfp-t1100-t1120-t1200hd
- hotfix.jp, lista de arquivos do Win2000 SP4 (`sbp2port.sys` 5.0.2195.6710): https://www.hotfix.jp/archives/alert/2003/win2ksp4/sp4-i386.html
- Análise local (não publicada): `fw60060-1094` (`6G_1094.fir`, `CtxPrgm.exe`) e `ScannerMaintenance21-3185`
- Relatórios do repositório citados no texto

## Limites

- Não abri nenhum `ctxwia.inf` real: o S3 da Contex está bloqueado aqui, e não havia instalador local. A pilha `scsiscan.sys` vem do relato do Chameleon e da documentação da Microsoft, não do INF.
- O relato do Chameleon é de um usuário, sem logs publicados. Não sei se o rastreio dele prova que o login passou.
- Preços e estoque conferidos em 7/dez/2026; mudam.
