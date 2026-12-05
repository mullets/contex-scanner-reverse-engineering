Versão em português (principal): [06-frances-italiano-holandes.md](06-frances-italiano-holandes.md)

## Resumo (pt-BR)

- **Resultado principal nos três idiomas: nada específico.** Não achei nenhum relato em francês, italiano ou holandês sobre HP 815mfp / 4200 / cc800ps, Contex Cougar/Chameleon, Vidar Atlas/Select ou Mean Well PPQ-1003D. Os fóruns citados (Futura-Sciences, forum.hardware.fr, abcelectronique, ElectroYou, grix, PLC Forum, Tweakers, Circuits Online) não têm tópicos sobre esses scanners que os buscadores encontrem. A busca interna do Circuits Online exige CAPTCHA e não pôde ser usada.
- **NOVO (peças, fonte doadora):** um vendedor anuncia uma "Mean Well PPQ-1003-R4 Power Supply PCB" com o código HP **Q1277-60090**, etiqueta "PSU SV for Q1277A/Q6685A Rev A". A LPS informa que a Q1277-60090 serve no HP 4500 scanner, 4500mfp, 820mfp, T1100mfp, T1120/T1200 HD-MFP e HD scanner. Ou seja, a mesma placa R4 parece ter ido para uma família maior de scanners HP, o que dá mais fontes doadoras. Ainda **não está confirmado** que conector e tensões batem com a Q1278-60072 (dedução).
- **FATO (datasheet PPQ-1003):** a proteção de sobretensão (OVP) trava: "Shut down o/p voltage, re-power on to recover". A OVP do canal de 5 V atua entre 5,75 e 6,75 V. O trimpot do 5 V vai de 4,75 a 5,5 V, então os 5,5 V medidos estão no **limite de cima** do ajuste. O 12 V também tem carga mínima (0,2 A), além dos 2 A do 5 V. O "setup time" é de 800 ms. Os 2,9 V medidos no 3,3 V estão fora da tolerância de ±3%.
- **RELATO (Futura-Sciences, em francês):** um tiristor de proteção com fuga entre gate e catodo pode "carregar o circuito e impedir a partida". O fórum descreve um teste fora da placa com fonte DC, carga de 10 Ω e disparo pela gate. Dá para aplicar o mesmo teste ao BT169D.
- **Dedução, ligando os dois erros:** o chip FireWire TSB43AA82A é de "single 3.3-V supply". Com o 3,3 V a 2,9 V, a placa IMDB01 pode estar fora da faixa de operação, e o Código 10 pode ser **consequência da fonte**. Vale repetir o teste de FireWire com o 3,3 V em 3,3 V (fonte de bancada ou ATX).
- **RELATO (Clubic, em francês):** um Código 10 no **controlador** 1394 VIA foi resolvido trocando a placa de slot PCI. No caso de vocês o Código 10 aparece no **dispositivo** (o nome do scanner aparece), então o barramento funciona. A suspeita recai sobre o driver/pilha do dispositivo ou sobre o lado do scanner (dedução).
- **Outros (HP TWI):** o erro 32-144 (stitching) aponta para vidro sujo ou câmera desalinhada. Peças citadas: placa principal, motor da câmera e fio de stitching.
- **NÃO VERIFICADO:** um post no Reddit (r/SleepingOptiplex, "Dell Optiplex 7010 Tower Project") fala em "FireWire solution for the Contex scanner" e "Code 10 boundary". A página não abriu.

---

## Fault 1: PSU start

No French, Italian or Dutch source found that discusses the PPQ-1003D / PPQ-1003-R4 or the 815mfp PSU specifically. What follows is generic, datasheet-level, or analogous.

1. **FATO**: The PPQ-1003 datasheet gives OVP as "CH1: 3.6 ~ 4.3V CH2: 5.75 ~ 6.75V" with "Protection type : Shut down o/p voltage, re-power on to recover" (a latching OVP). Overload is "Constant current limiting, recovers automatically". Source: https://intertrafo.fi/wp-content/uploads/2019/06/PPQ-1003.pdf
   - *Dedução*: a latched OVP is consistent with the BT169D thyristor in the BOM. If the 5 V rail overshoots at start-up (it is already at 5.5 V, the top of the trim range), the latch could trip. But a primary-side latch would normally need AC removal to reset, not a J18 replug. So the J18-replug behavior points more to a load/sequence interaction than to a clean OVP trip. Unconfirmed.
2. **FATO**: Same datasheet, PPQ-1003D column: CH2 (5 V) current range "2 ~ 15A", CH3 (12 V) "0.2 ~ 3A", V-adj range 3.3 V "3.14 ~ 3.63V" and 5 V "4.75 ~ 5.5V", tolerance ±3.0% on 3.3 V and 5 V, "SETUP, RISE TIME 800ms, 50ms at full load". Source: https://intertrafo.fi/wp-content/uploads/2019/06/PPQ-1003.pdf
   - *Dedução*: 2.9 V on the 3.3 V rail is about 12% low, well outside ±3% and below the trim range. On a mag-amp post-regulated rail this suggests a mag-amp/control (TL431/LM358) fault, not just trimming. The 12 V minimum load (0.2 A) is a second minimum-load condition beyond the known 2 A on 5 V. A bench test without the scanner must load both rails.
   - Caveat: the HP-specific R4 board (5.3 V output) may differ from the catalog PPQ-1003D.
3. **RELATO** (French, Futura-Sciences, 19/02/2009, moderator "gienas", plasma TV PSU, not a PPQ): a protection SCR that is shorted or cannot hold off its voltage "il y a des chances pour que la 10 Ω charge le circuit et l'empêche de démarrer". Suggested out-of-circuit test: DC source in series with about 10 Ω. The SCR should block, latch when triggered from +4.5 V via 470 Ω on the gate, and unlatch when shorted. A diode-mode reading of 62 mV G-K was judged a dead SCR. Source: https://forums.futura-sciences.com/electronique/289577-explication-role-thyristor-alimentation.html
   - *Dedução*: worth applying to the BT169D on the PPQ-1003-R4 (a leaky gate or a marginal hold-off can cause random start).
4. **RELATO** (Italian, PLC Forum, 2017, TL494 AT supply, different topology): a supply that "non ne vuole sapere di partire", with the discussion centred on the start-up phase and protection kicking in. Only loosely analogous. Source: https://www.plcforum.it/f/topic/214800-riparare-alimentatore-switching-con-tl494-vecchi-at/

## Fault 2: FireWire Code 10

No French, Italian or Dutch source about Contex/HP scanner Code 10 found.

1. **FATO**: TI lists the TSB43AA82A (FireWire chip on IMDB01) as "Single 3.3-V Supply", with an internal 1.8 V regulator. Source: https://www.ti.com/lit/gpn/TSB43AA82A
   - *Dedução*: with the PSU 3.3 V rail measured at 2.9 V, the FireWire chip may be under-voltage if IMDB01 is fed directly from that rail. That alone could produce enumeration that works but a device that fails to start (Code 10). I could not open the full recommended-operating-conditions table, so the exact minimum VDD is **NÃO VERIFICADO**.
2. **RELATO** (French, Clubic, 20/04/2006): Code 10 on a *VIA OHCI 1394 host controller* (not the device). Fixed only by moving the FireWire card to another PCI slot; reinstalling drivers did not help. Source: https://forum.clubic.com/t/pb-ieee-1394-code-10-ne-detecte-pas-le-camescope/369831
   - *Dedução*: in the user's case the scanner's own name appears with Code 10. That means the host controller works and read the device's configuration ROM, so the failure is at the device-driver level (or in the scanner's link layer after enumeration). Different from this Clubic case, but a different slot or card is a cheap test.
3. **NÃO VERIFICADO** (search snippet only, English): Contex 6th-gen operator guide, troubleshooting step 4, says to plug in the interface, power on the PC, and "when Windows is loaded, turn on the scanner". Source: https://contex.com/wp-content/uploads/2018/06/Opguide_WFS_600-Ge-28feb_2007.pdf
4. **NÃO VERIFICADO** (search snippet only, page blocked): a Reddit post, r/SleepingOptiplex "Dell Optiplex 7010 Tower Project - Reverse Engineering…", mentions "a clean FireWire solution for the Contex scanner" and a "Code 10 boundary". Source: https://www.reddit.com/r/SleepingOptiplex/comments/1wki8wc/dell_optiplex_7010_tower_project_reverse/
5. **FATO**: Contex's "WIDEsystem Software (older)" page lists versions 3.1.1 to 5.3.4 (5.0.1 = "Final XP Edition"). Supported scanners and OS are only in each version's release notes, and nothing on that page mentions FireWire or HP-branded units. Source: https://contex.com/support/software-widesystem-older/

## Other (camera/profile, equivalents, parts sources)

1. **FATO**: A spare-parts listing is titled "Mean Well PPQ-1003-R4 Power Supply PCB Q1277-60090" with the description "PSU SV for Q1277A/Q6685A Rev A". Source: https://www.snshipspare.svship.com/productDesc.php?pid=14042
2. **FATO**: LPS says Q1277-60090 (also Q1261-60001) fits the HP Designjet 820MFP (Q6685A), 4500 scanner (Q1277A), 4500MFP (Q1276A), HD scanner (CQ654A/B), T1100 MFP, T1120 HD-MFP and T1200 HD-MFP. Source: https://www.lpscomputer.com/products/q1277-60090-designjet-820mfp-t1100mfp-4500mfp-power-supply
   - *Dedução*: together with item 1, the PPQ-1003-R4 platform seems to be shared beyond the 815mfp/4200 (Q1278-60072), giving more donor PSUs. Whether connector pinout and output voltages (5.3 V) match Q1278-60072 is **not verified**. Check before swapping.
3. **FATO**: The HP TWI document for cc800ps/815mfp/4200 covers only System Error 32-144 (stitching: the processor cannot find "one and only one image of the stitching wire"). Causes: dirty glass or camera out of adjustment. CE steps: SCAN Test 6 and 9, CCD centering, then main board, vertical-alignment-arm lock screw, stitching wire, camera motor/belt. Source: http://www.computercareonline.com/TWI_Docs/bpp90182/default.html
4. **FATO**: Contex's own support page maps the rebrands, e.g. "Contex COUGAR 36 / Vidar Atlas 36 (GB67D)" and "Contex COUGAR Tx 36 / Vidar Atlas P36 (GK67D)". This confirms the known equivalents list and adds nothing new. Source: https://contex.com/support/xl-tx-series/
5. **NÃO VERIFICADO** (snippet): Lektronix (Italian site) lists "Mean Well - PPQ-1003D Power Supply" among units it repairs/supplies. Source: https://www.lektronix.com/equipment/meanwell-sd-1000h-24/309603
6. **NÃO VERIFICADO** (snippet): IER Industrial Electronic Repair lists "PPQ-1003D, Circuit Board" as a repaired item. Source: https://www.iernc.com/manufactures/B/Board%20Repair/
7. **NÃO VERIFICADO** (snippet, page returned 406): a FixYa question reads "I have a Contex Chameleon TX 36" scanner that will not power up...no response of any kind". No answer could be read. Source: https://www.fixya.com/support/t20328019-contex_sd4490_scanner
8. **Marketplaces (FR/IT/NL)**: no PPQ-1003D/R4, Q1278-60072, Q1278-60015, Contex Cougar/Chameleon or 815mfp scanner listings found via search on leboncoin, subito.it or marktplaats. Marktplaats showed only newer Contex models, e.g. "Contex XD2490 Grootformaat scanner". Source: https://www.marktplaats.nl/q/a0+scanner/p/3/

## Searches run

French:
- "PPQ-1003D alimentation"
- "Contex" scanner alimentation ne démarre pas
- "815mfp" traceur scanner panne
- scanner Contex grand format firewire forum (location France)
- site:forum.hardware.fr scanner Contex
- FAN4803 OR ML4803 alimentation panne démarrage
- firewire 1394 "code 10" "ce périphérique ne peut pas démarrer" scanner
- alimentation à découpage multi sorties ne démarre pas en charge démarre à vide futura-sciences
- alimentation "démarre" seulement après débrancher rebrancher connecteur … thyristor protection surtension
- futura-sciences OR abcelectronique OR commentcamarche "traceur" HP scanner grand format alimentation panne
- "scanner Contex" panne OR problème OR "ne s'allume" forum
- scanner grand format "point d'exclamation jaune" firewire pilote WIDEsystem OR Contex
- leboncoin scanner Contex grand format OR "Designjet 815"
- réparation scanner Contex grand format pièces détachées France

Italian:
- PPQ-1003 alimentatore
- "815mfp" scanner non si accende
- scanner Contex grande formato firewire problema (location Italy)
- site:plcforum.it scanner Contex OR "Designjet 815" OR "scanner 4200"
- site:electroyou.it alimentatore switching non parte carico minimo multi uscita
- site:grix.it alimentatore Mean Well non parte
- FAN4803 OR ML4803 alimentatore riparazione non parte
- firewire 1394 "codice 10" "impossibile avviare il dispositivo"
- alimentatore switching parte solo senza carico … tiristore protezione sovratensione
- electroyou OR grix OR "forum-elettronica" OR plcforum plotter HP Designjet scanner alimentatore guasto
- hwupgrade.it scanner A0 grande formato firewire Contex …
- Contex scanner manuale italiano firewire "punto esclamativo" OR "WIDEsystem"
- subito.it scanner Contex OR "Designjet 815" OR "scanner 4200"
- riparazione scanner Contex grande formato assistenza ricambi
- mag-amp 3.3V uscita bassa alimentatore riparazione (combined IT/NL)

Dutch/Flemish:
- PPQ-1003 voeding
- site:circuitsonline.net Mean Well PPQ
- circuitsonline Contex scanner voeding (opened 3 hits; all irrelevant: lab-supply threads and a CCFL scanner lamp)
- site:circuitsonline.net Contex / "Designjet" scanner / FAN4803 / "Mean Well" voeding start niet
- Circuits Online internal search (blocked by CAPTCHA; not bypassed)
- Contex scanner firewire probleem (location Netherlands)
- FAN4803 OR ML4803 voeding defect start niet
- firewire "code 10" "kan niet worden gestart" tweakers
- site:gathering.tweakers.net Contex scanner / firewire scanner "code 10"
- voeding start niet onder belasting wel zonder belasting circuitsonline schakelende voeding
- voeding "start pas" na loskoppelen connector belasting overspanningsbeveiliging thyristor
- repaircafe.org OR "repair café" Contex OR "Designjet" scanner voeding
- Contex scanner handleiding firewire "uitroepteken" OR WIDEsystem stuurprogramma
- marktplaats Contex scanner A0
- reparatie Contex scanner grootformaat onderdelen service Nederland België

Language-neutral / part numbers:
- "Q1278-60072" OR "Q1278-60015" OR "Q1277-60090"
- "Designjet 815" scanner forum alimentation OR alimentatore OR voeding
- "cc800ps" scanner
- "Vidar Atlas" scanner
- "PPQ-1003D" / "PPQ-1003D" OR "PPQ-1003-R4" ebay OR subito OR leboncoin OR marktplaats
- lektronix "PPQ-1003D"; board-repair.com "PPQ-1003D"
- Mean Well "PPQ-1003" scanner Contex OR Vidar OR "HP 4200"
- "Contex" scanner "Code 10" firewire
- "WIDEsystem" Contex pilote OR driver OR stuurprogramma firewire …
- TSB43AA82A datasheet supply voltage

## Not found

- No French, Italian or Dutch forum thread on: PPQ-1003D/PPQ-1003-R4 repair, the HP 815mfp/4200/cc800ps scanner, Contex Cougar/Chameleon 36, Vidar Atlas/Select, Q1278-60072, Q1278-60015, IMDB01, SUCF01, or FAN4803-based PSU start faults.
- No French, Italian or Dutch source on scanner-side (device-level) FireWire Code 10 for Contex/HP. Only generic Windows Code 10 pages and one controller-level case (Clubic).
- No FR/IT/NL marketplace listing of the PSU, the FireWire board or the old Contex/HP scanners.
- Circuits Online could not be searched internally (CAPTCHA). Its strength in PSU repair is therefore untested for this case; a manual search there by a human (terms: "PPQ-1003", "Mean Well PPQ", "Contex", "Designjet scanner", "FAN4803") is still worth doing.
- Not checked in depth: forum-elettronica.it, Comment Ça Marche, Repair Café NL repair database (no search hits pointed there).
- Full TSB43AA82A recommended operating conditions (min VDD) could not be read.
