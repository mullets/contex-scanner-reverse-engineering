# Ligação do console J12 → DB9

![ligação](j12-db9-ligacao.png)

| J12 (placa SUC) | DB9 do adaptador USB-RS232 FTDI | Função |
|---|---|---|
| 1 | 5 | GND |
| 2 | 3 | RX da placa ← TXD do PC |
| 3 | 2 | TX da placa → RXD do PC |

Nível RS-232 (não TTL). 111607 baud, 8N1: `sudo picocom -b 111607 -g arquivo.txt /dev/ttyUSB0`, sair com Ctrl+A Ctrl+X.
[fato] Ligação usada com sucesso na bancada CAMP em 7/dez/2026.
