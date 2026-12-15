# Engenharia reversa estática dos drivers Contex (WIDEsystem 3.9.1 build 38072) — 15/dez/2026

Método: só leitura dos arquivos extraídos com pefile/capstone, strings e leitura do INF. **Nada foi executado.** Os arquivos da Contex não são publicados aqui.

## Versões (FATO, VERSIONINFO dos PEs)
| Arquivo | Descrição | Versão / data de compilação |
|---|---|---|
| CtxWia.dll (XP) | OriginalFilename CtxWiaMiniDrv.dll, minidriver WIA | 1.0.0.1, compilado em mar/2011 |
| CtxWia64.dll | mesmo, x64 | — |
| CtxScsi.dll (2000) | "Still Image Devices DLL" (USD STI) | Build 38072, mar/2011 |
| ctx_scan_2000.dll | biblioteca do WIDEsystem | Build 38072, mar/2011 |
| scsiscan.sys que vem no pacote | "SCSI Scanner Driver", **Windows 2000 DDK** | 5.00.2195.1 |
| scsimap.sys que vem no pacote | NT SCSI Port Mapper | 4.10.1998 |
| ctxWIA.inf | — | DriverVer 01/14/2009, Build 26726 |

## INF (FATO)
- O caminho FireWire (`Ctx.SBP2.*`) **não copia nenhum arquivo** (`CopyFiles =` vazio) e usa os serviços do `sti.inf` do Windows. O scsiscan.sys antigo do pacote só entra pelo caminho SCSI paralelo (`Ctx.Scsi.CopySys32Files`). **No FireWire o driver de kernel é 100% Microsoft.**
- AddReg do SBP2: `NTMPDriver = scsiscan.sys`, `HardwareConfig = 2`, USD/WIA = CtxWia.dll (CLSID {98B3790C-…}).
- O 815mfp usa `Ctx.SBP2.No.Wia` (Capabilities 0, `STI.SBP2Section`); a maioria dos Contex usa `Ctx.SBP2` (WIA, `STI.SCSISection`). As duas seções do sti.inf são iguais (ver 11-…).
- **x64:** não há entrada `HP_815MFP`, mas há `CHROMA_Tx_40` e `SBP2\HP______&Scanner_________&CmdSetId104d8` ("HP Scanner (1394)"). O 815mfp é internamente um Chroma Tx40 (Copytechnet 70307).
- **Novidade:** o INF tem IDs de **modo boot** do scanner: `SBP2\Contex__&SCANNER_BOOT____&CmdSetId104d8`, `SBP2\&&CmdSetId104d8` e `1394\Contex__&SCANNER_BOOT…`, `1394\&&CmdSetId104d8`. DEDUÇÃO: quando o scanner fica no boot loader (sem firmware principal), ele se anuncia com outro nome ou com o fabricante/modelo vazio. O nosso aparece como `HP_815MFP`, então está no firmware normal.

## Como a DLL fala com o scanner (FATO, disassembly)
- CtxWia.dll: "creating 1394 scanner" cria a classe `ScsiWIAScanner`, a mesma do SCSI. Abre o dispositivo pelo nome que o STI passa (chave `DeviceData`) com `CreateFileA` e usa só `DeviceIoControl` com os IOCTLs públicos do scsiscan:
  - `0x190012` IOCTL_SCSISCAN_CMD (CDB SCSI);
  - `0x19001C` IOCTL_SCSISCAN_SET_TIMEOUT;
  - `0x190022` IOCTL_SCSISCAN_GET_INFO.
- CtxScsi.dll (2000): os mesmos 3 IOCTLs; log em `CTX_SCSI.log`, variáveis `CTX_SCSI_TRACELEVEL`/`CTX_SCSI_SYNCRO`.
- ctx_scan_2000.dll: com `STI=ON` usa o STI (`StiCreateInstanceW`); com `STI=OFF` usa **ASPI32** (classe `Aspi32Scanner`). Também tem caminho por rede (WS2_32, `scanGetHostIp`). Mensagens úteis: "CTX_SCAN could not find a SCSI interface board", "Firmware download is in progress", "Camera A…H not found".

## Conclusões
- **FATO:** nenhum arquivo da Contex roda no kernel no caminho FireWire, e a DLL só abre o aparelho depois que ele inicia. Um Code 10 com zero login **não pode vir do software da Contex** (confirma a conclusão de 11-…).
- **DEDUÇÃO:** o modo ASPI (`STI=OFF`) não contorna o problema, porque o ASPI também enxerga o scanner só pelo adaptador SCSI virtual do sbp2port, que depende do login.
- **Teste sugerido no Win7/10 64 bits:** amarrar o aparelho à entrada "HP Scanner (1394)" ou "Chroma Tx 40 (1394)" do mesmo pacote 3.9.1. É o caminho do relato do pgodfrey de 2015 (Copytechnet 99971), que funcionou.
