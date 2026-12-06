# Compras (5/dez/2026, para chegar na semana de 7/dez)

| Item | Para quê | Sugestão | Preço visto | Link |
|---|---|---|---|---|
| Cabo USB–RS232 com chip FTDI | Console do J12 (RS-232 de verdade, ±5 V) | Comm5 1S-USB (marca brasileira, chip FTDI) | R$ 250 | https://www.mercadolivre.com.br/cabo-conversor-adaptador-usb-serial-rs232-comm5-1s-usb-ftdi-cor-preto/p/MLB19945933 |
| Alternativa mais barata | idem | Cabos genéricos "chipset FTDI" | R$ 142 | https://www.mercadolivre.com.br/cabo-conversor-usb-serial-chipset-ftdi-rs232-db9-clp-ihm/up/MLBU3510758401 (risco de chip FTDI falsificado) |
| Conector DB9 fêmea com borne | Ligar 3 fios do J12 (GND, TX, RX) no cabo sem solda | qualquer um da lista | R$ 27–32 | https://www.mercadolivre.com.br/conector-db9-femea-com-borne-parafuso-serial-rs232-rs485-caef-eletronics/p/MLB37855663 |
| Jumpers fêmea-fêmea (Dupont) | Do borne até os pinos do J12 | kit comum | ~R$ 10 | — |

Por que FTDI: o console usa ~111.607 baud, valor fora do padrão. O FTDI gera essa taxa com erro de ~0,02 % (3 MHz / 26,875). Chips CH340/PL2303 baratos podem não aceitar taxas fora do padrão.

**Não ligar** adaptador USB-TTL (3,3/5 V) direto no J12.
