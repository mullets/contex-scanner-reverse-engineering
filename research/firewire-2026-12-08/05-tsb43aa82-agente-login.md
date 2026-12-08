# 05 — Como o TSB43AA82 trata o login SBP-2 em hardware (agente de gerenciamento, acks, registradores) e o que ler com `inw reg`

Data: 8/dez/2026 (madrugada). Escopo: o lado **hardware** do login. O que o chip faz sozinho, o que fica para o firmware, que ack o PC recebe em cada situação, onde o firmware 6G_1094 configura cada registrador e quais leituras **só de leitura** feitas logo depois do "Ativar" do Windows mostram se a escrita do login chegou ao chip.

Complementa (sem repetir): [01-firmware-login.md](01-firmware-login.md) (máquina de estados do firmware), [08-trace-maximo-login.md](08-trace-maximo-login.md) (trace), [firewire-teste-pelo-console.md](../../docs/pt-BR/firewire-teste-pelo-console.md) (tabela de portas), [links/03](../../analysis/links/03-firewire-imdb-sbp2.md) (mapa de portas e Config ROM).

Rótulos: **[fato, fonte]** = lido no datasheet (DS = TI SGLS221, *TSB43AA82A-EP Data Manual*, dez/2003, página impressa), no firmware (HEX = endereço no mapa de `6G_1094.bin`, offset = HEX − 0x20000) ou num log; **[dedução]** = conclusão minha, não conferida no scanner. Trechos do DS foram parafraseados. Nenhum GUID aparece aqui. Nada foi feito no hardware.

---

## 0. Resumo

1. **O chip faz sozinho a primeira metade do login.** Recebe a escrita de 8 bytes do PC em FFFF F001 0000, responde o ack, busca o ORB de 32 bytes no PC e o põe na fila MRF. Depois avisa a CPU (AgntWr, depois MOREnd) [fato, DS 7-3 a 7-5]. **Tudo depois disso é firmware**: ler o ORB, ler o EUI-64 do PC, escrever a resposta de login, escrever o bloco de status e liberar o agente (MAgtBsy = 0). O bloco de status do login **não** é automático [fato, DS Fig. 7-2, p. 7-5; FW HEX B259C → B260E].
2. **MAgtBsy é ligado pelo hardware quando a busca do ORB termina bem** e só o firmware o desliga [fato, DS fluxograma 7.2.1, p. 7-4 (PDF p. 84); DS 3-16]. Um bus reset **não** o apaga, porque o registrador 44h só muda num bus reset nos bits em que isso está escrito, e o MAgtBsy não está entre eles [fato, DS 3-16, cabeçalho do 44h]. Isso responde a dúvida aberta em 01 §8.
3. **Acks do agente de gerenciamento** (com a configuração atual ErrResp = StErPkt = 0, MAAckConf = 0, Ackpnd = 0) [fato, DS 13-2, tabela 13.1.4.1]: escrita de bloco de 8 bytes com o agente livre → **ack_complete**; com MAgtBsy = 1 **ou** MRF cheia → **ack_busy_X**; qualquer tamanho diferente de 8 bytes, escrita de quadlet ou outro tcode → **ack_type_error**. A tabela inteira só vale com **MAgtVld = 1**. Com MAgtVld = 0, o endereço vira "outro" e a escrita é **aceita com ack_complete e jogada na ARF**, sem busca do ORB e sem AgntWr [fato, DS 13-1 e 13-4]. Para o PC isso é uma recusa silenciosa.
4. **Dois indicadores persistentes novos, que não somem com bus reset nem com a limpeza de interrupções do firmware**:
   - `inw reg 0x1088`: o firmware, ao liberar o agente (HEX BC60C), apaga **junto** o bit DrBSnp (padrão 1) [fato, HEX BC610–BC672]. **`0F00h` = nenhum ORB de gerenciamento foi concluído desde o último reset do chip; `0700h` = pelo menos um foi** (`8700h` = login aceito).
   - `inw reg 0x10c0`: o campo TimrNo (`00F0h`) volta a 0 em todo bus reset [fato, DS 3-21]. O firmware só o escreve quando transmite um pedido ao PC (HEX BBE38/BBFF1; fica `0040h`). **`0040h` depois do "Ativar" = o firmware chegou a mandar algo (leitura do EUI-64, resposta ou status).**
5. **Uma recusa por ack_type_error não deixa rastro em nenhum registrador.** Uma recusa por ack_busy deixa rastro **no estado** que a causa: MAgtBsy = 1, MRF cheia, Bsy0 = 1 ou SntRj. Um pacote endereçado errado deixa ARFRxd/ARFThere. Um pacote corrompido deixa HdrErr. A seção 7 dá a ordem das leituras e a tabela de leitura.
6. **Erratas conhecidas:** a TI publica uma só para esta peça, SLLZ012 (jan/2002): travamento raro do PHY quando o vizinho é desligado no meio de uma transmissão [fato]. O sintoma descrito (self-ID que não termina, bus resets em série) **não** combina com os logs de 7/dez (self-ID completo, "error code 0h") [dedução]. Os dois manuais (com e sem "A") dizem que a revisão do silício é fixa em **3h**. A IMDB do Rafael mostra **4h**. É um stepping que a documentação pública não descreve [fato + dedução].

---

## 1. Os blocos do chip que participam do login

| Bloco (nome da TI) | Faz o quê no login | Quem comanda | Fonte |
|---|---|---|---|
| Receptor do link + decodificação de CSR | Decide, pelo endereço de destino, se o pacote vai para a autoresposta da ROM, para o agente de gerenciamento, para os agentes de comando ou para a ARF | Hardware | [fato, DS 13-1] |
| Agente de gerenciamento ("MOAF") | Aceita a escrita de 8 bytes, monta sozinho a leitura de bloco de 32 bytes do ORB (fila MTQ), recebe a resposta na MRF | Hardware; o firmware só arma (MAgtVld) e libera (MAgtBsy = 0) | [fato, DS 3-16, 7-3, 7-4] |
| Gerente de transações (TrMgr) | Temporizador de split, retentativas de busy, status de fim/erro de cada fila (registrador 60h, 64h–6Ch) | Hardware; parâmetros no 28h | [fato, DS 3-12, 3-20, 6-1] |
| ATF/ARF | Pacotes que o **firmware** monta: leituras do EUI-64, resposta de login, bloco de status | Firmware (registradores 70h–78h) | [fato, DS 4-2, 3-22; FW HEX BBC9C, BC02C] |
| Agentes de comando ("COAF", 4 logins) | Depois do login: AGENT_STATE, AGENT_RESET, ORB_POINTER, DOORBELL, busca automática dos ORBs de comando | Hardware; o firmware atribui o node ID do iniciador (50h) e liga CAg0Vld | [fato, DS 7-1 a 7-3] |

O status block **de dados** (DTF/DRF) pode ser automático (DS §8.3), mas o do **login** é escrito pelo firmware pela ATF [fato, DS Fig. 7-2, p. 7-5: "The login response and status is sent through the ATF"; FW HEX B259C monta os 8 bytes e chama dfi+0x44 = WriteRequest em B260E].

---

## 2. Sequência completa do login, pacote por pacote

O endereço vem da Config ROM: entrada `54 004000` (Management_Agent, deslocamento CSR em quadlets) → FFFF F000 0000 + 4 × 0x4000 = **FFFF F001 0000** [fato, FW HEX BAA89; links/03 §3]. O registrador 48h do chip guarda o **mesmo** deslocamento (0x4000 quadlets) [fato, FW HEX BA9BE escreve 0x00004000; DS 3-17: deslocamento em quadlets a partir de FFFF F000 0000, mínimo 0x4000, padrão 0x4000]. As duas escritas ficam na mesma função (BA98C), então coincidem por construção [dedução].

| # | Quem → quem | Pacote | Campos | Ack/efeito esperado | Fonte |
|---|---|---|---|---|---|
| 1 | PC → scanner | **Escrita de bloco, tcode 0x1** | destino = 0xFFC0 + node do scanner (bus 3FF local; logs: node 0, às vezes 1); deslocamento **0xFFFF F001 0000**; **data_length = 8**; extended_tcode 0; dados = [node_ID do PC (16 bits) + ORB_hi (16)] e [ORB_lo (32)] | Chip responde **ack_complete** (Ackpnd = 0) e liga **AgntWr** | [fato, DS 7-3, 13-2; SBP-2 para o formato do ponteiro] |
| 2 | Scanner → PC | Leitura de bloco, tcode 0x5, **32 bytes**, tLabel reservado 10_1000, pela MTQ | destino = endereço do ORB | O PC responde ack_pending | [fato, DS 4-2 §4.2.2, 4-9] |
| 3 | PC → scanner | Resposta de leitura de bloco, tcode 0x7, 32 bytes (o ORB de LOGIN) | — | Chip grava na MRF em formato curto (MShtFmt = 1), liga **MAgtBsy** e **MOREnd** | [fato, DS 7-4, 4-10] |
| 4 | Firmware | Lê 11 quadlets da MRF (84h) | — | — | [fato, FW HEX B1FC3–B1FDC] |
| 5 | Scanner → PC | 2 leituras de quadlet, tcode 0x4, em FFFF F000 040C e FFFF F000 0410 (EUI-64 do PC) | Pela ATF (firmware) | Respostas na ARF, ATFEnd | [fato, DS Fig. 7-2; FW HEX B20AD–B2149] |
| 6 | Scanner → PC | Escrita de bloco de **12 bytes** no endereço login_response do ORB | `000C0000`, `0000FFFF`, `F0010040` (login_ID 0, agente de comando FFFF F001 0040) | — | [fato, FW HEX B226E–B22AE] |
| 7 | Firmware | 4Ch = 0x4010, 50h = node do PC + WrNdID, CAg0Vld = 1, AgntWr na máscara | — | Agente de comando 0 ativo para esse PC | [fato, FW HEX BC3AC–BC500] |
| 8 | Scanner → PC | Escrita de bloco de **8 bytes** na status_FIFO do ORB | 1º quadlet `(0x4100 \| status) << 16 \| ORB_hi`; 2º = ORB_lo | — | [fato, FW HEX B259C–B260E] |
| 9 | Firmware | **44h: MAgtBsy = 0 e DrBSnp = 0** (BC60C) | — | Agente pronto para outro ORB de gerenciamento | [fato, FW HEX B2616 → BC60C] |

Tempo-limite que o PC aplica: a ROM anuncia `3A 000A08` (Unit_Characteristics): mgt_ORB_timeout = 0x0A × 500 ms = **5 s**, ORB de **8 quadlets** [fato, FW HEX BAA90; unidades conforme SBP-2]. O CORB_Size do 44h também é 8 [fato, leitura 7/dez: `0x108c = 9008h`]. Os dois batem [dedução].

Detalhe da ROM que não bloqueia o login: o quadlet 2 do bus info block é `00FF2000` (copiado do exemplo da TI, DS Fig. 5-1). Isso dá max_rec = 2 (cargas de no máximo 8 bytes nas escritas **para** o scanner) e link_spd = 0 (S100) [fato, FW HEX BAA3E; decodificação pela IEEE 1212/1394a = dedução]. A escrita do agente tem exatamente 8 bytes e cabe. A resposta e o status são escritos **pelo** scanner, então valem os limites do PC [dedução]. Fica registrado porque um host mais exigente poderia limitar velocidade ou tamanho por causa disso. Não é o defeito.

---

## 3. Quando o chip responde ack_busy, ack_type_error, ou ignora a escrita no agente de gerenciamento

### 3.1 Configuração que decide a coluna da tabela (lida ou deduzida)

| Bit | Onde no console | Valor atual | Efeito | Fonte |
|---|---|---|---|---|
| ErrResp (08h TI14) | `0x1014` & `0002h` | 0 | Erros respondidos com **código de ack**, sem pacote de resposta | [fato, DS 3-7; leitura 7/dez C500h] |
| StErPkt (08h TI15) | `0x1014` & `0001h` | 0 | Pacotes com erro **não** são guardados na ARF | idem |
| Ackpnd (08h TI18) | `0x1010` & `2000h` | 0 (padrão CA00h; o firmware não escreve esta metade) | Escrita aceita → ack_complete | [fato, DS 3-8; FW: nenhuma máscara do 08h além de TI4/TI7/TI10, `regconst.py`] [dedução quanto ao valor: `0x1010` nunca foi lido] |
| MAAckConf (08h TI19 = 18h TI14) | `0x1010` & `1000h`; `0x1034` & `0002h` | 0 | Agente ocupado → **ack_busy_X** (com 1 seria ack_conflict_error) | [fato, DS 3-8, 3-10] |
| MAgtVld (44h TI0) | `0x108c` & `8000h` | 1 | Tabela 3.2 vale | [fato, leitura 9008h] |
| MAgtBsy (44h TI1) | `0x108c` & `4000h` | 0 | Agente livre | idem |
| Bsy0 (08h TI4) | `0x1014` & `0800h` | 0 | Sem busy forçado | [fato, leitura C500h] |
| TrEn (08h TI5) | `0x1014` & `0400h` | 1 | Link acordado, manda acks | idem |

### 3.2 Tabela do agente de gerenciamento (paráfrase de DS 13-2, coluna ErrResp/StErPkt = 0/0)

| Pacote do PC em FFFF F001 0000 | Condição | Ack que o PC recebe | O que fica no chip |
|---|---|---|---|
| Escrita de bloco, 8 bytes | MRF não cheia **e** MAgtBsy = 0 | **ack_complete** (0x1) | AgntWr; busca do ORB; MOREnd; MAgtBsy = 1 |
| Escrita de bloco, 8 bytes | MAgtBsy = 1 (MRF cheia ou não) | **ack_busy_X** (0x4) [ack_conflict_error (0xC) se MAAckConf = 1] | **nada novo** (sem bit de interrupção para isso) |
| Escrita de bloco, 8 bytes | MRF cheia (MRFFul), MAgtBsy = 0 | **ack_busy_X** | nada novo |
| Escrita de tamanho ≠ 8 (inclui **escrita de quadlet**, tcode 0x0) | — | **ack_type_error** (0xE) | **nada** (sem bit, sem ARF) |
| Leitura de bloco de 8 bytes | — | ack_pending + resposta automática | autoresposta (ARTxEd/ARErr no 60h) |
| Leitura de tamanho ≠ 8 | — | ack_type_error | nada |
| Leitura com a autoresposta ocupada | — | ack_busy_X | nada |
| Lock ou outro tcode | — | ack_type_error | nada |

**Observação do DS:** a tabela só vale com MAgtVld = 1 [fato, DS 13-2, nota].

### 3.3 Condições gerais (fora da tabela) que também recusam ou somem com a escrita

| Condição | O que o PC vê | Rastro no chip | Fonte |
|---|---|---|---|
| **MAgtVld = 0** (ou 48h diferente do que a ROM anuncia) | Endereço FFFF F001 0000 cai em "outro endereço de agente": **ack_complete**, pacote vai para a **ARF**. Não há busca de ORB. O PC espera 5 s e o login dá timeout | **ARFRxd** (0Ch TI25) e **ARFThere > 0** (30h). O firmware não lê a ARF fora de respostas (BB21C) e o ARFRxd está fora da máscara → ficam presos até o próximo bus reset | [fato, DS 13-1, 13-4 (13.1.4.8), 3-9; FW HEX BADE4 máscara sem ARFRxd] |
| **Bsy0 = 1** | **ack_busy_X para todo pacote** (inclusive leituras da ROM) | `0x1014` & `0800h` | [fato, DS 3-7]. O firmware liga Bsy0 no construtor, no BACDC e por ~2 ticks em todo bus reset (HEX B1C85 → B335C; B1D1D espera 2; B1D2A → B33DC desliga) [fato]. Fora dessas janelas é 0 [fato, leitura 7/dez] |
| **TrEn = 0** | **Nenhum ack** (o link não acorda) | `0x1014` sem `0400h` | [fato, DS 3-7]. O firmware nunca escreve TrEn [fato, `regconst.py`] |
| FIFO de recepção transbordou | ack_busy_X | **SntRj** (0Ch TI8) | [fato, DS 3-9] |
| CRC de cabeçalho errado | **Nenhum ack** (o pacote é descartado) | **HdrErr** (0Ch TI11) | [fato, DS 3-9; comportamento sem ack = IEEE 1394, dedução] |
| CRC de dados errado | ack_data_error (0xD) | nada documentado | [dedução, IEEE 1394; o DS não detalha] |
| Pacote para outro node ID (o PC usa um node antigo) ou outro bus | **Nenhum ack** (o link ignora pacotes que não são para ele). Na prática o OHCI do PC descarta antes os pedidos de geração velha | nada | [dedução, IEEE 1394; DS 3-11: o link usa NodeNum do 24h como NodeID] |
| Durante o bus reset / antes de IDVal = 1 | Não há pacotes assíncronos | — | [fato, DS 3-7 IDVal; dedução] |
| **ROMValid = 0** | Leituras da ROM recebem **ack_tardy** (0xB) e o PC não chega a enumerar | `0x11f0` sem `4000h` | [fato, DS 3-38, 5-2]. O DS não diz que ROMValid trava o agente; MAgtVld é o único "liga/desliga" documentado do agente [dedução] |
| Config ROM com CRC errado | **O chip não confere CRC.** É o PC quem pode recusar a ROM e não mandar o login | nenhum | [dedução; DS 5-1/5-2 não falam em verificação] |
| Segunda escrita **durante** a busca (entre o ack da 1ª e a resposta do ORB) | **Não documentado.** Pelo fluxograma, o MAgtBsy só vai a 1 quando a resposta chega | — | [fato, DS 7-4; o resto é lacuna] |

Retentativas do lado do chip (quando é **o scanner** que recebe busy do PC, por exemplo na busca do ORB): RetryInterval 8 ciclos (1 ms), RtryLmt 0xE, SplitTimeOut 0x3E80 ciclos (2 s) [fato, FW HEX B7077 escreve 0x3E8008E0; DS 3-12]. O chip só usa o protocolo de retentativa simples (busy_X) [fato, DS 1-2]. Se o segundo pulso de reset do construtor zerar o chip, vale o padrão 0x032008E0 (100 ms de split); a leitura `inw reg 0x1054` responde (links/03 §1.3).

Status que o próprio chip grava na MRF quando a busca do ORB falha [fato, DS 4-11, tabela 4-10; DS 6-1 diz que mesmo sem resposta entra um pacote "fantasma" com status]: 2 = ack diferente de complete/busy/pending; 3 = sem ack; 7 = esgotou as retentativas; Ah = resposta com rcode de erro; Bh = sem resposta no split time; Ch = removido por bus reset. Esse pacote também gera MOREnd e liga MTErr; o firmware imprime "ifi MTERR" (HEX B5706).

---

## 4. Registradores de configuração do link: o que cada bit faz no login e onde o firmware mexe

### 4.1 Controle (08h), portas `0x1014` (TI 0–15) / `0x1010` (TI 16–31)

| Bit | Padrão | Firmware | Papel no login | Fonte |
|---|---|---|---|---|
| IDVal (TI0) | hw | só lê | Dados do 24h (node, bus) válidos | [fato, DS 3-7] |
| RxSId (TI1) | 1 | não escreve | Recebe pacotes de self-ID; o link confere e preenche BRFErr_Code | [fato, DS 3-7, 3-11] |
| **Bsy0 (TI4)** | 0 | **liga**: construtor B6FFC–B700D e B7049–B7058; BACDC (BAD1E); BAF1C (BAF5E–BAF66); suspensão em todo bus reset (B335C, de B1C85). **desliga**: fim do BACDC (BAEB2–BAF04); retomada (B33DC, de B1D2A) | ack_busy_X a tudo enquanto ligado | [fato, refs. a HEX D4DE8] |
| **TrEn (TI5)** | 1 | **nunca** escreve | Sem ele, sem acks | [fato, DS 3-7; `regconst.py`] |
| **ACArbOn (TI7)** | 0 | **liga** no BACDC (BAD7D–BAD83) | Arbitragem acelerada 1394a; não muda o agente | [fato] |
| RstTr (TI10) | S/C | escreve em BC5AC (junto com Dead0 no 5Ch) | Zera ATF/ARF/CTQ/CRF/MTQ/MRF de uma vez | [fato, DS 3-7; FW BC5D6] |
| ErrResp / StErPkt (TI14/15) | 0/0 | não escreve | Escolhe a coluna 0/0 das tabelas de ack | [fato] |
| SplTrEn / RetryEn (TI16/17) | 1/1 | não escreve | Transações divididas e retentativa automática no transmissor | [fato, DS 3-8] |
| Ackpnd (TI18) | 0 | não escreve | ack_complete nas escritas aceitas | [fato] |
| MAAckConf (TI19) | 0 | não escreve | busy em vez de conflict com MAgtBsy | [fato] |

### 4.2 Demais registradores do caminho do login

| Reg. | Portas | Boot (construtor B6FBC / primeira energização BACDC) | Interrupção / eventos | Fonte |
|---|---|---|---|---|
| 0Ch Interrupt | `0x101c`/`0x1018` | B705E: escreve FFFFFFFF (limpa tudo) | Tarefa ServiceIsr: espera Int = 1 (B556B), tira um retrato do 60h (B557B) e do 38h (B55AA), **escreve de volta o valor lido** (B55D8–B55F7), o que limpa todos os bits ligados, **inclusive os fora da máscara** | [fato] |
| 10h Mask | `0x1024`/`0x1020` | BACDC (BADE4–BAE47): **A80000BDh** = Int, Breset, Endslf, ATFEnd, MOREnd, CORend, DTFEnd, DRFEnd, AgntWr | Login (BC3AC, BC4A0): liga AgntWr de novo. **Logout (BC50C, de B23E2): tira AgntWr da máscara** (`00BCh` em `0x1020`) | [fato] |
| 24h Bus Reset | `0x104c`/`0x1048` | — | Lido a cada fim de self-ID (BAB6F); BRFErr_Code ≠ 0 → `[0x60900] = 1` → ORBs descartados | [fato; 01 §3] |
| 28h Time Limit | `0x1054`/`0x1050` | B7077: 0x3E8008E0 | — | [fato] |
| 38h MRF Status | `0x1074` | B7134: MRFClr | Retrato na ISR; teste de MRFEmp (B571F); MRFClr em BB3FC (função não suportada B2549, MAN TX ERROR B26CB) | [fato] |
| **44h ORB Fetch** | `0x108c`/`0x1088` | **MAgtVld = 1** no BACDC (BAE4A–BAEA1); nunca mais desligado (única referência) | **MAgtBsy**: testado em BB0DC (com MAgtBsy = 1 não rearma o CAg0Rdy); **zerado junto com DrBSnp em BC60C** (de B2616 fim do status, B268A, B26D3 MAN TX ERROR). CAg0Vld ligado no login (BC445). CAg0Rdy rearmado em BB158/BC745 | [fato] |
| 48h Mgmt Agent | `0x1094`/`0x1090` | Set configuration (BA9BE): 0x00004000 | — | [fato] |
| 4Ch Command Agent | `0x109c`/`0x1098` | Set configuration (BA9E2): 0x00010040 (= FFFF F004 0100, não anunciado) | Login (BC3AF): **0x00004010** (= FFFF F001 0040, o que vai na resposta) | [fato] |
| 50h Agent Control | `0x10a0` | — | Login (BC3D3–BC421): Agent_NodeID = node do PC + WrNdID; logout (BC56F): AgntVld | [fato] |
| 5Ch Agent Status | `0x10bc`/`0x10b8` | — | ISR (B57E4) DrBClr0; BB13B testa DrBll0; BC387 Rst0 (agent reset, BC35C); BC5B4 Dead0 | [fato] |
| 60h Transaction Timer | `0x10c4`/`0x10c0` | — | Retrato na ISR (B557B); **Read/WriteRequest escrevem HldTr (BBE38) e depois RlsTr (BBFF1) com o campo TimrNo = 0x40** | [fato; valor do campo: ver 7.3] |
| 8Ch / F8h / FCh | `0x1118`…, `0x11f0`…, `0x11f8`… | Carga da ROM (B75CC–B772C), ROMValid no fim | — | [fato; links/03 §3] |

**Correção para o guia do console** [dedução, pela desmontagem acima]: a "suspensão" feita a cada bus reset (B335C) **não** escreve a máscara do chip (10h). Ela liga Bsy0 e mascara a IRQ no 8259 da CPU (B71DC). Então `0x1020` não deve aparecer como `0000h` depois de um bus reset, como sugere a linha de `0x1020` em `firewire-teste-pelo-console.md` §3.1. O esperado é `00BDh`, ou `00BCh` depois de um logout.

**Anomalia que limita "ausência de linha no console = evento não aconteceu"** [fato, logs + FW]: no 1094, todo "pfi1 bus reset" chama B1C7C, que imprime "pfi1 re-initializing" sem teste de nível. Nos logs de 7/dez essa linha nunca segue um bus reset (01 §6 chegou à mesma observação e conclui que o 1335 mudou o tratamento). Por isso, os indicadores **de registrador** da seção 7 valem mais que a falta de uma linha. Recomenda-se também `show trace` (só leitura) depois do teste.

---

## 5. Relação com o CSR anunciado na ROM

- ROM: `54 004000` → agente de gerenciamento em FFFF F001 0000; o registrador ocupa 8 bytes (F001 0000–0007) [fato, FW HEX BAA89; tamanho 8 = DS 13-2].
- Chip: 48h = 0x4000 quadlets → o mesmo endereço [fato, FW BA9BE; DS 3-17].
- Agente de comando 0, depois do login: 4Ch = 0x4010 → FFFF F001 0040 (AGENT_STATE +0, AGENT_RESET +4, ORB_POINTER +8, DOORBELL +10h, UNSOLICITED_STATUS_ENABLE +14h) [fato, DS Fig. 7-1, p. 7-1; FW BC3AF]. A resposta de login anuncia o mesmo endereço (`F0010040`) [fato, FW B22AE].
- Antes do login, o 4Ch aponta para FFFF F004 0100 (0x00010040 quadlets). Nada anuncia esse endereço e o CAg0Vld = 0 [fato]. Escritas lá vão para a ARF (DS 13-1) [dedução].
- O DS reserva FFFF F001 0000 em diante para os agentes e manda o resto da faixa para a ARF [fato, DS 13-1]. Não há sobreposição entre os 8 bytes do agente de gerenciamento (F001 0000) e o bloco de 20h do agente 0 (F001 0040) [dedução].

---

## 6. Erratas e diferenças de revisão (pesquisa de 8/dez)

| Item | O que diz | Relevância aqui | Fonte |
|---|---|---|---|
| **SLLZ012**, jan/2002, "Errata for the 1394 Physical Layer Devices" (inclui TSB43AA82 e TSB43AA82A) | Em teste de laboratório, o PHY receptor pode travar se o vizinho for desligado ou desconectado **enquanto transmite**. Ele vê o bus reset mas não completa os self-IDs. Depois disso não responde a novos bus resets, e o nó recém-ligado fica gerando bus resets sem parar. Saída: reset forte do PHY (bit SWR no registrador do PHY, ou /RESET, PD, ou desligar e religar). Software pode detectar a falta de "self-ID completo" em 1,5 ms. A TI diz que versões futuras corrigiriam | **Baixa.** Nos logs de 7/dez, todo bus reset termina com self-ID e "error code 0h", e não há bus resets em série [dedução]. O firmware 1094 não implementa o vigia de 1,5 ms: o único acesso ao PHY é o registrador 1 (BABDC) [fato]. Desligar e religar o scanner já cobre a saída de hardware | [fato: ti.com/lit/pdf/sllz012, p. 1, lida via Firecrawl] |
| **Revisão do silício** | Os dois manuais (SGLS221 "A-EP" e a cópia T1 do manual sem "A") dizem "revision fixed to 3h". A IMDB do Rafael mostra **4h**; a do Vagner, 3h | Há um stepping 4 sem descrição pública. Não se sabe se ele corrige o SLLZ012 nem se muda o agente. O firmware aceita qualquer revisão: compara só `& 0xFFFFFFF0` com 0x43008200 (B7381) | [fato: DS 3-6; T1 via Firecrawl, linha "revision is fixed to 3h"; logs de boot "(4h)"/"(3h)"] |
| Página de produto da TI (TSB43AA82A, obsoleto) | Lista só o datasheet e o SLLZ012 como erratas | Não há errata pública do **link** nem do agente SBP-2 | [fato: ti.com/product/TSB43AA82A, lida via Firecrawl em 8/dez] |
| SLEA072A (2008) | Dano por sobretensão "late-Vg" em PHYs 1394 da TI | Modo de falha, não errata. Já está em F5 de `hipoteses.md` | [fato, fontes-ti T4] |
| Inconsistências do próprio manual (tipo errata de documento) | Texto do MAgtBsy truncado na cópia sem "A"; descrição do ShortLog invertida (diz que 1 = formato longo); MTQAFl/CTQ "mostra tamanho − 1" | Só cuidado de leitura. Nenhuma muda a tabela de acks | [fato, DS 3-13, 3-14, 3-38; T1] |

Não encontrei relato público (fóruns, Linux `sbp2.c`) de defeito do agente de gerenciamento do TSB43AA82. As quirks do Linux para pontes TI citam o TSB42AA9, outra peça, e agem depois do login [dedução, conhecimento do código; não conferido de novo hoje].

---

## 7. Leituras `inw reg` logo depois do "Ativar" (sem escrever nada)

Regras do guia do console continuam valendo: só `inw reg`, minúsculas, um por linha, picocom gravando, **não mexer no cabo** entre o "Ativar" e o fim das leituras. Todas as portas abaixo são de registradores só de leitura ou de status. A única com efeito colateral é `0x1008`, que apaga o flag AckVld, que o firmware não usa [fato, DS 3-7]. **Não ler** 0x1100–0x1114, 0x1158–0x115C, 0x11F8–0x11FC (consomem fila).

### 7.1 Ordem (os bits que somem primeiro vêm antes)

| # | Digitar | Por que nesta ordem |
|---|---|---|
| 1 | `inw reg 0x1018` | Bits presos fora da máscara (ARFRxd, TxExpr). Somem na próxima interrupção atendida (bus reset, AgntWr…) |
| 2 | `inw reg 0x101c` | Idem (HdrErr, SntRj, CmdSlf) |
| 3 | `inw reg 0x108c` | MAgtBsy (persiste até o firmware liberar) |
| 4 | `inw reg 0x1088` | DrBSnp/CAg0Vld (histórico desde o último reset do chip) |
| 5 | `inw reg 0x1074` | MRF: ORB parado? (zera em bus reset) |
| 6 | `inw reg 0x1064` | ARF: pedido mal endereçado parado? (zera em bus reset) |
| 7 | `inw reg 0x10c4` | Fim/erro da busca do ORB (MT*), das transmissões do firmware (AT*), da autoresposta (AR*) |
| 8 | `inw reg 0x10c0` | Retentativas e **TimrNo** |
| 9 | `inw reg 0x10c8`, `inw reg 0x10cc`, `inw reg 0x10d0`, `inw reg 0x10d4`, `inw reg 0x10d8`, `inw reg 0x10dc` (um por linha) | Status do temporizador escolhido por TimrNo (64h/68h/6Ch): destino, deslocamento, tcode, retentativas. Zeram em bus reset |
| 10 | `inw reg 0x1014` | Bsy0 = 0? TrEn = 1? |
| 11 | `inw reg 0x1048` e `inw reg 0x104c` | BRFErr_Code, NodeSum, NodeNum do scanner |
| 12 | `inw reg 0x1098`, `inw reg 0x109c`, `inw reg 0x10a0` | Login já aceito alguma vez? (não zeram em bus reset) |
| 13 | `inw reg 0x1020` | `00BDh` normal; `00BCh` = houve logout |
| 14 | `inw reg 0x1008` | ATAck: último ack recebido pelo que o firmware transmitiu (zera em bus reset) |
| 15 | `inw reg 0x1010` e `inw reg 0x1034` | Confirma Ackpnd = 0, MAAckConf = 0 (CA00h; 4000h ou 4100h) |
| 16 | `show trace` (só leitura) | Procurar AGENT_WRITTEN, SBP, MTERR, TX ERROR, "read empty MRF" que a tela possa ter perdido |

### 7.2 Como ler cada valor

| Leitura | Valor | Significado | Rótulo |
|---|---|---|---|
| `0x1018` | `0040h` (ARFRxd) | Chegou um **pedido** do PC que foi para a ARF, não para o agente | [fato, DS 3-9] |
| `0x1018` | `0002h` (TxExpr) | O transmissor do chip desistiu de mandar um pacote | [fato, DS 3-10] |
| `0x1018` | `0001h`/`0020h` (AgntWr/MOREnd) | Raro ver: o firmware os limpa na hora. Se aparecerem, a ISR **não está rodando** (XINT/IRQ8) | [dedução, FW B553D–B55F7] |
| `0x101c` | `0010h` (HdrErr) | Pacotes para este nó chegaram com CRC de cabeçalho errado → camada física | [fato, DS 3-9] |
| `0x101c` | `0080h` (SntRj) | O chip mandou busy porque a fila de recepção encheu | [fato, DS 3-9] |
| `0x101c` | `1000h` (CmdSlf) | O PC escreveu em RESET_START (FFFF F000 000C) | [fato, DS 3-9] |
| `0x108c` | `9008h` | Agente armado e livre | [fato, DS 3-16] |
| `0x108c` | **`D008h`** (MAgtBsy) | **Um ORB foi buscado com sucesso e o firmware não o terminou.** A partir daí **toda** nova escrita de login recebe **ack_busy_X**. É o caso "o login chegou e o hardware passou a recusar". Persiste a bus resets | [fato, DS 3-16, 7-4, 13-2; dedução] |
| `0x108c` | `1008h` (sem MAgtVld) | Agente desarmado: escritas de login viram ARF com ack_complete (ver ARFRxd) | [fato, DS 13-2 nota, 13-4] |
| `0x1088` | **`0F00h`** | Padrão: **nenhum ORB de gerenciamento concluído** (BC60C não rodou) desde o último reset do chip | [fato, DS 3-16 padrão 1008 0F00h; FW BC60C] |
| `0x1088` | **`0700h`** | Pelo menos um ORB de gerenciamento foi concluído ou abortado com "MAN TX ERROR" (o firmware zerou DrBSnp ao liberar) | [fato, FW BC610–BC672; dedução] |
| `0x1088` | `8700h` | Login aceito, agente de comando 0 armado (CAg0Vld) | [fato, FW BC445] |
| `0x1074` | `1000h` | MRF vazia | [fato, DS 3-14] |
| `0x1074` | Emp apagado, `valor & 01FFh` > 0 | ORB (ou pacote "fantasma" de erro) **parado** na MRF. Com MAgtBsy = 1: descarte pelo firmware (01 R2/R3) | [fato + dedução] |
| `0x1074` | `8000h` (MRFFul) | MRF cheia → ack_busy_X para novos logins | [fato, DS 3-14, 13-2] |
| `0x1064` | `valor & 01FFh` > 0 | Quadlets na ARF. Com ARFRxd = 1 e sem login: o PC escreveu num endereço que o agente não reconheceu | [fato, DS 3-13] |
| `0x10c4` | `FA00h` | Tudo terminado, sem erro (padrão) | [fato, DS 3-20] |
| `0x10c4` | `0010h` (MTErr) | O chip **aceitou** a escrita (houve ack_complete), tentou buscar o ORB e falhou. Ver o status do pacote fantasma (DS 4-11) | [fato, DS 3-20, 6-1] |
| `0x10c4` | `1000h` apagado (MTTxEd = 0) | Busca do ORB **em andamento** (espera até 2 s de split) | [fato, DS 3-20] |
| `0x10c4` | `0020h` (ATErr) | Uma transmissão do **firmware** (EUI-64, resposta, status) falhou | [fato] |
| `0x10c4` | `0002h` (ARErr) | Uma autoresposta (ROM ou leitura de agente) falhou | [fato] |
| `0x10c0` | `1000h` (MTRtry) / `2000h` (ATRtry) / `0200h` (ARRtry) | Retentando porque o **PC** respondeu busy | [fato, DS 3-20, 3-21] |
| `0x10c0` | **`0040h` no campo `00F0h`** | O firmware chegou a transmitir algo depois do último bus reset (só faz isso no login: EUI-64, resposta, status) | [fato: DS 3-21 zera em bus reset; FW BBE38/BBFF1] [dedução: o firmware não transmite em outra situação ociosa] |
| `0x10c8`…`0x10dc` | tudo `0000h` | Nenhuma transação do temporizador selecionado desde o bus reset | [fato, DS 3-21] |
| `0x10c8`…`0x10dc` | ≠ 0 | Destino (node do PC), deslocamento (FFFF F000 040C/0410 = leitura do EUI-64; outro = resposta ou status), tcode, contador de retentativas | [fato, DS 3-21, 3-22] |
| `0x1014` | `0800h` ligado | Bsy0 preso: o chip manda busy a tudo (o firmware ficou suspenso) | [fato] |
| `0x1048` | `valor ÷ 4096` ≠ 0 | BRFErr_Code ≠ 0 → o firmware descarta ORBs em silêncio (`[0x60900]`) | [fato, DS 3-11; 01 R3] |
| `0x1098`/`0x109c` | `0040h`/`0001h` | Nunca houve login aceito desde o último set configuration | [fato, FW BA9E2] |
| `0x1098`/`0x109c` | `4010h`/`0000h` | Houve login aceito | [fato, FW BC3AF] |
| `0x10a0` | `FFFFh` / `FFC0h + node` | Ninguém logado / node do PC que logou | [fato, DS 3-17; FW BC3D3] |
| `0x1008` | `valor & 00F0h` ÷ 16 | Último ack que o PC deu a um pacote da ATF: 1 = complete, 2 = pending, 4 = busy_X, 0xD = data error, 0xE = type error (códigos IEEE 1394) | [fato, DS 3-7; códigos = IEEE 1394] |

### 7.3 Ressalva sobre o TimrNo

O firmware escreve no 60h a máscara HEX D4EE4 = 0x00000040 junto com HldTr/RlsTr [fato]. Pela numeração de bits da TI (TI24 = bit mais alto do campo de 4 bits), 0x40 dá TimrNo = **4 (CTQ)**, não 2 (ATF), que seria o esperado para pedidos do firmware [dedução]. Ou minha conversão está errada, ou o firmware segura o temporizador errado. Para o diagnóstico isso não importa: o campo é 0 depois de todo bus reset e só deixa de ser 0 quando o firmware transmite. Mas os registradores 64h–6Ch vão mostrar o temporizador **4**, e não as leituras do EUI-64. **Não verificado.**

### 7.4 Matriz de decisão

| Padrão depois do "Ativar" | Conclusão provável | Próximo passo |
|---|---|---|
| **Nada**: sem ARFRxd/HdrErr/SntRj; `9008h`; `0F00h`; MRF e ARF vazias; `FA00h`; TimrNo 0; sem linha no console nem no `show trace` | A escrita de 8 bytes **não chegou ao agente** como pacote válido para este nó, **ou** foi recusada com **ack_type_error** (que não deixa rastro), **ou** o Windows nem a enviou (por exemplo, rejeitou a ROM) | Só o lado do PC distingue. Linux com o console gravando, ou `firewire-request` de 8 bytes com aprovação (01 §7). No Windows, um analisador 1394 |
| ARFRxd + ARFThere > 0, sem AgntWr | O PC escreveu, mas **fora do agente** (endereço errado, ou MAgtVld = 0 naquele instante) | Comparar com a ROM que o PC leu; conferir `0x108c` |
| HdrErr | Pacotes corrompidos → PHY, cabo, 3,3 V, terra (F1/F2/F5) | Trocar porta/cabo com tudo desligado; medições do estudo do chip |
| SntRj ou MRFFul | Busy por fila cheia | Ver se o firmware está drenando (ISR viva?) |
| **MAgtBsy = 1** (`D008h`), MRFThere > 0 | **Login chegou, ORB foi buscado, o firmware não o tratou; daí em diante o hardware responde ack_busy_X** | Ver BRFErr (`0x1048`) e o console; é a assinatura de 01 R2/R3 ou de uma trava nova do 1335 |
| MTErr/MTRtry | Escrita **aceita**; a busca do ORB no PC falhou ou levou busy | Lado do PC (OHCI, driver) ou transmissão do scanner |
| `0700h`/`8700h`, TimrNo `0040h`, ATAck presente | O firmware processou o ORB e transmitiu | Ler o console: função, status SBP-2; seguir para os comandos SCSI |

---

## 8. Limites

- Todo o comportamento do chip vem do manual da variante **A-EP** (SGLS221). A cópia do manual sem "A" (T1, só as primeiras 60 páginas lidas hoje) bate nos pontos conferidos: Version/Revision, padrão do 08h, Bsy0, MAAckConf, MAgtBsy. A tabela de acks do cap. 13 **não** foi conferida na T1.
- O firmware estudado é o pacote 6G_1094. O scanner roda o Executable 1335, que já mostrou outro tratamento de bus reset (01 §6). Os endereços HEX valem para o 1094.
- Não se sabe se o pulso no bit 5 de 0x17FE reseta o chip. Se resetar, o indicador `0x1088` conta "desde o último BACDC" (boot, auto bus reset, `test im`). Se não resetar, conta desde que o scanner foi ligado.
- As leituras das 17h02 de 7/dez (`9008h`, `C500h`, `0006h/7400h`) vieram depois de vários bus resets e não cobrem a tentativa das 16h53 nos bits que zeram em bus reset. Os persistentes (MAgtBsy) cobrem.
- Os códigos de ack (0x1, 0x2, 0x4, 0xB, 0xC, 0xD, 0xE, 0xF) são os da IEEE 1394/1394a, citados de memória e não conferidos hoje na norma.
- Não foi feito nenhum teste no scanner nem no PC para esta nota.

## Fontes

- TI SGLS221 (TSB43AA82A-EP Data Manual, dez/2003), cópia local já registrada em links/03 §0: p. 3-6 a 3-21 (00h–6Ch), 3-23 (8Ch), 3-38 (F8h), 4-2 (tLabel/tCode), 4-9 a 4-11 (MTQ/MRF, status), 5-1/5-2 (ROM), 6-1 (TrMgr), 7-1 a 7-6 (agentes, login; fluxograma 7.2.1 na p. 7-4 = PDF p. 84, conferido como imagem), 13-1 a 13-4 (acks).
- TI SLLZ012, *Errata for the 1394 Physical Layer Devices*, jan/2002 (ti.com/lit/pdf/sllz012, via Firecrawl).
- TI, página de produto TSB43AA82A (ti.com/product/TSB43AA82A, via Firecrawl, 8/dez): só datasheet e SLLZ012 em "Errata".
- T1 (manual TSB43AA82 sem "A", espelho registrado em research/firewire/2026-12-07-fontes-ti.md), páginas 1–60 via Firecrawl.
- Firmware `6G_1094.bin`, desmontado com `tools/links/fwq.py`, `regconst.py`, `regscan.py` e uma varredura de referências às constantes HEX D4DE4–D4EC0 (faixa A0000–D4000, capstone com skipdata). Vtables dfi HEX D432C e pfi HEX D42D4.
- Logs: `logs/console/2026-12-07-1636-1718-console-mudar-trace-arquivo-picocom.txt`, `logs/console/2026-12-07-1648-boot-IMDB-rafael-sci3.txt`.
