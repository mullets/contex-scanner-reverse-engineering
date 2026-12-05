Versão em português (principal): [03-alemao.md](03-alemao.md)

## Resumo (pt-BR)

- **Pouco material em alemão.** Não existe tópico em alemão sobre PPQ-1003D, Q1278-60072, Q1278-60015, a fonte do 815mfp/4200/cc800ps ou Código 10 em scanner Contex. mikrocontroller.net, Plotterforum, HP Druckerforum, Reparatur-Café, Computerbase e Hardwareluxx não deram nada específico.
- **Achado principal, do mesmo grupo de scanners (RELATO, administrator.de, 2020):** um Contex Chameleon Tx 36 FireWire, ligado num PC com XP SP3 e placa IEEE 1394 Digitus. A placa aparece sem erro no Gerenciador, o WIDEsystem está instalado, mas o WIDEsystem só oferece "SCSI/USB-Bus(se) durchsuchen" (procurar barramentos SCSI/USB), sem FireWire. O "Adicionar scanner" do Windows só lista LPT/COM. O dono testou o driver alternativo ubCore32, trocou o cabo e testou as 2 portas do scanner e as 2 da placa: nada funcionou. Ficou sem solução. Em 2021 outro usuário relata que o scanner "é reconhecido por um instante e depois some, alternando sem parar". Isso combina com conector ou placa FireWire intermitente (dedução).
- **Peça de reposição barata (FATO, eBay.de):** placa Mean Well PPQ-1003-R4, marcada "Q1277-60090", retirada de um HP DesignJet 820mfp que funcionava antes de ser desmontado, por C$63 (cerca de €41) mais C$14,95 de frete, vinda do Canadá. O anúncio tem 8 fotos e serve para comparar capacitores e conferir a variante de saída (12 V/24 V) antes de comprar.
- **CI controlador (FATO, eBay.de):** lote de 5 FAN4803CP2 DIP-8 por cerca de €13,90, com frete grátis de Shenzhen. Há risco de peça falsificada (dedução).
- **Código 10, correção genérica (FATO, Deskmodder Wiki):** apagar os valores UpperFilters/LowerFilters da classe do dispositivo. A página dá os GUIDs "IEEE 1394-Host-Controller" {6BDD1FC1-810F-11D0-BEC7-08002BE2092F} e "Kamera und Scanner" {6BDD1FC6-810F-11D0-BEC7-08002BE2092F}. Com o pacote HP 3.0.1 e o WIDEsystem instalados juntos, um filtro deixado por um deles pode impedir o dispositivo de iniciar (dedução). Primeiro exporte a chave e veja o que tem nela; não apague às cegas.
- **Não há driver alternativo (FATO):** o VueScan não lista a Contex entre seus 42 fabricantes, e a lista de scanners HP dele não tem nenhum DesignJet. Não há saída por software de terceiros.
- **Sequência de reconexão da Contex (FATO, guia do operador G600, que é do mesmo grupo de scanners mas outra geração):** se aparecer "Unknown device", tirar o cabo FireWire, tirar o scanner da tomada, desligar o PC, esperar alguns minutos, reconectar, religar o PC e só então ligar o scanner. O guia diz também que a placa FireWire vinha junto com o scanner.
- **Fotos não vistas de novo:** as fotos do tópico alemão "Mean Well SNT" (com 2SK2850, já citado no repo) continuam sem ser vistas, porque o proxy bloqueou. O tópico "Mik-Forum" citado pelo autor não foi achado.

---

# German-language sweep (DE / AT / CH): Contex GB67M / HP Designjet 815mfp

Scope: German-language forums, shops and repair services. Labels: **FACT** = read on the page; **REPORT** = forum anecdote read on the page; **UNVERIFIED** = search snippet / eBay search card only, or my own deduction (marked "deduction").

Overall result: German-language coverage of this scanner family and of the PPQ-1003 is very thin. The only same-family German thread is about FireWire detection (Fault 2). Nothing in German addresses the PSU start fault directly.

## Fault 1: PSU start

1. **FACT**: eBay.de listing "Mean Well PPQ-1003-R4 100W AC-DC Switching Power Supply PCB for DesignJet 820mfp". The item specifics give MPN "PPQ-1003-R4 (also designated Q1277-60090)". The board was "Removed from an HP DesignJet 820mfp that was working before disassembly". Condition: used, "light oxidation on some solder joints". Price C$63 (about €40.89), shipping C$14.95 from Saint-Georges, Canada. The listing has 8 photos, last updated 27 Nov 2026. https://www.ebay.de/itm/117440058035
   - Relevance (deduction): the repo already knows the Q1277-60090 cross-reference (research/psu/11). What is new is a cheap, live used unit with board photos. Before buying, confirm from the photos or the label which output variant (12 V/24 V) it is.
2. **UNVERIFIED** (eBay.de search card only, listing not opened): "MEAN WELL PPQ-1003N-R1", new (other), private seller in Poland, €45.00. The "N" marks the post-2012 redesign (research/psu/01). Its output variant is unknown. Search query "PPQ-1003" on eBay.de via the ebay-de structured search; no stable URL other than item 307273258817.
3. **FACT**: eBay.de listing "5 PCS NEW Power management chip FAN4803CP2 FAN4803-CP2 [DIP-8]", about €13.90 (£11.59), free shipping from Shenzhen, more than 10 available. https://www.ebay.de/itm/197349927281
   - Deduction: a source for the controller IC if U-controller replacement is ever needed. Counterfeit risk is high for obsolete Fairchild parts from such sellers.
4. **REPORT** (already in repo, re-read for completeness): electronicwerkstatt.de "Mean Well SNT – keine Ausgangsspannung". The moderator adds that new units of that (unnamed) type cost "gerade mal 25€". The OP says he also got tips "im Mik-Forum" (mikrocontroller.net). I could not find that mikrocontroller.net thread. The three thumbnails (mw1/mw2/mw3) could not be downloaded (proxy 403), so the model is still unidentified. https://forum.electronicwerkstatt.de/phpBB/topic134860_f23_bxtopic_timexDESC_by1_bz0_bs0.html
5. **REPORT** (generic, weak): in a mikrocontroller.net thread on base load of industrial supplies, a user says "Die Meanwell gehen bei Überlast in den Hiccup" (Mean Well units go into hiccup on overload) and that many do not need base load. This is generic and does not cover the PPQ-1003's specified 2 A minimum on 5 V. https://www.mikrocontroller.net/topic/418018
6. **REPORT** (generic, not Mean Well): an SMPS in a mini-fridge "schwingt nur manchmal an" (only sometimes starts) after many on/off cycles. The suggestions were weak start current or heat-aged electrolytics, and replacing the electrolytics did not cure it. Read through a page summary. https://www.mikrocontroller.net/topic/300894

Nothing found in German on: the J18-replug symptom, mag-amp 3.3 V low, BT169/TL431 OVP latch behaviour, or any 815mfp/4200/cc800ps PSU repair.

## Fault 2: FireWire Code 10

1. **REPORT** (same scanner family, the main German find): administrator.de, 2020-01-29, "Win XP, SP3, Firewire wird nicht bereitgestellt". https://administrator.de/forum/win-xp-sp3-firewire-wird-nicht-bereitgestellt-540725.html
   - Setup: Contex Chameleon TX36 with FireWire, bought used (it worked at the seller's on the seller's PC, which was not sold with it). The buyer used WinXP 32-bit SP3 with a Digitus IEEE 1394 PCI card. The OP says newer Contex software no longer works with the old scanner's firmware.
   - Symptom: the 1394 card shows in Device Manager with no error. Scanner driver plus WIDEsystem were installed. WIDEsystem only offers "SCSI/USB-Bus(se) durchsuchen", although the manual shows "SCSI/USB/Firewire-Bus(se) durchsuchen". "Scanner und Kameras hinzufügen" offers only LPT/COM ports.
   - Tried: the XP SP2 FireWire patch (would not install on SP3); alternative 1394 drivers such as "ubCore32"; swapping the FW cable; both FW sockets on the scanner and both on the card. No result.
   - Replies: one user suggests the software may want one specific 1394 card. Another links a "Firewire (IEEE 1394) Controller Board" at thelargeformatstore. The OP says the documentation names no specific card. No solution was posted.
   - 2021-11-26 follow-up by another user: the scanner "wird kurzzeitig erkannt und dann wieder nicht und das wechselt ständig" (is briefly recognised, then not, alternating constantly).
   - Relevance (deduction): this is a second, independent case where the PC side looks healthy but the Contex 1394 device never comes up properly. The "FireWire option missing in WIDEsystem" detail suggests checking whether the installed WIDEsystem build includes 1394 support for this firmware generation. The intermittent case fits a marginal scanner-side 1394 node (IMDB01 board, connector, or supply rail), which is consistent with the fragile-connector and bad-PSU reports already in the repo.
2. **UNVERIFIED** (which scanner it fits is not stated): the board linked in that thread is "IEEE 1394 Controller Board (Fire Wire)", Paradigm Imaging Group / The Large Format Store, US$874.95, "should be installed by a trained technician". That wording points to a scanner-internal board, not a PC card (deduction). https://www.thelargeformatstore.com/ieee-1394-controller-board-fire-wire/
3. **FACT** (generic Windows fix, German): Deskmodder Wiki "Code 10 Fehlermeldung Dieses Gerät kann nicht gestartet werden". Under HKLM\SYSTEM\CurrentControlSet\Control\Class\{GUID}, delete UpperFilters and LowerFilters, then reboot. The page lists "IEEE 1394-Host-Controller: 6BDD1FC1-810F-11D0-BEC7-08002BE2092F" and "Kamera und Scanner: 6BDD1FC6-810F-11D0-BEC7-08002BE2092F". https://www.deskmodder.de/wiki/index.php/Code_10_Fehlermeldung_Dieses_Ger%C3%A4t_kann_nicht_gestartet_werden
   - Deduction: the machine has both HP Scanner Software 3.0.1 and Contex WIDEsystem installed. A filter driver registered by one of them in the Image ("Kamera und Scanner") class could make the other's device fail with Code 10. Export the key and inspect it first. Delete a filter only if it names a driver from the package you are not using.
4. **FACT**: Contex Operator's Guide for the 6th-generation (G600-type) scanners, GU67D/GV67D 36". The file name ends in "-Ge" but the text is English. It says "A FireWire card is supplied with the scanner." Under "Unknown device is found": make sure the FireWire port is enabled and that WIDEsystem was installed **before** connecting. If the device is still not detected: "disconnect the FireWire cable, unplug the power to your scanner and turn off the computer. Wait a few minutes, reconnect the scanner, restart the PC and turn on the scanner." https://contex.com/wp-content/uploads/2018/06/Opguide_WFS_600-Ge-28feb_2007.pdf
   - Mostly overlaps with the Contex guidance already in the repo. The specific power-down and reconnect order is the extra detail.
5. **FACT**: VueScan's German supported-scanner page lists 42 manufacturers, and Contex is not among them. https://www.hamrick.com/de/vuescan/supported-scanners.html. VueScan's HP driver list has no DesignJet scanner entries. https://www.hamrick.com/de/vuescan/hp.html
   - Deduction: there is no third-party driver route around the Contex/HP 1394 driver stack.

## Other (camera/profile, equivalents, parts sources)

- Camera/light-profile error 30/40: nothing found in German ("Lichtprofil", "Kamerafehler", "Fehler 40" plus Contex returned only English manuals).
- Equivalents: no German-language page on Vidar Atlas/Select or Cougar/Chameleon beyond the administrator.de thread above.
- **UNVERIFIED** (eBay.de search cards, listings not opened; prices as shown on 2026-12-05):
  - "HP Main Logic PC Board für DesignJet 815MFP, Q1278-60002", new (other), commercial seller, €325.00 (item 358086366448).
  - UK commercial seller with 815mfp/cc800ps/4200 parts: Camera Assembly Q1261-60034 €71.38 (293762577733); Driver Board "SV Camera Drive" Q1261-60011 €570.99 (231871630460); Stepper Motor Q1261-60018 €71.38 (293762973585); Fan Q1261-60020 €49.96 (303711513237); Glass Plate Q1261-60010 €64.24 (303711511154); Guide Plate Q1278-60010 €214.13 (303711287282); White Background Plate Q1278-60018 €128.48 (293763006418).
  - "Contex Scanning Tech 6845A003R01 IMKC Interface Module (usb 2.0 Only)", new, €174.26 (127684393786). This is a later-generation Contex interface. Whether it fits a GB67M is unknown, and probably it does not (deduction).
- eBay.de searches for "Q1278-60072" and "Q1278-60015" returned **0 exact results** (only unrelated part-number fuzz). The search for "PPQ-1003D" was blocked (403) by eBay's bot protection.
- German repair services for large-format scanners: none found that names Contex Cougar/Chameleon or HP 4200/815mfp. Results were HP's own DesignJet support pages and generic shops.

## Searches run

Tools: Firecrawl search (web), WebSearch, Firecrawl scrape, and Alexandria `ebay-de/listings/search`.

| # | Query | Language |
|---|---|---|
| 1 | "PPQ-1003D" Netzteil | DE |
| 2 | Contex Scanner Netzteil defekt (+ Forum) | DE |
| 3 | "Designjet 815mfp" Scanner Fehler | DE |
| 4 | site:mikrocontroller.net Contex Scanner | DE |
| 5 | Mean Well PPQ-1003 Netzteil startet nicht | DE |
| 6 | Großformatscanner Netzteil startet nicht Contex HP | DE |
| 7 | site:plotterforum.de Contex | DE |
| 8 | Contex Scanner FireWire Treiber Code 10 "Gerät kann nicht gestartet werden" | DE |
| 9 | "Vidar Atlas" Scanner | DE/EN |
| 10 | "Q1278-60072" | any |
| 11 | "Contex" "Cougar" Scanner Reparatur Netzteil | DE |
| 12 | "Designjet 4200" OR "815mfp" OR "cc800ps" Scanner Forum Netzteil OR FireWire | DE |
| 13 | site:hp-drucker-forum.de Designjet Scanner | DE |
| 14 | HP Designjet 815mfp Scanner Netzteil | DE |
| 15 | PPQ-1003D Mean Well defekt | DE |
| 16 | Großformatscanner FireWire Code 10 Gerätemanager Contex WIDEsystem | DE |
| 17 | mikrocontroller.net Mean Well Netzteil startet nicht Elko Anlaufschaltung | DE |
| 18 | "Contex" Großformatscanner Reparatur Service Deutschland | DE |
| 19 | ebay.de PPQ-1003D Netzteil | DE |
| 20 | "Contex" Scanner Firewire Windows 7 Treiber Forum Chameleon Cougar | DE |
| 21 | eBay.de structured search: PPQ-1003D, Q1278-60072, PPQ-1003, Contex Scanner Netzteil, Designjet 815mfp, Q1278-60015, Contex Cougar, Designjet 4200 Scanner | DE |
| 22 | Schaltnetzteil startet nur nach Abziehen Stecker Last Mindestlast Überspannungsschutz verriegelt | DE |
| 23 | "FAN4803" Netzteil | DE |
| 24 | Großformatscanner Reparatur Werkstatt Contex HP Designjet Scanner Netzteil Reparatur | DE |
| 25 | druckerchannel forum Designjet 815 Scanner | DE |
| 26 | "cc800ps" OR "815mfp" Scanner Fehler Forum deutsch | DE |
| 27 | FireWire Gerät "Code 10" Windows 2000 IEEE 1394 Texas Instruments Scanner gelbes Ausrufezeichen | DE |
| 28 | computerbase OR hardwareluxx "Contex" Großformatscanner Firewire | DE |
| 29 | "Chameleon" OR "Cougar" Contex Scanner Problem Forum Netzteil Firewire Karte | DE |
| 30 | Reparatur-Café Großformatscanner Plotter Netzteil Mean Well Reparatur Erfahrung | DE |
| 31 | mikrocontroller.net Mean Well 2SK2850 AZ431 keine Ausgangsspannung | DE |
| 32 | Contex Scanner "Lichtprofil" OR "Kamerafehler" OR "Fehler 40" Großformatscanner | DE |
| 33 | Plotter Service Reparatur HP Designjet Scanner 4200 815mfp Ersatzteile Schweiz OR Österreich OR Deutschland | DE |
| 34 | "Q1278-60015" OR "Q1278-60072" OR "Q1261-60001" Ersatzteil | DE |
| 35 | kleinanzeigen Contex Großformatscanner Chameleon OR Cougar defekt Ersatzteile | DE |
| 36 | HP Community Deutsch Designjet 815mfp Scanner Firewire Treiber Windows | DE |
| 37 | "Vidar" Großformatscanner Firewire Treiber OR Netzteil | DE |
| 38 | hamrick.com vuescan Contex Treiber Cougar OR Chameleon OR "Designjet 4200" / VueScan Contex wide format scanner supported Cougar 36 | DE/EN |
| 39 | "PPQ-1003" Reparatur OR defekt OR Schaltplan | DE |
| 40 | "Contex" Scanner "startet nicht" OR "schaltet nicht ein" OR "keine LED" Großformat | DE |
| 41 | Schaltnetzteil startet nur ohne Last, mit Last nicht, Hiccup, Thyristor Überspannungsschutz Mean Well Forum | DE |
| 42 | electronicwerkstatt.de internal search "NETZTEIL MEANWELL" (titles scanned) | DE |

## Not found

- Any German, Austrian or Swiss forum thread on Mean Well PPQ-1003 / PPQ-1003D / PPQ-1003-R4 failure or repair.
- Any German thread on the HP Designjet 815mfp / Scanner 4200 / cc800ps power supply, or on Q1278-60072 / Q1278-60015.
- Any German thread on Code 10 with a Contex/HP wide-format scanner. The closest is the administrator.de Chameleon Tx36 case, which has no Code 10 and no solution.
- Plotterforum, HP Druckerforum, Reparatur-Café, Computerbase and Hardwareluxx: no relevant hits. Elektronik-Kompendium was not searched directly; no hits surfaced in the broader queries.
- Vidar Atlas / Cougar 36 in German: nothing.
- A German-speaking repair service that names these scanners.
- The mikrocontroller.net ("Mik-Forum") thread referenced by the electronicwerkstatt "Mean Well SNT" OP.
- Viewing the electronicwerkstatt thumbnails: blocked (HTTP 403 via proxy), so that board is still unidentified.
- eBay.de "PPQ-1003D" search: blocked by eBay bot protection. Several older eBay.de items surfaced by web search (125629484992, 157154788695, 177079158975, 256863159084) were ended or unrelated (404).
