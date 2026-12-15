# Rascunhos — aviso da solução do Código 10 (15/dez/2026)

Status: **RASCUNHO. Nada foi enviado.** O Rafael aprova o texto e envia (ou autoriza o envio). Sem serial, sem GUID.

Links usados:
- Correção (EN no fim): https://github.com/mullets/contex-scanner-reverse-engineering/blob/main/tools/xp-ohci1394-s100/LEIA-ME.md
- Como chegamos lá (PT): https://github.com/mullets/contex-scanner-reverse-engineering/blob/main/docs/pt-BR/firewire-codigo-10-como-resolvemos.md

## A. Post público (Copytechnet tópicos 90383 e 105925, HP Community, elektroda, ixbt)
**Title:** HP Designjet 815mfp / 4200 scanner "Code 10" on FireWire — cause found and fixed (Windows XP)

Hi all,

After two years of "This device cannot start (Code 10)" with the FireWire scanner of an HP Designjet 815mfp (Contex), we found the cause and a fix.

- The scanner's PHY advertises S400, but the scanner does not answer at S400. Under Linux the S400 probes fail and the full SBP-2 login works at S200.
- Windows talks to it at S400, so the INQUIRY after login never gets an answer: sbp2port event 4, error 0x438 / C0000185, Code 10.
- Microsoft's SidSpeed registry value (KB885222) should lower the speed, but in the XP ohci1394.sys it only applies to 1394b devices, so it was ignored for this scanner.
- A 2-byte change in a copy of ohci1394.sys makes SidSpeed apply to every device. With SidSpeed=0 (S100), Windows XP talks to the scanner. Tested on XP SP3 32-bit on 15 Dec 2026.

The fix is a script, no Microsoft/HP/Contex files are distributed, and it can be undone:
https://github.com/mullets/contex-scanner-reverse-engineering/blob/main/tools/xp-ohci1394-s100/LEIA-ME.md

Full write-up (Portuguese): https://github.com/mullets/contex-scanner-reverse-engineering/blob/main/docs/pt-BR/firewire-codigo-10-como-resolvemos.md

Not yet: Windows 2000 (different driver, no SidSpeed); Windows 7 32-bit with the "Legacy" 1394 driver should work but is untested; 64-bit is not possible (driver signing).

Thanks to everyone who helped, especially pgodfrey for the HP80 recovery CDs.

Rafael — CAMP, São Paulo, Brazil

## B. Graham — e-mail
**Subject:** 815mfp FireWire: we found it

Hi Graham,

Good news on the 815mfp: the FireWire "Code 10" is solved on Windows XP.

The scanner doesn't answer at S400, although it advertises S400. Linux showed it clearly: the S400 probes fail and the login works at S200. Windows uses S400, and the SidSpeed registry fix from Microsoft only applies to 1394b devices, so it never took effect. Changing two bytes in a copy of ohci1394.sys makes SidSpeed apply to all devices; at S100 the scanner logs in and the SCANdump works.

Script and explanation: https://github.com/mullets/contex-scanner-reverse-engineering/blob/main/tools/xp-ohci1394-s100/LEIA-ME.md

Still open on this unit: a stitching error (very low light reaching the cameras) and the power supply, which we are replacing tomorrow with a 12 V / 250 W base and DC-DC regulators. Any experience with the camera alignment would be very welcome.

Thanks again for your interest and help.

Rafael

## C. pgodfrey, Kiran Otter, wav — Copytechnet (mensagem privada, responde às de 14/dez)
**Subject:** 815mfp Code 10 solved — thank you

Hi,

A quick follow-up to my message from yesterday: we found the cause of the FireWire Code 10 on the 815mfp. The scanner doesn't answer at S400, Windows talks to it at S400, and Microsoft's SidSpeed setting only applied to 1394b devices. A 2-byte change in a copy of ohci1394.sys fixes it on Windows XP (script, no Microsoft files): https://github.com/mullets/contex-scanner-reverse-engineering/blob/main/tools/xp-ohci1394-s100/LEIA-ME.md

Thank you for your help — the recovery CDs were essential to compare the factory setup.

Rafael — CAMP, São Paulo, Brazil

## D. rubensanchez01 (HP Community), ABLublin (elektroda), roman4116 (ixbt), EVM Co (eBay) — mensagens ainda não enviadas de 14/dez
Os rascunhos de 14/dez ([rascunhos-contatos-xp-recovery.md](rascunhos-contatos-xp-recovery.md)) perguntavam pelo software do XP. Com o Código 10 resolvido, a sugestão é **trocar** por uma versão curta do texto C (e, para o EVM Co, manter só a pergunta sobre a folha de calibração e o envio ao Brasil).

## E. Vagner — WhatsApp (português)
Oi Vagner! Novidade boa no 815mfp: o Windows XP voltou a falar com o scanner pela FireWire. O problema era velocidade: o scanner não responde a S400, e o ajuste da Microsoft não valia para ele. Mudando 2 bytes de uma cópia do driver, o XP passa a S100 e funciona.

Uma coisa da sua placa FireWire (IMDB): ela está com mau contato no conector da placa principal (aquele que tinha zinabre). Um bit dos dados chega trocado, ora certo, ora errado, e mexer nela com o scanner ligado chegou a reiniciar o scanner. Vale limpar o conector com álcool isopropílico antes de usar de novo. Obrigado mais uma vez pelas placas!
