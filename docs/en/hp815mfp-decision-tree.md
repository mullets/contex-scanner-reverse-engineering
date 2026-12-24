# 72 — Decision tree for Monday's bench, 7 Dec 2026

*Translated from [docs/pt-BR/hp815mfp-arvore-de-decisao.md](../pt-BR/hp815mfp-arvore-de-decisao.md). "rel." refers to reports 01–79 in `research/noite-2026-12-06/` (Portuguese).*

> **Update, 24 Dec 2026 — read first.** This document is from 6–7 Dec, the fault-finding stage. Since then: **Code 10** was solved (the scanner does not answer at S400; XP forced to S100: [how we solved it](firewire-code-10-how-we-solved-it.md)); the **camera without signal** was the lamp harness unplugged (15 Dec, 19:02); **start-up** works on an ATX supply (the PPQ-1003D is gone); **100-50195** cleared with Erase Parameter Blocks; and the scanner **scans through JETimage** since 18 Dec. Current situation: [status, Dec 2026](hp815mfp-status-2026-12.md). The text below is kept as history; do not repeat tests from it without checking the [test log](../pt-BR/hp815mfp-registro-de-testes.md).

## Summary
1. Nothing gets written today. Zero-cost, read-only tests first. Then those needing the console or oscilloscope. Purchases only at the end of the day, depending on the result.
2. Start-up (A): on a failed start, the supply works (+5 = 4.95 V). The leading clue is the rise shape or the board's reset, not the voltage level (DEDUCTION, rel. 24). The key test is pin 110 (RESET) on a bad start.
3. Code 10 (B): the panel shows an error at every boot. With a "latched" error, the firmware is visible on FireWire but refuses commands (FACT, rel. 14). Leading clue: Code 10 comes from that scanner error, not from the VIA chip (strong DEDUCTION, NOT VERIFIED).
4. Hawk (C): photos, Power LED, `lsusb` and SCANdump. Without writing anything.
5. SKD panel always connected: the risk is **confirmed** in the firmware (rel. 79).

Legend: **F** = FACT (source in parentheses) · **D** = DEDUCTION · **NV** = not verified · "rel." = report in that folder · Risk: 0 = none, B = low, M = medium.

---

## 0. Rules that are never broken (read before plugging in)

1. **This scanner's SKD panel always connected and well seated**, including on every J18 reseat and during the staged bench. Never another scanner's panel. If the switch reading differs from the stored one, the firmware writes default values and erases stitching and calibration. Without a panel, 3 of the 4 possible readings erase (F, firmware 0x37E12–0x37EAE, rel. 69 and 79). Error 147 does not prevent the write (F, rel. 79).
   - With the console: on **every** start, check `Switches: KBD: 1Bh`. A different value, `ERROR 147` or `Using stored KBD switch setting`: unplug and check the panel cable before continuing.
   - The write only happens after the console shows text. A silent console = nothing written (F, rel. 79).
2. **Double backup before any write.** Monday has no writes. At the start of each session, save `show pmb` and `show saferam` as text, on 2 devices, with SHA-256 (`backups/README.md`). This is only a text copy: there is no flash image yet (F, `backups/README.md`).
3. **Never TTL level on J12.** It carries −5.6 V (MEASURED). Only a real USB-RS232 cable (FTDI + DB9) or a MAX3232 module. No USB-TTL, ESP32, Arduino or logic analyser directly on J12 (rel. 14 and 68, `research/j12-console/03`).
4. **Do not touch** the ID switch (DIP Scanner ID), nor SW7 (boot), SW8 (card-reader self-test), SW1 or SW2 (rel. 13 and 15).
5. **Only whitelisted commands** (since 6 Dec including `show readjust`, report 80), and only through `j12_console.py`: phase A only listens, phase B uses `--interativo`. Nothing starting with a digit, `+ / * -` (hidden menu: no test is read-only, F rel. 56). Forbidden: `selftest` (including `noerr`), `set err`, `reboot`, `cold boot`, `boot mode`, `erase…`, `store…`, `delete saferam`, `show lm`, `adjmethod`, `show dummy`. On Linux: no `sg_raw`, WRITE BUFFER or SEND DIAGNOSTIC. On the PC: no Scanner Maintenance, firmware, Erase Parameter Blocks, and no changing timer or power in WIDEsystem.
6. **Supply primary forbidden** (about 400 V). Measure only the secondary, with ground on a confirmed GND. To open the supply: unplug, wait 5 min, discharge with 10 kΩ 5 W and confirm 0 V. A USB oscilloscope puts the PC's ground on the probe: use a laptop on battery. One instrument at a time (oscilloscope without the Mac connected).
7. **Starts from the wall socket.** Reseating J18 under power damages the contact (Molex; rel. 12 and 24). Use it only when the test asks, counting each time.
8. Photograph before touching. Remove the serial number from any log or dump before sharing.

**Conflicts between sources (resolved here):**
- Rel. 15 lists `show lm` and `adjmethod` as "read-only". **They are not.** The whitelist rules: `show lm` talks to the LM board and `adjmethod` writes.
- Swapping cables J13↔J14 is in the plan (Block 4), but rel. 15 warns that the correction may write a profile. **Postponed until after the backup.**
- Test Mac: **white iMac** (confirmed by Rafael on 6 Dec). White Intel iMacs have 32-bit EFI: Linux must be i386, or boot in legacy mode through Boot Camp (Option key).
- On macOS, no SBP-2 login is expected (F, rel. 34). "Step 0" of `kit-xp-imac.md` is out of date.

---

## A. Hard start

Starting points:
- On a failed start, +5 = 4.95 V. The ATX always starts, even with +5 = 4.65 V and +3 = 3.16 V (F, test log, lines 2 and 3). So it is not a voltage threshold (D).
- In the ATX test, the harness's original VH plugs were fed through jumper pins (F, photo 7a04b9bd, rel. 12). So the J18 side was the same in both cases. The J18 contact weighs less; the PPQ's CN2/CN3 contact remains suspect (D). **Confirmed by Rafael on 6 Dec (T1): the ATX fed the harness's original plugs.** With the same J18, the ATX always starts and the PPQ does not: the cause lies in the PPQ (rise or CN2/CN3) or in the board's reaction to its rise, not in J18 (D).

| Node | Test | Result → meaning | Next step | Cost · time · risk |
|---|---|---|---|---|
| **A1** | On a failed start, touching nothing: look at the Power LED and press the Power key. Film the panel and SUC at 60 fps with sound. Listen to the PPQ with a plastic tube (rel. 24 T0, 71, 74) | Red LED and the scanner starts with the key → software shutdown (H9, D) · Ticking → the supply tries to start and gives up → PPQ primary (rel. 07, step 2) · Silence and LED off → supply stable, board does not start | H9: note and stop. Tick: go to A8 and rel. 07. Silence: A2 | 0 · 15 min · 0 |
| **A2** | Off, J18 out: loupe on J18 and CN2/CN3. Resistance of each rail to GND. Element between 5V_CAM and +5 (ohms and diode, both ways). CPU pins 109/121/127 to +5/+3. Pin 110 to IC57, IC4 and nearby passives, to find what generates RESET and a safe point to measure (rel. 23 §3.3–3.4, rel. 12 matrix) | Short → stop and investigate · Pin 110 connected directly to a leg of IC57 or IC4 → RESET comes from an IC (rel. 48's external supervisor drops off the list) · Connected only to R/C → RC network (rel. 48's supervisor is possible) | A3 | 0 · 40 min · 0. Never touch the CPU pin with the probe (0.635 mm pitch): use a passive. The 110 × 109 doubt is real (F, plan) |
| **A3** | T2: off-time of 5 s, 1 min and 10 min before switching on again (5 starts each). T3: J18 out, supply on, measure +3 and +5 on the loops. Repeat some starts **without the FireWire cable** (rel. 24, rel. 58) | Fails only with 5 s → residual charge (H5, probably not) · +3/+5 above ~0.5 V with J18 out → the board is fed through another cable (H4) · Improves without the FireWire cable → backfeed through the cable | A4 | 0 · 30 min · B (T3 is a live measurement, secondary only) |
| **A4** | **Pin 110 with a multimeter** on a good start and a bad one (rel. 23 §3.4 items 5–7) | Good ~0 V (normal) · Bad **~5 V** → CPU held in reset: fault in the reset generator or a rail it watches · Bad **~0 V** → reset released and CPU stuck: ramp, memory or boot | ~5 V: A6, focus on RESET. ~0 V: A6, focus on the rails | 0 · 15 min · B. **The most valuable test of the day** |
| **A5** | Console, phase A (if the RS-232 cable has arrived): record a good and a bad start from the socket (`research/j12-console/03`) | Bad one **silent** → stuck before the `err` task: reset, CPU or flash · Bad one with text → the CPU ran; see the last line · `Switches: KBD` other than 1Bh → rule 0.1 | Silent: A6. With text: branch B2 | 0 · 30 min · 0 (listen only) |
| **A6** | Oscilloscope (if it arrived): T4 = RESET + 5V_CAM; T5 = 5V_CAM + +3, then +5 + +3; T6 = the same captures with the ATX. Minimum goal: 5 good and 5 bad, same setting (rel. 20 and 24) | RESET short or missing only on bad ones → reset sensitive to the rise (H1) · Step or dip in the ramp → H2 · +3 above +5 at the start → rise order (H4) · Ramps and RESET identical on good and bad → contact (H7) or coincidence | H1, H2 and H4: A9 (relay). H7: A8 | 0 (instrument on its way) · 60–90 min · B |
| **A7** | Staged bench, board in place, original PPQ: disconnect J13–J16, then the LME, then the IMDB; 10 starts per stage. **SKD panel always connected** (rel. 69) | The fault disappears at a stage → the last load removed is involved (start-up current, reverse feed or contact) · Fault with only SUC + panel + card → the problem is the SUC or the PPQ | Remove the SUC to measure the back only in the second case. Use the **spare** SUC first | 0 · 60 min · B. Without the IMDB, 60-29/60-32 and the fault loop appear: expected (F, rel. 58) |
| **A8** | T9: drop in mV per pin of CN2/CN3 and J18, with the board running. Loupe on the CN2/CN3 solder joints (Contex bulletin FSF/TSB/002). Wiggle the harness with the scanner on (rel. 13 and 24) | Hundreds of mV on a pin, a crack ring or a restart on wiggling → contact (H7) | Redo the CN2/CN3 solder joints and crimp new terminals (worth doing anyway) | 0 · 20 min · B |
| **A9** | *(purchase)* T7: test load of 2.5 Ω/25 W on 5.3 V and 56 Ω on 12 V; 20 starts with and 20 without (rel. 24, rel. 07 §0.2) | Starts every time with the load → minimum load (H3): leave the load fitted | Not solved: T8 | ~R$ 30–40 · 1 h · B (it heats) |
| **A10** | *(purchase)* T8: delayed-start relay (~2 s) between the PPQ and J18, on a Mini-Fit extension, with T7's load on the supply side. Version B (MOSFET) gives a clean, adjustable ramp (rel. 24, 43) | 20/20 → the cause is the rise shape or order: keep as a provisional fix · Improves without reaching 20/20 → automatic restart with ESP32 (rel. 47) · No effect → H7 or H9 | Final: ATX + modules (~R$ 120, [cheap PSU solution](cheap-psu-solution.md)) or psu-v2 | R$ 110–190 · 2–3 h · M (J18 pinout NV: confirm first) |

---

## B. Code 10

Starting points:
- Code 10 on 3 PCs, 2 IMDB boards, 2 ports and 2 cables, also in boot mode (F, test log, line 10). Also on HP's original PC with Windows 2000 and a VIA card (F, rel. 31 and 37).
- The iMac with TI FireWire lists the scanner (F, test log, line 15).
- The panel shows Diagnostic + 2 blinks (F, test log, line 6). A "latched" error puts the firmware in the `ini system failed to initialize` loop. In that state the scanner accepts LOGIN, INQUIRY and TEST UNIT READY, and the other commands return a hardware error (CHECK CONDITION, key 4) (F, rel. 14).
- The VIA chip is a weak suspect: no erratum or report condemns it for SBP-2 (F/D, rel. 27).

| Node | Test | Result → meaning | Next step | Cost · time · risk |
|---|---|---|---|---|
| **B1** | A1's video: which LED blinks, **Ready or Wait**, and how many times | Ready 2x → camera board (40-xx, latched → loop, F rel. 14) · Wait 2x → 30-141, light profile (whether it locks boot: NV) | B2 | 0 · 5 min · 0 |
| **B2** | Console with the FireWire cable connected. Phase A: look for `ini system failed`, `pss FATAL_ERROR`, `CBs missing`, `ERROR` lines, `Setting old errors:`, 60-85, `IMDB board with IEEE1394 present`, `pfi1 bus reset` (field "error code"), `pfi1 SBP LOGIN`, `auto bus reset` every ~20 s. Phase B: `who are you`, `show errors`, `show scsi status` (without cable, with cable, after Code 10), `show status`, `show saferam`, `show pmb`, `show trace` (rel. 14, 56, 59) | Loop + error → **treat the error first**: Code 10 is probably a consequence (D) · `pss CONTINUE: INITIALIZING->WARMING_UP` without error → normal boot, Code 10 has another cause · Login sought without reading the EUI-64, or "error code" other than 0 → IMDB/J21 interrupt (H1/H2, rel. 33) | Error: identify it (camera, LM, card) with `analysis/pt-BR-raw/erros.md`. Normal boot: B3 and B4 | 0 (with the cable) · 45 min · 0 |
| **B3** | macOS, Block 5 of the plan: `system_profiler` and the `ioreg` commands; run `ioreg` 3 times, 10 s apart | Nothing appears → hardware (cable, PHY, IMDB) · Correct values (0x0008C3, 0x609E, 0x010483, 0x0104D8) → good ROM · Disappears and returns every ~20 s → firmware reset loop confirmed | B4 | 0 · 30 min · 0 |
| **B4** | Linux on a USB stick on the same Mac: `dmesg`, `xxd` of `config_rom` (CRCs from rel. 35), `sg_inq`, `sg_turs`, `sg_requests`, with the console logging (plan, Block 6) | `logged in` + `sg_requests` with **sense key 4** → the scanner is latched in error: confirms H4, Code 10 comes from it · Login ok and clean sense → **scanner good, the problem is Windows** · `ORB reply timed out` 5x / `failed to login` → the scanner does not answer (state or IMDB) · `failed to reconnect` → 1 s window missed (rel. 34) · Does not enumerate → hardware | H4: back to the error (B2). Scanner good: B5/B6. Hardware: TPBIAS, second IMDB, J21 (rel. 39) | 0 · 45 min · 0 |
| **B5** | XP on the iMac (Boot Camp), as Administrator. **Before any driver:** hardware IDs (expected `SBP2\CONTEX__&HP_815MFP_______&CMDSETID104D8`) and the code without a driver. Turn on the setupapi log; `devcon stack`; Event Viewer, source `sbp2port`. A single package: WIDEsystem 3.9.1 (.zip). Open the program less than 20 s after the scanner appears (rel. 34, 35, 36, [xp-kit-imac.md](xp-kit-imac.md)) | Code 28 without a driver → normal · **Code 10 without any package** → the failure is in the login, no INF fixes it · `SCANNER_BOOT` in the ID → boot mode · `sbp2port` event 9 → timeout · Works → **SCANdump immediately** (first real backup), 2 copies | Worked: provisional station. Failed like the VIA: scanner side | 0 · 1–2 h · B |
| **B6** | VIA PC, only afterwards: Event Viewer (`sbp2port`). If there is Windows 10: Kernel-PnP event 411 / `pnputil /enum-devices /problem`. PCI latency in the BIOS (32 or 64), another slot, Linux on the same PC (rel. 27, 36) | `0xC00000B5` → timeout, scanner side · `0xC0000010` → driver or command · Linux logs in on that card → the VIA chip is innocent | Only buy a TI card if the scanner logs in on Linux and fails only on VIA | 0 · 1 h · 0 |

---

## C. Hawk-Eye G36 (short block)

Same rules: Scanner ID switch and DIPs untouched; do not flash firmware 79; no Scanner Maintenance 2.1; no timer or power changes in WIDEsystem (rel. 16, 54).

| Node | Test | Result → meaning | Cost · risk |
|---|---|---|---|
| C1 | Photograph the "SMPS type 2" label, terminal block TB2 and **which connector** gets reseated (rel. 24 T10) | Supply connector (TB2 or SUF input) → reset on +5 or rise order · LMF connector → +3. The supply is not a PPQ (F, rel. 16): a common cause in the controller is plausible (D, rel. 49) | 0 · 0 |
| C2 | On a failure: Power LED | Red → software off (hold the Power key) · Off → real failure · All on and static → stuck in Init | 0 · 0 |
| C3 | Linux on a USB stick + USB cable: `lsusb` on a good and a bad start | `0CEF:0050/0051` → firmware running · `0CEF:0000` → boot mode · **Nothing** on the bad one → the board did not run firmware: reset or voltage order (D, rel. 54) | 0 · 0 |
| C4 | Multimeter on good and bad: TB2 (5.3 / 12.5 / 24 V), LMF TP8 (3.3 V), SUF "+3", "+5", 5V_CAM. Oscilloscope: the same pair as on the 815mfp (+3 and 5V_CAM) | Compare good × bad, as in A6 | 0 · B |
| C5 | XP + WIDEsystem 3.6.3 (.zip) over USB → **SCANdump first** (2 copies, not published). Delete old dumps and make a new one | 30-141 (camera B) in the dump → artefact: the Hawk only has camera A (F, rel. 16) | 0 · B |

---

## Minimum shopping list (week of 7 Dec, Brazilian shops only)

| Item | What for | Price seen | When |
|---|---|---|---|
| USB-RS232 cable with FTDI chip + female DB9 with terminals + Dupont jumpers ([shopping-sunday.md](shopping-sunday.md)) | J12 console (A5, B2, rule 0.1) | R$ 142–250 + R$ 27–32 + ~R$ 10 (Mercado Livre) | **Now**, if not yet arrived |
| 2.5 Ω ≥25 W resistor (on a heatsink) + 56 Ω 10 W | T7 load (A9), also used in T8 | R$ 30–40 (rel. 43) | This week |
| Delayed-relay kit: 12 V timer, 40 A relays with harness, IRLB3034, passives, Mini-Fit 2x4 extension with **genuine Molex** terminal on the J18 side | T8 (A10) | R$ 110–190 (rel. 43; IRLB3034 price NV) | **Only if** A4/A6 point to ramp or reset |
| Optional: 8-channel FX2 Saleae clone + clips; freeze spray + black electrical tape | Long capture, cold/heat test (rel. 46, 68) | R$ 100–150; ~R$ 30–50 (NV) | Not needed for Monday |

## What NOT to buy now

- TI FireWire card (R$ 520–550): only if the scanner logs in on Linux (B4) and fails only on VIA.
- Any "USB↔FireWire cable/adapter" (does not work with SBP-2) and Apple's Thunderbolt adapter (rel. 38).
- New PPQ (R$ 2,056, Printertec), recap kit and FAN4803 (counterfeits exist) before the oscilloscope (rel. 07, 08).
- Camera parts, belt, calibration sheet, Nextimage (rel. 15, 22).
- Thermal camera: rent only if A8 does not settle it (rel. 46). DSLogic, PCILynx or nosy card, SCSI card without the IMDA, PowerPC Mac, server supply (the ATX is enough), X-ray (risk to the flash) (rel. 33, 42, 32, 45, 70).
- Arduino MOSFET module (switches the negative) and generic Mini-Fit kit for the J18 plug (rel. 28, 47).

## Bring back

Named videos (`YYYYMMDD_tryNN_PPQ_failed`), good/bad table with voltages and pin 110, J12 `.log` and `.bin` logs (with `Switches: KBD`), `show pmb` and `show saferam` as text with SHA-256, the Mac's `fw_*.txt` files, Linux `dmesg`, the Hawk's `lsusb` output and the photos (J18 front and back, CN2/CN3, the Hawk supply's label).

## Sources
Reports 01–74 and 76–79 in that folder (75 and 80 did not exist). Most used: 03, 07, 12, 13, 14, 15, 16, 20, 23, 24, 27, 33–36, 43, 47–49, 54, 56–59, 68, 69, 71, 74 and 79. From the repository: `docs/pt-BR/hp815mfp-roteiro-de-bancada.md`, `hp815mfp-registro-de-testes.md`, `kit-xp-imac.md`, `compras-domingo.md`, `solucao-barata-fonte.md`, `research/j12-console/03-procedimento-de-bancada.md`, `tools/console/comandos_seguros.txt`, `backups/README.md`. And `PENDENTES.md`, whose only pending item, sheet 6798G016 = 6779G014, was already resolved and does not affect Monday.
