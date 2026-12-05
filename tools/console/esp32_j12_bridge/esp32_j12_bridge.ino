/*
  esp32_j12_bridge.ino - ponte USB <-> UART2 para o console J12 do HP 815mfp (placa SUCF01)
  ===========================================================================================
  ESBOÇO. Para ESP32 clássico (DevKit com WROOM-32 ou WROVER). Em S3/C3/C6 troque os pinos.

  O que faz
   - UART2 a 111607 baud, 8N1 (a taxa real da placa: divisor 7, relatório
     analysis/links/05-boot-flash-reset-serial.md seção 3.2).
   - Tudo que chega do scanner vai para o USB (o "log": o j12_console.py grava no PC).
   - Espelho opcional (ESPELHO_ATIVO): cópia do que chega do scanner numa segunda saída
     serial (GPIO25), para um segundo registrador (outro PC, ou um gravador serial em
     cartão SD). Assim sobra um log mesmo se o PC travar.
   - PC -> scanner só passa com a CHAVE DE TX fechada (GPIO33 ao GND). Chave aberta =
     SÓ ESCUTA: os bytes do PC são descartados. O LED (GPIO2) acende com TX habilitado.
   - O byte 0xBD nunca é repassado (no firmware ele dispara um despejo de registradores).
   - Linhas da própria ponte começam com "#ponte:" para não confundir com o scanner.

  USE SEMPRE UM MÓDULO MAX3232 NO MEIO. NUNCA LIGUE O ESP32 DIRETO NO J12.
   O J12 mediu 0 V / 0 V / -5,6 V com a placa ligada (MEDIDO pelo dono). Um pino RS-232
   oscila entre cerca de -5,5 V e +5,5 V. Isso destrói um GPIO de 3,3 V.

  LIGAÇÃO (tudo DESLIGADO enquanto liga os fios)
  ---------------------------------------------
   Alimentação do módulo: VCC do módulo <- 3V3 do ESP32.  NUNCA 5 V.
     FATO: o MAX3232 funciona de 3 V a 5,5 V, e a saída lógica do receptor (ROUT) vai
     no máximo até VCC + 0,3 V. Com VCC = 3,3 V ela é segura para o ESP32.
     https://www.ti.com/lit/ds/symlink/max3232.pdf
     Com o módulo em 5 V, a saída iria a 5 V e danificaria o GPIO26.

   Pinos do chip (FATO, encapsulamento SOIC/SSOP/TSSOP de 16 pinos, mesmo datasheet):
     11 = DIN1 (entrada lógica do driver)   14 = DOUT1 (saída RS-232)
     12 = ROUT1 (saída lógica do receptor)  13 = RIN1 (entrada RS-232)
     15 = GND   16 = VCC
   As etiquetas "TXD/RXD" dos módulos variam de vendedor para vendedor. Antes de ligar,
   descubra com o multímetro (continuidade, módulo desligado) qual pino da barra ou do
   DB9 vai a cada pino do chip. Não confie na etiqueta.

     SCANNER J12                 MÓDULO MAX3232                          ESP32
     -----------                 --------------                          -----
     pino em -5,6 V  ----------> RIN1 (13)   ROUT1 (12) ---------------> GPIO26 (RX2)
     pino de 3-7 kOhm <--------- DOUT1 (14)  DIN1  (11) <--------------- GPIO27 (TX2)
     GND (0 Ohm a GND3) -------- GND (15) ------------------------------ GND
                                 VCC (16) <----------------------------- 3V3

   Quem é quem no J12 (HIPÓTESE, NÃO VERIFICADA: nenhuma trilha foi seguida):
     - GND: o pino com cerca de 0 Ohm até o pad GND3 (placa desligada).
     - TX do scanner: o pino em -5,6 V com a placa ligada (saída RS-232 em repouso).
     - RX do scanner: o outro, com 3 a 7 kOhm para o GND (placa desligada; entrada RS-232).
       FATO: a entrada do receptor RS-232 típico tem 3 a 7 kOhm (mesmo datasheet, rI).
   Fase 1 (SÓ ESCUTA): ligue só GND e "pino em -5,6 V -> RIN1". Deixe DOUT1 solto e a
   chave de TX aberta. Fase 2 (comandos seguros): ligue DOUT1 ao RX do scanner.
   Nunca ligue duas saídas juntas (DOUT1 no pino em -5,6 V).

   Chave de TX: um interruptor (ou jumper) entre GPIO33 e GND. Aberto = só escuta.
   Espelho (opcional): GPIO25 -> RX do segundo registrador (3,3 V), GND comum.

  No PC: python3 j12_console.py <porta do ESP32> --baud 115200
   (o lado USB da ponte roda a 115200; a conversão para 111607 é feita aqui).
   O j12_console abre a porta com DTR e RTS desligados, o que não reinicia o DevKit.
   Taxa real do UART2: impressa no começo ("#ponte: UART2 real = ..."). DEDUÇÃO: o UART do
   ESP32 tem divisor fracionário e chega perto de 111607; confira o número impresso.

  Pinos escolhidos: 26/27/25/33 servem no WROOM e no WROVER (16/17 são da PSRAM no WROVER).
  Evitados: 0, 2*, 5, 12, 15 (pinos de boot), 6-11 (flash), 34-39 (só entrada).
  (*) GPIO2 só como LED de saída depois do boot, como na maioria dos DevKits.
*/

#include <Arduino.h>

// ----------------------------------------------------------------- configuração
#define TAXA_USB          115200     // lado PC
#define TAXA_J12          111607     // lado scanner (taxa real da placa)
#define PINO_RX2          26         // <- ROUT1 do MAX3232
#define PINO_TX2          27         // -> DIN1 do MAX3232
#define PINO_CHAVE_TX     33         // chave ao GND = TX habilitado
#define PINO_LED          2          // aceso = TX habilitado
#define ESPELHO_ATIVO     0          // 1 = copia o que vem do scanner para GPIO25
#define PINO_ESPELHO      25
#define TAXA_ESPELHO      115200
#define BYTE_PROIBIDO     0xBD       // dispara "Current CS:EIP:" no firmware (HEX 0x20517)

HardwareSerial J12(2);
#if ESPELHO_ATIVO
HardwareSerial Espelho(1);
#endif

static bool txHabilitado = false;
static uint32_t descartados = 0;
static uint32_t ultimoAvisoMs = 0;

static void avisoPonte(const char *msg) {
  // começa com CR LF para não grudar numa linha do scanner
  Serial.print("\r\n#ponte: ");
  Serial.println(msg);
}

static bool leChave() {
  // INPUT_PULLUP: aberto = HIGH = só escuta. Filtra trepidação com 3 leituras.
  int baixos = 0;
  for (int i = 0; i < 3; i++) {
    if (digitalRead(PINO_CHAVE_TX) == LOW) baixos++;
    delayMicroseconds(200);
  }
  return baixos == 3;
}

void setup() {
  pinMode(PINO_CHAVE_TX, INPUT_PULLUP);
  pinMode(PINO_LED, OUTPUT);
  digitalWrite(PINO_LED, LOW);

  Serial.setRxBufferSize(1024);
  Serial.begin(TAXA_USB);

  J12.setRxBufferSize(8192);         // o boot despeja muito texto de uma vez
  J12.begin(TAXA_J12, SERIAL_8N1, PINO_RX2, PINO_TX2);

#if ESPELHO_ATIVO
  Espelho.begin(TAXA_ESPELHO, SERIAL_8N1, -1, PINO_ESPELHO);   // só TX
#endif

  delay(200);
  char buf[96];
  avisoPonte("esp32_j12_bridge pronto. Use SEMPRE o MAX3232 em 3,3 V entre o J12 e o ESP32.");
  snprintf(buf, sizeof(buf), "UART2 pedido = %d baud, real = %lu baud, 8N1, RX=GPIO%d TX=GPIO%d",
           TAXA_J12, (unsigned long)J12.baudRate(), PINO_RX2, PINO_TX2);
  avisoPonte(buf);
  txHabilitado = leChave();
  digitalWrite(PINO_LED, txHabilitado ? HIGH : LOW);
  avisoPonte(txHabilitado ? "TX para o scanner HABILITADO (chave fechada)"
                          : "SO ESCUTA: TX para o scanner bloqueado (chave aberta)");
}

void loop() {
  // 1) scanner -> PC (e espelho). Prioridade: nada que chega pode se perder.
  uint8_t bloco[256];
  int n = J12.available();
  while (n > 0) {
    int k = J12.readBytes(bloco, n > (int)sizeof(bloco) ? sizeof(bloco) : n);
    Serial.write(bloco, k);
#if ESPELHO_ATIVO
    Espelho.write(bloco, k);
#endif
    n = J12.available();
  }

  // 2) chave de TX: avisa quando muda
  bool agora = leChave();
  if (agora != txHabilitado) {
    txHabilitado = agora;
    digitalWrite(PINO_LED, txHabilitado ? HIGH : LOW);
    avisoPonte(txHabilitado ? "TX para o scanner HABILITADO (chave fechada)"
                            : "SO ESCUTA: TX para o scanner bloqueado (chave aberta)");
  }

  // 3) PC -> scanner, só com a chave fechada
  while (Serial.available() > 0) {
    int c = Serial.read();
    if (c < 0) break;
    if (!txHabilitado || c == BYTE_PROIBIDO) {
      descartados++;
      continue;
    }
    J12.write((uint8_t)c);
  }
  if (descartados > 0 && millis() - ultimoAvisoMs > 2000) {
    char buf[80];
    snprintf(buf, sizeof(buf), "%lu byte(s) do PC descartado(s) (so escuta ou 0xBD)",
             (unsigned long)descartados);
    avisoPonte(buf);
    descartados = 0;
    ultimoAvisoMs = millis();
  }
}
