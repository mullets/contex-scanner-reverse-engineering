# 34 — Parâmetros do login SBP-2: Linux, Apple e Windows contra a Config ROM do scanner

Noite de 5→6/dez/2026. Só leitura. Código-fonte lido: Linux `drivers/firewire/sbp2.c` e `core-device.c` (master, baixados em 6/dez/2026) e Apple `IOFireWireSBP2` (código aberto, `Source/IOFireWireSBP2/IOFireWireSBP2Login.cpp`). Lado do scanner: `analysis/links/03-firewire-imdb-sbp2.md` (seções 3 e 4) e relatório 14.

Rótulos: **FATO** = lido no código ou arquivo citado. **DEDUÇÃO** = conclusão minha. **NÃO VERIFICADO** = sem fonte direta. **IDEIA** = caminho a testar.

---

## Resumo

1. O scanner anuncia **mgt_ORB_timeout = 5 s** e **ORB de 32 bytes**. Linux e Apple usam esses 5 s no login. Os valores são normais: não há parâmetro "exótico" que explique sozinho o Código 10.
2. O macOS **não faz login sozinho**: a pilha da Apple só loga quando um driver cliente pede. Sem driver para "scanner" (tipo 6), o iMac nunca vai mostrar login no `ioreg`. Isso muda o Passo 1 do relatório 03.
3. O ponto frágil é o **reconnect**: o scanner segura o login por só **1 s** depois de um bus reset, e ele próprio provoca um bus reset a cada ~20 s se nenhum comando chegar. Linux pede 4 s e a Apple espera até 6 s; o firmware ignora o pedido e dá 1 s.
4. A pilha do Windows (`sbp2port.sys`) não tem código público. O que dá para ver é o **Visualizador de Eventos** (fonte `sbp2port`, evento 9 = "não respondeu no tempo").
5. Achado novo na ROM: **max_rec = 2** (o scanner diz aceitar escrita de no máximo 8 bytes) e **max_ROM = 0** (só leitura de 4 em 4 bytes). Inofensivo para o login, mas é um bom suspeito para o modo de leitura em bloco do Windows 7+.

---

## Achados

### A. O que a Config ROM do scanner pede (base: firmware)

| Campo (offset na ROM) | Valor | Leitura | Rótulo |
|---|---|---|---|
| Unit_Characteristics (0x40) | 0x3A000A08 | mgt_ORB_timeout = 0x0A × 500 ms = **5 s**; ORB_size = 8 quadlets = **32 bytes** | FATO o valor (`analysis/links/03` §3); a regra "×500 ms" e "quadlets" é FATO no Linux (`sbp2.c` linha ~1047) e na Apple (`IOFireWireSBP2Login.cpp` linhas 292-297) |
| Chave 0x3D (0x44) | 0x3D000004 | Nenhuma das duas pilhas lê essa chave | FATO (nem `sbp2.c` nem o código da Apple tratam 0x3D); o significado é NÃO VERIFICADO |
| Bus options (0x08) | 0x00FF2000 | max_rec = 2 (escrita em bloco de até 2^(2+1) = **8 bytes**); max_ROM = 0; link_spd = 0 (S100) | FATO os bits (posição dos campos igual à que o Linux usa: `core-device.c` linha 810, `max_rec = rom[2] >> 12 & 0xf`); DEDUÇÃO o significado de max_ROM = 0 |
| Resposta de login (firmware) | 12 bytes, sem reconnect_hold | o scanner esquece o login se o RECONNECT não chegar em 1 s | FATO (`analysis/links/03` §4.2 e §4.3, passo 6) |
| Leitura do EUI-64 do computador | duas leituras em FFFF F000 040C e 0410 antes de responder ao login | se falhar: "MAN TX ERROR", reinício do chip e novo bus reset | FATO (`analysis/links/03` §4.3, passos 2-3) |
| Bus reset com erro de self-ID | ORB de gerenciamento descartado em silêncio | o computador só vê timeout | FATO o código; DEDUÇÃO o efeito (`analysis/links/03` §4.1) |
| Sem ORB de comando por ~20 s após bus reset | o scanner reseta o barramento sozinho | laço a cada ~20 s | FATO o código; DEDUÇÃO o laço (`analysis/links/03` §4.2) |

### B. Comparação das três pilhas

| Parâmetro | Linux `firewire-sbp2` | Apple `IOFireWireSBP2` | Windows `sbp2port` |
|---|---|---|---|
| Quem dispara o login | O próprio driver, sozinho, ~200 ms após achar a unidade | **Só um driver cliente** (via `createLogin`/`submitLogin`) | Pilha PnP; detalhes não públicos |
| Timeout do login | mgt_ORB_timeout, limitado entre 5 e 40 s → **5 s** aqui | mgt_ORB_timeout, sem limite → **5 s** aqui | NÃO VERIFICADO |
| Novas tentativas de login | 5, com 200 ms de intervalo; depois "failed to login to LUN" | 32, com 1 s de intervalo (padrão, o cliente pode mudar) | NÃO VERIFICADO |
| Tempo de reconnect pedido no LOGIN | campo reconnect = 2 (**4 s**) | `fReconnectTime` = 0 por padrão (1 s) | NÃO VERIFICADO |
| Como lê o tempo concedido | não lê; reconecta logo após o bus reset (fila sem atraso) | se a resposta tiver menos de 16 bytes, assume **1 s**; espera até mgt_timeout + 1 s (**6 s**) pela resposta do RECONNECT | NÃO VERIFICADO |
| Se o reconnect falhar | volta a fazer LOGIN (até 5 vezes) | avisa o cliente "ReconnectFailed" | NÃO VERIFICADO (KB 894480 descreve Código 10 com bus reset durante a enumeração, corrigido no XP) |
| Tamanho do ORB de comando | ignora ORB_size; reserva 16 bytes de CDB (ORB de 36 bytes) | respeita ORB_size: CDB máximo = 32 − 20 = **12 bytes** | NÃO VERIFICADO |
| max_payload | min(velocidade + 7, 10, recepção do computador − 1) → S100 = 512 bytes | padrão 4 (2^(4+2) = 64 bytes) até o cliente mudar | NÃO VERIFICADO |
| Depois do login | escreve BUSY_TIMEOUT (FFFF F000 0210) e faz AGENT_RESET | escreve BUSY_TIMEOUT (mesmo endereço) e faz reset do agente | NÃO VERIFICADO |
| Escrita do ORB | sempre escreve ORB_POINTER (8 bytes), um comando por vez | ponteiro (8 bytes) ou doorbell | NÃO VERIFICADO |

Fontes da tabela: `sbp2.c` linhas 187-189 (timeout 2 s para os outros ORBs, 15 retentativas), 587-608 (login), 812-850 (5 tentativas, BUSY_TIMEOUT, agent reset), 906-950 (reconnect), 1074-1082 (limite 5-40 s), 1171-1180 (max_payload), 1457-1486 (ORB de comando). Apple: `IOFireWireSBP2Login.cpp` linhas 103 (max payload 4), 142-143 (32 tentativas, 1 s), 164-166 (BUSY_TIMEOUT), 292-297 (ORB size), 1515-1521 (opções do LOGIN), 1973-1978 (reconnect_hold), 2229 (timeout do reconnect); `IOFireWireSBP2ORB.h` linhas 84-93 (cabeçalho do ORB = 20 bytes). Todas **FATO**.

### C. Cruzamento com o firmware

- **DEDUÇÃO.** 5 s é um prazo folgado. A tarefa `pfi` tem prioridade alta (30-31) e responde mesmo com o scanner no laço "failed to initialize" (relatório 14). Timeout de login só deve ocorrer se a interrupção não chegar à CPU (H1), se o self-ID terminar com erro (H2) ou se a leitura do EUI-64 do computador falhar.
- **DEDUÇÃO.** ORB de 32 bytes com CDB de 12 é o mesmo que a Apple calcula. O Linux reserva 16, mas os comandos do scanner têm 6 ou 10 bytes. Sem conflito.
- **DEDUÇÃO.** max_rec = 2 (8 bytes) não atrapalha o login: tudo o que o computador escreve no scanner tem 4 ou 8 bytes (ponteiro do ORB, agent reset, BUSY_TIMEOUT). Os dados de imagem vão por leitura/escrita que o próprio scanner inicia.
- **NÃO VERIFICADO / IDEIA.** O Windows 7+ lê a Config ROM em bloco (relatório 03, seção B). Com max_ROM = 0 e max_rec = 2 o scanner diz "só leia de 4 em 4". Se o `1394ohci.sys` ignorar isso, pode ler lixo ou falhar em parte da ROM. Teste barato: `UseQuadletReadsForEnumeration=1` (já listado no 03), agora com motivo concreto. Não vale para XP (que já lê de 4 em 4).
- **DEDUÇÃO.** O laço de 20 s e a janela de 1 s se combinam assim: logo após o login, se nenhum programa mandar comando, o scanner reseta o barramento; o computador tem 1 s para reconectar. Linux tende a conseguir (reconecta sem atraso). Uma pilha que espera a enumeração terminar antes de reconectar perde o login a cada 20 s. No Windows isso pode virar "aparelho some e volta" ou Código 10. Quem manda comando cedo (INQUIRY, TEST UNIT READY) desarma o laço.
- **DEDUÇÃO.** No iMac com macOS, o scanner nunca recebe login nem comando. Então, se a análise do firmware estiver certa, o nó do scanner deve ser reconstruído a cada ~20 s no `ioreg`. Isso testa o laço sem nenhum driver.

### D. Windows: o que dá para ver sem código-fonte

- **FATO.** O `sbp2port` registra erros no log do Sistema com a fonte "sbp2port" e evento 9 ("The device … did not respond within the timeout period"). Vários relatos com discos FireWire: https://forums.sage.tv/forums/showthread_t_13293.html?t=13293 , https://forums.retrospect.com/topic/22923-vxa-2-firewire-autoloader-disappears-during-backup/
- **FATO.** A Microsoft documenta como **bloquear** o `sbp2port` por política de grupo (proteção do BitLocker contra DMA). Quem aplicou essa política não consegue instalar aparelhos SBP-2. KB 2516445: https://support.microsoft.com/en-au/servicing/os/windows/2018/11/blocking-the-sbp-2-driver-and-thunderbolt-controllers-to-reduce-1394-dma-and-thunderbolt-dma-threats
- **DEDUÇÃO.** Num PC doméstico isso é raro, mas num PC vindo de empresa (política de TI) é possível. O sintoma seria falha de instalação, não necessariamente Código 10. Conferir em `gpresult /h` ou nas restrições de instalação de dispositivo.
- **NÃO VERIFICADO.** Timeouts, retentativas e reconnect do `sbp2port`. A Microsoft não publicou esses números, e não achei análise pública.

---

## O que isso muda para a CAMP

1. **Corrigir o teste do iMac (relatório 03, Passo 1).** No macOS, "sem login" é o esperado, não é falha. O que olhar no `ioreg` é se o nó do scanner **some e volta a cada ~20 s** (confirma o laço do firmware). Rodar `ioreg -p IOFireWire -l -w0` três vezes, com 10 s entre elas, e comparar.
2. **No Windows com Código 10, abrir o Visualizador de Eventos → Sistema** e filtrar pela fonte `sbp2port` (e `1394bus`/`ohci1394`). Evento 9 logo após ligar o scanner = timeout de login/comando, aponta para H1-H3. Nenhum evento = o erro está no driver de cima (Contex/HP). Custo zero; somar ao roteiro do relatório 36.
3. **No Linux, o teste mais rico é o login (já previsto).** Agora dá para ler as mensagens com precisão: "ORB reply timed out" 5 vezes seguidas e "failed to login to LUN" = o scanner não respondeu em 5 s a cada tentativa. "logged in" seguido de "reconnected" a cada ~20 s = laço do firmware com reconnect bem-sucedido. "failed to reconnect" = janela de 1 s perdida.
4. **No Windows 7/10:** testar `UseQuadletReadsForEnumeration=1` com o motivo novo (max_ROM = 0 na ROM do scanner). Uma mudança por vez, com backup do registro.
5. **Ao testar o WIDEsystem, abrir o programa logo** (menos de 20 s após o aparelho aparecer). Um comando cedo desarma o reset automático. Anotar se o Código 10 muda.
6. **Para o relatório 35 (Config ROM × INF):** levar os três achados da ROM (max_rec = 2, max_ROM = 0, chave 0x3D) e o CRC errado do cabeçalho (`analysis/links/03` §3.1).

---

## Fontes

- Linux `drivers/firewire/sbp2.c`: https://raw.githubusercontent.com/torvalds/linux/master/drivers/firewire/sbp2.c
- Linux `drivers/firewire/core-device.c`: https://raw.githubusercontent.com/torvalds/linux/master/drivers/firewire/core-device.c
- Apple IOFireWireSBP2 (código aberto): https://github.com/apple-oss-distributions/IOFireWireSBP2 (`IOFireWireSBP2Login.cpp`, `IOFireWireSBP2ORB.h`, `IOFireWireSBP2LUN.cpp`)
- Microsoft KB 2516445 (bloquear SBP-2): https://support.microsoft.com/en-au/servicing/os/windows/2018/11/blocking-the-sbp-2-driver-and-thunderbolt-controllers-to-reduce-1394-dma-and-thunderbolt-dma-threats
- Relatos do evento 9 do `sbp2port`: https://forums.sage.tv/forums/showthread_t_13293.html?t=13293 ; https://forums.retrospect.com/topic/22923-vxa-2-firewire-autoloader-disappears-during-backup/
- Repositório: `/home/claude/repo/analysis/links/03-firewire-imdb-sbp2.md`; relatórios `/home/claude/agents/noite/03-code10-sbp2.md`, `14-firmware-inicializacao.md`, `27-via-vt6306.md`
