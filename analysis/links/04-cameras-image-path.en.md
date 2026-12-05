# 04 - Cameras and image path: firmware <-> hardware links

Versão em português (principal): [04-cameras-image-path.md](04-cameras-image-path.md)

Scope: firmware `6G_1094` (flat image, "HEX" = file-map address, file offset = HEX - 0x20000, VA = 0x400000 + HEX), main board SUCF01, camera boards CBE on two of the four camera headers.
Method: static disassembly only. Nothing here was run on the scanner.

## Resumo (pt-BR)

- A detecção de câmeras no boot (HEX 0x60A6C) é um teste de eco por slot: o firmware escolhe o slot nos bits 5:4 da porta 0x8002, escreve um bit andante no registrador 6 da placa de câmera (porta 0x8004) e espera ler o valor invertido. Slot 0..3 é impresso como A..D. O código não diz qual conector físico (J13..J16) é o slot A: isso exige teste de bancada.
- O FPGA das placas de câmera é carregado em série por uma única rotina (HEX 0x44DE8) com linhas comuns a todos os slots; falha gera 40-75 (status) ou 40-76 (done).
- O erro 30-140..143 nasce em HEX 0x96D0C: mais de 200 ganhos saturados (0x3FF) seguidos ou mais de 1500 no total, por câmera e por cor. Um ganho satura quando o pixel do perfil de luz está abaixo de 1/4 do nível-alvo.
- A verificação percorre as câmeras a partir da A e para na primeira que falha. Logo, 30-141 sozinho indica que a câmera A passou naquela rodada: lâmpada totalmente apagada é improvável (dedução).
- A lâmpada é só uma saída (porta 0x250 bit 2, 0 = ligada). A correção não confere se a lâmpada acendeu; o único retorno é a palavra de status da placa LM.
- "2 piscadas" existe em duas classes diferentes: 30-141 pisca 2x o LED **Wait**; qualquer erro de placa de câmera (40-xx, classe ERR_CB) pisca 2x o LED **Ready**. Por isso desconectar um cabo pode parecer não mudar o código. É preciso anotar qual LED pisca.
- Medir nas placas CBE: +5,3 V (C46), +12 V (C14), +3,3 V (C32), +4,85 V (C125). A pinagem de J13..J16 não está no manual nem no firmware.
- Não use comandos de apagar/gravar/calibrar como teste; a lista de comandos somente-leitura está na seção 7.

## Conventions

- **FACT** = read in the firmware (address given) or in a cited file. **DEDUCTION** = inference, basis stated. **UNVERIFIED** = not established.
- `man.txt` = service manual text (`agents/placa/man.txt`), cited by line number. `componentes.md` = component list from photos.
- Error "idx" = index in the firmware error table; the printed number equals idx up to 204 (`agents/mapa/erros.md`).
- Reproduce with `tools/links/l04_adis.py <flat.bin> <rammap.pkl> <start_hex> <len_hex>`.

## 1. Boot detection of camera boards

### 1.1 Register access model

- FACT: port 0x8002 bits 5:4 select the camera slot (0..3) and bits 3:0 select a camera-board register index; port 0x8004 is the data byte. Seen in the `in cam` console handler (HEX 0x4BA2A..0x4BA53: slot masked with 3 and shifted left 4, index masked with 0xF, then `in` from 0x8004).
- FACT: RAM byte 0x572B4 mirrors the currently selected slot (written at 0x60AA7 and about 30 other sites, `tools/links/l04_memrefs.py`).
- FACT: slot index n is printed as letter `'A'+n` (HEX 0x60C06, 0x60C7A, 0x60CC8).
- DEDUCTION: ports 0x8002/0x8004 live in a SUC FPGA behind chip select CS6 (I/O 0x8000..0xBFFF, `agents/mapa/portas.md` section 1.2). Which chip: UNVERIFIED.

### 1.2 The loopback test (HEX 0x60A6C, prints "FPGA CB registers...")

- FACT: the routine sets the register index to 6 (0x60A86..0x60A8F: clear bits 0 and 3, set bits 1 and 2 of port 0x8002).
- FACT: it runs 7 rounds (counter at `[ebp-0xC]` = 7). In each round r it writes `1 << ((r+s) & 7)` to every slot s = 0..3 (0x60AA2..0x60AD4), then reads each slot back and requires the **bitwise complement** (0x60AFF..0x60B0B). A second phase writes the complement and requires the true value (0x60B40..0x60BA9).
- FACT: a found-mask starts at 0x0F; a mismatch clears bit s (0x60B0D..0x60B1A, 0x60BAB..0x60BB8).
- DEDUCTION: because each slot gets a different pattern within one round, a slot that merely mirrors another slot fails. The test therefore checks the slot-select decoding as well as board presence. A floating bus cannot return the complement, so an unplugged slot reads as missing.
- FACT: prints " CBs found: " followed by one letter per set bit (0x60BDC).
- FACT: expected mask = `0xFF >> (8 - N)` with N = dword at RAM 0x49120 (0x60C23..0x60C37). missing = expected and not found; unexpected = found and not expected. Prints "CBs missing: " and "CBs unexpected: " (0x60C4E, 0x60C9C).
- DEDUCTION: N is the camera count for the model (same variable bounds the per-camera loops at 0x96D1A, 0x94D11). Its writer was not located (no direct store found): UNVERIFIED.
- FACT: errors are raised only when the argument is non-zero (0x60CE3):
  - found count equals N and something is missing: idx 0x54 = 84 "Camera cables misplaced" (0x60CEE..0x60D12);
  - otherwise unexpected boards, unless RAM 0x4882C holds one of four listed values: idx 0x93 = 147 (0x60D14..0x60D47);
  - each missing bit s: idx 0x23+s = 35..38 "Camera A..D not found" (0x60D58..0x60DB7).
- FACT: return value 1 only when nothing is missing and nothing is unexpected (0x60DBD..0x60DE0).

### 1.3 When it runs

- FACT: full hardware test path ("Testing hardware...", 0x42EAF): `0x44FA8(0)` loads the FPGAs and then calls 0x60A5C, a wrapper for `0x60A6C(1)` (errors enabled) (0x450CB..0x450CF).
- FACT: short path (0x42F26): FPGA status check 0x450E8, then `0x60A6C(0)` (no errors); if that fails, the FPGAs are reloaded through `0x44FA8(0)`, which again ends in `0x60A6C(1)` (0x42F5E..0x42F6C).
- DEDUCTION: in both paths a board missing from an expected slot ends in 40-35..38.
- FACT: the AMP RAM test skips a camera whose "not found" error is already active (0x6126C: query of flag idx 0x23+cam).

### 1.4 Slot order versus header numbering J13..J16

- FACT: the firmware expects boards in the **lowest N slots** (mask of N low bits). With N = 2 that is slots A and B.
- FACT: the owner's unit has boards on J13 and J14 (task statement); `componentes.md` section 3 lists J13-J16 as four stacked headers.
- DEDUCTION: slots A and B are therefore the two headers J13 and J14, in one of two orders. The code holds no reference designators, so it cannot decide whether A = J13 or A = J14.
- UNVERIFIED: the physical mapping. Bench test without writing anything: boot with the console attached (SIO1, 115200 8N1) and only one cable plugged, read the " CBs found: " / "CBs missing: " line, then swap. `in cam <0..3> <reg>` gives the same answer per slot (see caveat in section 7).
- FACT: error 84 exists for the case "right number of boards, wrong slots", which confirms that the slot position matters to the firmware.

## 2. Loading the camera-board FPGA ("Loading FPGA CB...")

- FACT: loader HEX 0x44DE8, called from 0x4506B inside "hsu initializing FPGAs" (0x44FA8), only when that routine's argument is 0.
- FACT, lines used (all on the SUC side):

| Line (role by usage) | Where | Code |
|---|---|---|
| configuration start pulse | port 0x2E0 bit 1, driven low then high | 0x44E37..0x44E58 |
| clock | port 0x2E0 bit 0, raised after each data bit | 0x44F85..0x44F8B |
| data | port 0x2E0 bits 2..5, all four set together for a 1 bit (mask 0x3C), bytes sent LSB first | 0x44F73..0x44F8D |
| status | port 0x280 bit 10, must be 1 | 0x44E9E..0x44EAC |
| done | port 0x280 bit 11, must be 1 | 0x44EB5..0x44EBE |
| CPU pin P3.0 | switched to plain output high during the load, restored after | 0x44DFA..0x44E29, 0x44EF9..0x44F0F |

- DEDUCTION: the four data bits are four data lines, one per camera slot, all carrying the same stream. Basis: one stream, four identical bits, four headers. Which bit goes to which header: UNVERIFIED.
- FACT: the load is **shared**, not per slot: one stream, one status bit and one done bit for all boards. Up to 3 attempts (0x44ECA..0x44ED7), console warnings "FPGA CB status warning" / "FPGA CB done warning".
- FACT: after 3 failures: status bit low gives idx 0x4B = 75 "FPGA CB status error"; status high but done low gives idx 0x4C = 76 "FPGA CB done error" (0x44EDD..0x44F3C). The later check "hsu FPGA CB status check failed" re-reads port 0x280 bit 10 (0x451AD..0x451BA).
- DEDUCTION: with one status and one done bit for up to four boards, those lines must be wired-AND with pull-ups; an absent board would then not hold them low and the load would report success with fewer boards. UNVERIFIED on hardware. If true, 40-75/76 cannot identify a single bad board, and unplugging one board does not by itself cause 40-75/76.
- FACT: the stream comes from an FPGA store whose base is read through a pointer at RAM 0x4B938 (field -0x90); a container with magic "FXTC" supplies offsets and lengths (0x44FB8..0x4503F); without the magic, fixed legacy offsets are used (0x45041..0x45066). Length is the dword at RAM 0x48810.
- FACT: the vendor `.fpg` files carve into three segments each, one of them the camera-board stream (`agents/fpga/carve.py`, outputs in `agents/fpga/bin/seg/*.cb`). `sixth.tbl` lines 27-28 list variant F00 with `SUCA00_0026.fpg` and `SUCA09_0018.fpg`.
- UNVERIFIED: which of the two `.fpg` files the SUCF01 unit actually holds, and the FPGA part on the CBE.
- FACT: a separate pulse on CPU pin P3.6 (high then low) is issued by HEX 0x44238 when RAM byte 0x48328 is 0; the `cam reset` console command calls it (`agents/mapa/console.md` entry 161). DEDUCTION: camera-board reset line.

## 3. Error 30-140..143 (and 30-240..243): exact condition

### 3.1 The check (HEX 0x96D0C, trace name "dcdCheckAdjustment")

- FACT: call chain: pad task -> 0xA306C (adjust sequence) -> 0x9BADC -> 0x9747C ("Loading pixel offset values") -> 0x94CBC (gain computation) -> 0x96D0C (check) (calls at 0xA32B2, 0x9BB05, 0x9BB0F, 0x9BB17).
- FACT: for each camera 0..N-1, and for each of 3 colors (or the single mono channel when the function at 0x7A5EC returns non-zero), the routine reads back the stored gain of every pixel from start = dword 0x487F4 over length = dword 0x487F8 (0x96FB8..0x9705C).
- FACT: a gain equal to **0x3FF** counts as saturated (0x96FE0). For board types 7 and 8 (dword 0x487D8) the saturated value is 0xFFFF instead (0x97005..0x97013).
- FACT: it keeps the longest run of consecutive saturated pixels with its pixel position, and the total (0x96FF0..0x97052).
- FACT: thresholds: longest run **> 0xC8 (200)** or total **> 0x5DC (1500)** (0x970A4, 0x9720C..0x97221, 0x97240..0x97255).
- FACT: error index = table at HEX 0xD3F38 indexed `camera + 4*mode`: {140,141,142,143} for color, {239,240,241,242} for mono (printed text 30-240..243).
- FACT: the error is raised with a formatted tail on the console: " (%d adjacent saturated %s gain values (near pix %d))" or " (%d total saturated %s gain values)", where %s is red / green / blue / mono (0x9732F..0x97474, names at HEX 0xD3F04).
- FACT: the manual states the same numbers: 200 consecutive or 1500 total pixels that cannot reach the white level (`man.txt` 5904).
- FACT: the outer loop starts at camera 0 and **returns at the first failing camera** (each raise path ends in `ret`).
- DEDUCTION: 30-141 alone means camera A passed the same check run. A lamp that is fully off would fail camera A first and show 30-140.

### 3.2 How a gain saturates (HEX 0x94CBC)

- FACT (board type 0, 0x9546C..0x954DB; type 2 identical at 0x9537A..0x953B9): per pixel, with LP = 8-bit light-profile value and L = target "Adjustment level" for that color:
  - if LP > (L+2)/4: gain = (256*L + LP/2) / LP;
  - otherwise gain = 0x3FF.
- FACT: L is 200 for board type 2 (0x94D23); for the other path the three levels are bytes at RAM 0x490FC (0x94D51), printed as "ccd Adjustment level: (%d,%d,%d)".
- DEDUCTION: a gain saturates when the pixel is darker than about one quarter of the target white.
- UNVERIFIED: the board type value of the CBE in this unit (dword 0x487D8; no direct store found). `cam reset` prints it as "Cam board = %d".

### 3.3 Calibration data read from flash

- FACT: profile validity flags are copied from the parameter block in RAM (pointer at 0x102B4, fields +0x2F8, +0x2FC, +0x2D0, and +0x62C, +0x630, +0x628 for exposure 1) into RAM 0x4840C, 0x49264, 0x49260 after the profile block passes validation 0x40F18 (0x3C224..0x3C33C). Console: "mml profile FLASH values valid (expsure 0): mono color fast" or "mml profile FLASH values are not valid".
- FACT: block names in the firmware strings: **PMB0 / PMB1** (two copies of the parameter block, validated and cross-restored), **PFB** (profile block, with CRC) and **LPB** (light profile write) (RAM strings 0x104A8..0x10770). Default profile base constant 0x180000 (0x3C1F5).
- FACT: 0x94CBC picks the source (0x94DA8..0x94F9D):
  - valid flags set: "ccd Using reference light profile generated by basic calibration..." / "ccd Light profiles detected in FLASH!";
  - flags clear: "ccd Unable to detect saved light profiles!" + "ccd Using current light profile" (a fresh background line through 0x865EC).
- FACT: the `adjmethod` command prints the combination rule in use: "FLASH_REF", "FLASH_REF + (Avg(CURRENT_LP) - FLASH_NORM)" or "FLASH_REF + (Med(CURRENT_LP) - Med(FLASH_NORM))" (0x4C4B4..0x4C4D8). The arithmetic of that branch was not traced: UNVERIFIED.
- FACT: analog settings are also restored from flash before the adjust: Wolfson offsets and gains, external DAC, per camera ("pad Restoring Wolfson offsets (FLASH)(cam %1c)..." strings 0x1B248..0x1B4F8).

### 3.4 What fails in both a dirty-glass case and a corrupted-calibration case

- DEDUCTION: the check sees only the final gains. Any cause that makes more than 200 adjacent (or 1500 total) pixels of one camera and color darker than 1/4 of target gives the same error:
  - optical: dirt on glass or white plate, lamp weak over that camera, camera mis-positioned (manual list, `man.txt` 5907..5925);
  - electrical: missing 12 V or 5 V on that CBE, bad cable data line, dead CCD segment or analog front end;
  - data: corrupted reference/normal profile in PFB, or wrong Wolfson gain/offset/DAC values in the PMB, which lower the analog level before the profile is even measured.
- DEDUCTION: the console tail separates them better than the LED: a short run near one pixel position in one color points to dirt or a local defect; a run covering the whole camera in all colors points to supply, cable, lamp or analog settings.
- DEDUCTION: the boot log tells which data path was used ("Using reference light profile..." versus "Using current light profile"). If the current-profile path also fails, flash profiles are not the cause.

## 4. Lamp dependency

- FACT: lamp control is HEX 0x44858: argument 1 clears bit 2 of port 0x250 (lamp ON), argument 0 sets it (OFF). The manual gives LME J11 pin 2 "Lamp ON/OFF, LOW = ON" (`man.txt` 8063).
- FACT: the pts task sets the lamp and records the requested state in RAM 0x4EFDC ("pts setting lamp %s", 0x5578C..0x557D5).
- FACT: the adjust sequence 0xA306C..0xA3444 contains no call to 0x44858 and no read of 0x4EFDC (all references to 0x4EFDC are inside pts, 0x557AF..0x5696C). The correction neither switches the lamp nor checks it.
- FACT: basic calibration does switch the lamp: OFF, capture "Profile (OFFSET)", ON (0xA140A..0xA1445).
- DEDUCTION: the correction assumes the lamp is on and warm (pss prints "pss waiting for warm-up, %d sec"). A dark lamp simply yields dark profiles and error 30.
- FACT: the only lamp feedback is the LM board status word read over the serial link (handler 0x5D6CC):

| Status bit | Meaning in code | Action |
|---|---|---|
| 0x1000 | lamp cartridge detached | idx 0xDB = 219 (text 08-220), adjust disabled (0x5D86A..0x5D8ED) |
| 0x2000 | "LAMP SATURATION WARNING" | sets bit 2 of RAM 0x4BA44, no error (0x5D917..0x5D940) |
| 0x8000 / 0x4000 | fan 3 / fan 4 error | idx 0xDA (0x5D6F7..0x5D7F3) |

- DEDUCTION: the saturation warning means the lamp regulator is at its limit (compare `man.txt` 1703..1709 on LME LED3/LED4). It does not stop the correction.
- FACT: `show lm` prints "Status=%04Xh" (console.md entry 150); the boot log prints "LM%C board: Variant=%c, Revision=%d, Status=%04Xh" (0x42FC3).

## 5. Why unplugging a camera may not change the LED

- FACT: every raised error posts its table field "msg" to the pbl mailbox (setError 0x21508: 0x21571..0x2158D). Field values: 4..7 for 30-140..143, 0xB for the 40-xx camera-board errors (`agents/mapa/erros.md`).
- FACT: the pbl task (HEX 0x45DCC) names its messages (17-byte names at HEX 0xCC59C): 4..9 = ERR_LIN_CAMERA_A..F, 0xA = ERR_SUA, 0xB = ERR_CB, 0xD = ERR_IM.
- FACT: messages 3..0x12 all go to one case (0x45E7F): if the class differs from the current one, it replaces it and restarts the pattern. The **last class posted wins**.
- FACT: the pattern table is in initialised RAM at 0x11C8C, 17 steps of 12 bytes per class (0x4609A..0x460FA); decoded with `tools/links/l04_ramimg.py <flat.bin> blink`:

| Class | Pattern (LED mask: 0x01, 0x02, 0x04) |
|---|---|
| 4 ERR_LIN_CAMERA_A | 0x01 on, 0x02 blinks 1x |
| 5 ERR_LIN_CAMERA_B | 0x01 on, 0x02 blinks **2x** |
| 6 / 7 camera C / D | 0x01 on, 0x02 blinks 3x / 4x |
| 0xA ERR_SUA | 0x01 on, 0x04 blinks 1x |
| 0xB ERR_CB | 0x01 on, 0x04 blinks **2x** |
| 0xD ERR_IM | 0x01 on, 0x04 blinks 4x |

- DEDUCTION: mask 0x01 = Diagnostic, 0x02 = Wait, 0x04 = Ready. Basis: exact match with the manual table (`man.txt` 5615..5625: Wait 2x = correction of camera B, Ready 2x = error on CBE/CBF board).
- DEDUCTION: "Diagnostic with 2 blinks" fits two different classes. With both cables plugged and 30-141, the Wait LED blinks twice. With either cable unplugged, section 1 predicts 40-35 or 40-36, class ERR_CB, and the Ready LED blinks twice. The count stays 2; only the LED changes. This explains the observation if the LED identity was not noted.
- UNVERIFIED alternatives, each resolved by the boot console log:
  - a 40-xx camera-board error is already present with both cables plugged (then the pattern is Ready 2x in all three cases, and 30-141 from the scan-dump is secondary);
  - the adjust still runs after a failed init and its error replaces the class (not traced; "ini system failed to initialize" is printed at 0x430F1 when any error is latched).
- What to record on the bench: which of Wait (yellow) or Ready (green) blinks, in each of the three cable states, plus the console lines " CBs found:", "CBs missing:" and the ERROR lines.

## 6. Supply and signals at the camera headers

- FACT: 12V_CAM (+12 V +1/-0) and 5V_CAM (+5.3 V +0/-0.2) are SUC test points described as supply for the camera board (`man.txt` 2205..2207). +3.3 V also reaches the camera board through the SUC (`man.txt` 1558, 1923).
- FACT: CBE test points (`man.txt` 1890..1895): C46 bottom +5.3 V; C125 top +4.85 V +0.1/-0.2 (derived on the CBE); C14 bottom +12.0 V (CCD and camera motor); C32 right +3.3 V. The manual also asks for no less than 5.1 V at C46 (`man.txt` 1532..1534).
- FACT: the owner measured 12.19 V and 5.27 V at the SUC test loops (`componentes.md` section 2). That was on the SUC, not on the camera boards.
- FACT: the header pinout is not in the manual (`componentes.md` section 3) and not in the firmware. Pin count is not confirmed.
- DEDUCTION: each header has its own 47 uF / 16 V electrolytic beside it (photo `4927f9db`); likely the per-slot 12 V decoupling. Rail assignment: UNVERIFIED.
- DEDUCTION, signals that must cross each cable, from the firmware and the CBE block diagram (`man.txt` 1990..2027):
  - register bus to the camera-board FPGA (section 1.1): data byte plus index and strobes;
  - FPGA configuration lines (section 2): clock, start, data, status, done;
  - reset pulse (P3.6, section 2);
  - pixel data from the CBE line RAM to the SUC input stage (IC50-IC53 74LCX16646, `componentes.md`); four such chips next to four headers suggests one per slot, order UNVERIFIED;
  - clocks: the CBE diagram shows a 40 MHz / 10 MHz clock multiplier; direction and source UNVERIFIED;
  - IC55/IC56 (74ACTQ16245, 5 V) suggest 5 V-level signals toward the cameras (`componentes.md`).
- What to measure, power on, cables plugged, meter only:
  1. On **each CBE**: C46 (5.1..5.3 V), C125 (4.65..4.95 V), C14 (12..13 V), C32 (3.2..3.4 V), against the CBE GND point. Compare board A with board B.
  2. Voltage drop SUC to CBE on 5 V: more than about 0.2 V points to cable or connector resistance.
  3. Ripple on C46 and C14 with a scope if available.
  4. Only after 1-3 are good: compare the two boards' behaviour by swapping the two cables between J13 and J14 and reading whether the error letter follows the board or the slot (console log, nothing written).
- UNVERIFIED: any per-pin statement about J13/J14. Do not probe header pins with power on without a pinout; use the labelled capacitors.

## 7. Console commands (SIO1, 115200 8N1)

Handlers per `agents/mapa/console.md`; read-only status below is from the handlers named there, deeper calls not all traced.

**Read-only (no camera, RAM-table or flash write seen):**
- `show status`: adjust status, adjust errors, valid profiles (mono/color/fast), calibration stamp (0x469DC..0x46CD4).
- `show errors`, `show error list`, `show adjust`, `adjmethod`, `show lpdisp`, `show stitchwires`, `show pmb`, `show saferam`, `who are you`.
- `show lm`: LM status word (sends a request on the LM serial link).
- `in cam <slot 0..3> <index>`: reads one camera-board register. Caveat: it rewrites the shared slot/index latch at port 0x8002 (0x4BA2A..0x4BA4E); use only while idle.
- Passive: the boot log and the error tail of section 3.1.

**Acquire or change volatile state (no flash write seen in the handler; not for use during a scan):**
- `get bgr line <n>`, `get dummy line <n>`, `show dummy`: capture lines.
- `avg lp norm`, `avg lp ref`: capture an averaged light profile and print a 50-pixel sample ("ccd Profile (red sample 300-350)", 0xA344C..0xA36A7). They re-initialise the adjust bank and start a capture; flash writes deeper in the call tree are UNVERIFIED.
- `cam param`: prints "AnalogOffset=%d, AnalogGain=%d, ExtDac=%d" for the values it parsed and stores them in RAM tables (0x5982C, 0x59AB8, 0x598F4) through 0x96CAC (0x4CEDE..0x4D035, 0x96CAC..0x96D06). It is a setter, not a display.
- `cam reset`, `bank`, `blink light`, `lm com`, `test pat`, `req adj`, `adjust`, `read lin ram`, `read gamma ram` (the last two touch port 0x2E0, which also carries the FPGA configuration lines).

**Destructive or state-altering: never as a test:**
- `erase parameter blocks`, `erase profiles`, `store calibration`, `calibrate`, `cbw`, `unadjust`, `default cam`, `load offset`.
- `setwolf`, `setextdac`, `setfixedampgain`, `setfixedampoffset`, `outb cam`, `cam out`, `out reg`, `outw reg`.
- `set err`, `selftest`, `boot mode`, `set sn`, `born on`, `delete saferam now`, `reset all stat`.

The measured profile as a picture is available without the console through SCANtest 6 Test 9 / the scan-dump of light profiles (`man.txt` 3871..3901, 5511).

## 8. Open items

- Physical order of slots A/B on J13/J14 (bench test in 1.4).
- Header pinout and pin count.
- Whether status/done are wired-AND across slots (section 2).
- Camera count N and board type values at run time (RAM 0x49120, 0x487D8).
- Arithmetic of the flash-reference gain path and the exact flash addresses of PMB/PFB.
- Whether the adjust runs after a failed init.
- Whether `avg lp norm/ref` or `adjust` write flash deeper in their call trees.

## 9. Tools written for this note (`tools/links/`)

- `l04_adis.py <flat.bin> <rammap.pkl> <start_hex> <len_hex>`: annotated disassembly of a range.
- `l04_memrefs.py <flat.bin> <ram_addr_hex> [--writes]`: instructions referencing an absolute RAM address.
- `l04_ramimg.py <flat.bin> blink [table_hex]` / `dword <ram_hex> [n]`: initialised-RAM values and the LED pattern table.
