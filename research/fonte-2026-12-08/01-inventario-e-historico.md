# 01 — PPQ-1003D: inventário de componentes por bloco, histórico da unidade e o que falta trocar ou testar

Data: 8/dez/2026 (escrito na noite de 7→8). Só leitura de arquivos do repositório, das fotos e de páginas web. **Nada foi medido nem tocado na fonte nesta tarefa.**

Rótulos:
- **[fato, fonte/foto]**: lido numa foto, num documento ou num registro do projeto (fonte indicada).
- **[relato, fonte]**: alguém contou (fórum, Rafael por voz/mensagem). Não confirmado na nossa placa.
- **[dedução]**: raciocínio meu. Precisa ser conferido na bancada.

Base lida: `research/psu/` (README e relatórios 01 a 15), `docs/pt-BR/solucao-barata-fonte.md`, `research/equivalentes-erros/` (todos; os que tratam da fonte são o 02, o 03 e o 07), `design/psu-v2/` (README, 10, 12, 13), `docs/pt-BR/hp815mfp-registro-de-testes.md`, `docs/pt-BR/hp815mfp-firewire-alimentacao-2026-12-07.md`, `research/firewire-2026-12-08/06-camada-fisica-alimentacao.md`, `research/noite-2026-12-06/` (07, 08, 10, 11, 20, 23, 24, 43, 44, 45, 47), `hardware/inventario-placas.md`, `hardware/photos/psu-crops/`, as fotos da fonte em `/mnt/user-data/uploads/` (todas abertas de novo, inclusive as 57 enviadas depois do relatório 15), o log `4b331c81-boot3-fonte-oem-rafa.txt` e o manual de serviço Contex FSG/MTM/001 §3.3 e Fig. 3-1 (só citado, não copiado).

---

## AVISO DE SEGURANÇA (vale para toda instrução de bancada deste arquivo)

- **O lado primário da PPQ-1003D trabalha na tensão da rede e, depois do PFC, em cerca de 380–400 V CC.** O capacitor principal (Rubycon 100 µF) guarda essa tensão por minutos depois de tirar o plugue.
- Antes de pôr a mão ou a ponta na placa: **tirar o plugue da tomada** (não basta a chave da régua), esperar, **medir a tensão no capacitor principal com o multímetro em escala de 600–1000 V CC** e, se passar de ~5 V, **descarregar com um resistor de 2–10 kΩ / 5 W segurado por alicate isolado** (nunca com chave de fenda em curto). Medir de novo.
- **Nunca ligar o osciloscópio DSO152, o ESP32 ou a fonte ATX em ponto do primário** (tudo do lado do CN1, do FAN4803, do SCR1, do capacitor principal até o rasgo de isolação sob U1/U2). A garra de terra do osciloscópio liga o primário ao terra e pode explodir a ponta e a placa. Medição energizada no primário só com transformador isolador e quem souber usá-lo; o caminho seguro é injetar 15 V de uma fonte de bancada no VCC com a rede **desligada** (relatório `research/psu/13`).
- Tudo o que este arquivo pede como "medir energizado" é no **secundário** (saídas até 24 V), salvo aviso explícito.
- O CN1 é ligado direto à rede (o próprio manual Contex avisa isso, §3.3.1).

---

## Resumo

1. **Não existe esquema nem BOM da PPQ-1003D.** A lista abaixo junta três camadas: o que se lê nas nossas fotos, a descrição peça por peça de uma placa PPQ-1003-R4 num fórum romeno (elforum, 2011) e o diagrama de blocos da Mean Well. O total identificado com valor é pequeno; a maioria das linhas fica "desconhecido".
2. **Achado novo desta revisão [fato, foto `a80da3a3`]:** ao lado do capacitor principal há um **resistor de potência de corpo cinza com faixas marrom-verde-laranja-dourado = 15 kΩ ±5 %**, colado a um **TO-220 isolado** (fora dos dissipadores). Isso bate com o "15 kΩ da rede retificada + 2SC4242 (TO-220)" do relato romeno. [dedução] É muito provavelmente o regulador de partida ativa da nossa unidade.
3. **[dedução]** O capacitor que o relatório 15 leu como "47 µF -40+105 °C" (ao lado de ZD1/J22, perto do FAN4803) é provavelmente o **4,7 µF/50 V** do relato romeno (a vírgula pode estar na parte curva escondida). O capacitor de **capa azul** colado ao TO-220 de partida é candidato ao **reservatório de VCC (470 µF/25 V no relato)**. C9 e C21 são candidatos aos **dois de 1 µF/50 V**.
4. **As fotos da fonte foram enviadas em 2 e 4/dez/2026 (a data de captura não está registrada); o recap foi antes de jan/2026.** [dedução, a confirmar com o Rafael] Se foram tiradas agora, mostram o estado pós-recap. O capacitor principal (Rubycon **85 °C**, uso geral) quase certamente é **original**: quem faz recap troca por 105 °C. Os capacitores de saída têm topo prateado com alívio em "K" e capas pretas iguais entre si: podem ser novos ou originais; a foto não decide. O de capa azul destoa de todos.
5. **Ninguém sabe o que o técnico trocou.** Há sinais de pelo menos uma oficina: adesivo "LIGA FONTE" no lado da solda, etiqueta "CI 8 pinos DIP FAN4803" no dissipador, adesivo "9400" no indutor do PFC, rabisco na etiqueta do transformador e soldas refeitas com fluxo queimado, inclusive nas 8 ilhas de um DIP-8 (provavelmente o FAN4803). [dedução] O FAN4803 pode ter sido trocado; se foi comprado em marketplace, pode ser falsificado (relato polonês de 2026).
6. **Nada da fonte foi testado componente a componente por nós.** Medido só nas saídas, com multímetro: partida boa 3,23 / 5,03 / 5,27 / 12,19 V na placa principal; falha com +5 = 4,95 V; IMDB 3,17–3,35 V e 5,17–5,32 V; 1 a 4 tentativas por partida em 7/dez. **Ripple, rampa de subida, VCC do FAN4803 e o +3 numa partida falha nunca foram medidos.**
7. A lista do que ainda não foi trocado nem testado está na seção 5; as perguntas ao Rafael, na seção 6; as fotos que faltam, na seção 7.
8. **Ação mais importante:** perguntar ao Rafael (e ao técnico) **quais peças foram trocadas, com nota ou foto**, e tirar as fotos da seção 7 com a fonte fora do scanner, antes de comprar qualquer peça. Sem isso, um novo recap pode repetir o anterior e deixar de fora justamente a partida (15 kΩ, TO-220, zener, 1 µF/4,7 µF/470 µF).

---

## 1. Identidade da unidade

| Item | Valor | Rótulo |
|---|---|---|
| Modelo (etiqueta no capacitor principal) | MODEL: PPQ-1003D; entrada 100–240 VCA 1,65 A; V1 +3,3 V 10 A, V2 +5 V 10 A, V3 +12 V 2,0 A, V4 +24 V 0,3 A | [fato, foto `5d372f49`, `7b8ee6e0`; relatório 15 §A.1] |
| Placa | Serigrafia `PPQ-1003-R4`, `2001-11-02`, carimbo `0309`, `HZ`, `94V0`, nome do projetista na borda | [fato, foto `a80da3a3`] |
| Ano provável | 2003 (carimbo 0309) | [dedução] |
| Número HP | Q1278-60072 (conjunto com chave e cabo); a placa R4 também aparece como Q1277-60090 em anúncios | [fato/relato, `research/psu/04`, `research/equivalentes-erros/02`, `03`] |
| Controlador | Fairchild FAN4803 **CP2** (lote B26AD), DIP-8, soldado direto | [fato, foto `a25935f7`, `5d372f49`] |
| Frequências | PFC 67 kHz, PWM 134 kHz (versão -2); a -1 não serve | [fato, `research/psu/02`] |
| Saídas exigidas pelo scanner | 3,3 V ±0,1 (CN3 6-8); 5,3 V +0/−0,1 (CN2 3-5); 12 V +1/−0 (CN2 2); 24 V ±1 (CN2 1); terra CN3 1-5; ajustes SVR1 (5,3 V) e SVR2 (3,3 V); F1 F4A | [fato, manual Contex FSG/MTM/001 §3.3.2–3.3.4 e Fig. 3-1] |
| Especificação Mean Well | Carga mínima 2 A no 5 V e 0,2 A no 12 V; OVP 3,6–4,3 V (3,3 V) e 5,75–6,75 V (5 V) com trava até tirar da rede; ajuste 3,14–3,63 V e 4,75–5,5 V; ripple 100 mVpp (3,3/5 V); subida 50 ms, setup 800 ms | [fato, `research/psu/01`] |

---

## 2. Histórico da unidade (linha do tempo)

| Quando | O que | Rótulo |
|---|---|---|
| 2001-11 | Layout R4 da placa | [fato, serigrafia] |
| 2003 (sem. 09) | Fabricação provável da placa | [dedução, carimbo 0309] |
| Desconhecido | Passagem por oficina: adesivo "LIGA FONTE" com grade de datas no lado da solda; etiqueta manuscrita "CI 8 pinos DIP FAN4803" (com palavra riscada) no dissipador do secundário; adesivo "9400" no indutor do PFC; rabisco a caneta na etiqueta do transformador (`CA3305?902`) | [fato, fotos `a80da3a3`, `ba75d96b`, `2ac6c574`; relatório 15 §A.6] |
| Desconhecido | Soldas refeitas à mão com fluxo queimado: 8 ilhas de DIP-8, pelo menos 4 soldas grandes de 2 terminais, uma fileira junto ao conector de saída, grupos num canto | [fato, crop `solder-side_reworked-joints-burnt-flux_spark-gap.jpg`] |
| Nov/2024 | Post do dono: 3,3 V = 2,9 V e 5 V = 5,5 V **antes** do ajuste (ponto de medição não informado). 2,9 V fica abaixo da faixa de ajuste (3,14 V): não é só trimpot | [relato, `research/psu/11` §A2; `research/equivalentes-erros/README`] |
| Até jan/2026 | Fonte "revisada e recapeada por profissional"; placa de interface trocada; scanner continua exigindo replugar o conector na SUC. **Não se diz quais capacitores** | [relato do dono, `research/psu/11` §A3; registro de testes linha 16: "recap parcial"] |
| 4–5/dez/2026 | Partida boa: 12V_CAM 12,19; 5V_CAM 5,27; +3 3,23; +5 5,03 V. Partida falha: +5 = 4,95 V. ATX: parte de primeira (5V_CAM 4,98; +5 4,65; +3 3,16 V). Trimpot testado n=1, inconclusivo | [fato, registro de testes linhas 1–4] |
| 5–6/dez | A ATX alimentou os **mesmos plugues do chicote**: o J18 era o mesmo nos dois casos. A diferença fica na PPQ (forma da subida ou CN2/CN3) ou na reação da placa | [relato do Rafael, registro de testes] |
| 7/dez | Partidas com a PPQ precisaram de 1, 2, 3 e 4 tentativas; com a PPQ, o 5,3 V das câmeras fica em 5,25–5,35 V (com a ATX ~4,9 V). Boot 3 com a PPQ igual ao boot com ATX (erros de câmera/FPGA por outra causa) | [fato, registro de testes 7/dez; log `4b331c81-boot3-fonte-oem-rafa.txt`] |
| 7/dez, 17h05–17h10 | IMDB do Rafael com a PPQ: +3,3V_A1 3,17–3,30 V e +5,0V_D1 5,17–5,30 V antes de parafusar; depois de parafusar/aterrar 3,20–3,35 V e 5,32 V; R34 5,35 V | [fato, registro de testes] |
| 7/dez | Foto `7a04b9bd`: a PPQ continua montada no chassi; os plugues do chicote (carcaças VHR brancas) estão fora dela e recebem fios da ATX por pinos tipo Dupont enfiados nas carcaças; conversor 12→24 V ao lado | [fato, foto] |

[dedução] Não se sabe se a oficina do adesivo "LIGA FONTE" é a mesma do recap de 2026. Se forem duas oficinas, houve dois retrabalhos.

---

## 3. Fontes de cada informação de componente

- **F (foto):** fotos da nossa unidade, enviadas em 2 e 4/dez/2026 (e `7a04b9bd` em 7/dez); [dedução] provavelmente tiradas depois do recap, a confirmar (pergunta 9). `a80da3a3` (TOP), `ba75d96b` (OUT), `dd9762f9` (CTRL-1), `ad16e932` (CTRL-2), `a25935f7` (CTRL-3), `7b8ee6e0` (PRI), `5d372f49` (BULK), `2ac6c574` (SOLDER), `7a04b9bd` (no chassi, 7/dez). Recortes em `hardware/photos/psu-crops/`.
- **R (relato romeno):** elforum.info, tópico "FAN4803 (ML4803)", usuário Cat6, 2011, placa PPQ-1003-R4/PPQ-1003D (https://www.elforum.info/topic/33851-fan4803-ml4803/). Unidade de outra pessoa, nunca consertada; designadores dele em parte são do datasheet do FAN4803.
- **M (Mean Well):** diagrama de blocos do datasheet (partida ativa, mag-amp no 3,3 V, dois optoacopladores: realimentação e OVP) — `research/psu/01`.
- **D (dedução):** topologia e posição na placa.

Estado usado nas tabelas:
- **orig?** = aparência de original (sem prova).
- **troc?** = sinal de troca (cor diferente, solda refeita), sem prova.
- **desc.** = desconhecido (não lido / não se sabe se foi trocado).
- **susp.** = suspeito para o sintoma, por relato ou dedução.
- **Teste:** "nunca" quando nenhuma medição da peça foi feita por nós. **Nenhuma peça da fonte foi testada isoladamente até hoje.**

---

## 4. Inventário por bloco

### 4.1 Entrada CA e filtro de EMI (primário, tensão de rede)

| Ref. | Valor / peça | Função | Origem do dado | Estado | Teste |
|---|---|---|---|---|---|
| CN1 | JST B3P-VH, `AC/N`, `AC/L` | Entrada CA | F + M | orig? | nunca |
| F1 | Fusível de cartucho, serigrafia `F 4A/250V`; manual: F4A IEC 127-2/2 | Proteção | F + manual §3.3.4 | desc. (impressão do corpo não vista) | nunca (continuidade com rede desligada) |
| RTH1 | Disco verde encapsulado, sem marca visível | NTC limitador de corrente de partida | F | desc. | nunca. [dedução] não explica o sintoma "parte replugando o J18" |
| CX (sem ref. lida) | Filme MKP **X2**, código climático `.../56/B`; valor cortado | Filtro EMI | F | orig? | nunca (capacitância) |
| Indutor de modo comum | Carretel seccionado, `12280V` + logotipo | Filtro EMI | F | orig? | nunca |
| Capacitores Y | Discos azuis (vários), um perto do CN1, um perto do indutor do PFC | Filtro EMI / ponte para o terra | F | orig? | nunca |
| ZD8 | Zener de vidro escuro, perto de CN1/C27/RTH1 | Grampo em nó de controle ou VCC (função incerta) | F | desc. | nunca. Medir Vz e fuga (§5) |
| Ponte retificadora | **Não identificada nas fotos** (provável sob o dissipador do primário ou um dos encapsulamentos ali) | Retificação | D | desc. | nunca |
| C27, C25 (refs. lidas perto do CN1) | Não lidos | Filtro / desacoplamento | F | desc. | nunca |
| Centelhador em dente de serra (lado da solda) | Trilha | Proteção de surto | F | orig | — |

### 4.2 PFC (boost, primário, até ~400 V)

| Ref. | Valor / peça | Função | Origem | Estado | Teste |
|---|---|---|---|---|---|
| Indutor do PFC | Núcleo EE, fita amarela, adesivo manuscrito `9400`; com enrolamento auxiliar | Indutor boost; o auxiliar alimenta o VCC do FAN4803 depois da partida | F + R + datasheet FAN4803 | orig? (adesivo de oficina) | nunca |
| MOSFET do PFC ("Q5" em R) | **2SK1940** (R) — no nosso dissipador do primário há 2 peças TO-220 com marcação virada | Chave do PFC | R + F (posição) | desc. | nunca |
| Diodo boost ("CR1" em R) | **Não identificado** (pode ser um dos TO-220/TO-247 do dissipador ou o TO-220 isolado — ver 4.8) | Retificador do boost | D | desc. | nunca |
| Capacitor principal ("C1" em R; `C5` impresso ao lado na nossa) | **Rubycon 100 µF (M), CE 85 °C**, disco branco "IMPACT"; tensão e série escondidas pela etiqueta; ~22–25 mm | Barramento do PFC | F | **orig? (85 °C de uso geral; recap normal poria 105 °C)** | nunca (capacitância/ESR a 120 Hz) |
| Resistores do divisor do barramento (VFB do PFC) e sensor de corrente | **Não identificados** | Malha do PFC / ISENSE | D | desc. | nunca. [relato, família CM6800] divisor sob cola condutiva foi culpado confirmado de partida intermitente (`research/psu/13`) |
| C16, C17, C18 | Filmes verdes encapsulados, sem impressão visível | Compensação do PFC / do controlador | F | orig? | nunca |
| Filme `223J 100V` (acima do FAN4803) | 22 nF | Temporização (RAMP/RT-CT) ou filtro | F | orig? | — (não envelhece de forma relevante) |
| 2 filmes creme (um em C15, um junto a C18/ZD8) | Um lido `.15J100` (0,15 µF 100 V) | Desacoplamento / compensação | F | orig? | — |

### 4.3 Controlador FAN4803 e PWM (primário)

| Ref. | Valor / peça | Função | Origem | Estado | Teste |
|---|---|---|---|---|---|
| (DIP-8 junto a C15–C18; ref. própria escondida) | **FAN4803CP2**, Fairchild, B26AD | PFC + PWM | F | **troc? (8 ilhas DIP refeitas + etiqueta "CI 8 pinos FAN4803")** | nunca. Sem energia: resistência pino 7–pino 2 (VCC–GND); muito baixa = CI morto [relato, `research/psu/12` §1.3] |
| MOSFET do PWM ("Q3" em R) | **2SK2850** (R), forward com uma chave | Chave principal | R + F (posição) | desc. | nunca |
| Transformador principal | Fita amarela, etiqueta `CA3305?902`, rabisco a caneta; R: primário 36 espiras ~0,6 Ω | Isolação / potência | F + R | orig? | nunca |
| Snubber/grampo do primário | R: resistor + diodo com 10 nF em paralelo. Nossa: **C11** (disco azul) com o **resistor grande R10** ao lado do transformador; laminado levemente escurecido em volta do R10 | Grampo da chave | F + R | desc. | nunca. Ver solda do R10 |
| D12, D14 | Axiais pretos maiores lado a lado | Retificadores (auxiliar ou snubber) | F | desc. | nunca (modo diodo) |
| D1, D3, D4, D5, D7, D13 | Axiais pequenos; D1/D3 entre o principal e C9 | Partida / VCC / bomba do auxiliar | F | desc. | nunca |
| Resistores do primário lidos | R3, R5, R6, R8, R11, R18, R19, R22, R27, R37, R43 (e "R4x") | Partida, VCC, portão, realimentação | F | desc. | nunca (fora do circuito, com rede desligada e principal descarregado) |
| Peça axial laranja ao lado de R37 | Cerâmico axial ou indutor | — | F | desc. | nunca |
| Mancha rosa/vermelha na borda entre C25/R37 e o texto de advertência | Causa desconhecida (tinta? corante?) | — | F | susp. leve | inspecionar com lupa |

### 4.4 Alimentação do VCC e partida ativa (primário) — **o bloco mais suspeito para "não parte"**

| Ref. | Valor / peça | Função | Origem | Estado | Teste |
|---|---|---|---|---|---|
| Resistor de potência cinza, ao lado do capacitor principal, perto da serigrafia D13/D15 (ref. própria não vista) | **15 kΩ ±5 % (marrom-verde-laranja-dourado)**, corpo de 2–3 W | Alimenta o coletor do regulador de partida a partir da rede retificada | **[fato, foto `a80da3a3`]** + R | orig? | nunca. Medir fora do circuito (deve dar 14,25–15,75 kΩ). [dedução] resistor de potência sob alta tensão por 20 anos tende a subir ou abrir |
| TO-220 isolado, colado a esse 15 kΩ e ao capacitor de capa azul | Marcação não visível; **candidato 2SC4242** (NPN 400 V, TO-220) | Regulador série de partida (seguidor de emissor, base no zener) | F (posição) + R + D | desc. | nunca. Fora do circuito: modo diodo B-E e B-C, fuga C-E. [relato, LPP-150] transistor equivalente achado em curto; resistor equivalente carbonizando a placa |
| Zener da base do 2SC4242 | R: **13,6 V**; na nossa, **não identificado** (candidatos: ZD1 ou ZD8, ou um zener perto do TO-220) | Fixa a tensão de partida (~13 V no VCC) | R + D | **susp.** | nunca. [dedução] com limiar do CI de até 12,5 V, a margem nominal é só ~0,5 V; zener baixo ou com fuga = partida aleatória |
| ZD1 | Zener de vidro com faixa vermelha, ao lado do capacitor de "47 µF", D13, R37, SCR1 | Grampo do VCC ou zener da partida | F | desc. | nunca. Medir Vz com 1–5 mA (§5) |
| Capacitor ao lado de ZD1/J22 (`C14` impresso perto) | Lido **"47µF" -40+105 °C** (pode haver vírgula escondida) | [dedução] provavelmente o **4,7 µF/50 V** do relato (soft-start do VEAO, desacoplamento do VCC ou filtro) | F + R + D | **desc./susp.** | nunca. ESR + capacitância fora do circuito |
| C9 (ao lado de D1, R6, C1 e do X2) | ~5 mm, só "-40+105 °C" lido; capa escura | [dedução] candidato a **1 µF/50 V** (bomba do auxiliar) ou desacoplamento do VCC | F + R + D | **desc./susp.** | nunca |
| C21 (ao lado de D7, junto ao indutor do PFC) | ~5 mm, ilegível | [dedução] candidato ao **segundo 1 µF/50 V** da bomba do auxiliar | F + R + D | **desc./susp.** | nunca |
| Capacitor de **capa azul/violeta** junto a C21/D5 e ao TO-220 de partida | ~8–10 mm, fragmentos "10" e "0", faixa clara; **destoa de todos** | [dedução] candidato ao **reservatório de VCC 470 µF/25 V** do relato (posição: logo depois do emissor do regulador) | F + R + D | **troc?** (cor diferente) | nunca |
| Capacitor pequeno no canto do primário, serigrafia `C2?` | ~5 mm, topo prateado com alívio em cruz | Auxiliar | F | desc. | nunca |
| Capacitor pequeno de topo cinza entre o principal e o indutor do PFC | Ilegível | Desconhecida | F | desc. | nunca |
| TO-92 perto de R37/R43 | Costas arredondadas, sem marca visível | Transistor de apoio (buffer do opto, desligamento) — função incerta | F | desc. | nunca |
| Diodos da bomba do auxiliar | Classe 1N4148 na referência; na nossa não identificados (D1/D3/D5/D7/D13 candidatos) | Retificam o enrolamento do indutor | D | desc. | nunca |
| Resistor série do VCC | R31 = 10 Ω na referência Fairchild; na nossa não identificado | Limita corrente no grampo interno | D | desc. | nunca |

Comparação útil [fato, `research/psu/12` §4]: a placa de avaliação da Fairchild (FEB107) usa **cerâmicos** de 1 µF onde a Mean Well usa eletrolíticos pequenos, e um reservatório de 1000 µF; a Mean Well escolheu peças que envelhecem.

### 4.5 Proteção de sobretensão (OVP) com trava

| Ref. | Valor / peça | Função | Origem | Estado | Teste |
|---|---|---|---|---|---|
| SCR1 | TO-92, marcação parcial `?T169D` / `W 31` → **BT169D** (400 V, IGT ≤ 200 µA) | Trava o controlador desligado até tirar da rede | F (parcial) + R | desc. | nunca. Sem energia: A-K não pode estar em curto; fora do circuito: teste com 9–12 V / 1 kΩ (relatório 15 §B.3) |
| Rede de portão do SCR1 (resistor G-K, capacitor de filtro) | **Não identificada** | Evita disparo por ruído | D | desc./susp. leve | nunca. [dedução] capacitor de portão seco = disparo espúrio |
| Optoacoplador de OVP (U1 ou U2) | DIP-4, marcação ilegível; R: **PC123S** | Leva o sinal de OVP ao primário | F + R | desc. | nunca |
| Zeners de OVP no secundário | R: **3,6 V** (no 3,3 V) e **5,4 V** (no 5 V). Nossa: **ZD7, ZD10** junto ao SVR1, e um zener perto de C48/R53/D18 | Limiar de OVP | F + R | desc. | nunca |
| [dedução] Peso no sintoma | Com OVP disparada a saída iria a zero e só voltaria tirando da rede; numa falha mediu-se +5 = 4,95 V e replugar o J18 recupera. **Improvável como causa**, mas não descartado (picos na subida não foram medidos) | — | — | — |

### 4.6 Secundário: retificadores e filtros de cada saída

| Ref. | Valor / peça | Função | Origem | Estado | Teste |
|---|---|---|---|---|---|
| Retificadores 3,3 V e 5 V | R: **2 × SBL3040PT** (Schottky duplo 30 A/40 V) no dissipador do secundário | Retificação | R + F (posição) | desc. | nunca |
| Retificador 12 V | R: **BYQ28X-200** | Retificação | R | desc. | nunca |
| Regulador 24 V | R: **AN7924** montado "invertido" (saída no terra, pino de terra no +24 V) | Gera 24 V | R | desc. | nunca. [dedução] medir 24 V com carga (driver do motor de passo) |
| Indutor de saída 3,3 V | Toroide de núcleo verde, poucas espiras grossas (perto do 2º trimpot e do CN3) | Filtro LC | F | orig? | — |
| Indutor acoplado 5/12/24 V | Toroide com fio vermelho, vários enrolamentos | Filtro LC acoplado | F | orig? | — |
| Bobina pequena entre os capacitores de saída | Ar/bastão | 2º estágio (pi) | F | orig? | — |
| 5 capacitores na borda de saída (4 atrás dos conectores, 1 entre os toroides) | ~10 mm, capa preta, topo prateado com alívio em "K"; fragmentos "40", "°C", "25", "2" | Filtros de saída 3,3 V / 5 V | F | **desc.** (podem ser do recap: topos limpos e iguais) | nunca. Ler marca/série/µF/V/código de data |
| 1 capacitor junto ao SVR1 | ~10 mm, capa preta, alívio em K | Filtro do 12 V ou 24 V | F | desc. | nunca |
| 1 capacitor pequeno entre os filmes azuis perto do LED1 | Ilegível | 24 V ou pós-filtro | F | desc. | nunca |
| 2 filmes/cerâmicos azuis grandes perto do LED1 | Sem impressão lida | Filtro / desacoplamento | F | orig? | — |
| Resistores de carga fixos | R: **27 Ω (3,3 V), 51 Ω (5 V), 270 Ω (12 V), 2–3 W** (~0,12 / 0,10 / 0,044 A) | Pré-carga interna (muito abaixo dos 2 A do 5 V) | R | **desc. (não localizados nas nossas fotos)** | nunca. Medir fora do circuito; ver solda (aquecem sempre) |
| LED1 | LED verde | Indicador de saída | F | orig? | — |
| CN2 / CN3 | JST B5P-VH (5 vias) e B8P-VH (8 vias) | Saídas | F + M + manual | **desc.** (os plugues receberam pinos Dupont da ATX, foto `7a04b9bd`) | nunca. Inspecionar terminais, folga e marcas de aquecimento |

### 4.7 Pós-regulador mag-amp do 3,3 V

| Ref. | Valor / peça | Função | Origem | Estado | Teste |
|---|---|---|---|---|---|
| L4 | Toroide pequeno encapsulado, ~10 espiras de fio grosso, composto branco na base, D24 ao lado | Reator saturável (mag-amp) | F + D | orig? | nunca (forma de onda depois do L4, no secundário) |
| SHR1 | TO-92, marcação não lida; R: **TL431** | Referência/erro do 3,3 V | F + R | desc. | nunca. Medir REF-anodo energizado: ~2,5 V = TL431; ~1,24 V = TLV431 (não são trocáveis) |
| PNP de reset | R: **2SA1020** (TO-92L); nossa: TO-92 perto de D21/D22/R77 | Corrente de reset do mag-amp | F (posição) + R | desc. | nunca |
| D21, D22 | Axiais pequenos | Diodos do circuito de reset | F | desc. | nunca |
| SVR2 (2º trimpot, perto de R78/R83/R82/C52) | Trimpot branco de uma volta, valor não lido | Ajuste do 3,3 V (Fig. 3-1 do manual) | F + manual | desc. | n=0 específico (o "teste do trimpot" de 4/dez foi n=1, inconclusivo, sem dizer qual) |
| R77, R78, R82, R83, C52 | Não lidos | Divisor e compensação do mag-amp | F | desc. | nunca. [relato, família] "resistor do regulador de 3,3 V" foi culpado confirmado num caso (`research/psu/13`) |
| C41, R58 (junto ao SHR1) | Não lidos | Compensação / divisor | F | desc. | nunca |

[dedução] O 2,9 V de 2024 e o mínimo de 3,17 V de 7/dez apontam para este bloco ou para falta de carga no 5 V (o mag-amp só subtrai tensão).

### 4.8 Realimentação principal (secundário → primário)

| Ref. | Valor / peça | Função | Origem | Estado | Teste |
|---|---|---|---|---|---|
| U5 | **LM358P** (Texas), DIP-8 | Amplificador de erro do 5 V (R: "6358" acionando o LED do opto) e/ou limite | F + R | orig? | nunca |
| Opto de realimentação (U1 ou U2) | DIP-4 sobre o rasgo de isolação, ilegível; R: **PC123S** | Leva o erro ao pino VDC do FAN4803 | F + R | desc. | nunca. CTR fora do circuito (5 mA no LED) |
| SVR1 | Trimpot branco, fenda em cruz | Ajuste do 5,3 V (manual §3.3.3, Fig. 3-1) | F + manual | desc. | n=1 inconclusivo (4/dez) |
| C33, C57, C48 e 2 eletrolíticos pequenos perto de C48/SHR1 | Filmes verdes / eletrolíticos ~5 mm com fragmentos "3", "0" | Compensação da malha, alimentação do amp-op, partida suave | F | **desc.** (os dois eletrolíticos parecem de topo prateado limpo; podem ser do recap) | nunca |
| R53, R57, R63, R64, R65, R66, R86 | Não lidos | Divisores e compensação | F | desc. | nunca |
| D18 | Axial pequeno | — | F | desc. | nunca |

### 4.9 Peças descritas no relato romeno ainda sem posição na nossa placa

Diodo boost; ponte retificadora; resistores do divisor do PFC e sensor de corrente (ILIMIT, pino 6); zener de 13,6 V da partida; resistores de carga 27/51/270 Ω; rede de portão do SCR1; os dois TO-220 do primário (qual é 2SK1940 e qual 2SK2850); as peças do dissipador do secundário (2 × SBL3040PT, BYQ28X-200, AN7924). Tudo isso pede foto com a placa fora do scanner e, no caso dos dissipadores, de lado ou desparafusado.

---

## 5. O que ainda NÃO foi trocado ou testado (lista exata)

Ponto de partida honesto: **não sabemos o que o técnico trocou** e **nenhuma peça foi testada por nós**. Então a lista é "tudo", ordenada por relevância para o sintoma. O que tem aparência de original nas fotos pós-recap está marcado **(foto: orig?)** — essas são as que com mais certeza *não* foram trocadas.

### 5.1 Com certeza não testado; provável que não tenha sido trocado
1. **Resistor de partida 15 kΩ** (cinza, junto ao principal) — (foto: orig?). Medir fora do circuito.
2. **TO-220 isolado (provável 2SC4242)** — (foto: orig?). Modo diodo e fuga C-E fora do circuito.
3. **Zener da partida (13,6 V no relato), ZD1 e ZD8** — vidro não é trocado em recap. Medir Vz e fuga (abaixo).
4. **Capacitor principal Rubycon 100 µF 85 °C** — (foto: orig?, 85 °C). Capacitância/ESR a 120 Hz.
5. **SCR1 (BT169D)** e sua rede de portão.
6. **Optoacopladores U1, U2** e **SHR1** — ninguém leu a marcação; recap não costuma trocá-los.
7. **U5 (LM358P)**.
8. **PNP do mag-amp (2SA1020 no relato), D21, D22, L4** e resistores R77/R78/R82/R83.
9. **Trimpots SVR1 e SVR2** (contato oxidado dá salto de leitura).
10. **Resistores de carga fixos (27/51/270 Ω)** e suas soldas.
11. **Retificadores de saída (SBL3040PT, BYQ28X-200) e AN7924** — fuga e queda direta.
12. **2SK1940, 2SK2850, diodo boost, ponte** — só se o primário mostrar defeito.
13. **Resistores do divisor do PFC** e sensor de corrente; procurar cola escura embaixo.
14. **Terminais dos conectores CN2/CN3 e das carcaças do chicote** (os do chicote receberam pinos Dupont).
15. **Soldas do resistor quente R10, dos TO-220, dos resistores de carga e do 15 kΩ**.

### 5.2 Talvez trocados no recap (só a nota do técnico ou o código de data decide)
16. **C9, C21, `C2?`, capacitor de "47 µF" (provável 4,7 µF), capacitor de capa azul** — os eletrolíticos pequenos do primário, os mais citados no relato romeno e no caso alemão (7 Ω e 20 Ω de ESR). Se o técnico fez só as saídas, **estes ficaram de fora**.
17. **5 capacitores de saída, o do SVR1, o do LED1 e os 2 perto de C48/SHR1**.
18. **FAN4803CP2** — as ilhas refeitas sugerem troca ou ressolda. Se foi troca, de onde veio o CI?

### 5.3 Medições que nunca foram feitas (todas no secundário, salvo aviso)
19. **+3 numa partida falha** (só o +5 = 4,95 V foi medido).
20. **Rampa de subida** de +5 e +3 desde a tomada (o DSO152 vai até 10 ms/div e não pega os ~800 ms de setup; usar o modo rolagem ou o ESP32 do `tools/esp32-monitor`).
21. **Ripple** de 3,3 V e 5,3 V no J18 e na saída da fonte (DSO152 em 1x, mola de terra; ver `research/firewire-2026-12-08/06` §8).
22. **Corrente de cada trilho** (decide a questão da carga mínima de 2 A no 5 V).
23. **Tensões na própria saída da PPQ (CN2/CN3)** comparadas com o J18 e a IMDB (separa fonte de fio/contato).
24. **Teste com carga fixa** (2,5 Ω/50 W em dissipador no 5,3 V; 56 Ω/5 W no 12 V), 20 partidas com e 20 sem.
25. **Rede 127 V × 220 V** (com 220 V o regulador de partida tem o dobro de corrente disponível).
26. **VCC do FAN4803 (pino 7)** — **primário: só com transformador isolador**, ou sem rede, injetando 15 V de bancada; nunca com o DSO152 ligado à rede.

### 5.4 Como testar as peças passivas suspeitas (bancada, rede desligada)
- Antes: plugue fora, principal medido e descarregado (ver aviso no início).
- Zeners: levantar um terminal; fonte de bancada 30 V → 10 kΩ → zener (1–3 mA). A tensão sobre ele é o Vz. Para o da partida, abaixo de ~13,2 V a margem some [dedução, `research/noite-2026-12-06/07` §C]. Repetir a 11 V para ver fuga (corrente deve ser quase zero).
- Eletrolíticos pequenos: fora da placa, ESR e capacitância (o LCR-T4 citado no relatório 05 serve como mínimo). Capacitância normal **não** absolve: o problema típico é ESR.
- Resistores: um terminal levantado, multímetro.
- TO-220 e SCR: fora da placa, modo diodo; nunca medir "no circuito" e concluir.

---

## 6. Perguntas ao Rafael (e, por ele, ao técnico)

**Sobre o recap**
1. Quem fez o recap (oficina/técnico), quando, e quanto custou? Existe nota, orçamento, lista ou foto do "antes"?
2. **Quais capacitores foram trocados?** Todos os eletrolíticos, só os de saída, ou só "os estufados"? Os pequenos do primário perto do FAN4803 (C9, C21, o de "47 µF", o azul) entraram?
3. O técnico trocou ou ressoldou o **FAN4803**? Se trocou, onde comprou? Guardou o CI antigo?
4. Trocou mais alguma coisa: optoacopladores, TL431, zeners, resistores, transistor TO-220, fusível, SCR?
5. A etiqueta "CI 8 pinos DIP FAN4803" e o adesivo "LIGA FONTE" são dessa oficina ou de antes (a fonte já veio assim)?
6. O técnico testou a fonte com carga? Com quanta corrente no 5 V? Ele viu a falha de partida na bancada dele?
7. Ele ajustou SVR1/SVR2? Para quais valores? (Em nov/2024 o 3,3 V estava em 2,9 V e o 5 V em 5,5 V.)
8. Sobraram as peças velhas retiradas? (Medir o ESR delas mostra se o recap acertou o alvo.)

**Sobre a unidade e o uso**
9. A fonte das fotos enviadas em 2 e 4/dez e a da foto `7a04b9bd` de 7/dez é **a mesma, a sua (recapeada)**? As fotos foram tiradas **depois** do recap (em dez/2026) ou são antigas? Existe outra PPQ (a do Vagner) que poderíamos comparar?
10. A tomada do scanner é 127 V ou 220 V? Há tomada de 220 V na CAMP para um teste?
11. A falha muda com a temperatura (mais falha de manhã/fria, menos depois de aquecida)?
12. Quando falha: o LED1 verde da fonte acende? A ventoinha gira? Ouve-se tique-taque ou chiado vindo da fonte?
13. Na foto `7a04b9bd` há emendas torcidas de fio vermelho, preto e verde-amarelo, sem isolação visível, perto do canto do CN1. **São da rede elétrica?** Se forem, precisam ser isoladas antes de qualquer outro teste.
14. Quantas vezes o J18 já foi replugado com tensão? (Mini-Fit não é feito para isso; os contatos podem estar marcados.)

---

## 7. Fotos que faltam (com a fonte FORA do scanner, plugue fora, principal descarregado e medido)

Luz lateral difusa, sem flash, celular a 20–30 cm com zoom 2x, um assunto por foto, duas fotos de cada. Uma régua no quadro ajuda nos diâmetros.

1. **Placa inteira, lado dos componentes**, de cima, nítida, e **lado da solda inteiro** na mesma orientação, mais **4 quadrantes** sobrepostos do lado da solda (para ligar as soldas refeitas às peças).
2. **Todos os capacitores pequenos perto do FAN4803, um por um, girando em volta** para ler marca, série, µF, V, temperatura e **código de data**: C9, o de "47 µF" junto a ZD1/J22, C21, o de capa azul, `C2?`, o de topo cinza entre o principal e o indutor do PFC. O código de data separa peça de 2003 de peça do recap.
3. **Os capacitores de saída** (5 da borda, o do SVR1, o do LED1, os 2 perto de C48/SHR1), também com código de data. Pode exigir espelho ou desparafusar o dissipador.
4. **Capacitor principal**: levantar a etiqueta para ler tensão e série; foto da base.
5. **TO-220 isolado junto ao 15 kΩ**: face impressa de frente (provável 2SC4242), e a serigrafia ao pé dele.
6. **O 15 kΩ**: serigrafia do designador e as duas soldas no verso.
7. **Todos os zeners** (ZD1, ZD7, ZD8, ZD10, o de perto de C48 e qualquer outro perto do TO-220), girados com a impressão para cima.
8. **U1, U2**: topo com luz rasante (tipo, letra de faixa de CTR, "V", data) e de lado (forma dos terminais); **SHR1**, **SCR1**, os **TO-92 perto de R37/R43 e de D21/D22**: face plana.
9. **Os dois dissipadores** de lado, na altura da placa, de cada ponta (marcação dos TO-220/TO-247: 2SK1940, 2SK2850, SBL3040PT, BYQ28X-200, AN7924?).
10. **Etiquetas**: adesivo "LIGA FONTE" inteiro (a grade de datas pode dizer quando a oficina mexeu), etiqueta do dissipador, adesivo "9400", etiqueta do transformador.
11. **Trimpots SVR1/SVR2** (topo e lado), **fusível** (impressão do corpo), **RTH1** (duas faces).
12. **Vistas laterais rente à placa** pelos 4 lados (cola escura sob peças, bases estufadas).
13. **CN2/CN3** de perto (marca do pino 1) e **os terminais das carcaças do chicote** que receberam pinos Dupont.
14. **Mancha rosa** perto de C25/R37 e o laminado em volta do **R10**.

---

## 8. O que procurei na web nesta tarefa

- Buscas novas (Firecrawl e busca nativa, 7–8/dez): esquemas de Mean Well da mesma família (PQ-100, QP-100, PT-65, PD-65) e relatos de conserto de PPQ-1003/PPQ-100 em badcaps, EEVblog, Elektroda, mikrocontroller. **Nada novo** além do que o repositório já tem: só datasheets (ex.: [PD-65](https://www.meanwell.com/Upload/PDF/PD-65/PD-65-SPEC.PDF), [PT-65](http://www.meanwellturkey.com/upload/pdf/PT-65/PT-65-SPEC.PDF)), o caso da [PT-65 no elektrotanya](https://elektrotanya.com/node/70578) (recap parcial não resolveu) e os tópicos já lidos de [badcaps sobre Mean Well intermitente](https://www.badcaps.net/forum/troubleshooting-hardware-devices-and-electronics-theory/general-electronics-technical-discussion/3153889-meanwell-switching-power-supplies-intermittent-every-capacitor-under-100uf) e [recap da MWP-606](https://www.badcaps.net/forum/troubleshooting-hardware-devices-and-electronics-theory/troubleshooting-power-supplies-and-power-supply-design/68243-recapping-mean-well-mwp-606?p=1317657). Nenhum esquema público de PPQ/PQ/QP/PT foi achado; isso confirma os ~50 termos já testados no relatório `research/psu/12`.
- A melhor fonte de circuito continua sendo o [tópico do elforum](https://www.elforum.info/topic/33851-fan4803-ml4803/) (o desenho anexado não é recuperável publicamente, `research/noite-2026-12-06/07` §A).

---

## 9. Conclusão para a bancada

- [dedução] A nossa placa tem, visíveis, as duas peças-chave do regulador de partida descrito no relato romeno (15 kΩ e TO-220 isolado). Isso deixa o bloco 4.4 como o primeiro a fechar no primário: 15 kΩ, TO-220, zener da base, e os eletrolíticos pequenos (1 µF, 1 µF, 4,7 µF, 470 µF no relato).
- [dedução] Pesa contra: numa falha medida a fonte estava funcionando (+5 = 4,95 V). Então as medições do secundário (5.3, itens 19 a 25) vêm antes de abrir o primário; elas dizem se há soluço na subida (primário) ou subida limpa (problema de carga mínima, mag-amp ou placa).
- Antes de comprar peças: respostas da seção 6 (o que já foi trocado) e fotos da seção 7.
