# FireWire a S100 no Windows — HP Designjet 815mfp / scanners Contex (fim do Código 10)

*English summary at the end.*

## O problema
O scanner (PHY anuncia S400) **não responde a S400**; responde a S200 e S100. O Windows fala com ele a S400 → o login SBP-2 fica sem resposta → evento `sbp2port` ID 4 (C0040004 / 0x438 / C0000185) → **Código 10**. O valor `SidSpeed` da Microsoft não resolve sozinho: no `ohci1394.sys` do XP ele só rebaixa nós 1394b. Como chegamos a isso: [docs/pt-BR/firewire-codigo-10-como-resolvemos.md](../../docs/pt-BR/firewire-codigo-10-como-resolvemos.md).

## A correção
O script cria `ohci1394s.sys`, uma cópia do `ohci1394.sys` com **2 bytes trocados** (`75 0E` → `90 90`) e o checksum recalculado, confere a cópia com o `FC /B` do próprio Windows e aponta o serviço `ohci1394` para ela. O `ohci1394.sys` da Microsoft **não é alterado** (a Proteção de Arquivos do Windows não interfere) e **nenhum arquivo da Microsoft, HP ou Contex está neste repositório**. Depois grava `SidSpeed=0` (S100) em todas as controladoras OHCI.

| Windows | Situação |
|---|---|
| XP SP3 32 bits (`ohci1394.sys` 5.1.2600.5512 e 5.1.2600.5706) | **Testado em 15/dez/2026** (iMac, Agere FW323): o XP passou a comunicar com o scanner |
| 7 32 bits, driver "1394 OHCI Compliant Host Controller (Legacy)" | **Experimental, não testado.** O Windows 7 traz o driver antigo `ohci1394.sys` 6.1.7600; o script procura o mesmo trecho de código e só altera se achar exatamente o padrão esperado. O driver novo do 7 (`1394ohci.sys`) não tem ajuste de velocidade |
| 64 bits (XP x64, 7 x64) | Não suportado: o Windows exige driver assinado |
| 2000 | **Ainda não suportado**: o `ohci1394.sys` do 2000 não tem `SidSpeed`. O script detecta e não altera nada |

## Pacote completo (driver + programas da HP)
Para montar o pacote completo a partir da recuperação oficial da HP: [../pacote-815mfp](../pacote-815mfp/).

## Como usar
1. Copie esta pasta para o PC (ex.: `C:\815mfp-firewire`).
2. **Windows 7:** Gerenciador de dispositivos → Controladores de barramento IEEE 1394 → Atualizar driver → Procurar no computador → Escolher na lista → **"1394 OHCI Compliant Host Controller (Legacy)"**. Reinicie.
3. (Opcional) Coloque o driver do scanner numa subpasta `driver\`: `ctxhp.inf` + `CtxScsi.dll` (do WIDEsystem da Contex ou da recuperação da HP; não distribuídos aqui). O instalador copia para `C:\815mfp-driver`.
4. Clique com o botão direito em `instalar.bat` → Executar como administrador. Ele confere a versão antes (`ohci_s100.vbs conferir`) e não altera nada se ela não for reconhecida.
5. Reinicie com o scanner ligado. Driver do scanner: Gerenciador de dispositivos → Atualizar driver → `C:\815mfp-driver` (no XP, "hp 815 mfp (1394)" do `ctxhp.inf`).
6. Desfazer: `desfazer.bat` (volta o serviço para o `ohci1394.sys` original) e reinicie.

Cópias do original ficam em `C:\backup-815mfp-1` e `C:\backup-815mfp-2`.

Alternativa pelo Linux (XP desligado, alterando o próprio `ohci1394.sys`): `patch_ohci1394.py` (versões 5512 e 5706, com `--conferir` e `--desfazer`).

## Efeitos
Todos os aparelhos FireWire dessa controladora passam a S100 (mais lento para discos e câmeras). É um driver da Microsoft alterado, sem assinatura válida; no Windows de 32 bits ele carrega normalmente.

---

## English summary
**Problem:** the HP Designjet 815mfp (Contex) scanner's PHY advertises S400 but the scanner **does not answer at S400** (Linux probes fail at S400; full SBP-2 login works at S200). Windows talks to it at S400, so the post-login INQUIRY never gets an answer: `sbp2port` event 4 (0x438 / C0000185), **Code 10**. Microsoft's `SidSpeed` registry value (KB885222) does not help: in the XP `ohci1394.sys` it only rewrites the speed of self-IDs that advertise 1394b (speed code 11b).

**Fix:** `ohci_s100.vbs` makes a copy `ohci1394s.sys` with one conditional jump NOPed (`75 0E` → `90 90`, so `SidSpeed` applies to every node) plus the PE checksum, verifies it with `FC /B`, and points the `ohci1394` service `ImagePath` to it; `sidspeed.vbs` sets `SidSpeed=0` (S100). The original Microsoft file is untouched; no Microsoft/HP/Contex binaries are in this repository. Tested on Windows XP SP3 32-bit (ohci1394.sys 5.1.2600.5512 and 5706): the scanner works. Windows 7 32-bit with the "Legacy" 1394 driver: experimental, untested. 64-bit and Windows 2000: not supported yet.
