# 05 - Escolha de capacitores e fornecedores no Brasil (recap da Mean Well PPQ-1003D)

English version: [05-capacitors-and-brazil-sources.en.md](05-capacitors-and-brazil-sources.en.md)

Data da pesquisa: 05/12/2026. Rótulos: **VERIFICADO** = lido na página obtida; **NÃO VERIFICADO** = só trecho de busca (página não aberta, bloqueada, ou a página obtida não mostrou o fato); **AVALIAÇÃO** = raciocínio de engenharia do autor, não tirado de uma fonte.

## Resumo (pt-BR)

- As fotos permitem ler pouco: o capacitor principal é **Rubycon, 85 °C, 100 µF**, mas a tensão está escondida pela etiqueta "MODEL: PPQ-1003D"; os eletrolíticos pequenos do primário são 105 °C; os de saída estão ilegíveis (só o topo aparece). É preciso dessoldar/ler na bancada antes de comprar.
- Optoacopladores **U1 e U2** (DIP-4) e a referência **SHR1** (TO-92) existem na placa, mas a marcação não é legível nas fotos. U5 é um **LM358P**; o controlador é **FAN4803CP-2** (leitura clara).
- A folha de dados diz que os conectores são **JST VH (3,96 mm)**: CN1 = B3P-VH, carcaça VHR, terminal SVH-21T-P1.1. Não são Molex Mini-Fit Jr (o Mini-Fit fica no lado do equipamento, se existir).
- Regra de troca: mesma capacitância, tensão igual ou maior, 105 °C, série de baixa impedância com ESR e ripple iguais ou melhores, mesmo diâmetro e passo. Não usar polímero nas saídas sem medir a estabilidade.
- Dentro do Brasil, peças de marca com série declarada: **Mouser Brasil** (preço em USD, impostos cobrados na entrega) e **Ecotron (Santo André)**, que lista Rubycon ZLH em reais. Proesi, Baú da Eletrônica, Soldafria e Huinfinito vendem capacitor sem marca de primeira linha ou sem série declarada.
- Preços vistos em 05/12/2026: Rubycon 450TXW100 US$ 4,66 (Mouser); Rubycon 50ZLH470 R$ 48,30 (Ecotron); 100 µF/450 V "Huang" R$ 17,69 (Soldafria); 680 µF/16 V 105 °C R$ 2,25 (Proesi); LCR-T4 R$ 151,60 (Usinainfo).
- Não consegui confirmar em página aberta preço nacional de PC817 com faixa de CTR nem de TL431 em estoque; no Mouser há Sharp PC817X1/X2/X4 a US$ 0,69-0,83.
- Mercado Livre e Shopee anunciam "Rubycon ZLH", mas as páginas bloqueiam leitura automática e a autenticidade não pôde ser verificada.

---

## Parte A - O que realmente dá para ler nas fotos

Fotos usadas (todas da mesma unidade, serigrafia da placa `PPQ-1003-R4`, `2001-11-02`, carimbo de data `0309`):

- `/mnt/user-data/uploads/7b8ee6e0-image.png` (= `b8c71720-image.png`, miniatura `/home/claude/agents/fonte/t_7b8ee6e0.jpg`) - lado primário, oblíqua
- `/mnt/user-data/uploads/5d372f49-image.png` - close do capacitor principal e do FAN4803
- `/mnt/user-data/uploads/a80da3a3-image.jpg` (= `ffb179d0`) - placa inteira vista de cima
- `/mnt/user-data/uploads/eb455701-image.jpg` (= `ba75d96b`) - extremidade das saídas
- `/mnt/user-data/uploads/cf4e22b8-image.jpg` (= `ad16e932`), `dda84c05-image.jpg` (= `dd9762f9`), `f74454a2-image.jpg` (= `a25935f7`) - área de controle
- `/mnt/user-data/uploads/7920a25d-image.jpg` (= `2ac6c574`) e `/home/claude/agents/fonte/p1.jpg`, `p2.jpg`, `p3.jpg` - lado da solda (sem valores de componentes)

Todos os outros arquivos nas duas pastas mostram as placas lógicas do scanner, uma placa FireWire, chaves DIP, etiquetas ou páginas do manual, não a fonte.

Os diâmetros são estimativas grosseiras feitas em escala com o corpo DIP-8 na mesma foto (erro de pelo menos +/-2 mm; peças altas parecem maiores). Nada abaixo é chute: onde a impressão não é visível, a célula diz isso.

### Capacitores eletrolíticos

| Posição (serigrafia) | Valor | Tensão | Temp. | Marca / série | Diâmetro (est.) | Leitura |
|---|---|---|---|---|---|---|
| Principal, ao lado do indutor do PFC (a serigrafia ao lado parece `C5`) | 100 µF (M) | escondida pela etiqueta "MODEL: PPQ-1003D"; só aparece um "V" no final | 85 °C | Rubycon; letras da série cortadas (só o "E" da linha com 85 °C visível) | 22-25 mm | PARCIAL (marca, valor, temperatura CLAROS; tensão e série ILEGÍVEIS) |
| `C9`, ao lado do FAN4803 / D1 / R6 | ilegível | ilegível | "-40+105 °C" | ilegível | cerca de 5 mm | PARCIAL (só a temperatura) |
| Capacitor pequeno entre o FAN4803 e o dissipador do primário (a serigrafia perto parece `C14`) | a impressão parece "47 µF", mas um dígito ou vírgula inicial pode estar escondido | ilegível | "-40+105 °C" | ilegível | cerca de 6 mm | PARCIAL (não comprar com base nisto) |
| Capacitor pequeno perto de `ZD1` / `J22` | ilegível (só um fragmento "5") | ilegível | ilegível | ilegível | cerca de 6 mm | ILEGÍVEL |
| Dois capacitores pequenos lado a lado perto de `C48`, ao lado do SHR1 | ilegível | ilegível | ilegível | ilegível | cerca de 5 mm cada | ILEGÍVEL |
| Capacitor pequeno preto perto de `C21` / `D7` | ilegível | ilegível | ilegível | ilegível | cerca de 5 mm | ILEGÍVEL |
| Capacitor de capa azul/violeta ao lado dele | ilegível | ilegível | ilegível | ilegível (cor de capa diferente dos outros) | 8-10 mm | ILEGÍVEL |
| Capacitor pequeno cinza entre o capacitor principal e o indutor do PFC | ilegível | ilegível | ilegível | ilegível | cerca de 5 mm | ILEGÍVEL |
| Cinco capacitores na borda das saídas (atrás dos headers de saída e entre os dois toroides) | ilegível (só o topo; fragmentos "25", "4°") | ilegível | ilegível | capa preta, respiro em forma de K | 8-10 mm cada | ILEGÍVEL |
| Um capacitor no canto perto de `SVR1` / `R87` | ilegível | ilegível | ilegível | capa preta | cerca de 10 mm | ILEGÍVEL |
| Um capacitor pequeno perto de `LED1` | ilegível | ilegível | ilegível | ilegível | cerca de 5 mm | ILEGÍVEL |

Contagem: cerca de 15 eletrolíticos são visíveis de cima; confirmar na bancada, porque pode haver peças escondidas atrás dos dissipadores.

### Optoacopladores, referência, CIs, trimpots, conectores

| Item | Posição | O que é legível | Leitura |
|---|---|---|---|
| Optoacoplador | `U1` | DIP de 4 pinos, corpo escuro; marcação de cima ilegível | ILEGÍVEL (posição CLARA) |
| Optoacoplador | `U2` | DIP de 4 pinos, mesmo corpo do U1; marcação de cima ilegível | ILEGÍVEL (posição CLARA) |
| Referência shunt | `SHR1` (TO-92, perto de `C41`/`R58`) | serigrafia `SHR1` legível; face plana da peça não visível | PARCIAL (só a posição; tipo não lido) |
| Peças TO-92 | perto de `D21`/`D22`, e perto de `R37`/`R43` | nenhuma marcação visível; função desconhecida (pode ser transistor ou referência) | ILEGÍVEL |
| Amp-op | `U5` | "LM358P" (linha de data/lote acima parcialmente legível) | CLARO |
| Controlador PFC/PWM | DIP de 8 pinos perto de `C15`/`C16`/`C17` | logotipo Fairchild, "B26AD", "FAN4803", "CP2" | CLARO |
| Peça TO-126/TO-220 | `SCR1` | serigrafia `SCR1` legível; impressão do corpo só em fragmentos ("W 31") | PARCIAL |
| Trimpot | `SVR1` (canto perto de `ZD10`/`ZD12`, `LED1`) | branco, uma volta, ajuste por cima; valor não visível | PARCIAL (só a posição) |
| Trimpot | segundo, perto de `R83`/`R78` | mesmo tipo; sua serigrafia não é legível (presumivelmente SVR2) | PARCIAL |
| Conector AC | `CN1` | serigrafia "CN1", "AC/N", "AC/L"; header branco de 3 posições sem o pino central | CLARO |
| Conectores DC | borda das saídas | dois headers brancos com capa lado a lado (cerca de 8 + 5 pinos); designadores ilegíveis | PARCIAL |
| Fusível | perto de CN1 | "F 4A/250V" impresso na placa | PARCIAL |
| Capacitores de filme | perto do FAN4803 | "223J 100V" (verde), ".15 J 100" (caixa) | CLARO |
| Capacitor X | filtro de entrada | "MKP X2", linha do valor cortada | PARCIAL |
| Outras etiquetas | - | etiqueta do transformador "CA330?E902" (reescrita a caneta); indutor do PFC "12280V"; PCB "94V0"; adesivo escrito à mão "CI 8 pinos DIP FAN4803" | PARCIAL |

Conferência dos conectores com o datasheet (VERIFICADO, https://intertrafo.fi/wp-content/uploads/2019/06/PPQ-1003.pdf): CN1 é JST B3P-VH ou equivalente (pino 1 AC/L, pino 2 sem pino, pino 3 AC/N); o lado DC é um grupo de 5 pinos (pinos 1-3 V2, pino 4 V3, pino 5 V4) e um grupo de 8 pinos (pinos 1-3 V1, pinos 4-8 COM); carcaça do par JST VHR, terminal JST SVH-21T-P1.1. Isso confere com as fotos (header de 3 posições sem o pino do meio; 8 + 5 pinos). **Portanto a fonte usa JST VH, passo de 3,96 mm, não Molex Mini-Fit Jr.** Um plugue branco 2x4 estilo Mini-Fit Jr aparece na placa lógica do scanner (`/home/claude/agents/fonte/j18a.jpg`, posição `J18`), que é a outra ponta do chicote.

### O que fazer antes de encomendar

1. Descolar ou levantar a etiqueta do modelo no capacitor principal para ler a tensão e a série; medir diâmetro, altura e passo dos terminais.
2. Ler cada capacitor de saída pela lateral (valor, tensão, série, tamanho) e anotar em que trilho cada um está.
3. Ler U1/U2 (fabricante, tipo, letra da faixa de CTR) e o SHR1 com lupa.

---

## Parte B - Orientação de recap para uma fonte PFC + PWM

Fatos desta fonte que orientam a escolha (VERIFICADO, mesma URL de datasheet acima): estágio PFC a 67 kHz e estágio PWM a 134 kHz; limite de ripple e ruído de 100 mVp-p em 3,3 V e 5 V, 150 mVp-p em 12 V e 24 V; hold-up de 18 ms em plena carga; ambiente de trabalho de -10 a +60 °C com derating por convecção até 50 % de carga a 60 °C; tamanho total 177,8 x 107,95 x 40 mm, então a altura dos capacitores é bem limitada.

### Regras gerais

- Casar capacitância, tensão nominal, ESR, temperatura/vida útil e tamanho físico, não só capacitância e tensão; testar com carga depois. VERIFICADO (resumo da página obtida), https://www.coreviacap.com/posts/atx-power-supply-recap-match-output-capacitor-esr
- A própria página de produto de um distribuidor brasileiro dá a mesma regra para fontes chaveadas: manter a série de baixa ESR e 105 °C onde o original tinha; uma tensão nominal maior é aceitável se a capacitância e o encaixe forem mantidos, uma menor não. VERIFICADO, https://www.ecotroncomponentes.com.br/componentes-eletronicos/capacitores/capacitor-eletrolitico-470uf-50v-radial-12-5x20mm-105-c-50zlh470mefc12-5x20-rubycon
- Eletrolíticos são o item de falha dominante em fontes chaveadas. VERIFICADO (resumo), https://audioxpress.com/article/repairing-switching-mode-power-supplies . Peças ao lado de componentes quentes envelhecem mais rápido. NÃO VERIFICADO (trecho), https://www.eevblog.com/forum/repair/why-smps-takes-20-minutes-to-power-up/
- Testar antes de trocar tudo é uma alternativa defensável; algumas peças de décadas ainda medem bem. VERIFICADO (resumo), https://www.eevblog.com/forum/repair/power-supply-recap-electrolytics-vs-polymer/ . AVALIAÇÃO: com código de data de 2003 e um capacitor principal de 85 °C, um recap completo como planejado é razoável.

### (1) Capacitor principal no barramento do PFC

- AVALIAÇÃO: um barramento de PFC boost normalmente fica perto de 380-400 V, então o original é de 400 V ou 450 V; isso deve ser lido, não presumido. Usar 450 V se o diâmetro e a altura permitirem, e passar de 85 °C para 105 °C.
- Candidatos reais em estoque (VERIFICADO na listagem do Mouser Brasil, 05/12/2026, https://br.mouser.com/c/passive-components/capacitors/aluminum-electrolytic-capacitors/aluminum-electrolytic-capacitors-radial-leaded/?capacitance=100%20uF&voltage%20rating%20dc=450%20VDC&maximum%20operating%20temperature=%2B%20105%20C ), todos 100 µF 450 V 105 °C, passo de 7,5 mm:

| Peça | Tamanho | Vida | Ripple | Preço (qtd. 1) | Estoque |
|---|---|---|---|---|---|
| Rubycon 450TXW100MEFR18X35 (TXW) | 18 x 35 mm | 12.000 h | 740 mA | US$ 4,66 | 1.809 |
| Rubycon 450QXW100MEFR16X35 (QXW) | 16 x 35 mm | 2.000 h | 730 mA | US$ 4,83 | 161 |
| Nichicon UTF2W101MND (UTF) | 18 x 31,5 mm | 5.000 h | 1,16 A | US$ 4,88 | 569 |
| Chemi-Con EKXJ451ELL101ML50S (KXJ) | 16 x 50 mm | 12.000 h | 855 mA | US$ 6,34 | 398 |
| KEMET ESU107M450AN9AA (ESU) | 18 x 50 mm | 12.000 h | 1,56 A | US$ 4,83 | 2.798 |

- AVALIAÇÃO: a foto sugere que o capacitor original é mais largo que 18 mm (22-25 mm, possivelmente snap-in ou passo de 10 mm). Uma peça de 18 mm com passo de 7,5 mm só cabe se a placa tiver os furos alternativos; medir o passo primeiro. A altura total de 40 mm da fonte descarta as peças de 50 mm de comprimento, a menos que montadas deitadas. Num estágio PFC o capacitor principal conduz tanto o ripple de 100/120 Hz quanto o da frequência de chaveamento, então preferir a maior especificação de ripple para o mesmo tamanho.

### (2) Filtros das saídas de baixa tensão

- As famílias pedidas são todas do tipo longa vida, baixa impedância, 105 °C: Rubycon ZLH/ZLJ/YXF/YXJ, Nichicon PW/HE/PM/UHW, Panasonic FR/FM/FC/FS, Chemi-Con KY/KZE/KZH. AVALIAÇÃO: para um projeto de 2001, os equivalentes mais próximos em termos de ESR são as classes de "baixa impedância" (Rubycon ZLH/YXJ, Nichicon PW/HE, Panasonic FR/FM/FC, Chemi-Con KY/KZE), não as classes de ESR ultrabaixa de placa-mãe (KZG, Rubycon MCZ, Nichicon HN/HZ) e não polímeros.
- Exemplo dos dados a comparar: o Rubycon 50ZLH470MEFC12.5X20 é listado com ESR de 27 mOhm, ripple de 2,05 A, 10.000 h, 12,5 x 20 mm, passo de 5 mm. VERIFICADO, URL da Ecotron acima.
- Rubycon ZLH tem estoque no Mouser Brasil, por exemplo 35ZLH470MEFC10X16 a US$ 0,82 (12.723 em estoque), 35ZLH2200MEFC16X25 a US$ 2,34, 50ZLH100MEFC8X11.5 a US$ 0,48. VERIFICADO 05/12/2026, https://br.mouser.com/pt/c/passive-components/capacitors/aluminum-electrolytic-capacitors/aluminum-electrolytic-capacitors-radial-leaded/?m=Rubycon&series=ZLH
- Regras de equivalência (AVALIAÇÃO):
  - ESR/impedância a 100 kHz: igual à série original ou menor até cerca de duas vezes; evitar ir uma ordem de grandeza abaixo.
  - Corrente de ripple a 100 kHz e 105 °C: igual ou maior que a da peça original, por capacitor. Com chaveamento de 134 kHz, a especificação de 100 kHz se aplica diretamente.
  - Tensão: igual ou um degrau acima (por exemplo, 6,3 V para 10 V no 3,3 V, 10 V para 16 V no 5 V, 16 V para 25 V no 12 V, 35 V para 50 V no 24 V). Uma tensão muito maior no mesmo tamanho de capacitor geralmente significa ESR maior e especificação de ripple menor, então conferir a tabela em vez de presumir que "mais volts é melhor".
  - Tamanho: mesmo diâmetro e passo dos terminais (passo de 5 mm para capacitores de 10-12,5 mm, 3,5 mm para 8 mm, 2/2,5 mm para 5-6,3 mm); a altura precisa caber no envelope de 40 mm e passar pelas aletas dos dissipadores.
  - Grupos em paralelo num mesmo trilho: trocar todos os capacitores do grupo pelo mesmo part number, para que a corrente de ripple se divida por igual.
- Outras marcas citadas no pedido (Samwha, Elite, CapXon) não foram encontradas com série declarada em nenhuma loja brasileira consultada; tratar peças genéricas "low ESR 105 °C" como de ESR desconhecida até medir.

### (3) Capacitores de VCC do controlador e de partida

- Sintoma típico de um pequeno eletrolítico do primário desgastado: a fonte parte sem carga mas não com carga, ou não parte; a peça geralmente é um capacitor muito pequeno de 25-50 V perto do chip PWM. NÃO VERIFICADO (trecho de busca do artigo, ausente no resumo obtido), https://audioxpress.com/article/repairing-switching-mode-power-supplies
- O capacitor principal da rede raramente é a peça com defeito, segundo o mesmo artigo. NÃO VERIFICADO (trecho de busca), mesma URL.
- AVALIAÇÃO sobre por que eles falham primeiro: são pequenos (pouco eletrólito a perder), ficam ao lado do controlador, dos resistores de partida e do dissipador, e conduzem a corrente pulsada de acionamento de portão do CI. O aumento da ESR deles deixa o controlador sem energia durante a partida, gerando hiccup ou partida lenta.
- AVALIAÇÃO sobre a substituição: usar uma peça de 105 °C, longa vida, baixa impedância, do mesmo valor (Rubycon YXJ/ZLH, Nichicon PW/HE, Panasonic FR/FC, Chemi-Con KY), com tensão nominal igual ou maior que a original, e acrescentar um capacitor de filme ou cerâmico X7R de 100 nF diretamente nos pinos de alimentação do CI, se não houver; o pequeno capacitor em paralelo conduz as bordas rápidas de corrente e continua funcionando quando o eletrolítico envelhece. Não aumentar muito a capacitância do VCC: o tempo de partida e o ritmo do hiccup dependem dela. Nesta placa, C9 e os capacitores vizinhos de 105 °C em torno do FAN4803 são as peças em questão (valores ainda não lidos).

### Capacitores de polímero e estabilidade da malha

- Fontes chaveadas mais antigas podem depender da ESR do capacitor de saída para a estabilidade da malha, e substitutos de polímero podem introduzir oscilação onde o projeto não os previa. VERIFICADO (resumo), https://www.eevblog.com/forum/repair/power-supply-recap-electrolytics-vs-polymer/
- Uma nota de reparo de um fabricante de capacitores dá o mesmo conselho: não substituir por polímero sólido a menos que a especificação de ESR seja equivalente. VERIFICADO (resumo), https://www.coreviacap.com/posts/atx-power-supply-recap-match-output-capacitor-esr
- O guia de substituição da TDK alerta que uma ESR muito baixa pode deixar a compensação de fase insuficiente e causar oscilação anormal em conversores projetados em torno de eletrolíticos de alumínio. NÃO VERIFICADO (trecho de busca), https://product.tdk.com/en/techlibrary/solutionguide/mlcc_replace-guide.html
- A nota de aplicação Würth ANP117 trata do efeito do capacitor de saída na malha de realimentação. NÃO VERIFICADO (só o título), https://www.we-online.com/components/media/o799539v410%20ANP117a_EN.pdf
- AVALIAÇÃO: esta fonte regula por uma referência tipo TL431 e optoacoplador com rede de compensação fixa; o zero de ESR dos eletrolíticos de saída faz parte dessa malha. Manter tipos de alumínio úmido de baixa impedância nas saídas. Se algum dia testar polímeros, verificar a resposta a degrau de carga no osciloscópio antes de usar.

### Falsificações

- Falsificações costumam trazer especificações falsas (capacitância exagerada, classe de temperatura errada) e copiam Chemi-Con, Nichicon e Rubycon com pequenas diferenças visuais; aparecem principalmente em produtos comprados em marketplaces ou diretamente da China. VERIFICADO (resumo), https://www.badcaps.net/forum/general-topics/general-capacitor-questions-issues/27900-fake-counterfeit-capacitors
- Um tamanho de capacitor que não existe no datasheet do fabricante para aquele part number é sinal de alerta, e o conselho do tópico é comprar de vendedores autorizados. VERIFICADO (resumo), https://www.eevblog.com/forum/chat/rubycon-bxc-series-from-regional-distributor-genuine-or-fake/
- Outros indícios de trechos de fórum: Rubycons falsos podem ter o respiro certo, mas a vedação de baixo errada ou a impressão levemente alterada; impressão que sai com álcool e capa solta são comuns. NÃO VERIFICADO (trechos), URL do badcaps acima e https://www.diyaudio.com/community/threads/how-can-i-spot-a-fake-nichicon-capacitor.264759/
- Verificações práticas (AVALIAÇÃO): comparar diâmetro x comprimento e passo dos terminais com a tabela do datasheet para aquele valor exato; verificar se o código da série e o código de lote estão impressos; pesar contra uma peça sabidamente boa; medir capacitância e ESR a 100 kHz contra o limite do datasheet; desconfiar de qualquer anúncio que cite uma marca, mas nenhuma série e nenhum part number completo.

---

## Parte C - Onde comprar no Brasil (preços vistos em 05/12/2026)

Não há conversão de moeda; preços em USD são antes do frete e das taxas de importação brasileiras.

### Distribuidores de catálogo

| Fornecedor | Séries de baixa ESR de marca genuína? | Como chega ao Brasil | Situação |
|---|---|---|---|
| **Mouser Brasil** https://br.mouser.com | Sim: Rubycon ZLH/TXW/QXW, Nichicon UTF, Chemi-Con KXJ/KXN, KEMET, Sharp PC817X listados com estoque | Preços em USD, condição FCA no ponto de embarque; impostos de importação, taxas aduaneiras e contribuições são cobrados na entrega; sem valor mínimo de pedido; escritório local em Florianópolis (0800-892-2210) | VERIFICADO, https://br.mouser.com/pt/customer-resource-center/ e https://br.mouser.com/pt/new-customers/ |
| Frete do Mouser | Fixo de US$ 35 via FedEx/DHL/UPS para qualquer lugar do Brasil | - | NÃO VERIFICADO (trecho; a página obtida não mostrou), https://br.mouser.com/pt/localoffice-br/ |
| **DigiKey** https://www.digikey.com.br | Distribuidor autorizado (estoque não verificado nesta sessão) | Frete pré-pago UPS/FedEx/DHL enviado em CPT: impostos e taxas aduaneiras são responsabilidade do comprador; a página não mostra opção DDP para o Brasil | VERIFICADO, https://www.digikey.com.br/pt/help-support/delivery-information/incoterms |
| **Newark (grupo Farnell)** https://www.newark.com/pt-BR/brasil | Autorizado; peças Panasonic FR têm páginas em pt-BR (por exemplo EEU-FR1H4R7, trecho NÃO VERIFICADO https://www.newark.com/pt-BR/panasonic/eeu-fr1h4r7/aluminium-electrolytic-capacitor/dp/46W1692 ) | Pessoas físicas compram no site (limite de US$ 3.000); DHL fixo de US$ 40; o site não calcula impostos; a página afirma imposto de importação de 60 % sobre mercadoria mais frete e ICMS de cerca de 18 %, cobrados pela transportadora; CPF necessário no endereço; empresas compram pelo representante LATeRe | VERIFICADO, https://www.newark.com/pt-BR/brasil |
| RS | Não verificado: nenhuma loja brasileira foi encontrada nesta sessão | - | não pesquisado |

AVALIAÇÃO: Mouser, DigiKey e Newark enviam do exterior, então só atendem ao critério "comprar dentro do Brasil" no sentido de uma loja brasileira com entrega na porta e impostos cobrados pelo courier. Os percentuais de imposto acima são declaração da própria Newark, não conferidos com as regras aduaneiras atuais. Para um punhado de capacitores o frete fixo domina o custo, então um único pedido consolidado (capacitores, optoacopladores, TL431, peças JST VH) é a abordagem sensata.

### Lojas nacionais

| Loja | O que foi visto | Marca declarada? | Situação |
|---|---|---|---|
| **Ecotron Componentes** (Santo André, SP) | Rubycon 50ZLH470MEFC12.5X20, 470 µF 50 V, R$ 48,30, 89 disponíveis; a página afirma produto original de distribuidor autorizado, com nota fiscal | Sim, part number Rubycon completo e dados da ZLH | VERIFICADO, https://www.ecotroncomponentes.com.br/componentes-eletronicos/capacitores/capacitor-eletrolitico-470uf-50v-radial-12-5x20mm-105-c-50zlh470mefc12-5x20-rubycon |
| Ecotron, alternativa para o principal | Epcos B43845-A9227-M snap-in 220 µF 400 V 26 x 40 mm, R$ 13,90 (mostrado como produto relacionado) | Sim (Epcos) | VERIFICADO na mesma página; valor e tamanho errados para esta placa, listado só como evidência do tipo de estoque |
| **Soldafria** | 100 µF x 450 V, 22 x 40 mm, R$ 17,69, estoque 15, marca "Huang"; sem dados de temperatura, série ou ripple | Marca genérica | VERIFICADO, https://www.soldafria.com.br/capacitor-eletrolitico-100uf-x-450v |
| **Proesi** | "Low ESR" 680 µF / 16 V 105 °C radial, R$ 2,25, 291 em estoque; fabricante e série não informados | Não | VERIFICADO, https://www.proesi.com.br/capacitor-eletrolitico-low-esr-680uf-16v-radial-105-c |
| **Baú da Eletrônica** | 470 µF / 25 V (105 °C na URL), R$ 0,55 (R$ 0,50 no Pix), campo de marca "Importado" | Não | VERIFICADO, https://www.baudaeletronica.com.br/produto/capacitor-eletrolitico-470uf-25v-105c.html |
| **Huinfinito** | A categoria lista só nome, valor e preço (por exemplo 47 µF/400 V R$ 3,68; 680 µF/400 V R$ 44,99); nenhum 100 µF 400/450 V na primeira página | Não | VERIFICADO, https://www.huinfinito.com.br/13-capacitor-eletrolitico |
| Achei Componentes | Kit de 500 Rubycon 25ZLH150MEFC 150 µF 25 V 6 x 11 mm, R$ 160,00 | Diz ser Rubycon ZLH | NÃO VERIFICADO (trecho), https://www.acheicomponentes.com.br/capacitores/kit-500-pecas-capacitor-eletrolitico-150uf-150mf-25v-105-c-6x11mm-25zlh150mefc-rubycon |
| Power Circuit | "Low ESR" 100 µF/25 V 5 x 11 mm 105 °C, caixa de 2000 R$ 313,60, código de marca JWCO | Genérico | NÃO VERIFICADO (trecho), https://www.powercircuit.com.br/capacitor-eletrolitico-low-esr-100uf-25v-5x11mm-105c-p254mm-fitado-jwco |
| Mercado Livre | Anúncio "30x 680 µF/25 V 105 °C 10x16 mm Rubycon ... ZLH", cerca de R$ 45; anúncio "10x 1000 µF 6.3 V 8x12 NCC KZG" | Só alegação; página bloqueada para leitura automática, autenticidade não verificável | NÃO VERIFICADO (trechos), https://www.mercadolivre.com.br/30x-capacitor-eletrolitico-680uf25v-105-10x16mm-rubycon/up/MLBU3291709137 e https://www.mercadolivre.com.br/10x-capacitor-eletrolitico-1000uf-63v-8x12mm-ncc-kzg/up/MLBU5306294627 |
| Mult Comercial, Eletrogate, Curto Circuito, lojas da Santa Ifigênia | Buscas restritas ao site não retornaram anúncios de capacitor com marca/série declarada | - | não confirmado em nenhum sentido |

Conclusão para capacitores: só o Mouser Brasil (e, pela situação, DigiKey/Newark) e a Ecotron foram vistos oferecendo peças com part number completo do fabricante. Todas as lojas de hobby em geral consultadas vendem peças sem marca ou de marca própria, sem dados de ESR ou ripple; elas não servem para nada nesta placa, exceto, no máximo, posições não críticas depois de medidas. Kits "Rubycon/NCC" de marketplace carregam o risco de falsificação descrito na Parte B (note que KZG é uma série de ESR ultrabaixa de placa-mãe e de qualquer forma não é uma escolha adequada aqui).

### Optoacopladores (classe PC817)

- O Mouser Brasil lista Sharp PC817X com part numbers por faixa de CTR em estoque: PC817X1NIP1B US$ 0,69 (337), PC817X2NIP1B US$ 0,73 (461), PC817X4NIP1B US$ 0,83 (5.822), PC817XNNIP1B US$ 0,72 (794). A página da listagem não mostrou encapsulamento nem faixa de CTR, então conferir a tabela de sufixos do datasheet antes de encomendar (é preciso DIP-4 de furo passante). VERIFICADO 05/12/2026, https://br.mouser.com/c/?q=PC817X
- Nacional: a busca da Soldafria por "pc817" informa 5 itens (3 em estoque), mas nomes e preços não estavam legíveis. VERIFICADO só a contagem, https://www.soldafria.com.br/index.php?route=product/search&search=pc817
- Achei Componentes "kit 10 PC817 DIP-4 Sharp" R$ 15,20; Shopee "PC817/EL817 Sharp" R$ 25,90; Comp do Som PC817/EL817 SMD a partir de R$ 1,83. NÃO VERIFICADO (trechos; nenhum informa faixa de CTR), por exemplo https://www.compdosom.com.br/pc817-el817-el817a-smd-optoacoplador-original/
- AVALIAÇÃO: instalar a mesma letra de faixa de CTR do original depois que U1/U2 forem lidos; uma faixa diferente muda o ganho da malha. Nenhum anúncio nacional com faixa declarada foi encontrado.

### TL431

- O Baú da Eletrônica tem uma página de TL431 (marca "Importado"), mas está sem estoque e não mostra preço. VERIFICADO, https://www.baudaeletronica.com.br/produto/regulador-de-tensao-ajustavel-tl431.html
- Nenhum outro preço nacional de TL431 foi confirmado. AVALIAÇÃO: encomendar um TL431 TI/onsemi/ST em TO-92 com o mesmo grau e pinagem do SHR1 no mesmo pedido Mouser/DigiKey; confirmar primeiro que o SHR1 é mesmo um TL431 (ele não foi lido).

### Conectores

- Necessários para a própria fonte: carcaças JST VH (3,96 mm) da classe VHR-3N, VHR-5N, VHR-8N e terminais SVH-21T-P1.1, conforme o datasheet (VERIFICADO, URL do datasheet na Parte A). Nenhum anúncio de loja brasileira de JST VH genuíno foi confirmado; kits "JST VH 3.96 mm" de marketplace aparecem só em trechos. O menu da Soldafria mostra itens tipo Molex KK (5045/5051), que são outra família. VERIFICADO (só o menu), https://www.soldafria.com.br/index.php?route=product/search&search=conector%20VH%203.96
- Mini-Fit Jr (4,2 mm) para o lado do equipamento: a Eletrodex lista um terminal fêmea "5556T" para Mini-Fit 4,2 mm a R$ 0,25 (8.313 em estoque), um terminal macho a R$ 0,30 e carcaças fêmea MFAM-02 a MFAM-20 a partir de R$ 0,65; nenhum fabricante é citado, então tratá-los como compatíveis. VERIFICADO, https://www.eletrodex.net/terminais/terminal-femea-5556t-para-conector-mini-fit-4-2mm . Molex 5557/5556 genuínos são vendidos pelo Mouser (trecho NÃO VERIFICADO).

### Medidor de ESR

- Usinainfo: testador de componentes LCR-T4 com caixa, R$ 151,60 no Pix (R$ 159,58 no cartão), últimas 2 unidades; a página não dá faixa de ESR nem menciona uso no circuito. VERIFICADO, https://www.usinainfo.com.br/testadores-e-medidores-diversos/medidor-de-esr-testador-universal-de-componentes-eletronicos-lcr-t4-case-e-manual-5185.html
- Eletrogate: módulo LCR-T4, sem estoque, sem preço exibido. VERIFICADO, https://www.eletrogate.com/modulo-testador-de-componentes-medidor-esr-lcr-t4
- Medidores de ESR no circuito MESR-100 são vendidos no Mercado Livre. NÃO VERIFICADO (trecho, preço não lido), https://lista.mercadolivre.com.br/mesr-100-medidor-de-esr
- AVALIAÇÃO: a classe LCR-T4 lê ESR fora do circuito em baixa frequência e basta para separar bom de ruim; um medidor de 100 kHz como o MESR-100 é a ferramenta melhor para comparar com os valores de impedância do datasheet.

---

## Lacunas e cuidados

- Os valores dos capacitores de saída, a tensão do capacitor principal, o tipo dos optoacopladores e o tipo da referência **não** são conhecidos pelas fotos. Nenhuma lista de compras pode ser final antes de serem lidos na bancada.
- As páginas de fonte da Parte B foram lidas na maioria por resumos automáticos de página; as recomendações detalhadas de série são avaliação do autor e estão marcadas como tal.
- Não pesquisado ou não confirmado: RS, Mult Comercial, Curto Circuito, lojas da Santa Ifigênia, estoque e preços da DigiKey, preços nacionais de TL431 e de PC817 com faixa marcada, uma fonte brasileira de peças JST VH genuínas.
- Método: 25 buscas na web concluídas (uma outra busca falhou), cerca de 30 páginas obtidas.
