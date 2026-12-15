# Imagem de recuperação HP 24.1 (HD-SCANNER / T1xx0 / 45x0 / 820 MFP) — análise estática, 15/dez/2026

Fonte: support.hp.com, página do T1200 HD MFP, Windows XP → Software → "Software 24.1 system recovery … (revision A and B ONLY)". Baixada e aberta só para leitura (nada executado). **Não publicar os arquivos.** Hashes em agentes-15dez/00-resumo.md.

## Estrutura (FATO)
- REL24.1.part1/2.rar → REL24.1.iso (1,5 GB, jun/2014). É um WinPE (Windows 7 6.1.7600) que formata o disco (partição de sistema de 5373 MB + dados) e descompacta `DEPLOYMENT/XPESYSTEM.7Z` (3,4 GB, **Windows XP Embedded SP3**) e `XPEDATA.CAB` (pasta Images/System).
- Software HP/Contex de fábrica (ctx.reg): JETimage 6.2.7 (build 37194), Scanner Maintenance 2.0.6, SCANtest6 7.2.8, WIDEsystem; DLLs Contex **Build 56424 (fev/2014)**: ctx_scan_2000.dll, ctx_sti.dll, CtxScsi.dll. (O ctx.reg tem um número de série de licença: não copiar.)

## Pilha FireWire de fábrica (FATO)
| Item | Imagem HP de fábrica (XPe SP3) | Nosso XP do iMac (registro 9/dez) |
|---|---|---|
| ohci1394 / 1394bus / sbp2port | 5.1.2600.5512 (SP3, padrão) | SP3 (a confirmar) |
| **scsiscan.sys** | **5.00.2195.1 (Windows 2000 DDK, 11019 B, out/2004)**, o mesmo arquivo da pasta Port_Drivers do WIDEsystem 3.9.1 (hash igual). O original do XP SP3 (5.1.2600.5512) ficou só em ServicePackFiles. | 5.1.2600.x do XP (provável) |
| INF | **ctxhp.inf** (HP/Contex): `SBP2\Contex__&HP_815MFP_______&CmdSetId104d8` → `[Ctx.SBP2.NT]`, `STI.SCSISection`, **Capabilities 0** (sem WIA) | ctxwia.inf 4.4.4.49877 (Contex) |
| USD | **CtxScsi.dll** "STI USD for 1394 devices", CLSID {D2BB154E-…} | CtxWia.dll (WIA) |
| ctx_scan_2000.ini | [STILL_IMAGE] **vazio** (padrão); LARGE_BUFFERS=OFF | — |
- setupapi.log da imagem: os scanners 4500/4520/820mfp/T1100/T1120 e o genérico `SBP2\HP______&Scanner_________` foram instalados por `[Ctx.SBP2]` do ctxhp.inf.
- Registro SYSTEM: sbp2port Start=0; ScsiScan Start=3; nenhum ajuste especial do sbp2port/1394.

## Deduções
- A HP **trocou o scsiscan.sys do XP pelo do Windows 2000** e usou o caminho STI (CtxScsi.dll), não o WIA. É a única diferença de kernel entre a fábrica e o nosso XP.
- O Code 10 nosso vem com erro do sbp2port (C0000185) e sem login; não está provado que o scsiscan tenha relação. Mas é uma diferença concreta e reversível de testar.

## Teste proposto (com backup do XP antes; não feito)
1. Backup do `C:\WINDOWS\system32\drivers\scsiscan.sys` e do `dllcache\scsiscan.sys` do XP.
2. Desinstalar o scanner no Gerenciador ("Remover"), instalar o pacote da HP: ctxhp.inf + CtxScsi.dll + scsiscan.sys 2195.1 (a Proteção de Arquivos do Windows pode restaurar o do XP: trocar também no dllcache).
3. Ligar o PC primeiro, depois o scanner; ver se aparece o login no console (sci=3) e se o Código 10 some.

## Hardware para o qual a imagem XPe 24.1 foi feita (FATO, registro SYSTEM → Enum\PCI)
- Dois tipos de PC de painel: **Intel 845G + ICH4 (82801DB, IDE)** e **Intel 945GME + ICH7-M (SATA/IDE)**; rede Intel PRO/100 VE e Marvell; CardBus Ricoh.
- FireWire: **VIA VT6306 (VEN_1106 DEV_3044)** e Ricoh R5C552. → A HP usou de fábrica o mesmo chip VIA que está no PPC-153T. "Evitar VIA" fica mais fraco como causa.
- Firmware de scanner na imagem: pastas Firmware/TCC e Firmware/SCC (geração HD/4500), não o 6G do 815mfp.

## Dá para usar a 24.1 no PC de painel do 815mfp (Advantech PPC-153T)? (análise, 15/dez)
- WinPE 3.0 (o instalador da 24.1) precisa de **512 MB de RAM** (Microsoft); o PPC-153T tem ~256 MB → o CD de instalação não deve dar partida.
- A ISO tem 1,5 GB → precisa de DVD/USB; o PPC-153T tem leitor de CD.
- O XPe foi gerado para chipset 845G/945GME; o PPC-153T (Pentium III 850, soquete 370) é de outra geração → risco de tela azul 0x7B na partida (driver de disco).
- O software (JETimage 6.2.7, firmware TCC/SCC) é da linha 4500/HD; o suporte ao 815mfp no programa não está confirmado (o ctxhp.inf tem a linha do 815mfp).
- Caminho possível, não testado: com o disco do painel no Mac (adaptador USB-IDE) e o backup duplo feito, gravar direto a partição do XPe (copiar o conteúdo do XPESYSTEM.7Z numa partição NTFS ativa de ≥ 5,4 GB e escrever o setor de boot do NT), sem passar pelo WinPE. Se der 0x7B, voltar o backup.
