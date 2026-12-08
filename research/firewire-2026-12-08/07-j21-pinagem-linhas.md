# 07 – J21: pinagem física, caminho das linhas e o que o firmware 1394 realmente usa

Feito em 7-8/dez/2026 a pedido do Rafael. Fontes: fotos `hardware/photos/2026-12-07_suc-rafa/` (04, 05, 13, 14, 15–18), `suc-vagner-01.jpg`, mapa `hardware/maps/06_J21_SW1_SW2_J12.png`, firmware `/home/claude/fw/out/6G_1094.bin` (HEX = endereço do mapa; offset no arquivo = HEX − 0x20000), `agents/placa/386ex.md` (Tabela 1, PQFP-132), `logs/console/2026-12-07-1636-1718-console-mudar-trace-arquivo-picocom.txt`.
Rótulos: **[fato, fonte]** = visto; **[dedução]** = inferência com a base dita; **[não verificado]**.
Recortes novos: `hardware/photos/2026-12-07_suc-rafa/zoom/` (`suc-rafa-15_J21-verso-4colunas.jpg`, `mapa06_J21-ponta-triangulo.jpg`, `suc-rafa-14_IC36-redes-4701-J21.jpg`).

## Resumo
1. **J21 tem cerca de 100 vias, não ~50.** [fato, suc-rafa-15] No verso há **4 colunas de soldas escalonadas, ~25 em cada**. [fato, suc-rafa-14] Na frente, a fileira visível tem 25 terminais longos e 25 curtos alternados. [dedução] O conector é fêmea, em ângulo reto, com 2 fileiras de 50 contatos e passo de ~1,27 mm (0,050"), num comprimento de ~62 mm.
2. **Pino 1:** [fato, mapa 06] há um triângulo moldado no corpo, na ponta do lado do IC45, do capacitor "100A" e do furo metálico de fixação. [dedução] Essa é a ponta do pino 1. Ainda não se sabe qual das duas fileiras é a do pino 1.
3. **Firmware, fato novo que corrige links/03 §4.4:** o driver 1394 **usa o DMA canal 0 do 386EX** (DRQ0/DACK0#) em toda fase de dados de comando SCSI ("SendData/ReadData (dma mode)"). O login **não** usa esse DMA. A IMDB (slot 1) **nunca usa INT1**, só INT4.
4. [fato, console 7/dez] O firmware **nunca recebeu um pedido de login** ("Login node ID: 3Fh, EUI64: FFFFFFFFFFFFFFFFh", "0 quads in CRF", nenhuma linha "bus reset time"). [dedução] Então DRQ0/DACK0#/INT1 **não explicam a falta de login**. Eles só pesariam no passo seguinte (INQUIRY). Para o Código 10 de hoje, o que importa é registrador + INT4 (provados) e o lado do cabo/PHY e do PC.
5. Nas fotos disponíveis, nenhum sinal visível de trilha danificada perto do J21, do IC36 ou dos buffers (resolução limitada).
6. **Teste mais decisivo e barato:** comparar a "assinatura de diodo" dos ~100 pinos do J21 entre a placa do Rafael e a do Vagner, com tudo desligado. Não precisa da pinagem.

---

## 1. J21: número de pinos, passo, tipo e pino 1

| Item | Achado | Base |
|---|---|---|
| Tipo | Conector fêmea em ângulo reto, 2 fileiras de contatos, corpo preto que passa da borda da placa, com uma trava metálica (rebite/"board lock") em cada ponta | [fato, suc-rafa-14 topo; suc-rafa-15 dois rebites nas pontas] |
| Terminais na frente | 25 longos + 25 curtos alternados na fileira visível (contados em 2 recortes: 12 + 13 longos) | [fato, suc-rafa-14, orig. y 780–1592] |
| Soldas no verso | 4 colunas (C1 = a mais perto da borda … C4), escalonadas (C1/C3 alinhadas, C2/C4 deslocadas meio passo), 25–26 picos por coluna na detecção automática | [fato, suc-rafa-15, recorte em zoom/] |
| Total | **100 vias** (4 × 25) | [dedução, as duas contagens batem: 50 terminais visíveis numa fileira, 100 soldas] |
| Passo | Em cada coluna: 26,7 px; no J1 (cabeçote 2×5 de 2,54 mm, mesma foto): 25,5 px. Então ~2,54 mm por coluna, **1,27 mm entre contatos vizinhos** de uma fileira; ~62 mm de ponta a ponta | [dedução, escala pelo J1; erro de perspectiva de ~5 %] |
| Fileiras ↔ colunas | C1+C2 (perto da borda) = fileira de baixo; C3+C4 = fileira de cima (os terminais da fileira de cima descem mais para dentro) | [dedução, geometria; confirmar com a lupa] |
| Pino 1 | Triângulo moldado na ponta do lado do IC45/furo metálico | [fato, mapa 06 (placa da foto do mapa); não visível nas fotos de hoje pelo ângulo] |

[dedução] 100 vias explicam por que há tantos buffers (IC10, IC11, IC15, IC16, IC40, IC45, que somam ~96 bits) ao lado de um barramento de CPU de só ~40 sinais. Pelo J21 devem passar também o **caminho de dados de imagem** (buffer duplo/FPGA → interface "bulky" do chip) e os sinais das outras placas IM (SCSI), que usam o mesmo slot.
[não verificado] Fabricante e modelo do conector. Medir com paquímetro: comprimento entre os dois primeiros e os dois últimos contatos (esperado ~61 mm se o passo for 1,27 mm).
**Numeração provisória (até achar o datasheet):** ponta do triângulo = posição 01; contar as soldas no verso como C1-01…C1-25, C2-01…, C3-…, C4-…. Escrever sempre "C3-07" etc. Não usar números "1–100" até saber a convenção do fabricante.

[observação, suc-vagner-01] Nesta foto a IMDB está **solta em cima** da placa do Vagner, perto de J8/J4, e não encaixada no J21. A foto não mostra o conector da IMDB que encaixa no J21. Fotografar o conector da IMDB (e contar as vias: deve ser macho de 100 vias) confirma o par.

## 2. Qual pino vai para qual buffer/IC36: o que dá e o que não dá para deduzir

| Componente | O que é | Posição | Dedução |
|---|---|---|---|
| IC36 "SUC.006-1" | TQFP-100 Altera (logotipo e "EP" sob a etiqueta) | entre IC5 e J21, na altura do meio do J21 | [fato, suc-rafa-14 zoom] [dedução] CPLD de cola entre o barramento da CPU e o J21: decodificação de CS0, RD/WR e **multiplexação do DMA canal 0 entre os slots** (ver §3.3). Candidato também ao registrador 0x2C0 (links/01 §1.2) |
| J1 (2×5, 2,54 mm), logo abaixo do IC36 | cabeçote de 10 pinos | [fato, fotos 04/14/15] | [dedução] JTAG do IC36 (10 pinos é o formato da Altera ByteBlaster). Se for, uma varredura de fronteira (boundary scan) testa cada pino do IC36 sem esquema. [não verificado] |
| 3 redes de resistores "4701" (4 × 4,7 kΩ) entre IC36 e J21 | pull-ups | [fato, suc-rafa-14 zoom; mapa 06] | [dedução] pull-ups das linhas de coletor aberto ou ativas em nível baixo do slot: interrupções, DRQ, READY, reset. **Ótimos pontos de teste**: cada resistor é uma linha que vai ao J21 |
| IC15, IC16, IC45 (LCX16245) | transceptores bidirecionais de 16 bits | metade de baixo do J21 | [dedução] D0–D15 da CPU (bidirecional) e/ou dados de imagem |
| IC40 (LCX16374) | latch de 16 bits (um sentido) | idem | [dedução] endereços (A1–A10…) ou dados de imagem num sentido só |
| IC10, IC11 (LCX16245) | transceptores | ponta de cima do J21 | [dedução] segundo grupo (talvez outro slot ou o caminho de imagem) |

[dedução] Por que a continuidade CPU → J21 provavelmente **não é direta**:
- D0–D15 e os endereços passam por LCX16245/16374. Medindo do pino da CPU ao J21 com o bipe, não haverá bipe. É preciso medir CPU → lado A do buffer, depois lado B do buffer → J21.
- DRQ0/DACK0# devem passar pelo **IC36**, porque o firmware escolhe o slot do DMA por um bit de registrador (§3.3).
- INT4 (pino 93) pode vir direto do J21 com um pull-up de 4,7 kΩ ou passar pelo IC36.
Sem esquema, **não dá para dizer qual pino do J21 é qual sinal**. A tabela tem de ser feita na bancada (§5).

## 3. Firmware: o caminho 1394 usa DMA, INT1 ou só registradores?

### 3.1 Login: só registradores + INT4
- [fato, links/03 §2.1 e HEX B586C] O slot 0 usa o vetor 0x0D (INT1, pino 82) e o slot 1 usa o vetor 0x70 (INT4, pino 93). A IMDB (ID 0x402) é sempre criada como **slot 1** (HEX 54CD6). **Então a INT1 não é usada pela IMDB.**
- [fato, links/03 §4.3] O ORB de gerenciamento chega pela FIFO MRF do chip (lida por registrador, reg. 84h) depois da interrupção MOREnd (via INT4). A resposta de login e o status são escritos pelo chip a partir de registradores (70h–78h). Nenhuma rotina do login programa o DMA do 386EX. [fato, verificado agora: B1F8C–B2669 não chama HEX 5490C]

### 3.2 Fase de dados de comando: usa o DMA canal 0 do 386EX (fato novo)
- [fato, HEX 5490C] A rotina 5490C programa o DMA do 386EX: portas 0xF00D/0xF00C (limpezas), 0xF010/0xF011 (requisitante), 0xF000/0xF087/0xF086 (endereço), 0xF001/0xF098 (contagem), 0xF01A/0xF01B/0xF00F/0xF018/0xF019/0xF01C, e o modo em 0xF00B = **0x48** (memória → E/S, envio) ou **0x44** (E/S → memória, recebimento).
- [fato] Quem chama 5490C: B7EF2, B7FB2, B95AC, B9D71, B9E6E, BA60F, BA7AF, **BCB3D, BD1EA**.
- [fato, vtable do dfi em HEX D432C, `tools/links/vt.py`] +0x64 = HEX **BC7BC "dfi SendData"** (chama 5490C em BCB3D com direção 0); +0x6C = HEX **BCF1C "dfi ReadData (dma mode)"** (chama 5490C em BD1EA com direção 1); +0x70/+0x74 = SendData/ReadData "(pio mode)".
- [fato, HEX B2D9F–B2E35] A tabela de estados do pfi (RAM 0x1F3F0…) liga as ações HEX **B2AEC → dfi+0x6C (ReadData DMA)**, **B2B0C → dfi+0x64 (SendData DMA)**, **B2B2C → dfi+0x68 (SendImage)**. Os argumentos são o ponteiro `[0x35960]` e o comprimento `[0x37230]`.
- [fato, HEX 2BA3E–2BA52] O processador SCSI `psp` grava exatamente `[0x35960]` = buffer e `[0x37230]` = comprimento e chama o método +0x50 do objeto de interface (pfi +0x50 = B358C, mensagem 0x0A à caixa do pfi).
- [fato, busca de bytes `FF 5x 70/74`] Nenhuma chamada aos métodos PIO (+0x70/+0x74) no código do pfi (B1A7C–B35FF). As poucas chamadas com esse deslocamento ficam nas regiões AB…/AD…/B0… (outros drivers).
- [dedução forte] Toda fase de dados do SCSI-sobre-1394 (INQUIRY, REQUEST SENSE, GET WINDOW, READ BUFFER…) passa pelo **DMA canal 0 da CPU**, isto é, por **DRQ0 (pino 117) e DACK0# (pino 128)**, até a interface de dados do TSB43AA82 no J21. O fim da transferência é avisado pela interrupção DTFEnd do chip (via INT4). Depois, a tarefa de serviço para o DMA (HEX B54D9 → 549FC: mascara IR4 do escravo, escreve 0xF00D, lê 0xF008).
- **Correção:** links/03 §4.4 diz "o driver 1394 nunca programa o controlador de DMA do 386EX". Aquela busca só procurou acessos diretos a 0xF0xx; o acesso é feito pela rotina comum 5490C.

### 3.3 O slot do DMA é escolhido pelo registrador 0x2C0
- [fato, HEX BCB18–BCB87] Antes do DMA, SendData calcula o requisitante 0x300 (slot 0) ou 0x320 (slot 1) e põe o **bit 3 de 0x2C0** = 1 se o slot ≠ 0 (0 se slot 0). No fim, zera o bit 2 de 0x2C0 e guarda o resultado em `[0x4CC80]`. [fato, B54EF] A tarefa de serviço liga o bit 2 de 0x2C0 e chama 446A8(3).
- [dedução] Os bits 2/3 de 0x2C0 são um seletor/habilitação que leva DRQ0/DACK0# ao slot certo. Essa lógica fica num CPLD, provavelmente o IC36 (vizinho do J21). Então **DRQ0/DACK0# passam pelo IC36**, e uma falha ali só apareceria em transferências de dados.

### 3.4 E o "DMA1 / 49,152 MHz"?
- [dedução] 49,152 MHz = 2 × 24,576 MHz, o cristal X2 da IMDB. É o relógio interno do PHY/link 1394, gerado **na própria IMDB**. Não precisa atravessar o J21 para o chip funcionar. O "DMA1" do diagrama do manual seria o caminho de imagem (SendImage: bits 6/7 de 0x17FE + interface bulky), usado só ao digitalizar.

### 3.5 O que isso decide para o Código 10
- [fato, console 16:36–17:18] "Login node ID: 3Fh, EUI64: FFFFFFFFFFFFFFFFh", "0 quads in CRF", "0 MT errors". Nenhuma linha "pfi1 bus reset time: …" (HEX B2011), que o firmware imprime sem condição de nível de depuração no primeiro ORB de gerenciamento depois de um reset. [dedução] **Nenhum pedido de login chegou ao firmware.**
- [dedução] Como o login não depende de DMA nem de INT1, e INT4 + registradores estão provados, **as linhas não provadas do J21 não explicam o Código 10 observado hoje**. A causa está antes: o PC não escreve o management agent, ou o chip não consegue buscar o ORB no PC (lado cabo/PHY/link, alimentação do chip), ou a interrupção MOREnd não é gerada.
- [dedução] Se um dia o login passar e o PC travar logo depois (o INQUIRY não volta), aí DRQ0/DACK0#/IC36/bits de 0x2C0 viram os primeiros suspeitos.

## 4. Busca por trilha danificada nas fotos
| Foto | Região | Achado |
|---|---|---|
| suc-rafa-15 (verso, lado do J21) | 100 soldas do J21, vias e trilhas até ~6 cm para dentro | Soldas brilhantes e uniformes, sem ponte nem solda fria visível; sem arranhão, sem trilha levantada e sem fio de reparo. A camada do verso tem poucas trilhas aqui (placa multicamada) [fato, zoom 2×] |
| suc-rafa-16 | borda de cima (lado de J4/J8, longe do J21) | Película esbranquiçada/esverdeada ao longo da borda, sobre a fileira de vias. [dedução] resíduo de limpeza ou fluxo, ou oxidação; não está no caminho do J21. Vale limpar e olhar com lupa |
| suc-rafa-17/18 | centro-direita e canto oposto ao J21 | Sem nada visível na escala da foto; longe do J21 |
| suc-rafa-14 (frente) | IC36, redes 4701, IC15/16/40/45, terminais do J21 | Sem dano visível. Os terminais do J21 estão retos, sem verde/branco visível na resolução da foto |
| suc-rafa-07/08 (já descritas) | IC2/IC3/IC4 | Resíduo de fluxo do retrabalho da CPU |

[dedução, importante] Para as linhas não provadas, o ponto mais suspeito **não é o J21, e sim a CPU trocada**. Os pinos 117 (DRQ0) e 128 (DACK0#) ficam no QFP de 0,65 mm, soldado à mão, com resíduo em volta. Uma solda aberta ali não aparece em nenhum teste que já passou. INT4 (pino 93) passou; 117 e 128 não foram testados.
[não verificado] Onde fica a "trilha morta" conhecida. **Pedir ao Rafael que marque na foto.** Se ela estiver entre a CPU e o IC36 ou o J21, isso muda tudo.

## 5. Roteiro de continuidade com tudo desligado
Pré-requisitos: fonte fora da tomada, IMDB fora, placa sobre manta antiestática, multímetro em **diodo** e em **continuidade**. Ponta fina (agulha) nos pinos do QFP, nunca entre dois pinos. Terra = GND4 ou GND3 (pontos de teste da placa).

### 5.1 Teste A: assinatura de diodo J21 × J21 (o mais decisivo, sem pinagem)
1. Ponta **vermelha no GND**, preta em cada uma das ~100 soldas do J21 (C1-01…C4-25), pelo verso. Anotar a leitura (em V).
2. Fazer o mesmo na placa do Vagner, na mesma ordem.
3. Esperado: GND ≈ 0,000; trilhos de 3,3 V/5 V iguais entre si; linhas de sinal em ~0,4–0,7 V (diodos de proteção do CMOS); linhas com pull-up de 4,7 kΩ um pouco diferentes.
4. **Uma posição com "OL" (aberto) na placa do Rafael e ~0,5 V na do Vagner = linha cortada** (trilha, via ou pino do buffer). Uma posição com ~0,0 V que não é GND = curto. Diferenças de >0,1 V também valem anotar.
5. Repetir com a ponta **preta no GND** e vermelha no pino (diodo para o trilho).

### 5.2 Teste B: linhas do caminho da IMDB (CPU → IC36/buffer → J21)
Pinos da CPU pela Tabela 1 (PQFP-132, `agents/placa/386ex.md`). [não verificado] onde fica o pino 1 do IC2: ver o mapa `hardware/maps/mapa_cpu_*`.

| Sinal | Pino IC2 | Caminho provável | Como medir | Esperado |
|---|---|---|---|---|
| DRQ0 | 117 | → IC36 → J21 | continuidade 117 ↔ cada pino do IC36 (100) e ↔ cada solda do J21 | bipe (<2 Ω) em **um** pino do IC36 (ou do J21). Nenhum = trilha/solda aberta perto da CPU |
| DACK0# | 128 | → IC36 → J21 | idem | idem |
| INT4 | 93 | J21 (com pull-up 4,7 kΩ?) ou IC36 | idem; e resistência 93 ↔ +3,3 V | bipe num pino do J21/IC36. ~4,7 kΩ até 3,3 V se houver pull-up |
| INT1 | 82 | idem (slot 0) | idem | só informativo: a IMDB não usa |
| CS0# | 122 | → IC36 | 122 ↔ pinos do IC36 | bipe (já provado por funcionamento) |
| RD# / WR# | 34 / 35 | → IC36 e/ou buffers | idem | bipe |
| D0–D15 | 5–8, 10–14, 16, 18–23 | → lado A de IC15/IC16/IC45 | pino da CPU ↔ pinos do buffer | bipe no lado A; lado B ↔ J21 em seguida |
| A1–A10 | 42–45, 48–53 | → IC40 (latch) ou IC36 | idem | bipe |
| RESET | 110 | → IC36 / J21 | idem | bipe ou nada (o reset do chip é por registrador, 0x17FE bit 5) |

Em cada bipe, anotar "pino CPU → IC36 pino N → J21 Cx-yy". Isso vira a tabela de pinagem do J21.
**Atalho pelas redes 4701:** medir continuidade de cada terminal das 3 redes 4701 até o J21 e até os pinos 82/93/117/128 da CPU. As linhas com pull-up são justamente as de controle.
**Atalho JTAG (se J1 for JTAG do IC36):** com um ByteBlaster/USB-Blaster e uma ferramenta de boundary scan, ler o ID do IC36 e testar os pinos. Só depois de confirmar a pinagem do J1. Não aplicar tensão sem confirmar.

### 5.3 Teste C: lado da IMDB (as duas placas)
Contato do conector da IMDB ↔ pino do TSB43AA82 e ↔ CPLD IC1 (XINT = 91, XCS = 47, XRD = 41, XWR = 44, se for o PGE-144, research/noite-2026-12-06/39 §D). Comparar as duas IMDBs (Teste A aplicado ao conector delas).

### Não fazer
Nada de bipe com a placa energizada. Nada de pontear pinos do J21. No modo diodo, não encostar a ponta em dois pinos do QFP ao mesmo tempo.

## 6. Fotos que ainda faltam
1. **J21 de frente, perpendicular à borda** (a face de encaixe), com luz rasante: ver os 100 contatos, a chave de polarização e o triângulo do pino 1 nesta placa.
2. **J21 de cima, a 90°, com régua ou paquímetro** ao lado (confirma passo e comprimento).
3. **Etiqueta ou gravação no corpo do J21** (lateral e por baixo), para achar o modelo e o datasheet.
4. **Conector da IMDB** que encaixa no J21 (das duas IMDBs), de frente e de lado, e uma foto com a IMDB encaixada na placa.
5. **Verso da placa do Vagner na região do J21** (para comparar).
6. **Zoom dos pinos 80–96 e 110–132 do IC2** (lados da CPU com INT1/INT4 e DRQ0/DACK0#/CS0#), com lupa, para ver solda aberta ou ponte depois da troca da CPU.
7. **IC36 de perto, sem a etiqueta ou com a etiqueta levantada**, para ler o modelo Altera (EPM…).
8. **Marcação da "trilha morta"** conhecida, desenhada sobre uma foto.
9. J1 de perto (para confirmar se é JTAG: cabeçote 2×5 com pino faltando ou chanfro).

## Ferramentas usadas
`tools/links/fwq.py` (dis/func/calls), `tools/links/vt.py`. Scripts temporários (busca de chamadas indiretas `FF 5x disp8`, início de função por `55 8B EC`, detecção de soldas por máximos locais com PIL/scipy) não foram gravados no repositório.
