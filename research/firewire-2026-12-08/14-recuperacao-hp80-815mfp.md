# CDs de recuperação HP80_CD1/CD2 (PC do painel do 815mfp, Windows 2000) — análise estática, 15/dez/2026

Origem: Google Drive pessoal do Rafael ("CDS Originais"), recebidos do pgodfrey (Copytechnet 90383, nov/2024). Baixados para o Mac mini (Downloads/Kiran Otter - software 815mfp/HP80 recuperacao 815mfp). **Não publicar.** Nada executado.
- HP80_CD1.iso 735238144 B, SHA-256 914bcb428e55acbf110ac373b2145acda706a16997ed3b0b49519a6faf11e0ac
- HP80_CD2.iso 693858304 B, SHA-256 9eed49ac3feab176c956ad479605513fa0e5d652a1a23928897b192c96f97fcd

## Estrutura (FATO)
- Cada ISO (dez/2007) tem um disquete de boot e uma imagem **Norton Ghost** dividida (CDR00001.GHO + CDR00002.GHO). O Ghost guarda o disco em blocos zlib: inflados ~1,9 GB (Windows 2000, pasta C:\WINNT). Sem ferramenta de Ghost aqui, a leitura foi por busca no conteúdo inflado (sem árvore de arquivos).

## O que o setupapi.log de fábrica mostra (FATO)
- O scanner se apresentava como `SBP2\Contex__&HP_815MFP_______&CmdSetId104d8` (o mesmo ID do nosso) e o nó pai `1394\CONTEX__&HP_815MFP_______`.
- Driver escolhido: `C:\WINNT\inf\ctxhp.inf`, "hp 815 mfp", Provider Contex A/S, seção **Ctx.SBP2** (STI, CtxScsi.dll + scsiscan.sys). "Device install finished successfully" várias vezes (vários scanners da linha de montagem; números de série não copiados aqui).
- ohci1394 do Windows 2000 = 5.00.2195.6655 (SP4). O scsiscan.sys é o nativo do Windows 2000.

## Conclusão (junto com a 24.1, doc 13)
- Nas duas imagens de fábrica (Win2000 do 815mfp e XPe SP3 da geração 4500), o scanner FireWire rodava com **ctxhp.inf → Ctx.SBP2 (STI, CtxScsi.dll) + scsiscan.sys da versão Windows 2000 (5.00.2195.x)**. No XPe a HP substituiu de propósito o scsiscan.sys do XP por esse.
- No nosso XP: ctxwia.inf 4.4.4 (WIA, CtxWia.dll) + scsiscan.sys do XP. É a diferença concreta a testar (ver doc 13, "Teste proposto").
- Caminho alternativo, mais fiel ainda: restaurar o próprio PC de painel (ou um PC qualquer) com estes CDs, com o Windows 2000 de fábrica.

## Pesquisa na internet sobre esses drivers (15/dez, 09h55)
- ctxhp.inf: nenhuma cópia pública achada (só existe nas imagens de fábrica).
- CtxScsi.dll e o ctx.inf antigo (2002) com `Ctx.SBP2` e "hp 815 mfp" aparecem nos pacotes WSTOOLS19/23 da Vidar/Contex no DriverGuide (CtxScsi.dll de 2004).
- scanner-drivers.com: CDs de scanner que sobrescrevem o scsiscan.sys do Win2000/XP com a versão antiga do Win98 (rev 4.x) causam tela azul; a rev 5.x (Win2000) funciona. A 2195.1 que a HP usa é rev 5.x.
- Resumo de KB da Microsoft (bsod.powercram.com): no XP, um programa de scanner que manda IOCTL_SCSISCAN_CMD pode dar STOP 0xBE (escrita em memória só-leitura). DEDUÇÃO: pode ser o motivo de a HP ter trocado o scsiscan do XP pelo do Win2000.
- Relatos de Code 10 com scsiscan.sys em scanner FireWire (Microtek ArtixScan 120tf no XP SP2; Vuescan no Win7), resolvidos reinstalando o software do scanner. Nenhum cita a troca do scsiscan.
- OSR: scanner SBP-2 que o XP instalou como impressora genérica (scsiprnt.sys); o autor usou o scsiscan do DDK do Win2000.
