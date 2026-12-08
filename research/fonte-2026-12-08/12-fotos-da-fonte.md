# 12 - Inspeção visual da PPQ-1003D pelas fotos, zona por zona

Data: 2026-12-08. Unidade: Mean Well PPQ-1003D da CAMP (placa PPQ-1003-R4, 2001-11-02, carimbo 0309), **já recapeada em parte por técnico** (RELATO, `docs/pt-BR/hp815mfp-registro-de-testes.md` linha 16). Sintoma: partida intermitente; tirar e recolocar o J18 faz partir.

Rótulos: **[fato, foto, posição]** = visto na foto indicada; **[dedução]** = raciocínio meu; **ilegível** = não li, e não invento. Gravidade: **ALTA** (segurança ou provável ligação com o defeito), **MÉDIA** (precisa ser conferida na bancada), **BAIXA** (estética/limpeza), **INFO** (sem ação).

## Resumo

- **Fotos usadas:** 8 fotos da fonte fora do chassi, mais 1 nova (7/dez) da fonte montada no scanner durante o teste com a ATX. Copiei todas para `hardware/photos/psu-original/` (ver o LEIAME de lá). Nos outros ~50 uploads de 7/dez não há mais nada da fonte (são placas lógicas, câmeras, telas). Recortes ampliados em `hardware/photos/psu-crops/zoom/`, com uma **visão geral do lado da solda com as zonas numeradas Z1–Z10** (`00_solda_visao-geral_zonas-numeradas.jpg`) e a mesma foto espelhada para comparar com o lado dos componentes (`00b_...`).
- **Achado mais urgente (segurança, não é defeito da fonte):** na foto montada há **emendas de fio com cobre nu torcido penduradas logo acima do lado primário**, por cima do capacitor principal e do filtro de entrada. Há também **back-probes Dupont enfiados atrás dos plugues** de saída. Isolar as emendas antes de energizar de novo. Os back-probes podem alargar os terminais fêmea, o que dá **mau contato intermitente** (ver A1/A2).
- **Retrabalho de oficina em 10 zonas do lado da solda** (fluxo marrom queimado, soldas foscas feitas à mão). Atribuição provável [dedução por espelhamento]: fileira dos conectores de saída e canto do mag-amp e dos capacitores de saída (Z1/Z2, onde o recap mexeu), **DIP-8 do primário = FAN4803** (Z3), **DIP-8 junto ao rasgo = U5 LM358** (Z10), terminais dos semicondutores do dissipador do primário (Z4), **par de soldas grandes com espaçamento de snap-in = capacitor principal** (Z5), entrada CA (CN1/RTH1) com **resíduo esverdeado** e um ilhós vazio (Z7).
- **Recap:** os capacitores de saída visíveis são todos iguais (manga preta, respiro em "K", topo plano). Isso é coerente com um lote novo, mas **marca, série, valor e data estão ilegíveis** em todas as fotos. Dois pontos destoam: um **capacitor de capa azul-marinho** no primário (perto de C21/D5) e o **par perto de C48**, ao lado do SHR1, com mangas diferentes entre si. A polaridade não dá para conferir em nenhum deles: a faixa e a serigrafia "+" não aparecem juntas no mesmo quadro.
- **Não vi:** capacitor estufado (todos os topos visíveis são planos), vazamento, trilha queimada, levantada ou cortada, jumper de fio, carbonização, resistor de partida escurecido (os que aparecem estão bege e com as faixas nítidas), nem **cola marrom-escura**. As colas visíveis são branca/creme, cinza/translúcida e o verniz laranja do transformador. Mas **as bases dos componentes e o que fica debaixo dos dissipadores não aparecem em nenhuma foto**. A cola segue **não descartada**, sobretudo nos resistores de alto valor do primário (caso C1 do relatório `research/psu/13`).
- **Solda fria:** nenhuma trinca anelar visível, mas a resolução não basta para descartar. A solda fria clássica de fonte (pinos de transformador, indutores e conectores) pede macro com luz rasante.
- **Correção ao inventário 15:** os dois centelhadores em dente de serra ficam, espelhados, **sob o indutor de modo comum da entrada (um por enrolamento)**, e não na fronteira primário/secundário [dedução]. A fronteira de isolação é o rasgo sob U1/U2. Os centelhadores estão limpos, sem marca de arco.
- **Fotos que faltam:** 12 tomadas, listadas no fim, com enquadramento, luz e ângulo. A principal é a **retroiluminação** (lanterna atrás da placa), que casa cada solda retrabalhada com o componente dela.

## Fotos e orientação

| Nome curto | Arquivo no repo | Observação |
|---|---|---|
| TOP | `hardware/photos/psu-original/TOP_componentes-inteira.jpg` | Saídas (CN2/CN3) em cima, CN1 e fusível embaixo à direita |
| OUT | `.../OUT_saida-transformador.jpg` | |
| CTRL-1, CTRL-2, CTRL-3 | `.../CTRL-*.jpg` | |
| PRI, BULK | `.../PRI_*.jpg`, `.../BULK_*.jpg` | |
| SOLDER | `.../SOLDER_lado-da-solda.jpg` | **Espelhada na horizontal** em relação à TOP: a fileira dos conectores de saída continua em cima, e o CN1 passa para **embaixo à esquerda** |
| MONTADA | `.../MONTADA_no-scanner-com-ATX-2026-12-07.jpg` | Bancada de 7/dez, fonte ATX alimentando o chicote |

As posições "espelhadas" abaixo saem de um mapeamento linear entre as bordas da placa nas duas fotos (os parafusos dos dissipadores servem de referência). Erro estimado: ±5–10 mm. Por isso **toda atribuição de solda a componente é [dedução]** até a foto com retroiluminação (F2).

---

## A. Montagem e bancada (foto MONTADA)

| # | Achado | Foto e posição | Gravidade | O que fazer |
|---|---|---|---|---|
| A1 | [fato] Emendas com **cobre nu torcido** (fio amarelo, fio verde-amarelo e outros) e pontas desfiadas soltas no ar, **logo acima do lado primário** da PPQ: sobre o capacitor principal ("...ACT" visível), o indutor de modo comum e o X2. Um cabo preto grosso também atravessa a placa. Recorte: `zoom/M1_montada_emendas-nuas-sobre-o-primario_backprobe-dupont.jpg` | MONTADA, terço inferior esquerdo | **ALTA (segurança)** | [dedução] O barramento do PFC passa de 380 V CC e o capacitor principal guarda carga depois de desligado. Uma ponta de cobre que encoste ali queima a fonte ou dá choque, e uma ponta que encoste no secundário pode injetar tensão no scanner. **Antes de energizar de novo:** cobrir cada emenda com termorretrátil ou fita, amarrar o feixe longe da placa e não deixar fio solto sobre a PPQ. Antes de mexer na placa: tirar da tomada, esperar e medir o capacitor principal (deve estar abaixo de alguns volts). |
| A2 | [fato] Terminais Dupont pretos (pinos de protoboard) **enfiados por trás dos dois plugues brancos** de saída, ao lado dos fios originais (back-probe). | MONTADA, centro; mesmo recorte M1 | **MÉDIA**, possivelmente ligada a intermitência | [dedução] Um pino Dupont empurrado dentro de um terminal tipo Molex pode alargar a mola do terminal fêmea, que depois aperta mal o pino do conector. Isso dá exatamente mau contato intermitente (parte ou não parte conforme a posição). Além disso, um pino Dupont não leva os 10 A dos trilhos de 3,3/5 V. Ao terminar os testes: tirar os back-probes, olhar cada terminal com lupa, puxar cada fio de leve (o terminal não pode recuar) e trocar ou recrimpar os alargados. **Conferir também** que, quando a ATX alimenta o chicote, os plugues estão **desencaixados da PPQ**; senão a ATX retroalimenta as saídas da PPQ. Não dá para ver pela foto se estão encaixados. |

---

## B. Qualidade do recap (capacitores)

| # | Componente | O que se vê [fato, foto, posição] | Marca / série / data | Polaridade e altura | Gravidade | O que fazer |
|---|---|---|---|---|---|---|
| B1 | **Capacitores de saída** (4 em fila atrás dos conectores, 1 entre os toroides, 1 no canto junto ao SVR1) | OUT em cima e TOP em cima. Todos com manga preta, texto claro, respiro estampado em "K" de três traços, **topo plano com respiro intacto**. Fragmentos de texto "…°C", "4", "25", "2" (`zoom/C1_topos-capacitores-saida_respiro-K_planos.jpg`). Entre eles há massa cinza/translúcida. | **Ilegíveis** (marca, série, µF, V e código de data) | Alturas alinhadas, nenhum inclinado. A faixa de polaridade não aparece | MÉDIA | [dedução] A uniformidade sugere um lote único, compatível com o recap (as soldas da fileira Z1 e do canto Z2 foram refeitas), mas não prova que sejam novos nem que sejam de baixa ESR. **Ler cada um** (foto F4) e medir a ESR. Se a marca for desconhecida ou "genérica", trocar por série de baixa impedância (relatório `research/psu/05`). |
| B2 | **Capacitor de capa azul-marinho** ao lado de C21/D5, entre o capacitor principal e o indutor do PFC (primário), cerca de 10 mm | OUT embaixo à esquerda, TOP à esquerda do capacitor principal (`zoom/C2_...`, `zoom/C7_...`). É o **único** com essa cor. Faixa de polaridade azul-clara, fragmentos "10" e "0", respiro em cruz. Na base direita há um pouco de material escuro (sombra ou resíduo, não dá para saber) | **Ilegível** | Faixa voltada para a frente e para baixo na foto. A serigrafia "+" fica escondida, então **não dá para conferir** | MÉDIA | Ler marca, série, µF e V. Conferir a faixa contra a serigrafia (girar a placa). Medir a ESR. [dedução] É o candidato mais forte a "peça trocada no recap" no primário. Uma polaridade invertida aqui esquentaria e estufaria; não está estufado. |
| B3 | **Par de eletrolíticos pequenos perto de C48** (secundário, ao lado do SHR1, de um zener e do TO-92) | CTRL-2 à esquerda, TOP centro (`zoom/C5_...`). **Mangas diferentes entre si**: o da esquerda é preto liso, o da direita tem uma faixa clara larga. Os dois estão um pouco inclinados | **Ilegíveis** ("3…" num deles) | Não conferível | MÉDIA | [dedução] Uma manga diferente da outra sugere que só um foi trocado. A ilha oval de solda fosca **Z9** cai, espelhada, nesta região. Estes capacitores ficam na malha da referência e do amp-op (relatório 15, A.5). Uma troca com valor errado, ou um original seco, mexe na regulação e na partida suave. Ler os dois, conferir a polaridade e medir a ESR. |
| B4 | **C9** e o capacitor **"47 µF"** junto ao ZD1/J22 (primário, candidatos ao reservatório do VCC do FAN4803) | PRI, CTRL-3, TOP (`zoom/C6_...`). Manga preta, texto branco "-40+105 °C", respiro em cruz, topo plano, aspecto limpo. O de 47 µF está inclinado na direção do dissipador | **Valor e tensão ainda parciais** (relatório 15) | Não conferível | MÉDIA | Ler valor, tensão e marca (foto F4). Medir a ESR fora do circuito. Manter a mesma capacitância (a temporização de partida do FAN4803 depende dela, relatório 02). Não dá para dizer pela foto se foram trocados. |
| B5 | **Capacitor principal** Rubycon 85 °C 100 µF (tensão escondida) com a etiqueta do modelo enrolada e disco "IMPACT" no topo | PRI, BULK, TOP | Rubycon, "CE 85 °C" lidos. **Série e data ilegíveis** | Sem inclinação | MÉDIA | [dedução] **Z5** mostra duas soldas grandes com fluxo queimado, com espaçamento compatível com os terminais de um snap-in. É provável que o capacitor tenha sido ressoldado ou trocado. A etiqueta da Mean Well continua nele, o que favorece "original ressoldado", mas não prova. Medir capacitância e ESR. Um capacitor principal de 85 °C de 2003 é candidato natural à troca por um de 105 °C (relatório 05). |
| B6 | Outros pequenos (canto junto ao SVR1, perto do LED1, C21, cinza entre o principal e o PFC) | TOP | Ilegíveis | - | BAIXA | Fotografar na rodada F4. |

**Capacitores estufados ou com vazamento:** [fato] nenhum topo abaulado e nenhum resíduo de eletrólito nos topos visíveis (B1–B6). [dedução] Isso não prova que estejam bons: a perda de ESR não dá sinal externo, e as **bases** (borracha empurrada para fora) não aparecem em nenhuma foto.

---

## C. Lado da solda: zonas retrabalhadas (`zoom/00_solda_visao-geral_zonas-numeradas.jpg`)

Contexto [fato, SOLDER]: as soldas de onda de fábrica são brilhantes, cônicas e limpas. As zonas abaixo têm solda fosca e/ou fluxo marrom queimado em volta, sinal de ferro de solda manual depois da fábrica.

| Zona | O que se vê [fato] | Componente provável [dedução, por espelhamento] | Gravidade | O que fazer |
|---|---|---|---|---|
| **Z1** | Fileira de ~12 soldas na borda de cima com solda em excesso e fluxo queimado, algumas quase se tocando (`zoom/Z1-Z2_...`) | Pinos dos conectores de saída CN2/CN3 e terminais dos capacitores de saída logo atrás | MÉDIA | Limpar com álcool isopropílico e escova. Com lupa, conferir que não há **ponte de solda** entre pinos vizinhos (em CN2/CN3, uma ponte curto-circuita trilhos) e que cada pino tem filete completo. É a zona mais ligada ao sintoma "replugar o conector faz partir" do lado da fonte. |
| **Z2** | Grupo de soldas no canto superior direito da foto, com fluxo marrom | Canto superior esquerdo do lado dos componentes: toroide verde do 3,3 V, L4/mag-amp, D21/D22, R77/R78, trimpot (SVR2, provável) e o capacitor de saída do canto | MÉDIA | Limpar e inspecionar. Se o trimpot foi mexido, o 3,3 V pode ter sido reajustado: medir o 3,3 V com carga. |
| **Z3** | Grupo 2 × 4 de um DIP-8. Uma coluna com fluxo marrom queimado bem visível, a outra mais limpa (`zoom/Z3_...`) | **FAN4803**, o único DIP-8 do primário. Coerente com a etiqueta manuscrita "CI 8 pinos DIP FAN4803" no dissipador | MÉDIA | O controlador já foi trocado ou ressoldado. Limpar e conferir as 8 soldas com lupa (nenhuma trinca nem ponte). [dedução] O CI marcado "Fairchild B26AD FAN4803 CP2" pode ser o original ou o de reposição. Se o defeito persistir depois das medições, trocar por peça de distribuidor autorizado, e não de mercado aberto. |
| **Z10** | Segundo grupo 2 × 4 de DIP-8 logo acima do rasgo de isolação (retângulos escuros), com as 8 soldas **foscas/cinzentas** e resíduo escuro, diferentes das de onda (`zoom/Z10_...`) | **U5 = LM358P** (é o DIP-8 junto aos optos e ao rasgo) | BAIXA-MÉDIA | Ressoldado ou trocado no conserto. Limpar e inspecionar. Uma solda fosca e granulada pode ser solda fria: refazer com fluxo se alguma estiver granulada ou com anel. |
| **Z4** | Duas fileiras de 3–4 soldas grandes com espaçamento largo, todas com fluxo marrom queimado (`zoom/Z4_...`) | Terminais dos semicondutores de potência presos ao **dissipador do primário** (MOSFET, diodo do PFC e/ou ponte retificadora; os tipos não foram lidos) | MÉDIA | Já foram refeitos, provavelmente por suspeita de solda fria (defeito clássico nesses terminais). Limpar e conferir com luz rasante que a solda molhou a ilha inteira e o terminal. Conferir também os parafusos que prendem as peças ao dissipador (torque e isolador). |
| **Z5** | Duas soldas grandes e redondas, com fluxo queimado e halo marrom, alinhadas verticalmente e com espaçamento de cerca de 10–13 mm (`zoom/Z5_...`) | **Capacitor principal** (snap-in de 10 mm de passo) | MÉDIA | Ver B5. Conferir a solda (o terminal de snap-in é grosso e pede muito calor; solda fria aqui dá ripple e aquecimento). |
| **Z6** | Uma solda grande isolada com fluxo queimado, à direita de Z5 (`zoom/Z6_...`) | Região do resistor vertical grande e do capacitor Y azul ao lado do capacitor principal | BAIXA-MÉDIA | Identificar com a retroiluminação (F2). |
| **Z7** | Duas soldas grandes com **resíduo esverdeado** em volta, **ilhós de latão vazio** ao lado e resíduo branco nas ilhas vizinhas (`zoom/Z7_...`) | Entrada CA: pinos do **CN1** e/ou do **RTH1** (o inventário 15 já viu um furo aberto dentro do contorno do RTH1) | MÉDIA | [dedução] Verde em volta de solda é fluxo envelhecido ou início de **oxidação do cobre** por fluxo ativo não limpo. Na entrada CA isso merece limpeza. Limpar com álcool isopropílico e escova. Se o verde não sair ou o cobre estiver escuro e atacado, refazer a solda. Identificar o furo vazio: se for o terceiro furo do footprint do RTH1, ou um furo de passo alternativo, não há problema; se faltar um terminal, há. |
| **Z8** | Dois centelhadores em dente de serra sobre faixa amarela de laminado nu, **limpos, sem marca de arco** (`zoom/Z8_...`) | [dedução] Ficam, espelhados, **sob o indutor de modo comum** (um por enrolamento): protegem o filtro de entrada contra surto. **Não** são a fronteira primário/secundário. Corrige a leitura do inventário 15 (A.5, item 1) | INFO | Nada. Se um dia aparecer preto ali, houve surto na rede. |
| **Z9** | Ilha oval com solda fosca e resíduo escuro, no meio da placa (`zoom/Z9_...`) | Grupo de controle do secundário perto de C48 e do TO-92 | BAIXA-MÉDIA | Ver B3. |

**Etiqueta "LIGA FONTE"** [fato, SOLDER centro]: etiqueta de papel de oficina colada no lado da solda, perto dos retângulos do rasgo de isolação. [dedução] Papel colado sobre a fronteira de isolação junta poeira e umidade; o risco é baixo. Se for descolada para limpeza, recolar longe do rasgo. Gravidade: BAIXA.

**Solda fria:** [fato] nenhuma trinca anelar visível em SOLDER. [dedução] Na resolução das fotos (cerca de 0,1 mm por pixel) um anel fino não aparece. Os candidatos clássicos (pinos do transformador principal, do indutor do PFC, do indutor de modo comum, dos toroides de saída, CN2/CN3 e pinos dos dissipadores) ficam para a macro com luz rasante (F3).

**Trilhas:** [fato] nenhuma trilha queimada, levantada, cortada ou remendada, e nenhum jumper de fio no lado da solda. O laminado é verde homogêneo, sem escurecimento. Gravidade: INFO.

---

## D. Calor, escurecimento, manchas

| # | Achado [fato, foto, posição] | Gravidade | Dedução e o que fazer |
|---|---|---|---|
| D1 | **Resistores de partida e de alto valor do primário:** R5, R6 e vizinhos (entre o capacitor principal e C9, com D1/D3) e a fileira R18/R3/R11 (com R8) sob o dissipador do secundário. Corpos bege, faixas nítidas, laminado em volta sem escurecimento (TOP, CTRL-3, OUT) | INFO | Nenhum sinal de aquecimento. Os de baixo das abas dos dissipadores não aparecem. Medir com a fonte desligada e o capacitor principal descarregado, de preferência com um terminal levantado (relatório 07). |
| D2 | **Laminado sob R10/C11** (snubber ao lado do transformador): bege uniforme na OUT ampliada (região à esquerda, ao lado de D4/J16) | INFO | Não confirmo o "leve escurecimento" citado no inventário 15. Nada a fazer. |
| D3 | **Transformador principal:** verniz/cola **laranja escurecido** escorrido nas bordas do carretel e fita escurecida na base do enrolamento (`zoom/C3_...`) | BAIXA | [dedução] Envelhecimento térmico do verniz de impregnação, comum em 20 anos. Não indica falha. Só preocupa se houver cheiro de queimado ou fita carbonizada. |
| D4 | **Mancha escura na face do dissipador do primário**, acima do J22 e do capacitor de 47 µF (CTRL-3, `zoom/C8_...`) | BAIXA-MÉDIA | Pode ser sujeira, pasta térmica espalhada ou fuligem. Limpar com álcool isopropílico. Se for fuligem (sai preto no pano), procurar a origem: arco num pino ou parafuso do dissipador. |
| D5 | **Ponto escuro no pino ou parafuso que fica no rasgo das aletas** do dissipador do primário (OUT, CTRL-2; `zoom/C4_...`) | BAIXA-MÉDIA | Fotografar de perto (F8) antes e depois de limpar. Se for queimado, ver a solda desse pino no lado da solda. |
| D6 | **Manchas vermelho-rosadas** na borda da placa: perto de SCR1/R27/R23 (texto "AGAINST") e perto de R87 no secundário (PRI, CTRL-3, CTRL-1; `zoom/C9_...`) | BAIXA | [dedução] Aparência de tinta ou caneta, não de carbonização (sem preto, sem bolha). Talvez uma marcação do técnico. Close com luz branca (F10). |
| D7 | Diodos de vidro (D18, zeners) com corpo vermelho-escuro ou marrom | INFO | Cor normal do vidro desses diodos, não escurecimento. |
| D8 | **Faixa marrom em "L"** em volta de U2/U1 (CTRL-1, CTRL-2) | INFO | É o **rasgo de isolação** (laminado visto pelo corte), não cola nem queimado. |

---

## E. Cola marrom condutiva (verificação pedida)

- [fato] Colas visíveis: **branca/creme** na base de L4 (borda esquerda) e entre C21 e o capacitor azul; **cinza/translúcida** entre os capacitores de saída (`zoom/C1_...`); **verniz laranja** no transformador (D3). **Nenhuma cola marrom-escura, dura ou rachada** visível no laminado, em nenhuma das 9 fotos.
- [fato] As fotos são de cima ou oblíquas: **a base dos capacitores, o espaço sob os dissipadores e sob o capacitor principal não aparecem.** É ali que a cola de fixação costuma ficar.
- [dedução] Conclusão: **não descartada**. A cola clara de hoje é a que escurece com calor e envelhecimento; ela fica levemente condutiva quando chega no marrom (relatório `research/psu/03`, itens 16–18). Na família do controlador houve um caso confirmado de resistores de alto valor do divisor do PFC sob cola, que liam errado na placa e certo fora dela (relatório 13, caso C1). O relatório 03 não achou nenhum caso específico de Mean Well.
- O que fazer: fotos laterais e sob os dissipadores (F5, F6). Se houver cola marrom perto de resistores do primário, de nós de alta impedância (divisores de realimentação, pinos do FAN4803, gate do SCR1) ou de terminais de capacitor, removê-la mecanicamente (palito de madeira ou espátula plástica; spray congelante ajuda) e medir os resistores com um terminal levantado.

## F. Poeira

[fato] Placa limpa. Há leve poeira nas aletas dos dissipadores e nenhum acúmulo entre componentes nem no rasgo de isolação. Gravidade: BAIXA. Aproveitar a limpeza de fluxo (C) para soprar as aletas.

---

## G. Prioridade prática

1. **A1** (isolar as emendas nuas) antes de qualquer energização.
2. **A2** (tirar os back-probes e conferir os terminais dos plugues) e **Z1** (pontes ou soldas ruins em CN2/CN3). São os dois achados visuais mais próximos do sintoma "replugar faz partir".
3. Limpar todo o lado da solda com álcool isopropílico e refotografar (F12). Separa fluxo velho de oxidação (Z7) e revela trincas.
4. Ler e medir a ESR dos capacitores destoantes (B2, B3) e dos candidatos ao VCC (B4).
5. Fotos F2 (retroiluminação) e F5/F6 (laterais e sob os dissipadores) para fechar a atribuição das zonas e a questão da cola.

[dedução] Nada nas fotos explica sozinho a partida intermitente. O retrabalho mostra que a oficina já atacou os suspeitos de sempre (controlador, U5, semicondutores de potência, capacitor principal, saídas), o que bate com o relato "recap sem mudança". Os dois pontos visuais que restam ligados ao sintoma são os **contatos** (A2, Z1) e os capacitores **não lidos** do VCC e da malha (B3, B4).

---

## H. Fotos que o Rafael precisa tirar

Geral: celular no modo macro (ou a 10–15 cm com zoom 2×), **sem flash**, foco tocando na tela, uma foto por alvo. "Luz rasante" = lanterna a 20–30° da placa, de lado, para o relevo e as trincas aparecerem. "Luz difusa" = luz do dia de janela ou LED atrás de papel vegetal. **Sempre com a fonte fora da tomada há vários minutos e o capacitor principal medido abaixo de alguns volts.**

| # | O que enquadrar | Luz e ângulo | Fecha a dúvida |
|---|---|---|---|
| F1 | Lado da solda inteiro, placa de frente, a mesma orientação da SOLDER | Luz difusa, câmera paralela à placa; repetir com luz rasante vinda de cima e da esquerda | Base para comparar com a SOLDER atual |
| F2 | **Retroiluminação:** lanterna forte **atrás do lado dos componentes**, foto do lado da solda (os furos acendem e as sombras dos componentes aparecem) | Ambiente escuro; 2–3 fotos, uma por região (saída, meio, entrada) | Liga Z1–Z10 aos componentes certos |
| F3 | Macro de cada zona Z1–Z10 (usar a visão numerada como guia), mais os pinos do transformador, do indutor do PFC, do indutor de modo comum, dos toroides e dos dissipadores | Luz rasante de **dois lados** (duas fotos por alvo) | Solda fria, trinca anelar, ponte em Z1 |
| F4 | **Cada eletrolítico de lado**, girando a placa até o texto da manga ficar de frente: os 6 de saída, o azul-marinho, C21, o par perto de C48, C9, o de 47 µF, o do canto junto ao SVR1, o perto do LED1, e o capacitor principal (o lado sem etiqueta). No mesmo quadro: **faixa de polaridade e serigrafia "+"/sombreado** | Luz difusa frontal; se brilhar, inclinar 10–15° | Marca, série, µF, V, °C, código de data, polaridade (B1–B6) |
| F5 | **Vistas laterais na altura da placa**, câmera encostada na mesa, dos 4 lados | Lanterna rasante pelo lado oposto | Cola escura sob componentes, base estufada, componente encostado |
| F6 | **Sob os dois dissipadores:** pelas aletas e pelas pontas, 45° de cada lado. Mostrar também a face das peças TO-220 voltada para fora | Lanterna apontada para dentro pelas aletas | Cola e resistores escondidos, marcação dos semicondutores (Z4) |
| F7 | **Área CN1 / RTH1 / fusível** de cima e de lado, incluindo o furo aberto dentro do contorno do RTH1 | Luz difusa, mais uma rasante | Resíduo verde e ilhós vazio (Z7) |
| F8 | Pino ou parafuso no rasgo das aletas do dissipador do primário e mancha escura na face do dissipador, **antes e depois** de limpar com álcool | Luz rasante | D4, D5 |
| F9 | Marcações de U1/U2, SHR1 (face plana), ZD1, ZD8, ZD7/ZD10 e o TO-92 perto de R37/R43 | Luz rasante **bem baixa** (5–10°) para o relevo da gravação; girar os zeners de vidro | Tipos ainda ilegíveis (relatório 15) |
| F10 | Manchas vermelhas perto de R23/SCR1 e perto de R87 | Luz branca difusa, macro | D6 |
| F11 | Terminais dos dois plugues do chicote de saída **de frente**, depois de tirar os back-probes; e uma foto mostrando se os plugues ficam desencaixados da PPQ durante o teste com a ATX | Luz frontal, macro | A2 |
| F12 | Repetir F1 e F3 **depois** de limpar o lado da solda com álcool isopropílico e escova | Como F1 e F3 | Fluxo velho × oxidação × trinca |

## Arquivos desta tarefa

- Relatório: `research/fonte-2026-12-08/12-fotos-da-fonte.md` (este).
- Originais da fonte: `hardware/photos/psu-original/` (9 fotos + `LEIAME.md`).
- Recortes: `hardware/photos/psu-crops/zoom/` (visão geral numerada e espelhada, Z1–Z10, C1–C9, M1).
- Base anterior: `research/psu/15-photo-inventory-and-part-datasheets.md` (inventário de 5/dez; este relatório o complementa e corrige a leitura dos centelhadores).
