/*
  Scanner HP Designjet 815mfp (Contex) - monitor de alimentacao e escuta da serial
  ---------------------------------------------------------------------------------
  Para ESP32 classico (DevKit). Em outros modelos (S3, C3) troque os pinos.

  O que faz:
   1) Grava a subida dos dois trilhos (3,3 V e 5 V) no instante em que o scanner liga
      e imprime um resumo: tempo de subida, pico, quedas depois de subir.
   2) Fica vigiando os trilhos e avisa quando ha queda ou variacao.
   3) Repassa para o computador tudo o que chegar no pino de escuta serial
      (115200 8N1), para ler o log de partida do scanner quando o ponto for achado.

  LIGACOES (o ESP32 e alimentado SO pelo USB do computador):
   GND do ESP32 ----------------------------- GND_T1 (placa de interface) ou GND2 (placa principal)
   ponto de 3,3 V do scanner --[10k]--+--[10k]-- GND      o no "+" vai ao GPIO34
   ponto de 5 V do scanner ----[22k]--+--[10k]-- GND      o no "+" vai ao GPIO35
   (opcional) saida serial do scanner --[1k]-- GPIO16     so depois de confirmar que o ponto e de 3,3 V
   Ligue os DOIS divisores. Pino de medida solto da leitura falsa: se nao usar um, ligue-o ao GND.

  NUNCA ligue os pinos 3V3 ou 5V/VIN do ESP32 ao scanner.
  Se usar outros resistores, corrija FATOR_A / FATOR_B = (R_de_cima + R_de_baixo) / R_de_baixo.
  A tensao no pino do ESP32 tem de ficar abaixo de 2,4 V.

  Monitor serial do computador: 115200 baud.
  Comandos (digite e envie): c = despeja a ultima captura em CSV, r = leitura de agora, ? = ajuda

  Limites: o conversor do ESP32 erra alguns por cento no valor absoluto. Use o multimetro para
  o valor exato e este programa para a FORMA (subida, quedas, variacao). Ele enxerga eventos
  de fracao de milissegundo para cima, nao ruido rapido.
*/

#include <Arduino.h>

// ---------------- configuracao ----------------
const int   PINO_A  = 34;        // trilho A (3,3 V)
const int   PINO_B  = 35;        // trilho B (5 V)
const float FATOR_A = 2.0f;      // (10k + 10k) / 10k
const float FATOR_B = 3.2f;      // (22k + 10k) / 10k
const char  NOME_A[] = "3V3";
const char  NOME_B[] = "5V ";

const int      PINO_RX       = 16;      // escuta da serial de depuracao do scanner
const bool     RX_INVERTIDO  = false;   // true se o sinal vier invertido
const uint32_t BAUD_SCANNER  = 115200;
const uint32_t BAUD_USB      = 115200;

const int   N_AMOSTRAS   = 4000;  // tamanho da captura (pares de leitura)
const int   N_ANTES      = 300;   // amostras guardadas de antes do disparo
const float LIMIAR_LIGA  = 300;   // mV no trilho: acima disto o scanner esta ligando
const float LIMIAR_VARIA = 150;   // mV: desvio da media que vira aviso
// ------------------------------------------------

// tipos declarados antes de qualquer funcao
struct Resumo { float final_mv, pico, min_depois, recuo; float t10, t90; int quedas; bool subiu; };
enum Estado { ESPERA, VIGIA };

HardwareSerial Escuta(1);

static uint16_t capA[N_AMOSTRAS], capB[N_AMOSTRAS];   // mV no pino
static uint32_t capT[N_AMOSTRAS];                     // micros()
static int      capN = 0;                             // amostras validas na captura
static uint16_t anelA[N_ANTES], anelB[N_ANTES];
static uint32_t anelT[N_ANTES];
static int      anelPos = 0, anelCheio = 0;

static Estado estado = ESPERA;

// estatistica da vigia
static uint32_t jan_inicio = 0, jan_n = 0;
static float jan_somaA = 0, jan_somaB = 0, jan_minA = 1e9, jan_maxA = 0, jan_minB = 1e9, jan_maxB = 0;
static float medA = 0, medB = 0;
static int   seguidasA = 0, seguidasB = 0;
static uint32_t ultimo_aviso = 0, ultimo_status = 0, baixo_desde = 0;
static uint32_t t_ligou = 0;

static inline float lerA() { return analogReadMilliVolts(PINO_A) * FATOR_A; }
static inline float lerB() { return analogReadMilliVolts(PINO_B) * FATOR_B; }

static void repassaSerial() {
  int n = Escuta.available();
  while (n-- > 0) Serial.write((uint8_t)Escuta.read());
}

static Resumo resume(const uint16_t *v, float fator, int n, uint32_t t0) {
  Resumo r; r.final_mv = 0; r.pico = 0; r.min_depois = 1e9; r.recuo = 0; r.t10 = -1e9f; r.t90 = -1e9f; r.quedas = 0; r.subiu = false;
  int ult = n < 200 ? n : 200;
  for (int i = n - ult; i < n; i++) r.final_mv += v[i] * fator;
  r.final_mv /= ult;
  if (r.final_mv < LIMIAR_LIGA) return r;           // este trilho nao subiu
  float n10 = 0.10f * r.final_mv, n88 = 0.88f * r.final_mv, n90 = 0.90f * r.final_mv, n97 = 0.97f * r.final_mv, topo = 0;
  int i90 = -1; bool abaixo = false, firme = false;
  for (int i = 0; i < n; i++) {
    float x = v[i] * fator;
    if (x > r.pico) r.pico = x;
    float t_ms = (int32_t)(capT[i] - t0) / 1000.0f;
    if (r.t10 < -1e8f && x >= n10) r.t10 = t_ms;
    if (i90 < 0) {
      if (x > topo) topo = x;
      if (topo - x > r.recuo) r.recuo = topo - x;
      if (x >= n90) { i90 = i; r.t90 = t_ms; r.subiu = true; }
    } else {
      if (!firme && x >= n97) firme = true;          // so mede o minimo depois de estabilizar
      if (firme && x < r.min_depois) r.min_depois = x;
      if (x < n88) { if (!abaixo) { r.quedas++; abaixo = true; } } else if (x >= n90) abaixo = false;
    }
  }
  if (!firme) r.min_depois = r.final_mv;
  return r;
}

static void imprimeResumo(const char *nome, const Resumo &r) {
  if (r.final_mv < LIMIAR_LIGA) { Serial.printf("# %s: nao subiu (ficou em %.0f mV)\n", nome, r.final_mv); return; }
  if (!r.subiu) { Serial.printf("# %s: final %.0f mV, mas nao chegou a 90%% dentro da captura\n", nome, r.final_mv); return; }
  Serial.printf("# %s: final %.0f mV | 10%%->90%% em %.2f ms | chegou a 90%% aos %.2f ms | pico %.0f mV\n",
                nome, r.final_mv, r.t90 - r.t10, r.t90, r.pico);
  Serial.printf("#      maior recuo durante a subida %.0f mV | menor valor depois de subir %.0f mV | quedas abaixo de 88%%: %d\n",
                r.recuo, r.min_depois, r.quedas);
}

static void captura(uint32_t t_disparo) {
  // copia o que havia antes do disparo
  capN = 0;
  int qtd = anelCheio ? N_ANTES : anelPos;
  int ini = anelCheio ? anelPos : 0;
  for (int k = 0; k < qtd; k++) {
    int j = (ini + k) % N_ANTES;
    capA[capN] = anelA[j]; capB[capN] = anelB[j]; capT[capN] = anelT[j]; capN++;
  }
  // captura o mais rapido possivel
  while (capN < N_AMOSTRAS) {
    capT[capN] = micros();
    capA[capN] = (uint16_t)analogReadMilliVolts(PINO_A);
    capB[capN] = (uint16_t)analogReadMilliVolts(PINO_B);
    capN++;
  }
  float dur_ms = (capT[capN - 1] - capT[0]) / 1000.0f;
  Resumo ra = resume(capA, FATOR_A, capN, t_disparo);
  Resumo rb = resume(capB, FATOR_B, capN, t_disparo);
  Serial.println();
  Serial.println("# ================= PARTIDA CAPTURADA =================");
  Serial.printf("# %d amostras em %.0f ms (%.1f kHz por trilho)\n", capN, dur_ms, capN / dur_ms);
  imprimeResumo(NOME_A, ra);
  imprimeResumo(NOME_B, rb);
  if (ra.subiu && rb.subiu)
    Serial.printf("# ordem: %s chegou a 90%% %.2f ms %s do %s\n", NOME_B, fabsf(rb.t90 - ra.t90),
                  rb.t90 < ra.t90 ? "antes" : "depois", NOME_A);
  Serial.println("# digite c para ver a captura completa em CSV");
  Serial.println("# =====================================================");
}

static void despejaCSV() {
  if (capN == 0) { Serial.println("# ainda nao ha captura"); return; }
  Serial.println("t_ms;3V3_mV;5V_mV");
  for (int i = 0; i < capN; i++) {
    Serial.printf("%.3f;%.0f;%.0f\n", (int32_t)(capT[i] - t_ligou) / 1000.0f, capA[i] * FATOR_A, capB[i] * FATOR_B);
    if ((i & 63) == 0) repassaSerial();
  }
  Serial.println("# fim do CSV");
}

static void zeraJanela(uint32_t agora) {
  jan_inicio = agora; jan_n = 0; jan_somaA = jan_somaB = 0;
  jan_minA = jan_minB = 1e9; jan_maxA = jan_maxB = 0;
}

static void comandos() {
  while (Serial.available()) {
    int c = Serial.read();
    if (c == 'c' || c == 'C') despejaCSV();
    else if (c == 'r' || c == 'R') Serial.printf("# agora: %s %.0f mV | %s %.0f mV\n", NOME_A, lerA(), NOME_B, lerB());
    else if (c == '?') Serial.println("# c = captura em CSV | r = leitura de agora");
  }
}

void setup() {
  Serial.begin(BAUD_USB);
  delay(300);
  Escuta.setRxBufferSize(16384);
  Escuta.begin(BAUD_SCANNER, SERIAL_8N1, PINO_RX, -1, RX_INVERTIDO);
  Serial.println();
  Serial.println("# Monitor do scanner pronto. c = CSV, r = leitura, ? = ajuda");
  float a = lerA(), b = lerB();
  if (a > LIMIAR_LIGA || b > LIMIAR_LIGA) {
    Serial.printf("# scanner ja esta ligado (%s %.0f mV, %s %.0f mV). Desligue e ligue para capturar a partida.\n", NOME_A, a, NOME_B, b);
    estado = VIGIA; t_ligou = micros(); medA = a; medB = b; zeraJanela(millis());
  } else {
    Serial.println("# esperando o scanner ligar...");
  }
}

void loop() {
  repassaSerial();
  comandos();

  uint32_t t = micros();
  uint16_t pa = (uint16_t)analogReadMilliVolts(PINO_A);
  uint16_t pb = (uint16_t)analogReadMilliVolts(PINO_B);
  float a = pa * FATOR_A, b = pb * FATOR_B;
  uint32_t agora = millis();

  if (estado == ESPERA) {
    anelA[anelPos] = pa; anelB[anelPos] = pb; anelT[anelPos] = t;
    if (++anelPos >= N_ANTES) { anelPos = 0; anelCheio = 1; }
    if (a > LIMIAR_LIGA || b > LIMIAR_LIGA) {
      t_ligou = t;
      captura(t);
      estado = VIGIA; anelPos = 0; anelCheio = 0;
      medA = 0; medB = 0; seguidasA = seguidasB = 0; baixo_desde = 0;
      zeraJanela(millis()); ultimo_status = millis();
    }
    return;
  }

  // ---------------- VIGIA ----------------
  jan_n++; jan_somaA += a; jan_somaB += b;
  if (a < jan_minA) jan_minA = a;
  if (a > jan_maxA) jan_maxA = a;
  if (b < jan_minB) jan_minB = b;
  if (b > jan_maxB) jan_maxB = b;

  // desvio em relacao a media da janela anterior (precisa de 2 leituras seguidas)
  if (medA > LIMIAR_LIGA) seguidasA = (fabsf(a - medA) > LIMIAR_VARIA) ? seguidasA + 1 : 0;
  if (medB > LIMIAR_LIGA) seguidasB = (fabsf(b - medB) > LIMIAR_VARIA) ? seguidasB + 1 : 0;
  if ((seguidasA == 2 || seguidasB == 2) && agora - ultimo_aviso > 200) {
    ultimo_aviso = agora;
    Serial.printf("\n# AVISO aos %.2f s: %s %.0f mV (media %.0f) | %s %.0f mV (media %.0f)\n",
                  (int32_t)(t - t_ligou) / 1e6f, NOME_A, a, medA, NOME_B, b, medB);
  }

  // scanner desligou?
  if (a < LIMIAR_LIGA && b < LIMIAR_LIGA) {
    if (baixo_desde == 0) baixo_desde = agora ? agora : 1;
    else if (agora - baixo_desde > 300) {
      Serial.println("\n# scanner desligou. Esperando ligar de novo...");
      estado = ESPERA; anelPos = 0; anelCheio = 0;
      return;
    }
  } else baixo_desde = 0;

  if (agora - jan_inicio >= 1000 && jan_n > 0) {
    medA = jan_somaA / jan_n; medB = jan_somaB / jan_n;
    if (agora - ultimo_status >= 10000) {
      ultimo_status = agora;
      Serial.printf("\n# %s media %.0f (min %.0f max %.0f) | %s media %.0f (min %.0f max %.0f) mV\n",
                    NOME_A, medA, jan_minA, jan_maxA, NOME_B, medB, jan_minB, jan_maxB);
    }
    zeraJanela(agora);
  }
}
