# WIDEsystem 3.9.1 (build 38072) — análise estática do instalador (15/dez/2026)

Origem: arquivo `WIDEsystem391-38072.exe` da pasta que o Kiran Otter compartilhou (14→15/dez). Nada foi executado: o instalador foi aberto só para leitura (7-Zip + unshield) na nuvem. Nenhum arquivo do fornecedor foi publicado; aqui só há notas.

## Identificação (FATO)
- InstallShield (motor 10.1), "Contex A/S", WIDEsystem 3.9.1, LegalCopyright 2004; arquivos de setup datados de 28/03/2011.
- SHA-256 do .exe: `759dd0d26a84056c53b4e4ea8190dc2ee85d0a3699a1b2f07f615f3249913750` (24.038.488 bytes).
- Mesma versão/build da que o `kit-xp-imac.md` aponta no site da Contex (WIDEsystem391-38072). DEDUÇÃO: é o instalador oficial, não uma versão modificada (confirmar comparando o hash com o do site, se baixado de lá).

## Conteúdo relevante (FATO)
| Grupo | Arquivos |
|---|---|
| INF do XP e posteriores | `ctxWIA.inf` — DriverVer 01/14/2009, Build 26726 |
| INF do Windows 2000 | `ctx.inf` — DriverVer 2/19/2002, build 925 |
| Driver WIA (XP) | CtxWia.dll, CtxWia64.dll |
| Driver 2000 | CtxScsi.dll, CtxUsb.dll |
| Drivers de porta | scsiscan.sys, scsimap.sys, usbscan.sys (mesmos para 2000 e XP) |
| Programas | WS.exe (WIDEsystem), wsrss/wssc/wsss (servidor/cliente de rede), ctxcm.exe, SCANdump.exe |
| Windows | ctx_scan_2000.dll, ScanWing.dll, **ctx_scan_2000.ini** |

## O que os INF dizem do 815mfp (FATO)
- **Os dois INF têm a entrada exata do nosso scanner:**
  `SBP2\Contex__&HP_815MFP_______&CmdSetId104d8` → nome "hp 815 mfp (1394)".
  Também: `HP_SCANNER_4200_` ("hp scanner 4200"), `HP_820MFP`, `HP_4500_SCANNER_`, `HP_DJ_T1100_MFP_`, `HP_CC800PS+`, e a genérica `SBP2\HP______&Scanner_________&CmdSetId104d8` ("Hp Scanner (1394)").
- **INF do XP (`ctxWIA.inf`):** o 815mfp usa a seção `Ctx.SBP2.No.Wia` →
  - `Include = sti.inf`, `Needs = STI.SBP2Section` e, nos serviços, `STI.SBP2Section.Services`;
  - `NTMPDriver = scsiscan.sys`; `Capabilities = 0` (sem WIA, só STI);
  - a entrada genérica "Hp Scanner (1394)" usa outra seção (`Ctx.SBP2`), com `STI.SCSISection` e WIA (`Capabilities = 0x30`).
- **INF do Windows 2000 (`ctx.inf`):** o 815mfp usa `Ctx.SBP2` → `Needs = STI.SCSISection` (não SBP2Section).
- **Não há entrada do 815mfp na lista de 64 bits** (Models.NTamd64), só a genérica e os modelos mais novos. DEDUÇÃO: no Windows 64 bits o 815mfp só instala pelo driver genérico.

## Outras informações (FATO, readme.htm)
- A 3.9.1 declara suporte a XP Pro 32/64, 2003, Vista 32/64 e 7 32/64. **Windows 2000 não aparece.**
- As notas de versão de 3.6.3 a 3.9.1 tratam de scanners CIS, rede e Vista64/XP64. Nenhuma fala de FireWire, SBP-2 ou HP.
- `ctx_scan_2000.ini` permite **log do driver**: `[LOG] TRACELEVEL=1/2…`, `SRB_BEFORE=ON`, `SRB_AFTER=ON` → grava os comandos SCSI em `CTX_SCAN.LOG`. Só para diagnóstico (deixa a digitalização lenta).

## O que isso muda (DEDUÇÕES)
1. **Corrige a dedução de 14/dez (registro, linha ~445):** existe sim entrada exata para o nosso ID (`HP_815MFP`). A hipótese "o Windows caiu no genérico porque o ID não casa" fica fraca; o que falta é **ver qual entrada o Windows escolheu** (Gerenciador → Detalhes → "Chave do driver"/"Descrição do driver").
2. **No XP, preferir a entrada "hp 815 mfp (1394)"** em vez da genérica "Hp Scanner (1394)" sugerida no `kit-xp-imac.md`. Mas a do 815mfp depende de uma seção `STI.SBP2Section` no `sti.inf` do próprio Windows. **NÃO VERIFICADO** se o `sti.inf` do XP SP3 tem essa seção. Se não tiver, o INF instala sem os serviços certos — candidato a explicar o Código 10. Teste grátis: no XP, abrir `C:\WINDOWS\inf\sti.inf` no Bloco de Notas e procurar `SBP2Section`.
3. Código 10 com zero logins no console (registro 14/dez) acontece **antes** do driver da Contex falar com o scanner (o login SBP-2 é do `sbp2port.sys` do Windows). O log do `ctx_scan_2000.ini` só ajuda depois que o dispositivo iniciar.

## Testes propostos (conferido: nenhum consta no registro)
1. No XP do iMac: procurar `SBP2Section` em `C:\WINDOWS\inf\sti.inf`. Anotar se existe e o que ela instala (serviço e driver).
2. Gerenciador de Dispositivos → scanner → Detalhes: anotar **"IDs de hardware" completos**, **"Descrição do driver"** e **"Chave do driver"**, para saber qual entrada do INF foi usada.
3. Se foi a genérica: Atualizar driver → "Não pesquisar" → Com disco → pasta do INF da 3.9.1 → escolher **"hp 815 mfp (1394)"**. Repetir com "Hp Scanner (1394)" se a primeira der Código 10, e anotar a diferença.
