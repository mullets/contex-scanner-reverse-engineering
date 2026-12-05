# Tools / Ferramentas

Scripts written during the analysis of firmware `6G_1094`. They were run in a scratch workspace and still contain **hard-coded paths** (`/home/claude/fw/...`); edit the paths at the top before use. The firmware itself is not included (see ../NOTICE.md).
Scripts escritos na análise do firmware `6G_1094`. Rodaram num ambiente de trabalho e ainda têm **caminhos fixos** (`/home/claude/fw/...`); ajuste no topo antes de usar. O firmware não está incluído.

| Folder | Content |
|---|---|
| `firmware/` | Disassembly helpers (capstone, 32/16-bit), hex-to-bin for the Intel-hex style `.fir`, cross-references, I/O port scan, string and RAM-map tools, generators for the notes in `analysis/` |
| `ctxprgm/` | Helpers for `CtxPrgm.exe` (the Windows programming tool) and RAM-load record parsing |
| `fpga/` | Parser and carver for the Altera `.fpg` images (build, carve, I/O scan) |
| `esp32-monitor/` | `scanner_monitor.ino`: ESP32 rail recorder (3.3 V / 5 V via dividers) and serial tap. Read-only measurement |
| `maps/` | `gen_map.py`: draws pin labels on a board photo (used for the CPU map) |

Requirements: Python 3, `capstone`, `pefile`, `Pillow`.
Address convention used in the notes: `HEX` = file-map address, `offset = HEX - 0x20000`, `VA = 0x400000 + HEX`.
