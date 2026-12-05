# Ferramentas

Scripts escritos na análise do firmware `6G_1094`. Rodaram num ambiente de trabalho e ainda têm **caminhos fixos** (`/home/claude/fw/...`); ajuste no topo antes de usar. O firmware não está incluído (veja ../NOTICE.md).

| Pasta | Conteúdo |
|---|---|
| `firmware/` | Desmontagem (capstone, 32/16 bits), conversão hex→bin do `.fir` (estilo Intel hex), referências cruzadas, varredura de portas de E/S, strings e mapa de RAM, geradores das notas em `analysis/` |
| `ctxprgm/` | Apoio ao `CtxPrgm.exe` (programador Windows) e leitura dos registros de carga em RAM |
| `fpga/` | Leitura e extração das imagens Altera `.fpg` (montagem, extração, varredura de E/S) |
| `esp32-monitor/` | `scanner_monitor.ino`: registrador de trilhos com ESP32 (3,3 V / 5 V por divisores) e escuta da serial. Só medição |
| `maps/` | `gen_map.py`: desenha rótulos de pinos sobre foto da placa (usado no mapa da CPU) |
| `links/` | Scripts dos relatórios de ligação firmware ↔ hardware |

Requisitos: Python 3, `capstone`, `pefile`, `Pillow`.
Convenção de endereço nas notas: `HEX` = endereço no mapa do arquivo, `offset = HEX - 0x20000`, `VA = 0x400000 + HEX`.

---

**English.** Scripts from the `6G_1094` firmware analysis; they contain hard-coded paths (`/home/claude/fw/...`) to edit before use. Firmware not included. Folders: firmware (disassembly, hex→bin, xrefs, I/O scan), ctxprgm, fpga (Altera `.fpg` parser/carver), esp32-monitor (read-only rail logger), maps, links. Requires Python 3, capstone, pefile, Pillow.
