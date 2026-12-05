# 05 — Fontes em russo, ucraniano e polonês

Versão em português (principal): [05-russo-polones.md](05-russo-polones.md)

## Resumo (pt-BR)

- **A proteção de sobretensão (OVP) da PPQ-1003D trava e só solta desligando a rede.** O datasheet oficial diz "Shut down o/p voltage, re-power on to recover" e põe o limiar do 5 V (CH2) em 5,75–6,75 V. O 5,3 V medido em 5,5 V está no topo da faixa de ajuste (4,75–5,5 V), a menos de 0,25 V do limiar mínimo da OVP. O 3,3 V medido em 2,9 V está abaixo até da faixa de ajuste (3,14–3,63 V). (FATO; a ligação com o defeito é dedução.)
- **Caso análogo no elektroda.pl (resolvido).** Uma Mean Well SP-320-24 (FAN4801, da família do FAN4803) acendia 0,5–1 s e apagava. A saída estava regulada alta (≈28 V); a proteção por zener desarmava na partida. Depois de baixar o trimpot para 24 V, a fonte partia sempre, mesmo fria. Teste barato: baixar o 5,3 V para o nominal e ver se a partida estabiliza. (RELATO)
- **Software HP 3.0.1 tem bug conhecido de "scanner not found".** Se o JetImage estiver aberto quando a lâmpada desliga pelo agendamento, o scanner some e é preciso reiniciar o PC. A HP recomenda sair do software ou usar um CD de recuperação anterior ao 3.0.1. O usuário roda exatamente o 3.0.1. (FATO)
- **Controladoras FireWire VIA são citadas como causa típica de Código 10.** No elektroda.pl, recomendam controladora TI ou NEC; quem trocou por NEC D72873 resolveu (caso de câmera DV, não de scanner). (RELATO)
- **Mesmo sintoma num scanner da mesma fábrica, sem solução.** Num Océ TCS 400 (feito pela Contex), o dispositivo aparece e some em loop no Gerenciador de Dispositivos. O dono trocou cabos, PCs, hub ExpressCard e drivers, sem resultado; suspeita da placa do scanner. (RELATO)
- **Mesmo modelo no monitor.net.ru (Q1278A), sem resposta.** Padrão de LEDs: power fixo, LED vermelho de serviço piscando a cada 2 s, LED de folha a cada 4 s, "No scanner was found"; na placa principal, D1 verde fixo e D3 vermelho piscando, tensões "normais". Útil para comparar. (RELATO)
- **FAN4803 falsificado não funciona.** Anúncio de abril de 2026 no elektroda: cópias chinesas de aparência idêntica não funcionam. Se for trocar o FAN4803CP-2, comprar de distribuidor autorizado. (RELATO)
- **Peças.** A rektom.ru (Moscou) lista a fonte HP com número alternativo **Q1261-60001** (= Q1278-60072). Na loja polonesa zasilacze-meanwell.pl, a PPQ-1003D está "Niedostępny" (indisponível). Padrões de calibração: Q1278-60012 (foco) e Q1278-60013 (óptico). (FATO / RELATO)
- **Nenhum esquema da PPQ-1003 nem de fontes irmãs PPT/PPQ foi encontrado** em russo, ucraniano ou polonês. Num fórum russo, um técnico diz que as Mean Well grandes com FAN4803 têm placa dupla face densa e não há esquema público.

---

## Fault 1: PSU start

### FACT — PPQ-1003D official specification (Mean Well datasheet, reached via the Russian distributor page)
- Source: https://www.meanwell.com/Upload/PDF/PPQ-1003/PPQ-1003-SPEC.PDF
- PPQ-1003D outputs: CH1 3.3 V (0–15 A), CH2 5 V (2–15 A), CH3 12 V (0.2–3 A), CH4 24 V (0–1 A). **CH3 also has a minimum load (0.2 A)**, not only CH2 (2 A).
- Voltage adjust range: CH1 3.14–3.63 V; CH2 4.75–5.5 V.
- **OVP: CH1 3.6–4.3 V, CH2 5.75–6.75 V. Protection type: "Shut down o/p voltage, re-power on to recover"** (latching).
- Overload: 105–135 %, constant-current limiting, auto-recovery.
- Setup/rise time: 800 ms / 50 ms at full load. Hold-up: 18 ms.
- Derating: natural convection only 70 % load (50 % at 60 °C); 100 % needs 17 CFM forced air.
- Note 5: "Heat Sink HS1, HS2 can not be shorted" (the heatsinks are at different potentials).

### FACT — PPQ-1003 internal block description (Russian distributor)
- Source: https://www.mean-well.ru/store/PPQ-1003A/
- Block diagram, as described there: EMI filter → rectifier → active PFC → main converter, with "PWM & PFC control", output rectifiers/filters, and O.V.P. detection. **PFC fosc 67 kHz, PWM fosc 134 kHz.**
- **NOT VERIFIED (deduction):** a PWM frequency twice the PFC frequency is consistent with the "-2" suffix of the FAN4803CP-2. Check against the FAN4803 datasheet.

### DEDUCTION — what this implies for the J18 symptom
- 5.3 V measured at 5.5 V sits at the top of the trim range, 0.25 V below the minimum OVP trip point. A start-up overshoot, or OVP-threshold drift in an ageing TL431/zener, could latch the supply off. Per the datasheet, only removing AC clears the latch.
- 3.3 V at 2.9 V is below even the 3.14 V minimum trim. This points at the 3.3 V mag-amp post-regulator (or its reset/control circuit), not at the main loop.
- The BT169D thyristor on the board is a typical OVP crowbar/latch part in Mean Well designs. **NOT VERIFIED:** its role on this board was not confirmed in any source found.
- Why replugging J18 makes it start is not explained by any source found. One hypothesis to test: the latch is held from the secondary side, and interrupting the load path releases it. Measure the BT169D gate/anode and the opto drive during a failed start.

### REPORT — Polish analogue: Mean Well SP-320-24 (FAN4801) failing to start because the output was set too high
- Source: https://www.elektroda.pl/rtvforum/topic3932342.html (solved, Nov 2022)
- Symptom: output LED came on for 0.5–1 s, then off. Replacing C32/C33 did not fix it. Heating C29 with hot air made it start.
- The FAN4801 supply pin measured 2.7–3.1 V. A replier quoted the datasheet: start-up/turn-off thresholds are 11 V and 9.3 V.
- Final finding by the owner: the output had been sitting near 28 V. Protection on ZD7/ZD8 tripped. **After trimming the output back to 24 V, it started every time, even with C29 cold.** He was also replacing C29 (100 µF/25 V, fan supply filter).
- Relevance: same Mean Well design style and same controller family (FAN480x). Supports re-trimming 5.3 V to nominal before replacing parts.

### REPORT — FAN4803 counterfeits
- Source: https://www.elektroda.pl/rtvforum/topic4171884.html (22 Apr 2026)
- A buyer wants an original through-hole FAN4803 because "Chinese counterfeits don't work, despite an identical look".

### REPORT — FAN4803 basic checks (generic PSU)
- Source: https://www.elektroda.pl/rtvforum/topic3573431.html
- Generic advice for a dead FAN4803-based 12 V/12.5 A supply: fuse, MOSFETs, high-power resistors, bulk capacitor voltage, voltage on FAN4803 pin 7. Low value for this case.

### REPORT — Russian: large Mean Well (PSP-500) with FAN4803, no schematic available
- Source: https://pro-radio.online/repair/4825 (2007)
- PSP500-R10 on FAN4803 (secondary side: HA17358, UC3902, M51957). After repair, the PFC started and immediately shut down on some protection.
- The board is double-sided, very dense, with a dark solder mask, so tracing it was "unrealistic". No schematic was posted. A replier said replacing was cheaper than repairing.

## Fault 2: FireWire Code 10

### FACT — HP: "scanner not found" bug in software version 3.0.1
- Source: https://support.hp.com/us-en/document/c00264132 (English; found during the Russian searches)
- Applies to "HP Designjet cc800ps, 815mfp and 4200 Scanner". Applies "only … on systems running version 3.0.1 Software".
- Cause: "If the jet image software is open when the lamp shuts off, the scanner not found message will be displayed and the touchscreen must be rebooted."
- HP's workaround: exit JetImage before leaving the unit idle. Otherwise "use a previous recovery CD version (prior to 3.0.1)" or reboot whenever needed.
- Relevance: the owner runs HP 3.0.1. This explains a "not found" state, though not necessarily a Device Manager Code 10.

### REPORT — Polish: VIA 1394 controllers and Code 10; TI/NEC preferred
- Source: https://www.elektroda.pl/rtvforum/topic3547220.html (solved, 2019)
- Repliers: most add-on FireWire cards use VIA, which "was problematic"; under Windows 7, "code 10 could appear and that was the end of it". TI controllers "rarely caused problems". Recommendation: NEC or TI.
- The original poster bought a 3-port NEC D72873GC PCI card and it worked first time (DV camera, not a scanner).

### REPORT — Polish: VIA controller, Code 10 under XP (unsolved)
- Source: https://www.elektroda.pl/rtvforum/topic406827.html (2005)
- The only suggestion was IRQ sharing, i.e. move the card to another slot. Weak.

### REPORT — Polish: Océ TCS 400 (Contex-built) appears and disappears in Device Manager
- Source: https://www.elektroda.pl/rtvforum/topic2623297.html (2013, unanswered)
- After working normally, the scanner is detected over FireWire, starts installing, vanishes, and repeats in a loop. The WIDEsystem icon disappeared; Scanner Agent/Maintenance do not see it.
- Already tried: other cables, other PCs (including off-network ones), an ExpressCard FireWire hub, reinstalling both the 1394 and scanner drivers.
- The owner suspected the scanner's interface board. Océ referred him to Contex; dealers had no parts.

### REPORT — Russian: HP 815mfp/4200 scanner Q1278A, "No scanner was found"
- Source: https://forum-monitor.net.ru/threads/345116/ (17 Jun 2010; only the opening post was retrievable)
- After power-on, all panel LEDs light, then: power LED steady, red "service" LED (person icon) blinks every 2 s, sheet LED blinks every 4 s.
- On the main board: right green LED D1 steady, left red LED D3 blinking. Cleaned; "all voltages normal". Asks whether it is the main board or a camera.
- No answer was visible. Useful as an LED pattern to compare with the Contex FSG/MTM/001 LED code table.

### FACT — Russian iXBT: XP SP2 1394 hotfix
- Source: https://forum.ixbt.com/topic.cgi?id=29:22075
- The thread summary for IEEE 1394 problems, Code 10 among them, says: on Windows XP SP2, install KB904412. Not applicable to Windows 2000; listed for the other test PCs.

## Other (camera/profile, equivalents, parts sources)

- **REPORT — HP 4200 = Contex GC67M (Q1280A); service pattern part numbers.** Source: https://www.elektroda.pl/rtvforum/topic3587194.html (2019).
  - Focus Adjustment Pattern Q1261-60037, superseded by Q1278-60012. Optical Adjustment Pattern Q1261-60038, superseded by Q1278-60013. About €300 from HP.
  - A reply says only original patterns work. Relevant to calibrating after the camera/light-profile error.
- **REPORT — Service/test program needed for 6th-gen Contex (FireWire/USB; OEMs Océ, HP, Calcomp).** Source: https://www.elektroda.pl/rtvforum/topic651099.html (2006–2010).
  - "Without this program I cannot adjust the cameras or diagnose the fault." Another user asks for the HP 815/CC800 software. No one supplied either.
- **REPORT — 815mfp System Recovery CD offered privately for 1500 zł (May 2025).** Source: https://www.elektroda.pl/rtvforum/topic4122165.html. HP support no longer helps with this model.
- **FACT — Russian parts listing.** "HP Q1278-60072 (Q1261-60001)" OEM power supply for DesignJet 815MFP/5500/4200/CC800PS, Moscow seller. Source: https://rektom.ru/orgtehnika-i-rashodniki/zip/elektronnye-komponenty/bloki-i-platy-pitaniya/hp-q1278-60072-q1261-60001-blok-pitaniya-designjet-815mpf-5500-4200-cc800ps-oem-en/
- **FACT — Polish Mean Well distributor.** PPQ-1003D listed as "Niedostępny" (unavailable). Sibling PPQ-1003B listed at 196,80 zł, also unavailable. Source: https://www.zasilacze-meanwell.pl/1774-ppq-1003d-zasilacz-do-zabud-100w-33v5v12v24v.html
- **NOT VERIFIED (snippets only):**
  - A "Mean Well PPQ-1003-R4 Power Supply PCB Q1277-60090" listing at svship.com. Q1277 may be another HP scanner family's number.
  - A Mexican listing of a "generic PPQ-1003-R4 100W HP" supply.
  - A ceneo.pl price of 196,80 zł for PPQ-1003D.
- **Equivalents:** nothing new beyond the brief (GC67M = 4200 42", confirmed by the elektroda thread title).

## Searches run

| # | Query | Language / tool |
|---|---|---|
| 1 | PPQ-1003D блок питания | RU / Firecrawl |
| 2 | PPQ-1003 zasilacz | PL / Firecrawl |
| 3 | Mean Well PPQ-1003 схема | RU / Firecrawl |
| 4 | site:monitor.net.ru PPQ-1003 | RU / Firecrawl (0 results) |
| 5 | site:elektroda.pl PPQ-1003 | PL / Firecrawl (no relevant results) |
| 6 | elektroda.pl Mean Well PPQ-1003 zasilacz nie startuje | PL / WebSearch |
| 7 | "PPQ-1003" ремонт блок питания не запускается | RU / WebSearch |
| 8 | elektroda Designjet 815mfp skaner | PL / Firecrawl |
| 9 | skaner Contex FireWire nie wykrywa | PL / Firecrawl |
| 10 | сканер Contex FireWire не определяется | RU / Firecrawl |
| 11 | "Designjet 815MFP" elektroda.pl System Recovery CD-ROM Scanner 4200 | PL / Firecrawl |
| 12 | poszukaj.elektroda.pl: ppq-1003, contex, fan4803, designjet-815, mean-well-ppq, ppq-100, skaner-contex, mean-well-schemat, firewire-kod-10, hp-815 | PL / elektroda's own search |
| 13 | FAN4803 Mean Well ремонт не запускается | RU / Firecrawl |
| 14 | Mean Well PPT-125 схема OR PPQ-100 схема блока питания | RU / Firecrawl |
| 15 | HP Designjet 815mfp сканер ремонт | RU / Firecrawl |
| 16 | Contex Chameleon 36 OR "Cougar 36" сканер ошибка | RU / Firecrawl |
| 17 | широкоформатный сканер Contex FireWire "код 10" | RU / Firecrawl (0 results) |
| 18 | "Запуск этого устройства невозможен" "код 10" IEEE 1394 сканер | RU / Firecrawl |
| 19 | "PPQ-1003" плоттер OR сканер OR HP | RU / TinyFish |
| 20 | Q1278-60072 | any / TinyFish |
| 21 | allegro Mean Well PPQ-1003D | PL / TinyFish |
| 22 | printeros.ru Contex сканер | RU / TinyFish |
| 23 | сканер HP Designjet 4200 OR 815mfp "No scanner was found" OR firewire | RU / TinyFish |
| 24 | zasilacz Mean Well startuje dopiero po kilku próbach elektroda | PL / TinyFish |
| 25 | схема Mean Well PPT OR PPQ OR PD-110 OR PT-65 блок питания радиокот OR cxem OR monitor | RU / TinyFish |
| 26 | Mean Well PPQ-100 OR PPT-125 OR PPQ-1003 schemat zasilacza | PL / TinyFish |
| 27 | сканер Contex HP Designjet ремонт блок живлення OR FireWire форум | UK / TinyFish |
| 28 | TSB43AA82 OR "IEEE 1394" широкоформатный сканер Vidar OR Contex OR Oce не видит компьютер | RU / TinyFish |

## Not found

- **No schematic** of the PPQ-1003, PPQ-100, PPT-125 or other PPT/PPQ siblings on Russian, Ukrainian or Polish sites. elektroda.pl's own search returns zero hits for "PPQ-1003" and "mean well ppq".
- **No Russian, Ukrainian or Polish thread about a PPQ-1003D** (or Q1278-60072) that starts intermittently.
- **No thread in these languages describing the 815mfp/4200 Code 10 fix.** The only same-family FireWire threads (Océ TCS 400 on elektroda, Q1278A on monitor.net.ru) are unanswered.
- **No Ukrainian-language results** on Contex scanners, PPQ-1003 or the Code 10 issue.
- **Not reached or nothing found:** radiokot.ru, cxem.net (generic PSU articles only), 4pda, printeros.ru, forum.trzepak. allegro.pl had only unrelated Mean Well listings.
- **No source** for TSB43AA82, IMDB01, SUCF01 or Q1278-60015 in these languages.
- monitor.net.ru threads load only partially (robots/tunnel blocks); only the opening post of thread 345116 was readable.
