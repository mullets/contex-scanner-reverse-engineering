# 1 — Drivers e softwares Contex (WIDEsystem, ctxWIA/ctx.inf, CtxWia/CtxScsi, ctx_scan_2000) e relatos de FireWire

Pesquisa só de leitura, 15/dez/2026. Nada foi baixado ou executado, não houve login e nada foi postado.
Rótulos: **FATO** = lido na fonte (URL); **RELATO** = dito por terceiro em fórum; **DEDUÇÃO** = conclusão minha.
Conferi antes no repositório `mullets/contex-scanner-reverse-engineering`. Cada item diz se é **NOVO** ou **JÁ NO REPO**.

## 1. O relato "foi preciso fazer algo diferente": é o do pgodfrey (Copytechnet, ago/2015) — JÁ NO REPO

- RELATO/FATO — Copytechnet 99935 (5–6/ago/2015), https://www.copytechnet.com/forum/tech-support/hp/99935-hp-815mfp
  - Ele diz que o WIDEsystem "does not actually contain drivers for the scanner", que o `SBP2port.sys` dava tela azul no XP/Vista/7 e que **a Contex disse que o driver do Crystal Tx 40 funcionava, mas não funcionou**.
  - Cita um **e-mail do Kiran Otter**: "You're in uncharted territory!".
  - O driver SBP2 genérico funcionou **uma única vez**, num disco antigo com Vista. Copiar `SBP2.inf`/`SBP2port.sys` desse disco para uma instalação nova não resolveu.
  - No dia seguinte: "Yaa! Figured it out", com link para o tópico 99971.
- FATO — Copytechnet 99971 (6/ago/2015), https://www.copytechnet.com/forum/tech-support/hp/99971-how-to-install-an-hp4200-815mfp-scanner-on-windows-7
  - A receita, no **Windows 7 64 bits**, foi: instalar o **WIDEsystem 3.9.1 build 38072** e ignorar o programa. No item "Contex hp815mfp IEEE 1394 SBP2 Device": Atualizar driver → Procurar no computador → Escolher de uma lista → **Dispositivos de imagem** → fabricante **Contex A/S** → modelo **"HP Scanner (1394)"**. Depois, aceitar o aviso "não recomendado" e o "instalar mesmo assim".
  - Ou seja: o "algo diferente" foi **forçar à mão um modelo cujo ID não casa** com o aparelho. Não houve chave de registro, MaximumSGList, ASPI nem desativação de STI.
- FATO — Copytechnet 105925 (mar/2016), https://www.copytechnet.com/forum/tech-support/hp/105925-designjet-815mfp-designjet-4200-touchscreen-pc
  - Depois ele pôs **XP (cópia retail) no próprio PC do painel** (PIII 850 MHz). O único passo extra citado é `net user administrator /active:yes` antes de instalar, mais o driver ELO 5.5.3 da tela de toque. "Scanner maintenance and scanning works perfectly."
- DEDUÇÃO: no caso dele, o problema era **qual INF se ligava ao nó SBP2**. Sem INF casando, o nó fica com o nome genérico; com o INF errado, dava tela azul. **No caso da CAMP o sintoma é outro**: o nome correto aparece, o INF casa, há Código 10 e o console nunca mostra login. Pelo registro do repositório, a escolha manual de "HP Scanner (1394)" já está prevista no `docs/pt-BR/kit-xp-imac.md`. Não a proponho como novidade.

## 2. O que os INFs da Contex fazem de fato — NOVO (detalhe do INF de 2002)

Fonte: o pacote **WSTOOLS23.exe** (WIDEsystem 3.1.1 + Scanner Maintenance 1.8.2a, INF `DriverVer 2/19/2002, Build 925`), com conteúdo visível no DriverGuide:
- Pacote: https://www.driverguide.com/driver/detail.php?driverid=388849
- XP: https://contents.driverguide.com/content.php?id=388849&path=Ws%2FDrivers%2FwinXP%2FctxWIA.inf (li a cópia `winME/ctxWIA.inf`, que tem as seções .NT do XP: https://contents.driverguide.com/content.php?id=388849&path=Ws%2FDrivers%2FwinME%2FctxWIA.inf)
- 2000: https://contents.driverguide.com/content.php?id=388849&path=Ws%2FDrivers%2Fwin2K%2Fctx.inf

FATOS:
- **XP (`ctxWIA.inf`)**: as linhas HP 1394 (`hp cc800ps+ (1394)`, **`hp 815 mfp`**, `hp scanner 4200`) apontam para **`Ctx.SBP2.No.Wia`**, com **Capabilities = 0 (só STI, sem WIA)**. Os Contex puros (Crystal, Chroma, Magnum, Chameleon…) usam `Ctx.SBP2`, com Capabilities 0x30 (WIA).
- `[Ctx.SBP2.NT]` no XP: `Include = sti.inf`, `Needs = STI.SBP2Section`. AddReg: `NTMPDriver = "scsiscan.sys"`, USD = `%11%\CtxWia.dll` ("WIA Scanner STI USD"). DeviceData: `InterfaceType "1394"`. **CopyFiles vazio**: a Contex não copia nenhum `.sys`.
- **Windows 2000 (`ctx.inf`)**: `HP_815MFP.SBP2` → `Ctx.SBP2` → `[Ctx.SBP2.NT]` com `Include = sti.inf`, **`Needs = STI.SCSISection`** (não SBP2Section). AddReg: `NTMPDriver "scsiscan.sys"`, USD "STI USD for 1394 devices" = `%11%\CtxScsi.dll`. Capabilities 0.
- Nenhum dos dois INFs tem **MaximumSGList**, NumberOfRequests ou Parameters.
- O `Ws/custom.ini` do mesmo pacote só lista produto/versão e os INFs `ctx.inf` e `ctxwia.inf`. Não tem STI, SYNC, SCSI_BUFFERSIZE nem ASPI: https://contents.driverguide.com/content.php?id=388849&path=Ws%2Fcustom.ini
- Treexy/DriverMax mostram a versão posterior `4.4.0.49877` (jan/2013) com o ID genérico "Contex 1394 Scanner" `SBP2/Contex__&Scanner_00______&CmdSetId104d8`: https://www.drivermax.com/Contex-1394-Scanner-Contex-A-S-SBP2-Contex-Scanner-00-CmdSetId104d8-4_4_0_49877-2013-01-02-4787076-driver.htm

DEDUÇÕES:
- A pilha que você descreveu bate com os INFs. **Tudo o que a Contex fornece fica acima do `scsiscan.sys`**: INF, USD (CtxWia/CtxScsi), `ctx_scan_2000.dll` e WS.exe. O login SBP-2 é feito pelo `sbp2port.sys` (Microsoft) quando o PnP dá a partida no nó. Nenhuma chave do `ctx_scan_2000.ini` (STI, SYNC, SCSI_BUFFERSIZE, MaximumSGList, ASPI) é lida nesse momento, porque a DLL só carrega quando um programa abre o scanner. **Mexer no .ini não muda o Código 10.**
- No 815mfp sob XP, o INF de 2002 instala só STI (sem WIA). Desativar STI ou WIA, ou trocar CtxWia por CtxScsi, também não toca na partida do nó.
- **MaximumSGList** é um parâmetro de minidriver SCSI (`HKLM\...\Services\<miniport>\Parameters\Device\MaximumSGList`, 16–255): https://learn.microsoft.com/en-us/windows-hardware/drivers/storage/registry-entries-for-scsi-miniport-drivers . O `sbp2port` não é minidriver SCSI. No `.ini` da Contex, essa chave quase certamente serve ao caminho SCSI/ASPI (placa Adaptec), não ao FireWire.

## 3. Documentação Contex sobre a instalação — sem passo "extra" além da ordem

- FATO — Guia do operador Contex (GX67D e outros, fev/2007), p. 3-1/3-3/3-10/8-1: https://contex.com/wp-content/uploads/2018/06/Opguide_WFS_600-Ge-28feb_2007.pdf
  - A ordem pedida é: WIDEsystem → Scanner Maintenance → desligar o PC → ligar o cabo.
  - Se o scanner foi ligado antes do WIDEsystem, aparece com ícone amarelo. A correção é remover o item no Gerenciador, reiniciar e reinstalar.
  - O guia não traz nenhum requisito de chipset 1394, de registro ou de ASPI.
- FATO — Mesmas instruções nos manuais GX67D p.61 e HD5450 p.58: https://www.manualslib.com/manual/883454/Contex-Gx67d.html?page=61 , https://www.manualslib.com/manual/698694/Contex-Hd5450.html?page=58
- FATO — Em nenhuma entrada, o FAQ da Contex fala de FireWire, SBP2, XP, WIA ou STI: https://contex.com/support-faq
- FATO — Página das versões antigas: a **5.0.1 build 61487 (jan/2015)** é a "Final XP Edition" (é a que está no iMac). A página não menciona FireWire: https://contex.com/support/software-widesystem-older/
- FATO — Notas da 5.4.0: "scanner USB driver no longer uses WIA" desde a 4.5. Não há nenhuma linha sobre FireWire: https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/widesystem/Release%20Notes/Version%205.4.0%20Build%2078685.pdf
- FATO — As notas do SDK dizem que "WIDEsystem is the driver layer" e que `ctx_scan_2000` é a API de baixo nível. Não falam de .ini nem de FireWire: https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/SDK/Release%20Note14.pdf

## 4. Outros relatos (Contex, HP, Océ, Microsoft)

- FATO — HP Community, 2016: funcionário HP diz "there are no drivers"; sem o PC do painel, procurar a Contex: https://h30434.www3.hp.com/t5/DesignJet-Large-Format-Printers-Digital-Press/Designjet-4200-wide-format-scanner-drivers/m-p/5484238 (JÁ NO REPO)
- RELATO — Copytechnet 1648425 (2026), Kiran: o peso do cabo arranca aos poucos o conector FireWire da placa do scanner. Levantar o cabo restaurava a comunicação, mas no fim a placa morreu: https://www.copytechnet.com/forum/tech/hp/1648425-hp-815mfp-scanner-problem (JÁ NO REPO)
- RELATO — Canon/Océ TDS450 (scanner Contex), jan/2025: depois de reinstalar o XP, nada aparece no FireWire. Resposta: sem o disco de recarga e o controlador próprio, o aparelho é "DOA", porque o sistema embarcado tem componentes proprietários. Sem solução: https://community.usa.canon.com/t5/Production-Printing/Oc%C3%A9-TDS450-How-to-set-up-on-Windows-XP/m-p/523052 (NOVO, mas fraco)
- FATO — Microsoft KB 894480: Código 10 em aparelhos 1394 no XP SP1/SP2, por bus reset durante a enumeração. Correção no `sbp2port.sys` 5.1.2600.2650: https://ftp.zx.net.nz/pub/archive/ftp.microsoft.com/MISC/KB/en-us/894/480.HTM (JÁ NO REPO)
- FATO — KB 904412: aparelhos SBP-2 param ou somem depois do XP SP2: https://rcpmag.com/Articles/2005/10/07/Windows-XP-SP2-Hotfix-Posted-for-SBP2-Problem.aspx (JÁ NO REPO)
- FATO — Outro scanner SBP-2 (Hasselblad Flextight) no Windows 10: placa com chip TI, driver "1394 OHCI Legacy" e depois o driver do scanner escolhido à mão na classe Dispositivos de imagem: https://richardman.photo/?p=1246 (padrão parecido com o do pgodfrey; o caminho do driver legacy já está no repo, relatório 37)

## 5. O que não achei

- Nenhum relato, em fóruns, Usenet, elektroda, ixbt ou Copytechnet, de chave de registro, MaximumSGList, desativação de STI, ASPI ou ordem de instalação que tenha resolvido um **Código 10 em Contex FireWire**. A única "receita diferente" pública é a do pgodfrey (seção 1).
- O tópico antigo do Copytechnet 101586 ("Miscellaneous HP 815mfp") e o `ctx_scan_2000.ini` não têm cópia pública legível (410 Gone; nenhuma busca exata).
- Nenhuma nota de versão do WIDEsystem cita FireWire ou SBP2.

## 6. Dedução final

1. As fontes não apoiam a ideia de que falte um ajuste de instalação. A Contex não põe nada no kernel, e o `.ini` só vale depois que o nó já partiu.
2. O sintoma da CAMP (nome certo, INF certo, `sbp2port` 0xC0000185, nenhum login no console) está **abaixo** de tudo o que os pacotes Contex controlam. Isso reforça a linha que o repositório já segue: login SBP-2 ou lado físico (IMDB, conector, PHY, alimentação, Config ROM).
3. Única coisa nova e barata para conferir **sem gravar nada**: no XP, abrir o `oem*.inf` instalado e ver se a linha do 815mfp aponta para `Ctx.SBP2.No.Wia` (STI) ou `Ctx.SBP2` (WIA), e se usa `STI.SBP2Section` ou `STI.SCSISection`. Isso só documenta a pilha; não deve mudar o Código 10.
