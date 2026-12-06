# 75 — Emular o firmware 6G (386EX) sem tocar no scanner

Madrugada de 6/dez/2026. Teste prático feito nesta noite, não só pesquisa. Nada foi gravado no scanner. Nenhum byte do firmware sai daqui.

## Resumo

1. **Dá para emular, e já funciona em parte.** Com Unicorn (biblioteca grátis, Python), o firmware 6G_1094 roda da entrada até a checagem de modelo (`mml`) e imprime no console emulado as mesmas linhas de um boot real. Leva 3 segundos.
2. Para chegar lá bastaram cerca de 170 linhas de Python e umas 2 horas: imitar alguns serviços do sistema Phar Lap ETS, o timer, o controlador de interrupção, a serial do console e o ID da flash.
3. Hoje ele para em "HARDWARE NOT SUPPORTED BY THIS FIRMWARE": ainda não imitamos chave de ID, smart card, ID das placas SU/IM, FPGAs, câmeras, placa LM nem o chip FireWire.
4. Serve para: testar comandos do console antes de usar no scanner real, ver cada caminho de erro (sem IMDB, sem câmera) e, mais adiante, mandar ao firmware comandos SBP-2 "de mentira" para ver o que ele responde.
5. **Não serve** para o defeito de partida (é elétrico) nem para reproduzir o problema do controlador VIA.

## Achados

### 1. O que rodou nesta noite

- **FATO** (execução nesta noite): o console emulado mostrou, em ordem: "Starting exe...", "hsu initializing ports... done", "OS started", "err initializing... done", "pbl initializing... done", "ini Reading SafeRam.", as duas linhas de SafeRam com "failed", "mml initializing...", "Flash: AMD AM29LV160DT", os carimbos de versão ("Executable 1094, Sep 23 2005..."), "Hardware: SU__255", "HARDWARE NOT SUPPORTED BY THIS FIRMWARE", "REQUESTING DOWNLOAD (0)" e o reinício pela porta 0x92. É o caminho 0x384C8 descrito no relatório 14, agora visto rodando.
- **FATO**: a SafeRam falha porque a EEPROM I2C não foi imitada. O firmware segue mesmo assim.
- **FATO**: o boot também imprime uma linha "Serial number". **Qualquer log do emulador precisa ter essa linha apagada antes de ser compartilhado** (regra 5).
- **FATO**: 300 milhões de instruções pedidas, ~28 milhões executadas até o reinício, 1 221 ticks de relógio (cerca de 6 s do scanner) em 3 s de computador. Velocidade não é problema.

### 2. Por que Unicorn, e não QEMU ou Bochs

- **FATO** ([Unicorn](https://github.com/unicorn-engine/unicorn)): o Unicorn emula só a CPU. Cada porta de E/S, interrupção ou endereço pode ser tratado por uma função em Python.
- **DEDUÇÃO**: QEMU e Bochs só emulam PCs completos. Não existe máquina "386EX" neles. Os periféricos do 386EX (portas 0xF000–0xFFFF: serial em 0xF8F8, timers em 0xF040, PIC em 0xF020/0xF0A0) e as placas da Contex teriam de ser escritos em C dentro deles. Com o Unicorn isso é feito em Python, aos poucos.
- **FATO** ([HALucinator, USENIX 2020](https://hexhive.epfl.ch/publications/files/20SEC2.pdf)): a técnica de trocar rotinas do sistema por versões simples ("emulação por camada de abstração") é um método acadêmico conhecido para rodar firmware sem o hardware. Foi o que fizemos com o `VirtualAlloc`.

### 3. O que foi preciso imitar (tudo FATO, visto rodando)

| Peça | O que o firmware espera | Como foi imitado |
|---|---|---|
| Modo da CPU | 32 bits plano, entrada HEX 0x22920, FS com bloco do sistema | GDT com seletores 0x08 (código), 0x10 e 0x20 (dados), 0x18 (FS). O próprio código das interrupções carrega DS = 0x20 |
| Monitor Phar Lap ETS | Chamadas `int 0xFE` (AX=254Ah: BX=5 bloco de informação, campo +0x64 = versão 1 da interface; BX=2 escrever texto; AX=2502h/2504h ler e gravar vetor) e `int 0xFF` (0x0A, 0x67, 0x70, 0x78, 0xC9, 0xCB, 0xCC) | Respostas mínimas. As `int 0xFF` foram ignoradas e o boot seguiu |
| Monitor em 0xF9010 | O aplicativo procura o cabeçalho do monitor no endereço linear baixo 0xF9010 | Cópia da flash em 0x80000–0xFFFFF |
| Memória | O C do Phar Lap (com imitação de Win32: o diretório do monitor cita ETSKRNL.DLL, ETSAPI.DLL, ADVAPI32.DLL) pede memória por `VirtualAlloc` (HEX 0x22F70) | Alocador simples no lugar da rotina |
| Sistema de tarefas | Grava a tabela de interrupções direto (`sidt`, HEX 0xC277C); troca de tarefa por `int 0x81`; tick no vetor 0x73 (Timer 2) | Tabela de interrupções em RAM; tick injetado só quando o PIC deixa (máscara respeitada) |
| Timer 0 | Leitura do contador em 0xF040 para pequenas esperas | Contador que desce a cada leitura |
| Serial do console (SIO1) | Escreve em 0xF8F8 e lê o estado em 0xF8FD | Sempre "pronto para transmitir"; os bytes vão para a tela |
| Flash | Sequência AAh/55h/90h para ler o fabricante e o modelo | ID de uma AM29LV160DT (escolha nossa) |
| Bloco de boot | Carimbo no topo da flash (0x5FFF8C), que não está no pacote `.fir` | Carimbo falso com início em 0x1D0000 (dedução do relatório 05) |

- **DEDUÇÃO, nova**: o aplicativo lê o monitor no endereço linear 0xF9010, e esse endereço bate com o offset da flash. Isso indica que a flash também aparece em 0x80000–0xFFFFF (UCS decodificando A19 = 1 no primeiro megabyte). O relatório 05 deixava esse mapa "NÃO VERIFICADO". O emulador só anda com essa suposição. Isso reforça, mas não prova.
- **NÃO VERIFICADO**: o modelo real da flash IC5 e o carimbo real do bloco de boot. Os dois só aparecem no log do J12 ("Flash: ..." e "BOOT_FIRM_STAMP_TOP...").

### 4. O que falta para cada uso, e o esforço (DEDUÇÃO)

| Etapa | O que imitar | Base já pronta | Esforço |
|---|---|---|---|
| A. Passar do `mml` | Chave de ID, tipo da placa SU, smart card, ID da IMDB (0x0402 em CS0, 0x1000) | Tabela de modelos (relatório 57), portas (relatórios 01 e 02) | 1 a 3 noites |
| B. Ver cada caminho de erro | Placas que "não respondem" (câmera, LM, FPGA, IMDB ausente) | Relatórios 14 e 58 | Quase de graça depois de A: é só deixar a placa sem resposta |
| C. Console interativo | Recepção da SIO1 (interrupção) e EEPROM I2C (pinos de porta 0xF860–0xF86A) | Relatórios 19 e 56 | 2 a 4 noites |
| D. Boot "normal" até "pss CONTINUE" | FPGAs (0x8000–0xBFFF), eco das câmeras, enlace serial da placa LM (SIO0, quadros com 0x55) | Relatórios 02 e 04 | 1 a 3 semanas de noites |
| E. FireWire de mentira | Modelo mínimo do TSB43AA82: Config ROM, autoteste, LOGIN e ORBs SBP-2 | Relatórios 03, 34, 35 e datasheet | Semanas. O mais caro, e o mais útil para o Code 10 |

### 5. O que o emulador pode e não pode responder

- **Pode** (DEDUÇÃO): mostrar o log exato que cada falha produz, para comparar com o log real do J12. Confirmar rodando o que os relatórios 14 e 58 deduziram lendo código (ex.: "sem IMDB dá ERROR 60-29/60-32"). Dizer quais comandos do console gravam a EEPROM: basta observar escritas no I2C emulado, sem risco para o scanner. Na etapa E, responder "o que o firmware devolve para cada comando que o Windows manda ao iniciar".
- **Não pode**: o defeito de partida (rampa da fonte, reset, conector J18), o comportamento elétrico do VIA VT6306 e o tempo real de resposta dos chips.

## O que isso muda para a CAMP

1. **Nada a comprar e nada a mexer no scanner.** O emulador é só software e roda em qualquer computador com Python.
2. **Primeiro uso prático (etapa C):** antes de digitar comandos no J12 de verdade, testar no emulador a lista branca do `j12_console.py` (relatório 56) e marcar os que escrevem na EEPROM. Isso protege o único scanner que temos.
3. **Segundo uso (etapas A e B):** gerar o "log esperado" de cada falha (sem câmera, sem IMDB, sem LM). Assim, quando o log real do J12 chegar, a comparação é direta.
4. **O log real do J12 continua sendo a prioridade.** Ele dá de graça três dados que o emulador hoje supõe: modelo da flash, carimbo do bloco de boot e ID das placas.
5. **Regras de segurança:** o script fica fora do repositório (está em `/home/claude/fw/tools/emu75.py`, junto das outras ferramentas privadas). Ele lê o firmware do disco e não contém bytes do fabricante. Nenhum log com a linha "Serial number" pode ser publicado.
6. **Ideia de projeto:** a etapa E (FireWire de mentira) é um bom tema de TCC ou extensão (relatório 62). Tem escopo claro, não arrisca o equipamento e gera uma ferramenta reaproveitável.

## Fontes

- Execução nesta noite: `/home/claude/fw/tools/emu75.py` (cópia em `/tmp/s75/emu.py`), Unicorn 2.1.4 e Capstone via pip. Firmware: `/home/claude/fw/out/6G_1094.bin` (privado, não publicar).
- Endereços citados (HEX): 0x22920 (entrada), 0x230FC (ROMINIT), 0x23C71 (versão da interface), 0x25AD8 (busca do monitor em 0xF9010), 0x22F70 (`VirtualAlloc`), 0x27BCC/0x27C48 (`int 0xFE`), 0xC277C (gravação na tabela de interrupções), 0x29EC8 (tarefa ociosa), 0x2AA48 (tick), 0x2A9D8 (início do escalonador), 0x37528 (`mml`), 0x401A8 (ID da flash).
- Relatórios do repositório: `/home/claude/repo/analysis/links/01-cpu-pins-chip-selects.md`, `05-boot-flash-reset-serial.md`, `03-firewire-imdb-sbp2.md`. Relatórios desta pasta: 14, 40, 56, 57, 58.
- Unicorn: https://github.com/unicorn-engine/unicorn
- HALucinator (Clements et al., USENIX Security 2020): https://hexhive.epfl.ch/publications/files/20SEC2.pdf
