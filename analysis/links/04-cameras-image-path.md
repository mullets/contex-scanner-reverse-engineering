# 04 - Câmeras e caminho da imagem: ligações firmware <-> hardware

English version: [04-cameras-image-path.en.md](04-cameras-image-path.en.md)

Escopo: firmware `6G_1094` (imagem plana, "HEX" = endereço no mapa de arquivo, offset no arquivo = HEX - 0x20000, VA = 0x400000 + HEX), placa principal SUCF01, placas de câmera CBE em dois dos quatro conectores de câmera.
Método: só desmontagem estática. Nada aqui foi executado no scanner.

## Resumo (pt-BR)

- A detecção de câmeras no boot (HEX 0x60A6C) é um teste de eco por slot: o firmware escolhe o slot nos bits 5:4 da porta 0x8002, escreve um bit andante no registrador 6 da placa de câmera (porta 0x8004) e espera ler o valor invertido. Slot 0..3 é impresso como A..D. O código não diz qual conector físico (J13..J16) é o slot A: isso exige teste de bancada.
- O FPGA das placas de câmera é carregado em série por uma única rotina (HEX 0x44DE8) com linhas comuns a todos os slots; falha gera 40-75 (status) ou 40-76 (done).
- O erro 30-140..143 nasce em HEX 0x96D0C: mais de 200 ganhos saturados (0x3FF) seguidos ou mais de 1500 no total, por câmera e por cor. Um ganho satura quando o pixel do perfil de luz está abaixo de 1/4 do nível-alvo.
- A verificação percorre as câmeras a partir da A e para na primeira que falha. Logo, 30-141 sozinho indica que a câmera A passou naquela rodada: lâmpada totalmente apagada é improvável (dedução).
- A lâmpada é só uma saída (porta 0x250 bit 2, 0 = ligada). A correção não confere se a lâmpada acendeu; o único retorno é a palavra de status da placa LM.
- "2 piscadas" existe em duas classes diferentes: 30-141 pisca 2x o LED **Wait**; qualquer erro de placa de câmera (40-xx, classe ERR_CB) pisca 2x o LED **Ready**. Por isso desconectar um cabo pode parecer não mudar o código. É preciso anotar qual LED pisca.
- Medir nas placas CBE: +5,3 V (C46), +12 V (C14), +3,3 V (C32), +4,85 V (C125). A pinagem de J13..J16 não está no manual nem no firmware.
- Não use comandos de apagar/gravar/calibrar como teste; a lista de comandos somente-leitura está na seção 7.

## Convenções

- **FATO** = lido no firmware (endereço indicado) ou num arquivo citado. **DEDUÇÃO** = inferência, com a base indicada. **NÃO VERIFICADO** = não estabelecido.
- `man.txt` = texto do manual de serviço (`agents/placa/man.txt`), citado pelo número da linha. `componentes.md` = lista de componentes tirada das fotos.
- "idx" do erro = índice na tabela de erros do firmware; o número impresso é igual ao idx até 204 (`agents/mapa/erros.md`).
- Para reproduzir: `tools/links/l04_adis.py <flat.bin> <rammap.pkl> <start_hex> <len_hex>`.

## 1. Detecção das placas de câmera no boot

### 1.1 Modelo de acesso aos registradores

- FATO: os bits 5:4 da porta 0x8002 escolhem o slot de câmera (0..3) e os bits 3:0 escolhem um índice de registrador da placa de câmera; a porta 0x8004 é o byte de dado. Visto no tratador do comando de console `in cam` (HEX 0x4BA2A..0x4BA53: slot mascarado com 3 e deslocado 4 para a esquerda, índice mascarado com 0xF, depois `in` de 0x8004).
- FATO: o byte de RAM 0x572B4 espelha o slot selecionado no momento (escrito em 0x60AA7 e em cerca de 30 outros pontos, `tools/links/l04_memrefs.py`).
- FATO: o índice de slot n é impresso como a letra `'A'+n` (HEX 0x60C06, 0x60C7A, 0x60CC8).
- DEDUÇÃO: as portas 0x8002/0x8004 ficam num FPGA da SUC atrás do chip select CS6 (E/S 0x8000..0xBFFF, `agents/mapa/portas.md` seção 1.2). Qual chip: NÃO VERIFICADO.

### 1.2 O teste de eco (HEX 0x60A6C, imprime "FPGA CB registers...")

- FATO: a rotina ajusta o índice de registrador para 6 (0x60A86..0x60A8F: zera os bits 0 e 3, liga os bits 1 e 2 da porta 0x8002).
- FATO: ela roda 7 rodadas (contador em `[ebp-0xC]` = 7). Em cada rodada r, escreve `1 << ((r+s) & 7)` em todo slot s = 0..3 (0x60AA2..0x60AD4), depois relê cada slot e exige o **complemento bit a bit** (0x60AFF..0x60B0B). Uma segunda fase escreve o complemento e exige o valor verdadeiro (0x60B40..0x60BA9).
- FATO: uma máscara de encontrados começa em 0x0F; uma divergência zera o bit s (0x60B0D..0x60B1A, 0x60BAB..0x60BB8).
- DEDUÇÃO: como cada slot recebe um padrão diferente dentro de uma rodada, um slot que só espelha outro slot falha. Portanto, o teste confere a decodificação da seleção de slot, além da presença da placa. Um barramento flutuante não consegue devolver o complemento, então um slot desconectado aparece como ausente.
- FATO: imprime " CBs found: " seguido de uma letra por bit ligado (0x60BDC).
- FATO: máscara esperada = `0xFF >> (8 - N)` com N = dword em RAM 0x49120 (0x60C23..0x60C37). ausentes = esperados e não encontrados; inesperados = encontrados e não esperados. Imprime "CBs missing: " e "CBs unexpected: " (0x60C4E, 0x60C9C).
- DEDUÇÃO: N é o número de câmeras do modelo (a mesma variável limita os laços por câmera em 0x96D1A, 0x94D11). Quem a escreve não foi localizado (nenhum armazenamento direto encontrado): NÃO VERIFICADO.
- FATO: os erros só são gerados quando o argumento é diferente de zero (0x60CE3):
  - número de encontradas igual a N e alguma ausente: idx 0x54 = 84 "Camera cables misplaced" (0x60CEE..0x60D12);
  - caso contrário, placas inesperadas, a não ser que RAM 0x4882C tenha um de quatro valores listados: idx 0x93 = 147 (0x60D14..0x60D47);
  - cada bit s ausente: idx 0x23+s = 35..38 "Camera A..D not found" (0x60D58..0x60DB7).
- FATO: valor de retorno 1 só quando nada está ausente e nada é inesperado (0x60DBD..0x60DE0).

### 1.3 Quando ele roda

- FATO: caminho do teste completo de hardware ("Testing hardware...", 0x42EAF): `0x44FA8(0)` carrega os FPGAs e depois chama 0x60A5C, um invólucro de `0x60A6C(1)` (erros habilitados) (0x450CB..0x450CF).
- FATO: caminho curto (0x42F26): verificação de status dos FPGAs 0x450E8, depois `0x60A6C(0)` (sem erros); se isso falhar, os FPGAs são recarregados por `0x44FA8(0)`, que de novo termina em `0x60A6C(1)` (0x42F5E..0x42F6C).
- DEDUÇÃO: nos dois caminhos, uma placa ausente de um slot esperado termina em 40-35..38.
- FATO: o teste de RAM do AMP pula uma câmera cujo erro "not found" já está ativo (0x6126C: consulta do flag idx 0x23+cam).

### 1.4 Ordem dos slots versus numeração dos conectores J13..J16

- FATO: o firmware espera as placas nos **N slots mais baixos** (máscara de N bits baixos). Com N = 2, são os slots A e B.
- FATO: a unidade do dono tem placas em J13 e J14 (enunciado da tarefa); `componentes.md` seção 3 lista J13-J16 como quatro conectores empilhados.
- DEDUÇÃO: os slots A e B são, portanto, os dois conectores J13 e J14, numa de duas ordens. O código não contém designadores de referência, então não decide se A = J13 ou A = J14.
- NÃO VERIFICADO: a correspondência física. Teste de bancada sem gravar nada: dar boot com o console conectado (SIO1, 115200 8N1) e só um cabo ligado, ler a linha " CBs found: " / "CBs missing: ", depois trocar. `in cam <0..3> <reg>` dá a mesma resposta por slot (ver ressalva na seção 7).
- FATO: o erro 84 existe para o caso "número certo de placas, slots errados", o que confirma que a posição do slot importa para o firmware.

## 2. Carga do FPGA da placa de câmera ("Loading FPGA CB...")

- FATO: carregador HEX 0x44DE8, chamado de 0x4506B dentro de "hsu initializing FPGAs" (0x44FA8), só quando o argumento dessa rotina é 0.
- FATO, linhas usadas (todas do lado da SUC):

| Linha (papel pelo uso) | Onde | Código |
|---|---|---|
| pulso de início de configuração | porta 0x2E0 bit 1, levada a nível baixo e depois alto | 0x44E37..0x44E58 |
| clock | porta 0x2E0 bit 0, sobe depois de cada bit de dado | 0x44F85..0x44F8B |
| dado | porta 0x2E0 bits 2..5, os quatro ligados juntos para um bit 1 (máscara 0x3C), bytes enviados com LSB primeiro | 0x44F73..0x44F8D |
| status | porta 0x280 bit 10, precisa ser 1 | 0x44E9E..0x44EAC |
| done | porta 0x280 bit 11, precisa ser 1 | 0x44EB5..0x44EBE |
| pino P3.0 da CPU | passa a saída simples em nível alto durante a carga, restaurado depois | 0x44DFA..0x44E29, 0x44EF9..0x44F0F |

- DEDUÇÃO: os quatro bits de dado são quatro linhas de dado, uma por slot de câmera, todas levando o mesmo fluxo. Base: um fluxo, quatro bits idênticos, quatro conectores. Qual bit vai para qual conector: NÃO VERIFICADO.
- FATO: a carga é **compartilhada**, não por slot: um fluxo, um bit de status e um bit de done para todas as placas. Até 3 tentativas (0x44ECA..0x44ED7), avisos no console "FPGA CB status warning" / "FPGA CB done warning".
- FATO: depois de 3 falhas: bit de status em nível baixo dá idx 0x4B = 75 "FPGA CB status error"; status alto mas done baixo dá idx 0x4C = 76 "FPGA CB done error" (0x44EDD..0x44F3C). A verificação posterior "hsu FPGA CB status check failed" relê a porta 0x280 bit 10 (0x451AD..0x451BA).
- DEDUÇÃO: com um bit de status e um de done para até quatro placas, essas linhas precisam ser wired-AND com pull-ups; uma placa ausente, então, não as seguraria em nível baixo, e a carga informaria sucesso com menos placas. NÃO VERIFICADO no hardware. Se for verdade, 40-75/76 não consegue identificar uma única placa defeituosa, e desconectar uma placa não causa, por si só, 40-75/76.
- FATO: o fluxo vem de um armazenamento de FPGA cuja base é lida por um ponteiro em RAM 0x4B938 (campo -0x90); um contêiner com o número mágico "FXTC" fornece offsets e comprimentos (0x44FB8..0x4503F); sem o número mágico, usam-se offsets legados fixos (0x45041..0x45066). O comprimento é o dword em RAM 0x48810.
- FATO: os arquivos `.fpg` do fabricante se dividem em três segmentos cada, um deles o fluxo da placa de câmera (`agents/fpga/carve.py`, saídas em `agents/fpga/bin/seg/*.cb`). As linhas 27-28 de `sixth.tbl` listam a variante F00 com `SUCA00_0026.fpg` e `SUCA09_0018.fpg`.
- NÃO VERIFICADO: qual dos dois arquivos `.fpg` a unidade SUCF01 contém de fato, e qual é a peça FPGA na CBE.
- FATO: um pulso separado no pino P3.6 da CPU (alto e depois baixo) é emitido por HEX 0x44238 quando o byte de RAM 0x48328 é 0; o comando de console `cam reset` o chama (`agents/mapa/console.md` entrada 161). DEDUÇÃO: linha de reset da placa de câmera.

## 3. Erro 30-140..143 (e 30-240..243): condição exata

### 3.1 A verificação (HEX 0x96D0C, nome de rastreio "dcdCheckAdjustment")

- FATO: cadeia de chamadas: tarefa pad -> 0xA306C (sequência de ajuste) -> 0x9BADC -> 0x9747C ("Loading pixel offset values") -> 0x94CBC (cálculo de ganho) -> 0x96D0C (verificação) (chamadas em 0xA32B2, 0x9BB05, 0x9BB0F, 0x9BB17).
- FATO: para cada câmera 0..N-1, e para cada uma das 3 cores (ou o único canal mono, quando a função em 0x7A5EC devolve diferente de zero), a rotina relê o ganho guardado de cada pixel a partir de início = dword 0x487F4 ao longo de comprimento = dword 0x487F8 (0x96FB8..0x9705C).
- FATO: um ganho igual a **0x3FF** conta como saturado (0x96FE0). Para os tipos de placa 7 e 8 (dword 0x487D8), o valor saturado é 0xFFFF (0x97005..0x97013).
- FATO: ela guarda a maior sequência de pixels saturados consecutivos com a sua posição de pixel, e o total (0x96FF0..0x97052).
- FATO: limiares: maior sequência **> 0xC8 (200)** ou total **> 0x5DC (1500)** (0x970A4, 0x9720C..0x97221, 0x97240..0x97255).
- FATO: índice de erro = tabela em HEX 0xD3F38 indexada por `camera + 4*mode`: {140,141,142,143} para cor, {239,240,241,242} para mono (texto impresso 30-240..243).
- FATO: o erro é gerado com um final formatado no console: " (%d adjacent saturated %s gain values (near pix %d))" ou " (%d total saturated %s gain values)", onde %s é red / green / blue / mono (0x9732F..0x97474, nomes em HEX 0xD3F04).
- FATO: o manual dá os mesmos números: 200 pixels consecutivos ou 1500 no total que não alcançam o nível de branco (`man.txt` 5904).
- FATO: o laço externo começa na câmera 0 e **retorna na primeira câmera que falha** (cada caminho de geração de erro termina em `ret`).
- DEDUÇÃO: 30-141 sozinho significa que a câmera A passou na mesma rodada de verificação. Uma lâmpada totalmente apagada faria a câmera A falhar primeiro e mostraria 30-140.

### 3.2 Como um ganho satura (HEX 0x94CBC)

- FATO (tipo de placa 0, 0x9546C..0x954DB; tipo 2 idêntico em 0x9537A..0x953B9): por pixel, com LP = valor de 8 bits do perfil de luz e L = "Adjustment level" alvo para aquela cor:
  - se LP > (L+2)/4: ganho = (256*L + LP/2) / LP;
  - caso contrário, ganho = 0x3FF.
- FATO: L é 200 para o tipo de placa 2 (0x94D23); no outro caminho, os três níveis são bytes em RAM 0x490FC (0x94D51), impressos como "ccd Adjustment level: (%d,%d,%d)".
- DEDUÇÃO: um ganho satura quando o pixel está mais escuro que cerca de um quarto do branco-alvo.
- NÃO VERIFICADO: o valor do tipo de placa da CBE nesta unidade (dword 0x487D8; nenhum armazenamento direto encontrado). `cam reset` o imprime como "Cam board = %d".

### 3.3 Dados de calibração lidos da flash

- FATO: os flags de validade de perfil são copiados do bloco de parâmetros na RAM (ponteiro em 0x102B4, campos +0x2F8, +0x2FC, +0x2D0, e +0x62C, +0x630, +0x628 para a exposição 1) para RAM 0x4840C, 0x49264, 0x49260 depois que o bloco de perfis passa na validação 0x40F18 (0x3C224..0x3C33C). Console: "mml profile FLASH values valid (expsure 0): mono color fast" ou "mml profile FLASH values are not valid".
- FATO: nomes de blocos nas strings do firmware: **PMB0 / PMB1** (duas cópias do bloco de parâmetros, validadas e restauradas uma pela outra), **PFB** (bloco de perfis, com CRC) e **LPB** (gravação do perfil de luz) (strings de RAM 0x104A8..0x10770). Constante de base padrão dos perfis 0x180000 (0x3C1F5).
- FATO: 0x94CBC escolhe a fonte (0x94DA8..0x94F9D):
  - flags válidos ligados: "ccd Using reference light profile generated by basic calibration..." / "ccd Light profiles detected in FLASH!";
  - flags zerados: "ccd Unable to detect saved light profiles!" + "ccd Using current light profile" (uma linha de fundo nova via 0x865EC).
- FATO: o comando `adjmethod` imprime a regra de combinação em uso: "FLASH_REF", "FLASH_REF + (Avg(CURRENT_LP) - FLASH_NORM)" ou "FLASH_REF + (Med(CURRENT_LP) - Med(FLASH_NORM))" (0x4C4B4..0x4C4D8). A aritmética desse ramo não foi rastreada: NÃO VERIFICADO.
- FATO: os ajustes analógicos também são restaurados da flash antes do ajuste: offsets e ganhos do Wolfson, DAC externo, por câmera (strings "pad Restoring Wolfson offsets (FLASH)(cam %1c)..." 0x1B248..0x1B4F8).

### 3.4 O que falha tanto num caso de vidro sujo quanto num caso de calibração corrompida

- DEDUÇÃO: a verificação só enxerga os ganhos finais. Qualquer causa que deixe mais de 200 pixels adjacentes (ou 1500 no total) de uma câmera e cor mais escuros que 1/4 do alvo dá o mesmo erro:
  - óptica: sujeira no vidro ou na placa branca, lâmpada fraca sobre aquela câmera, câmera mal posicionada (lista do manual, `man.txt` 5907..5925);
  - elétrica: falta de 12 V ou 5 V naquela CBE, linha de dado do cabo com defeito, segmento de CCD morto ou front end analógico com defeito;
  - dados: perfil de referência/normal corrompido no PFB, ou valores errados de ganho/offset/DAC do Wolfson no PMB, que baixam o nível analógico antes mesmo de o perfil ser medido.
- DEDUÇÃO: o final da mensagem no console separa as causas melhor que o LED: uma sequência curta perto de uma posição de pixel numa cor aponta para sujeira ou defeito local; uma sequência cobrindo a câmera inteira em todas as cores aponta para alimentação, cabo, lâmpada ou ajustes analógicos.
- DEDUÇÃO: o log de boot diz qual caminho de dados foi usado ("Using reference light profile..." versus "Using current light profile"). Se o caminho do perfil atual também falhar, os perfis da flash não são a causa.

## 4. Dependência da lâmpada

- FATO: o controle da lâmpada é HEX 0x44858: argumento 1 zera o bit 2 da porta 0x250 (lâmpada LIGADA), argumento 0 o liga (DESLIGADA). O manual dá LME J11 pino 2 "Lamp ON/OFF, LOW = ON" (`man.txt` 8063).
- FATO: a tarefa pts aciona a lâmpada e registra o estado pedido em RAM 0x4EFDC ("pts setting lamp %s", 0x5578C..0x557D5).
- FATO: a sequência de ajuste 0xA306C..0xA3444 não contém chamada a 0x44858 nem leitura de 0x4EFDC (todas as referências a 0x4EFDC estão dentro do pts, 0x557AF..0x5696C). A correção nem comuta a lâmpada nem a verifica.
- FATO: a calibração básica comuta a lâmpada: DESLIGA, captura "Profile (OFFSET)", LIGA (0xA140A..0xA1445).
- DEDUÇÃO: a correção supõe que a lâmpada está ligada e aquecida (pss imprime "pss waiting for warm-up, %d sec"). Uma lâmpada apagada simplesmente produz perfis escuros e o erro 30.
- FATO: o único retorno da lâmpada é a palavra de status da placa LM lida pelo enlace serial (tratador 0x5D6CC):

| Bit de status | Significado no código | Ação |
|---|---|---|
| 0x1000 | cartucho da lâmpada solto | idx 0xDB = 219 (texto 08-220), ajuste desabilitado (0x5D86A..0x5D8ED) |
| 0x2000 | "LAMP SATURATION WARNING" | liga o bit 2 de RAM 0x4BA44, sem erro (0x5D917..0x5D940) |
| 0x8000 / 0x4000 | erro do ventilador 3 / ventilador 4 | idx 0xDA (0x5D6F7..0x5D7F3) |

- DEDUÇÃO: o aviso de saturação significa que o regulador da lâmpada está no limite (comparar com `man.txt` 1703..1709 sobre LED3/LED4 da LME). Ele não interrompe a correção.
- FATO: `show lm` imprime "Status=%04Xh" (console.md entrada 150); o log de boot imprime "LM%C board: Variant=%c, Revision=%d, Status=%04Xh" (0x42FC3).

## 5. Por que desconectar uma câmera pode não mudar o LED

- FATO: todo erro gerado envia o campo "msg" da sua entrada na tabela à mailbox do pbl (setError 0x21508: 0x21571..0x2158D). Valores do campo: 4..7 para 30-140..143, 0xB para os erros 40-xx de placa de câmera (`agents/mapa/erros.md`).
- FATO: a tarefa pbl (HEX 0x45DCC) dá nome às suas mensagens (nomes de 17 bytes em HEX 0xCC59C): 4..9 = ERR_LIN_CAMERA_A..F, 0xA = ERR_SUA, 0xB = ERR_CB, 0xD = ERR_IM.
- FATO: as mensagens 3..0x12 vão todas para um mesmo caso (0x45E7F): se a classe for diferente da atual, ela a substitui e reinicia o padrão. **Vale a última classe enviada**.
- FATO: a tabela de padrões fica na RAM inicializada em 0x11C8C, 17 passos de 12 bytes por classe (0x4609A..0x460FA); decodificada com `tools/links/l04_ramimg.py <flat.bin> blink`:

| Classe | Padrão (máscara de LED: 0x01, 0x02, 0x04) |
|---|---|
| 4 ERR_LIN_CAMERA_A | 0x01 aceso, 0x02 pisca 1x |
| 5 ERR_LIN_CAMERA_B | 0x01 aceso, 0x02 pisca **2x** |
| 6 / 7 câmera C / D | 0x01 aceso, 0x02 pisca 3x / 4x |
| 0xA ERR_SUA | 0x01 aceso, 0x04 pisca 1x |
| 0xB ERR_CB | 0x01 aceso, 0x04 pisca **2x** |
| 0xD ERR_IM | 0x01 aceso, 0x04 pisca 4x |

- DEDUÇÃO: máscara 0x01 = Diagnostic, 0x02 = Wait, 0x04 = Ready. Base: correspondência exata com a tabela do manual (`man.txt` 5615..5625: Wait 2x = correção da câmera B, Ready 2x = erro na placa CBE/CBF).
- DEDUÇÃO: "Diagnostic com 2 piscadas" serve para duas classes diferentes. Com os dois cabos ligados e 30-141, o LED Wait pisca duas vezes. Com qualquer um dos cabos desligado, a seção 1 prevê 40-35 ou 40-36, classe ERR_CB, e o LED Ready pisca duas vezes. A contagem continua 2; só o LED muda. Isso explica a observação, se não se anotou qual LED era.
- Alternativas NÃO VERIFICADAS, cada uma resolvida pelo log de boot no console:
  - um erro 40-xx de placa de câmera já está presente com os dois cabos ligados (então o padrão é Ready 2x nos três casos, e o 30-141 do scan-dump é secundário);
  - o ajuste ainda roda depois de uma inicialização que falhou, e o erro dele substitui a classe (não rastreado; "ini system failed to initialize" é impresso em 0x430F1 quando qualquer erro está travado).
- O que registrar na bancada: qual dos LEDs pisca, Wait (amarelo) ou Ready (verde), em cada um dos três estados de cabo, mais as linhas de console " CBs found:", "CBs missing:" e as linhas ERROR.

## 6. Alimentação e sinais nos conectores de câmera

- FATO: 12V_CAM (+12 V +1/-0) e 5V_CAM (+5,3 V +0/-0,2) são pontos de teste da SUC descritos como alimentação da placa de câmera (`man.txt` 2205..2207). +3,3 V também chega à placa de câmera pela SUC (`man.txt` 1558, 1923).
- FATO: pontos de teste da CBE (`man.txt` 1890..1895): C46 embaixo +5,3 V; C125 em cima +4,85 V +0,1/-0,2 (derivado na CBE); C14 embaixo +12,0 V (CCD e motor da câmera); C32 à direita +3,3 V. O manual também pede não menos que 5,1 V em C46 (`man.txt` 1532..1534).
- FATO: o dono mediu 12,19 V e 5,27 V nos laços de teste da SUC (`componentes.md` seção 2). Isso foi na SUC, não nas placas de câmera.
- FATO: a pinagem dos conectores não está no manual (`componentes.md` seção 3) nem no firmware. O número de pinos não está confirmado.
- DEDUÇÃO: cada conector tem seu próprio eletrolítico de 47 uF / 16 V ao lado (foto `4927f9db`); provavelmente o desacoplamento de 12 V por slot. Atribuição de trilho: NÃO VERIFICADO.
- DEDUÇÃO, sinais que precisam atravessar cada cabo, pelo firmware e pelo diagrama de blocos da CBE (`man.txt` 1990..2027):
  - barramento de registradores até o FPGA da placa de câmera (seção 1.1): byte de dado mais índice e strobes;
  - linhas de configuração do FPGA (seção 2): clock, início, dado, status, done;
  - pulso de reset (P3.6, seção 2);
  - dados de pixel da RAM de linha da CBE para o estágio de entrada da SUC (IC50-IC53 74LCX16646, `componentes.md`); quatro desses chips ao lado de quatro conectores sugerem um por slot, ordem NÃO VERIFICADA;
  - clocks: o diagrama da CBE mostra um multiplicador de clock 40 MHz / 10 MHz; direção e origem NÃO VERIFICADAS;
  - IC55/IC56 (74ACTQ16245, 5 V) sugerem sinais em nível de 5 V em direção às câmeras (`componentes.md`).
- O que medir, ligado, cabos conectados, só com multímetro:
  1. Em **cada CBE**: C46 (5,1..5,3 V), C125 (4,65..4,95 V), C14 (12..13 V), C32 (3,2..3,4 V), em relação ao ponto de GND da CBE. Comparar a placa A com a placa B.
  2. Queda de tensão da SUC até a CBE nos 5 V: mais de cerca de 0,2 V aponta para resistência no cabo ou no conector.
  3. Ripple em C46 e C14 com osciloscópio, se houver.
  4. Só depois que 1-3 estiverem bons: comparar o comportamento das duas placas trocando os dois cabos entre J13 e J14 e vendo se a letra do erro acompanha a placa ou o slot (log do console, nada gravado).
- NÃO VERIFICADO: qualquer afirmação pino a pino sobre J13/J14. Não pontear pinos dos conectores com a placa ligada sem pinagem; use os capacitores rotulados.

## 7. Comandos de console (SIO1, 115200 8N1)

Tratadores segundo `agents/mapa/console.md`; o status "só leitura" abaixo vem dos tratadores citados lá, e nem todas as chamadas mais profundas foram rastreadas.

**Só leitura (nenhuma escrita em câmera, tabela de RAM ou flash vista):**
- `show status`: estado do ajuste, erros de ajuste, perfis válidos (mono/color/fast), carimbo da calibração (0x469DC..0x46CD4).
- `show errors`, `show error list`, `show adjust`, `adjmethod`, `show lpdisp`, `show stitchwires`, `show pmb`, `show saferam`, `who are you`.
- `show lm`: palavra de status da LM (envia um pedido pelo enlace serial da LM).
- `in cam <slot 0..3> <index>`: lê um registrador da placa de câmera. Ressalva: ele reescreve o latch compartilhado de slot/índice na porta 0x8002 (0x4BA2A..0x4BA4E); use só com o scanner ocioso.
- Passivo: o log de boot e o final da mensagem de erro da seção 3.1.

**Capturam ou mudam estado volátil (nenhuma escrita em flash vista no tratador; não usar durante um escaneamento):**
- `get bgr line <n>`, `get dummy line <n>`, `show dummy`: capturam linhas.
- `avg lp norm`, `avg lp ref`: capturam um perfil de luz médio e imprimem uma amostra de 50 pixels ("ccd Profile (red sample 300-350)", 0xA344C..0xA36A7). Eles reinicializam o banco de ajuste e iniciam uma captura; escritas em flash mais fundo na árvore de chamadas são NÃO VERIFICADAS.
- `cam param`: imprime "AnalogOffset=%d, AnalogGain=%d, ExtDac=%d" para os valores que interpretou e os guarda em tabelas de RAM (0x5982C, 0x59AB8, 0x598F4) via 0x96CAC (0x4CEDE..0x4D035, 0x96CAC..0x96D06). É um comando de ajuste, não de exibição.
- `cam reset`, `bank`, `blink light`, `lm com`, `test pat`, `req adj`, `adjust`, `read lin ram`, `read gamma ram` (os dois últimos mexem na porta 0x2E0, que também leva as linhas de configuração do FPGA).

**Destrutivos ou que alteram estado: nunca como teste:**
- `erase parameter blocks`, `erase profiles`, `store calibration`, `calibrate`, `cbw`, `unadjust`, `default cam`, `load offset`.
- `setwolf`, `setextdac`, `setfixedampgain`, `setfixedampoffset`, `outb cam`, `cam out`, `out reg`, `outw reg`.
- `set err`, `selftest`, `boot mode`, `set sn`, `born on`, `delete saferam now`, `reset all stat`.

O perfil medido, como imagem, pode ser obtido sem o console pelo SCANtest 6 Test 9 / pelo scan-dump dos perfis de luz (`man.txt` 3871..3901, 5511).

## 8. Itens em aberto

- Ordem física dos slots A/B em J13/J14 (teste de bancada em 1.4).
- Pinagem e número de pinos dos conectores.
- Se status/done são wired-AND entre os slots (seção 2).
- Número de câmeras N e valores de tipo de placa em tempo de execução (RAM 0x49120, 0x487D8).
- Aritmética do caminho de ganho com referência da flash e os endereços exatos de PMB/PFB na flash.
- Se o ajuste roda depois de uma inicialização que falhou.
- Se `avg lp norm/ref` ou `adjust` gravam na flash mais fundo nas suas árvores de chamadas.

## 9. Ferramentas escritas para esta nota (`tools/links/`)

- `l04_adis.py <flat.bin> <rammap.pkl> <start_hex> <len_hex>`: desmontagem anotada de uma faixa.
- `l04_memrefs.py <flat.bin> <ram_addr_hex> [--writes]`: instruções que referenciam um endereço absoluto de RAM.
- `l04_ramimg.py <flat.bin> blink [table_hex]` / `dword <ram_hex> [n]`: valores da RAM inicializada e a tabela de padrões dos LEDs.
