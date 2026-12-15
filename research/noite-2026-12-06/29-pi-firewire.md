# 29 — Um computador pequeno com Linux e FireWire como "servidor de digitalização"

Tema: Raspberry Pi 5/CM4 com PCIe, PC antigo pequeno ou ThinkPad com FireWire, ligado ao scanner e servindo a rede. Viabilidade, placas TI no Brasil, custo, software.
Data: madrugada de 6/dez/2026. Só leitura e pesquisa.
Não repito o relatório 04 (protocolo ICD da Contex, `firewire-sbp2` → `/dev/sgN`, `sg3_utils`, Open.NEXT) nem o 27 (VIA VT6306).

Rótulos: **FATO** = lido na fonte citada. **DEDUÇÃO** = conclusão minha. **IDEIA** = caminho não provado, com o primeiro teste barato. **NÃO VERIFICADO** = não conferido.

---

## Resumo

1. Dá para ter FireWire num Raspberry Pi 5: Jeff Geerling fez em 2026 com uma placa Mini PCIe de chip TI. Mas precisa **recompilar o kernel**, e ele só testou uma filmadora (vídeo), **nada SBP-2**.
2. Para a CAMP, o Pi é o caminho mais trabalhoso. Um **PC usado com slot PCIe + placa TI** (ou um ThinkPad T61/X61 com FireWire embutido) roda Debian/Ubuntu comum, sem recompilar nada.
3. Placas com chip TI XIO2213 são vendidas no Mercado Livre por cerca de **R$ 520–550** (anúncios vistos em 6/dez).
4. Tudo depende de um teste que ainda não foi feito: **o Linux consegue fazer login SBP-2 no scanner?** Esse teste custa zero no iMac branco com um pendrive Linux.
5. IDEIA nova: o servidor Linux pode **repassar o scanner pela rede como iSCSI** para um Windows. O lado Linux aceita scanner (FATO, código do kernel); o lado Windows e o WIDEsystem: NÃO VERIFICADO.

---

## Achados

### A. Raspberry Pi 5 com FireWire

- **FATO.** Jeff Geerling ligou uma filmadora Canon GL1 a um **Raspberry Pi 5** usando um HAT Mini PCIe (GeeekPi) e o adaptador **StarTech Mini PCIe FireWire**. O `lspci` mostra chip **TI XIO2213A/B**. Fonte: https://jeffgeerling.com/blog/2026/firewire-on-a-raspberry-pi
- **FATO.** Passos que ele precisou: recompilar o kernel com `CONFIG_FIREWIRE` e `CONFIG_FIREWIRE_OHCI`; em `config.txt`, `dtparam=pciex1` e `dtoverlay=pcie-32bit-dma`; em `cmdline.txt`, `pcie_aspm=off`. Motivo do overlay: o XIO2213 e o VIA VT6315 não fazem acesso de 64 bits. Mesma fonte.
- **FATO.** Ele só testou vídeo DV (`dvgrab`). Não testou disco nem outro aparelho SBP-2. Mesma fonte.
- **FATO.** O kernel padrão do Raspberry Pi OS não traz FireWire. Conferi o `bcm2712_defconfig` (Pi 5) e o `bcm2711_defconfig` (Pi 4/CM4) no ramo `rpi-6.12.y`: não há nenhuma linha `CONFIG_FIREWIRE`. Fonte: https://github.com/raspberrypi/linux/blob/rpi-6.12.y/arch/arm64/configs/bcm2712_defconfig
- **FATO.** Na base de placas PCIe do Geerling:
  - StarTech Mini PCIe FireWire: "funciona" no Pi 5, com os ajustes acima. https://pipci.jeffgeerling.com/cards_other/startech-mini-pcie-firewire.html
  - VIA VT6307L + ponte ASM1083: "em teste" no CM4; um usuário capturou vídeo, com quadros perdidos e falha ao iniciar a câmera logo após o boot. https://pipci.jeffgeerling.com/cards_other/via-firewire-iim-vt6307l.html
  - Lenovo BA7902 (VIA VT6315): **não funciona**, `firewire_ohci` falha com erro -12. https://pipci.jeffgeerling.com/cards_adapter/lenovo-ba7902-2-port-firewire-400.html
  - Vantec UGT-FW210: **não funciona** (driver não carregou nem com kernel recompilado). https://pipci.jeffgeerling.com/cards_other/vantec-ugt-fw210.html
- **FATO.** A Hackaday repercutiu o artigo e lembrou que o FireWire sai do Linux por volta de 2029. https://hackaday.com/2026/03/27/using-firewire-on-a-raspberry-pi-before-linux-drops-support/ (o relatório 04 já cita o compromisso do mantenedor até 2029).
- **DEDUÇÃO.** No Pi, só o caminho "chip TI + Pi 5" tem prova. CM4 e chips VIA são loteria. E o login SBP-2 (tráfego assíncrono, que usa DMA de outro jeito que o vídeo) nunca foi provado no Pi.
- **DEDUÇÃO.** As placas TI vendidas no Brasil são PCIe x1 de tamanho normal. No Pi 5 elas exigem um HAT com slot PCIe x1, e o HAT Mini PCIe usado pelo Geerling pede a placa Mini PCIe da StarTech. Disponibilidade desses dois itens no Brasil: NÃO VERIFICADO.

### B. PC usado ou ThinkPad: o caminho comum

- **FATO.** ThinkPad X61 e T61 têm FireWire embutido com chip **Ricoh R5C832** (controlador OHCI). Fontes: https://wiki.gentoo.org/wiki/Lenovo_ThinkPad_X61 ; relatório de hardware de um T61 em https://smolt.mythtv.org/client/show_all/pub_6c5a1e2b-8ed5-4d96-a4a1-2e69180cad9f
- **FATO.** A porta desses ThinkPads é de 4 pinos (sem alimentação). Um usuário de T61p conta que a porta não aparecia no Gerenciador de Dispositivos (caso isolado). https://forum.thinkpads.com/viewtopic.php?t=92537
- **DEDUÇÃO.** O scanner tem fonte própria, então a porta de 4 pinos basta. Precisa de cabo 4 pinos ↔ 6 pinos.
- **FATO.** Mercado Livre, anúncios vistos em 6/dez/2026 (só o trecho da busca; a página bloqueou leitura completa):
  - "Placa Pci-e Firewire 800 1394a 1394b Texas Ti Xio2213": https://www.mercadolivre.com.br/placa-pcie-firewire-800-1394a-1394b-texas-ti-xio2213/up/MLBU1205948251
  - "Pcie X1 A Firewire 800 1394b De 3 Portas" (descrição cita **TI XIO2213AZAY**): https://www.mercadolivre.com.br/pcie-x1-a-firewire-800-1394b-de-3-portas-sac1/up/MLBU4163368594
  - "Placa Pci-e 800/400 Firewire Ieee 1394 Texas Instruments", **R$ 549** (R$ 521,55 com desconto): https://www.mercadolivre.com.br/pci-e-to-1394-firewire-cardpci-ex1-to-ieee-1394-3-port-fire/p/MLB2035692917
  - "Placa Firewire Ieee 1394a 4 Portas Pcie X1 Texas Instruments": https://www.mercadolivre.com.br/placa-firewire-ieee-1394a-4-portas-pcie-x1-texas-instruments/up/MLBU752788122
  - Placa "Nodare 4 portas" 1394a por **R$ 185**, chip **não informado**: https://lista.mercadolivre.com.br/placa-firewire-1394
- **DEDUÇÃO.** Placas baratas sem chip informado costumam ser VIA. Para a CAMP, só comprar se o anúncio disser **TI/Texas** e, de preferência, mostrar foto do chip. Ao receber, conferir: `lspci -nn` deve mostrar fabricante **104c** (TI).
- **DEDUÇÃO.** Num PC x86 com Debian ou Ubuntu, os módulos `firewire-ohci` e `firewire-sbp2` vêm prontos (é o padrão dessas distribuições). Conferir com `modinfo firewire-sbp2` antes de tudo. NÃO VERIFICADO nesta pesquisa.
- **DEDUÇÃO.** O iMac branco (chip TI) é, ele próprio, um "servidor" possível: Linux instalado num disco externo ou no próprio iMac. Custo zero de compra.

### C. Software no servidor: duas formas

1. **Programa próprio no Linux** (relatório 04): Python + `/dev/sgN`, salva TIFF no QNAP, interface web simples para quem opera. Funciona igual no Pi e no PC.
2. **IDEIA: ponte iSCSI para o Windows.**
   - **FATO.** O alvo SCSI do kernel Linux (LIO), no modo de repasse `pscsi`, trata disco de um jeito e **qualquer outro tipo** (scanner incluído) pela função `pscsi_create_type_nondisk`. Fonte: `drivers/target/target_core_pscsi.c`, https://raw.githubusercontent.com/torvalds/linux/master/drivers/target/target_core_pscsi.c (lido em 6/dez/2026).
   - **FATO.** Já houve quem exportasse um scanner SCSI antigo (Canon FS4000US) como alvo iSCSI e conseguisse usar. https://hackaday.com/2024/05/12/answering-all-your-iscsi-scanner-questions/ (o repositório já anotou isso em `research/projetos-abertos/hackaday.md`).
   - **FATO.** O WIDEsystem tem modo SCSI (repositório, `research/equivalentes-erros/03-alemao.md`, citado no relatório 05).
   - **DEDUÇÃO.** No Windows o scanner apareceria como aparelho **SCSI**, não SBP-2. Isso tira do caminho o `sbp2port.sys` e o controlador VIA, que são os suspeitos do Code 10. O WIDEsystem rodaria num PC Windows qualquer da rede.
   - **NÃO VERIFICADO.** (a) Se o iniciador iSCSI da Microsoft mostra um aparelho tipo 6 (scanner); (b) se o INF da Contex/HP tem IDs `SCSI\...` além dos `SBP2\...`; (c) se o WIDEsystem da HP aceita esse caminho. (d) O kernel do Raspberry Pi OS também não traz o LIO (nenhuma linha `TARGET_CORE` no defconfig); no Pi seria mais uma recompilação.
   - Primeiro teste barato: depois que o login SBP-2 funcionar no Linux, instalar `targetcli`, criar um backstore `pscsi` apontando para o scanner e conectar o iniciador iSCSI de um Windows. Ver se o Gerenciador de Dispositivos mostra um scanner e quais IDs de hardware ele tem. Nenhum comando é mandado ao scanner além do que o Windows mandar.
3. **Máquina virtual com Windows XP**: é o tema 30. Observação: num Pi (ARM) não dá para repassar a placa a um Windows x86; só num PC x86.

### D. Custo estimado (DEDUÇÃO, com preços vistos ou a conferir)

| Opção | Itens | Custo |
|---|---|---|
| iMac branco com Linux | pendrive | ~zero |
| PC usado com slot PCIe + placa TI | PC usado (a cotar) + placa TI R$ 520–550 + cabo 6↔6 | placa: FATO; PC: a cotar |
| ThinkPad T61/X61 usado | notebook (a cotar) + cabo 4↔6 | a cotar |
| Raspberry Pi 5 | Pi 5 + fonte + cartão + HAT PCIe + placa FireWire compatível + horas de recompilação | a cotar; maior risco |

---

## O que isso muda para a CAMP

1. **Não comprar nada ainda.** Primeiro, no iMac branco, dar boot num Linux live (Ubuntu) e ver se o scanner faz login: `dmesg`, `lsscsi -g`, `sg_inq` (Bloco 6 do roteiro, relatório 04). Se falhar no chip TI do iMac, o servidor Linux não tem futuro com este scanner.
2. **Se o login funcionar:** o servidor mais simples é um PC usado com slot PCIe + placa **TI** (exigir "Texas"/XIO2213 no anúncio; conferir `104c` no `lspci -nn`). Ou o próprio iMac rodando Linux. Deixar o Raspberry Pi para depois.
3. **Testar a ponte iSCSI** nesse servidor antes de escrever qualquer programa: se o WIDEsystem enxergar o scanner pela rede, a CAMP volta a digitalizar sem depender de chip FireWire em Windows.
4. **Se a ponte falhar:** seguir com o programa próprio (relatório 04), que grava direto no QNAP e entra no fluxo do CAMP Vision.
5. **Prazo:** o FireWire tende a sair do Linux por volta de 2029. Guardar um pendrive/imagem com a versão de Linux que funcionar.

---

## Fontes

- Jeff Geerling, "Using FireWire on a Raspberry Pi" (2026): https://jeffgeerling.com/blog/2026/firewire-on-a-raspberry-pi
- Base de placas PCIe para Pi (StarTech Mini PCIe, VIA VT6307L, Lenovo BA7902, Vantec UGT-FW210): https://pipci.jeffgeerling.com
- Hackaday, 27/mar/2026: https://hackaday.com/2026/03/27/using-firewire-on-a-raspberry-pi-before-linux-drops-support/
- Raspberry Pi, `bcm2712_defconfig` (rpi-6.12.y): https://github.com/raspberrypi/linux/blob/rpi-6.12.y/arch/arm64/configs/bcm2712_defconfig
- Linux, `target_core_pscsi.c`: https://raw.githubusercontent.com/torvalds/linux/master/drivers/target/target_core_pscsi.c
- Hackaday, scanner por iSCSI (2024): https://hackaday.com/2024/05/12/answering-all-your-iscsi-scanner-questions/
- Gentoo Wiki, ThinkPad X61: https://wiki.gentoo.org/wiki/Lenovo_ThinkPad_X61
- Smolt, ThinkPad T61: https://smolt.mythtv.org/client/show_all/pub_6c5a1e2b-8ed5-4d96-a4a1-2e69180cad9f
- Fórum ThinkPads, T61p: https://forum.thinkpads.com/viewtopic.php?t=92537
- Mercado Livre (anúncios listados na seção B, vistos em 6/dez/2026, só trechos de busca)
- Internas: relatórios 03, 04, 05 e 27 desta pasta; `research/projetos-abertos/hackaday.md`; `docs/pt-BR/sem-firewire.md`

## Atualização 14/dez/2026 23h20 — placas FireWire sem VIA à venda no Brasil (Mercado Livre, vendedores no Brasil)
- **Syba SD-PEX30009** (PCIe x1, 2× 1394b + 1× 1394a, **chipset Texas Instruments** pela descrição), R$ 789,86, vendedor FANTASTECH: https://www.mercadolivre.com.br/placa-firewire-low-profile-pcie-1394a394b-texas-instruments/p/MLB29295196
- "Placa Pci-e 800/400 Firewire Ieee 1394 Texas Instruments", R$ 549, vendedor ESTÚDIO AZULÃO (título diz Texas; descrição não cita o chip): https://www.mercadolivre.com.br/placa-pci-e-800400-firewire-ieee-1394-texas-instruments/p/MLB2081776423 — pedir foto do chip antes.
- **EVITAR (são VIA, apesar do título):** "Placa Firewire 800 Placa Pci-e 1394b E 1394a" R$ 298 (Fovore; descrição: "Chip VIA"); "Placa Firewire 400 Ieee 1394a Pci-e - 4 Portas" R$ 207 (CCA_NETWORK; "Chipset VIA"); "Firewire 1394 Pci-e, Chipset Via" R$ 195; Nodare R$ 189 (chip não informado). As de ~R$ 60–150 são importadas da China.
- Não apareceu placa **PCI (convencional)** com chip TI de vendedor no Brasil; as TI à venda são todas PCIe x1.
- Ao receber: Gerenciador de Dispositivos → controlador 1394 deve dizer "Texas Instruments" (ID PCI VEN_104C).
- **Ressalva (registro, linhas 17/267/320):** o XP no iMac, com FireWire Lucent/Agere (não VIA), também deu Código 10. Uma placa TI tira o VIA da lista, mas pode não resolver sozinha.
