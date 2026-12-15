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
2. ~~(superado, ver estudo abaixo)~~ **No XP, preferir a entrada "hp 815 mfp (1394)"** em vez da genérica "Hp Scanner (1394)" sugerida no `kit-xp-imac.md`. Mas a do 815mfp depende de uma seção `STI.SBP2Section` no `sti.inf` do próprio Windows. **NÃO VERIFICADO** se o `sti.inf` do XP SP3 tem essa seção. Se não tiver, o INF instala sem os serviços certos — candidato a explicar o Código 10. Teste grátis: no XP, abrir `C:\WINDOWS\inf\sti.inf` no Bloco de Notas e procurar `SBP2Section`.
3. Código 10 com zero logins no console (registro 14/dez) acontece **antes** do driver da Contex falar com o scanner (o login SBP-2 é do `sbp2port.sys` do Windows). O log do `ctx_scan_2000.ini` só ajuda depois que o dispositivo iniciar.

## Testes propostos (conferido: nenhum consta no registro)
1. No XP do iMac: procurar `SBP2Section` em `C:\WINDOWS\inf\sti.inf`. Anotar se existe e o que ela instala (serviço e driver).
2. Gerenciador de Dispositivos → scanner → Detalhes: anotar **"IDs de hardware" completos**, **"Descrição do driver"** e **"Chave do driver"**, para saber qual entrada do INF foi usada.
3. Se foi a genérica: Atualizar driver → "Não pesquisar" → Com disco → pasta do INF da 3.9.1 → escolher **"hp 815 mfp (1394)"**. Repetir com "Hp Scanner (1394)" se a primeira der Código 10, e anotar a diferença.

## Estudo aprofundado (15/dez, 08h40)

### Pilha de drivers (FATO, pelas strings e INF)
- No PC, o caminho é: controlador 1394 (ohci1394) → **sbp2port.sys** (do Windows: faz o LOGIN SBP-2 e apresenta o scanner como dispositivo SCSI) → **scsiscan.sys** (do Windows, função "scanner SCSI") → DLL da Contex em modo usuário (CtxWia.dll no XP; CtxScsi.dll no 2000), que manda comandos SCSI por `DeviceIoControl` → ctx_scan_2000.dll → WIDEsystem.
- A Contex **não tem driver de kernel** para 1394. A DLL só fala com o scanner depois que o dispositivo inicia. As strings mostram "creating 1394 scanner"/"creating SCSIscanner", `DeviceIoControl`, `SendSCSICommand`, inquiry pages C0/C1, e o log `CTX_SCSI.log`/`CTX_SCAN.LOG`.
- `ctx_scan_2000.dll` ainda tem um caminho alternativo **ASPI** (`Aspi32Scanner`), usado quando `[STILL_IMAGE]` está desligado no `ctx_scan_2000.ini`.

### STI.SBP2Section (resolvido)
- FATO (Microsoft, "INF Files for WIA Devices"): `Include=sti.inf / Needs=STI.SBP2Section` (e `.Services`) é a forma **padrão documentada** para scanners IEEE 1394/SBP-2. Nikon, Minolta e a própria Contex usam igual.
- FATO (relato verificado de terceiros, repositório ls8000-ed-firmware-re): no sti.inf do Windows, `STI.SBP2Section` e `STI.SCSISection` são idênticas — só `AddService = scsiscan`.
- **Conclusão: a hipótese "falta STI.SBP2Section no XP" CAI.** Entrada exata ou genérica, o resultado é o mesmo driver (scsiscan.sys). Escolher "hp 815 mfp (1394)" ou "Hp Scanner (1394)" muda só o nome e se o WIA fica ligado.

### Versões nos CDs do Kiran (FATO)
| Pacote | Versão/Build | Data |
|---|---|---|
| Wide System Software (WIDEimage) | 2.8.1, build 2048 | out/2003 |
| Wide System Tools / Ws (WIDEsystem) | build 2744; INF DriverVer 2/19/2002 build 925; CtxWia.dll 18/10/2004 | out/2004 |
| Wide System Tools / SM (Scanner Maintenance) | build 2588 | jul/2004 |
| WIDEsystem391-38072.exe | 3.9.1, INF XP build 26726 (14/01/2009) | mar/2011 |
- Os INF de 2002 já tinham `SBP2\Contex__&HP_815MFP_______&CmdSetId104d8` ("hp 815 mfp") e `HP_SCANNER_4200_`, com `STI.SBP2Section` no XP e no 2000. O suporte ao 815mfp nunca mudou de forma.
- A pasta "Wide System Software" traz um arquivo de número de série de licença do WIDEimage — **não publicar**.

### O que isso significa para o Código 10 (DEDUÇÃO forte)
- Nenhuma versão do INF/driver da Contex resolve o Código 10: todas acabam no mesmo `scsiscan.sys` sobre o `sbp2port.sys` do Windows. O Código 10 com **zero tentativas de login** no console do scanner (registro 14/dez) acontece **na camada do Windows (sbp2port/1394)**, antes de qualquer arquivo da Contex.
- Isso reforça a hipótese F4 (CRC da Config ROM errado: o Windows rejeita o nó antes do login) e tira o "driver errado" da lista de causas.
- Teste que ainda separa as coisas: com o scanner em Código 10, ver se o Windows criou o nó "1394" do scanner com o ID `1394\Contex&hp_815mfp` (Gerenciador → Exibir → Dispositivos por conexão). Se o nó SBP-2 existe mas não inicia, o problema é login/ROM; se nem o nó 1394 aparece direito, é a leitura da Config ROM.

## O ".ini" que a rede do Henrik citou (15/dez, 08h50)
- FATO (e-mail do Henrik Rasmussen, 8/dez, já no registro): "alguns scanners antigos e certas versões do Windows precisavam de um arquivo .ini"; FireWire/SCSI "exigentes" com marca e modelo da placa; cabo **até 1,8 m**; PC e scanner na **mesma fonte de energia/terra**.
- FATO: o arquivo é o **`ctx_scan_2000.ini`** (pasta do Windows). Ele está nos três pacotes (CD WIDEimage 2003, WIDEsystem 2004 do Kiran, WIDEsystem 3.9.1). A `ctx_scan_2000.dll` lê dele: `[LOG] TRACELEVEL/SRB_*`, `[STILL_IMAGE] STI` e `SYNC`, `SCSI_BUFFERSIZE`, `[DATA_IO] LARGE_BUFFERS/SIZE`, `[CHECK_LINE_LENGTH]`, `[IP]`.
- FATO (notas de versão do Océ Scanning Software 2.8.1, mesmo motor Contex): STI é o padrão no 98/ME/2000/XP; para usar ASPI, editar o `CTX_SCAN_2000.INI` e pôr `STI=OFF` em `[STILL_IMAGE]`. https://files.lfpp.csa.canon.com/media/Assets/PDFs/TSS/external/OceScan/ScanningSoft_281_ReleaseNotes_v1_m56577569830530321.txt
- FATO: a versão de 2004 do ini tem `SCSI_BUFFERSIZE=1010` em `[STILL_IMAGE]`, com o aviso "usar com EXTREMO CUIDADO: tem de bater com o MaximumSGList do adaptador SCSI".
- DEDUÇÃO: esses ajustes valem para a conversa **depois** que o dispositivo inicia (tamanho de bloco, STI × ASPI, log). Não mudam o Código 10, que acontece antes, no sbp2port. Servem quando o Windows já aceitar o scanner e a digitalização falhar ou travar.
- Pendente do e-mail do Henrik: **cabo ≤ 1,8 m** — não achei no registro se foi testado (o cabo original do kit HP é de 12 pés, ~3,7 m, segundo o pôster de montagem). O terra comum (mesma régua) foi testado em 14/dez.
