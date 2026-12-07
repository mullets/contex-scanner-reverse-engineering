# 10 - FireWire (IEEE 1394a) trouble vs. supply noise: evidence for and against

> **7 Dec update:** historical research, superseded for bench work by the [current plan](../../docs/pt-BR/hp815mfp-firewire-alimentacao-2026-12-07.md). A complete TI manual for TSB43AA82/82I was found in a mirror, and official errata SLLZ012 was checked; see [sources](../firewire/2026-12-07-fontes-ti.md). Enumeration/login do not certify the whole scanner. Separate interface power injection is deferred until backfeed paths are mapped.

Versão em português (principal): [10-firewire-and-supply-noise.md](10-firewire-and-supply-noise.md)

## Resumo (pt-BR)

- A hipótese "ruído ou tensão baixa da fonte atrapalha o FireWire" **não fica provada nem refutada** pela literatura; ela é plausível em princípio, mas o sintoma observado (o Windows lê o nome do aparelho e depois dá Código 10) não é o sintoma típico de PHY/relógio/alimentação ruim descrito pela TI.
- Documentos da TI exigem relógio de 24,576 MHz dentro de ±100 ppm, alimentação do PLL filtrada (ferrite + capacitores) e reset de pelo menos 2 ms após a alimentação estabilizar. Falha de relógio aparece como CRC errado em pacotes **longos**; pacotes curtos (leitura da config ROM) podem passar.
- Como a config ROM é lida corretamente em 3 PCs, o PHY, o TPBIAS, o cabo e a porta estão funcionando pelo menos para pacotes curtos. Porta queimada por hot-plug ("late Vg") normalmente não enumera nada.
- Código 10 significa só que um driver da pilha recusou o IRP de partida. O motivo real precisa ser lido: "Problem status" (Windows 8+), trace do 1394ohci (Windows 7) ou, melhor, o dmesg do Linux com `firewire_ohci debug=3`.
- Há relato independente de um 815mfp **sadio** que só funcionava no PC original com Windows 2000 e travava com sbp2port em XP/Vista/7; ou seja, driver/pilha do Windows é uma causa concorrente forte.
- A folha de dados pública do TSB43AA82A (SLLA205) tem só 7 páginas, sem tabela elétrica; os limites numéricos abaixo vêm de PHYs 1394a irmãos da TI e estão marcados como tal.
- Teste decisivo: alimentar o scanner (ou só a placa FireWire, 3,3 V) com fonte limpa e repetir a captura no Linux. Se o login SBP-2 continuar falhando igual, a hipótese da fonte perde força; se passar, ganha.
- No fim há duas listas: observações que apoiariam e que refutariam a hipótese.

## Labels

- **VERIFIED** - read on the fetched page/document (through a fetch tool that returns the page content; PDF figures were not viewed).
- **REPORTED** - anecdote from a forum/user post, read on the fetched page.
- **UNVERIFIED** - not confirmed on a fetched primary document; includes my own inferences, which are marked "inference".

## Method and limits

22 distinct web searches, about 35 page fetches. Limits that matter:

1. The only public TI document for the TSB43AA82A is a 7-page short-form data sheet (SLLA205, May 2006) with features and package data. It has no recommended-operating-conditions table, no crystal spec, no reset timing. TI's page directs readers to request the full version. All chip-specific numeric limits for the TSB43AA82(A) are therefore **UNVERIFIED**; I used the sibling 1394a PHY TSB41AB1 (SLLS423I) and TI application reports as proxies.
2. Contex troubleshooting manual pages on manualslib were blocked; the Nikon Coolscan sevenforums thread and the Apple "no valid selfIDs" thread could not be fetched. They are listed only as search hits.
3. No document found describes the Contex/HP interface board itself.

---

## 1. The chip and TI design requirements

### 1.1 TSB43AA82A short-form data sheet

Source: TI, "TSB43AA82A (iSphynx II) 1394 Integrated PHY and Link-Layer Controller for SBP-2 Products and DPP Products", SLLA205, May 2006 - https://www.ti.com/lit/gpn/tsb43aa82a (same text mirrored at https://static.datasheets.com/doc/9775427-texas-instruments-tsb43aa82pge-ds.pdf and https://html.alldatasheet.com/html-pdf/617093/TI1/TSB43AA82A/57/1/TSB43AA82A.html)

- VERIFIED: single 3.3 V supply with an internal 1.8 V circuit and internal regulator; integrated two-port 400 Mbps 1394a-2000 PHY.
- VERIFIED: the feature list includes automated config-ROM read response, automated management-ORB fetch, automated command-ORB and page-table fetch, automated status-block transmit, and a single-retry (ack_busy_X) protocol.
- VERIFIED: the short form does not say that login itself is completed without the microcontroller. This agrees with the project's firmware finding (config ROM answered by the chip, login needs the CPU), but the data sheet neither confirms nor contradicts the interrupt detail.
- UNVERIFIED: supply range, crystal spec, TPBIAS, CPS threshold, reset timing for this exact part (not in the public document).

### 1.2 Proxy values from a TI 1394a PHY of the same generation

Source: TI TSB41AB1 data sheet, SLLS423I (June 2000, rev. March 2005) - https://www.ti.com/lit/gpn/TSB41AB1

- VERIFIED: VDD 3.0 / 3.3 / 3.6 V (min/typ/max) for a node that sources cable power; 2.7 V minimum for a node that does not.
- VERIFIED: 24.576 MHz parallel-resonant fundamental crystal; total error within ±100 ppm; ±30 ppm crystal recommended; SYSCLK (49.152 MHz) can be measured to check accuracy.
- VERIFIED: TPBIAS 1.665 to 2.015 V at rated current (1.86 V nominal), stabilised by 1 uF.
- VERIFIED: CPS threshold 4.7 to 7.5 V sensed through 400 kOhm; if unused, CPS goes to ground through 1 kOhm. A low CPS only sets a status bit / interrupt.
- VERIFIED: RESET must stay low at least 2 ms after VDD reaches minimum; reset capacitor sized from VDD ramp time (Cmin = 0.0077 x T + 0.085 uF, T in ms).
- VERIFIED: PLLVDD wants 0.1 uF // 0.001 uF close to the pin plus 10 uF bulk; the data sheet says PLLVDD is kept apart inside the chip "to provide noise isolation".
- UNVERIFIED (inference): the TSB43AA82A's embedded PHY very probably has the same class of limits (3.0-3.6 V, ±100 ppm, 2 ms reset). Measure rather than assume.

### 1.3 Crystal accuracy and what a marginal clock does

Source: TI application report SLLA051, "Selection and Specification of Crystals for Texas Instruments IEEE 1394 Physical Layers" (B. Henehan, 2000) - https://www.ti.com/lit/pdf/slla051

- VERIFIED: each node clock must be within ±100 ppm. When two neighbouring nodes are more than 200 ppm apart, the tail of long packets can be lost and the CRC fails.
- VERIFIED: crystal load should be 10-15 pF and never above 20 pF; ESR 30 Ohm or less (never above 50 Ohm); noise in the crystal loop can reach the PLL, so the loop must be compact.
- UNVERIFIED (inference): this failure signature is length-dependent. Quadlet/short block reads of the config ROM could succeed while longer packets fail. An SBP-2 login ORB is 32 bytes and the login response 16 bytes - still short. So a clock error large enough to break login but not the ROM read is possible but not the expected pattern; it would more naturally show up later, in image data transfer.
- UNVERIFIED: no TI document found states that a noisy PLL supply produces bus resets or speed fallback. SLLA117 only says to check jitter before changing the filter (below).

### 1.4 Supply filtering, decoupling, layout

Source: TI application report SLLA117, "IEEE 1394 EMI Board Design and Layout Guidelines", rev. 1.1.3, July 2002 - https://www.ti.com/lit/pdf/slla117

- VERIFIED: PLLVDD gets a ferrite bead plus 10 uF, 1 uF, 0.01 uF and 0.001 uF close to the pin; DVDD pins tie to one low-impedance point with a similar network; jitter and EMI are to be checked before changing this.
- VERIFIED: PHY should be kept away from switching power supplies; analog, digital and PLL grounds join the solid board ground plane.
- VERIFIED: /RESET capacitor 0.33 uF recommended (ESD robustness); TPBIAS 1 uF placed at the termination midpoint with wide traces.
- VERIFIED: without galvanic isolation, connector shells go to a chassis ground strap; cable power V+ gets a ferrite and 0.01 uF to chassis.

Source: TI reference schematic SLLA090A (Jan. 2001) - https://www.ti.com/lit/pdf/slla090

- VERIFIED: cable ground pin ties directly to PHY ground, because all PHYs on a bus need the same ground potential for common-mode (speed/arbitration) signalling.
- VERIFIED: cable shield goes to chassis through 1 MOhm // capacitors, to stop shield current when chassis grounds differ.
- VERIFIED: with a 6-pin connector CPS must be wired through 400 kOhm; only 4-pin ports or power class 000 may ground it.

Source: 1394 Trade Association, "FireWire Design Guide", FWDG 1.0TA, 2 March 2010 - https://e2echina.ti.com/cfs-file/__key/communityserver-discussions-components-files/59/Firewire-designguide.pdf

- VERIFIED: TI link reset must be low at least 2 ms with a rise time under 4.3 ms, and should come from a power-good signal instead of an RC network (item 4.22).
- VERIFIED: TI PHYs need 1.0 uF on TPBIAS (item 3.2).
- VERIFIED: repeated trips of a cable-power current limiter can produce bus resets and a toggling cable-power-status bit (item 5.2).
- VERIFIED: ESD can cause soft failures (data corruption, erratic operation, latch-up) or latent damage (section 9.4.2).

**Bearing on the hypothesis.** The interface board takes 3.3 V directly from the scanner supply, so (inference, UNVERIFIED) there is no local regulator to reject ripple; the on-board ferrite/capacitor network is the only filter, and its electrolytics are as old as the PSU. A slow or non-monotonic 3.3 V ramp against an RC reset is a documented design risk (FWDG item 4.22). These are reasons the hypothesis is credible enough to test, not evidence that it is the cause.

---

## 2. Hot-plug / electrical overstress and a partly damaged PHY

Source: TI application report SLEA072A, "Electrical Overstress Damage of TI 1394 PHY Devices", June 2008 rev. July 2008 - https://www.ti.com/lit/pdf/slea072

- VERIFIED: a "late Vg" event is cable power and a data pair mating before cable ground, so the data pair carries the return current. PHY pins are rated about -0.5 V to VDD+0.5 V; cable power is 8-30 V.
- VERIFIED: typical result is one dead port with TPA open or shorted (TPB in about one case in four, TPBIAS sometimes); other ports of the same PHY usually keep working.
- VERIFIED: bus-powered nodes are most at risk; self-powered nodes are typically not damaged; 4-pin ports cannot suffer it; 6-pin connectors are the susceptible type.
- VERIFIED: protection is shield-to-ground return, BAV99-type clamps plus Zener on TPx, ferrite on Vp.

Source: TI E2E thread "tsb41a damage on self powered node" - https://e2e.ti.com/support/interface-group/interface/f/interface-forum/383133/tsb41a-damage-on-self-powered-node

- REPORTED: several self-powered TSB41AB2 boards lost one port in the field; cause never confirmed, bad or reversed cables suspected.

Source: J. Wiebe (WiebeTech) white paper, 2003, reposted at https://forums.tomshardware.com/threads/here-is-how-firewire-ports-fail.62802/

- REPORTED: port failures are usually PHY failures from reversed/bad cables or supply transients; the symptom is that no device mounts on that port at all, while the port may still supply power.

**Bearing on this case (inference, UNVERIFIED).** A late-Vg-damaged port normally does not enumerate. Here the device name is read on three PCs with two boards, so both scanner PHYs and all host ports pass config-ROM traffic. Catastrophic port damage is therefore unlikely; subtle latent ESD damage on two separate boards giving the identical symptom is also unlikely. The second port of the two-port PHY, if fitted, is a free cross-check.

Ground potential: SLLA090A (above) shows FireWire has no galvanic isolation by default. A mains-powered scanner and a mains-powered PC share ground through the cable. No fetched document quantifies ground-loop noise as a cause of failed login. UNVERIFIED either way; a laptop on battery is the cheap test.

---

## 3. Windows side

### 3.1 What Code 10 actually says

Source: Microsoft Learn, "Code 10 - CM_PROB_FAILED_START" - https://learn.microsoft.com/en-us/windows-hardware/drivers/install/cm-prob-failed-start

- VERIFIED: Code 10 is raised when some driver in the device stack fails IRP_MN_START_DEVICE. The text can be replaced by a driver-supplied FailReasonString in the hardware key; the real failure code is in DEVPKEY_Device_ProblemStatus.

Source: Microsoft Learn, "Retrieving the Status and Problem Code for a Device Instance" - https://learn.microsoft.com/en-us/windows-hardware/drivers/install/retrieving-the-status-and-problem-code-for-a-device-instance

- VERIFIED: the NTSTATUS "Problem status" exists only on Windows 8 and later (Device Manager > Details tab > Property list; or `!devnode` in a kernel debugger). Windows 2000/XP/7 expose only the problem number.
- Practical consequence: testing once on a Windows 8/8.1/10 machine with a 1394 card yields the NTSTATUS (for example a timeout versus an invalid-device status), which Windows 7 hides.
- UNVERIFIED: which NTSTATUS sbp2port returns for a failed login versus a failed INQUIRY; no Microsoft page found documents this. That sbp2port performs the SBP-2 login during start is general knowledge, not read on a fetched Microsoft page.

### 3.2 Windows 7 new bus driver versus Legacy

Source: Microsoft TechNet wiki, "Windows 7 1394 Bus Driver" (2009) - https://learn.microsoft.com/en-us/archive/technet-wiki/2118.windows-7-1394-bus-driver ; Microsoft Learn, "The IEEE 1394 Driver Stack" - https://learn.microsoft.com/en-us/windows-hardware/drivers/ieee/the-ieee-1394-driver-stack

- VERIFIED: 1394ohci.sys (KMDF, single driver) replaced 1394bus.sys + ohci1394.sys.
- VERIFIED: the new driver fetches the config ROM with block reads at higher speed instead of S100 quadlet reads; registry value UseQuadletReadsForEnumeration=1 under `HKLM\SYSTEM\CurrentControlSet\Services\1394ohci\Parameters` restores quadlet reads.
- VERIFIED: gap-count optimisation is on when all other nodes are 1394a; EnableGapCountOptimization=0 turns it off. All requests now complete asynchronously, which can break old client drivers.

Source: Microsoft blog (C. Green), "Windows 7 1394 Firewire devices not working?" - https://learn.microsoft.com/en-us/archive/blogs/chris.green/windows-7-1394-firewire-devices-not-working

- VERIFIED: procedure to pick "1394 OHCI Compliant Host Controller (Legacy)" through Update Driver > Let me pick.
- REPORTED: mixed results in comments; some old drives came back, others did not.

Source: Kodak Alaris, "Required Firewire (IEEE 1394) Card Driver changes" for i600/i700/i1800 scanners - https://kodakalaris.com/es/document/8706

- VERIFIED: a scanner vendor documents that with the default Windows 7 driver its FireWire scanners stop communicating with TWAIN/ISIS while still listed as working, and prescribes the Legacy driver per card.

### 3.3 Tracing

Source: Microsoft USB blog, "How to generate and view a 1394 debug log" - https://techcommunity.microsoft.com/blog/microsoftusbblog/how-to-generate-and-view-a-1394-debug-log/270699

- VERIFIED: 1394ohci.sys has WPP tracing; the post supplies a script (`1394ohcitrace start|stop|view`) plus a .tmf file and needs tracelog/tracefmt from the Windows 7 WDK. The legacy stack only has debug prints (KB 259855, KB 314743 referenced). sbp2port is not covered.
- UNVERIFIED: whether the attachment is still downloadable.

### 3.4 Older Windows issues that produce similar symptoms

- VERIFIED: KB 904412 (XP SP2) - SBP-2 devices stop responding or vanish from Device Manager; hotfix. Source: https://mcpmag.com/Articles/2005/10/07/Windows-XP-SP2-Hotfix-Posted-for-SBP2-Problem.aspx (trade press summary of the KB).
- VERIFIED: XP SP2/SP3 wrongly drop S400/S800 nodes to S100; hotfix KB 885222 addresses S400. Source: https://www.teledynevisionsolutions.com/support/support-center/troubleshooting/iis/performance-of-1394-devices-may-decrease-after-installing-windows-vista-or-windows-xp-sp2-or-sp3/ . This is a speed problem, not a start failure.
- VERIFIED: KB 2173749 (Windows 7) - firmware download to a 1394 device times out at 60 s. Source: https://support.microsoft.com/kb/2173749 . Not relevant to start failure.

### 3.5 VIA VT6306

- VERIFIED: Linux kernel docs record a VT6306-specific defect (DV capture) fixed in kernel 3.10. Source: https://ieee1394.docs.kernel.org/en/latest/migration.html
- VERIFIED: a camera vendor's comparison lists VT6306 with 4 DMA contexts and 2K FIFOs and reports good experience with TI and Agere/LSI; it names no VIA defect. Source: https://flir.com/support-center/iis/machine-vision/knowledge-base/differences-to-consider-when-selecting-an-ieee-1394-firewire-host-adapter-card
- UNVERIFIED: any documented VT6306 problem with SBP-2 login. Since the same Code 10 appears on two non-VIA hosts too, the VIA card is not a sufficient explanation (inference).

---

## 4. Linux and macOS diagnostics

Source: Linux `drivers/firewire/sbp2.c` - https://android.googlesource.com/kernel/common/+/3ec022196c4e/drivers/firewire/sbp2.c

- VERIFIED: messages and meaning:
  - "management write failed, rcode ..." - the write of the ORB pointer to the management agent got a bad bus response (transport/ack level).
  - "ORB reply timed out, rcode ..." - the write was accepted but the target never sent a status block. For this scanner (inference) that is the signature of "chip acknowledged, CPU never serviced the login", i.e. the interrupt/firmware path.
  - "error status: r:s" - the target answered and refused (SBP-2 response/status codes).
  - "failed to login to LUN ..." after 5 retries; "logged in to LUN ..." on success.
- VERIFIED: login timeout comes from the unit-characteristics entry of the config ROM, clamped to 5-40 s; other management ORBs use 2 s. `workarounds` bits include 0x2 (36-byte INQUIRY) and 0x10 (delay INQUIRY 12 s after login).
- Relevance (inference): the firmware's roughly 20 s "no command, reset the bus" timer would appear in Linux as periodic bus resets about every 20 s with reconnect/login attempts between them.

Source: LKML patch "firewire: debug AT, AR, and selfID-complete events" - https://lkml.iu.edu/hypermail/linux/kernel/0803.1/0741.html

- VERIFIED: `firewire_ohci` parameter `debug` (1 = self-IDs, 2 = AT/AR packets; settable at load or in `/sys/module/firewire_ohci/parameters/debug`) logs every async packet with speed, ack/event code (ack_complete, evt_timeout ...) and decodes self-IDs (port state, speed, gap count, power class) after each reset.
- UNVERIFIED: recent kernels are moving this to tracepoints (search hit https://lkml.iu.edu/hypermail/linux/kernel/2409.0/02614.html, not fetched).

Source: Red Hat Bugzilla 492718 - https://bugzilla.redhat.com/show_bug.cgi?id=492718

- VERIFIED: "giving up on config rom for node id ..." means the ROM could not be read or parsed. The maintainer listed an under-powered device and bridge firmware as candidate causes; never resolved. This is the one place found where a kernel developer names device power as a suspect for a FireWire fault - and the symptom there is a failed ROM read, which this scanner does not show.

macOS: UNVERIFIED. Search found Apple Community threads about "no valid selfIDs" and bus-reset storms (https://discussions.apple.com/thread/1872178) but the page could not be fetched. System Information > FireWire and `ioreg -p IOFireWire -l` list nodes and unit directories (general knowledge, not fetched).

What the Linux capture separates:

| Observation in dmesg (debug=3) | Points to |
|---|---|
| Self-ID errors, resets at irregular short intervals, evt_timeout/ack errors on ROM reads, speed varies | physical layer: cable, PHY, clock, supply |
| Clean self-IDs, ROM read ack_complete, login write ack_complete/pending, then "ORB reply timed out"; resets at regular ~20 s | target CPU/firmware/interrupt not servicing login |
| "error status" on login | target firmware refuses login (state, already logged in, etc.) |
| "logged in", then INQUIRY fails | SCSI command layer; host driver expectations |
| "logged in" and INQUIRY data returned | scanner is healthy; Windows Code 10 is a host driver problem |

---

## 5. Field reports on FireWire scanners

- REPORTED: an HP Community post of 19 Nov 2024 describes an 815mfp / Scanner 4200 that enumerates by name and shows Code 10 on the **original HP Windows 2000 panel PC**, after a cable change, with PSU outputs measured in spec; no replies. It appears to be this same unit. Source: https://h30434.www3.hp.com/t5/DesignJet-Large-Format-Printers-Digital-Press/Problem-with-DesignJet-815MFD-Scanner-4200-Device-Recognized/m-p/9241764 . Relevance: the fault predates the Windows 7 tests and occurs with the matched driver set, which weakens "wrong 1394 stack" as the sole cause for this unit.
- REPORTED: a copytechnet post (undated) about another 815mfp: scanner works on its original Windows 2000 PC; on XP/Vista/7 the poster says sbp2port.sys crashed the system, the Contex WIDEsystem package had no working driver, and it worked once on an old Vista disk. No fix. Source: https://www.copytechnet.com/forum/technical-forums/fax-printer-technical-discussion/hp/99935-hp-815mfp . Relevance: a healthy scanner of this model is still troublesome off its original PC, so host driver problems are a live competing cause.
- VERIFIED: Kodak i600/i700/i1800 FireWire scanners need the Legacy 1394 driver on Windows 7 (section 3.2).
- UNVERIFIED: Nikon Coolscan on Windows 7 x64 (https://www.sevenforums.com/threads/getting-your-nikon-coolscan-to-work-on-w7-x64.44994/ - fetch failed); Contex HD5450 / GX67D troubleshooting chapters (https://www.manualslib.com/manual/698694/Contex-Hd5450.html?page=58 - blocked).
- Not found: any report of a Contex, Colortrac, Vidar or Imacon FireWire scanner whose Code 10 was cured by replacing the power supply.

---

## 6. Assessment (hypothesis left open)

Facts that any explanation must fit: same symptom on 3 PCs, 2 interface boards, 2 cables, including the original Windows 2000 PC; config ROM read succeeds; the interface board is fed 3.3 V straight from the scanner PSU.

Candidate causes, none proven:

1. Supply-related (the owner's hypothesis): low or noisy 3.3 V, bad ramp/reset, affecting the board or the scanner CPU that must service the login interrupt. Fits "common to both boards". Does not need the FireWire physical layer to be disturbed at all - a supply fault could equally stop the CPU-side login handling.
2. Scanner controller/firmware state: login interrupt not reaching or not handled by the CPU (connector, main board, firmware waiting on another subsystem). Fits everything, independent of supply.
3. Host driver: fits the copytechnet report, but is weakened by the failure on the original PC.
4. Physical-layer damage or cable: weakened by successful enumeration on all combinations.

### Observations that would SUPPORT the power-noise hypothesis

- 3.3 V at the interface-board connector, under load, below 3.0 V, or ripple/spikes of hundreds of mV on a scope (20 MHz limit and full bandwidth), especially correlated with lamp or motor activity.
- 3.3 V ramp that is slow or non-monotonic with the chip's reset released before the rail is stable (reset low less than 2 ms after rail valid).
- SYSCLK/crystal frequency outside ±100 ppm of 49.152 / 24.576 MHz, or visible jitter that improves with a clean supply.
- Linux `debug=3` showing physical-layer symptoms: self-ID errors, irregular bus resets (not the regular ~20 s firmware timer), evt_timeout or missing acks on short reads, changing negotiated speed.
- TPBIAS outside 1.665-2.015 V or noisy while connected.
- Fault disappears, with nothing else changed, when the interface board (or the whole scanner) runs from a clean bench/ATX supply; and returns when the old PSU is restored (A-B-A).
- Fault is intermittent or temperature/warm-up dependent; occasional successful starts.
- Adding local bulk/ceramic decoupling at the board's 3.3 V input changes the behaviour.

### Observations that would REFUTE (or strongly weaken) it

- Identical failure with the scanner, or at least the interface board, powered from a known-clean supply with rails verified on a scope at the board.
- Rails within 3.0-3.6 V with low ripple, clean reset timing, and clock within tolerance, yet login still fails.
- Linux trace with clean self-IDs, stable speed, all short transactions ack_complete, and a deterministic failure at the same step every time (for example "ORB reply timed out" on each login, resets at regular ~20 s). Deterministic, step-specific failure indicates logic/firmware/interrupt path, not noise.
- Linux "error status" on login (target answers coherently and refuses) - the link is fine.
- Linux logs in and gets INQUIRY data: the scanner is healthy and Code 10 is a Windows driver matter.
- Same result on a battery-powered laptop (rules out mains ground-loop contribution, not PSU ripple).
- Windows 8+ "Problem status" giving a non-timeout NTSTATUS such as an unsupported/invalid-request code, pointing at driver logic.

### Suggested order of cheap tests

1. Linux live system, `modprobe firewire_ohci debug=3`, connect, capture dmesg for 2 minutes. This alone sorts the case into one row of the table in section 4.
2. Scope the 3.3 V rail and reset at the interface board during power-up and during the login attempt; measure SYSCLK if accessible.
3. A-B-A test with a clean 3.3 V source for the interface board (common ground), then with a clean supply for the whole scanner.
4. On Windows: Legacy 1394 driver, UseQuadletReadsForEnumeration=1, and one run on Windows 8+ to read "Problem status".

## Sources consulted (all cited above)

TI: SLLA205, SLLS423I, SLLA051, SLLA117, SLLA090A, SLEA072A, E2E threads 383133 and 731845 (the latter: TI states no bus-reset erratum on TSB81BA3E; not relevant to this chip). 1394 TA: FWDG 1.0TA. Microsoft: Code 10 page, problem-status page, 1394 driver stack, TechNet wiki 2118, C. Green blog, USB blog 1394 debug log, KB 2173749. Linux: sbp2.c, LKML debug patch, kernel migration notes, Red Hat bug 492718. Field: HP Community 9241764, copytechnet 99935, Kodak Alaris document 8706, WiebeTech white paper repost, FLIR host-adapter note, Teledyne XP SP2 note, MCPmag KB 904412 note.
