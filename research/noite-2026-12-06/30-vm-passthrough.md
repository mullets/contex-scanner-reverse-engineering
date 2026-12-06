# 30 — Windows 2000/XP do painel HP numa máquina virtual com a placa FireWire repassada (vm-passthrough)

Pesquisa da madrugada de 6/dez/2026. Só leitura. Nada foi testado em hardware.

## Resumo

1. **Dá para fazer**, com Proxmox (KVM/VFIO). Há relatos de placas FireWire TI repassadas a VMs Windows funcionando (interface de áudio e câmera DV). **Não achei nenhum relato** com scanner SBP-2, nem com Windows 2000 como convidado e FireWire.
2. **Hyper-V DDA e VirtualBox estão fora.** O DDA só aceita convidado Windows 10/Server 2016 ou mais novo. O VirtualBox tirou o repasse de PCI na versão 6.1. O ESXi é possível no papel, mas não traz vantagem sobre o Proxmox.
3. **A VM não resolve o Código 10 sozinha.** Esta unidade já dava Código 10 no PC original da HP, com Windows 2000 (placa VIA). A VM serve como **teste controlado**: a mesma imagem de fábrica, trocando só o chip (TI no lugar de VIA), com fotos instantâneas (snapshots) para testar drivers e voltar atrás.
4. A mesma máquina pode testar **a mesma placa** no Linux do hospedeiro (firewire-sbp2) e no Windows da VM, sem trocar cabo nem placa. Esse é o ganho que nenhum outro caminho dá.
5. Prioridade: **baixa a média**. Fazer depois do XP no iMac (já planejado). Só vale se houver um PC com VT-d e um slot livre.

## Achados

### A. O repasse de FireWire funciona em KVM/VFIO

- **FATO.** Out/2024: placa PCIe StarTech PEX1394A2V2 (chip TI TSB82AA2, atrás de uma ponte PCIe→PCI ASMedia ASM1083) repassada no Proxmox. O autor diz que o repasse para a VM Windows "works flawlessly" e a interface RME Fireface 400 funciona. Na VM macOS não funcionou. A ponte e o chip FireWire ficam no **mesmo grupo IOMMU**. https://forum.level1techs.com/t/pci-e-firewire-card-passthrough-to-macos-vm-in-proxmox/218195
- **FATO.** 2017, Unraid (KVM): FireWire TI TSB43AB22A da placa-mãe, atrás da ponte PCI do chipset Intel. Primeiro deu erro: `Failed to setup INTx fd: Device or resource busy`. A interrupção era dividida com o SMBus. Como resolveu: tirou o driver do SMBus no hospedeiro (blacklist `i2c_i801`), repassou **só o chip FireWire** e não a ponte (a ponte não aceita reset) e usou `allow_unsafe_interrupts`. Depois a câmera DV capturou na VM Windows. https://forums.unraid.net/topic/55917-onboard-firewire-1394-passthrough/
- **FATO.** Existe um pedido de ajuda no Reddit (r/Proxmox) sobre repassar placa FireWire para câmera DV. Não consegui abrir a página, então não sei o desfecho. https://www.reddit.com/r/Proxmox/comments/1bpxay5/firewire_card_dv_camera_passthrough_in_a_proxmox/
- **DEDUÇÃO.** A placa FireWire é um controlador OHCI comum. Com o repasse, o Windows da VM fala direto com o chip, e o DMA vai direto à memória. Não há emulação no meio. Então o tráfego assíncrono SBP-2 (o único que o scanner usa) deve se comportar como num PC físico com o mesmo chip.
- **DEDUÇÃO.** Prazos do scanner: ele reseta o barramento a cada ~20 s se não chegar comando, e a janela de reconexão é de 1 s (`/home/claude/repo/analysis/links/03-firewire-imdb-sbp2.md` §4.2). A interrupção via VFIO (INTx) acrescenta atraso pequeno, bem abaixo de 1 s. Não deve atrapalhar. **NÃO VERIFICADO** na prática.
- **Pontos de atenção (DEDUÇÃO, a partir dos relatos acima):**
  - Placa **PCI antiga** atrás da ponte do chipset: costuma dividir grupo IOMMU e interrupção com outros aparelhos. É o caso que deu trabalho no Unraid.
  - Placa **PCIe com ponte interna** (TI com ponte, como a do relato de 2024): ponte e chip ficam juntos no grupo; repassar o grupo todo, ou só o chip.
  - Placa PCIe nativa VIA VT6315 seria a mais fácil de isolar, mas é VIA, a mesma família sob suspeita. Para este teste, usar **TI**.
  - O Linux do hospedeiro **não pode** carregar o `firewire_ohci` na placa antes da VM. Senão o hospedeiro faz login no scanner e briga com a VM. Prender a placa ao `vfio-pci` já no boot.

### B. Windows 2000 e XP como convidados

- **FATO.** O Proxmox tem o tipo de sistema `w2k` (Windows 2000) e `wxp` (XP) na configuração da VM. https://pve.proxmox.com/wiki/Qemu/KVM_Virtual_Machines
- **FATO.** Windows 2000 numa VM Proxmox com HAL "ACPI Multiprocessor PC" deixava um núcleo do hospedeiro em 100%. Resolveu trocando o HAL para "ACPI PC" (1 CPU). https://forum.proxmox.com/threads/solved-windows-2000-100-cpu-acpi-acpi-multiprocessor-hal-after-registry-edit.11646/
- **FATO.** Ago/2026: tutorial de XP SP3 com placa de vídeo repassada no Proxmox 9.2. Pontos úteis: máquina **i440fx** (não q35), disco **IDE**, e os aparelhos repassados nos slots `hostpci0` a `hostpci3`. O autor teve tela azul 0xA5 (ACPI) causada por duas pontes PCI que o Proxmox cria; ele usava OVMF + CSMWrap por causa da placa de vídeo. https://forum.proxmox.com/threads/windows-xp-with-a-working-passed-through-gpu-on-pve-9-2-%E2%80%94-and-the-two-pci-bridge-devices-you-have-to-strip-to-get-there.186042/
- **DEDUÇÃO.** No nosso caso não há placa de vídeo repassada. Dá para usar SeaBIOS e vídeo emulado comum. O problema 0xA5 do tutorial provavelmente não aparece. **NÃO VERIFICADO.**
- **FATO (relatório 01).** Kiran Otter (Copytechnet) diz que os CDs de recuperação do painel restauram num disco de outro PC e até numa VM (VirtualBox). Ele restaurava no VirtualBox e depois copiava a imagem para um PC físico. `/home/claude/agents/noite/01-copytechnet.md`, itens A6 e A7.
- **DEDUÇÃO.** Então restaurar os CDs numa VM já tem relato. A parte nova é só o repasse da placa.
- **NÃO VERIFICADO.** Qual placa de rede emulada o Windows 2000 reconhece sem driver extra. Não é preciso rede no começo: arquivos entram e saem por um segundo disco virtual ou ISO.

### C. Outros hipervisores

- **FATO.** Hyper-V DDA: a Microsoft só dá suporte a placas de vídeo e NVMe, e os convidados aceitos são Windows 10 ou mais novo e Windows Server 2016 ou mais novo. https://learn.microsoft.com/en-us/windows-server/virtualization/hyper-v/plan/plan-for-deploying-devices-using-discrete-device-assignment . **DEDUÇÃO:** Windows 2000/XP com FireWire está fora. Descartar.
- **FATO.** VirtualBox 6.1 removeu o repasse de PCI no Linux ("too incomplete"). https://www.virtualbox.org/wiki/Changelog-6.1 . O VirtualBox só repassa USB. Serve para **restaurar** os CDs, não para usar o scanner.
- **FATO.** ESXi (VMDirectPath I/O) aceita aparelhos com interrupção legada (INTx), além de MSI/MSI-X. https://knowledge.broadcom.com/external/article/312208/vsphere-vmdirectpath-io-and-dynamic-dire.html
- **NÃO VERIFICADO.** Se o ESXi atual ainda aceita Windows 2000 como convidado, e as condições de licença grátis da Broadcom hoje. **DEDUÇÃO:** o ESXi exige placa de rede da lista dele e não dá vantagem aqui. Preferir Proxmox (grátis, documentado, roda em PC comum).

### D. O ponto que limita tudo

- **FATO (repositório).** Um post da HP Community de 19/nov/2024, que parece ser desta mesma unidade, mostra o scanner enumerando pelo nome e dando Código 10 **no PC original da HP com Windows 2000**. `/home/claude/repo/research/psu/10-firewire-and-supply-noise.md` (linha do "RELATO" de 19 de nov.); https://h30434.www3.hp.com/t5/DesignJet-Large-Format-Printers-Digital-Press/Problem-with-DesignJet-815MFD-Scanner-4200-Device-Recognized/m-p/9241764
- **FATO (repositório).** A placa FireWire desse PC original é **VIA VT6306** (foto). `/home/claude/repo/docs/pt-BR/hp815mfp-atualizacoes-2026-12-05.md` §4.
- **DEDUÇÃO.** Rodar o Windows 2000 original numa VM **com placa VIA** repete o que já falhou. A única pergunta nova que a VM responde é: **"o mesmo Windows 2000 de fábrica, com chip TI, faz login?"** Se sim, o culpado é o VIA (ou o PC). Se não, o problema está no scanner (placa IMDB, interrupção, firmware), como já sugere `analysis/links/03`.
- **DEDUÇÃO.** A mesma pergunta pode ser respondida sem VM: restaurar os CDs num PC físico com placa TI (receita do Kiran). A VM só ganha quando se quer (a) snapshots para testar muitas combinações de driver, ou (b) comparar Linux e Windows na mesma placa.

### E. Máquinas da CAMP (dados da memória do usuário, não do repositório)

- **FATO.** O QNAP TS-932PX usa processador **ARM** (Annapurna Alpine AL-324). Não serve de hospedeiro para VM x86 com repasse. https://cdn-reichelt.de/documents/datenblatt/E910/QNAP_TS-932PX-4G_DB-EN.pdf
- **NÃO VERIFICADO.** Se a CAMP ainda tem o Mac Pro 5,1 funcionando. **DEDUÇÃO:** os Xeon desse modelo têm VT-d e ele tem slots PCIe; seria um hospedeiro candidato. Confirmar antes de contar com ele.
- **DEDUÇÃO.** Notebooks parados não têm slot. Só serviriam com ExpressCard, o que é tema do relatório 29.

## O que isso muda para a CAMP

**Ordem sugerida.** Não começar por aqui. Primeiro o XP no iMac (`docs/pt-BR/kit-xp-imac.md`). A VM entra em dois casos:
- o iMac (TI) funcionar e a CAMP quiser uma estação definitiva em hardware atual, com cópia de segurança fácil do sistema inteiro; ou
- o iMac falhar e for preciso tirar a dúvida "Windows 2000 de fábrica + TI" antes de culpar o scanner.

**Primeiro teste barato (30 min, sem comprar nada):** no PC candidato, entrar na BIOS e ver se existe a opção VT-d (Intel) ou AMD-Vi/IOMMU, e se há slot PCI ou PCIe livre. Sem isso, a ideia morre aqui.

**Passo a passo resumido (Proxmox).** Todos os passos são do lado do PC; nada grava no scanner.
1. BIOS: ligar VT-d/AMD-Vi. Instalar o Proxmox VE (grátis) no PC.
2. Em Intel, pôr `intel_iommu=on` na linha do kernel. Reiniciar. Conferir com `dmesg | grep -i -e DMAR -e IOMMU` e listar os grupos IOMMU (`find /sys/kernel/iommu_groups/ -type l`).
3. Achar a placa com `lspci -nn` (TI = `104c:xxxx`). Prender a placa ao `vfio-pci` no boot (`options vfio-pci ids=104c:xxxx` em `/etc/modprobe.d/`, mais `softdep firewire_ohci pre: vfio-pci`), rodar `update-initramfs -u`, reiniciar. Conferir "Kernel driver in use: vfio-pci".
4. Transformar os CDs HP80_CD1/CD2 em ISO (no Mac ou Linux). Guardar as ISOs no QNAP. Não publicar.
5. Criar a VM: tipo `w2k`, máquina i440fx, SeaBIOS, 1 CPU, disco **IDE** do tamanho do disco original ou maior, sem rede. Restaurar pelos CDs. Cuidados com a partição `D:\Images`: ver relatório 31 e o documento HP c00700927 (relatório 21).
6. Se o hospedeiro ficar com um núcleo em 100%: trocar o HAL para "ACPI PC".
7. **Snapshot "limpo"** antes de qualquer driver.
8. Adicionar a placa como `hostpci0` (sem a opção PCIe, pois é i440fx). Ligar a VM. O Windows deve achar o controlador 1394 OHCI. Snapshot.
9. Ligar o scanner, esperar o painel, ligar o cabo. Seguir o roteiro do relatório 03 (qual nó tem o erro, `devcon stack`, ordem de ligar). Um snapshot por tentativa; voltar ao limpo entre pacotes de driver diferentes.
10. **Teste cruzado:** desligar a VM, soltar a placa do `vfio-pci`, carregar `firewire_ohci` + `firewire_sbp2` no hospedeiro e ver no `dmesg` se o scanner faz login. Mesma placa, mesmo cabo, outra pilha.

**Como ler o resultado.**
- Windows 2000 + TI faz login e o VIA não: o VIA (ou o PC antigo) é a causa. Estação definitiva com chip TI, em VM ou PC físico.
- Falha no Windows e no Linux, na mesma placa TI: parar de mexer no computador. Ir para o lado do scanner (IMDB/J21, interrupção), como prevê `analysis/links/03`.
- Funciona no Linux e falha no Windows: problema de driver/pilha do Windows. Seguir os relatórios 03, 34 e 35.

**Riscos.** Licença do Windows 2000 da HP ligada ao PC do painel (DEDUÇÃO: uso só para teste interno). Tempo de configuração alto para um teste que um PC físico com placa TI também faz. Nenhum risco ao scanner além dos que já existem em qualquer PC.

## Fontes

- Level1Techs, placa TI TSB82AA2 no Proxmox (2024): https://forum.level1techs.com/t/pci-e-firewire-card-passthrough-to-macos-vm-in-proxmox/218195
- Unraid, FireWire TI da placa-mãe repassado, conflito de INTx (2017): https://forums.unraid.net/topic/55917-onboard-firewire-1394-passthrough/
- Reddit r/Proxmox, FireWire e câmera DV (não aberto): https://www.reddit.com/r/Proxmox/comments/1bpxay5/firewire_card_dv_camera_passthrough_in_a_proxmox/
- Proxmox, opções de VM (tipos w2k/wxp): https://pve.proxmox.com/wiki/Qemu/KVM_Virtual_Machines
- Proxmox, Windows 2000 com CPU em 100% e troca de HAL: https://forum.proxmox.com/threads/solved-windows-2000-100-cpu-acpi-acpi-multiprocessor-hal-after-registry-edit.11646/
- Proxmox, XP com placa de vídeo repassada no PVE 9.2 (2026): https://forum.proxmox.com/threads/windows-xp-with-a-working-passed-through-gpu-on-pve-9-2-%E2%80%94-and-the-two-pci-bridge-devices-you-have-to-strip-to-get-there.186042/
- Proxmox, XP e repasse PCIe, sem desfecho (2023): https://forum.proxmox.com/threads/winxp-pcie-passthrough.132596/
- Microsoft, DDA (aparelhos e convidados aceitos): https://learn.microsoft.com/en-us/windows-server/virtualization/hyper-v/plan/plan-for-deploying-devices-using-discrete-device-assignment
- VirtualBox 6.1, remoção do repasse de PCI: https://www.virtualbox.org/wiki/Changelog-6.1
- Broadcom, requisitos do VMDirectPath I/O: https://knowledge.broadcom.com/external/article/312208/vsphere-vmdirectpath-io-and-dynamic-dire.html
- QNAP TS-932PX, ficha técnica: https://cdn-reichelt.de/documents/datenblatt/E910/QNAP_TS-932PX-4G_DB-EN.pdf
- HP Community, Código 10 no PC original com Windows 2000: https://h30434.www3.hp.com/t5/DesignJet-Large-Format-Printers-Digital-Press/Problem-with-DesignJet-815MFD-Scanner-4200-Device-Recognized/m-p/9241764
- Repositório: `/home/claude/repo/analysis/links/03-firewire-imdb-sbp2.md`, `/home/claude/repo/research/psu/10-firewire-and-supply-noise.md`, `/home/claude/repo/docs/pt-BR/hp815mfp-atualizacoes-2026-12-05.md`, `/home/claude/repo/docs/pt-BR/kit-xp-imac.md`
- Relatórios desta pasta: 01 (CDs de recuperação e VM, Kiran), 03 (roteiro do Código 10), 21 (documentos HP do painel)
