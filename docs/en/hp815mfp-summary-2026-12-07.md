# HP 815mfp — summary of 7 Dec 2026

*Translated from [docs/pt-BR/hp815mfp-resumo-2026-12-07.md](../pt-BR/hp815mfp-resumo-2026-12-07.md). Historical; the scanner works since 18 Dec — see [status](hp815mfp-status-2026-12.md).*

> Later documentary complement to that bench day: [supply, TI chipset and new tests](../pt-BR/hp815mfp-firewire-alimentacao-2026-12-07.md) (Portuguese). It does not represent additional measurements.

Details, measurements and logs: [test log](../pt-BR/hp815mfp-registro-de-testes.md) and [`logs/console/`](../../logs/console/).

## What changed that day
1. **J12 console working.** RS-232 at 111607 baud with an FTDI adapter (pin 3 = TX, pin 1 = ground, pin 2 = RX). First full boot read as text.
2. **Vagner's boards (SUCF01 + IMDB):** everything passes except the camera FPGA load: ERROR 40-76 with cameras connected, on any camera, port, cable or supply. Probable cause: FPGA package **0026** (Altera camera) with **CBIA** cameras (Xilinx).
3. **Our main board (SUCF00) + Vagner's IMDB:** FPGA package **0021**, "Loading FPGA CB... OK", "CBs found: AB". The cameras deliver images ("Adjust OK" in colour and B&W). Windows went from **Code 10** to **Code 1** and recognised the Contex driver.
4. **On our board's boot the firmware rewrote the PMB** with factory defaults ("PMB format has changed (3->2), writing default PMB values"). This scanner's own values (stitching, cameras) were lost: recalibration is needed.
5. **Extended Thickness mode** was on (thickness levers out): it blocked the start-up adjustment. Fixed by pushing both levers.
6. **White background plate** was missing (it had gone to the HD Ultra). The HD Ultra's (6729D812R01) was refitted, temporarily.
7. **Current error: 32-144/32-244 (stitching).** Camera A does not find the wire; B finds candidates. Main suspicion: camera A out of position (it had been removed and refitted).
8. **Configuration DIP switch** checked: 1 ON, 2 OFF, 3 ON, 4 ON, 5 OFF, 6 ON, 7 OFF, 8 OFF (= D2h; 6 ON selects CBIA). It is correct.
9. **`halt adjust on` written** at 16:00 so the scanner stops repeating the adjustment and the PC can connect (SCANtest 6 Test 9 / Scanner Maintenance).

## Flash writes made that day
| When | What | Who |
|---|---|---|
| Boot 6 (afternoon) | PMB rewritten with defaults (format 3 → 2) | the firmware, on its own |
| 16:00 | `halt adjust on` (PMB field +0x2BC) | Rafael, decided in the session |

## Pending
- Attach the text of `show pmb` and `show saferam` from 16:00.
- See whether the scanner stops at the first stitching error and whether Windows connects.
- SCANtest 6 Test 9: images of the stitch wire and camera A centring; then Scanner Maintenance.
- Test our IMDB (FireWire board) in place of Vagner's.
- Final white plate for the 815 (dimensions and material of the original).
- Rules: only the console tool for typing; no touching cables with the scanner on; do not open the lid or glass during adjustment.

## Afternoon (16:20–17:16)
- XP on the iMac (SP3, WIDEsystem 5.0.1 build 61487, the last version for XP, Agere FireWire) also gives **Code 10**. Event Viewer shows sbp2port with C0000185 (I/O error).
- `show trace` dumps the boot history kept in RAM without restarting. The text backup of the PMB and SafeRam was saved.
- `set trace level` **writes to flash** (confirmed in the firmware). Rafael wrote sci=3 (write counter 1016 → 1017).
- Vagner's IMDB disappeared ("IM board NOT present", ERROR 60-29/60-32, panel with diagnostic + Ready 4x). Its connector has **verdigris**.
- **Our IMDB is detected and enumerates on Windows:** partial operation, no login demonstrated. With sci=3 the full Config ROM appears, in SBP-2 format (scanner, type 06, model 37).
- TSB43AA82 registers read through the console: the chip is not "busy" and the Management Agent is on and free. `show scsi status`: no active login recorded in that snapshot, counters shown at zero. **We did not observe a login received/accepted on the scanner; a capture on the host is missing to know what it transmitted.**
- The IMDB was unscrewed. After fixing it to the chassis, 3.20–3.35 V and 5.32 V were reported. There is no comparable oscillogram that certifies stability or rules out fast noise; the login is still missing.
- **CRC discrepancy reported by the project** (written EBE1, expected 848B); not independently recomputed in this revision. The other CRCs were recorded as correct. Hypothesis still not demonstrated: rejection by the host. The later documentary review also prioritises power/reset; the full CRC cannot be reproduced from the public logs with the GUID omitted.

## Flash that day (updated)
| Time | What | Who |
|---|---|---|
| boot 6 | PMB rewritten with defaults by the firmware | firmware |
| 16:00 | halt adjust on | Rafael |
| ~16:45 | set trace level sci 3 | Rafael |

## Next steps (as of 7 Dec)
1. Original panel PC (Win2000) with our grounded IMDB: does it connect or give Code 10?
2. **Original PPQ-1003D supply (not done that day):** measure the rails' **rise** at start-up and the **ripple** of 3.3 V and 5 V with an oscilloscope, at J18 and at the IMDB's +3.3V_A1 (or record the rise with tools/esp32-monitor). Solve the start-up problem. Then, if needed, power through the DC-DC solution and repeat Disable/Enable.
3. Test the CRC hypothesis: see whether another system (Linux, or Mac OS X with the SBP-2 tool) logs in.
4. Clean the verdigris on Vagner's IMDB and test again.
5. Camera A (stitching) still pending.

## Evening (19:40–20:00)
- **Photos in Git:** Rafael's main board (hardware/photos/2026-12-07_suc-rafa, 18), camera A (…_camera-a, 4), camera B (…_camera-b, 4), Vagner's SUCF01 (…_suc-vagner, 5, with a table to tell them apart), bench (…_bancada, for forums).
- **[fact]** Both camera boards (CBIA06(L), 6733E-05; serials A 8095570085, B 8095570081) have the same resistor + wire soldered over the pads next to the flat-cable connector. **[deduction]** a standard modification (ECO), not an improvised repair; function unknown.
- **[fact]** To tell the main boards apart: lower APEX 306712B196 (Vagner) × 605218B070 (Rafael); CPU KU80386EX25 (Vagner) × replaced QU80386EX25 (Rafael).
- **J12 → DB9 diagram** with an FTDI USB-RS232 adapter: hardware/maps/j12-db9/.
- **Study 04 (cameras):** from the logs, each camera covers ~640 mm (CCD 3×10680, 424 dpi), not the Tx 36's 466.7 mm. **[deduction]** target 6779D127 does not suit width/centre on this scanner; focus target 6779D216 does. Most likely cause of "0 wires" on A: the wire falls in the masked band (>9714 px); ~7 mm is enough. The alignment step-by-step needs this caveat; "6779D126" is 6799D116.
- **Rafael still suspected the supply** as the cause of everything, including FireWire. Against: identical Code 10 with the original supply and the ATX, and after grounding; everything else works. For: intermittent start, IMDB 5 V a bit high (5.17–5.32 × 5.0–5.2), ripple never measured, and the ATX tested was out of range. Decisive test: ripple on the IMDB's 3.3/5 V with the DSO152 + FireWire with a supply within range + Linux on the iMac.
- **Copytechnet post** approved by Rafael ("go ahead and post"); stuck at the Cloudflare check, waiting for him to click.
- In progress: 10 studies of the main board (research/placa-suc-rafa/), 2 of camera A (research/camera-a/), 3 from the night (research/noite-2026-12-07/01–03) and the guide **firewire-teste-pelo-console.md**.
- **[fact, Rafael, 21:16]** That day's IMDB measurements (3.17–3.35 V; 5.17–5.32 V; R34 5.20–5.35 V) were taken with **Rafael's PPQ-1003D** (the recapped one). Correction: the 2.9 V cited in Trello is the old 2024 measurement, before adjustment (see [equivalents and errors](equivalents-and-errors.md)), not from that day.
- **[fact, Rafael, 21:24]** On the main board, the 1st camera connector from the edge (next to J18) takes **camera B** (left, fixed); the 2nd takes **camera A** (right, motorised). 3rd and 4th empty. Still to read on the silkscreen which number J13–J16 is the 1st. Map: hardware/maps/cameras/cameras-qual-e-qual.png.
- **Origin of the J18 tip [fact, Copytechnet, thread 70307 "815mfp won't turn on", ~Dec 2022]:** post #10 by Plotterguy (second 815): unplugging the main board on the right-hand side made the fan and lamp run; replugging made the scanner boot (then "SUA/SCU board error" appeared). Kiran Otter: the supply is "notoriously bad", replace it "before anything else"; on one of his units, a bad contact on the scanner-side FireWire caused the problem. No confirmed solution in the thread. Reply draft: [copytechnet-reply-thread-70307-draft.md](copytechnet-reply-thread-70307-draft.md).
- **[fact, Rafael, 21:38]** Vagner's scanner worked, sat idle and then **would not start** (same symptom as ours). [deduction] Reinforces the supply (aged capacitors) as the start-up cause; does not prove it causes Code 10. Still to know whether his FireWire communicated after start-up.
- **[fact, Rafael, 21:40]** When Vagner's scanner started, FireWire communicated; he used it. [deduction] Start-up failure and working FireWire coexisted there, so the bad start alone does not explain our Code 10. Vagner's set is a reference that worked: ask for the firmware version (Executable/build), WIDEsystem and Windows on his panel.
- **Copytechnet posts published (22:00, approved by Rafael):** CAMP thread 1648425 (#4, with 4 images: bench, J12→DB9, camera map, resistor on the cameras; text reformatted later) and thread 70307 (#17, questions to Plotterguy and Kiran about supply × "No scanner found").
- **Evening FireWire studies (research/firewire-2026-12-08/01–10):** three independent studies (01, 05, 07/08) conclude that no login request reached the chip complete; the wrong bus-info CRC was reproduced (the routine uses 0x0420 quadlets, in 6G_1094); macOS attempts the login on its own (09); decisive test: Linux on the iMac (04) or macOS + ioreg, always with the J12 console logging.
