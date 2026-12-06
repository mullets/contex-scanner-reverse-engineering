# 37 — Windows 7/10 32 bits + pilha 1394 "legacy" + WIDEsystem: dá para ter uma estação moderna?

## Resumo

- **Sim, é viável, com ressalvas.** O caminho com mais provas é **Windows 7 SP1 32 bits** (o driver legacy já vem no sistema) + **WIDEsystem 3.9.1** + placa FireWire com chip TI. Para este scanner há dois relatos públicos separados no Windows 7: o driver (3.9.1, pgodfrey) e o programa (Nextimage 1.7.0, bmadams).
- **Windows 10** (32 ou 64 bits) aceita o mesmo driver legacy por um MSI da Microsoft. O arquivo instalado é o **driver do Windows 7 SP1 reempacotado** (versão 6.1.7601.22370). Ou seja, no 10 com legacy, a parte FireWire é a mesma do 7.
- Scanners SBP-2 de outras marcas (Nikon Coolscan, Hasselblad/Imacon) rodam hoje no Windows 10 assim. Nenhum relato público de 815mfp/4200 no Windows 10.
- **Isso não resolve o Código 10 da CAMP.** O Código 10 também aparece no PC original com Windows 2000. Uma estação moderna só vale a pena **depois** que o scanner fizer login em algum PC (teste do XP no iMac).
- Não achei nada que mude o plano de bancada. O tema rende uma receita de estação para depois, não um conserto.

## Achados

### A. O que muda do XP para o 7/10

- **FATO.** O Windows 7 traz um driver 1394 novo e, junto, o antigo como opção: no Gerenciador, trocar o controlador para "1394 OHCI Compliant Host Controller (Legacy)" e reiniciar. Nada para baixar. Fonte: MathWorks, https://www.mathworks.com/matlabcentral/answers/377683 ; EEVblog, https://www.eevblog.com/forum/testgear/(tip)-firewire-based-instruments-and-win7-win8/
- **FATO.** O Windows 8 tirou o driver antigo. Antes do MSI oficial, a receita era copiar do Windows 7 os arquivos `1394.inf`, `1394bus.sys`, `ohci1394.sys` (EEVblog, mesma página).
- **FATO.** O MSI da Microsoft (`1394_OHCI_LegacyDriver.msi`) serve no Windows 10. Passo a passo: instalar o MSI, clicar com o botão direito em `Legacy1394.inf` → Instalar, e trocar o driver do controlador. Link do MSI na página da StarTech: https://www.startech.com/en-us/faq/firewire-cards-windows-legacy-driver-swap
- **FATO.** Num Windows 11 (build 26100), o `pnputil` mostra o `legacy1394.inf` como "Microsoft", versão **6.1.7601.22370** (04/01/2013), assinado pela Microsoft. A mesma máquina ainda tem o pacote `sbp2.inf` no repositório de drivers. Fonte: guia da Keysight (jan/2026), https://docs.keysight.com/kkbopen/files/991981828/991981829/1/1770234862000/Keysight_FireWire_1394_CoreIntegrity_Guide_Final_v3.pdf
- **DEDUÇÃO.** 6.1.7601 é a numeração do Windows 7 SP1. Então o "legacy" do 10/11 é o driver antigo do 7, da mesma família do XP (`1394bus` + `ohci1394`). E o driver SBP-2 da Microsoft (`sbp2port`) continua no sistema até o 11. Isso responde em parte o "NÃO VERIFICADO" do relatório 03.
- **NÃO VERIFICADO (resposta automática num fórum da Microsoft).** O MSI teria duas pastas, `x86_driver` e `x64_driver`, ou seja, também serviria no Windows 10 **32 bits**. A StarTech só cita a pasta X64. https://learn.microsoft.com/en-us/answers/questions/5819385/
- **FATO (Keysight).** Drivers FireWire antigos podem cair na lista de bloqueio de drivers vulneráveis e impedir ligar a "Integridade de memória" (Isolamento de núcleo) do Windows. Mesma fonte da Keysight.
- **DEDUÇÃO.** Num Windows 10/11 **64 bits** moderno, a Integridade de memória pode brigar com o driver legacy. No Windows 10 32 bits essa função não existe, então o problema não aparece lá.
- **FATO (relatórios anteriores, não repito).** Ajustes só do driver novo do 7+: `UseQuadletReadsForEnumeration` e `EnableGapCountOptimization` (relatório 03, seção B). Kodak manda usar legacy para scanners FireWire (03 e 27).

### B. WIDEsystem nessas versões de Windows

- **FATO.** As notas da 3.9.1 listam Windows 7 Professional **32 e 64 bits**, Vista 32/64 e XP 32/64. Os drivers são STI/WIA. Nenhuma linha fala de FireWire ou de driver legacy. https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/widesystem/Release%20Notes/Version%203.9.1%20Build%2038072.pdf
- **FATO (relatório 02).** 4.3.1 lista até o Windows 8; 5.0.1 ("Final XP Edition") também até o 8. Nenhuma cita Windows 10. Desde a 4.0 o programa recusa scanners sem suporte.
- **FATO (relatório 01/02).** pgodfrey fez o 815mfp funcionar no **Windows 7 64 bits** com o 3.9.1, escolhendo à mão "Contex A/S → HP Scanner (1394)". Não diz se usou o driver 1394 novo ou o legacy.
- **DEDUÇÃO.** Como o 3.9.1 tem driver de 64 bits e funcionou num 64 bits, a frase "a família Tx só tem driver de 32 bits" vale para a página oficial Tx (3.6.3), não para o pacote G600. O 64 bits não está descartado.
- **FATO (relatório 22).** Nextimage 1.7.0 build 39123 funcionou com um 4200 no **Windows 7 32 bits** (teste de 30 dias).

### C. Relatos de scanners SBP-2 em Windows 7/10 hoje

- **RELATO.** Coolscan 9000 no Windows 10 com placa StarTech PCIe; outro usuário roda um Coolscan há 11 anos num Dell Optiplex com Windows 10 64 bits e placa barata; um terceiro instalou o Nikon Scan no 10 sem problema; outro disse que, no 10, o driver legacy foi necessário para o aparelho ser reconhecido. Um moderador lembra que no 32 bits é mais fácil achar driver. Photrio, 2025: https://www.photrio.com/forum/threads/connecting-nikon-super-coolscan-9000-to-modern-pc-with-windows-11.211915/page-2
- **RELATO.** No mesmo tópico, a tentativa de passar a placa FireWire para uma VM com XP falhou (grupo de PCI não isolava). Interessa ao tema 30.
- **FATO.** Receita do Coolscan no Windows 8/10/11: o driver Nikon não é assinado, então é preciso reiniciar com "Desabilitar imposição de assinatura de driver" (tecla F7) para instalar. https://www.shtengel.com/gleb/getting_nikon_coolscan_scanners_work_under_Win7.htm
- **RELATO (já no repositório).** Hasselblad Flextight no Windows 10 Pro com placa TI + MSI legacy. https://richardman.photo/2020/05/using-hasselblad-flextight-scanners-on-windows-10/
- **NÃO VERIFICADO.** Se o `ctxwia.inf` da Contex é assinado. Se não for, no Windows 10 64 bits vale o mesmo truque do F7. No 32 bits, normalmente só aparece um aviso.
- **FATO.** Nenhum relato público de 815mfp/4200 ou Contex Tx no Windows 10 (relatório 01, item A9; nada novo achado agora).

## O que isso muda para a CAMP

1. **Nada muda na segunda-feira.** O teste decisivo continua sendo o XP no iMac (relatórios 03 e 36). A estação moderna é passo seguinte, só se o scanner fizer login lá.
2. **Receita da estação, se o XP der certo** (ordem de preferência):
   - **A (mais provas):** PC com slot PCI ou PCIe, placa FireWire com chip TI (evitar VIA), **Windows 7 SP1 32 bits**, sem internet (sistema sem atualizações desde 2020). Trocar o controlador para "(Legacy)" no Gerenciador. Instalar o **WIDEsystem 3.9.1 (.zip)** e escolher "HP Scanner (1394)" à mão. Programa: WIDEsystem; Nextimage 1.7.0 como segunda opção.
   - **B:** mesmo hardware com **Windows 10 22H2** (32 bits de preferência). Instalar o MSI legacy, depois o 3.9.1. Se o driver da Contex reclamar de assinatura, usar o F7 só na instalação. Deixar a Integridade de memória desligada nessa máquina.
   - **C (só teste):** o Windows 11 de produção. Não instalar driver legacy na máquina de produção; o risco de bagunçar a segurança dela não compensa.
3. **Primeiro teste barato do caminho A:** antes de instalar o 3.9.1, ligar o scanner e ver no Gerenciador se o nó "… IEEE 1394 SBP2 Device" aparece sem erro com o driver legacy. Isso já diz se o login SBP-2 passa.
4. **Ajuste pequeno no repositório** (para a sessão principal): no relatório 03, o item "NÃO VERIFICADO: `sbp2port` ainda vem no 10" pode virar quase-fato: o pacote `sbp2.inf` existe até no Windows 11 (Keysight).

## Fontes

- MathWorks, legacy no Windows 7: https://www.mathworks.com/matlabcentral/answers/377683-how-can-i-revert-to-the-old-legacy-ieee-1394-firewire-bus-driver-in-windows-7
- EEVblog, Windows 7/8: https://www.eevblog.com/forum/testgear/(tip)-firewire-based-instruments-and-win7-win8/
- StarTech, MSI legacy no Windows 10: https://www.startech.com/en-us/faq/firewire-cards-windows-legacy-driver-swap
- Microsoft Q&A (resposta automática, pastas x86/x64): https://learn.microsoft.com/en-us/answers/questions/5819385/
- Keysight, FireWire legacy e Integridade de memória (jan/2026): https://docs.keysight.com/kkbopen/files/991981828/991981829/1/1770234862000/Keysight_FireWire_1394_CoreIntegrity_Guide_Final_v3.pdf
- Contex, notas do WIDEsystem 3.9.1: https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/widesystem/Release%20Notes/Version%203.9.1%20Build%2038072.pdf
- Photrio, Coolscan 9000 no Windows 10/11: https://www.photrio.com/forum/threads/connecting-nikon-super-coolscan-9000-to-modern-pc-with-windows-11.211915/page-2
- Shtengel, Coolscan no Windows 7–11: https://www.shtengel.com/gleb/getting_nikon_coolscan_scanners_work_under_Win7.htm
- Relatórios 01, 02, 03, 22, 27 desta pasta
