# 09 — PPQ-1003D sozinha na bancada: carga fictícia, lâmpada série e 20 partidas por condição

Escrito em 7→8/dez/2026 para a bancada da CAMP. Fonte: Mean Well PPQ-1003D (3,3 V / 5,3 V / 12 V / 24 V), já recapeada. Sintoma no scanner: partida intermitente; reencaixar o J18 faz partir.

Rótulos: **[fato]** = lido em arquivo do repositório, manual ou página citada. **[medido]** = medido pelo Rafael (registro de testes). **[dedução]** = raciocínio meu, a confirmar na bancada. **[heurístico]** = limite prático, não é norma.

---

## Resumo

1. O objetivo é responder a uma pergunta só: **a PPQ falha sozinha, com carga de resistores, ou só falha ligada às placas do scanner?** No scanner a falha é frequente: no dia 7/dez foram 3, 2, 1 e 4 tentativas até ligar, ou seja, cerca de 6 falhas em 10 [medido]. Se a fonte sozinha fizer 20 partidas limpas em cada condição, ela não reproduz esse defeito e a investigação volta para a interação fonte × placa.
2. Carga fictícia em quatro condições: **sem carga**, **mínima** (2,1 A no 5,3 V e 0,25 A no 12 V, ~14 W), **típica estimada** (~50 W) e **quase máxima** (~100 W, 87 % da potência nominal, só com ventilador). Tudo com resistores de porcelana de 10 W e de alumínio de 50 W, à venda no Brasil.
3. **Primeira energização com lâmpada halógena de 70–100 W em série na rede**, só sem carga e com carga mínima. Para a contagem das 20 partidas, a lâmpada sai (ela muda a partida, e a fonte tem PFC ativo).
4. Medir em cada condição: DC no conector da fonte, rampa com o DSO152 (10–90 %, degrau, pico), ordem 5,3 V × 3,3 V com o ESP32 (o DSO152 tem um canal só), ripple pelo método Mean Well (com as limitações do DSO152), e contar falhas por tipo.
5. Para tentar **reproduzir a falha fora do scanner**: carga de "placa em reset" (5,3 V abaixo de 2 A), carga capacitiva, degrau de carga 1 s depois da partida, tempo desligado curto × longo, fonte fria × quente. A planilha está no fim.

---

## 1. O que já se sabe (base deste roteiro)

| Item | Valor | Rótulo e fonte |
|---|---|---|
| Faixa de corrente | 3,3 V: 0–15 A; 5 V: **2**–15 A; 12 V: **0,2**–3 A; 24 V: 0–1 A | [fato] datasheet PPQ-1003, `research/psu/01` e `07` §1 |
| Nominal | 10 / 10 / 2 / 0,3 A; 114,2 W | [fato] idem |
| Partida | setup 800 ms, subida 50 ms, declarados a plena carga | [fato] idem |
| Sobrecarga | 105–135 %, corrente constante, volta sozinha | [fato] idem |
| Sobretensão (OVP) | 3,3 V: 3,6–4,3 V; 5 V: 5,75–6,75 V; **desliga e só volta religando a rede** | [fato] idem |
| Ripple máx. | 100 mVpp (3,3 e 5 V), 150 mVpp (12 e 24 V), banda 20 MHz, par trançado de 12" com 0,1 µF + 47 µF | [fato] `research/psu/08` §6.1–6.2 |
| Resfriamento | 100 % com ~17 CFM de ar forçado; **70 % em convecção natural** até 40 °C | [fato] `research/psu/01` |
| Entrada | Universal com derating: 90 % de carga em 90 VCA, 100 % a partir de 100 VCA; fusível interno F4A; inrush 40 A a frio | [fato] `research/psu/01` |
| Ajuste Contex (manual FSG/MTM/001 §3.3.2) | 3,3 V ±0,1; **5,3 V +0/−0,1** no conector; 12 V +1/−0; 24 V ±1 | [fato] manual (privado) |
| Controle | FAN4803 (PFC 67 kHz + PWM 134 kHz); 3,3 V por mag-amp tirado do enrolamento do 5 V | [fato] `research/psu/02`, `14` |
| Pré-cargas internas (placa irmã PPQ-1003-R4) | 27 Ω no 3,3 V, 51 Ω no 5 V, 270 Ω no 12 V | [relato] `research/psu/14` §1 (Elforum) |
| Falha dentro do scanner | Fonte **funcionando** (+5 = 4,95 V) e a placa não parte | [medido] registro de testes, sessão 1 |
| ATX | Parte sempre, mesmo chicote e mesmo J18 | [medido/relato] registro de testes, sessão 1 |

[dedução] Duas consequências para a bancada:
- Como a fonte está ligada na falha, é provável que a PPQ **passe** em quase tudo sozinha. O que se procura é uma diferença de **forma**: rampa com degrau, 3,3 V atrasado, sobressinal, tentativa repetida (dente de serra), sensibilidade a carga baixa no 5,3 V. Isso é o que ela entrega à placa no momento em que o circuito de reset decide.
- O 3,3 V vem de um mag-amp que depende do 5 V. Por isso há testes de "cantos" (5,3 V leve com 3,3 V pesado), além das quatro condições pedidas.

### Atenção à numeração dos pinos CN2 e CN3

[fato] O manual Contex e o datasheet Mean Well numeram os conectores **ao contrário**: o manual diz CN3 pinos 1–5 = GND e 6–8 = +3,3 V, CN2 pino 1 = +24 V, 2 = +12 V, 3–5 = +5,3 V; o datasheet diz CN3 1–3 = +3,3 V e 4–8 = COM, CN2 1–3 = +5 V, 4 = +12 V, 5 = +24 V (`research/noite-2026-12-06/12-pinagem-chicote.md` §A).
[fato] O manual também dá os rótulos da serigrafia ao lado dos pinos: **3.3V, G, 5V, V3 (12 V), V4 (24 V)**.
Regra: **identifique cada pino pela serigrafia e pela medição**, nunca só pelo número.

---

## 2. Segurança — leia antes de montar

A PPQ é uma fonte de quadro aberto. O lado primário fica exposto e trabalha com a rede e com cerca de 380–400 V CC no capacitor grande do PFC [fato, `research/psu/07` §8].

1. **Capacitor grande (bulk) do primário guarda carga depois de desligar.** Antes de tocar em qualquer coisa do primário: tomada fora, esperar 5 min, medir com o multímetro em VCC sobre o capacitor grande (pontas isoladas, uma mão só). Só tocar com menos de ~30 V. Se não descarregar, descarregar com um resistor de 4,7–10 kΩ / 5 W preso em pontas isoladas, nunca com chave de fenda.
2. **O dissipador do primário (HS1) está no potencial da rede.** [fato] O datasheet proíbe ligar HS1 a HS2. Não encostar ferramenta, ponta, garra nem fio em HS1, no FAN4803, na ponte, no fusível, no SCR1, no CN1.
3. **Nunca prender a garra de terra do osciloscópio no primário**, mesmo com o DSO152 na bateria, e mesmo que a FNIRSI anuncie "±400 V em 10x" [fato, página do DSO-152]. Sem isolador (ponta diferencial ou transformador de isolamento), o aparelho inteiro vai para o potencial da rede, e com o cabo USB ligado num PC isso vira curto. Este roteiro **só mede o secundário** (até 25 V).
4. **Lâmpada série** (seção 4): sempre em caixa fechada, no fio de **fase**, nunca no fio de terra. O terra vai direto do plugue à carcaça (FG) da fonte. Lâmpada série não isola nada: o primário continua mortal.
5. Fonte montada em base isolante (MDF ou acrílico) com espaçadores de náilon, e uma **tampa** (caixa de acrílico ou de plástico) sobre o primário. Furo de montagem FG ligado ao terra do cabo de força por terminal olhal.
6. Tomada da bancada com disjuntor e, se houver, **DR** (diferencial residual). Não trabalhar sozinho com a fonte ligada. Uma mão no bolso quando medir com a fonte ligada.
7. **Trocar cargas só com a fonte desligada da tomada.** Os terminais JST VH são estanhados; abrir ou fechar corrente neles com tensão faísca e estraga o contato [fato, `research/psu/07` §5–6]. A única exceção é o teste de degrau (§7.3), que usa relé e borne próprios, nunca o VH.
8. **Resistores de carga queimam a pele.** Um de alumínio de 50 W com 28 W passa de 100 °C. Montar em chapa metálica ou em azulejo, longe de fios e da fonte. Nada de plástico encostado.
9. ESP32 alimentado só pelo USB de um **notebook na bateria** (carregador fora). Nunca ligar os pinos 3V3/5V/VIN do ESP32 à fonte [fato, `tools/esp32-monitor`].
10. Religamentos rápidos: a Mean Well desaconselha ligar e desligar em sequência rápida por causa do inrush [fato, `research/psu/01`, FAQ Q6]. Neste roteiro o tempo desligado normal é **≥ 30 s**; só o teste R4 usa 3 s, e só 5 vezes.

**Variac:** não há (confirmar). Sem variac, o teste de rede baixa fica de fora. Variac não isola da rede [dedução, `design/psu-v2/09` §7]. Não usar a lâmpada série como "variac": a queda nela depende da carga e engana.

---

## 3. Montagem da bancada

### 3.1 Esquema

```
 TOMADA (com terra) ── caixa de lâmpada série ── cabo para CN1 da PPQ (1 = fase, 3 = neutro)
   │   fase ──[lâmpada 70–100 W]──┬── fase           terra ── olhal no furo FG da PPQ
   │                              └─[chave bypass]─┘  (a chave fecha = lâmpada fora)
   │   neutro ───────────────────────── neutro
   └── régua com chave liga/desliga antes da caixa (é ela que "dá a partida")

 PPQ CN2/CN3 ── chicote de bancada próprio (VHR-5N, VHR-8N, SVH-21T-P1.1, fio 18 AWG)
      │  3 fios de 3,3 V e 3 de 5,3 V (todos os pinos), 1 de 12 V, 1 de 24 V, 5 de COM
      ├─ borne 3,3 V ─ banco 3,3 V ─┐
      ├─ borne 5,3 V ─ banco 5,3 V ─┤
      ├─ borne 12 V  ─ banco 12 V  ─┼─ borne COM (barramento único)
      ├─ borne 24 V  ─ banco 24 V  ─┘
      └─ fios finos de medição (Kelvin) saindo do próprio plugue VH: multímetro, DSO152, ESP32
```

- **Não corte o chicote do scanner.** Monte um chicote de bancada com carcaças e terminais novos (já estão na lista de compras de 7/dez: `docs/pt-BR/compras-santa-ifigenia.md`).
- [fato] O terminal SVH-21T-P1.1 aceita fio de 22 a 18 AWG. Use 18 AWG e **todos** os três pinos de 3,3 V e de 5,3 V, para que nenhum pino passe de ~3,5 A na carga máxima [dedução].
- Do borne até os resistores: fio de 1,5 mm² (2,5 mm² no 3,3 V e no 5,3 V da carga máxima), o mais curto possível.
- **Ponto de medição = no plugue VH** (fios finos soldados na parte de trás dos terminais), não no resistor. A queda nos fios grossos pode passar de 100 mV a 10 A [dedução].

### 3.2 Por que não testar com a fonte presa no chassi do scanner

Seria mais cômodo (cabo de rede, chave e terra originais), mas a placa LME do scanner também tem parte ligada à rede [fato, manual §3.4]. Com a lâmpada série no cabo do scanner, a LME fica junto no circuito. [dedução] Só vale a pena se o conector de rede da LME (e de qualquer outra carga CA) for desligado também, o que ainda não foi verificado. Por isso este roteiro usa a fonte solta, numa base isolante.

---

## 4. Lâmpada em série na rede (só para a primeira energização)

### 4.1 O que comprar

- **Pronta:** "lâmpada série para bancada" no Mercado Livre; um anúncio vem com lâmpada halógena de 100 W, de 110 ou 220 V [fato, https://www.mercadolivre.com.br/lampada-em-serie-teste-de-curto-para-bancada-eletronica/up/MLBU4055825441]. Preferível a montar.
- **Lâmpada:** tem de ser **incandescente ou halógena**; LED e fluorescente não servem [fato, https://telredes.com.br/lampada-serie-para-a-bancada-de-testes-na-manutencao/]. Hoje, no Brasil, o que se acha é halógena com rosca E27 [dedução: as incandescentes comuns saíram do varejo]. **Tensão da lâmpada = tensão da tomada** (127 V na maior parte de São Paulo; conferir a tomada da bancada).
- Potência: **70 W para o teste sem carga**, **100 W para a carga mínima**.

### 4.2 Como ler

| O que a lâmpada faz | Leitura [dedução, prática de bancada] |
|---|---|
| Pisca forte uma vez ao ligar e fica fraca ou apagada | Normal: carga do capacitor grande, depois só o consumo em vazio |
| Fica acesa forte | **Curto no primário ou PFC disparado. Desligar já.** Não tirar a lâmpada para "ver se vai" |
| Pulsa num ritmo fixo | A fonte está tentando partir e caindo (hiccup). Pode ser defeito, **ou** a própria lâmpada derrubando a entrada do PFC. Repetir sem carga; se continuar pulsando sem carga e o 5,3 V mostrar dente de serra no DSO152, é real |
| Acende mais quando se põe carga | Normal. Com carga típica ou máxima a lâmpada derruba a tensão de entrada: é por isso que ela sai nesses testes |

[fato] O repairfaq avisa que, com rede reduzida, as saídas podem ter sobressinal e alguns projetos nem partem com rampa lenta (`research/psu/06` item 7). [dedução] Com PFC ativo, a fonte puxa mais corrente quando a entrada cai, o que aumenta a queda na lâmpada: **qualquer falha que só aparece com a lâmpada é artefato da lâmpada**, não vale como falha da fonte.

### 4.3 Sequência da primeira energização

1. Fonte fora da tomada, sem nenhuma carga. Multímetro em resistência entre cada saída e COM (pelos fios Kelvin). Esperado: dezenas a centenas de ohms (pré-cargas e divisores). [heurístico] Abaixo de ~5 Ω em qualquer saída: **não ligar**, procurar curto (capacitor de saída montado invertido no recap é o primeiro suspeito).
2. Conferir a polaridade dos capacitores trocados no recap, com foto.
3. Lâmpada de 70 W, chave de bypass **aberta** (lâmpada no circuito). Ligar pela régua. Observar a lâmpada 10 s. Medir as quatro saídas. Desligar.
4. Se tudo normal: banco **mínimo** ligado (fonte fora da tomada), lâmpada de 100 W, repetir.
5. Se tudo normal: fechar o bypass (lâmpada fora) para os demais testes. **A caixa continua no lugar**, para voltar a usar se algo mudar.

---

## 5. Carga fictícia

### 5.1 Bancos de resistores (valores na tensão nominal)

[dedução, lei de Ohm] Os valores reais variam alguns % com a tolerância dos resistores e a resistência dos fios. **Leia a corrente real** pela tensão sobre o banco dividida pela resistência medida (a frio, com o multímetro), e anote.

| Bloco | Montagem | Corrente | Potência | Observação |
|---|---|---|---|---|
| **M5** (módulo de 5,3 V) | 4 × 10 Ω 10 W porcelana em paralelo = 2,5 Ω | 2,12 A em 5,3 V | 11,2 W (2,8 W em cada) | Sem dissipador, resistores afastados 1 cm entre si, sobre azulejo |
| **A1** | 1 × 1 Ω 50 W alumínio, parafusado em chapa | 3,3 A em 3,3 V; 5,3 A em 5,3 V | 10,9 W em 3,3 V; 28 W em 5,3 V | [fato] o de 50 W só vale 50 W em dissipador, ~20 W sem (`research/psu/14` §3.3, tabela TE) |
| **R12a** | 1 × 47 Ω 10 W porcelana | 0,255 A em 12 V | 3,1 W | Garante a mínima de 0,2 A mesmo com o 12 V em 11,76 V |
| **R12b** | 4 × 3,3 Ω 10 W em série = 13,2 Ω (ou 4 × 3 Ω 50 W em série = 12 Ω) | 0,91 A (ou 1,0 A) em 12 V | 10,9 W (2,7 W em cada) | |
| **R24** | 1 × 220 Ω 10 W porcelana | 0,109 A em 24 V | 2,6 W | Opcional na máxima: + 100 Ω 10 W (0,24 A, 5,8 W) |
| **R5x** (sub-mínima) | 1 × 10 Ω 10 W porcelana | 0,53 A em 5,3 V | 2,8 W | Só nos testes de reprodução (§7) |
| **R3p** (pré-carga opcional) | 1 × 10 Ω 10 W porcelana | 0,33 A em 3,3 V | 1,1 W | Só no teste de canto C-a (§7) |

### 5.2 As quatro condições

| Condição | 3,3 V | 5,3 V | 12 V | 24 V | Total | % de 114,2 W |
|---|---|---|---|---|---|---|
| **C0 sem carga** | — | — | — | — | 0 W (só pré-cargas internas) | 0 |
| **C1 mínima** | — (0 A é permitido) | M5 → 2,12 A | R12a → 0,26 A | — | ~14 W | 13 % |
| **C2 típica (estimada)** | A1 → 3,3 A | 2 × M5 → 4,24 A | R12a ∥ R12b → 1,2 A | R24 → 0,11 A | ~50 W | 44 % |
| **C3 quase máxima** | 3 × A1 em paralelo → 9,9 A | 2 × M5 ∥ A1 → 9,5 A | R12a ∥ R12b → 1,2 A | R24 → 0,11 A | ~100 W | 87 % |

Notas:
- **C2 é um palpite** [dedução]. Ninguém mediu ainda a corrente real do scanner por trilho (pendência OD-1, `research/psu/README.md`). Quando ela for medida (§7.1), troque C2 pelos valores reais.
- **C3 exige ventilador** soprando na fonte (120 mm, 12 V, a ~10 cm). [fato] Sem ar forçado a fonte só garante 70 %. Alimente o ventilador por um adaptador 12 V separado, para ele não mudar a carga do 12 V. Mesmo com ventilador, deixe C3 ligada no máximo 2–3 min de cada vez.
- C3 deixa 12 V e 24 V na típica de propósito: o que interessa é o par 5,3 V / 3,3 V (malha principal + mag-amp) perto do nominal, sem estourar a potência total. 100 % em todos os trilhos dá ~117 W com o 5 V em 5,3 V, acima dos 114,2 W nominais, e entra na faixa de sobrecarga.

### 5.3 Lâmpadas automotivas como carga (opcional)

Servem, mas **não** para a contagem principal.

| Lâmpada | Trilho | Corrente quente | Uso |
|---|---|---|---|
| 12 V 5 W (pingo, W5W) | 12 V | ~0,42 A | Mínima do 12 V com indicação visual |
| 12 V 10 W (R10W, BA15s) | 12 V | ~0,83 A | Parte da típica |
| 12 V 21 W (P21W, 1156) | 12 V | ~1,75 A | Perto do nominal de 2 A |
| 24 V 5 W / 24 V 10 W (linha caminhão) | 24 V | ~0,21 / 0,42 A | Típica / acima do nominal de 0,3 A (dentro da faixa de 1 A) |

[dedução] O filamento frio tem resistência de cerca de 1/10 da quente, então na partida a lâmpada puxa várias vezes a corrente nominal por algumas dezenas de ms. [fato] A Mean Well avisa que lâmpadas, motores e cargas muito capacitivas podem fazer a partida falhar (`research/psu/07` §3, FAQ Q9). Isso torna a lâmpada uma carga **mais dura** que o resistor: use num teste extra ("partida pesada"), nunca no lugar dos resistores. Não ponha lâmpada de 12 V no trilho de 5,3 V nem no de 3,3 V (a corrente fica imprevisível) e **nunca** farol H4/H7 (55–60 W, ~5 A) no 12 V, que é de 3 A no máximo.

### 5.4 Onde comprar (Brasil)

| Item | Qtd | Onde | Preço visto |
|---|---|---|---|
| Resistor porcelana 10 Ω 10 W | 10 (8 para dois M5, 1 R5x, 1 R3p) | Eletrodex: 10 Ω 10 W a R$ 4,66 a unidade [fato, busca em 7/dez: https://www.eletrodex.net/passivos/resistores/resistor-5-de-tolerancia-porcelana-10w]; também Proesi, MakerHero, lojas da Santa Ifigênia | ~R$ 47 |
| Resistor porcelana 47 Ω 10 W, 220 Ω 10 W, 100 Ω 10 W, 4 × 3,3 Ω 10 W | 1 + 1 + 1 + 4 | mesmas lojas; Mercado Livre tem kits de 10 peças | não conferido |
| Resistor alumínio 1 Ω 50 W | 4 (3 para o 3,3 V + 1 para o 5,3 V) | Amazon BR, 5 peças a R$ 64,10; Soldafria, R$ 39,99 a unidade [fato, `design/psu-v2/09` §1.2, visto em 5/dez] | R$ 64–160 |
| Chapa de alumínio ≥ 3 mm (~20 × 30 cm) ou dissipador velho + pasta térmica | 1 | serralheria, sucata de fonte/amplificador | — |
| Ventilador 120 mm 12 V + adaptador 12 V 1 A | 1 | loja de informática | — |
| Lâmpada série pronta (halógena 100 W) + halógena 70 W | 1 + 1 | Mercado Livre (link na §4.1); halógena E27 em loja de material elétrico | não conferido |
| Bornes de parafuso 15–30 A (barra de bornes) | 1 barra | Santa Ifigênia | — |
| Fio 18 AWG (chicote), 1,5 e 2,5 mm² (cargas) | alguns metros | Santa Ifigênia | — |
| Carcaças JST VHR-5N, VHR-8N, VHR-3N (CN1) + terminais SVH-21T-P1.1 | 1 de cada + 20 | já na lista de 7/dez | — |
| Capacitores para ripple: 0,1 µF 50 V cerâmico + 47 µF (25 V para 3,3/5,3/12 V; 50 V para 24 V) | 4 + 4 | qualquer loja | — |
| Para R2 (carga capacitiva): 2 × 4700 µF 16 V, 1 × 1000 µF 25 V | 3 | qualquer loja | — |
| Para R3 (degrau, opcional): módulo de relé 1 canal 10 A (bobina 5 V) | 1 | Eletrogate, Santa Ifigênia | — |
| Lâmpadas automotivas (opcional) | conforme §5.3 | autopeças | — |

---

## 6. Sequência de testes

### 6.1 Regras comuns

- **Partida** = ligar a chave da régua. Nada de encostar plugue na tomada (repique, arco). Desligar = chave da régua.
- **Tempo desligado** padrão entre partidas: **30 s** (anotar). Partida "fria": fonte desligada ≥ 30 min.
- **Lâmpada série fora** (bypass fechado) em toda contagem de 20 partidas.
- Uma condição por vez, na ordem C0 → C1 → C2 → C3. Se uma condição reprovar, **pare** e analise antes de subir a carga.
- Ninguém mexe no trimpot SVR1 durante os testes. Se for preciso ajustar o 5,3 V, faça depois, anote antes e depois, e recomece a condição.

### 6.2 O que conta como falha (fonte sozinha)

| Código | Falha | Como se vê |
|---|---|---|
| **F-NS** | Não subiu | Algum trilho abaixo de 90 % do nominal 2 s depois de ligar |
| **F-OVP** | Trava de sobretensão | Trilhos sobem e caem juntos a 0 V, e ficam em 0 V até desligar a rede |
| **F-SOL** | Soluço (hiccup) | Dente de serra: sobe parte do caminho, cai, tenta de novo (lâmpada pulsando, se estiver no circuito) |
| **F-DEG** | Rampa não monotônica | Degrau ou recuo > 100 mV entre 10 % e 90 % da subida [heurístico, `research/noite-2026-12-06/20` §2] |
| **F-PICO** | Sobressinal | 5,3 V acima de 5,6 V ou 3,3 V acima de 3,5 V na partida (margem abaixo da OVP mínima de 5,75 V / 3,6 V) [dedução] |
| **F-JAN** | Fora da janela | DC fora da janela da §8 depois de 2 s (não vale para C0) |
| **(L) lenta** | Subida lenta | 10–90 % acima de 50 ms. **Anotar, não contar como falha**: os 50 ms do datasheet são a plena carga, e o que importa é se a lenta coincide com algo |

### 6.3 C0 — sem carga (20 partidas)

O datasheet **não garante** nada sem carga (5 V abaixo de 2 A, 12 V abaixo de 0,2 A). Aqui só reprova **F-OVP** e **F-SOL** (e F-NS). Tensões fora da janela são anotadas, não reprovam.

1. Primeira energização com lâmpada (§4.3). Depois, bypass fechado.
2. Medir DC das quatro saídas (multímetro, fios Kelvin), 10 s depois de ligar.
3. 20 partidas, 30 s desligada entre elas. Em cada uma: DSO152 no 5,3 V (partidas 1–10) e no 3,3 V (11–20); ESP32 nos dois o tempo todo; multímetro no 12 V.
4. **Caça a pico**: 10 das 20 partidas com o DSO152 em **Normal**, disparo em 5,6 V no 5,3 V; nas outras 10, disparo em 3,5 V no 3,3 V (ajustes na §6.7). Sem carga é o caso mais provável de sobressinal no mag-amp [fato, `research/psu/14` §2.3].

### 6.4 C1 — carga mínima (20 partidas)

1. Primeira vez com a lâmpada de 100 W (§4.3), depois bypass fechado.
2. DC das quatro saídas a 10 s e a 2 min.
3. 20 partidas como em C0.
4. Ripple (§6.8) só no 5,3 V e no 12 V (o 3,3 V está sem carga).
5. Comparar com C0: o 3,3 V e o 12 V mudaram quando o 5,3 V passou a ter 2 A? [dedução] Uma variação grande do 3,3 V entre C0 e C1 mostra o quanto o mag-amp depende da carga do 5,3 V.

### 6.5 C2 — carga típica (20 partidas)

1. Sem lâmpada. Ventilador recomendado (não obrigatório: ~50 W fica abaixo de 70 %).
2. DC a 10 s, 2 min e 15 min (aquecimento). Anotar temperatura ambiente.
3. 20 partidas. Como agora a fonte está aquecida, faça as partidas 1–10 com 30 s desligada e, depois de 30 min desligada, as partidas 11–20 começando **fria** (só a 11 é fria de fato; anote).
4. Ripple completo nos quatro trilhos (§6.8), comutação e 120 Hz.
5. Rampa: 10–90 % e degrau em 5 partidas de cada trilho (5,3 V e 3,3 V no DSO152; 12 V e 24 V em 3 partidas cada, mudando o divisor do ESP32 ou com o DSO152).

### 6.6 C3 — carga quase máxima (20 partidas)

1. Ventilador **obrigatório**. Resistores de 50 W na chapa. Termômetro, se houver; senão, o dedo **não**: um pingo de água na chapa (se ferver, está acima de 100 °C e é hora de parar).
2. DC a 10 s e a 2 min. Não deixar mais de 3 min ligada; esperar 2 min desligada a cada 5 partidas.
3. 20 partidas.
4. Ripple no 3,3 V e no 5,3 V (o datasheet especifica ripple a plena carga).
5. [fato] Se a fonte entrar em limitação de corrente (tensão caindo com a carga), está acima de 105 % da potência: confira se não ligou um bloco a mais.

### 6.7 Ajustes do DSO152 para a partida

[fato, página FNIRSI DSO-152] 1 canal, 200 kHz, 2,5 MS/s, 10 mV/div a 20 V/div, 10 µs/div a 50 s/div, ±40 V em 1x, Auto/Normal/Single, acoplamento AC/DC.
[medido 7/dez] Na captura com a ATX, a janela em Single ficou em 10 ms/div (100 ms de tela) e houve um pulso estreito no instante de ligar a régua. Confirmar se o Single aceita bases mais lentas; se não aceitar, as janelas longas ficam com o ESP32.

| Captura | Ponta | Acopl. | V/div | Base | Disparo | Para quê |
|---|---|---|---|---|---|---|
| Rampa 5,3 V | 1x ou 10x | DC | 1 V | 10 ms | Single, subida, **0,6 V** (≈10 %) | 10–90 %, degrau, forma |
| Rampa 3,3 V | idem | DC | 0,5 V | 10 ms | Single, subida, 0,4 V | idem; procurar patamar perto de 2,9 V |
| Rampa 12 V / 24 V | idem | DC | 2 V / 5 V | 10 ms | Single, subida, 1,2 V / 2,4 V | idem |
| Pico 5,3 V | idem | DC | 1 V | 1 ms | **Normal**, subida, 5,6 V | Se nunca disparar em 10 partidas, não houve pico acima de 5,6 V que o aparelho visse |
| Pico 3,3 V | idem | DC | 0,5 V | 1 ms | Normal, subida, 3,5 V | idem |
| Soluço | idem | DC | 1 V | 200 ms–1 s (rolagem/Auto) | — | Dente de serra, tentativas, período |
| **Linha de base** | ponta e mola juntas no COM | DC | 0,5 V | 10 ms | Single, subida, 0,3 V | Se o "pulso de ligação" aparecer com a ponta em curto, é **captação** da manobra da rede, não tensão no trilho |

Montagem da ponta: tirar gancho e garra comprida, usar a **mola de terra** (ou 3 voltas de fio nu no anel com ~1 cm de rabicho) no COM do próprio plugue VH [fato, `research/firewire-2026-12-08/06` §8.2].
Medidas com cursor em cada tela: tempo 10–90 %, maior recuo durante a subida, valor de pico, valor final.

### 6.8 Ripple com o DSO152 (método Mean Well adaptado)

1. Par trançado de **30 cm** saindo do plugue VH (trilho + COM), terminado em **0,1 µF cerâmico + 47 µF eletrolítico em paralelo**. Ponta em **1x** (em 10x o mínimo vira 100 mV/div e não serve), mola de terra no COM desse capacitor [fato, `research/psu/08` §6.2 e §7.2].
2. Linha de base primeiro: ponta e mola no mesmo ponto de COM, fonte ligada. Precisa ficar abaixo de ~5 mVpp [heurístico].
3. **Comutação:** AC, 20 mV/div, 10 µs/div, Auto → Normal. Medir Vpp e período (esperado ~7,5 µs = 134 kHz; ~15 µs = 67 kHz do PFC).
4. **120 Hz:** AC, 20 mV/div, 2 ms/div. Medir Vpp.
5. Teste de aliasing: mudar de 10 para 20 e 50 µs/div. Se a frequência aparente não acompanhar, há componente acima de 1,25 MHz: anotar "presente, amplitude desconhecida".

[fato] O DSO152 tem 200 kHz de banda: o fundamental de 134 kHz aparece ~17 % menor e os picos de comutação somem (`research/firewire-2026-12-08/06` §8.1). Então:
- Leitura **acima** do limite do datasheet = reprova (o valor real é ainda maior).
- Leitura **abaixo** = "passa no que o DSO152 vê; inconclusivo para picos rápidos". Nunca "trilho limpo".

### 6.9 Ordem de subida das saídas (ESP32)

O DSO152 tem um canal: telas de partidas diferentes **não** dão a ordem entre trilhos [fato, `docs/pt-BR/hp815mfp-firewire-alimentacao-2026-12-07.md`]. Use o `tools/esp32-monitor/scanner_monitor.ino`, que lê dois trilhos ao mesmo tempo e imprime 10–90 %, pico, maior recuo, quedas e "**ordem: 5V chegou a 90 % X ms antes/depois do 3V3**" [fato, código].

- Divisores do próprio programa: 3,3 V com 10k/10k (GPIO34), 5,3 V com 22k/10k (GPIO35). GND do ESP32 no COM do plugue VH.
- Para ver 12 V × 5,3 V, trocar o divisor do canal A por **47k/10k** (fator 5,7; 12,84 V viram 2,25 V) e mudar `FATOR_A` e `NOME_A` no código. Para 24 V: **100k/10k** (fator 11; 25,4 V viram 2,31 V). A tensão no pino tem de ficar abaixo de 2,4 V [fato, comentário do código].
- [fato, código] O ESP32 erra alguns % no valor absoluto e só enxerga eventos de fração de ms para cima. Use para forma e ordem; o valor DC vem do multímetro.
- Referência ATX para comparar [fato, `research/psu/08` §6.3]: 3,3 V nunca acima do 5 V; 3,3 V em regulação até 20 ms depois do 5 V. A PPQ não promete ordem nenhuma: o que importa é se a ordem **muda** entre partidas.

---

## 7. Como tentar reproduzir a falha fora do scanner

[dedução] Na falha real a fonte está ligada e a placa não parte. Então a falha "da fonte" que se procura aqui é um **comportamento diferente em algumas partidas**: rampa com degrau, 3,3 V atrasado ou baixo, sobressinal, soluço, sensível a carga ou a tempo desligado. Os testes abaixo imitam o que o scanner faz com a fonte e que os resistores fixos não fazem. Cada um tem 10 partidas (5 no R4).

### 7.1 Primeiro, medir o que o scanner puxa (recomendado)

Sem isso, C2 e R1 são palpites. [fato] `research/psu/14` §8 já pede: corrente de 5 V e de 3,3 V no primeiro segundo e em funcionamento.
- Com alicate amperímetro CC nos fios de 5,3 V do chicote (todos juntos dentro da garra), ou
- Com um shunt de **0,01 Ω 3 W** num adaptador intermediário (VH macho/fêmea) no **COM** da fonte: o DSO152 em 1x, 10 mV/div, garra no lado da fonte, ponta no lado do chicote, mostra a corrente na partida (10 mV = 1 A) [dedução]. Os 5 COMs precisam passar todos pelo shunt; se o chassi também fizer caminho de retorno, a leitura sai parcial (não verificado).

O número decisivo é a **corrente de 5,3 V nos primeiros 100–500 ms**, com a placa ainda em reset. [fato, `research/psu/14` §8] Se ela já passa de 2 A, a hipótese de carga mínima cai e R1 perde sentido.

### 7.2 Testes de reprodução

| Teste | Carga | O que imita | O que procurar | Leitura |
|---|---|---|---|---|
| **R1 "placa em reset"** | 5,3 V: R5x (0,53 A, **abaixo** da mínima); 3,3 V: A1 (3,3 A); 12 V: R12a; 24 V: — | Placa principal em reset puxando pouco do 5 V [hipótese H3, `research/psu/07` §7 item 1] | 3,3 V e 12 V fora da janela, rampa do 3,3 V com degrau ou atrasada em relação ao 5,3 V, soluço | Fora do datasheet (5 V < 2 A): não reprova a fonte, mas se falhar aqui e não em C2, a pré-carga de ~2 A no 5,3 V (H3) vira remédio provável |
| **C-a canto mag-amp** | 5,3 V: R5x; 3,3 V: 3 × A1 (9,9 A); 12 V: R12a. **Máx. 1 min** | Mag-amp sem folga quando o 5 V está leve [fato, `research/psu/14` §2, Corsair CX600] | 3,3 V caindo abaixo de 3,20 V ou oscilando; recupera ao trocar R5x por M5? | Confirma (ou não) a dependência 3,3 V ← carga do 5,3 V |
| **C-b canto oposto** | 5,3 V: 2 × M5 ∥ A1 (9,5 A); 3,3 V: —; 12 V: R12a; 24 V: — | Malha principal pesada, auxiliares leves | 12 V e 24 V subindo além de 13 V / 25 V | Regulação cruzada; anotar |
| **R2 carga capacitiva** | C2 + 4700 µF 16 V no 5,3 V, 4700 µF 16 V no 3,3 V, 1000 µF 25 V no 12 V (**polaridade!**, ligar só com a fonte fora da tomada) | Capacitores de entrada das placas do scanner | Rampa mais lenta, degrau, soluço, F-NS | [fato, `research/psu/07` §3] cargas capacitivas dificultam a partida; uma fonte sã deve partir igual |
| **R3 degrau de saída do reset** | Parte em R1; **1 s** depois de o 5,3 V subir, um relé liga M5 + M5 (5,3 V vai a ~4,8 A) e R12b | A placa saindo do reset e puxando corrente de uma vez | Afundamento do 5,3 V e do 3,3 V no degrau (DSO152 disparando em **descida**, 5,0 V / 3,15 V) | [fato, `research/psu/08` §4] supervisores classe L disparam entre 4,50 e 4,75 V. Um afundamento até lá derrubaria a placa |
| **R4 tempo desligado** | C2 | Rafael religando depressa depois de uma falha | Compare 5 partidas com **3 s** desligada, 10 com 30 s, 5 com **≥ 10 min** | [fato, `research/psu/07` §4] carga residual que deixa o trilho acima do limiar impede reset correto na tentativa seguinte. Se só falha com 3 s, a lição é "esperar antes de religar" |
| **R5 quente × fria** | C2 | Falha na primeira energização do dia | 5 partidas frias (≥ 30 min desligada) × 5 depois de 20 min ligada em C2 | [fato, `research/psu/07` §4] capacitor velho tem ESR maior a frio. Recapeada, não deveria haver diferença |
| **R6 partida pesada (opcional)** | C2 com lâmpada 12 V 10 W no lugar de R12b | Motor/ventilador do scanner partindo junto | Soluço, F-NS | Lâmpada fria é carga dura; anotar, não reprovar |

**Montagem do R3** [dedução]: o ESP32 já detecta a subida do 5,3 V (limiar de 300 mV no programa). Um GPIO livre, por um módulo de relé com bobina de 5 V, fecha o contato 1 s depois. O contato do relé (≥ 10 A) liga os blocos extras num **borne próprio**, nunca no VH. Isso exige um pequeno acréscimo ao código (um `digitalWrite` com atraso); não faz parte do programa atual. Sem ESP32: fazer o degrau com uma chave de alavanca de 10 A em CC, com cuidado (faísca pequena em 5 V), e disparar o DSO152 em descida.

**Por que não imitar o "reencaixe do J18"**: o equivalente fora do scanner seria encaixar a carga com a fonte já ligada. Isso estraga o VH e não ensina nada novo: a borda rápida já é conhecida. Fica de fora.

---

## 8. Critérios de aprovação

Janelas medidas **no plugue VH** (fios Kelvin), depois de 2 s.

| # | Medida | Aprova | Reprova | Base |
|---|---|---|---|---|
| 1 | 3,3 V DC em C1, C2, C3 | 3,20–3,40 V | Fora disso | [fato] manual Contex ±0,1 V |
| 2 | 5,3 V DC em C1, C2, C3 | 5,20–5,30 V (**na fonte**) | Acima de 5,30 V (o manual manda não passar disso no conector) ou abaixo de 5,20 V | [fato] manual Contex +0/−0,1 V |
| 3 | 12 V DC em C1, C2, C3 | 12,0–13,0 V | Fora disso | [fato] manual +1/−0 V |
| 4 | 24 V DC em C2, C3 | 23,0–25,0 V | Fora disso | [fato] manual ±1 V. Em C1 (0 A no 24 V) só anotar |
| 5 | Variação do 5,3 V entre C1 e C3 | ≤ ~60 mV | Maior | [heurístico] regulação de carga ±2 % do datasheet = ±106 mV; a janela Contex só tem 100 mV |
| 6 | Partidas em C0 | 20/20 sem F-NS, F-OVP, F-SOL | 1 ou mais | §6.2 |
| 7 | Partidas em C1, C2, C3 | **20/20** sem nenhuma falha da §6.2 | 1 ou mais | §6.2 |
| 8 | Rampa 10–90 % | ≤ 50 ms em C3 | > 50 ms em C3 (fora do datasheet). Nas outras: anotar | [fato] datasheet 50 ms a plena carga |
| 9 | Monotonicidade | Nenhum recuo > 100 mV na subida | Recuo > 100 mV | [heurístico]; [fato] FPGAs Altera exigem subida monotônica em ≤ 100 ms (`research/psu/08` §1) |
| 10 | Pico na partida | 5,3 V ≤ 5,6 V; 3,3 V ≤ 3,5 V (disparo nunca acontece) | Acima | [dedução] margem abaixo da OVP mínima |
| 11 | Ripple de comutação (DSO152) | ≤ 100 mVpp em 3,3/5,3 V; ≤ 150 mVpp em 12/24 V | Acima (reprova certa) | [fato] datasheet; DSO152 subestima |
| 12 | Ripple de 120 Hz (DSO152) | ≤ ~30 mVpp | Maior, crescendo com a carga | [heurístico, `research/firewire-2026-12-08/06` §8.3]; aponta capacitor do primário/PFC |
| 13 | Ordem 5,3 V × 3,3 V (ESP32) | A mesma nas 20 partidas, atraso estável (variação ≤ ~5 ms) | Ordem que troca ou atraso que varia muito | [heurístico]; a PPQ não especifica ordem |
| 14 | Temperatura em C3 (3 min, com ventilador) | Nada cheirando, nenhum componente escurecendo | Cheiro, estalo, escurecimento: desligar | — |

**O que 20/20 quer dizer** [dedução, estatística simples]:
- No scanner a falha foi de ~6 em 10. Se a fonte sozinha tivesse esse mesmo defeito, a chance de 20 partidas limpas seria 0,4²⁰, cerca de uma em cem milhões. **20/20 descarta com folga um defeito frequente da fonte.**
- 20/20 **não** descarta um defeito raro: com zero falhas em 20, o limite de 95 % de confiança para a taxa de falha é de ~14 % (pela "regra de três", 3/20 ≈ 15 %). Para falhas raras, use as 100 partidas automáticas do `design/psu-v2/09` §4.6 com o ESP32.

---

## 9. O que fazer com o resultado

| Resultado | Leitura [dedução] | Próximo passo |
|---|---|---|
| Aprova C0–C3, R1–R5 limpos | A PPQ sozinha está sã. A falha vem da **interação** com o scanner (rampa de 50 ms × circuito de reset, ou carga do scanner na partida) | Voltar ao scanner: corrente na partida (§7.1) e RESET da CPU com o DSO152 (`research/noite-2026-12-06/20`); supervisor ou atraso de reset; ou fonte com rampa rápida (`docs/pt-BR/solucao-barata-fonte.md`) |
| Falha só em R1 (5,3 V < 2 A) e/ou C-a, e some com M5 | Carga mínima / mag-amp sem folga | Pré-carga permanente de ~2 A no 5,3 V dentro do scanner, testada no scanner (H3, `research/noite-2026-12-06/24` tabela), depois de medir a corrente real |
| Falha só em R3 (afundamento no degrau) | Resposta lenta da malha ou capacitor de saída fraco | Conferir os eletrolíticos de saída do recap (valor, ESR, tipo low-ESR); repetir R3 |
| Falha só em R4 com 3 s | Carga residual / partida a quente apertada | Regra de uso: desligar, esperar ≥ 30 s antes de religar. Não é conserto, mas evita a falha |
| Dente de serra (F-SOL) em qualquer condição | Alimentação do FAN4803 (VCC) ou partida do primário | Primário: só com transformador de isolamento ou fonte fora da tomada com 15 V externos no VCC (`research/psu/13`; `research/noite-2026-12-06/07` etapa 2). Técnico, se não houver isolador |
| F-OVP | Sobressinal disparando a trava | Ver `research/psu/14` (mag-amp, zeners 3,6/5,4 V, BT169D); conferir se o 5,3 V não está ajustado alto |
| 3,3 V baixo ou oscilando com carga | Mag-amp (TL431, PNP, diodo) ou falta de folga | `research/psu/14` §2.4 e §8 |
| Falha só com a lâmpada série | Artefato da lâmpada | Ignorar; repetir sem lâmpada |

---

## 10. Planilha para preencher

Copie as tabelas para o registro de testes (`docs/pt-BR/hp815mfp-registro-de-testes.md`) ou para uma planilha. Uma tabela 10.3 por condição.

### 10.1 Cabeçalho do dia

| Campo | Valor |
|---|---|
| Data / hora de início | |
| Tensão da tomada (multímetro, VCA) | |
| Temperatura ambiente | |
| Lâmpada série (W, V) | |
| Ventilador (sim/não, distância) | |
| Resistência medida a frio de cada bloco: M5 #1, M5 #2, A1 #1/#2/#3, R12a, R12b, R24, R5x | |
| Trimpot SVR1 mexido? (não deve) | |
| Divisores do ESP32 (canal A / canal B) | |

### 10.2 DC por condição (multímetro no plugue VH)

| Condição | Momento | 3,3 V | 5,3 V | 12 V | 24 V | I 3,3 V (calc.) | I 5,3 V (calc.) | I 12 V (calc.) | I 24 V (calc.) | Aprova? |
|---|---|---|---|---|---|---|---|---|---|---|
| C0 | 10 s | | | | | — | — | — | — | só anotar |
| C1 | 10 s | | | | | — | | | — | |
| C1 | 2 min | | | | | — | | | — | |
| C2 | 10 s | | | | | | | | | |
| C2 | 2 min | | | | | | | | | |
| C2 | 15 min | | | | | | | | | |
| C3 | 10 s | | | | | | | | | |
| C3 | 2 min | | | | | | | | | |

Corrente calculada = tensão no banco ÷ resistência medida a frio.

### 10.3 Contagem de partidas (uma tabela por condição: C0, C1, C2, C3, R1…R6)

Condição: ______ Lâmpada: fora Tempo desligado padrão: 30 s

| Nº | Tempo deslig. | Fria/quente | DSO152 em (trilho / modo) | Resultado (OK ou código F-) | 10–90 % (ms) | Maior recuo (mV) | Pico (V) | ESP32: ordem e atraso (ms) | 12 V a 2 s | Foto/arquivo | Obs. |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | | | 5,3 V / Single | | | | | | | | |
| 2 | | | 5,3 V / Single | | | | | | | | |
| 3 | | | 5,3 V / Single | | | | | | | | |
| 4 | | | 5,3 V / Single | | | | | | | | |
| 5 | | | 5,3 V / Single | | | | | | | | |
| 6 | | | 5,3 V / Normal 5,6 V | | — | — | disparou? | | | | |
| 7 | | | 5,3 V / Normal 5,6 V | | — | — | | | | | |
| 8 | | | 5,3 V / Normal 5,6 V | | — | — | | | | | |
| 9 | | | 5,3 V / Normal 5,6 V | | — | — | | | | | |
| 10 | | | 5,3 V / Normal 5,6 V | | — | — | | | | | |
| 11 | | | 3,3 V / Single | | | | | | | | |
| 12 | | | 3,3 V / Single | | | | | | | | |
| 13 | | | 3,3 V / Single | | | | | | | | |
| 14 | | | 3,3 V / Single | | | | | | | | |
| 15 | | | 3,3 V / Single | | | | | | | | |
| 16 | | | 3,3 V / Normal 3,5 V | | — | — | disparou? | | | | |
| 17 | | | 3,3 V / Normal 3,5 V | | — | — | | | | | |
| 18 | | | 3,3 V / Normal 3,5 V | | — | — | | | | | |
| 19 | | | 3,3 V / Normal 3,5 V | | — | — | | | | | |
| 20 | | | 3,3 V / Normal 3,5 V | | — | — | | | | | |
| **Total** | | | | **OK: __ /20 · F-NS __ · F-OVP __ · F-SOL __ · F-DEG __ · F-PICO __ · F-JAN __ · (L) __** | | | | | | | |

### 10.4 Ripple (DSO152, 1x, mola, 0,1 µF + 47 µF, par de 30 cm)

| Condição | Trilho | Linha de base (mVpp) | Comutação Vpp (mV) | Período (µs) | 120 Hz Vpp (mV) | Alias? | Aprova? | Foto |
|---|---|---|---|---|---|---|---|---|
| C1 | 5,3 V | | | | | | | |
| C1 | 12 V | | | | | | | |
| C2 | 3,3 V | | | | | | | |
| C2 | 5,3 V | | | | | | | |
| C2 | 12 V | | | | | | | |
| C2 | 24 V | | | | | | | |
| C3 | 3,3 V | | | | | | | |
| C3 | 5,3 V | | | | | | | |

### 10.5 Resumo final

| Condição | Partidas OK / total | Falhas por tipo | DC aprova? | Ripple aprova? | Rampa/ordem ok? | Conclusão |
|---|---|---|---|---|---|---|
| C0 sem carga | /20 | | só anotar | — | | |
| C1 mínima | /20 | | | | | |
| C2 típica | /20 | | | | | |
| C3 quase máx. | /20 | | | | | |
| R1 placa em reset | /10 | | — | — | | |
| C-a / C-b cantos | — | | | — | — | |
| R2 capacitiva | /10 | | | — | | |
| R3 degrau | /10 | afundamento: ___ mV | — | — | | |
| R4 3 s / 30 s / 10 min | /5 · /10 · /5 | | — | — | | |
| R5 fria / quente | /5 · /5 | | — | — | | |

---

## Fontes

Arquivos do repositório:
- `research/psu/01-ppq-1003d-datasheet-family.md` (faixas, derating, entrada, inrush)
- `research/psu/07-startup-minload-protections.md` (carga mínima, OVP com trava, plano A–I, riscos do reencaixe a quente)
- `research/psu/08-load-requirements-and-ripple-measurement.md` (método de ripple Mean Well, ATX, supervisores, FPGAs)
- `research/psu/13-controller-startup-deep-dive.md`, `research/psu/14-magamp-minload-ovp-deep-dive.md` (mag-amp, pré-cargas, contas dos resistores)
- `research/psu/06-optocoupler-tl431-feedback.md` (lâmpada série e repairfaq)
- `research/noite-2026-12-06/07-ppq-conserto.md`, `12-pinagem-chicote.md`, `20-osciloscopio-partida.md`, `24-teoria-partida.md`
- `research/firewire-2026-12-08/06-camada-fisica-alimentacao.md` §8 (limites do DSO152)
- `design/psu-v2/09-test-and-bring-up-plan.md` (bancos de resistores, preços de 5/dez, carga capacitiva, 100 ciclos)
- `docs/pt-BR/hp815mfp-registro-de-testes.md` (medições de 4 e 7/dez, taxa de falha no scanner)
- `tools/esp32-monitor/scanner_monitor.ino`
- Manual de serviço Contex FSG/MTM/001 §3.3 e §3.4 (privado, não reproduzido)

Web (consultadas em 7/dez/2026):
- FNIRSI DSO-152, especificações: https://www.fnirsi.com/products/dso-152
- Lâmpada série pronta (halógena 100 W): https://www.mercadolivre.com.br/lampada-em-serie-teste-de-curto-para-bancada-eletronica/up/MLBU4055825441
- Lâmpada série, tipo de lâmpada: https://telredes.com.br/lampada-serie-para-a-bancada-de-testes-na-manutencao/
- Resistor de porcelana 10 W (preço por valor): https://www.eletrodex.net/passivos/resistores/resistor-5-de-tolerancia-porcelana-10w
