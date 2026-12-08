# 15 - Primário da PPQ-1003D: segurança, testes a frio das peças de potência, peças marginais e tensão de rede

Data: 7-8/dez/2026. Só pesquisa e leitura. **Nada foi medido na unidade da CAMP para este estudo.**
Base lida no repositório (não repito tudo): `research/psu/` 01-15 e README, `research/noite-2026-12-06/07-ppq-conserto.md`, `10`, `20`, `24`, `docs/pt-BR/roteiro-bancada-2026-12-08.md`, `docs/pt-BR/estado-atual.md`, recortes em `hardware/photos/psu-crops/`.

Rótulos: **[fato]** = lido na fonte citada (link ou arquivo). **[relato]** = alguém contou num fórum. **[dedução]** = conta ou raciocínio meu. **[não verificado]** = não consegui confirmar.

---

## Resumo

1. A PPQ-1003D aceita **90-264 VCA sem chave seletora nem strap**, com PFC ativo. Em São Paulo (Enel SP) a tomada comum é **127 V fase-neutro** (220 V entre fases). A fonte está na faixa; não há strap para conferir. Falta só **medir** a tomada da bancada (faixa adequada da ANEEL: 117-133 V).
2. O capacitor bulk (Rubycon 100 µF, provavelmente 400-450 V) chega a **~380-400 V** com o PFC funcionando e pode guardar **~8 J** depois de desligar. Procedimento: tomada fora, esperar, descarregar com resistor de ~10 kΩ 5 W (2 × 4,7 kΩ em série), medir 0 V, medir de novo depois de 1 min.
3. Os **dissipadores HS1 e HS2 não podem ser ligados entre si** (nota 5 da folha da Mean Well): o HS1 é primário. Nada de garra de osciloscópio, ponta de multímetro "de terra" ou ferramenta encostando nele com a fonte na tomada.
4. Os testes a frio (fonte fora da tomada e descarregada) cobrem fusível, RTH1, ponte, bulk, 2SK1940 (PFC), 2SK2850 (PWM), diodo do boost, Schottkys SBL3040PT, BYQ28X-200, transformador, resistor de partida de 15 kΩ, 2SC4242, zener de 13,6 V e SCR BT169D. Cada um com valor esperado e o que indica falha (tabela da seção 2).
5. Peças de potência queimadas dão **fonte morta ou fusível aberto**, não partida intermitente com 4,95 V na saída. As candidatas a "marginal sem estar queimada" são: RTH1 trincado (abre e fecha com calor e vibração), resistor de 15 kΩ que subiu de valor, zener de 13,6 V baixo ou com fuga, 2SC4242 com fuga, e solda trincada em peça quente. O bulk com capacitância baixa **pouco afeta a partida** nesta topologia (a partida vem da rede retificada antes do bulk); afeta mais hold-up e ripple de 120 Hz.

---

## 1. Procedimento de segurança para trabalhar nesta fonte

### 1.1 Por que esta fonte é perigosa

- **[fato]** A folha da PPQ-1003 diz: entrada 90-264 VCA ou 127-370 VCC, PFC ativo (PF > 0,98 em 115 VCA), inrush "cold start" de 50 A, e a nota 5: "Heat Sink HS1, HS2 can not be shorted". https://onlinecomponents.com/productfiles/mf-mw/581ppq-1003-spec.pdf (revisão de 2015; a de 2003 dá inrush de 40 A, relatório `research/psu/01`).
- **[fato]** O bulk é um Rubycon "CE 85 °C ... 100 µF (M)"; a tensão está escondida pela etiqueta (`research/psu/15`, A.2). Num tópico romeno da mesma placa, o C1 é de 400 V (`research/psu/11`, D1, item 6, relato).
- **[dedução]** Com o PFC chaveando, o barramento fica em torno de 380-400 V (prática comum de PFC boost, citada no relatório 05). Energia guardada: ½·C·V² = ½ · 100 µF · (400 V)² ≈ **8 J**. É o bastante para uma descarga perigosa através do peito (mão a mão). Mesmo em 127 V sem boost, o bulk carrega no pico da rede: 127 · 1,41 ≈ **180 V**.
- **[dedução]** Ao tirar da tomada, o FAN4803 para quando o VCC cai a 9,1 V. Como o VCC em funcionamento vem de um enrolamento no indutor do PFC (relatório 11, D1, relato), o CI pode desligar com o bulk ainda carregado em dezenas ou centenas de volts. Não conte com a fonte "se descarregar sozinha". Não há resistor de sangria visível nas fotos (não verificado: pode estar no lado da solda).
- **[fato]** O primário não tem referência de terra; garra de sonda aterrada num nó do primário causa curto e pode destruir peças e o osciloscópio; transformador variável (variac) **não** isola. Digi-Key, "Safely Test Line-Powered Switched Mode Power Supplies", citado em `research/psu/13`, seção 6.

### 1.2 Bancada e EPI

| Item | Por quê | Onde comprar (Brasil) |
|---|---|---|
| Bancada seca, de madeira ou com manta de borracha isolante; nada metálico solto por perto | Evita caminho para terra pelo corpo e curtos por objeto caído | Manta de borracha: lojas de material elétrico / EPI |
| Tomada da bancada protegida por **DR (IDR) de 30 mA** num quadrinho de sobrepor (IDR 2P 25 A 30 mA + disjuntor 10 A + tomada 2P+T) | Desliga se houver fuga para a terra pelo corpo. **[dedução]** Não protege contra choque entre dois pontos do próprio circuito (mão no bulk + mão no terra do primário) nem contra a carga guardada no bulk | Material elétrico (Leroy Merlin, C&C, lojas da Santa Ifigênia) |
| Óculos de proteção | Capacitor recém-trocado com polaridade errada ou tensão baixa pode estourar na primeira energização | EPI / ferragens |
| Sem anel, relógio, pulseira metálica | Condutores no ponto de contato | - |
| **Uma mão só** quando houver tensão (a outra no bolso ou atrás) | Tira o caminho mão-mão pelo peito | - |
| Garras jacaré isoladas e pontas de prova CAT II/III 600 V em bom estado | Medir sem segurar a ponta perto do primário | Lojas de eletrônica |
| Pulseira antiestática **só com a fonte fora da tomada** | Protege CI e MOSFET na troca de peças. Com a fonte energizada, nada de corpo aterrado perto do primário | - |
| Ninguém sozinho quando o primário estiver energizado e aberto | Socorro em caso de choque | - |

### 1.3 Isolamento e osciloscópio: o que **não** fazer

- **Nunca** ponha a garra de terra do DSO152 (nem de qualquer osciloscópio) em nó do primário: FAN4803, SCR1, RTH1, ponte, bulk, HS1, fusível, MOSFETs. **[dedução]** O DSO152 é pequeno e pode rodar a bateria, mas o terra da ponta é comum com a USB e com a caixa: se estiver no cabo USB de um PC, o primário vai em curto pelo terra do PC; se estiver solto, a caixa e os botões ficam no potencial da rede.
- Sem transformador isolador (não temos, conforme o pedido; confirmar), **todo teste no primário é a frio** (fonte desligada e descarregada). Medições no primário energizado ficam fora do roteiro. Isso já é regra do repositório (`docs/pt-BR/hp815mfp-arvore-de-decisao.md`, regra 6; `research/noite-2026-12-06/20-osciloscopio-partida.md`, regra 1).
- Secundário com a fonte na tomada: só com o comum (COM) da saída como referência, longe do rasgo de isolação. **[fato]** Os optoacopladores U1/U2 ficam sobre um rasgo fresado que separa primário e secundário (`research/psu/15`, A.5).
- Mesmo o multímetro a bateria: em medição no primário energizado, o perigo é a mão, não o aparelho. Não faça.

### 1.4 Descarga do bulk: passo a passo

Material **[dedução; valores meus]**:
- 2 resistores de fio (cimento/porcelana) de **4,7 kΩ 5 W** em série (≈ 9,4 kΩ). Dois em série dividem a tensão (resistor de 5 W comum costuma ter tensão máxima de trabalho de algumas centenas de volts; confira na embalagem). Um só de 10 kΩ 5 W também serve se a tensão máxima dele for ≥ 500 V.
- Dois cabos com garra jacaré isolada nas pontas, ou pontas de prova velhas soldadas. Termo-retrátil cobrindo todas as soldas.
- Opcional: LED vermelho + resistor de 47 kΩ em paralelo com a cadeia, para ver que ainda há carga (apaga perto de poucos volts; **não** usar o LED como prova de 0 V).

Contas **[dedução]**: τ = R·C = 9,4 kΩ · 100 µF ≈ 0,94 s. De 400 V até menos de 1 V são cerca de 6 τ ≈ **6 s**; espere **30 s** com o resistor ligado para ter folga. Potência de pico: 400² / 9,4 k ≈ 17 W no instante zero, caindo rápido; energia total ≈ 8 J, folgada para dois resistores de 5 W.

Passos:
1. Desligar o scanner, **tirar o cabo da tomada** e o conector CN1 da fonte. Esperar 5 min (regra já usada no repositório).
2. Achar os terminais do bulk **pelo lado da solda** (os dois pinos grossos sob o capacitor de 22-25 mm). Marcar + e - com caneta (a faixa do capacitor indica o -).
3. Multímetro em **VCC, escala ≥ 600 V**. Medir entre os terminais e anotar (serve de registro: quanto sobrou depois de 5 min).
4. Prender uma garra num terminal, depois encostar/prender a outra no outro terminal, segurando só pela parte isolada. Manter 30 s.
5. Tirar o resistor e medir de novo: **esperado < 1 V**.
6. Esperar **1 min** e medir de novo. **[dedução]** Eletrolíticos grandes "devolvem" alguns volts depois da descarga (absorção dielétrica). Se voltar acima de 2-3 V, descarregar de novo.
7. Medir também, em VCA e VCC, entre os pinos de CN1 (L e N): **esperado 0 V**. O capacitor X2 da entrada fica ligado aos pinos do cabo; se a fonte não tiver resistor de sangria nele, pode guardar carga por um tempo.
8. Medir os capacitores pequenos do primário (C9, o de "47 µF", os de 1 µF e 4,7 µF do VCC, o de 470 µF/25 V): devem estar perto de 0 V. São de baixa tensão e pouca energia, mas podem dar faísca e estragar a ponta do ferro.
9. Só então tocar, dessoldar ou medir resistência. **Toda** vez que a fonte voltar à tomada, repetir do passo 1.

Nunca: curto direto com chave de fenda (faísca, metal derretido, dano às soldas e ao capacitor); confiar na lâmpada-piloto do scanner; confiar que "ficou desligada a noite toda".

### 1.5 Lâmpada em série: para que serve e como montar

**O que faz [fato].** Uma lâmpada incandescente em série limita a corrente: com curto no aparelho, quase toda a tensão fica na lâmpada, que acende forte; com consumo normal, acende fraco. Para aparelhos de menos de 50 W, lâmpada de 40-70 W; acima de 50 W, 75-150 W. Alguns aparelhos detectam a tensão baixa e desligam mesmo estando bons. Newton C. Braga, "A lâmpada de série (INS012)": https://newtoncbraga.com.br/usando-os-instrumentos/794-a-lampada-de-serie-ins012.html

**Quando usar nesta fonte [dedução].** Na **primeira energização depois de qualquer troca de peça do primário** (recap, ponte, MOSFET, fusível queimado), com a fonte sozinha na bancada e uma carga de teste pequena (por exemplo a de 2,5 Ω/25 W no 5,3 V do relatório 14, cerca de 11 W). **Não** ligar o scanner inteiro pela lâmpada: a queda na lâmpada derruba a tensão e a fonte pode falhar a partida por causa da lâmpada, o que confundiria o diagnóstico do nosso defeito intermitente.

**Escolha da lâmpada [dedução + fato].**
- 127 V, **60 a 100 W** incandescente ou halógena. LED e fluorescente **não servem** (não são resistências).
- **[fato]** A venda de incandescentes comuns foi proibida no Brasil a partir de 30/06/2016 (Agência Brasil: https://agenciabrasil.ebc.com.br/geral/noticia/2016-06/inmetro-inicia-fiscalizacao-no-varejo-de-lampadas-incandescentes-de-41-w-60-w). **[não verificado]** Ainda se acham halógenas de bulbo E27 e incandescentes de uso especial (estufa, forno, infravermelho) em lojas de material elétrico e na Santa Ifigênia; perguntar por "halógena bulbo E27 127 V 70 W/100 W". Uma lâmpada infravermelha de 150 W também funciona (limita menos).
- **[dedução]** Uma lâmpada de 100 W/127 V tem cerca de 161 Ω quente (127²/100) e uns 15 Ω fria. Em curto franco, a corrente fica perto de 0,8 A: o fusível F4A não abre e nada mais queima.

**Montagem (material de loja brasileira) [dedução]:**
- 1 caixa de sobrepor de PVC (tipo 4×2 dupla ou caixa de passagem pequena com tampa);
- 1 soquete E27 de porcelana com base para fixar;
- 1 tomada 2P+T 10 A (padrão NBR 14136) de sobrepor ou de embutir na caixa;
- 1 plugue macho 2P+T 10 A;
- 1,5 m de cabo PP 3 × 1,5 mm²;
- 1 interruptor simples 10 A **em paralelo com a lâmpada** (fechado = lâmpada "em curto", aparelho recebe a rede direta; aberto = lâmpada em série). Opcional, mas evita trocar de tomada depois do teste;
- terminais, abraçadeira de cabo (prensa-cabo) na entrada da caixa.

Ligação:
- Fio de **um** dos polos do plugue → soquete → polo correspondente da tomada (a lâmpada fica em série nesse fio).
- O outro polo vai direto do plugue à tomada.
- **Terra direto** do plugue ao pino de terra da tomada (nunca passa pela lâmpada).
- Interruptor ligado nos dois terminais do soquete (em paralelo com a lâmpada).
- **[dedução]** Como nem sempre se sabe qual pino da tomada da parede é a fase, trate todo o primário como vivo, com ou sem lâmpada. A lâmpada limita corrente; não isola.

**Leitura durante o teste [fato para os três primeiros, Newton Braga; dedução para os demais]:**
- Acende forte e **fica forte**: curto (ponte, MOSFET do PFC, bulk, diodo do boost). Tirar da tomada na hora.
- Pisca forte por uma fração de segundo e **apaga ou fica fraca**: normal (carga do bulk).
- Não acende nada e a fonte não liga: circuito aberto (fusível, RTH1, ponte aberta) ou partida falhando.
- **Pulsa ritmado** (acende-apaga a cada fração de segundo): fonte em soluço (hiccup). Anotar o ritmo.
- **[dedução]** Se a fonte só parte **sem** a lâmpada, isso não condena a fonte: o PFC e o circuito de partida recebem menos tensão. Ir para o interruptor fechado (rede direta) com a carga de teste.

---

## 2. Testes a frio das peças de potência

Condição de todos: **fonte fora da tomada, bulk descarregado e conferido (1.4)**. Multímetro em modo diodo (normalmente ~1 mA, 2-3 V em aberto) e em ohms. "OL" = fora de escala (aberto). Na placa, peças em paralelo mudam a leitura: quando a leitura não fechar, **levantar um terminal** antes de condenar a peça.

Leituras em modo diodo abaixo são **[dedução: valores típicos de multímetro comum a ~1 mA]**, salvo quando a linha cita datasheet.

| Peça (designador) | Como medir | Esperado | O que indica falha |
|---|---|---|---|
| **Fusível F1/FS1, F4A/250 V** | Ohms entre as presilhas; olhar o elo | **< 0,5 Ω** (praticamente zero) | OL = aberto. Vidro escuro ou espelhado = houve curto forte: **não trocar e ligar**; antes, medir ponte, MOSFET do PFC e bulk. **[fato]** O manual pede IEC 127-2/2 (`research/psu/04`); a folha 2 da IEC 60127-2 é fusível **rápido (F), baixa capacidade de ruptura** (vidro): https://escies.org/download/webDocumentFile?id=62212 . Repor só com F 4 A 250 V 5×20 (aviso da placa: "replace only with same type and rating") |
| **RTH1 (NTC de inrush, disco verde)** | Ohms entre os dois terminais, placa à temperatura ambiente; depois levantar um terminal e medir de novo | **[dedução]** Alguns ohms a 25 °C (provável 5-10 Ω). Conta: inrush de 50 A em 230 V (nota 1 da folha: tudo medido em 230 VCA) → 325 V / 50 A ≈ 6,5 Ω no total do caminho. A marcação do corpo não aparece nas fotos (`research/psu/15`, A.4) | OL = aberto (fonte morta). Leitura que **pula** ao flexionar levemente o disco, ou que some/aparece ao aquecer com secador = **trinca** (falha intermitente). Valor muito acima do nominal (dezenas de ohms) = degradado. Disco lascado ou escurecido = trocar |
| **Ponte retificadora** (não identificada nas fotos) | Modo diodo nos 4 diodos: ponta vermelha em "-" e preta em cada "~" (conduz); vermelha em cada "~" e preta em "+" (conduz). Inverter tudo (não conduz). Entre os dois "~": não conduz nos dois sentidos | Cada diodo direto: **~0,4-0,6 V**. Reverso: **OL**. Entre + e -: ~0,9-1,2 V num sentido (dois diodos), OL no outro (pode subir devagar porque carrega o bulk) | **0-0,2 V nos dois sentidos** = diodo em curto (geralmente leva junto o fusível). OL nos dois sentidos = aberto. Um diodo muito diferente dos outros três = suspeito |
| **Bulk (Rubycon 100 µF, 85 °C)** | Descarregado. Medir **fora da placa** se possível (dois terminais grossos). Capacitância no multímetro (se tiver escala de 100 µF+) e ESR (LCR-T4 ou medidor de ESR) | Capacitância: **80-120 µF** (tolerância M = ±20 %, **[fato]** marcação "(M)" na foto). ESR **[dedução]**: com tan δ típico de 0,15-0,20 a 120 Hz, ESR ≈ tanδ/(2π·120·100 µF) ≈ **2-2,7 Ω a 120 Hz**; medidores de ESR que medem em 1-100 kHz mostram bem menos (algumas décimas de ohm a ~1 Ω). Ler a **tensão** (escondida pela etiqueta): esperado 400 ou 450 V | Abaixo de ~70-75 µF ou ESR várias vezes o de um capacitor novo igual = fim de vida. Topo estufado, vazamento ou cheiro = trocar. Em curto (0 Ω estável) = o fusível já teria aberto. Repor com 105 °C, mesma capacitância, **mesma tensão ou maior**, mesmo diâmetro (relatório 05 lista séries) |
| **MOSFET do PFC: 2SK1940** (relato do tópico romeno, `research/psu/11`; confirmar a marcação no dissipador) | Na placa: ohms G-S; modo diodo S→D (vermelha no S, preta no D) e D→S. Fora da placa: teste de disparo (abaixo) | **[fato]** Datasheet Fuji: 600 V, 12 A, RDS(on) 0,55 típ./0,75 Ω máx. (10 V, 6 A), VGS(th) 2,5-3,5 V, diodo interno VSD 1,05 típ. a 24 A, encapsulamento TO-3P (desenho 15,5 × 19,5 mm): https://quintrix.ro/system/download/manuale/2SK1940.pdf . **[dedução]** A ~1 mA o diodo interno lê **~0,45-0,6 V** (S→D); D→S **OL** (ou subindo devagar pelo bulk). G-S na placa: o valor do resistor de gate a fonte (dezenas de kΩ típico); fora da placa: OL | D-S **perto de 0 Ω nos dois sentidos** = MOSFET em curto (quase sempre com fusível aberto e, às vezes, FAN4803 e resistor de gate junto). G-S baixo (poucos ohms) = gate perfurado. Ver também a isolação: aba (dreno) até o dissipador HS1 deve ser OL se houver mica/pad; leitura baixa só num dos dispositivos = isolador furado |
| **MOSFET do PWM: 2SK2850** (mesmo relato) | Igual ao de cima | **[fato]** Fuji 2SK2850: N, 900 V, 6 A (resumo de distribuidor: 900 V, 6 A, 125 W, 1,87 Ω, https://vikiwat.com/en/transistor-2sk2850-mos-n-fet-900v-6a-125w.html ; ficha Fuji citada em https://www.alldatasheet.com/datasheet-pdf/view/60974/FUJI/2SK2850.html, não li a tabela inteira). Leituras esperadas como no 2SK1940 | Como acima. Curto no MOSFET do forward costuma vir com resistor de sense aberto e/ou snubber (R10/C11 ao lado do transformador, `research/psu/15`, A.4) estressado |
| **Teste de disparo fora da placa (os dois MOSFETs)** | Modo diodo: preta no S, vermelha no G por 1 s (carrega o gate); depois vermelha no D, preta no S | Passa a conduzir (leitura baixa, ~0,1-0,5 V) e continua até curto-circuitar G-S com o dedo ou um fio | **[dedução]** Se não ligar, pode ser só tensão de teste baixa: o 2SK1940 tem VGS(th) até 3,5 V e muitos multímetros dão < 3 V. Nesse caso, carregar o gate com uma bateria de 9 V (+ no G, - no S) e repetir. Liga sem carregar o gate = fuga D-S |
| **Diodo do boost (PFC)** (não identificado; candidato: o TO-220 isolado perto de D5 e do capacitor azul, `research/psu/15`, A.3) | Modo diodo anodo→catodo e inverso. Na placa, o catodo está no + do bulk | Direto **~0,4-0,6 V**; reverso **OL** | Curto nos dois sentidos = queimado (o fusível abre). Reverso que "anda" (lê centenas de mV e sobe) com o bulk descarregado e levantado = fuga |
| **Schottkys do 3,3 V e 5 V: 2 × SBL3040PT** (relato) | Modo diodo cada anodo → catodo (aba comum) e inverso. Melhor fora da placa ou com um terminal levantado | **[fato]** Vishay SBL3040PT: Schottky duplo catodo comum, 30 A, 40 V, VF máx. 0,55 V (a plena corrente): https://www.vishay.com/docs/88732/sbl3030p.pdf ; https://www.newark.com/vishay/sbl3040pt-e3/diode-schottky-30-a-to-3p/dp/74AC1905 . **[dedução]** A ~1 mA: **~0,1-0,25 V** direto; reverso **OL** a frio | Reverso lendo valor (centenas de mV a ~2 V) ou kΩ em ohms = **fuga**. Schottky com fuga piora com o calor e pode causar saída baixa ou partida ruim **[dedução]**. Curto nos dois sentidos = queimado |
| **Retificador do 12 V: BYQ28X-200** (relato) | Igual (duplo, encapsulamento isolado) | **[fato]** WeEn: duplo ultrarrápido, 200 V, VF 0,895 V máx. a 5 A/150 °C: https://www.ween-semi.com/datasheet/BYQ28X-200.pdf . **[dedução]** A ~1 mA: ~0,4-0,55 V direto; reverso OL | Como acima |
| **Regulador do 24 V (relato: AN7924 montado "invertido")** | Não testável com confiança a frio | - | Fora do escopo; testar sob tensão no secundário |
| **Transformador principal (CA3305?902)** | Ohms em cada enrolamento (com a fonte descarregada); ohms entre primário e secundário | **[relato]** Primário ~0,6 Ω, 36 espiras; secundários em fita de cobre (`research/psu/11`, D1). Secundários: **~0 Ω** (o multímetro não resolve). Primário↔secundário: **OL** | Enrolamento aberto = OL. Primário↔secundário com qualquer leitura = isolação rompida: **fonte condenada** (perigo de choque na saída). Espiras em curto **não aparecem** no ohmímetro **[fato, relato]**; aparecem como transformador quente e saída baixa sem ciclar (caso romeno). Teste de "ring" exige gerador de pulso; fora do escopo de hoje |
| **Resistor de partida (~15 kΩ, relato)** | Ohms; se a leitura na placa fugir do esperado, levantar um terminal | **[relato]** 15 kΩ; **[dedução]** tolerância comum ±5 %: **14,25-15,75 kΩ** | Acima de ~16 kΩ = subiu (partida mais fraca, pior em 127 V). OL = aberto (não parte nunca). Placa escurecida em volta = trabalhou quente: refazer solda. **[dedução]** Resistor de alto valor que vive sob tensão alta tende a subir de valor com os anos (não verificado nesta placa) |
| **Transistor de partida 2SC4242** (relato; provável TO-220/TO-92 perto de R37/R43, não confirmado) | Fora da placa, modo diodo: B→E, B→C, C→E nos dois sentidos | **[fato]** Mospec 2SC4242: NPN de potência, 7 A, 400 V, 40 W: https://www.alldatasheet.pl/datasheet-pdf/pdf/2561/MOSPEC/2SC4242.html . **[dedução]** B-E e B-C: **~0,5-0,7 V** num sentido, OL no outro; C-E: **OL** nos dois | C-E com qualquer leitura = fuga (rouba corrente da partida). B-E aberto = não parte |
| **Zener da base do 2SC4242 (13,6 V, relato)** | Modo diodo só mostra a junção direta (~0,6-0,8 V). Para medir a tensão de zener: **duas baterias de 9 V em série** (~18 V) + resistor de **1 kΩ** em série + zener reverso; medir a tensão no zener | **[dedução]** ~13,6 V ± 5 % (12,9-14,3 V) com ~4 mA | **Abaixo de ~13,2 V** a margem de partida some: o FAN4803 liga entre 11,5 e 12,5 V (**[fato]**, relatório 13) e o emissor fica ~0,6-0,7 V abaixo do zener. Leitura que deriva enquanto você mede = zener ruim |
| **SCR1 = BT169D** (marcação parcial "?T169D") | Na placa: modo diodo A-K nos dois sentidos; G-K. Fora da placa: teste de disparo | **[fato]** WeEn BT169D: 400 V; IGT máx. 200 µA, VGT máx. 0,8 V, VTM máx. 1,7 V: https://www.ween-semi.com/datasheet/BT169D.pdf ; https://www.digikey.com/en/products/detail/ween-semiconductors/BT169D-126/2119427 . **[dedução]** A-K: **OL nos dois sentidos**; G-K: leitura de junção (~0,5-0,7 V) ou o valor do resistor de gate da placa | A-K em curto = SCR travado de vez: a fonte **nunca** daria saída (não é o nosso quadro de 4,95 V). Teste de disparo fora da placa: vermelha no A, preta no K, encostar G no A por um instante → passa a conduzir; pode desligar ao soltar porque o multímetro não dá a corrente de manutenção. Dispara sem tocar o gate = fuga |

**[dedução] Ordem prática:** fusível → RTH1 → ponte → bulk (tensão no corpo, capacitância, ESR) → MOSFETs (curto D-S) → diodo do boost → Schottkys → transformador (isolação) → caminho de partida (15 kΩ, 2SC4242, zener) → SCR1. As cinco primeiras dizem em 10 minutos se há peça de potência **queimada**. As últimas três são as que podem estar **marginais**.

**[dedução] O que esperar na nossa unidade:** a fonte **funciona** depois de replugar o J18 e já mediu 4,95 V numa partida falha (`docs/pt-BR/hp815mfp-registro-de-testes.md`, via relatório 07). Fusível, ponte, MOSFETs, diodo do boost e transformador quase certamente estão bons: uma falha franca neles dá fonte morta. A tabela serve para **descartar** com prova e registrar valores, não para achar o defeito intermitente.

---

## 3. O que pode estar marginal sem estar queimado

| Peça | Mecanismo | Chance de explicar "só parte replugando o J18" | Como pegar a frio |
|---|---|---|---|
| **RTH1 trincado** | **[dedução]** Disco cerâmico trincado abre e fecha com calor e vibração | Baixa. Um RTH1 aberto deixa a fonte inteira sem rede; replugar o J18 (lado DC) não mexeria nele. Mas uma fonte que "às vezes não liga nada" combina | Medir flexionando de leve e aquecendo com secador; olhar com lupa |
| **RTH1 "frio demais" (resistência alta)** | **[dedução]** O NTC fica em série com a rede; enquanto não aquece, derruba alguns volts. Em 127 V com a carga baixa da partida, a queda é pequena (corrente de entrada de fração de ampère × poucos ohms = poucos volts) | Baixa | Ohms a 25 °C; comparar com o nominal quando a marcação for lida |
| **RTH1 "quente demais" (resistência baixa)** | **[dedução]** Só aumenta o inrush; não atrapalha a partida | Nenhuma | - |
| **Bulk com capacitância baixa** | **[dedução]** Nesta placa, a partida vem de 15 kΩ ligados à rede retificada **antes** do diodo do boost (relatório 11, D1, item 3, relato), não do bulk. O FAN4803 liga PFC e PWM juntos e o PWM parte com o barramento sem boost (relatório 02). Com 100 µF em 180 V e uns 30 W na partida, o ripple de 120 Hz fica perto de 18 V; com 50 µF, perto de 37 V (conta: I ≈ 30 W / 0,75 / 180 V ≈ 0,22 A; ΔV ≈ I/(2·60·C)). O PWM ajusta o ciclo e segura a saída. Efeitos maiores: menos hold-up (18 ms na folha) e mais ripple de 120 Hz na saída | Baixa a média: só se estiver muito abaixo (metade ou menos) | Capacitância e ESR fora da placa |
| **Resistor de 15 kΩ que subiu** | **[dedução]** Menos corrente para o 2SC4242 e o zener. Em 127 V a corrente disponível já é cerca de metade da de 230 V (relatório 12, seção 5.2) | Média para "partida lenta ou que às vezes não vem"; **mas** nosso quadro é a fonte funcionando com a placa travada, o que aponta mais para o secundário e para a placa (relatório 07, seção D) | Ohms, terminal levantado |
| **Zener de 13,6 V baixo ou com fuga** | **[dedução]** Margem nominal de só ~0,4-0,5 V sobre o liga de pior caso do FAN4803 (relatório 12, seção 5.2). Zener frio fica um pouco diferente; queda B-E cresce ~2 mV/°C no frio | Média para "não parte de manhã, parte depois" | Teste das duas baterias de 9 V (seção 2) |
| **2SC4242 com fuga ou ganho baixo** | **[dedução]** Rouba corrente do nó da base | Baixa a média | C-E em modo diodo fora da placa |
| **Solda trincada em peça quente** (resistores de potência, terminais dos TO-220/TO-3P, RTH1) | **[fato]** As fotos mostram soldas refeitas à mão com fluxo queimado e laminado escurecido perto de R10/C11 (`research/psu/15`, A.6). **[dedução]** Solda trincada abre com vibração e temperatura | Média para intermitência em geral | Lupa + luz rasante no lado da solda; refazer as suspeitas |
| **Schottky com fuga** | **[dedução]** Fuga cresce com a temperatura; pode puxar o trilho para baixo e atrapalhar a regulação | Baixa | Modo diodo reverso a frio e depois aquecido com secador |
| **Isolador do dissipador (mica/pad) furado** | **[dedução]** Curto intermitente do dreno ao dissipador | Baixa (daria curto franco e fusível aberto) | Ohms aba ↔ dissipador |

**Resposta direta às duas perguntas do pedido:**
- **Termistor muito frio/quente:** não é bom candidato. O que importa é **trinca** (abre e fecha), não o valor exato. **[dedução]**
- **Bulk com capacitância baixa deixando a partida fraca em 127 V:** pouco provável nesta topologia, porque a alimentação de partida do FAN4803 não sai do bulk. Medir mesmo assim (é barato) e trocar se estiver abaixo de ~75 µF. **[dedução]**

---

## 4. Tensão de rede da CAMP e faixa da fonte

- **[fato]** Na área da Enel SP, a rede aérea secundária é **127/220 V** (estrela), com trechos em delta de 120/240 V e pontos da rede subterrânea em 120/208 V. Resumo da norma GRI-0017 da Enel: https://vbeengenharia.com.br/normas/enel-sp-bt/ . Em "220/127 V", 220 V é entre fases e 127 V fase-neutro (Arsesp: https://www.arsesp.sp.gov.br/Documentosgerais/Cartilha_tematica_Arsesp_Conformidade_dos_Niveis_de_Tensao_de_Fornecimento.pdf ).
- **[fato]** Faixa **adequada** da ANEEL (PRODIST, Módulo 8) para 127 V nominais: **117 a 133 V** (cópia do Módulo 8: https://jensys.com.br/wp-content/uploads/2024/02/Prodist-Modulo-8-2022.pdf ; página oficial do Prodist: https://www.gov.br/aneel/pt-br/centrais-de-conteudos/procedimentos-regulatorios/prodist ).
- **[dedução]** A tomada comum da CAMP deve ser **127 V**. Pode haver tomadas de 220 V (fase-fase) no prédio. **[não verificado]** Ninguém mediu ainda. Ação: multímetro em VCA na tomada da bancada, com o scanner ligado e desligado; anotar no registro de testes. O roteiro do repositório já pede isso (`research/noite-2026-12-06/07-ppq-conserto.md`, passo 0.5).
- **[fato]** A PPQ-1003D é de **entrada universal: 90-264 VCA, 47-63 Hz**, com PFC ativo. A folha não traz chave seletora nem strap; a potência cai para 90 % só em 90 VCA e é 100 % de 100 V para cima (curva "Output Derating VS Input Voltage"). Corrente típica 1,65 A em 115 VCA. https://onlinecomponents.com/productfiles/mf-mw/581ppq-1003-spec.pdf
- **[fato]** Nenhuma das fotos da nossa unidade mostra jumper ou chave de tensão na fonte; a entrada é o CN1 (AC/L, AC/N) e o fusível F 4A/250V (`research/psu/15`, A.1).
- **Conclusão:** **não há strap para conferir**; 127 V está bem dentro da faixa. **[dedução]** A única diferença prática entre 127 V e 220 V para o nosso defeito é a margem do circuito de partida (corrente pelo resistor de 15 kΩ cerca de metade) e a corrente de entrada maior. Se houver tomada de 220 V na CAMP, o teste A-B (20 partidas em 127 V, 20 em 220 V) do relatório 07 é válido e seguro para a fonte. **[fato]** O kit HP da fonte é anunciado como 100-240 VAC (`research/psu/04`). **[não verificado]** Que todo o resto do scanner aceita 220 V: conferir a etiqueta de entrada do 815mfp antes. E a lâmpada em série, se usada nesse teste, tem de ser de 220 V.
- **[dedução]** Se a tomada medir abaixo de 117 V (fora da faixa adequada) ou cair muito quando outras cargas ligam, isso agrava a margem de partida; usar outra tomada ou circuito antes de culpar a fonte.

---

## O que isso muda para a CAMP

1. **Antes de abrir a fonte de novo:** montar o descarregador (2 × 4,7 kΩ 5 W, garras isoladas) e, se possível, o quadrinho com DR de 30 mA para a bancada. Custo baixo, material de loja comum.
2. **Medir a tomada da bancada em VCA** e anotar. Se houver 220 V no prédio, fazer o teste A-B de partidas (conferir antes a etiqueta do scanner).
3. **Nada de osciloscópio no primário.** Sem isolador, o primário só se testa a frio, com a tabela da seção 2.
4. **Testes a frio, nesta ordem, numa única sessão de ~40 min:** fusível, RTH1 (com flexão e secador), ponte, bulk (ler a tensão escondida; capacitância e ESR fora da placa), MOSFETs, diodo do boost, Schottkys, isolação do transformador, depois 15 kΩ, 2SC4242 e o zener de 13,6 V (baterias de 9 V). Anotar todos os valores no registro de testes, mesmo os bons.
5. **Esperar "tudo bom" nas peças de potência.** O defeito é intermitente com a fonte funcionando; os suspeitos fortes continuam no caminho de partida (marginal), na carga mínima, no 3,3 V do mag-amp e na placa (relatórios 07, 12, 14).
6. **Primeira energização depois de qualquer troca no primário:** fonte sozinha, carga de teste pequena, lâmpada de 60-100 W/127 V em série, óculos. Lâmpada forte e fixa = tirar da tomada na hora.
7. Ler e fotografar, com a fonte aberta: marcação do RTH1, da ponte, dos dois MOSFETs, do diodo do boost, do TO-220 perto de D5, a tensão do bulk e o valor do resistor de partida. Isso fecha a lista de peças do primário.

---

## Fontes

Novas neste estudo:
- Mean Well, folha PPQ-1003 (2015-07-17): entrada 90-264 VCA, sem seletor, inrush 50 A (230 V), nota 5 sobre HS1/HS2, curva de derating por tensão: https://onlinecomponents.com/productfiles/mf-mw/581ppq-1003-spec.pdf
- Fuji 2SK1940 (datasheet lido): https://quintrix.ro/system/download/manuale/2SK1940.pdf
- 2SK2850 (resumo de distribuidor e índice do datasheet Fuji): https://vikiwat.com/en/transistor-2sk2850-mos-n-fet-900v-6a-125w.html ; https://www.alldatasheet.com/datasheet-pdf/view/60974/FUJI/2SK2850.html
- WeEn BT169D: https://www.ween-semi.com/datasheet/BT169D.pdf ; Digi-Key BT169D,126: https://www.digikey.com/en/products/detail/ween-semiconductors/BT169D-126/2119427
- Mospec 2SC4242: https://www.alldatasheet.pl/datasheet-pdf/pdf/2561/MOSPEC/2SC4242.html
- Vishay SBL3040PT: https://www.vishay.com/docs/88732/sbl3030p.pdf ; Newark (VF máx. 550 mV): https://www.newark.com/vishay/sbl3040pt-e3/diode-schottky-30-a-to-3p/dp/74AC1905
- WeEn BYQ28X-200: https://www.ween-semi.com/datasheet/BYQ28X-200.pdf
- IEC 60127-2, folhas padrão (folha 2 = F, baixa capacidade de ruptura): https://escies.org/download/webDocumentFile?id=62212
- Newton C. Braga, lâmpada de série: https://newtoncbraga.com.br/usando-os-instrumentos/794-a-lampada-de-serie-ins012.html
- Agência Brasil, fim da venda de incandescentes (30/06/2016): https://agenciabrasil.ebc.com.br/geral/noticia/2016-06/inmetro-inicia-fiscalizacao-no-varejo-de-lampadas-incandescentes-de-41-w-60-w
- Enel SP, tensões de baixa tensão (resumo da GRI-0017): https://vbeengenharia.com.br/normas/enel-sp-bt/
- Arsesp, tensão de fase e de linha: https://www.arsesp.sp.gov.br/Documentosgerais/Cartilha_tematica_Arsesp_Conformidade_dos_Niveis_de_Tensao_de_Fornecimento.pdf
- ANEEL, PRODIST Módulo 8 (faixa 117-133 V): https://jensys.com.br/wp-content/uploads/2024/02/Prodist-Modulo-8-2022.pdf ; https://www.gov.br/aneel/pt-br/centrais-de-conteudos/procedimentos-regulatorios/prodist

Do repositório:
- `research/psu/01-ppq-1003d-datasheet-family.md` (inrush 40/50 A, faixa de entrada, fusível)
- `research/psu/02-fan4803-controller.md` (PWM parte com barramento sem boost; UVLO 12/9,1 V)
- `research/psu/04-contex-scanner-psu-reports.md` (fusível IEC 127-2/2; kit HP 100-240 VAC)
- `research/psu/05-capacitors-and-brazil-sources.md` (bulk 400/450 V; séries de reposição; LCR-T4)
- `research/psu/11-threads-read-in-full.md` (tópico romeno: 2SK1940, 2SK2850, 2SC4242, 15 kΩ, zener 13,6 V, SBL3040PT, BYQ28X200, BT169D, primário 0,6 Ω)
- `research/psu/12-schematic-hunt-and-siblings.md` e `13-controller-startup-deep-dive.md` (margem de partida; segurança no primário)
- `research/psu/15-photo-inventory-and-part-datasheets.md` e `hardware/photos/psu-crops/primary-controller-area_FAN4803_SCR1_C9_ZD8_RTH1_bulk-cap.jpg` (RTH1, SCR1, bulk Rubycon, soldas refeitas)
- `research/noite-2026-12-06/07-ppq-conserto.md` (lista ordenada; passo 0.5 da tensão de rede)
- `research/noite-2026-12-06/20-osciloscopio-partida.md` e `docs/pt-BR/hp815mfp-arvore-de-decisao.md` (regras de segurança já adotadas)
