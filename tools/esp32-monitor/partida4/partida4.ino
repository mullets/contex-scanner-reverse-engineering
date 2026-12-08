/*
  partida4 - registrador das 4 saidas da fonte PPQ-1003D na partida
  HP Designjet 815mfp / Contex GB67M
  -------------------------------------------------------------------------
  Para ESP32 classico (DevKit com WROOM-32 ou WROVER). So usa o ADC1
  (GPIO32-39), que funciona mesmo com Wi-Fi ligado. Em S2/S3/C3 os pinos
  do ADC sao outros: troque a tabela CANAIS.

  O QUE FAZ
   - Amostra ate 6 canais em ritmo fixo (padrao: 4 canais, 3,3 / 5,3 / 12 / 24 V).
   - Disparo automatico quando qualquer trilho passa de 10 % do nominal
     (2 leituras seguidas), com pre-disparo (o que aconteceu ANTES).
   - Grava ~1,2 s rapido (periodo medido no boot, tipicamente 150-250 us por
     rodada de 4 canais) e mais ~6 s lento (1 ms), para ver quedas quando a
     placa comeca a puxar corrente.
   - Ao terminar, despeja a captura pela USB em bloco CSV marcado
     (#INICIO_CAPTURA ... #FIM_CAPTURA). O script registra_partidas.py grava
     cada bloco num arquivo.
   - Depois da partida fica vigiando; uma queda de mais de 8 % em qualquer
     trilho dispara uma captura do tipo QUEDA (no maximo 1 a cada 15 s).
   - Rearma sozinho quando todos os trilhos ficam abaixo de 5 % por 0,5 s.

  LIGACAO (detalhes e desenho no relatorio research/fonte-2026-12-08/14-...md)
   Para cada trilho:  TRILHO --[R_cima]--+--[R_baixo]-- GND
                                         |
                                         +--[1k]--+-- GPIOxx
                                                  |
                                                [4,7nF]  (e, se tiver, BAT54S
                                                  |       para 3V3 e GND do ESP32)
                                                 GND
   R_cima fica SOLDADO NA PONTA, junto do ponto de medida.
   GND do ESP32 num unico ponto de GND da fonte (ou GND2 da placa).
   NUNCA ligue os pinos 3V3 / 5V / VIN do ESP32 ao scanner. O ESP32 e
   alimentado so pela USB do notebook.

  COMANDOS (uma linha, Enter):
   ?            ajuda
   r            leitura de agora (media de 64), em mV de cada trilho
   t            disparo manual (captura agora)
   d            despeja de novo a ultima captura
   a            rearma (espera a proxima partida)
   p            mostra configuracao e calibracao
   k NOME mV    calibra o ganho do canal NOME com a leitura do multimetro
                (scanner ligado, estavel). Ex.: k 5V3 5281
   k reset      volta todos os ganhos para 1,000

  LIMITES (diga isso a quem for ler as curvas):
   - Erro absoluto de alguns % sem calibrar; ruido de ~10-30 mV no pino
     (vezes o fator do divisor no trilho). Use o multimetro para o valor
     exato e calibre com "k".
   - Abaixo de ~150 mV no pino o ADC le zero (zona morta da atenuacao 11 dB):
     no 24 V isso e ~2,4 V do trilho; no 12 V, ~1,2 V.
   - NAO ve ripple de chaveamento (67/134 kHz), picos de microssegundos nem
     quedas mais curtas que ~1 periodo de amostragem. O filtro RC de ~5 kHz
     na entrada corta isso de proposito (evita serrilhado).
   - Os canais de uma rodada sao lidos em sequencia: ha um atraso de
     ~40-60 us entre o primeiro e o ultimo. Ordem de subida so vale para
     diferencas bem maiores que o periodo.
   - Durante o despejo pela USB (~4 s a 921600) o ESP32 nao amostra.
*/

#include <Arduino.h>
#include <Preferences.h>

#if !defined(CONFIG_IDF_TARGET_ESP32)
#warning "Este sketch foi escrito para o ESP32 classico. Confira os pinos do ADC1 na tabela CANAIS."
#endif

// ======================= configuracao =======================
struct Canal {
  const char *nome;     // aparece no CSV
  int         pino;     // so ADC1: 32, 33, 34, 35, 36, 39
  float       fator;    // (R_cima + R_baixo) / R_baixo
  float       nominal;  // mV do trilho
  bool        ativo;
};

Canal CANAIS[] = {
  // nome   pino fator   nominal  ativo
  { "3V3",  34,  2.00f,  3300.0f, true  },   // 10k + 10k
  { "5V3",  35,  3.20f,  5300.0f, true  },   // 22k + 10k
  { "12V",  32,  8.02f, 12000.0f, true  },   // 33k + 4k7
  { "24V",  33, 16.00f, 24000.0f, true  },   // 150k + 10k
  { "X36",  36,  3.20f,  5300.0f, false },   // extra (ex.: 5V_CAM na placa)
  { "X39",  39,  2.00f,  3300.0f, false },   // extra (ex.: +3 na placa)
};
const int NCAN_MAX = sizeof(CANAIS) / sizeof(CANAIS[0]);

const uint32_t BAUD_USB         = 921600;  // o registra_partidas.py usa o mesmo
const uint32_t PERIODO_LENTO_US = 1000;    // fase lenta
uint32_t       periodoRapidoUs  = 200;     // minimo desejado; o boot aumenta se precisar
const int      N_PRE            = 1000;    // rodadas de pre-disparo (fase rapida)
const int      N_RAPIDO         = 6000;    // rodadas rapidas (inclui o pre-disparo)
const int      N_LENTO          = 6000;    // rodadas lentas depois
const float    LIMIAR_LIGA      = 0.10f;   // fracao do nominal para disparar
const float    LIMIAR_DESLIGA   = 0.05f;   // abaixo disto em todos = desligado
const float    QUEDA_FRAC       = 0.08f;   // queda relativa a media = captura QUEDA
const uint32_t QUEDA_INTERVALO_MS = 15000;
const bool     DESPEJO_AUTOMATICO = true;
// =============================================================

Preferences prefs;
float ganho[NCAN_MAX];

int ativos[NCAN_MAX];      // indices dos canais ativos
int nAtivos = 0;

// buffers (alocados no setup)
uint16_t *buf[NCAN_MAX];   // mV no pino
uint32_t *bufT = nullptr;  // micros() de cada rodada
int nTot = 0;              // rodadas que cabem
int nRap = 0;              // rodadas rapidas (inclui pre)
int nPre = 0;

// anel de pre-disparo
uint16_t *anel[NCAN_MAX];
uint32_t *anelT = nullptr;
int anelPos = 0;
bool anelCheio = false;

int capN = 0;              // rodadas validas na ultima captura
int capIdxDisparo = 0;
uint32_t capTDisparo = 0;
int capNumero = 0;
char capTipo[12] = "-";
char capCanal[8] = "-";
int capAtrasos = 0;

enum Estado { ESPERA, VIGIA };
Estado estado = ESPERA;

float media[NCAN_MAX];
int seguidasLiga = 0, seguidasQueda = 0;
uint32_t baixoDesdeMs = 0, ultimaQuedaMs = 0, ultimoStatusMs = 0;
float janMin[NCAN_MAX], janMax[NCAN_MAX];
uint32_t proximaRodada = 0;
int atrasos = 0;

char linha[64];
int linhaN = 0;

// ----------------------------------------------------------------
static inline float trilho(int c, uint16_t pino_mV) { return pino_mV * CANAIS[c].fator * ganho[c]; }

static inline void leRodada(uint16_t *v) {
  for (int k = 0; k < nAtivos; k++) v[k] = (uint16_t)analogReadMilliVolts(CANAIS[ativos[k]].pino);
}

static void carregaGanhos() {
  prefs.begin("partida4", true);
  for (int c = 0; c < NCAN_MAX; c++) {
    char chave[4] = { 'g', (char)('0' + c), 0, 0 };
    ganho[c] = prefs.getFloat(chave, 1.0f);
    if (!(ganho[c] > 0.5f && ganho[c] < 1.5f)) ganho[c] = 1.0f;
  }
  prefs.end();
}

static void salvaGanho(int c) {
  prefs.begin("partida4", false);
  char chave[4] = { 'g', (char)('0' + c), 0, 0 };
  prefs.putFloat(chave, ganho[c]);
  prefs.end();
}

static bool aloca() {
  // tenta o tamanho cheio; se faltar memoria, reduz as duas fases
  int rap = N_RAPIDO, len = N_LENTO;
  for (int tent = 0; tent < 6; tent++) {
    bool ok = true;
    for (int k = 0; k < NCAN_MAX; k++) { buf[k] = nullptr; anel[k] = nullptr; }
    bufT = (uint32_t *)malloc(sizeof(uint32_t) * (rap + len));
    anelT = (uint32_t *)malloc(sizeof(uint32_t) * N_PRE);
    ok = bufT && anelT;
    for (int k = 0; ok && k < nAtivos; k++) {
      buf[k] = (uint16_t *)malloc(sizeof(uint16_t) * (rap + len));
      anel[k] = (uint16_t *)malloc(sizeof(uint16_t) * N_PRE);
      ok = buf[k] && anel[k];
    }
    if (ok) { nRap = rap; nTot = rap + len; nPre = N_PRE < rap ? N_PRE : rap / 4; return true; }
    free(bufT); free(anelT);
    for (int k = 0; k < NCAN_MAX; k++) { free(buf[k]); free(anel[k]); buf[k] = nullptr; anel[k] = nullptr; }
    rap = rap * 3 / 4; len = len * 3 / 4;
  }
  return false;
}

static void mostraConfig() {
  Serial.printf("# chip %s rev %d, %d nucleo(s), heap livre %u bytes\n",
                ESP.getChipModel(), ESP.getChipRevision(), ESP.getChipCores(), (unsigned)ESP.getFreeHeap());
  Serial.printf("# periodo rapido %u us (%.2f kHz por canal), lento %u us\n",
                (unsigned)periodoRapidoUs, 1000.0f / periodoRapidoUs, (unsigned)PERIODO_LENTO_US);
  Serial.printf("# janela: pre %.0f ms, rapida %.0f ms, lenta %.0f ms\n",
                nPre * periodoRapidoUs / 1000.0f, (nRap - nPre) * periodoRapidoUs / 1000.0f,
                (nTot - nRap) * PERIODO_LENTO_US / 1000.0f);
  for (int k = 0; k < nAtivos; k++) {
    int c = ativos[k];
    Serial.printf("# canal %-4s GPIO%d fator %.3f ganho %.4f nominal %.0f mV (max no pino %.0f mV)\n",
                  CANAIS[c].nome, CANAIS[c].pino, CANAIS[c].fator, ganho[c], CANAIS[c].nominal,
                  CANAIS[c].nominal * 1.25f / CANAIS[c].fator);
  }
}

static void ajuda() {
  Serial.println("# comandos: ? ajuda | r leitura | t disparo manual | d despeja de novo | a rearma");
  Serial.println("#           p configuracao | k NOME mV (calibra) | k reset");
}

// ----------------------------------------------------------------
static void despeja() {
  if (capN == 0) { Serial.println("# ainda nao ha captura"); return; }
  Serial.printf("\n#INICIO_CAPTURA n=%d tipo=%s canal_disparo=%s rodadas=%d idx_disparo=%d atrasos=%d\n",
                capNumero, capTipo, capCanal, capN, capIdxDisparo, capAtrasos);
  Serial.printf("#CONFIG periodo_rapido_us=%u periodo_lento_us=%u n_rapido=%d n_pre=%d\n",
                (unsigned)periodoRapidoUs, (unsigned)PERIODO_LENTO_US, nRap, nPre);
  Serial.print("#CANAIS ");
  for (int k = 0; k < nAtivos; k++) {
    int c = ativos[k];
    Serial.printf("%s:GPIO%d:%.3f:%.4f:%.0f%s", CANAIS[c].nome, CANAIS[c].pino, CANAIS[c].fator, ganho[c],
                  CANAIS[c].nominal, k + 1 < nAtivos ? ";" : "\n");
  }
  Serial.print("t_ms");
  for (int k = 0; k < nAtivos; k++) { Serial.print(','); Serial.print(CANAIS[ativos[k]].nome); }
  Serial.println();
  char s[96];
  for (int i = 0; i < capN; i++) {
    int n = snprintf(s, sizeof(s), "%.3f", (int32_t)(bufT[i] - capTDisparo) / 1000.0f);
    for (int k = 0; k < nAtivos; k++)
      n += snprintf(s + n, sizeof(s) - n, ",%.0f", trilho(ativos[k], buf[k][i]));
    Serial.println(s);
  }
  Serial.printf("#FIM_CAPTURA n=%d\n", capNumero);
}

// resumo rapido no proprio ESP32 (o script do notebook faz a analise completa)
static void resumo() {
  for (int k = 0; k < nAtivos; k++) {
    int c = ativos[k];
    // nivel final = media das ultimas 200 rodadas
    int ult = capN < 200 ? capN : 200;
    float fin = 0;
    for (int i = capN - ult; i < capN; i++) fin += trilho(c, buf[k][i]);
    fin /= ult;
    if (fin < LIMIAR_LIGA * CANAIS[c].nominal) {
      Serial.printf("# %-4s nao subiu (final %.0f mV)\n", CANAIS[c].nome, fin);
      continue;
    }
    const float NADA = -1e9f;
    float t10 = NADA, t50 = NADA, t90 = NADA, pico = 0, minDepois = 1e9f;
    bool firme = false;
    for (int i = 0; i < capN; i++) {
      float x = trilho(c, buf[k][i]);
      float t = (int32_t)(bufT[i] - capTDisparo) / 1000.0f;
      if (x > pico) pico = x;
      if (t10 == NADA && x >= 0.1f * fin) t10 = t;
      if (t50 == NADA && x >= 0.5f * fin) t50 = t;
      if (t90 == NADA && x >= 0.9f * fin) t90 = t;
      if (!firme && x >= 0.97f * fin) firme = true;   // so mede quedas depois de estabilizar
      if (firme && x < minDepois) minDepois = x;
    }
    if (!firme) minDepois = fin;
    Serial.printf("# %-4s final %.0f mV | t50 %.2f ms | 10-90 %.2f ms | pico %.0f (+%.1f%%) | minimo apos estabilizar %.0f (-%.1f%%)\n",
                  CANAIS[c].nome, fin, t50, t90 - t10, pico, 100.0f * (pico - fin) / fin, minDepois,
                  100.0f * (fin - minDepois) / fin);
  }
}

// copia o anel e grava o resto da janela
static void captura(const char *tipo, const char *canal) {
  int qtd = anelCheio ? nPre : anelPos;
  int ini = anelCheio ? anelPos : 0;
  capN = 0;
  for (int j = 0; j < qtd; j++) {
    int p = (ini + j) % nPre;
    bufT[capN] = anelT[p];
    for (int k = 0; k < nAtivos; k++) buf[k][capN] = anel[k][p];
    capN++;
  }
  capIdxDisparo = capN > 0 ? capN - 1 : 0;
  capTDisparo = capN > 0 ? bufT[capIdxDisparo] : micros();
  capAtrasos = 0;
  uint16_t v[NCAN_MAX];
  uint32_t prox = micros();
  while (capN < nTot) {
    uint32_t per = capN < nRap ? periodoRapidoUs : PERIODO_LENTO_US;
    while ((int32_t)(micros() - prox) < 0) { }
    uint32_t agora = micros();
    if ((int32_t)(agora - prox) > (int32_t)per) { capAtrasos++; prox = agora; }
    bufT[capN] = agora;
    leRodada(v);
    for (int k = 0; k < nAtivos; k++) buf[k][capN] = v[k];
    capN++;
    prox += per;
  }
  capNumero++;
  strncpy(capTipo, tipo, sizeof(capTipo) - 1);
  strncpy(capCanal, canal, sizeof(capCanal) - 1);
  Serial.printf("\n# ===== captura %d (%s, disparo em %s): %d rodadas, %d atrasos =====\n",
                capNumero, capTipo, capCanal, capN, capAtrasos);
  resumo();
  if (DESPEJO_AUTOMATICO) despeja();
  else Serial.println("# digite d para o CSV");
  anelPos = 0; anelCheio = false;
  proximaRodada = micros();
}

// ----------------------------------------------------------------
static void leituraAgora() {
  float soma[NCAN_MAX] = { 0 };
  uint16_t v[NCAN_MAX];
  for (int i = 0; i < 64; i++) { leRodada(v); for (int k = 0; k < nAtivos; k++) soma[k] += v[k]; delayMicroseconds(300); }
  Serial.print("# agora:");
  for (int k = 0; k < nAtivos; k++) {
    int c = ativos[k];
    Serial.printf(" %s %.0f mV (pino %.0f) |", CANAIS[c].nome, soma[k] / 64.0f * CANAIS[c].fator * ganho[c], soma[k] / 64.0f);
  }
  Serial.println();
}

static void calibra(const char *arg) {
  char nome[8]; float ref;
  if (strncmp(arg, "reset", 5) == 0) {
    for (int c = 0; c < NCAN_MAX; c++) { ganho[c] = 1.0f; salvaGanho(c); }
    Serial.println("# ganhos zerados para 1,000");
    return;
  }
  if (sscanf(arg, "%7s %f", nome, &ref) != 2) { Serial.println("# uso: k NOME mV   (ex.: k 5V3 5281)"); return; }
  for (int k = 0; k < nAtivos; k++) {
    int c = ativos[k];
    if (strcasecmp(nome, CANAIS[c].nome) != 0) continue;
    double soma = 0; int n = 512;
    for (int i = 0; i < n; i++) { soma += analogReadMilliVolts(CANAIS[c].pino); delayMicroseconds(200); }
    float semGanho = (float)(soma / n) * CANAIS[c].fator;
    if (semGanho < 0.3f * CANAIS[c].nominal) { Serial.println("# trilho desligado ou fio solto: nao calibrei"); return; }
    float g = ref / semGanho;
    if (g < 0.8f || g > 1.2f) { Serial.printf("# ganho %.3f fora de 0,8-1,2: confira resistores e fator. Nao salvei.\n", g); return; }
    ganho[c] = g; salvaGanho(c);
    Serial.printf("# %s: lido %.0f mV sem ganho, multimetro %.0f mV -> ganho %.4f (salvo)\n", CANAIS[c].nome, semGanho, ref, g);
    return;
  }
  Serial.println("# canal nao encontrado (use o nome do CSV: 3V3, 5V3, 12V, 24V...)");
}

static void trataLinha(char *s) {
  while (*s == ' ') s++;
  switch (s[0]) {
    case '?': ajuda(); break;
    case 'r': case 'R': leituraAgora(); break;
    case 't': case 'T': captura("MANUAL", "-"); estado = VIGIA; break;
    case 'd': case 'D': despeja(); break;
    case 'a': case 'A': estado = ESPERA; anelPos = 0; anelCheio = false; seguidasLiga = 0;
                        Serial.println("# rearmado: esperando a partida"); break;
    case 'p': case 'P': mostraConfig(); break;
    case 'k': case 'K': calibra(s + 1 + (s[1] == ' ' ? 1 : 0)); break;
    case 0: break;
    default: Serial.println("# comando desconhecido (? = ajuda)");
  }
}

static void comandos() {
  while (Serial.available()) {
    char ch = (char)Serial.read();
    if (ch == '\r' || ch == '\n') { linha[linhaN] = 0; if (linhaN) trataLinha(linha); linhaN = 0; }
    else if (linhaN < (int)sizeof(linha) - 1) linha[linhaN++] = ch;
  }
}

static void zeraJanela() {
  for (int k = 0; k < nAtivos; k++) { janMin[k] = 1e9f; janMax[k] = 0; }
}

// ----------------------------------------------------------------
void setup() {
  Serial.begin(BAUD_USB);
  delay(400);
  analogReadResolution(12);
  for (int c = 0; c < NCAN_MAX; c++) if (CANAIS[c].ativo) {
    ativos[nAtivos++] = c;
    pinMode(CANAIS[c].pino, INPUT);
    analogSetPinAttenuation(CANAIS[c].pino, ADC_11db);
  }
  carregaGanhos();
  Serial.println();
  Serial.println("# partida4: registrador das saidas da fonte (ESP32). ? = ajuda");
  if (!aloca()) { Serial.println("# ERRO: sem memoria para os buffers. Reduza N_RAPIDO/N_LENTO."); while (true) delay(1000); }

  // mede quanto tempo leva uma rodada e ajusta o periodo rapido
  uint16_t v[NCAN_MAX];
  uint32_t t0 = micros();
  for (int i = 0; i < 500; i++) leRodada(v);
  float rodadaUs = (micros() - t0) / 500.0f;
  uint32_t minimo = (uint32_t)(rodadaUs * 1.15f) + 10;
  if (periodoRapidoUs < minimo) periodoRapidoUs = ((minimo + 9) / 10) * 10;
  Serial.printf("# uma rodada de %d canais leva %.1f us (%.1f us por leitura)\n", nAtivos, rodadaUs, rodadaUs / nAtivos);
  mostraConfig();

  bool ligado = false;
  for (int k = 0; k < nAtivos; k++) {
    float x = trilho(ativos[k], v[k]);
    media[k] = x;
    if (x > LIMIAR_LIGA * CANAIS[ativos[k]].nominal) ligado = true;
  }
  if (ligado) {
    estado = VIGIA;
    Serial.println("# a fonte ja esta ligada. Vigiando quedas. Desligue para capturar a proxima partida (ou 't').");
  } else {
    Serial.println("# esperando a partida...");
  }
  zeraJanela();
  ultimoStatusMs = millis();
  proximaRodada = micros();
}

void loop() {
  // ritmo fixo
  while ((int32_t)(micros() - proximaRodada) < 0) { }
  uint32_t t = micros();
  if ((int32_t)(t - proximaRodada) > (int32_t)periodoRapidoUs) { atrasos++; proximaRodada = t; }
  proximaRodada += periodoRapidoUs;

  uint16_t v[NCAN_MAX];
  leRodada(v);

  // anel de pre-disparo (sempre ativo, serve para PARTIDA e QUEDA)
  anelT[anelPos] = t;
  for (int k = 0; k < nAtivos; k++) anel[k][anelPos] = v[k];
  if (++anelPos >= nPre) { anelPos = 0; anelCheio = true; }

  static uint16_t conta = 0;
  if ((++conta & 63) == 0) comandos();

  uint32_t agoraMs = millis();

  if (estado == ESPERA) {
    int quem = -1;
    for (int k = 0; k < nAtivos; k++)
      if (trilho(ativos[k], v[k]) > LIMIAR_LIGA * CANAIS[ativos[k]].nominal) { quem = k; break; }
    seguidasLiga = (quem >= 0) ? seguidasLiga + 1 : 0;
    if (seguidasLiga >= 2) {
      captura("PARTIDA", CANAIS[ativos[quem]].nome);
      estado = VIGIA; seguidasLiga = 0; seguidasQueda = 0; baixoDesdeMs = 0;
      for (int k = 0; k < nAtivos; k++) media[k] = trilho(ativos[k], buf[k][capN - 1]);
      zeraJanela(); ultimoStatusMs = millis(); ultimaQuedaMs = millis();
    }
    return;
  }

  // ---------------- VIGIA ----------------
  bool todosBaixos = true, queda = false;
  int quemCaiu = 0;
  for (int k = 0; k < nAtivos; k++) {
    int c = ativos[k];
    float x = trilho(c, v[k]);
    if (x > LIMIAR_DESLIGA * CANAIS[c].nominal) todosBaixos = false;
    if (x < janMin[k]) janMin[k] = x;
    if (x > janMax[k]) janMax[k] = x;
    if (media[k] > 0.5f * CANAIS[c].nominal && x < (1.0f - QUEDA_FRAC) * media[k]) { queda = true; quemCaiu = k; }
    media[k] += (x - media[k]) * 0.0005f;   // media lenta (~0,4 s com 200 us)
  }

  if (todosBaixos) {
    if (baixoDesdeMs == 0) baixoDesdeMs = agoraMs ? agoraMs : 1;
    else if (agoraMs - baixoDesdeMs > 500) {
      Serial.println("\n# fonte desligou. Rearmado: esperando a proxima partida...");
      estado = ESPERA; anelPos = 0; anelCheio = false; seguidasLiga = 0;
      return;
    }
  } else baixoDesdeMs = 0;

  seguidasQueda = (queda && !todosBaixos) ? seguidasQueda + 1 : 0;
  if (seguidasQueda >= 2 && agoraMs - ultimaQuedaMs > QUEDA_INTERVALO_MS) {
    ultimaQuedaMs = agoraMs; seguidasQueda = 0;
    captura("QUEDA", CANAIS[ativos[quemCaiu]].nome);
    zeraJanela(); ultimoStatusMs = millis();
    return;
  }

  if (agoraMs - ultimoStatusMs >= 10000) {
    ultimoStatusMs = agoraMs;
    Serial.print("# vigia (min/max 10 s):");
    for (int k = 0; k < nAtivos; k++) Serial.printf(" %s %.0f/%.0f |", CANAIS[ativos[k]].nome, janMin[k], janMax[k]);
    Serial.printf(" atrasos %d\n", atrasos);
    atrasos = 0;
    zeraJanela();
  }
}
