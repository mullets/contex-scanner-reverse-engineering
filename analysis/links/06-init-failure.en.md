# 06 — What the firmware does when initialization has an error (5 Dec 2026)

Portuguese (main): [06-falha-de-inicializacao.md](06-falha-de-inicializacao.md)

Static analysis of firmware 6G_1094 ("HEX" file-map addresses; offset = HEX − 0x20000). Nothing was run on the scanner.

- **FACT:** boot always reaches FireWire init, with or without camera errors: all paths converge at HEX 0x4303B, which calls `sci initializing` (0x54BBC) unconditionally.
- **FACT:** the 1394 chip self-test result (0xB729C, error 60-85) is not checked; the `pfi` task is created (0xB1C24) and on its first run loads the Config ROM with the scanner name (0xBACDC → 0xBA98C → 0xB75CC). The name in Device Manager proves this happened.
- **FACT, new:** at HEX 0x430BF, if **any error is active** and test mode is normal (`[0x4BAAC]` < 2), the firmware prints "ini system failed to initialize" and the error list, prints "dst SoftPower system" statistics, masks master-PIC IR0 (Timer 0 output) at 0xF021, and enters an **endless loop** (0x4312D–0x4317D) toggling port 0x260 bit 10. The normal end of init (0x4317F: paper check, `pad init adjust`, message 9 to `pss`) never runs.
- **FACT:** console command `selftest noerr` writes 2 to `[0x4BAAC]` (0x4EEBE) and cold-reboots; with 2, the check at 0x430D1 skips the loop and init completes despite errors (`off` = 0, `on` = 1, `life` = 3).
- **DEDUCTION:** with an active boot error the scanner is half-initialized: FireWire tasks answer with the name, but the supervisor, paper and calibration never become ready. Login and INQUIRY do not check error state, but later driver commands may fail or time out, which Windows may report as Code 10. So a camera error **could** cause Code 10 indirectly. Not proven.
- Tests: console on J12 (look for "ini system failed to initialize"); Linux `firewire-sbp2`. `selftest noerr` is a write (persistence in SafeRam unverified): only after a double backup, then restore with `selftest off`.
