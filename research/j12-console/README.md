# Console serial pelo J12 (5/dez/2026)

> **Atualização 7/dez:** J12 confirmado e funcionando como console RS-232 a 111607 baud, 8N1. Pino 3 TX, pino 1 GND, pino 2 RX conforme ligação registrada; confirmar orientação física. Hipóteses anteriores abaixo são históricas. Ver [resumo da bancada](../../docs/pt-BR/hp815mfp-resumo-2026-12-07.md) e [ferramenta atualizada](../../tools/console/README.md).

Estudo para ler o console do firmware pelo conector J12 da placa SUCF01. Nada foi ligado nem executado no scanner ainda. Rótulos: FATO, DEDUÇÃO, NÃO VERIFICADO.

| # | Documento | Assunto |
|---|---|---|
| 01 | [Hardware e adaptador](01-hardware-e-adaptador.md) | IC48, pinos do J12, como identificar com segurança, o que comprar |
| 02 | [Comandos e protocolo](02-comandos-e-protocolo.md) | Os 164 comandos classificados; log de boot esperado; o que grava |
| 03 | [Procedimento de bancada](03-procedimento-de-bancada.md) | Ordem: identificar pinos, só escutar o boot, depois comandos seguros |
| — | [tools/console](../../tools/console/README.md) | `j12_console.py` (log com hora, só deixa enviar comandos da lista segura), ponte ESP32 |

## O essencial

**Ligação**
- DEDUÇÃO: o IC48 é um transceptor RS-232 da família 3222. Nos três candidatos, o lado RS-232 é igual: saída de transmissão no pino 17, entrada de recepção no 16, terra no 18. Siga cada pino do J12 com o multímetro até o IC48.
- FATO (código): console a cerca de **111 607 baud**, 8N1, linha termina com **CR**. Um cabo com chip FTDI consegue 111 628 baud (erro desprezível); em 115200 funciona no limite.
- Nunca ligar ao J12 nada de nível lógico (USB-TTL, ESP32, Arduino) sem um módulo MAX3232 no meio: ali há −5,6 V.

**O que comprar (escolha uma)**
1. Cabo USB→RS-232 DB9 com chip FTDI (DSD TECH SH-RS232A), R$ 98, Amazon: o mais garantido, aceita a taxa exata.
2. Cabo USB→RS-232 CH340 (Eletrogate), R$ 16,90: barato; conferir o nível ao receber; só 115200.
3. Módulo MAX3232 com DB9 (Baú da Eletrônica), R$ 9,80, + um adaptador USB-TTL ou o ESP32 que você já tem.
- Mais: adaptador DB9 fêmea para bornes (R$ 7,90), para ligar os 3 fios sem solda.

**Comandos**
- FATO: não há senha nem modo de serviço. Há eco; responde " OK!" ou " Ha!". Máximo de 64 caracteres; a linha some depois de ~10 s parada.
- FATO: **uma linha que começa com número abre um menu de testes na hora, sem Enter**, e Enter vazio repete o último teste. O teste 23 grava a EEPROM. O programa bloqueia isso.
- FATO: o console continua respondendo mesmo no laço "ini system failed to initialize".
- PROIBIDOS até o backup duplo: `set trace level`/`tr` (gravam a flash), qualquer reboot (`reboot`, `cold boot`, `boot mode`, `selftest`: gravam a SafeRam antes de reiniciar), calibrações, `set sn`, `out reg`/`outw reg`, `set err`, `test mode`.
- Mais úteis na primeira sessão: `hello` (lista os comandos), `who are you`, `show errors`, `show status`, `show trace` (repete o log desde o boot), `show saferam`, **`show scsi status`** (estado do FireWire: login, node ID, EUI-64 de quem logou, contadores de erro). Rodar `show scsi status` três vezes: sem cabo FireWire, com cabo, e depois que o Windows mostrar o Código 10.
- `show sn` e `who are you` mostram o número de série: não publicar esses logs sem apagar o número.

**Backup**
- FATO: não existe comando que despeje bytes brutos da SafeRam, dos blocos de parâmetros ou da flash. Pelo console só dá para guardar texto (`show saferam`, `show pmb`, `who are you`). Um backup byte a byte exige ler os chips fora do console (programador de EEPROM I2C e de flash).

## Próximo passo

1. Comprar o adaptador.
2. Seguir o [procedimento](03-procedimento-de-bancada.md): identificar os pinos, ligar só a recepção do adaptador ao TX do scanner e o terra, capturar o boot com `j12_console.py` em modo só escuta.
3. Mandar o log para análise (sem o número de série).

---

**English summary.** Study for reading the firmware console on J12 (SUCF01). IC48 is probably a 3222-family RS-232 transceiver (T1OUT pin 17, R1IN 16, GND 18). Console runs at ~111,607 baud 8N1, CR line ending; an FTDI cable can hit 111,628 baud. Buy an FTDI USB-RS232 cable (~R$ 98), a CH340 cable (~R$ 17) or a MAX3232 module (~R$ 10) with an existing USB-TTL/ESP32. No password; lines starting with a digit run hidden hardware tests immediately (test 23 writes the EEPROM) and are blocked by the tool. Reboot commands and `set trace level` write SafeRam/flash and are forbidden before a double backup. Key command: `show scsi status` (FireWire login state). No raw dump command exists; byte-level backup needs off-board chip reads.
