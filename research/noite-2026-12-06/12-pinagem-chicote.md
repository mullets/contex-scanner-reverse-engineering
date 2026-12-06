# 12 · Pinagem dos chicotes de alimentação (HP 815mfp / Contex GB67M, família Tx)

Data: 5→6/dez/2026. Só leitura e pesquisa. **Nenhum pino foi medido.**
Rótulos: **FATO** = lido em documento, desenho ou foto (fonte indicada). **DEDUÇÃO** = raciocínio meu. **NÃO VERIFICADO** = plausível, sem confirmação.

## Resumo

1. Só o lado da fonte (CN2/CN3) e o J10 da LME (pinos 4-6) têm pinagem escrita no manual. **J18, J2 da IMD e J19 não têm pinagem publicada** em nada que achei (manual, datasheet, web).
2. Novo FATO: a serigrafia da IMDB numera o J2 (1 e 3 de um lado, 2 e 4 do outro). O J18 e o J2 são Mini-Fit Jr pelo desenho do manual. Na Molex, uma nervura no corpo marca o pino 1.
3. Novo FATO (foto 7a04b9bd): no teste com a ATX, os plugues VH originais foram tirados da fonte e alimentados por pinos de jumper. Cores do chicote: marrom + azul num plugue, cinza + vermelho + um escuro no outro.
4. DEDUÇÃO forte: 13 fios = 8 (J18) + 4 (J2) + 1 (+24 V só para a LME). O J10 seria uma derivação em linha. Isso dá uma hipótese testável para o J18.
5. Alerta: a Molex diz que o Mini-Fit Jr não foi feito para ligar/desligar com tensão. É o que se faz hoje no J18 para o scanner partir.

---

## Achados

### A. Saída da fonte PPQ-1003D: CN3 (8 vias) e CN2 (5 vias)

| Item | Conteúdo | Rótulo e fonte |
|---|---|---|
| Tipo | JST VH, 3,96 mm. Placa: B8P-VH (CN3) e B5P-VH (CN2). Plugue: carcaça VHR, terminal SVH-21T-P1.1 | FATO: datasheet PPQ-1003 p.3 (resumido em `research/psu/01-ppq-1003d-datasheet-family.md` §8). Foto `/home/claude/agents/fonte/crops/a80_top.jpg` mostra os dois headers brancos, 8 e 5 pinos |
| Pinagem (manual Contex) | CN3 pinos 1-5 = GND; 6-8 = +3,3 V. CN2 pino 1 = +24 V; 2 = +12 V; 3-5 = +5,3 V | FATO: FSG/MTM/001 §3.3.2 e Fig. 3-1 (`/home/claude/agents/placa/man.txt` l.1518-1524; PDF p.33) |
| Pinagem (datasheet Mean Well) | CN3 1-3 = +3,3 V; 4-8 = COM. CN2 1-3 = +5 V; 4 = +12 V; 5 = +24 V | FATO: datasheet p.3 (via `research/psu/01-...md`) |
| Por que os números divergem | A ordem física é a mesma: 3,3 ×3, GND ×5, 5 ×3, 12, 24. Só muda a ponta onde se começa a contar | FATO para os dois desenhos; conclusão já registrada em `design/psu-v2/07-connectors-harness-mechanical.md` §1.2. Na placa real: NÃO VERIFICADO (falta foto da marca de pino 1) |
| Tolerâncias | 3,3 ±0,1; 5,3 +0/−0,1; 12 +1/−0 (Fig. 3-1 diz ±0,5); 24 ±1 V | FATO: manual §3.3.2 |
| Cores (lado da fonte) | Plugue de 8 vias: fios **marrons** e **azuis**. Plugue de 5 vias: **cinzas**, um **vermelho** e um **escuro** (preto ou cinza-escuro) | FATO: foto `/mnt/user-data/uploads/7a04b9bd-image.jpg` (recortes perto dos plugues, canto inferior direito) |
| Quantos de cada cor | Parecem 3 marrons + 5 azuis; e 3 cinzas + 1 vermelho + 1 escuro | DEDUÇÃO (foto inclinada e desfocada; contagem incerta) |
| O que cada cor seria | Marrom = +3,3 V (3 fios); azul = GND (5 fios); cinza = +5,3 V (3 fios); vermelho = +12 V; escuro = +24 V | DEDUÇÃO: casa com a contagem por plugue e com a ordem física. **Medir antes de usar.** |

### B. Como a ATX foi ligada no teste (questão em aberto do doc 07 §2 passo 9)

- FATO (foto 7a04b9bd): os dois plugues VH originais estão **fora** dos headers da PPQ. Pinos de jumper (tipo "dupont", pretos) estão enfiados na frente dos plugues. Os jumpers vão emendados (torcidos) aos fios da ATX. Os headers CN3/CN2 da PPQ aparecem vazios.
- FATO (mesma foto): um conversor CC-CC "Input 12V / Output 24V 5A Max" fornece o +24 V a partir do 12 V da ATX.
- FATO: `docs/pt-BR/solucao-barata-fonte.md` diz "Usamos os adaptadores de pinos que já estão nos conectores originais".
- DEDUÇÃO: então o teste com a ATX **não revela a pinagem do J18**. Ele só confirma que alimentar os 13 fios pelo lado da fonte basta para o scanner partir.
- DEDUÇÃO: o pino de jumper (quadrado de 0,64 mm) é bem mais fino que o pino do header VH (cerca de 1,1 mm). O contato fica frouxo e com pouca área. Isso pode explicar parte das leituras baixas com a ATX (5V_CAM 4,98 V, +3 3,16 V, em `docs/pt-BR/hp815mfp-registro-de-testes.md` linha 3). Não serve como ligação definitiva para trilhos de vários ampères.

### C. Topologia do chicote (desenhos de fiação do manual)

| Observação | Rótulo e fonte |
|---|---|
| O modelo mais próximo do GB67M no manual é a **Fig. 11-14 "COUGAR Tx 36, CHAMELEON Tx 36, PREMIER Tx 36, Secondary Wiring"** (PDF p.196). Ela é igual à Fig. 11-10 (Chroma/Crystal Tx 40) usada no doc 07 | FATO (desenho) |
| Um feixe grosso sai de CN3+CN2, passa **pelo J10 da LME** e termina no **J18 da SUx** | FATO (desenho) |
| No J10, o desenho mostra fios chegando pelos dois lados dos 6 pinos: é uma derivação em linha, não um fim de linha | FATO (desenho). Se é IDC, crimpagem dupla ou emenda: NÃO VERIFICADO |
| O cabo do **J2 da IMx** (2x2) sobe pela borda da IMx e corre junto ao feixe, até onde o feixe desce para o J18 | FATO (desenho). Que seja ramo do mesmo chicote: DEDUÇÃO |
| **J19 da SUx não tem fio** nos desenhos Tx 36 (p.196) nem Magnum XL 54 (p.194) | FATO (desenho) |
| Cores e bitolas não aparecem em nenhum desenho | FATO (ausência) |

### D. J18 da placa SUC (8 vias)

| Item | Conteúdo | Rótulo e fonte |
|---|---|---|
| Tipo | Mini-Fit Jr 2x4, 4,2 mm, vertical, trava no lado longe da borda | FATO: foto `/home/claude/agents/fonte/j18a.jpg`; `hardware/maps/03_J18_J19_IC76.png` |
| Desenho do manual | A Fig. 3-8 (PDF p.49) desenha o J18 com cavidades alternadas **quadradas e em "D"**: o padrão de chaveamento do Mini-Fit Jr. A aba da trava aparece de um lado | FATO (desenho) |
| Números de pino na placa | Nenhum número visível na serigrafia nas fotos | FATO (ausência): `t_4927f9db.jpg`, `j18a.jpg` |
| Como achar o pino 1 | O desenho Molex do header 5566 diz: "RIB INDICATES CIRCUIT NO. 1" (uma nervura no corpo marca o circuito 1). O desenho numera os circuitos ao longo de uma fileira | FATO: Molex SD-5566-002 (https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/556/5566/039281043_sd.pdf). Se o header da SUC é Molex original ou clone: NÃO VERIFICADO |
| Trilhos que precisam chegar | +3,3 V ("+3"), +5,3 V ("5V_CAM"), +12 V ("12V_CAM"), GND ("GND2"). O "+5" (5,1 V) é gerado na própria SUC a partir do 5,3 V | FATO: manual §3.7.1 (man.txt l.2204-2211) |
| +24 V no J18 | O manual só cita +24 V na LME (driver do motor de passo) | FATO (§3.3.7, man.txt l.1557-1567). Ausência do 24 V no J18: DEDUÇÃO |
| **Hipótese de pinagem** | 2× +3,3 V, 2× +5,3 V, 1× +12 V, 3× GND (posições exatas desconhecidas) | DEDUÇÃO, ver §G |
| Ligar/desligar com tensão | Molex: "PARTS ARE NOT DESIGNED TO BE MATED OR UN-MATED WHILE CIRCUITS ARE LIVE". Também diz que a peça não foi projetada para dividir corrente entre contatos | FATO: mesmo desenho Molex, notas 6 e 7 |

### E. J10 da placa de lâmpada/motor (LME)

| Item | Conteúdo | Rótulo e fonte |
|---|---|---|
| Pinos 4, 5, 6 | 4 = +5,3 V (+0/−0,2); 5 = +12 V (+1/−0); 6 = +24 V (±1) | FATO: manual §3.4.1 e Fig. 3-2/3-3 (man.txt l.1644-1646, 1832-1838) |
| Pinos 1, 2, 3 | Sem rótulo no manual | FATO (ausência). Serem GND: DEDUÇÃO (a LME mede tudo contra "test point GND" e precisa de retorno) |
| Tipo do conector | 6 vias em uma fileira (desenho). Família não informada | FATO (desenho) / família NÃO VERIFICADA |
| LME ou LMF no nosso scanner | A LMF é a placa das XL 42 (outro manual, FSG/MTM/002). Nela o 3,3 V da SUC vem pela LMF | FATO: man.txt l.8001, 8239, 8325. Qual placa o GB67M tem: NÃO VERIFICADO (a foto 7a04b9bd mostra a placa verde ao lado da fonte, mas a serigrafia não dá para ler) |
| Atenção | J1, J2 e J4 da LME são rede / lâmpada (±200 V). J4 **não** é alimentação | FATO: manual §3.4 e Fig. 3-3 |

### F. J2 da placa de interface (IMD/IMDB, cabo de 4 fios)

| Item | Conteúdo | Rótulo e fonte |
|---|---|---|
| Tipo | 2x2. A Fig. 3-12 (PDF p.56) desenha cavidades quadradas e chanfradas (chaveamento Mini-Fit Jr) e uma aba de trava de um lado | FATO (desenho) |
| **Numeração na placa** | Serigrafia da nossa IMDB: **"3" e "1"** numa coluna, **"4" e "2"** na outra; 1 e 2 na fileira de baixo, na foto | FATO: foto `/home/claude/agents/fonte/t_71c42430.jpg` (perto do C28/D1) |
| Trilhos que precisam chegar | +5,3 V (R34 em cima), +3,3 V (+3.3V_D1), GND (GND_T1). O +5,2 V (+5V_D1) é gerado na placa | FATO: manual §3.9.1 (man.txt l.2462-2470) |
| Hipótese | 1× +3,3 V, 1× +5,3 V, 2× GND (posições desconhecidas) | DEDUÇÃO, ver §G |
| **Perigo** | O J2 tem o mesmo formato do plugue ATX12V de 4 pinos (P4) de uma fonte de PC. Esse plugue leva 12 V em dois pinos | DEDUÇÃO forte. **Nunca encaixar o P4 da ATX no J2 da IMDB.** O mesmo vale para o plugue EPS de 8 pinos da ATX no J18 |

### G. Hipótese de distribuição dos 13 fios (DEDUÇÃO, para testar)

Conta: a fonte tem 13 condutores. As cargas têm J18 (8) + J2 (4) + J10 (6) = 18 posições. O +24 V só é usado na LME.

**8 (J18) + 4 (J2) + 1 (+24 V para a LME) = 13.** Isso fecha exatamente se o J10 pegar seus outros pinos em derivação dos fios que seguem para o J18, como o desenho sugere.

| Trilho | Fios na fonte | Hipótese: destino |
|---|---|---|
| +3,3 V (marrom?) | 3 | 2 no J18 + 1 no J2 |
| GND (azul?) | 5 | 3 no J18 + 2 no J2; J10-1..3 em derivação |
| +5,3 V (cinza?) | 3 | 2 no J18 + 1 no J2; J10-4 em derivação |
| +12 V (vermelho?) | 1 | 1 no J18; J10-5 em derivação |
| +24 V (escuro?) | 1 | só J10-6 |

- DEDUÇÃO: as contas fecham sem fio sobrando. Isso não prova nada. Existem outras divisões possíveis (por exemplo, 3,3 V só no J18 e 2× 5,3 V no J2).
- NÃO VERIFICADO: a posição de cada trilho dentro do J18 e do J2. **Não há como deduzir isso sem medir.**

### H. J19 da SUC (ao lado do J18)

| Item | Conteúdo | Rótulo e fonte |
|---|---|---|
| Forma | Header branco de **3 pinos** com rampa de trava, ao lado do J18 e do IC76 | FATO: fotos `j18a.jpg`, `t_4927f9db.jpg` (três pinos visíveis) |
| Passo | Cerca de 2,5 mm, comparando com o passo de 4,2 mm do J18 na mesma foto. Parece família JST XH ou Molex KK | DEDUÇÃO (medida em foto inclinada) |
| Desenho do manual | Fig. 3-8 desenha o J19 como um retângulo com uma faixa num lado, sem números | FATO (desenho) |
| Uso | Sem fio em nenhum desenho de fiação lido (Tx 36 e XL 54) | FATO (desenho). Função: NÃO VERIFICADO. Pode ser opcional (ventilador, ATAC, teste de fábrica). **Não precisa entrar no chicote novo** até prova em contrário (DEDUÇÃO) |

### I. O que **não** rendeu

- Busca na web por pinagem de J18 / chicote do 815mfp ou da família Tx: nada publicado. Só páginas genéricas de peças Contex.
- O segundo manual (`/mnt/user-data/uploads/c592fb76-FSGTSG11.3.pdf`, FSG/TSG/001) cobre a família G (GS67D…GY67D), não a nossa. Não cita J18.
- O texto do manual não tem pinagem de J18, J19 nem do J2 da IMD.

---

## O que isso muda para a CAMP

1. **Pare de reencaixar o J18 com o scanner ligado.** A Molex diz que o conector não foi feito para isso. Cada reencaixe com tensão pode faiscar e piorar o contato. Para testar partidas, desligue na tomada e reencaixe sem tensão.
2. **Pino 1 do J18:** procure a nervura no corpo do header (lado de cima ou nas pontas) e fotografe de perto. No J2 da IMDB, use os números 1-4 da serigrafia.
3. **Matriz de continuidade (scanner desligado, cabo fora, 2 min):** de cada uma das 13 cavidades dos plugues VH até cada cavidade do J18 (8), do J2 (4) e do J10 (6). Meça por trás, no crimp. Anote a cor de cada fio. Isso confirma ou derruba a hipótese do §G em 20 minutos. O roteiro completo está em `design/psu-v2/07-connectors-harness-mechanical.md` §2.
4. **Antes de energizar, tabela de controle:** GND (5 cavidades) até o loop GND2 da SUC = ~0 Ω. "+3", "5V_CAM" e "12V_CAM" da SUC: cada um até a cor esperada = ~0 Ω.
5. **Tire os pinos de jumper dos plugues VH** quando o teste com a ATX acabar. Para testes de trilhos com vários ampères, use plugues VHR + terminais SVH, ou religue os plugues originais na fonte.
6. **Rotule a ATX e os adaptadores:** "NÃO LIGAR P4/EPS NA PLACA DO SCANNER". O J2 e o J18 aceitam fisicamente esses plugues.
7. **J19:** deixe de fora do projeto da placa nova (psu-v2). Se quiser saber o que é, meça com o scanner ligado a tensão de cada pino contra GND2.
8. Atualize no psu-v2 (OD-2): J18 = 8 vias (hipótese 2/2/1/3), J2 = 4 vias numeradas na serigrafia, J10 = derivação em linha, +24 V só no J10.

## Fontes

- Manual de serviço Contex FSG/MTM/001 (rev. 060511): PDF `/mnt/user-data/uploads/6f9300da-cougar_36.pdf`; texto `/home/claude/agents/placa/man.txt`. Usados: §3.3.2-3.3.7 (PDF p.31-33, Fig. 3-1); §3.4.1 e Fig. 3-2/3-3 (LME); §3.7.1 e Fig. 3-8 (SUC, PDF p.49); §3.9.1 e Fig. 3-12 (IMD, PDF p.56); Fig. 11-12 (PDF p.194) e Fig. 11-14 (PDF p.196); FSG/MTM/002 §3.1 (LMF, man.txt l.8001-8070).
- Contex FSG/TSG/001 rev. 1.3 (família G): `/mnt/user-data/uploads/c592fb76-FSGTSG11.3.pdf` (consultado, sem dados úteis para o J18).
- Datasheet Mean Well PPQ-1003, resumido em `/home/claude/repo/research/psu/01-ppq-1003d-datasheet-family.md` (online: https://www.tme.com/Document/9923497fe6210b96881b334ee8c3edb1/PPQ-1003-SPEC.PDF).
- Molex SD-5566-002, header Mini-Fit Jr vertical: https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/556/5566/039281043_sd.pdf (notas 6 e 7; "rib indicates circuit no. 1").
- Fotos: `/mnt/user-data/uploads/7a04b9bd-image.jpg` (teste com ATX, plugues e cores); `/home/claude/agents/fonte/j18a.jpg`, `t_4927f9db.jpg` (J18, J19); `t_71c42430.jpg` (J2 da IMDB com números); `crops/a80_top.jpg` (headers da PPQ); `/home/claude/repo/hardware/maps/03_J18_J19_IC76.png`.
- Documentos do repositório: `design/psu-v2/07-connectors-harness-mechanical.md`, `design/psu-v2/13-licoes-hackaday-e-conectores.md`, `docs/pt-BR/solucao-barata-fonte.md`, `docs/pt-BR/hp815mfp-registro-de-testes.md`.
