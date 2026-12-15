# Agente 3 — Contex GB67M / HP 815mfp (FireWire/SBP-2) no Windows 7, Vista, 8 e 10

Pesquisa feita somente por leitura em 2026-12-15. Nenhum arquivo foi baixado ou executado.

---

## FATOS (com URL)

### F1. Há um passo a passo de instalação do 815mfp/4200 no Windows 7 64-bit que funcionou
URL: https://www.copytechnet.com/forum/technical-forums/fax-printer-technical-discussion/hp/99971-how-to-install-an-hp4200-815mfp-scanner-on-windows-7
- Autor: pgodfrey, técnico. Data: 06/08/2015. Título: "How to install an HP4200/815mfp scanner on Windows 7"; o texto diz "Windows 7 (64-bit)".
- Software: "WIDEsystem Installer -- Version 3.9.1 Build 38072", baixado na página Contex CHROMA G600 / Spectra 600e (support.contex.com/Default.aspx?ID=11122, link antigo).
- Passos:
  1. Instalar o WIDEsystem.
  2. No Gerenciador de Dispositivos, o aparelho aparece como **"Contex hp815mfp IEEE 1394 SBP2 Device"**.
  3. Update Driver → Browse my computer → **Let me pick from a list** → **Imaging devices** → fabricante **"Contex A/S"** → modelo **"HP Scanner (1394)"**.
  4. Aceitar os avisos "Installing this device driver is not recommended" e "Install this driver software anyway".
  5. "If you open WIDEsystem, you should see your scanner is installed."
- O passo a passo **não** troca a pilha 1394 pela legada nem cita o Nextimage. Há um PDF com imagens anexado no post ("HP 815mfp Windows 7.pdf"), que não foi baixado.

### F2. O driver "HP Scanner (1394)" da Contex existe em x86 e x64
- treexy (Contex HP Scanner): https://treexy.com/products/driver-fusion/database/imaging-and-cameras/contex/hp-scanner/
  - "HP Scanner (1394)": versão **4.4.0.49877**, de 02/01/2013, INF **ctxwia.inf**, listado para Windows 7, 8, 8.1, 10 e 11 em x64 e x86.
  - Hardware ID: `SBP2\HP______&SCANNER_________&CMDSETID104D8`. A mesma página traz o par USB `USB\VID_0CEF&PID_0053`.
- O mesmo ctxwia.inf 4.4.0.49877 traz outras entradas SBP-2 genéricas:
  - `SBP2\CONTEX__&SCANNER_00______&CMDSETID104D8` ("1394 Scanner"): https://treexy.com/products/driver-fusion/database/imaging-and-cameras/contex/1394-scanner/ e https://www.drivermax.com/Contex-1394-Scanner-Contex-A-S-SBP2-Contex-Scanner-00-CmdSetId104d8-4_4_0_49877-2013-01-02-4787076-driver.htm
  - `SBP2\CONTEX__&SCANNER_________&CMDSETID104D8` ("Scanner (1394)"): https://treexy.com/products/driver-fusion/database/imaging-and-cameras/contex/scanner
  - `SBP2\WFS_____&Scanner_________&CmdSetId104d8` ("Wide Format Scanner 1394"): https://www.drivermax.com/Wide-Format-Scanner-1394-Contex-A-S-SBP2-WFS-Scanner-CmdSetId104d8-4_4_0_49877-2013-01-02-4798898-driver.htm
- O DriverMax diz que o pacote é "digitally signed by Contex A/S".
- Nenhuma dessas páginas lista um ID com "hp815mfp".

### F3. Um relato do 815mfp com SBP2port.sys falhando no XP, Vista e 7
URL: https://www.copytechnet.com/forum/technical-forums/fax-printer-technical-discussion/hp/99935-hp-815mfp
- O post não tem data. O autor tinha o 815mfp com o PC original em Windows 2000.
- Ele afirma que "The software provided by Contex (Driver Download (WIDEsystem)) does not actually contain drivers for the scanner".
- Ele testou SBP2port.sys no XP, no Vista e no 7, em 32 e 64 bits: "does not work. It crashes 100% of the time".
- A Contex sugeriu o driver do **Crystal Tx40**; segundo ele, não funcionou.
- Ele conseguiu fazer o scanner funcionar "por acaso" com um HD antigo que tinha **Windows Vista**, mas não numa instalação nova.

### F4. Threads da HP sem solução
- Designjet 4200 no XP; funcionário da HP: "there are no drivers"; sugere procurar a Contex para obter a licença do software (2016): https://h30434.www3.hp.com/t5/DesignJet-Large-Format-Printers-Digital-Press/Designjet-4200-wide-format-scanner-drivers/m-p/5486163
- Designjet 4200 no Vista 64-bit, ago/2023, sem resposta útil: https://h30434.www3.hp.com/t5/DesignJet-Large-Format-Printers-Digital-Press/HP-Designjet-4200-Scanner-Driver/m-p/8825794
- Designjet 4500 com terminal XP, 2021. Um participante afirma que o driver XP do 4200 "never worked on Windows 7". **Isso contradiz F1.** https://h30434.www3.hp.com/t5/DesignJet-Large-Format-Printers-Digital-Press/HP-Designjet-4500-Scanner-Upgrade-terminal-to-Windows-10/m-p/8064467
- 815mfp/4200 no Windows 2000 com **Code 10**, "WIDE não detecta o scanner", sem solução: https://h30434.www3.hp.com/t5/DesignJet-Large-Format-Printers-Digital-Press/Problem-with-DesignJet-815MFD-Scanner-4200-Device-Recognized/m-p/9241764
- Designjet 4500 via FireWire no Win7 64, sem resposta: https://h30434.www3.hp.com/t5/Unanswered-Topics-Printers/Using-firewire-port-to-connect-printer-to-laptop/td-p/7276134
- Tom's Hardware, 4500 via FireWire, sem solução: https://forums.tomshardware.com/threads/hp-designjet-4500-scanner.3276712

### F5. A pilha 1394 nova e a legada no Windows 7
- O Windows 7 traz o driver novo **1394ohci.sys** (KMDF, monolítico). A pilha legada é **1394bus.sys + ohci1394.sys** (WDM).
- Diferenças de comportamento documentadas:
  - toda requisição ao driver novo retorna STATUS_PENDING;
  - para ler a ROM de configuração, o driver novo tenta leituras em bloco em velocidade alta, enquanto o legado usa leituras quadlet a S100;
  - o driver novo exige PHY 1394a/b, não 1394-1995;
  - a chave de registro `HKLM\SYSTEM\CurrentControlSet\Services\1394ohci\Parameters\UseQuadletReadsForEnumeration=1` força leituras quadlet. Segundo a página, alguns dispositivos não respondem bem à leitura em bloco.
  - Fonte: https://learn.microsoft.com/en-us/archive/technet-wiki/2118.windows-7-1394-bus-driver
- O Windows 7 já traz o driver "1394 OHCI Compliant Host Controller (Legacy)". A troca é feita no Gerenciador de Dispositivos, pelo "Let me pick".
  - https://learn.microsoft.com/en-us/archive/blogs/chris.green/windows-7-1394-firewire-devices-not-working (2009; resolveu em HDs Maxtor, não resolveu em WD My Book)
  - https://nl.mathworks.com/matlabcentral/answers/377683-how-can-i-revert-to-the-old-legacy-ieee-1394-firewire-bus-driver-in-windows-7
- A página da Microsoft que fala de Code 10 no controlador 1394 do Windows 7 não cita o sbp2port. Ali, o driver legado também não resolveu: https://learn.microsoft.com/en-us/answers/a/3591663

### F6. O Windows 8, 8.1 e 10 exigem o pacote legado separado (KB2970191)
- O Windows 8 e o 8.1 removeram 1394bus.sys e ohci1394.sys.
- A Microsoft publicou o pacote **1394_ohci_legacydriver.msi** (x86/x64). Depois de instalá-lo, instala-se o Legacy1394.inf e escolhe-se "1394 OHCI Compliant Host Controller (Legacy)".
- O artigo avisa que a taxa de transferência fica menor e que o pacote precisa ser reinstalado após upgrade do sistema.
  - https://mskb.pkisolutions.com/kb/2970191 (espelho)
  - https://support.microsoft.com/en-us/kb/2970191
  - https://www.microsoft.com/download/details.aspx?id=44218
- Anúncio de 2014, republicado em 2018. Comentários de 2019–2020 dizem que os links do KB estavam quebrados: https://techcommunity.microsoft.com/t5/Microsoft-USB-Blog/Announcing-the-availability-of-a-standalone-legacy-1394-OHCI/ba-p/270841

### F7. Dispositivos que só funcionaram com a pilha legada
- **Scanners Kodak i600/i700/i1800 (FireWire) no Windows 7.** Com o driver padrão o scanner aparece no Gerenciador, mas os drivers TWAIN/ISIS "will not be able to attach to the scanner". A Kodak manda usar o "1394 OHCI Compliant Host Controller (Legacy)" e informa que o driver é configurado por placa: https://kodakalaris.com/es/document/8706
- **Hasselblad Flextight 848 no Windows 10.** Só funcionou com o pacote legado da Microsoft, uma placa com chip TI 1394a e, depois, a atualização do driver do "Firewire scanner" pela pasta do Flexcolor. Segundo o autor, no Windows 7 bastou o Flexcolor: https://richardman.photo/2020/05/using-hasselblad-flextight-scanners-on-windows-10/
- **Focusrite Saffire Pro 40 (áudio) no Windows 10.** Funcionou com o legado. Um Nikon LS-8000 no Win10 não funcionou nem com ele (2016): https://www.bleepingcomputer.com/forums/t/584621/windows-10-upgrade-with-firewire-issue/page-2?hl=+firewire
- **Minolta/Primefilm no Windows 7 64.** O legado fez o scanner avançar mais na inicialização, mas ele ainda travava (2019): https://www.photo.net/forums/topic/519801-minolta-dimage-scan-multi-pro-an-epic/

### F8. Versões do Nextimage e do WIDEsystem
- Nextimage antigo, página da Contex: versões 1.6.7 (jan/2011) a 3.1.5 (build 52447, jun/2013). A página lista SOs apenas de 64 bits (Vista, 7, 2008, 8.1, 10) e não cita FireWire, 1394 nem os modelos HP: https://contex.com/support/software-nextimage-older/
- As notas do Nextimage 5.2.2 (build 85750) listam apenas Win7, 8.1 e 10 em 64 bits e não citam FireWire: https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/nextimage/release_notes/Version%205.2.2%20Build%2085750.pdf
- WIDEsystem atual: a página da Contex lista de 5.4.0 (2017) a 7.0.7 (nov/2026). Indica Vista/7/8.1/10 em 32 e 64 bits e não cita FireWire nem HP/Crystal/Chroma: https://contex.com/support/software-widesystem
- **Não encontrei fonte que diga qual versão do Nextimage suporta FireWire.**

---

## DEDUÇÕES (não verificadas)

- **D1.** O caminho mais promissor para Win7, 8 e 10 64-bit é o de F1+F2: amarrar manualmente o nó SBP-2 do 815mfp à entrada genérica **"HP Scanner (1394)"** do ctxwia.inf, que tem seção x64. O INF não precisa ter entrada "hp815mfp" porque o "Let me pick" ignora o hardware ID, e por isso o Windows avisa "not recommended". Isso explicaria a ausência de amd64 para o 815mfp sem que o 64-bit seja impossível.
- **D2.** No passo a passo de F1, o 815mfp já enumerava no Win7 como "Contex hp815mfp IEEE 1394 SBP2 Device", sem troca de pilha. Então a pilha nova lê a config ROM desse modelo. O Code 10 do XP parece um problema do driver de função (sbp2port ou WIA) ou do hardware, não de enumeração.
- **D3.** A ordem de troca sugerida (driver de função ctxwia "HP Scanner (1394)"; depois pilha legada do Win7; depois a chave UseQuadletReadsForEnumeration) é minha. Nenhuma fonte trata do 815mfp com pilha legada.
- **D4.** Não sei se os scanners Kodak e Flextight de F7 são SBP-2 puro. Valem como analogia (scanners 1394 de comando proprietário), não como prova.
- **D5.** A versão 4.4.0.49877 do ctxwia.inf (jan/2013) provavelmente vem num WIDEsystem da série 4.x. O passo a passo de F1 usou o 3.9.1 build 38072. Não confirmei qual pacote traz qual versão do INF.
- **D6.** F3 (falha em 7 e Vista com SBP2port.sys) e F4 ("never worked on Win7") contradizem F1. Uma explicação possível: quem falhou usou o sbp2port/driver genérico, e não a entrada "HP Scanner (1394)" do ctxwia.inf.
- **D7.** Se o Code 10 no XP persiste mesmo com o driver correto, as placas trocadas e o problema que o tópico F4 relata no Win2000 apontam para hardware: a interface FireWire do scanner, a PHY ou a fonte. O teste no Win7 com a entrada ctxwia serve para separar driver de hardware.
