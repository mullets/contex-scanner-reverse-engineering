# 7 — Drivers e softwares Océ (Canon) para scanners de grande formato FireWire de origem Contex

Pesquisa somente leitura, 15/12/2026. Nada foi baixado nem executado.
Contexto: Contex GB67M = HP Designjet 815mfp (internamente um Chroma Tx40), ligado por FireWire/SBP-2. No XP dá Code 10, e o sbp2port nunca faz o login. O INF da Contex traz `SBP2\Oce_____&Scanner_________&CmdSetId104d8`.

---

## A. FATOS (com URL)

### A1. A ID SBP-2 da Océ está no ctxwia.inf da Contex e da Global Scanning (inclusive em versões novas)
- **Contex**, "Océ Scanner (1394)": driver 4.4.0.49877, de 02/01/2013, arquivo `ctxwia.inf`, Win 7/8/8.1/10/11 x86/x64. Hardware ID: `SBP2\OCE_____&SCANNER_________&CMDSETID104D8`. A mesma entrada tem a variante USB `USB\VID_0CEF&PID_0054`.
  https://treexy.com/products/driver-fusion/database/imaging-and-cameras/contex/oce-scanner/
- **Contex**, "1394 Scanner": mesmo pacote 4.4.0.49877 com `ctxwia.inf` e ID `SBP2\CONTEX__&SCANNER_00______&CMDSETID104D8`.
  https://treexy.com/products/driver-fusion/database/imaging-and-cameras/contex/1394-scanner/
- **Global Scanning** (a sucessora da Contex), "Océ Scanner (1394)": versão 5.7.3.0, de 09/07/2021, `ctxwia.inf`, com a mesma ID SBP2 da Océ.
  https://treexy.com/products/driver-fusion/database/imaging-and-cameras/global-scanning/oce-scanner/
- Os dois IDs têm o mesmo CmdSetId 104d8, que é o conjunto de comandos SCSI de scanner. Só mudam o fornecedor e o modelo na ROM de configuração.

### A2. Documentação Océ da linha CS40xx (Contex OEM com FireWire + SCSI)
- No **Installation Manual do Océ CS40xx**, a FireWire exige Win ME, 2000 ou XP e *"is not supported on Windows NT, Windows 98 / 98SE"*. A ordem de instalação é esta:
  1. Instalar o **Océ Scanner Agent** (CD Scanner Maintenance Kit). O manual diz que é "essential" fazer isso *antes* de ligar o scanner.
  2. Verificar no Gerenciador de Dispositivos se há um "FireWire host controller (IEEE)". Se não houver, instalar uma placa PCI.
  3. Ligar o cabo.
  4. Seguir o assistente "New Hardware Found", conforme o WIDEsystem TOOLS User's Guide.

  Para "Unknown device", o manual manda conferir se a porta está habilitada, desligar o cabo, o scanner e o PC, religar e repetir a instalação. **Não recomenda placa nem chipset**: diz só que a placa e o cabo FireWire vêm com o scanner.
  https://manualmachine.com/oce/cs40/22486583-installation-manual
- O sumário do CS40xx no manualslib tem "Firewire Installation" (p. 24), "Connect the Scanner with the Firewire Cable" (p. 24) e "Unknown Device Message" (p. 27). Não cita chipset nem versão de Windows.
  https://www.manualslib.com/manual/571246/Oce-Cs40xx.html
- O **CS4040/CS4050** (geração anterior) usa só SCSI ("Dual Ultrafast SCSI"), sem FireWire.
  https://manualmachine.com/oce/cs4050/22486518-installation-manual
- No **Océ Scanner Maintenance Kit / Scanner Agent** (Ed. 2.0, ©2003), o Agent *"contains the drivers necessary to run your scanner"*. O manual descreve as funções "Refresh Scanner List" e "Rescan Hardware Bus(es)" para os barramentos SCSI, USB e FireWire (só Win2000/XP), além de um modo "Programming Mode. Firmware may be downloaded" com firmware.exe. Os requisitos citam o EZ-SCUSI. Não há nenhuma seção de diagnóstico de FireWire.
  https://manualmachine.com/oce/scannermaintenancekit/20693088-user-manual
- Nos manuais dos **CS4236/CS4300** ("Problems related to scanner installation"), o "Unknown device" com ícone amarelo aparece se o scanner for ligado antes do Agent. A solução é remover o dispositivo no Gerenciador, desligar tudo e instalar o Agent. Se o Agent estiver desatualizado para o modelo, basta instalar uma versão nova. Esses modelos são USB, e o Agent suporta Win2000/2003/XP/Vista 32. Code 10 não é mencionado.
  https://www.manualslib.com/manual/892498/Oce-Cs4236.html?page=83 · https://www.manualslib.com/manual/1053192/Oce-Cs4300.html?page=110 · https://www.manualslib.com/manual/892498/Oce-Cs4236.html?page=64

### A3. Linha "de sistema" (TC4, TCS400/500, TDS450, TDS600 etc.): scanner preso ao controlador
- A especificação do **TC4** diz "Interface: FireWire". O controlador é o "Océ Power Logic", com Windows XP Embedded, 1 GB de RAM e Ethernet. A ficha não traz CPU nem placa 1394.
  https://www.manualslib.com/manual/630117/Oce-Tc4.html?page=136 · https://www.manualslib.com/manual/630117/Oce-Tc4.html?page=137
- O **TDS450** tem "Interface Firewire" na especificação do scanner (p. 302). O controlador Power Logic é um *"PC platform running Windows XP embedded"* (p. 28). O manual cita um "Océ TDS-TCS connectivity manual", que não encontrei on-line.
  https://files.lfpp.csa.canon.com/media/Assets/PDFs/TSS/external/TDS450/Documentation/OceTDS450_UserManual_gb_v1_m56577569830547021.pdf
- A **Canon** não publica driver avulso para esses scanners. Na página de downloads do TC4 só há patches de segurança do controlador, versões 1.0.2 a 1.9:
  https://downloads.cpp.canon/ProductDownloads/Index/955
  A do TDS600 Productive scanner está vazia: https://downloads.cpp.canon/ProductDownloads/Index/968
  No canon.jp, o TC4 só tem Account Console 2.7.4 e Power Logic Remote 1.9: https://canon.jp/support/software/os/select?pr=5402&os=1
- **Relatos de usuários, todos sem solução:**
  - TDS450 com Windows XP Home num PC novo: o scanner não aparece no Windows pela FireWire, e o Océ System Control mostra só "local host". A Canon respondeu que não dá suporte direto a Océ. Outro usuário disse que, sem o disco de recarga e o controlador próprio, o scanner é "DOA".
    https://community.usa.canon.com/t5/Production-Printing/Oc%C3%A9-TDS450-How-to-set-up-on-Windows-XP/m-p/523052 · https://community.usa.canon.com/t5/Production-Printing/OC%C3%A9-TDS-450/m-p/522205
  - TCS500/TC4 por FireWire: *"windows did found it but has no drivers and cant find them"*. O usuário pergunta se dá para usar o TC4 sem o controlador embarcado. Ninguém respondeu.
    https://www.copytechnet.com/forum/technical-forums/copier-technical-discussion/canon-aa/158769-tcs500-connection
  - TDS450 parado em "Connecting to controller" (controlador Optiplex 740). Trocar cabo e porta FireWire não resolveu, e o tópico ficou [Dead].
    https://www.copytechnet.com/forum/technical-forums/copier-technical-discussion/other-copier-brands/116858-oce-tds-450-scanner
  - TCS500 com controlador Dell montado pelo usuário, também em "connecting to controller", sem solução.
    https://community.usa.canon.com/t5/General-Discussion/tcs500-scanner/m-p/299100
  - CS4136: o Océ Copy Easy 8.9 não é compatível com Win 7 64 bits, e a Canon não ajudou.
    https://community.usa.canon.com/t5/Scanners/OCE-CS4136-PROGRAMM/m-p/575095

### A4. Relato direto sobre o HP 815mfp (próximo do nosso caso)
- O WIDEsystem "does not actually contain drivers for the scanner". A placa FireWire migrou para outra máquina com os drivers instalados corretamente, mas o scanner não foi detectado. O **SBP2port.sys** deu tela azul "100% of the time" no XP, no Vista e no 7, em 32 e 64 bits. A Contex disse que o driver do "Crystal Tx 40" funciona, mas o autor diz que não. Por acaso, o scanner funcionou uma vez num HD antigo com Vista. O autor ofereceu US$ 100 por um driver. Ninguém respondeu.
  https://www.copytechnet.com/forum/technical-forums/fax-printer-technical-discussion/hp/99935-hp-815mfp

### A5. Contexto Contex (fabricante original)
- O Chroma Tx foi lançado em 18/03/2002 como um dos primeiros scanners de grande formato com FireWire IEEE 1394a + SCSI, para Win 98/98SE/ME/NT4/2000/XP. O release não cita Océ nem HP.
  https://whattheythink.com/news/15151-contex-introduces-new-firewire-enabled-chroma-tx-color
- O "Contex Wide Format Scanners 2004 – Technical Overview" diz que a Contex fornece a placa FireWire junto com o scanner. A FireWire funciona com "Windows ME, 2000, XP", e os drivers ficam no CD WIDEsystem Tools. O documento não cita chipset.
  https://manualzilla.com/doc/7248761/technical-overview
- Na lista de versões antigas do WIDEsystem, a 5.0.1 aparece como "Final XP Edition". Não abri as notas de versão em PDF.
  https://contex.com/support/software-widesystem-older

### A6. O que NÃO encontrei
- Nenhum pacote chamado "Océ scanner driver 1394" com notas de versão ou known issues.
- Nenhuma recomendação Océ de placa ou chipset (TI, VIA ou NEC) para FireWire.
- Nenhuma chave de registro e nenhum relato de Code 10 em produto Océ.
- Nenhum manual de serviço Océ com diagnóstico de FireWire/SBP-2 acessível. No Scribd há o "Tds Tcs CM" (Océ TDS300 User, 278 p.), que exige login e não li: https://www.scribd.com/document/688613252/tds-tcs-cm
- As buscas em holandês, alemão e francês não trouxeram nada específico.
- Não foi possível ler o manualshive (CS40xx e TCS400), bloqueado por anti-bot.

---

## B. DEDUÇÕES (não verificadas)
1. Como a ID `SBP2\OCE_____&SCANNER_________&CMDSETID104D8` aparece no ctxwia.inf, a Océ não tinha pilha FireWire própria para os Contex OEM: usava o mesmo driver WIA/SBP-2 da Contex, apenas com outro Vendor/Model na Config ROM. Logo, procurar um "driver Océ" não deve trazer um protocolo diferente. A diferença está na Config ROM do scanner, não no host.
2. Os TC4, TCS e TDS foram feitos para falar só com o controlador Power Logic (XP Embedded) e não aparecem em PCs comuns, segundo os relatos. Isso sugere que o software do controlador (Image Logic/Scan Logic) carrega o driver de scanner na imagem do sistema, provavelmente o mesmo Contex SBP-2. Uma imagem de recuperação desse controlador, se aparecer, seria a fonte de um pacote XP de 32 bits validado com o hardware, incluindo o modelo de placa 1394 usado. Isso seria útil para comparar com o caso do 815mfp.
3. O relato do 815mfp (tela azul com SBP2port em várias versões do Windows) e o nosso (Code 10 e login que nunca acontece) apontam no mesmo sentido: o problema fica entre o sbp2port da Microsoft e a resposta do scanner ao login/ORB. Não parece ser falta de INF. A documentação Océ não traz pistas para isso. Ela só manda instalar o Agent antes de ligar o scanner, porque o Agent instala o INF/WIA e evita o "Unknown device". Isso não muda o login SBP-2.
4. A ordem que a Océ exige ("Agent antes de ligar o scanner") pode ser relevante se a instalação anterior do dispositivo tiver deixado o Windows associado a um INF errado. A correção documentada é remover o dispositivo no Gerenciador, desligar tudo e reinstalar. Antes de propor isso como teste, conferir no registro do repositório se já foi feito.
5. O CS40xx (Contex com FireWire + SCSI, Win ME/2000/XP) é o parente Océ mais próximo do Chroma Tx40. Se alguém tiver o CD Scanner Maintenance Kit/WIDEsystem TOOLS da Océ de 2003–2005, as versões antigas do driver SBP-2 para XP estariam nele.
