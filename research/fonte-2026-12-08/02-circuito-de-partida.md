# 02 — Circuito de partida da PPQ-1003D: 2SC4242, 15 kΩ, zener, VCC do FAN4803, UVLO e passagem para o enrolamento auxiliar

Data: 8/dez/2026 (escrito na noite de 7→8). Só leitura, contas e pesquisa na web. **Nada foi medido nem tocado na fonte nesta tarefa.**

Rótulos:
- **[fato, fonte/foto]**: lido num datasheet, numa foto ou num registro do projeto (fonte indicada).
- **[relato, fonte]**: contado num fórum ou pelo Rafael. Não confirmado na nossa placa.
- **[dedução]**: conta ou raciocínio meu. Precisa ser conferido na bancada.
- **[não verificado]**: visto só em trecho de busca, ou valor que não consegui confirmar.

Base lida (não repito o que já está lá, só cito): `research/psu/` (todos; em especial 02, 07, 11, 12, 13, 14 e 15), `research/equivalentes-erros/` (todos; em especial 07 e 08), `design/psu-v2/13-licoes-hackaday-e-conectores.md`, `docs/pt-BR/hp815mfp-registro-de-testes.md`, `research/noite-2026-12-06/` (07, 20, 23, 24, 43, 47), `hardware/photos/psu-crops/` (todas abertas), e os irmãos desta pasta `01-inventario-e-historico.md` e `15-primario-seguranca-potencia.md`.

---

## AVISO DE SEGURANÇA (vale para TODA instrução de bancada deste arquivo)

- **O primário da PPQ-1003D está ligado à rede.** Com o PFC funcionando, o capacitor principal (Rubycon 100 µF, foto `primary-controller-area_...jpg`) fica em ~380–400 V CC; mesmo sem PFC ele carrega no pico da rede (~180 V em 127 V; ~311 V em 220 V). São cerca de **8 J**: o bastante para matar numa descarga mão a mão.
- **O capacitor principal não se descarrega sozinho.** [dedução] Pelo circuito de aplicação do FAN4803, o único caminho de descarga fica nos resistores de programação do VEAO (~11,6 MΩ na Fig. 12 do datasheet): constante de tempo de ~20 minutos. Antes de tocar: tirar o plugue, medir o bulk em VCC (escala ≥ 600 V), descarregar com resistor de 2,2–10 kΩ / 5 W preso por garras isoladas, medir de novo, esperar 1 min e medir outra vez (passo a passo completo no irmão `15-primario-seguranca-potencia.md`, seção 1.4). Nunca com chave de fenda em curto.
- **Tudo o que estiver do lado do CN1, do FAN4803, do SCR1, do 2SC4242, do 15 kΩ e do capacitor principal é primário**, até o rasgo de isolação sob U1/U2 (foto `feedback-area_...jpg`).
- **A garra de terra de um osciloscópio ligado à tomada ou a um PC, encostada no primário, faz curto pela terra.** O DSO152 é a bateria, mas a garra dele é comum com a USB e com a carcaça: se estiver carregando no PC, vira curto; se estiver solto, a carcaça inteira fica no potencial da rede (seção 6).
- **Variac e "autotransformador bivolt" NÃO isolam.** Só um **transformador isolador 1:1** (dois enrolamentos separados) tira a referência de terra do primário (seção 6.2).
- Montar toda medição no primário **com a fonte desligada e descarregada**: soldar fios, prender garras, posicionar instrumentos, afastar as mãos. Só então ligar a rede. Desligar a rede e esperar antes de mexer em qualquer coisa. Uma mão só, nada metálico no pulso, bancada seca, de preferência com DR (diferencial residual) no circuito. Nunca sozinho na sala.
- **Nunca ligue o mesmo instrumento (ou o mesmo ESP32) ao primário e ao secundário ao mesmo tempo.** Isso faz uma ponte sobre a barreira de isolação da fonte e põe a rede no chassi do scanner.

---

## Resumo

1. **[relato + foto] O circuito de partida é um regulador série ativo:** 15 kΩ vindos da rede retificada (antes do diodo do boost) → coletor do **2SC4242** (NPN, 400 V, TO-220), zener de **~13,6 V na base**, emissor carregando o reservatório do VCC do FAN4803. Depois da partida, o VCC passa a vir de um **enrolamento auxiliar no indutor do PFC (L2)**. O irmão `01` achou na nossa placa o resistor de 15 kΩ (marrom-verde-laranja) colado a um TO-220 isolado, o que confirma o arranjo em parte.
2. **[fato, datasheet] O FAN4803 liga PFC e PWM juntos quando o VCC chega a 12 V (11,5–12,5) e desliga ao cair 2,9 V (2,4–3,4), isto é, ~9,1 V.** Não tem VIN-OK nem partida suave do PWM. O PFC tem partida suave (o VEAO precisa descer até ~6,5 V antes de o PFC chavear).
3. **[dedução, contas na seção 3] Em 127 V o regulador de partida entrega em média só ~6,7 a 11 mA; o CI funcionando precisa de ~10 a 14 mA** (2,5–4 mA próprios + carga de portão dos dois MOSFETs a 67 e 134 kHz). Em 220 V o regulador entrega ~12 a 20 mA e quase sustenta o CI sozinho. **Em 127 V a partida depende de verdade do reservatório e da passagem para o auxiliar.**
4. **[dedução, a mais importante deste arquivo] O enrolamento auxiliar no indutor do PFC gera um VCC proporcional à tensão do barramento** (datasheet: 15 V no VCC ↔ 400 V no barramento). Para segurar o CI acima de 9,1 V ele precisa de barramento acima de **~245 V**; para desligar o regulador de partida, acima de **~350 V**. Em 127 V o barramento sem boost é **~180 V**: o auxiliar não ajuda nada até o PFC elevar o barramento. Em 220 V (311 V) ajuda assim que o PFC chaveia. **Por isso a partida em 127 V é a frágil, e a carga do scanner durante a subida (que rouba potência do PFC) piora.**
5. **Mas a fonte numa partida falha está funcionando** (+5 V = 4,95 V, registro de testes, linha 2). Nenhum defeito do circuito de partida deixa a fonte "morta" nesse estado. O único jeito de ele causar o nosso sintoma é **estragar a forma dos primeiros ~1–2 s**: uma primeira tentativa que sobe parcialmente, aborta e é seguida, ~0,05–0,5 s depois, por uma subida completa ("pulso–vão–subida"). A placa pode ficar presa no reset ruim enquanto a fonte termina em 4,95 V. **Reencaixar o J18 não exercita a partida da fonte**: só aplica a carga a uma fonte já estável, com borda limpa.
6. **Ação mais importante (sem abrir a fonte, só secundário, sem risco de rede):** capturar o **+5 V no J18/placa com o DSO152 (ou o ESP32 monitor) desde o plugue na tomada**, em partidas boas e falhas, em 127 V e, se houver, em 220 V. Medir também o **tempo do plugue até a primeira subida**: ele revela o tamanho do reservatório (~0,5–1 s esperado se for 470 µF; muito menos se o capacitor perdeu capacitância). Se a subida das falhas for limpa e igual à das boas, **o circuito de partida sai da lista** e o foco vai para o reset da placa (relatórios 24/48 de `noite-2026-12-06`).
7. **Dois testes de graça que separam o primário:** (a) 127 V × 220 V; (b) **religar a rede 5–10 s depois de desligar** × partida a frio depois de 30 min. Se o defeito sumir em 220 V ou no religamento rápido (barramento ainda carregado), a passagem para o auxiliar está no limite.
8. **Peças suspeitas, em ordem:** reservatório do VCC (relato: 470 µF/25 V; candidato na placa: o capacitor de capa azul junto ao TO-220), o 4,7 µF e os dois 1 µF do enrolamento auxiliar, o zener da base do 2SC4242, o 15 kΩ, o 2SC4242, a rede do VEAO (0,15 µF + zener) e, por último, o FAN4803. Códigos e lojas na seção 8. **Não comprar antes do passo 0.**
9. **Medição do VCC no primário com o DSO152:** só com transformador isolador 1:1 alimentando a fonte, DSO152 só na bateria (USB desplugado), fios soldados com a fonte desligada, mãos longe ao ligar. Alternativa mais barata e mais segura para janelas longas: **ESP32 a bateria + divisor no VCC + Wi-Fi** (o rádio é a isolação), dentro de caixa plástica. Sem transformador isolador, ficar só nos testes a frio (seção 7, passo 1).

---

## 1. O que se sabe do circuito de partida desta placa

| Item | O que se sabe | Rótulo e fonte |
|---|---|---|
| Alimentação de partida | Um resistor de 15 kΩ alimentado pela tensão retificada pulsante, tomada **antes** do diodo CR1 (diodo do boost) | [relato] elforum, placa PPQ-1003-R4, usuário Cat6, 2011 (resumo em `research/psu/13`, seção 2) |
| Resistor de 15 kΩ na nossa placa | Resistor de potência, corpo cinza, marrom-verde-laranja-dourado = 15 kΩ ±5 %, ao lado do capacitor principal e colado a um TO-220 isolado | [fato, foto `a80da3a3`, conforme irmão `01-inventario-e-historico.md`, resumo item 2] (não abri essa foto nesta tarefa) |
| Transistor de partida | 2SC4242, com zener de 13,6 V na base; o emissor alimenta o trilho do VCC (C11 na placa romena) | [relato] elforum |
| 2SC4242 | NPN, VCEO 400 V, VCBO 450 V, VEBO 8 V, IC 7 A, 40 W, TO-220, hFE ≥ 10 a 4 A, ICBO ≤ 100 µA a 450 V; pinagem 1 B, 2 C, 3 E | [fato, datasheet Inchange 2SC4242] https://imrad.com.ua/userdata/modules/productFiles/x8OGtuuT_2SC4242_ISC.pdf |
| Alimentação em funcionamento | Enrolamento secundário do indutor do PFC (L2) | [relato] elforum; [fato] é o arranjo que o datasheet do FAN4803 espera ("VCC proporcional ao barramento") |
| Capacitores perto da alimentação do CI | Dois de 1 µF/50 V, um de 4,7 µF/50 V, um de 470 µF/25 V | [relato] nomeados por quem respondeu no elforum, a partir do desenho do Cat6 (o desenho se perdeu: `noite-2026-12-06/07`, seção A) |
| VCC medido numa PPQ funcionando (com defeito em outro ponto) | 14,6 V estável, com muito ruído, sem ciclagem | [relato] elforum |
| Capacitor perto de ZD1/J22 | Lê-se "47 µF … -40+105 °C" (a vírgula de 4,7 µF pode estar escondida) | [fato, foto `small-electrolytic-near-ZD1_...jpg`]; leitura discutida no irmão `01`, item 3 |
| Filme 0,15 µF 100 V ("·15J100") ao lado do FAN4803 | Mesmo valor do capacitor de compensação do VEAO (C8 0,15 µF) do circuito de aplicação Fig. 12 do datasheet | [fato, foto `primary-controller-area_...jpg`]; [dedução] a Mean Well parece ter seguido a Fig. 12, mas não há como confirmar sem rastrear |
| Zeners do primário | ZD1 (ao lado do 47/4,7 µF e de D13/R37) e ZD8 (perto do CN1) | [fato, foto] valores ilegíveis (`research/psu/15`, A.4). [dedução] Um deles pode ser o zener da base do 2SC4242; o outro, um grampo do VCC ou do VEAO |
| SCR1 = BT169D | Tiristor de porta sensível ao lado do FAN4803; IGT ≤ 200 µA, IH ≤ 5 mA | [fato, foto] marcação "BT169D / W 31"; [fato, datasheet WeEn BT169D] https://www.ween-semi.com/datasheet/BT169D.pdf |
| MOSFETs | PFC 2SK1940 (600 V, 12 A, Ciss 2500 pF típ.); PWM 2SK2850 (900 V, 6 A, Ciss 950 pF típ.) | [relato] elforum; [fato, datasheets Fuji] https://quintrix.ro/system/download/manuale/2SK1940.pdf e https://www.rcscomponents.kiev.ua/datasheets/2sk2850.pdf |
| Tensão da rede da bancada | Provavelmente 127 V fase-neutro (Enel SP); não medida | [dedução + fato] irmão `15`, seção sobre a rede |

O que **não** se sabe: a topologia exata da polarização da base (um resistor separado do coletor ou o mesmo nó), o valor e a posição do reservatório do VCC na nossa placa, se existe resistor em série entre o auxiliar e o VCC, se existe zener de grampo do VCC (Fig. 1 do datasheet sugere 1N5246B de 16 V), e qual nó o SCR1 curto-circuita quando dispara. Tudo isso só se resolve rastreando a placa (seção 9).

### 1.1 Desenho provável (dedução)

```
 rede retificada (pulsante, antes do diodo do boost)
        |
      [15 kΩ]            (pode haver um segundo resistor para a base)
        |
        +------------- C  2SC4242
        |              B ------+
     (base via R?)             |
                             [ZD ~13,6 V]
                               |
                              GND primário (pino 2 do FAN4803)
                   E
                   |
                   +----+---- VCC (pino 7 do FAN4803)
                   |    |
               [470 µF] [cerâmico/1 µF junto ao pino]
                   |
                  GND

 enrolamento auxiliar no indutor do PFC (L2)
   --[1 µF]--+--|>|-- VCC        (bomba de carga com 2 diodos e capacitores de 1 µF,
             |                     como na Fig. 12 do datasheet; o 4,7 µF pode ser o
            |<|                    filtro intermediário)
             |
            GND
```

[dedução] O emissor fica em ~VZ − VBE ≈ 13,6 − 0,65 ≈ **12,9 V** (12,3 a 13,7 V com zener de ±5 %). Quando o auxiliar puxa o VCC acima disso (~14–15 V), a junção base-emissor fica reversa e o 2SC4242 corta: o 15 kΩ deixa de dissipar. É o que faz um regulador "ativo" valer a pena em vez de um simples resistor.

---

## 2. Os números do FAN4803 que importam para a partida

Todos [fato, datasheet Fairchild FAN4803 REV 1.2.3, https://www.mouser.co.uk/ds/2/308/FAN4803-1122286.pdf], já conferidos em `research/psu/02` e `13`:

| Parâmetro | Mín. | Típ. | Máx. |
|---|---|---|---|
| UVLO, liga | 11,5 V | 12 V | 12,5 V |
| Histerese do UVLO | 2,4 V | 2,9 V | 3,4 V |
| Desliga (= liga − histerese) | ~8,1 V (pior caso teórico) | ~9,1 V | ~10,1 V (pior caso teórico) |
| Corrente de partida (VCC = 11 V) | | 0,2 mA | 0,4 mA |
| Corrente de operação (15 V, saídas sem carga) | | 2,5 mA | 4 mA |
| OVP do VCC (só para o PFC; volta sozinho) | 15,5 V | 16,3 V | 16,8 V |
| Grampo interno do VCC a 10 mA | 16,7 V | 17,5 V | 18,3 V |
| Dreno do VEAO (partida suave do PFC) | 34 µA | 36,5 µA | 39 µA |

Comportamento [fato, mesmo datasheet]:
- Abaixo de 12 V as duas saídas (pino 1 PFC, pino 8 PWM) ficam em nível baixo.
- Em 12 V os **dois** estágios são liberados. O PWM parte com o barramento **sem boost** e sem partida suave.
- Antes de 12 V o dreno do VEAO fica desligado e o pino 4 sobe (o ciclo do PFC é zero acima de ~6,5 V). Depois de 12 V o dreno de ~35 µA descarrega a rede de compensação; o PFC só começa a chavear quando o VEAO desce a ~6,5 V. O datasheet exige que o VEAO consiga chegar a 6 V antes de o VCC chegar a 12 V; a Fig. 12 grampeia o VEAO com um zener de 7,0 V para encurtar essa espera.
- O VCC em funcionamento "deve vir de um enrolamento no indutor do boost", proporcional ao barramento: **15 V ↔ 400 V, 16 V ↔ 426 V**. A OVP do VCC funciona como segunda proteção de sobretensão do PFC.

---

## 3. A partida passo a passo, com números

### 3.1 Linha do tempo (dedução, valores de ordem de grandeza)

| Tempo desde o plugue | O que acontece | Onde ver |
|---|---|---|
| 0 | Corrente de entrada limitada pelo NTC RTH1; o bulk carrega até o pico da rede (180 V em 127 V; 311 V em 220 V) pelo indutor e pelo diodo do boost | Só no primário |
| 0 → t_setup | O 15 kΩ + 2SC4242 carregam o reservatório do VCC de 0 a 12 V. O CI consome só 0,2–0,4 mA | VCC sobe em rampa; secundário em zero |
| t_setup (≈ 0,5–1 s se o reservatório for 470 µF; seção 3.3) | UVLO liga. PWM começa a chavear no barramento sem boost; PFC ainda parado (partida suave do VEAO) | Secundário começa a subir |
| t_setup + 2…25 ms | VEAO desce a ~6,5 V e o PFC começa a chavear (seção 3.5) | Pino 1 com pulsos de 67 kHz |
| t_setup + ~10…40 ms (127 V) | O PFC eleva o barramento de ~180 V até ~245 V; só então o auxiliar começa a segurar o VCC (seção 3.4) | VCC para de cair |
| t_setup + até ~50 ms | Barramento chega a ~380–400 V; auxiliar leva o VCC a ~14–15,5 V; 2SC4242 corta | VCC estável 14–15,5 V |
| Durante tudo isso | As saídas sobem; a Mean Well especifica subida de 50 ms e setup de 800 ms | [fato] `research/psu/README.md` |

Enquanto o auxiliar não assume, o CI vive do reservatório, ajudado pelo que o regulador de partida consegue entregar. **A janela útil é a histerese: de 12 V até ~9,1 V.**

### 3.2 Quanto o regulador de partida entrega (dedução, conta minha)

Conta: média de (Vpico·|sen θ| − ~14,5 V) / 15 kΩ quando positivo, ou seja, o nó pulsante de 100/120 Hz. Se o capacitor de filme depois da ponte segurar o pico (carga leve), a corrente sobe para ~(Vpico − 14,5)/15 kΩ. A realidade fica entre os dois.

| Rede | Pico | Média, nó pulsante | Nó segurando o pico | Dissipação máx. no 15 kΩ se o 2SC4242 conduzir o tempo todo |
|---|---|---|---|---|
| 90 V | 127 V | 4,5 mA | 7,5 mA | 0,4–0,85 W |
| 110 V | 156 V | 5,7 mA | 9,4 mA | 0,6–1,3 W |
| **127 V** | **180 V** | **6,7 mA** | **11 mA** | **0,9–1,8 W** |
| 140 V | 198 V | 7,5 mA | 12 mA | 1,1–2,2 W |
| 220 V | 311 V | 12,3 mA | 20 mA | 2,9–5,8 W |

[dedução] Isso é o máximo; parte vai para a polarização do zener, e o 2SC4242 (hFE baixo em corrente pequena, datasheet só garante hFE ≥ 10 a 4 A) pode limitar ainda mais se a base for alimentada por um resistor separado. **Um 15 kΩ que subiu para 20 kΩ tira 25 % disso.**

### 3.3 Tempo até a primeira tentativa (setup) — um termômetro do reservatório

t_setup ≈ C × 12 V / I_regulador (dedução):

| Reservatório | 127 V (6,7–11 mA) | 220 V (12–20 mA) |
|---|---|---|
| 470 µF (relato) | **0,5–0,85 s** | 0,3–0,5 s |
| 220 µF | 0,24–0,4 s | 0,13–0,22 s |
| 100 µF | 0,11–0,18 s | 0,06–0,1 s |
| 47 µF | 0,05–0,08 s | 0,03–0,05 s |

[fato] A Mean Well dá **800 ms de setup** (`research/psu/README.md`). [dedução] Isso bate com um reservatório da ordem de 470 µF carregado por poucos mA, o que dá crédito ao relato romeno. **Consequência prática:** medir no secundário o tempo entre o plugue e a primeira subida do +5 V dá uma estimativa do reservatório sem tocar no primário:
- ~0,5–1 s em 127 V: reservatório grande e com capacitância boa.
- Bem menos (≤ 0,3 s): reservatório pequeno **ou que perdeu capacitância** (suspeito M1).
- Bem mais (> 1,5 s) ou muito variável: regulador fraco ou fuga no VCC (suspeito M2).

### 3.4 Quanto o CI consome funcionando e quanto tempo o reservatório segura

Consumo [dedução]: 2,5–4 mA do CI (datasheet) + Qg × f de cada MOSFET. Os datasheets abertos dão Ciss, não Qg total: 2SK1940 Ciss 2500 pF típ.; 2SK2850 Ciss 950 pF típ. Estimo Qg ≈ 60–90 nC (2SK1940) e ≈ 30–40 nC (2SK2850; o gráfico de carga de portão do datasheet vai até 40 nC) [não verificado: Qg total não lido como número]. Portão do PFC: 67 kHz × 75 nC ≈ 5 mA. Portão do PWM: 134 kHz × 35 nC ≈ 4,7 mA. **Total ≈ 10–14 mA com os dois chaveando** (menos se o PWM pular ciclos em carga leve).

Déficit em 127 V: ~10–14 mA consumidos − ~6,7–11 mA do regulador ≈ **0 a 7 mA** saindo do reservatório. Queda de tensão em 35 ms de janela (seção 3.5):

| Reservatório | Déficit 3 mA | Déficit 7 mA | Margem (12 → 9,1 V = 2,9 V; pior caso 2,4 V) |
|---|---|---|---|
| 470 µF | 0,2 V | 0,5 V | sobra muito |
| 220 µF | 0,5 V | 1,1 V | sobra |
| 100 µF | 1,0 V | 2,5 V | **no limite** |
| 47 µF | 2,2 V | 5,2 V | **aborta** |

Em 220 V o déficit é perto de zero e mesmo um reservatório fraco passa. [dedução] **Um reservatório de 470 µF que perdeu 80 % da capacitância (ou com ESR alto, que soma quedas a cada pulso de portão) cai na faixa "no limite" — e só em 127 V.**

### 3.5 A passagem para o enrolamento auxiliar (o ponto fraco em 127 V)

[fato, datasheet] O VCC vindo do auxiliar é proporcional ao barramento: 15 V ↔ 400 V. [dedução] Numa bomba de carga com dois diodos (Fig. 12), a tensão pico a pico do enrolamento é proporcional a Vbus (no indutor do boost: +Vin na condução, −(Vbus − Vin) no corte; pico a pico = Vbus). Então VCC_aux ≈ Vbus / 26,7. Com os 14,6 V do relato romeno, Vbus ≈ 390 V: coerente.

| Barramento | VCC que o auxiliar consegue dar | Consequência |
|---|---|---|
| 180 V (127 V sem boost) | ~6,7 V | **nada**: abaixo do próprio VCC |
| 245 V | ~9,2 V | começa a segurar o CI acima do desliga |
| 311 V (220 V sem boost) | ~11,7 V | já segura o CI |
| 350 V | ~13 V | passa do emissor do 2SC4242: o regulador corta |
| 390–400 V | 14,6–15 V | regime |
| ≥ 435 V | ≥ 16,3 V | OVP do VCC para o PFC |

[dedução] Isso quer dizer que, **em 127 V, a janela que o reservatório precisa cobrir = partida suave do PFC + tempo para elevar o barramento de 180 V para ~245 V**:
- Partida suave: com o VEAO grampeado a ~7,4 V (zener de 7 V da Fig. 12), 0,15 µF × 0,9 V / 35 µA ≈ **4 ms**; sem grampo, saindo de perto de 12 V, 0,15 µF × 5,5 V / 35 µA ≈ **24 ms**. Mais ~6 ms até o VEAO chegar a 5 V (ciclo pleno).
- Elevar o barramento: ½ × 100 µF × (245² − 180²) ≈ 1,4 J. Com ~100 W líquidos sobrando do PFC depois de alimentar o PWM, ~15 ms. **Se a carga das saídas na subida for maior (capacitância do scanner, conversores CC-CC que puxam potência constante com tensão baixa), sobra menos para o barramento e a janela cresce.**
- Total: **~10–45 ms em 127 V**, contra só a partida suave (~4–25 ms) em 220 V.

É aqui que a **carga do scanner** entra no circuito de partida: quanto mais ela puxa durante a subida, mais o PWM trabalha no ciclo máximo, mais lenta é a subida do barramento e mais tempo o reservatório precisa aguentar.

### 3.6 Ciclo máximo do PWM com o barramento sem boost (o "degrau" da subida)

[fato, datasheet] O PWM do FAN4803-2 tem ciclo máximo de 41 % (mín.), 47 % (típ.). [dedução] Um conversor de chave única projetado para ~380 V costuma trabalhar com ciclo de ~25–35 % em plena carga. Com 180 V no barramento, precisaria de ~55–70 %, que ele não tem: **a saída sobe até uma fração (≈ 0,47/0,6 ≈ 2/3 a 3/4) e fica ali até o PFC elevar o barramento.** O relato sueco de uma PPQ-1003D que "sobe a ~2/3 e cai" (`research/psu/13`, S2) é compatível com uma partida que nunca sai desse patamar. Em 220 V (311 V) o patamar quase some. Isto é dedução sem esquema: a relação de espiras real é desconhecida.

---

## 4. Primeiro filtro: o que o nosso sintoma exclui

| Fato do nosso caso | Fonte | O que exclui |
|---|---|---|
| Numa partida falha a fonte está funcionando: +5 V = 4,95 V | registro de testes, linha 2 | Qualquer mecanismo que deixe a fonte parada ou soluçando **em regime**: VCC preso abaixo de 12 V, soluço contínuo, trava do SCR1 |
| Reencaixar o J18 com a fonte ligada faz partir | registro, linha 5; 7/dez linha 122 | Nada no primário muda num reencaixe: a fonte já está em regime. O reencaixe só aplica a carga com borda limpa |
| A ATX, pelos mesmos plugues do chicote, parte de primeira (inclusive com um pulso estreito de 4,34 V na ligação da régua) | registro, linhas 3, 30 e 48–50 | A placa tolera algum transitório; o contato do J18 não é a causa |
| Partidas com a PPQ precisaram de 3, 2, 1 e 4 reencaixes | registro, linha 132 | O defeito é aleatório: sugere algo que depende da fase da rede no plugue, da temperatura ou de um limiar no fio da navalha |

**[dedução] Conclusão do filtro:** um defeito do circuito de partida só explica o sintoma se produzir uma **subida deformada nos primeiros ~1–2 s** (tentativa abortada, patamar, degrau) e depois deixar a fonte funcionando normalmente. Os mecanismos abaixo são avaliados por esse critério. Se a captura do passo 0 mostrar subida limpa e igual nas falhas, todos caem juntos.

---

## 5. Mecanismos que dariam "não parte, mas parte ao replugar o J18"

Para cada um: como produz o sintoma, assinatura, peça suspeita, como medir, valor esperado e peça a trocar. Medições no primário: **só com o arranjo da seção 6** (isolador + instrumento a bateria) ou, sem isolador, só os testes a frio da seção 7, passo 1.

### M1 — Reservatório do VCC fraco: a primeira tentativa aborta ("pulso–vão–subida")

- **Como produz o sintoma [dedução]:** em 127 V, partida a frio (barramento em 180 V). O UVLO liga, o PWM sobe as saídas até o patamar (seção 3.6), o PFC demora a elevar o barramento, o reservatório cai de 12 V a ~9,1 V antes de o auxiliar assumir → as duas saídas do CI vão a zero → as saídas da fonte desabam (pré-cargas internas + placa) → o regulador recarrega o reservatório de 9,1 a 12 V (C × 2,9 V / ~6,5 mA: 470 µF ≈ 0,2 s; 100 µF ≈ 45 ms) → **segunda tentativa, agora com o barramento já elevado** (o bulk só se descarrega pelos ~11 MΩ do VEAO) → o auxiliar assume na hora → a fonte firma. A placa recebeu um pulso parcial de dezenas de ms, um vão e depois a subida de verdade: forma típica para deixar reset RC, CPLD ou CPU num estado ruim (relatório `noite-2026-12-06/24`, H1). A fonte termina em 4,95 V; reencaixar o J18 dá a borda limpa.
- **Por que é aleatório [dedução]:** a fase da rede no instante do plugue muda a carga inicial do bulk e o ponto de partida do regulador; a temperatura muda a ESR; a carga do scanner muda a cada partida (motores, lâmpadas, reguladores entrando em tempos diferentes).
- **Assinatura no secundário (DSO152 no +5 V):** uma subida parcial (fração do valor final, dezenas de ms), queda a perto de zero, vão de ~0,05–0,5 s, subida completa. **O vão estima o reservatório** (vão ≈ C × 2,9 V / 6,5 mA em 127 V). Mais frequente a frio e em 127 V; some em 220 V e no religamento rápido.
- **Peça suspeita:** eletrolítico reservatório (relato: 470 µF/25 V; candidato: capacitor de capa azul junto ao TO-220, irmão `01`); cerâmico de desacoplamento no pino 7 (o datasheet o chama de crítico).
- **Medir:**
  1. A frio [seguro, rede fora e bulk descarregado]: tirar o eletrolítico, medir capacitância e ESR (medidor de ESR ou o testador de componentes tipo LCR-T4, a 1 kHz serve como comparação). Um 470 µF/25 V bom: 400–560 µF (±20 %), ESR tipicamente < 0,2 Ω para série de baixa impedância (comparar com a folha da série). Capacitor "bom" no capacímetro com ESR de vários ohms é ruim aqui (lição do elforum e do caso electronicwerkstatt, `noite-2026-12-06/07`, seção B).
  2. Energizado [só com o arranjo da seção 6]: VCC no pino 7 × pino 2 desde o plugue, 200 ms/div (ou ESP32 a 2–5 kHz). Esperado: rampa até ~12 V, pequena queda quando o CI liga, **e logo subida para 14–15,5 V**. Falha: queda até ~9 V (8,1–10,1 V) seguida de nova rampa.
- **Peça a trocar:** eletrolítico 470 µF 25 V 105 °C de baixa impedância (Panasonic **EEU-FR1E471**, Nichicon **UHE1E471MPD**, Rubycon **25ZLH470MEFC8X16** ou equivalente do mesmo diâmetro/passo). [dedução] Pode-se subir para 35 V com o mesmo valor se couber. Não diminuir a capacitância. Junto, se a placa tiver o furo: um cerâmico 1 µF 50 V X7R direto entre os pinos 7 e 2 (por exemplo TDK **FG18X7R1H105KRT06**). Lojas: Mouser Brasil, Digi-Key Brasil; genéricos 105 °C em Soldafria e Baú da Eletrônica (preferir marca conhecida).

### M2 — VCC na beira do UVLO: regulador de partida baixo ou fuga no VCC

- **Como produz o sintoma [dedução]:** o emissor do 2SC4242 fica em ~VZ − 0,65 V. Com zener de 13,6 V nominal ±5 %, isso dá 12,3–13,7 V; o CI liga entre 11,5 e 12,5 V. Se o zener amoleceu (joelho suave, fuga), o 2SC4242 perdeu ganho, o 15 kΩ subiu, ou alguma coisa vaza corrente do VCC (capacitor com fuga, zener de grampo, o próprio CI), o VCC **sobe devagar e para pertinho de 12 V**. A partida passa a depender de ruído e da fase da rede: às vezes liga em 1 s, às vezes em 5 s, às vezes "quica" (liga com o reservatório no limite e cai, M1). Uma partida que demora e quica entrega à placa uma subida feia; depois a fonte firma.
- **Assinatura no secundário:** tempo de setup longo e variável (> 1,5 s, muito diferente de uma partida para outra), às vezes com tentativas abortadas antes. Muito pior a frio e em tensão de rede baixa (variac a 100 V), melhor em 220 V.
- **Assinatura no primário [só com seção 6]:** rampa do VCC que achata abaixo de 12 V; em regime com carga leve, VCC parado em ~12,9–13,7 V (o regulador alimentando sozinho) em vez de 14–15,5 V (auxiliar).
- **Peças suspeitas:** zener da base (ZD1 ou ZD8, valor ilegível nas fotos), 2SC4242, 15 kΩ, fuga no reservatório ou no cerâmico do pino 7, grampo externo do VCC (se houver), FAN4803 puxando o VCC (relato russo: VCC em 2,5 V, CI trocado resolveu; FSP300: 168 Ω VCC–GND num CI morto).
- **Medir (todos a frio, seguros):**
  1. **15 kΩ:** ohms com um terminal levantado: 14,25–15,75 kΩ (±5 %). Acima de ~16 kΩ: trocar.
  2. **Zener:** levantar um terminal; fonte de 24–30 V (a ATX dá 24 V entre o fio de +12 V e o de −12 V; ou três baterias de 9 V em série, ~27 V) através de 10 kΩ (≈ 1–1,5 mA) e medir a tensão sobre o zener; repetir com 4,7 kΩ (~2–3 mA). Esperado: o valor nominal (o relato fala em 13,6 V) e diferença pequena entre as duas correntes (< ~0,3 V). Joelho mole (diferença grande, ou tensão bem abaixo do nominal) = trocar. **Atenção:** a ATX ligada à tomada; trabalhar com a PPQ desligada da rede e descarregada; a ATX só alimenta o zener solto.
  3. **2SC4242:** fora da placa, modo diodo B-E e B-C ~0,5–0,7 V num sentido e OL no outro; C-E OL nos dois. Fuga C-E com 24 V e 10 kΩ em série (base aberta): deve ser praticamente zero (< ~10 µA, isto é, < 0,1 V no resistor).
  4. **Fuga no VCC:** com a fonte descarregada, resistência entre pino 7 e pino 2 do FAN4803 nos dois sentidos de ponta. Referências de campo: placa boa ~23 kΩ (FSP300, `research/psu/02`, seção 8); CI morto 168 Ω ou 18 Ω. Leitura baixa: levantar o pino 7 (ou tirar o CI do soquete, se houver) e medir de novo para saber se é o CI ou o resto.
  5. **UVLO do próprio CI (injeção a frio):** rede fora, bulk descarregado. Alimentar o VCC (pino 7 × pino 2) com uma fonte ajustável limitada (ou baterias + potenciômetro) através de 1 kΩ, subindo devagar de 8 V a 15 V, com o multímetro em série (mA) ou o DSO152 no pino 8. Esperado: ~0,2 mA abaixo de ~12 V; salto para alguns mA e pulsos no pino 8 entre 11,5 e 12,5 V; ao descer, os pulsos param entre ~8,1 e ~10,1 V (típ. 9,1 V). No pino 8, **~134 kHz** (versão -2); se der ~67 kHz, é uma -1 (errada) ou falsificação. **Aqui o DSO152 pode ser usado sem isolador, porque a placa está fora da rede**; mesmo assim, descarregar o bulk antes e não ligar a rede com nada preso.
- **Peças a trocar:**
  - Zener: **medir antes**. Se o original for 13,6 V nominal, o mais próximo que preserva margem é **1N5244B (14 V, 0,5 W, DO-35)**; 1N5243B / BZX79-C13 (13 V) dão ~12,3 V no emissor, **perigosamente perto do limiar máximo de 12,5 V** [dedução]. Não usar 15 V ou mais (passaria do ponto em que o auxiliar desliga o regulador). Lojas: 1N47xx (1 W: 1N4743A 13 V, 1N4744A 15 V) são comuns no Brasil (Soldafria, Baú da Eletrônica, Santa Ifigênia); 1N5244B mais fácil na Mouser Brasil / Digi-Key Brasil. [não verificado] estoque nas lojas nacionais.
  - 15 kΩ: óxido metálico ("MOF") **15 kΩ 3 W** (ou 2 W com tensão de trabalho ≥ 500 V), mesmo tamanho; alternativa: dois de 7,5 kΩ 2 W em série (divide a tensão). Lojas: Soldafria, Baú, Santa Ifigênia.
  - 2SC4242: original em marketplace/Santa Ifigênia [não verificado]; equivalente funcional **MJE13007** (NPN 400 V 8 A TO-220, mesma pinagem B-C-E) [dedução: conferir pinagem no datasheet do fornecedor]; Baú da Eletrônica tem página do MJE13007 (https://www.baudaeletronica.com.br/produto/transistor-npn-mje13007.html, página não aberta: [não verificado] estoque). Isolar com mica/pad se o original tiver.
  - FAN4803CP2: obsoleto; **só original** (sucata de fonte conhecida ou distribuidor com rastreio). Há relato de falsificações chinesas que não funcionam (Elektroda, 2026, `noite-2026-12-06/07`).

### M3 — Passagem lenta para o auxiliar (partida suave longa, bomba de carga fraca), agravada pela carga

- **Como produz o sintoma [dedução]:** mesmo com reservatório bom, se o auxiliar demora a entregar, a janela da seção 3.5 estica e o reservatório não cobre. Causas: capacitores de 1 µF/4,7 µF da bomba de carga do auxiliar secos ou com ESR alto (a bomba de carga perde metade da tensão); diodo do auxiliar com fuga; resistor em série aberto ou alto; rede do VEAO lenta (capacitor de compensação com fuga, grampo de 7 V ausente/aberto, de modo que o VEAO parte de ~12 V e a partida suave leva ~24 ms em vez de ~4 ms). E a **carga do scanner** puxando forte na subida tira potência do PFC e atrasa a subida do barramento.
- **Por que replugar o J18 "resolve":** com o J18 fora, a subida da fonte é só com as pré-cargas e as outras placas; a passagem para o auxiliar é fácil. Mas lembre: no nosso caso a fonte **firma mesmo com o J18 ligado**. Então M3 só explica o sintoma pela forma da subida (como M1), não por deixar a fonte parada.
- **Assinatura no secundário:** como M1, mas o reservatório medido está bom. Muda muito com a carga: piora com a placa conectada, melhora só com as pré-cargas; piora em 127 V e a frio. No religamento rápido (barramento ainda alto) some.
- **Assinatura no primário [seção 6]:** VCC cai devagar por dezenas de ms depois do UVLO e só volta a subir quando o barramento passa de ~245 V; em regime, VCC abaixo de ~14 V ou com ripple grande indica auxiliar fraco. **Sinal visível sem medir:** laminado escurecido sob o 15 kΩ indica que o 2SC4242 conduz muito tempo, ou seja, que o auxiliar não sustenta o VCC acima de ~13 V em funcionamento (em 127 V isso dissiparia até ~1–2 W no resistor).
- **Peças suspeitas:** os dois 1 µF/50 V e o 4,7 µF/50 V (relato), diodos pequenos do auxiliar (D13? D1/D3? rastrear), resistor em série do auxiliar, capacitor 0,15 µF e zener do VEAO.
- **Medir:** a frio, capacitância e ESR de cada eletrolítico pequeno (fora da placa); diodos em modo diodo nos dois sentidos (fuga = leitura que "anda" no sentido reverso); resistor em série. Energizado [seção 6]: o pino 4 (VEAO) logo depois do UVLO: deve descer de ~7–7,4 V (com grampo) ou de ~12 V (sem grampo) e estabilizar em ~5 V (4–6 V); preso acima de 6,5 V = PFC parado.
- **Peças a trocar:** 4,7 µF 50 V 105 °C (Panasonic **EEU-FR1H4R7** ou Nichicon **UPW1H4R7MDD**); 1 µF 50 V 105 °C (Nichicon **UPW1H010MDD** ou similar). [dedução] Na bomba de carga, um cerâmico 1 µF 50 V X7R radial é uma troca que não envelhece, se a polaridade não importar naquela posição e o passo couber; só depois de rastrear. Diodos: **1N4148** (o que a Fig. 12 usa) ou igual ao original lido na placa. Capacitor do VEAO: filme 0,15 µF 100 V (o "·15J100" da foto) se medir fora do valor.

### M4 — A carga do scanner puxando corrente em tensão baixa, com PWM sem partida suave

- **Como produz o sintoma [fato + dedução]:** [fato] FAQ da Mean Well, Q20: carga cujo CI começa a funcionar muito abaixo da tensão nominal pode exigir mais que o dobro da corrente durante a subida e grampear a saída; solução: a carga só entrar depois que a saída estiver estabelecida (`research/equivalentes-erros/08`). [dedução] A placa SUCF01 tem reguladores (MIC29302 e outros) e FPGAs que começam a puxar corrente com poucos volts; a PPQ sobe com o PWM sem partida suave e com o patamar da seção 3.6. A subida das saídas pode ter degrau/recuo mesmo sem nenhuma peça ruim no primário. Com o J18 reencaixado depois, a placa recebe a tensão já regulada.
- **Isso não é defeito do circuito de partida**, mas interage com ele: a carga forte na subida é exatamente o que estica a janela de M1/M3. Se a captura mostrar degrau sem tentativa abortada, a correção pode ser no sequenciamento (relé/MOSFET atrasado: `noite-2026-12-06/43` e `47`; `design/psu-v2/06`) e não em peças da fonte.
- **Assinatura:** subida com patamar ou degrau no mesmo nível a cada vez, sem queda a zero; menor em 220 V.
- **Medir:** só secundário: +5 V e +3,3 V na placa desde o plugue, com e sem a carga de teste do relatório 14 (2,5 Ω no 5,3 V) em paralelo.
- **Peça:** nenhuma da fonte; ou o kit de partida atrasada (já especificado em `noite-2026-12-06/43`).

### M5 — Soluço contínuo (hiccup): o caso extremo da mesma família

- **Como é [relato]:** a PPQ-1003D sueca sobe a ~2/3, cai a zero, ~70 vezes por minuto, com ou sem carga; o ritmo ficou mais lento depois de trocar eletrolíticos (`research/psu/13`, S2). [dedução] É M1/M3 sem a "segunda tentativa que dá certo": o auxiliar nunca assume. Período ≈ recarga (C × 2,9 V / I_reg) + tempo de funcionamento; com 470 µF, ~0,3–0,8 s: mesma ordem dos ~0,86 s relatados. Trocar o reservatório muda o ritmo, como lá.
- **No nosso caso:** **excluído em regime** (a fonte firma em 4,95 V). Mas se o passo 0 mostrar 1–2 ciclos de soluço antes de firmar, é este mecanismo em versão branda, e as peças são as de M1 e M3.

### M6 — OVP do VCC (16,3 V) e grampos do VCC

- **Como é [fato]:** acima de ~16,3 V (15,5–16,8) a OVP do VCC para **só o PFC** e ele volta sozinho quando o VCC cai; não desliga o PWM. [dedução] Como o VCC acompanha o barramento, um sobressinal do PFC em carga leve (o datasheet descreve disparos em modo descontínuo, Fig. 9) faz o VCC tocar 16 V, o PFC para, o barramento cai, o VCC cai, o PFC volta: tique-taque com carga leve. Isso não derruba as saídas, então **não explica o nosso sintoma**; no máximo deixa a passagem para o auxiliar "serrilhada".
- **Outra face:** um zener de grampo externo no VCC (se existir; a Fig. 1 sugere 16 V) com fuga começa a roubar corrente perto de 12 V e vira M2.
- **Medir:** [seção 6] VCC em regime com carga leve: oscilando até ~16 V = OVP atuando; parado 14–15,5 V = normal. A frio: zener de grampo como no M2 (esperado ≥ 16 V, sem fuga a 12 V: < ~1 µA, isto é, nada mensurável no multímetro com 10 kΩ em série).
- **Peça:** zener igual ao original medido (1N5246B = 16 V, se for o caso).

### M7 — Disparo espúrio do SCR1 (BT169D) durante a partida

- **Como é [fato + dedução]:** [fato] o BT169D dispara com IGT ≤ 200 µA e mantém com IH ≤ 5 mA (datasheet WeEn). [relato] Na PPQ-1003-R4 ele é disparado pelo optoacoplador da OVP das saídas (zeners de 3,6 V e 5,4 V no 3,3 V e no 5 V) e trava o primário até tirar da tomada. [dedução] O nó mais provável que ele curto-circuita é o VCC do FAN4803, e quem o mantém travado é a corrente do 15 kΩ. Em 127 V com o nó pulsante, essa corrente cai a quase zero perto de cada passagem por zero da rede: se ficar abaixo de IH, a trava **se solta sozinha** e a fonte reparte. Então um disparo espúrio na subida (porta muito sensível, resistor porta-catodo aberto ou alto, opto com fuga, sobressinal do 3,3 V do mag-amp) pode aparecer como **tentativa abortada + nova partida**, a mesma forma de M1. Se a trava segurar, a fonte fica morta até tirar da tomada: isso não é o nosso estado de falha, mas valeria anotar se alguma vez o +5 V ficar em zero.
- **Assinatura:** pulso curto em todos os trilhos e queda abrupta (mais rápida que a de M1), coincidindo com um sobressinal do 3,3 V ou 5 V; ou fonte morta que só volta tirando da tomada.
- **Medir:** secundário: o 3,3 V e o 5 V na subida procurando passar de ~3,6 V / ~5,75 V (limiares da OVP no datasheet). A frio: resistor e capacitor da porta do SCR1 (rastrear R27/C25/C27 perto do SCR1 na foto), fuga do opto U2 (LED sem corrente: transistor com 5 V e 10 kΩ deve ler ~0 V no resistor), zeners da OVP do secundário.
- **Peça:** BT169D (WeEn **BT169D,112** na Mouser Brasil). [não verificado] Substitutos TO-92 de porta sensível (por exemplo MCR100-6) podem ter pinagem diferente: conferir os dois datasheets antes.

### 5.8 Tabela-resumo

| # | Mecanismo | Plausibilidade para o nosso caso [dedução] | Primeira prova (segura) | Peça principal |
|---|---|---|---|---|
| M1 | Reservatório fraco → tentativa abortada | **Média-alta** se a captura mostrar pulso–vão–subida | DSO152 no +5 V desde o plugue; tempo de setup | 470 µF 25 V 105 °C baixa ESR |
| M2 | VCC na beira do UVLO | Média; prevê setup longo e variável | Tempo de setup; zener, 15 kΩ e VCC–GND a frio | Zener (medir; 1N5244B), 15 kΩ 3 W, 2SC4242/MJE13007 |
| M3 | Passagem lenta ao auxiliar + carga | Média; prevê forte efeito de 127/220 V e do religamento rápido | Teste 127×220 V e religamento rápido | 4,7 µF e 1 µF 50 V, diodos, 0,15 µF/zener do VEAO |
| M4 | Carga puxando em tensão baixa | Média; não é peça ruim | Captura com e sem carga de teste | Kit de partida atrasada |
| M5 | Soluço contínuo | Excluído em regime | — | (M1/M3) |
| M6 | OVP do VCC / grampo | Baixa | VCC em regime [seção 6] | Zener de grampo |
| M7 | SCR1 espúrio | Baixa-média | 3,3/5 V na subida (sobressinal) | BT169D, resistor da porta |

---

## 6. Como medir o VCC do FAN4803 com segurança

### 6.1 O problema

[fato] O primário não tem referência de terra; a garra de uma sonda aterrada num nó do primário faz curto e pode destruir peças e o osciloscópio; um variac não isola (Digi-Key, "Safely Test Line-Powered Switched Mode Power Supplies", https://www.digikey.com/en/articles/safely-test-line-powered-switched-mode-power-supplies, via `research/psu/13`, seção 6).

[dedução] Sem isolador, o terra do primário (pino 2 do FAN4803 = negativo da ponte) **não fica parado**: em 127 V ele alterna, a cada meio ciclo, entre ~0 V e ~−180 V em relação ao neutro/terra (em 220 V fase-fase, os dois polos são vivos e ele chega a ~−311 V). Um DSO152 a bateria com a garra no pino 2 passa a ter **carcaça, BNC, conector USB-C e botões nesse potencial**, mudando 60 vezes por segundo. Encostar nele (ou ele encostar na bancada aterrada, num PC, no carregador) é choque ou curto. Além disso, a capacitância do aparelho para a terra injeta corrente de modo comum e suja a medida.

[fato] O DSO152 tem faixa de ±40 V (x1) e ±400 V (x10), base de tempo de 10 µs/div a 50 s/div, bateria de 1000 mAh (FNIRSI, https://www.fnirsi.com/products/dso-152; manual em https://manuals.plus/asin/B0FKN1S22Y). [dedução] ±400 V é **faixa de medida, não categoria de segurança**: não há classificação CAT, e o barramento do PFC (380–435 V) passa do limite. **Nunca medir o barramento, o dreno dos MOSFETs ou o nó do 15 kΩ com o DSO152.** O VCC (0–18 V) cabe na faixa x1/x10.

### 6.2 Arranjo recomendado (se houver transformador isolador)

1. **Transformador isolador 1:1** (dois enrolamentos separados, não autotransformador), 127/127 V, ≥ 300–500 VA, entre a tomada e a PPQ. [não verificado] Exemplos à venda: "Transformador Isolador Galvânico 127 V / 127 V 500 VA" (Shopee, Mercado Livre ~R$ 380 em trecho de busca). Desconfiar de "autotransformador bivolt" e de "estabilizador": não isolam.
2. Opcional antes do isolador: **variac** (variador monofásico) para testar 90–140 V. Ele **não isola**; serve para estressar a partida (ver passo 2 da seção 7). Ordem: tomada → variac → isolador → PPQ, ou tomada → isolador → variac → PPQ.
3. Opcional: **lâmpada em série** só na primeira energização depois de trocar peças do primário, com a fonte sozinha e carga pequena (irmão `15`, seção 1.5). **Não** usar a lâmpada durante o diagnóstico da partida: ela derruba a tensão na entrada e muda justamente o que se quer medir.
4. Com a fonte **desligada e descarregada**: soldar dois fios finos isolados no lado da solda, no pino 7 (VCC) e no pino 2 (GND) do FAN4803 (ou nos terminais do reservatório do VCC). Não usar garra jacaré entre pinos de DIP-8: o pino 7 fica ao lado do pino 8 (portão do PWM) e um curto destrói o CI e o MOSFET.
5. DSO152 **só na bateria, cabo USB desconectado**, ponta em x10, garra no fio do pino 2, ponta no fio do pino 7. DC, 2 V/div (x10), base de tempo 100–200 ms/div; disparo na subida em ~5 V, modo Single (se o modo Single não pegar bases lentas — o registro de 7/dez achou limitação — usar o modo de rolagem e congelar com HOLD logo depois do evento). Pôr o DSO152 sobre uma caixa plástica, longe de metal e da bancada aterrada.
6. Afastar as mãos. Ligar a rede (pelo interruptor da régua). Não tocar no DSO152 enquanto a rede estiver ligada. Desligar, esperar o VCC zerar e o bulk descarregar (ou descarregar), e só então ler/salvar a tela.
7. [fato, EEVblog via `research/psu/13`] Mesmo com isolador, o primário segue mortal entre dois pontos; e um DR pode não desarmar num choque do lado isolado. Isolador **não** torna seguro tocar no primário; só permite referenciar o instrumento a um nó dele.

### 6.3 Alternativa: ESP32 a bateria transmitindo por Wi-Fi (isolação pelo rádio)

[dedução] Para janelas longas (segundos), um ESP32 dedicado registra melhor que o DSO152:
- ESP32 alimentado **só por bateria/power bank** que não esteja ligada a mais nada. Divisor no VCC: 100 kΩ (VCC→ADC) e 15 kΩ (ADC→GND do primário): 18 V → 2,35 V, dentro da faixa do ADC com atenuação de 11 dB; um capacitor de 10 nF no pino do ADC. Amostrar a 2–5 kHz, guardar 5 s em RAM a partir de quando o VCC passar de 1 V, e mandar por Wi-Fi para o celular/PC depois.
- Tudo dentro de uma **caixa plástica fechada**: o ESP32, a bateria e os fios ficam no potencial do primário durante a medida. Não tocar com a rede ligada.
- **Nunca** ligar esse ESP32 ao secundário, ao scanner, a um PC ou ao monitor `tools/esp32-monitor` (que fica no secundário). Dois aparelhos separados.
- Mesmo assim, com a rede direta (sem isolador) o GND do primário alterna como na seção 6.1; o ESP32 flutua junto e o Wi-Fi atravessa. O risco passa a ser só de toque e de faísca na montagem: montar e soldar com a rede fora e o bulk descarregado.

### 6.4 Sem isolador

Ficar com: (a) captura do secundário (seção 7, passo 0), que já separa quase tudo; (b) testes a frio de componentes; (c) injeção de VCC a frio para checar o UVLO do CI (M2, item 5). Um multímetro a bateria com fios soldados no VCC, lido à distância, mostra o nível de regime (14–15,5 V = auxiliar; ~13 V = regulador; oscilando = soluço), mas tem os mesmos riscos de toque do 6.1 e não vê eventos de milissegundos.

---

## 7. Plano de medição em ordem

### Passo 0 — só secundário, sem abrir a fonte (risco de rede: nenhum além do normal de ligar o scanner)

| # | O que fazer | Esperado / o que decide |
|---|---|---|
| 0.1 | Medir a tensão da tomada da bancada (multímetro VCA) e anotar | 117–133 V (127 V nominal); sem isso as contas da seção 3 ficam sem base |
| 0.2 | DSO152 no **+5 V da placa** (terra no GND5), x10, 1 V/div, 200 ms/div, rolagem; ligar a régua e congelar. Repetir 10 vezes; anotar partida boa/ruim | Medir (a) tempo do plugue até a 1ª subida; (b) se há subida parcial + queda + nova subida; (c) patamar/degrau. Subida limpa e igual nas falhas = primário fora da lista |
| 0.3 | Mesmo, com a carga de teste do relatório 14 (2,5 Ω no 5,3 V) em paralelo | Se a carga acaba com o pulso–vão–subida, a carga mínima conta (relatório 14) |
| 0.4 | **Religamento rápido**: desligar a régua, esperar 5–10 s, religar (10 vezes); comparar com partidas a frio depois de 30 min desligado | Muito melhor no religamento rápido → barramento já carregado ajuda → M1/M3 |
| 0.5 | Se houver tomada de 220 V e o 815mfp aceitar (conferir a etiqueta de entrada do scanner antes; irmão `15`): 20 partidas em 127 V × 20 em 220 V | Muito melhor em 220 V → margem da partida/auxiliar (M1–M3). Igual → primário fora |
| 0.6 | Ao mesmo tempo, o `tools/esp32-monitor` no +3,3 V e +5 V (secundário!) | Ordem e forma da subida dos dois trilhos; sobressinal do 3,3 V (M7) |

Interpretação do tempo de setup (0.2), em 127 V: ~0,5–1 s normal (reservatório ~470 µF); ≤ 0,3 s suspeito de reservatório pequeno ou seco (M1); > 1,5 s ou muito variável, regulador fraco/fuga (M2). Vão entre tentativas: ≈ C × 2,9 V / 6,5 mA (470 µF → ~0,2 s).

### Passo 1 — a frio (rede fora, bulk descarregado e conferido)

1. Fotografar e anotar a marcação de todos os eletrolíticos pequenos do primário, ZD1, ZD8 e do TO-220 junto ao 15 kΩ (pedido de fotos do `research/psu/15`, itens 4 e 6).
2. Rastrear com o multímetro (continuidade): emissor do TO-220 → pino 7; base → qual zener; qual capacitor está no pino 7; diodos que ligam o indutor do PFC ao pino 7. Desenhar.
3. Medir: 15 kΩ; zener (com 24 V da ATX + 10 kΩ); 2SC4242 (diodos e fuga); VCC–GND do FAN4803; capacitância e ESR do reservatório, do 4,7 µF e dos 1 µF (fora da placa).
4. Injeção de VCC a frio para checar UVLO e frequência do CI (M2, item 5).

### Passo 2 — energizado no primário (só com isolador; seção 6)

1. VCC desde o plugue, 200 ms/div: rampa, ~12 V, pequena queda, subida a 14–15,5 V. Contar tentativas.
2. VCC em regime: 14–15,5 V = auxiliar; ~12,9–13,7 V = regulador sozinho (auxiliar fraco, M3); tocando ~16 V = OVP (M6).
3. Com variac: repetir a 100 V e a 140 V. A partida deve ficar mais difícil em 100 V; se começar a falhar já em 120–127 V, a margem está curta.
4. Pino 4 (VEAO) logo após o UVLO, se o pino 7 já estiver entendido.

---

## 8. Lista de peças (só depois do passo 0 e do passo 1)

| Posição | Valor (conferir na placa) | Código sugerido | Onde comprar no Brasil | Observação |
|---|---|---|---|---|
| Reservatório do VCC | 470 µF 25 V 105 °C baixa ESR | Panasonic EEU-FR1E471; Nichicon UHE1E471MPD; Rubycon 25ZLH470MEFC8X16 | Mouser Brasil, Digi-Key Brasil; genérico em Soldafria / Baú | Mesmo diâmetro e passo; 35 V serve |
| Capacitores do auxiliar | 4,7 µF 50 V 105 °C | Panasonic EEU-FR1H4R7; Nichicon UPW1H4R7MDD | idem | Medir ESR do antigo antes |
| Capacitores do auxiliar | 1 µF 50 V 105 °C (×2) | Nichicon UPW1H010MDD | idem | Cerâmico 1 µF 50 V X7R só depois de rastrear a polaridade |
| Desacoplamento no pino 7 | 1 µF 50 V X7R | TDK FG18X7R1H105KRT06 | Mouser / Digi-Key | Só se houver furo ou posição; datasheet chama de crítico |
| Zener da base | Medir (relato: 13,6 V) | 1N5244B (14 V); 1N5243B só se o original medir 13 V | Mouser / Digi-Key; 1N47xx em lojas nacionais | Não usar ≥ 15 V |
| Resistor de partida | 15 kΩ | MOF 15 kΩ 3 W (ou 2 × 7,5 kΩ 2 W em série) | Soldafria, Baú, Santa Ifigênia | Tensão de trabalho ≥ 500 V |
| Transistor de partida | 2SC4242 | 2SC4242 original; MJE13007 como equivalente | Baú da Eletrônica (MJE13007, [não verificado] estoque) | Conferir pinagem B-C-E; isolar como o original |
| Diodos do auxiliar | Ler na placa | 1N4148 / 1N4937 conforme o original | Lojas nacionais | Rápidos; não trocar por 1N4007 |
| VEAO | 0,15 µF 100 V filme; zener ~7 V | Filme poliéster 0,15 µF 100 V; BZX79-C6V8 / 1N5235B conforme o original | Lojas nacionais / Mouser | Só se medir fora |
| SCR1 | BT169D | WeEn BT169D,112 | Mouser Brasil | Substituto só com pinagem conferida |
| Controlador | FAN4803CP2 (versão -2) | — | Só original (sucata conhecida, distribuidor com rastreio) | Testar UVLO e 134 kHz no pino 8 antes de soldar (M2, item 5) |

[dedução] Kit mínimo para uma rodada de troca no primário, se o passo 0 apontar para cá: 1 × 470 µF/25 V, 1 × 4,7 µF/50 V, 2 × 1 µF/50 V, 1 × 1N5244B + 1 × 1N5243B (para escolher depois de medir), 1 × 15 kΩ 3 W, 1 × MJE13007. Comprar tudo junto na Mouser Brasil (frete único) ou nas lojas nacionais; **não** comprar FAN4803 em marketplace.

---

## 9. O que falta saber e como descobrir

- **Topologia exata da partida**: rastrear (passo 1.2). Em especial: há resistor separado para a base? Qual zener (ZD1 ou ZD8) está na base? Há resistor em série entre o auxiliar e o VCC? Há grampo externo de 16 V?
- **Valor real do reservatório** na nossa placa e se o técnico trocou (ninguém sabe o que foi trocado, irmão `01`, item 5).
- **Tensão da tomada** da bancada e se há 220 V disponível.
- **Qg dos MOSFETs** como número (estimei a partir de Ciss): só muda a conta da seção 3.4 em ±30 %.
- **Qual nó o SCR1 curto-circuita** (pelo rastreio).
- **A forma real da subida** (passo 0): é a medida que decide se este arquivo inteiro importa para o nosso defeito.

---

## Fontes

- Datasheet Fairchild/onsemi FAN4803 REV 1.2.3 (UVLO, VCC, OVP, VEAO, Fig. 1, Fig. 8, Fig. 9, Fig. 12): https://www.mouser.co.uk/ds/2/308/FAN4803-1122286.pdf (lido em `research/psu/02` e `13`; números reconferidos lá).
- 2SC4242, datasheet Inchange (lido nesta tarefa): https://imrad.com.ua/userdata/modules/productFiles/x8OGtuuT_2SC4242_ISC.pdf
- 2SK1940, datasheet Fuji (Ciss, VGS(th); lido nesta tarefa): https://quintrix.ro/system/download/manuale/2SK1940.pdf
- 2SK2850, datasheet Fuji (Ciss 950 pF típ.; lido nesta tarefa): https://www.rcscomponents.kiev.ua/datasheets/2sk2850.pdf
- BT169D, WeEn (IGT ≤ 200 µA, IH ≤ 5 mA; trecho do PDF visto na busca): https://www.ween-semi.com/datasheet/BT169D.pdf
- FNIRSI DSO-152 (faixas e base de tempo; página do fabricante e manual, trechos de busca): https://www.fnirsi.com/products/dso-152 ; https://manuals.plus/asin/B0FKN1S22Y
- Elforum, tópico "FAN4803 (ML4803)", PPQ-1003-R4 (relato do circuito de partida): https://www.elforum.info/topic/33851-fan4803-ml4803/ (via `research/psu/13` e `noite-2026-12-06/07`)
- Elektronikforumet (Suécia), PPQ-1003D em soluço: https://elektronikforumet.com/forum/viewtopic.php?t=64015&start=15 (via `research/psu/13`)
- Mean Well FAQ Q9/Q20 (carga que puxa corrente em tensão baixa): https://www.meanwell.com.tw/qa.aspx?c=10 (via `research/equivalentes-erros/08`)
- Digi-Key, segurança em fontes ligadas à rede: https://www.digikey.com/en/articles/safely-test-line-powered-switched-mode-power-supplies (via `research/psu/13`)
- Baú da Eletrônica, MJE13007 (página não aberta): https://www.baudaeletronica.com.br/produto/transistor-npn-mje13007.html
- Transformador isolador 127/127 V 500 VA (trechos de busca, não abertos): https://shopee.com.br/Transformador-Isolador-Galv%C3%A2nico-127v-127v-500va-i.351563515.23297895768 ; https://www.mercadolivre.com.br/transformador-isolador-galvanico-127v--110--110v-500va/up/MLBU730714526
- Repositório: `docs/pt-BR/hp815mfp-registro-de-testes.md` (linhas 2, 3, 5, 30, 48–50, 122, 132); `research/psu/02`, `07`, `13`, `14`, `15`, `README.md`; `research/equivalentes-erros/07`, `08`; `research/noite-2026-12-06/07`, `20`, `24`, `43`, `47`; `research/fonte-2026-12-08/01-inventario-e-historico.md`, `15-primario-seguranca-potencia.md`; fotos `hardware/photos/psu-crops/primary-controller-area_FAN4803_SCR1_C9_ZD8_RTH1_bulk-cap.jpg` e `small-electrolytic-near-ZD1_47uF-105C_partial.jpg`.
