# 07 - Chicote, conectores, mecânica e térmica da placa substituta de baixa tensão da PPQ-1003D

English version: [07-connectors-harness-mechanical.en.md](07-connectors-harness-mechanical.en.md)

Data: 2026-12-05. Escopo: scanner HP Designjet 815mfp (Contex GB67M), lado de saída da Mean Well PPQ-1003D.
Rótulos: **FATO** = lido em documento, datasheet ou foto citados; **NÃO VERIFICADO** = plausível, não confirmado, ou lido só em parte; **DEDUÇÃO** = meu raciocínio a partir dos fatos. **Nenhuma pinagem deste arquivo foi medida.** Tudo o que está marcado como "pino" deve ser conferido com o procedimento da seção 2 antes de ligar a placa.

## Resumo (pt-BR)

- A sequência física dos 13 pinos de saída é **a mesma** no datasheet e no manual: de cima para baixo, 3,3 V ×3, GND ×5, 5 V ×3, +12 V, +24 V. O manual só conta os pinos a partir da outra ponta. O conflito de numeração desaparece, mas a pinagem continua **NÃO MEDIDA**.
- O manual (Fig. 11-6 e 11-10, fiação secundária) mostra um único chicote de 13 fios saindo de CN3+CN2. Ele passa pelo **J10 da LME** (6 vias: +5,3 / +12 / +24 V) e termina no **J18 da SUC**. O ramal de 4 fios para o **J2 da placa de interface** sai desse chicote perto do J18. **J4 da LME é a lâmpada (±200 V)**, não alimentação: não ligar nada nele.
- O ventilador não é alimentado pela fonte: ele vai no **J7 da LME**, que controla a velocidade por um NTC. Ele sopra para dentro do chassi, ao lado da LME. A PPQ fica do outro lado da LME e não tem duto.
- A placa da PPQ-1003D mede **177,8 × 107,95 mm**. Os 4 furos têm Ø3,96 mm e ficam a 6,35 mm das bordas (padrão 165,1 × 95,25 mm). O valor "127 × 76,2 mm" do pedido é da PPT-125 e **não serve**.
- Proposta: placa nova com o mesmo contorno, os mesmos furos e headers JST VH genuínos (B8P-VH + B5P-VH) na mesma posição, para receber os plugues originais sem cortar fios. A entrada do barramento usa outro sistema de conector (Mini-Fit Jr ou borne), para não dar para trocar.
- 3 pinos VH por trilho de 10 A dão cerca de 3,3 A por pino, dentro de 7–10 A. O retorno (5 pinos COM) é o ponto mais apertado.
- Falta medir: comprimento, bitola e cores do chicote, altura dos espaçadores e a pinagem de J18, J10 e J2. Pergunte também **como a ATX foi ligada** no teste: o adaptador usado revela a pinagem do J18.

---

## 0. Correções ao pedido (ler primeiro)

| O pedido diz | A evidência diz | Rótulo | Fonte |
|---|---|---|---|
| Contorno da placa "classe 127 x 76,2 mm" | A placa da PPQ-1003 mede **177,8 x 107,95 mm** e tem 40 mm de altura. 127 x 76,2 mm é a PPT-125, outra placa Mean Well, menor | FATO | Datasheet PPQ-1003N-SPEC 2012-06-28 p.3, desenho mecânico (cópia local `/tmp/ppq/tme.pdf`, renderizada em `/tmp/ppq/p-3.png`; online https://www.tme.com/Document/9923497fe6210b96881b334ee8c3edb1/PPQ-1003-SPEC.PDF); `research/psu/01-ppq-1003d-datasheet-family.md` §3 e §8 |
| "A placa de lâmpada/motor (LME, J4) recebe alimentação" | **J4 da LME = saída da lâmpada**, na área de rede/alta tensão (±200 V). A entrada de baixa tensão da LME é o **J10** (pino 4 +5,3 V, pino 5 +12 V, pino 6 +24 V). J1/J2/J4 da LME estão em tensão de rede | FATO | Manual de serviço FSG/MTM/001 §3.4 e §3.4.1, Fig. 3-2, Fig. 3-3 (`/home/claude/agents/placa/man.txt` linhas 1637-1646, 1799-1879) |
| "Um ventilador também recebe alimentação" da fonte | O ventilador liga no **J7 da LME** (pinos 3-4 ventilador, 1-2 sensor NTC). A velocidade é definida pelo controlador de ventilador da LME, a partir de +12 V | FATO | Manual §3.4.9 "Fan Speed Control" e Fig. 3-3 (man.txt linhas 1773-1775, 1825-1830) |
| Conflito de pinagem entre datasheet e manual | Os dois documentos listam a **mesma ordem física**. O manual só conta a partir da outra ponta (ver §1.2) | FATO (os dois desenhos) / pinagem ainda NÃO VERIFICADA | Datasheet p.3; manual Fig. 3-1 (`/home/claude/agents/fonte/m33-033.png`) |
| Part number "058" da fonte Contex não encontrado (relatório 04) | Lista de peças: "Switch Mode Power Supply, Adjusted **0080A058R01**"; fusível 0177A030402; "Insulation for SMPS 6738A201R01" | FATO | Manual SOG/PLS/013 (man.txt linhas 9480, 9573, 9581-9582) |

## 1. Reconstrução do chicote

### 1.1 Topologia (a partir dos diagramas de fiação do manual)

Fonte: Contex FSG/MTM/001, Fig. 11-6 "COUGAR 36, Secondary Wiring" (página 188 do PDF) e Fig. 11-10 "CHROMA Tx 40, CRYSTAL Tx 40, Secondary Wiring" (página 192 do PDF) em `/mnt/user-data/uploads/6f9300da-cougar_36.pdf` (mesmo texto do man.txt). Fiação primária: Fig. 11-9 (página 191 do PDF). O GB67M é uma unidade OEM HP da plataforma Cougar 36 (`docs/en/hp815mfp-updates-2026-12-05.md` §1, DEDUÇÃO lá). O 815mfp usa uma IMDB, que o manual lista para os modelos Tx (§3.9). As duas figuras concordam em tudo o que segue.

```
 MAINS: Power entry -> RFI filter -> LME J1 ("POWER INLET ... TO SMPS") -> SMPS CN1 (AC/L, AC/N)
        + FG/earth lead from the SMPS corner by CN1 to chassis earth          [Fig. 11-9, Fig. 3-3]

 LOW VOLTAGE (one bundle, about 13 conductors, drawn as a thick multi-wire line):
   SMPS CN3 (8) + CN2 (5) ──► over the LME ──► LME J10 (6-pin tap, wires fan into pins 1..6)
                                              └──► continues along the chassis ──► SUC J18 (8-pin)
                                                                                 └─ branch near J18 ──► IMx J2 (4-pin)
   LME J7 ──► fan (via an inline connector) ; LME J7 also carries the NTC sensor (fan speed)
```

(Legenda do diagrama acima: MAINS = rede elétrica: entrada de energia -> filtro de RFI -> J1 da LME ("POWER INLET ... TO SMPS") -> CN1 da SMPS (AC/L, AC/N), mais o fio FG/terra do canto da SMPS junto ao CN1 até o terra do chassi. LOW VOLTAGE = baixa tensão: um feixe de cerca de 13 condutores, desenhado como uma linha grossa de vários fios; CN3 (8) + CN2 (5) da SMPS passam por cima da LME até o J10 da LME (derivação de 6 pinos, os fios se abrem nos pinos 1..6), seguem pelo chassi até o J18 da SUC (8 pinos), com um ramal perto do J18 até o J2 da IMx (4 pinos). J7 da LME vai ao ventilador (por um conector em linha); o J7 da LME também leva o sensor NTC (velocidade do ventilador).)

| Observação | Rótulo | Fonte |
|---|---|---|
| O desenho da SMPS mostra os 13 condutores de saída saindo de CN3 e CN2 num só feixe | FATO (desenho) | Fig. 11-6 / 11-10, bloco SMPS |
| O feixe passa pelo J10 da LME. O desenho mostra os fios se abrindo nas seis posições do J10 e o feixe continuando | FATO (desenho) | idem, bloco LME "J10 1..6" |
| O feixe termina no J18 da SUC, desenhado como 2x4 | FATO (desenho) | idem, bloco SUx |
| Um cabo fino separado sai da curva do feixe no J18 até o J2 da IMx | FATO (desenho). Que seja um **ramal do mesmo chicote** é DEDUÇÃO (ele começa onde o feixe desce para o J18) | idem, bloco IMx |
| 13 condutores da fonte alimentam 6 + 8 + 4 = 18 terminações, então alguns condutores devem ter emenda ou crimpagem dupla (ou o J10 é uma passagem) | DEDUÇÃO | aritmética sobre o acima |
| O condutor de +24 V termina no pino 6 do J10 da LME. O manual só cita o driver de motor de passo da LME como carga de +24 V | DEDUÇÃO | manual §3.3.7 (man.txt 1557-1567) |
| Não há cores de fio para o chicote secundário. O desenho primário só rotula os fios de rede como "WHITE" | FATO (ausência) | Fig. 11-9, 11-10 |
| Nenhuma foto local mostra o chicote ou os plugues. Todas as fotos da fonte mostram os headers desconectados | FATO | `/home/claude/agents/fonte/crops/a80_top.jpg`; `research/psu/15-...md` §A.0 |

### 1.2 Ponta da fonte: CN2 / CN3 (JST VH, 3,96 mm)

Ordem física ao longo da borda de saída, CN3 primeiro. O datasheet p.3 desenha o CN3 acima do CN2 na borda direita. A foto local `crops/a80_top.jpg` mostra um header branco de 8 pinos e outro de 5 pinos lado a lado, o de 8 pinos à esquerda.

| Posição (física, a partir da ponta do CN3) | Pino no datasheet (PPQ-1003N 2012) | Pino no manual (Fig. 3-1, §3.3.2) | Função segundo os dois documentos | Especificação na fonte (manual) | Rótulo |
|---|---|---|---|---|---|
| 1 | CN3-1 | CN3-8 | +3,3 V (V1) | 3,3 V ±0,1 | NÃO VERIFICADO (documentos concordam) |
| 2 | CN3-2 | CN3-7 | +3,3 V | | NÃO VERIFICADO |
| 3 | CN3-3 | CN3-6 | +3,3 V | | NÃO VERIFICADO |
| 4-8 | CN3-4..8 | CN3-5..1 | COM / GND | referência para todas as leituras | NÃO VERIFICADO |
| 9 | CN2-1 | CN2-5 | +5 V (V2), a Contex ajusta para 5,3 V | 5,3 V +0/-0,1 | NÃO VERIFICADO |
| 10 | CN2-2 | CN2-4 | +5 V | | NÃO VERIFICADO |
| 11 | CN2-3 | CN2-3 | +5 V | | NÃO VERIFICADO |
| 12 | CN2-4 | CN2-2 | +12 V (V3) | 12 V +1/-0 (Fig. 3-1: ±0,5) | NÃO VERIFICADO |
| 13 | CN2-5 | CN2-1 | +24 V (V4) | 24 V ±1 | NÃO VERIFICADO |

- FATO: os trimpots ficam nas pontas correspondentes. "+3.3V ADJ" fica perto do CN3 e "+5V ADJ" perto do CN2 no datasheet. No desenho do manual, SVR2 (+3,3 V) fica na ponta do CN3 e SVR1 (+5,3 V) na ponta do CN2. A serigrafia `SVR1` foi lida na nossa placa (`research/psu/15-...md` §A.4).
- DEDUÇÃO: os dois desenhos descrevem os mesmos pinos físicos. Só a convenção do pino 1 muda (pino 1 da serigrafia Mean Well contra a contagem da Contex). **As marcas de pino 1 da nossa placa ainda não foram fotografadas** (item 10 da lista de fotos do relatório 15).
- Peças de acoplamento, FATO (datasheet): carcaça JST VHR, terminal SVH-21T-P1.1. As carcaças específicas por número de vias são VHR-8N e VHR-5N (FATO, catálogo JST VH https://www.jst-mfg.com/product/pdf/eng/eVH.pdf). Se os plugues do scanner são VHR-xN ou VHR-xM: NÃO VERIFICADO.

### 1.3 Ponta das cargas: conectores que recebem alimentação da fonte

| Conector | Tipo | Pinos / funções conhecidos | Rótulo | Fonte |
|---|---|---|---|---|
| **J18 da SUC** | Tipo Molex Mini-Fit Jr, 2x4, 4,2 mm, branco, vertical. Trava na fileira mais distante da borda da placa, na foto | Leva os trilhos medidos na SUC: 12V_CAM (+12 V, "supply for camera board, elevation motor"), 5V_CAM (+5,3 V), "+3" (+3,3 V), GND. O "+5V" (5,1 V) é **derivado na SUC** a partir de 5,3 V. **Atribuição dos pinos desconhecida.** 24 V no J18: desconhecido, provavelmente ausente | Tipo FATO (foto); pinagem NÃO VERIFICADA | Fotos `/home/claude/agents/fonte/j18a.jpg`, `t_4927f9db.jpg`; manual §3.7.1 (man.txt 2204-2211); `docs/en/hp815mfp-findings.md` §1 |
| **J10 da LME** | Header de 6 pinos, uma fileira (desenho) | pino 4 +5,3 V, pino 5 +12 V, pino 6 +24 V. Os pinos 1-3 não têm rótulo no manual; o uso provável é GND (DEDUÇÃO) | Pinos 4-6 FATO (manual); pinos 1-3 NÃO VERIFICADO; família do conector NÃO VERIFICADA | Manual §3.4.1 e Fig. 3-2/3-3 (man.txt 1644-1646, 1832-1838) |
| **J2 da IMDB** | Header branco 2x2, pinos com serigrafia 1/3 de um lado e 2/4 do outro; parecido com Mini-Fit Jr | A IMD precisa de +5,3 V (R34 em cima), +3,3 V (+3.3V_D1) e GND_T1. Provavelmente 2 trilhos + 2 GND (DEDUÇÃO). Nota do repositório: "3.3 V from the PSU via J2" | Header FATO (foto); designador J2 FATO (desenho do manual, repositório); pinagem NÃO VERIFICADA | Fotos `t_202a77bd.jpg` (o recorte mostra "3" e "1"), `t_71c42430.jpg` ("3,4" / "1,2"); manual §3.9.1 (man.txt 2482-2487); `docs/en/hp815mfp-findings.md` §1 |
| J7 da LME | 4 pinos | 1-2 sensor NTC, 3-4 ventilador | FATO | Fig. 3-3 |
| J19 da SUC | Header branco de 3 pinos ao lado do J18 | desconhecido, talvez não seja alimentação | NÃO VERIFICADO | `t_4927f9db.jpg`; `analysis/pt-BR-raw/componentes.md` |

Conectores do lado da rede (**não medir energizados**): CN1 da SMPS; J1 da LME (entrada de energia / para a SMPS), J2, J4 (lâmpada, ±200 V). FATO, manual §3.3.1 e textos de cuidado do §3.4.

### 1.4 Cores e bitola dos fios

DESCONHECIDO. Nenhum documento ou foto informa. O dono precisa anotar (passo A1 do §2). A isolação costuma ter impresso o AWG/padrão UL (ex.: "UL1007 18AWG"). Anote.

## 2. Procedimento de verificação (dono, multímetro)

Segurança, FATO (manual §3.3.1, §3.4, etiqueta de aviso da Fig. 11-x): CN1, a metade esquerda da LME, J1, J2, J4 e os TP3-TP5 da LME (±200 V) têm tensão de rede ou alta tensão. "Disconnect power plug and allow for 2 minutes discharge time". Nunca abra a área da fonte ou da LME com o cabo de força ligado.

### A. Desligado, cabo de força fora, esperar 2 min

1. Fotografe as duas pontas de cada plugue (CN2/CN3 da fonte, J18, J10 da LME, J2 da IMDB), pelo lado dos fios e pelo lado de encaixe. Faça uma marca de tinta no lado do plugue voltado para a serigrafia do pino 1 da fonte. Anote a cor de cada fio, e o AWG se estiver impresso. Meça com um barbante o comprimento dos trechos fonte→J10, J10→J18 e ramal→J2.
2. Desconecte os cinco plugues. Monte uma matriz de continuidade: cada uma das 13 cavidades do plugue da fonte contra cada cavidade do J18 (8), do J10 (6) e do J2 (4). Use a escala de bipe. Insira um pino de teste redondo de 1,0-1,1 mm pela frente da cavidade, ou meça por trás, no crimp. **Nunca force uma ponta de prova no contato do soquete** (isso abre a mola: o problema de contato do J18 pode já ser isso). Esperado (DEDUÇÃO): as 3 posições de "+3,3" chegam ao J18 e ao J2; as 3 posições de "+5" chegam ao J18, ao J10-4 e ao J2; o "+12" chega ao J18 e ao J10-5; o "+24" chega só ao J10-6; as 5 posições COM chegam aos pinos restantes do J18 / J10 / J2.
3. Reconecte só J18, J10 e J2 (fonte ainda desconectada). A partir de cada cavidade do plugue da fonte, meça até os loops de teste da SUC (Fig. 3-8; loops vermelhos ao lado do IC76 em `t_4927f9db.jpg`): o GND2 deve dar ~0 Ω nas 5 posições COM. 12V_CAM, 5V_CAM e "+3" devem dar ~0 Ω (<0,5 Ω) cada um na posição do seu fio, porque o manual diz que esses trilhos vêm "from SMPS" diretamente (§3.5.6, §3.7.1). Na IMDB: GND_T1, R34 em cima (+5,3), +3.3V_D1. Na LME: ponto de teste GND, J10-4/5/6.
4. Teste de curto: resistência de cada posição de trilho até o GND. Qualquer leitura abaixo de ~1 Ω significa parar e achar o curto. Os valores esperados são de dezenas de Ω a kΩ: são cargas das placas; anote.
5. Orientação do pino 1 do J18: continuidade dos pinos GND até o pad GND5 ao lado do J18 (`j18a.jpg`), como o `docs/en/hp815mfp-bench-checklist.md` Bloco 1 já propõe.

### B. Energizado (PPQ antiga, a condição de partida conhecida como boa)

6. Reconecte tudo como no original. Meça por trás, com pontas de agulha finas, pelo lado dos fios dos plugues da fonte (COM do multímetro numa posição COM). Leia as 13 posições em repouso e durante um scan (lâmpada e motor de passo ligados). Compare com a coluna de especificação do §1.2.
7. Queda por caminho: meça o mesmo trilho no plugue da fonte e no ponto de teste da carga ao mesmo tempo (dois multímetros, ou um logo após o outro no mesmo estado de carga). Faça isso para 5V_CAM, "+3" e 12V_CAM na SUC, J10-4/5/6 na LME, e R34 / +3.3V_D1 na IMDB. Meça também o GND2 até a posição COM da fonte (queda no retorno). Anote em mV. Isso dá a resistência do chicote + contatos sob corrente real.
8. Corrente por trilho: um alicate amperímetro DC em volta de cada grupo de fios no plugue da fonte, em repouso e escaneando. Isso responde a questão em aberto 8 (`docs/en/open-questions.md`) e dimensiona a placa nova.

### C. Montagem de teste com ATX (evidência já em mãos)

9. **Pergunte como a ATX foi ligada** quando "the scanner starts first time" (`docs/en/hp815mfp-test-log.md` linha 3). Se um adaptador alimentou o J18 (e o J10?), a fiação dele é um mapa de pinagem do J18 que funciona. Fotografe-o. Não o reutilize com a placa nova antes de conferi-lo contra o passo 2.

## 3. Mecânica

### 3.1 Contorno e furos da PPQ-1003D (FATO, salvo indicação)

| Item | Valor | Fonte |
|---|---|---|
| Placa | 177,8 x 107,95 mm (7,0 x 4,25 in) | Datasheet 2012-06-28 p.3 |
| Altura | 40 mm de componentes; terminais com no máximo 3 mm abaixo da placa | idem |
| Furos de fixação | 4 x Ø3,96 mm, centros a 6,35 mm de cada borda, padrão **165,1 x 95,25 mm** | idem |
| Saídas | CN3 e CN2 em linha ao longo de uma borda curta, CN3 mais perto do canto do "+3.3V ADJ"; CN1 (CA) e terminal FG no canto oposto | idem; manual Fig. 3-1 |
| Folha antiga da CUI/V-Infinity | 178 x 108 x 38 mm | `research/psu/01-...md` §2 |
| Afastamentos | Manual de fontes abertas Mean Well: ≥5 mm de isolação abaixo da placa, ~10 mm em volta | https://www.meanwell.com/Upload/PDF/PCB_EN.pdf (via relatório 01 §5) |
| Fixação no scanner | "SMPS mounting console" preso por dois parafusos; uma folha isolante separada "Insulation for SMPS 6738A201R01" | Manual §9.5 (man.txt 6425-6427); lista de peças (man.txt 9573) |
| Altura dos espaçadores | **não informada** pela Mean Well nem pela Contex | - |
| Aterramento pelos furos | Um furo de canto da nossa placa tem um anel metalizado grande (em cima à esquerda em `crops/a80_top.jpg`, perto do canto das saídas). A folha da PPQ-100 diz que o furo de fixação M1 é o terra de segurança; para a PPQ-1003 isso vem só do desenho | Foto FATO; função NÃO VERIFICADA (relatório 01 §3) |

### 3.2 Proposta

- DEDUÇÃO / escolha de projeto: manter a placa nova de baixa tensão em **177,8 x 107,95 mm com os mesmos quatro furos de Ø3,96 mm (165,1 x 95,25 mm)**. Assim ela encaixa no console e na folha isolante existentes, sem furar. Os novos B8P-VH + B5P-VH ficam na **mesma borda, ordem e espaçamento** do CN3/CN2 da PPQ. Os plugues originais, que provavelmente estão num feixe apertado, alcançam sem tensão mecânica.
- Antes de copiar a metalização dos furos: na placa antiga, meça a continuidade de cada furo de fixação até o COM e até o terminal FG. Se um furo liga COM ou FG ao chassi, a placa nova deve fazer o mesmo (ou deliberadamente não fazer). Caso contrário, a referência de terra do scanner muda. Por padrão, isole os furos de todos os trilhos, com opção de 0 Ω para o COM.
- Onde a unidade CA-CC pode ficar (DEDUÇÃO, precisa de medição):
  1. No mesmo console, empilhada: um módulo CA-CC fechado ou em suporte em U, fixado ao lado ou acima da placa nova, se a folga sob a tampa superior permitir.
  2. No piso do chassi, ao lado do console da SMPS, com a rede tirada do fio existente J1 da LME → CN1. Esse fio termina num JST VH de 3 pinos (CN1 = B3P-VH, pino 2 vazio; FATO, datasheet). Uma CA-CC com entrada VH, ou um adaptador curto, evita cortar o chicote de rede.
  3. Fonte externa (tijolo): evitar, porque exige uma nova entrada no chassi.
  A unidade CA-CC precisa ser aterrada. O fio FG do manual e o filtro de RFI continuam a montante.
- **Medir no chassi:** altura e rosca dos espaçadores (M3?); contorno do console e seus dois parafusos de fixação; altura livre do console até a tampa superior; distância até a borda da LME; alcance dos plugues originais CN2/CN3 (eles podem se mover ±10 mm?); distância entre centros do pino 8 do CN3 e do pino 1 do CN2 na placa antiga (as carcaças de plugue JST VH têm 31,62 mm (8 p) e 19,74 mm (5 p) de comprimento, então plugues encostados precisam de ≥7,86 mm de pino a pino no vão; calculado a partir do catálogo JST); posição do fio FG; caminho do ar do ventilador (§5); o espaço que a remoção do motor de passo de 1 câmera exige (o manual §9.5 diz que a SMPS precisa ser movida para isso).

## 4. Seleção de conectores para a placa nova

### 4.1 Headers de saída (acoplam com os plugues existentes)

| Ref | Peça genuína | Notas | Rótulo / fonte |
|---|---|---|---|
| CN3-novo | **JST B8P-VH** (marcado "(LF)(SN)"), entrada por cima, 3,96 mm | Igual ao CN3 da PPQ, segundo o datasheet | FATO: datasheet; catálogo JST VH https://www.jst-mfg.com/product/pdf/eng/eVH.pdf |
| CN2-novo | **JST B5P-VH** "(LF)(SN)" | Igual ao CN2 | idem |
| Alternativa | B8P-VH-B / B5P-VH-B (corpo de PBT com fibra de vidro); entrada lateral B8PS-VH / B5PS-VH só se a direção do plugue mudar | Manter entrada por cima, para casar com a geometria original | FATO: catálogo JST |
| NÃO usar | Versões com blindagem B5P-VH-FB-B / B8P-VH-FB-B, a menos que o plugue existente caiba na blindagem | O catálogo especifica o tipo com blindagem em 7 A com AWG 18 | FATO: catálogo JST |
| Plugues de reserva (para um chicote de teste) | VHR-8N, VHR-5N + SVH-21T-P1.1 (AWG 22-18) ou SVH-41T-P1.1 (AWG 20-16) | Alicate de crimpagem classe YC-160R ou o aplicador JST; a qualidade da crimpagem manual importa nessas correntes | FATO (part numbers) |

**Capacidade de corrente, FATO (catálogo JST):** 10 A CA/CC por contato com AWG 16 no header padrão; 7 A com AWG 18 no header com blindagem. Faixa de temperatura de −40 a +105 °C, incluindo o autoaquecimento. Nota da JST: "Do not branch in parallel current which exceeds the rated current… provide extra margin for each circuit." O datasheet da PPQ só diz "or equivalent".

**Pinos por trilho (DEDUÇÃO a partir das especificações acima):**

| Trilho | Corrente máxima (especificação da PPQ) | Pinos disponíveis | Por pino na especificação máxima | Com 30 % de desequilíbrio | Veredito frente a 7 A (AWG 18) |
|---|---|---|---|---|---|
| +3,3 V | 10 A | 3 | 3,3 A | 4,3 A | OK |
| +5 V | 10 A | 3 | 3,3 A | 4,3 A | OK |
| +12 V | 2 A (3 A de pico) | 1 | 2-3 A | - | OK |
| +24 V | 0,3 A (1 A de pico) | 1 | ≤1 A | - | OK |
| COM | soma, até 22,3 A | 5 | 4,5 A | 5,8 A | OK, mas é o mais apertado. A disposição do chicote decide como o retorno se divide |

Então a divisão existente 3+3+5+1+1 é adequada. A placa nova precisa mantê-la, porque não pode mudar o chicote. As correntes reais provavelmente ficam bem abaixo das especificações de 10 A (questão em aberto 8; medir no §2 passo 8).

**Disponibilidade na LCSC / PCBWay (observada em 2026-12-05 pela biblioteca de peças JLCPCB/LCSC):** a busca por "B5P-VH(LF)(SN)" e "B8P-VH(LF)(SN)" retornou **só clones compatíveis com VH, nenhum JST genuíno**: CJT A3963WV-5P (C239412, 10 A, −40/+105 °C, 6666 em estoque) e A3963WV-8P (C239415, 10 A, 1875 em estoque); HCTL HC-VH-5A5/8A8 (7 A); HDGC3963WV-5P/8P (7,5 A); FG VH-5A5 (6 A, −25/+85 °C). Carcaças clone: CJT A3963H-8P, HCTL HC-VH-8Y (FATO, https://jlcpcb.com/parts/componentSearch?searchTxt=B8P-VH%28LF%29%28SN%29 e as páginas dos números C). Recomendação (DEDUÇÃO): montar **JST genuíno** (Digi-Key/Mouser, as duas enviam ao Brasil, com imposto de importação; NÃO VERIFICADO quanto ao estoque atual), porque os plugues existentes são da família JST e o histórico de contato do J18 mostra como este sistema é sensível à qualidade do contato. Se a montagem for na JLCPCB/PCBWay, deixe CN2/CN3 sem montar e solde à mão as peças genuínas. No Brasil, lojas de eletrônica costumam vender headers genéricos "VH 3.96". A origem e a especificação deles são desconhecidas, então não os use aqui (NÃO VERIFICADO).

### 4.2 Entrada do barramento vinda da unidade CA-CC (com chave, impossível de confundir com as saídas)

Regra de projeto (DEDUÇÃO): usar uma **família de conector e um passo diferentes** do VH, para que nenhum plugue do chicote encaixe no header errado.

| Opção | Peça | Especificação | Comentário |
|---|---|---|---|
| A (preferida) | **Header vertical Molex Mini-Fit Jr 5566**, 2x2 para um barramento (+ e − em dois contatos cada), ou 2x3 se forem dois barramentos. Carcaça de acoplamento 5557-04R (39-01-2040) + terminais 5556 39-00-0039 (24-18 AWG) | **9,0 A no máximo por contato** (FATO: página Molex 39-00-0039 https://www.molex.com/en-us/products/part-detail/39000039). Polarizado, com trava; os formatos D/quadrado das cavidades fazem a chave | Em 24 V, 114 W dão cerca de 5-6 A, então um par basta e dois pares dão margem. A LCSC tem Molex 39281083 (2x4, C293503, 10.907 pçs, listado em 9 A) (FATO, busca JLCPCB "5566-08A"). Confira o MPN exato de 4 vias e a opção com/sem pino-guia no molex.com antes de comprar (NÃO VERIFICADO) |
| B | Borne plugável, 5,08 mm, 2 polos, com plugue travado por parafuso (ex.: família Phoenix MSTB 2,5/2-GF-5,08) | classe de ~12 A (NÃO VERIFICADO para o MPN exato) | Troca em campo sem ferramenta; usar perfis de codificação como chave |
| C | Borne de parafuso fixo | - | Evitar: sem alívio de tensão mecânica, fácil de inverter a polaridade |

Acrescente proteção contra inversão de polaridade no barramento de qualquer forma (DEDUÇÃO): diodo ideal ou P-FET mais um fusível.

## 5. Corrente por pino, bitola do fio e queda de tensão

Valores FATO: resistência do cobre AWG 16 ≈ 13,2 mΩ/m, AWG 18 ≈ 20,9 mΩ/m, AWG 20 ≈ 33,3 mΩ/m (tabelas AWG padrão). Resistência de contato: nenhum valor confiável foi lido para o VH (o texto do PDF da JST estava corrompido nessa linha) nem para o Mini-Fit Jr. Os 5-10 mΩ por par acoplado usados abaixo são uma suposição (NÃO VERIFICADO).

**Estimativa calculada (DEDUÇÃO, trecho de 1 m suposto, AWG 18 suposto, ambos NÃO VERIFICADOS):** trilho de 5,3 V, 5 A até o J18 por 2 condutores, retorno por 3 condutores GND levando cerca de 10 A no total:
- Fio de alimentação: 5 A × 20,9 mΩ / 2 = 52 mV. Retorno: 10 A × 20,9 mΩ / 3 = 70 mV.
- Contatos: 2 interfaces (plugue da fonte + J18) por caminho. Alimentação 5 A × (2 × 7,5 mΩ / 2) ≈ 38 mV; retorno 10 A × (2 × 7,5 mΩ / 3) ≈ 50 mV.
- Total ≈ 0,2 V. Isso consome a janela inteira do manual: 5,3 V no máximo na fonte, ≥5,1 V na placa da câmera (manual §3.3.3). Também casa com o sintoma "reencaixar o J18 para partir", se um contato se degradar.
- Dado: com a PPQ, o 5V_CAM marcou 5,27 V numa partida boa (`docs/en/hp815mfp-findings.md` §2). A tensão do lado da fonte naquele momento não foi anotada, então a queda real é desconhecida. O §2 passo 7 a mede.

**Conferência de bitola (DEDUÇÃO):** AWG 18 é o topo do SVH-21T-P1.1 e a única bitola em que a JST especifica 7 A (com blindagem); AWG 16 dá 10 A, mas exige o SVH-41T-P1.1. Com 3,3 A por condutor, o AWG 18 está bem termicamente. O problema são os milivolts, não o calor. Um chicote substituto, se algum dia for feito, deve usar AWG 16 / SVH-41T do lado da fonte e a bitola mais grossa que o Mini-Fit aceita (18 AWG com 39-00-0039) no J18.

**Como o sensoriamento remoto poderia ajudar (DEDUÇÃO):**
1. Não existe condutor sobrando no chicote, então o sensoriamento remoto verdadeiro precisa de um **fio de sensoriamento separado, de 2 vias**: um header de 2 pinos na placa nova, preso com garra ou soldado aos loops de teste 5V_CAM / GND2 da SUC (e "+3" / GND2). Proteja-o com resistores de 10-100 Ω da saída local até cada entrada de sensoriamento, para que um fio de sensoriamento aberto volte à regulação local. Limite a compensação a cerca de +150 mV e mantenha a OVP na tensão **local**.
2. Sem fios novos: **compensação por linha de carga (I·R)**. Meça a corrente do trilho com um shunt e suba o ponto de ajuste em I × R_harness, onde R_harness vem do §2 passo 7. Mais simples e sem chicote, mas precisa ser calibrado, e sobrecompensa se um contato melhorar.
3. Em qualquer caso, o ponto de ajuste na placa deve ficar no **limite superior de 5,30 V sem carga** e subir com a carga, em vez do ajuste fixo da PPQ.

## 6. Térmica

| Item | Achado | Rótulo / fonte |
|---|---|---|
| Exigência de refrigeração da PPQ | Carga total precisa de cerca de 17-18 CFM de ar forçado a 10 cm (100 % até 50 °C). Convecção natural: 70 % de carga até 40 °C, 50 % a 60 °C | FATO, curva de derating do datasheet p.3 e símbolo "FAN 18CFM min." |
| Ventilador do scanner | Um ventilador de refrigeração, no J7 da LME, controlado por NTC, na ponta do painel do operador. O desenho o coloca ao lado da LME e anota "**Airflow into scanner**". Lista de peças: ventilador 92 x 92 mm 0080C032R01 (alguns modelos) / 0080C021R01, com filtro de poeira | FATO, manual §3.4.9; Fig. 11-6/11-10; lista de peças (man.txt 9564-9567) |
| Ele refrigera a fonte? | A SMPS fica **depois da LME**, longe do ventilador, sem duto desenhado. Ela recebe o fluxo de ar que passar pelo chassi; os 18 CFM a 10 cm do datasheet não estão garantidos | DEDUÇÃO a partir da Fig. 11-10 |
| Perdas da placa nova | Um conjunto de bucks 3,3/5,3/12/24 V com 90-93 % de eficiência dissipa cerca de 8-12 W na especificação de 114 W da PPQ, contra cerca de 44 W da PPQ a 72 % (eficiência do datasheet). A carga real é menor | DEDUÇÃO (aritmética) |
| Cobre para 10 A | Estimativa IPC-2221 para camada externa: 10 A com 20 °C de elevação exige trilha de ~4,7 mm em 1 oz ou ~2,4 mm em 2 oz (7,2 / 3,6 mm para 10 °C de elevação). O retorno COM de 22 A exige ~14 mm em 1 oz ou ~7 mm em 2 oz | DEDUÇÃO (fórmula IPC-2221 I = 0.048·ΔT^0.44·A^0.725, calculada aqui) |
| Layout | Usar preenchimentos nas duas camadas externas, cobre de 2 oz, um plano COM sólido e 4-6 vias por pad de pino VH. Colocar os bucks perto da borda do CN2/CN3, para o caminho de corrente alta ser curto; indutores e FETs longe dos eletrolíticos | DEDUÇÃO |
| Temperatura do header | O VH é especificado até +105 °C incluindo o autoaquecimento. O náilon da carcaça do plugue e a crimpagem antiga são os pontos fracos; manter os pads do header frios com área de cobre | FATO (especificação, catálogo JST) / DEDUÇÃO |
| Medir | Temperatura do dissipador da PPQ e do ponto mais quente da placa nova após 1 h escaneando com as tampas fechadas (termopar, preso com fita). Teste com lenço de papel ou anemômetro na posição da SMPS com o ventilador ligado | a fazer |

## 7. Itens em aberto antes do layout da PCB

1. Resultados da matriz do §2: a pinagem real do J18, do J10 (pinos 1-3) e do J2 da IMDB; cores e bitola; onde ficam as emendas.
2. Corrente real por trilho, em repouso e escaneando (§2 passo 8).
3. Queda no chicote e nos contatos por trilho (§2 passo 7) → escolher entre sensoriamento remoto e compensação I·R.
4. Como a ATX foi ligada ao scanner (§2 passo 9).
5. Placa antiga: serigrafia do pino 1 do CN2/CN3, espaçamento CN3–CN2, ligação dos furos de fixação, altura dos espaçadores (item 10 da lista de fotos do relatório 15, mais o §3.2).
6. Espaço para o módulo CA-CC e o caminho do fio de rede vindo do J1 da LME.

## Fontes

- Manual de serviço Contex FSG/MTM/001: texto `/home/claude/agents/placa/man.txt`; PDF `/mnt/user-data/uploads/6f9300da-cougar_36.pdf`. Usados: §3.3 (SMPS), §3.4 (LME), §3.5-3.9, §3.7.1, §9.5, Fig. 3-1/3-2/3-3, Fig. 11-6 (p.188), Fig. 11-9 (p.191), Fig. 11-10 (p.192), lista de peças SOG/PLS/013.
- Mean Well PPQ-1003N-SPEC 2012-06-28: https://www.tme.com/Document/9923497fe6210b96881b334ee8c3edb1/PPQ-1003-SPEC.PDF (local `/tmp/ppq/tme.pdf`, renderização da página 3 `/tmp/ppq/p-3.png`).
- Repositório: `research/psu/01-ppq-1003d-datasheet-family.md`, `04-contex-scanner-psu-reports.md`, `15-photo-inventory-and-part-datasheets.md`; `docs/en/hp815mfp-findings.md`, `hp815mfp-updates-2026-12-05.md`, `hp815mfp-test-log.md`, `hp815mfp-bench-checklist.md`, `open-questions.md`; `analysis/pt-BR-raw/componentes.md`.
- Fotos: `/home/claude/agents/fonte/j18a.jpg`, `t_4927f9db.jpg` (J18, J19, IC76), `t_202a77bd.jpg`, `t_71c42430.jpg` (header 2x2 da IMDB), `crops/a80_top.jpg` (headers da PPQ, furos), `m33-033.png` (manual Fig. 3-1).
- Catálogo JST VH: https://www.jst-mfg.com/product/pdf/eng/eVH.pdf
- Página do produto Molex 39-00-0039: https://www.molex.com/en-us/products/part-detail/39000039
- Busca de peças JLCPCB/LCSC (2026-12-05): https://jlcpcb.com/parts/componentSearch?searchTxt=B5P-VH%28LF%29%28SN%29 ; …B8P-VH%28LF%29%28SN%29 ; …5566-08A ; …VHR-8N
