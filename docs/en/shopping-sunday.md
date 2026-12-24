# Shopping (5 Dec 2026, to arrive in the week of 7 Dec)

*Translated from [docs/pt-BR/compras-domingo.md](../pt-BR/compras-domingo.md). Links are Brazilian shops.*

| Item | What for | Suggestion | Price seen | Link |
|---|---|---|---|---|
| USB–RS232 cable with FTDI chip | J12 console (true RS-232, ±5 V) | Comm5 1S-USB (Brazilian brand, FTDI chip) | R$ 250 | https://www.mercadolivre.com.br/cabo-conversor-adaptador-usb-serial-rs232-comm5-1s-usb-ftdi-cor-preto/p/MLB19945933 |
| Cheaper alternative | same | Generic "FTDI chipset" cables | R$ 142 | https://www.mercadolivre.com.br/cabo-conversor-usb-serial-chipset-ftdi-rs232-db9-clp-ihm/up/MLBU3510758401 (risk of a counterfeit FTDI chip) |
| Female DB9 connector with screw terminals | Connect 3 wires from J12 (GND, TX, RX) to the cable without soldering | any from the list | R$ 27–32 | https://www.mercadolivre.com.br/conector-db9-femea-com-borne-parafuso-serial-rs232-rs485-caef-eletronics/p/MLB37855663 |
| Female-female jumpers (Dupont) | From the terminal block to the J12 pins | common kit | ~R$ 10 | — |

Why FTDI: the console uses ~111,607 baud, a non-standard rate. FTDI generates it with ~0.02 % error (3 MHz / 26.875). Cheap CH340/PL2303 chips may not accept non-standard rates.

**Do not connect** a USB-TTL adapter (3.3/5 V) straight to J12.
