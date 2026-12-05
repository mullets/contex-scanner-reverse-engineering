# Ligação firmware ↔ hardware

Análise estática do firmware 6G_1094 ligada à placa SUCF01 (5/dez/2026). Rótulos: FATO, DEDUÇÃO, NÃO VERIFICADO. Nada foi executado no scanner.

1. [Pinos da CPU, chip-selects, GPIO](01-cpu-pins-chip-selects.md)
2. [Registradores do FPGA/CPLD e periféricos](02-fpga-registers-peripherals.md)
3. [FireWire IMDB / SBP-2](03-firewire-imdb-sbp2.md)
4. [Câmeras e caminho da imagem](04-cameras-image-path.md)
5. [Boot, flash, reset, serial](05-boot-flash-reset-serial.md)
6. [O que acontece quando a inicialização tem erro](06-falha-de-inicializacao.md) — laço de falha e Código 10

Scripts: ../../tools/links/ (vários foram escritos em paralelo; os prefixos l02_, l04_, ex_ indicam o relatório a que pertencem).

---

**English.** Static analysis of firmware 6G_1094 linked to the SUCF01 board. Nothing was run on the scanner. Reports: CPU pins and chip-selects; FPGA/CPLD registers; FireWire IMDB/SBP-2; cameras and image path; boot, flash, reset and serial.
