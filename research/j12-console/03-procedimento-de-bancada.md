# 03 - Procedimento de bancada: do scanner desligado à primeira sessão de comandos

Escopo: HP Designjet 815mfp (Contex GB67M), placa SUCF01, console pelo J12.
Ferramentas: [`tools/console/`](../../tools/console/README.md) (`j12_console.py`, `comandos_seguros.txt`, ponte ESP32).
Identificação dos pinos e escolha do adaptador: [01-hardware-e-adaptador.md](01-hardware-e-adaptador.md). Este documento não repete as medições de lá; ele diz **em que ordem** fazer tudo e **o que anotar**.

Rótulos: FATO (código, foto, datasheet), DEDUÇÃO, NÃO VERIFICADO, MEDIDO (pelo dono).

## A ordem não muda

| Fase | O que é | Fios ligados ao J12 | Programa |
|---|---|---|---|
| **A** | Só escuta no boot | GND + TX do scanner | `j12_console.py PORTA` (padrão, não envia nada) |
| **B** | Comandos somente-leitura | GND + TX + RX | `j12_console.py PORTA --interativo` |
| **C** | Escrita, apagamento, calibração | — | **Fora deste procedimento.** Só depois do backup duplo |

Não pule fase. Não passe para B sem pelo menos um log de boot completo salvo. Fase C nem começa sem o backup duplo descrito em [`backups/README.md`](../../backups/README.md): duas cópias, dois dispositivos, SHA-256 anotado. `--permitir-escrita` não se usa nas fases A e B.

Lembretes de segurança:

- **Nada de nível lógico no J12.** Nem USB-TTL, nem ESP32, nem Arduino direto. Ali há −5,6 V (MEDIDO). Só porta RS-232 de verdade ou módulo MAX3232 em 3,3 V.
- **Que o J12 é o console é hipótese** (relatório 05, seção 3.3: NÃO VERIFICADO). As fases abaixo confirmam ou derrubam isso sem risco.
- Ligar e desligar fios sempre com o scanner **desligado e sem o cabo de força**.

---

## 0. Material

- [ ] PC com Python 3 e `pip install pyserial`. Um notebook na bateria evita laço de terra com o osciloscópio (DEDUÇÃO, ver 01 seção 4.1).
- [ ] Adaptador. Opção 1: cabo USB-RS232 com DB9, de preferência FTDI (01, seção 3.2). Opção 2: ESP32 + módulo MAX3232 em 3,3 V + chave de TX (`esp32_j12_bridge.ino`).
- [ ] Três jumpers Dupont fêmea e, se possível, um adaptador DB9 fêmea para borne (01, seção 4.2). Nada soldado na placa.
- [ ] Multímetro e osciloscópio (ponta 10×).
- [ ] Celular para filmar o painel (L1 a L4) e o LED D4 da placa de interface.
- [ ] Esta folha impressa ou a tabela da seção 7 aberta para preencher.

## 1. Preparar o PC (sem scanner)

1. Instale: `pip install pyserial`.
2. Teste o programa sem hardware (Linux/macOS): `python3 tools/console/teste_simulado.py`. Esperado: `RESULTADO: TUDO OK`.
3. Ligue o adaptador e ache a porta: `python3 tools/console/j12_console.py --listar-portas`.
4. Confira que o adaptador é RS-232 de verdade: multímetro entre DB9 pino 3 e pino 5, com a porta aberta. Esperado −5 a −12 V (01, seção 3.5). Se der 0, +3,3 ou +5 V, é TTL: não use.
5. Teste de laço, **ainda sem o scanner**: um fio entre os pinos 2 e 3 do DB9. Rode
   `python3 j12_console.py PORTA --interativo` e digite `hello`.
   Esperado: uma linha `TX hello` e logo uma linha `RX hello`. Isso prova que o programa envia e recebe. Tire o fio do laço. Com a ponte ESP32, feche a chave de TX só para este teste e abra de novo depois.
6. Se o adaptador for FTDI, repita o laço com `--baud 111607`. Se o driver recusar a taxa, o programa avisa; anote e use 115200.

## 2. Identificar os pinos do J12 (scanner desligado, depois ligado)

Siga os passos 0 a 4 da [seção 2 do documento 01](01-hardware-e-adaptador.md). Resumo do que deve sair dali:

| Pino (nome que você deu: A, B, C) | Desligado, até GND3 | Ligado, DC | Função provável |
|---|---|---|---|
| ? | < 1 Ω | 0 V | GND |
| ? | 3 a 7 kΩ | 0 V | RX do scanner |
| ? | alto | −5,0 a −5,9 V | TX do scanner |

O passo 4 (osciloscópio no pino de −5,6 V durante o boot) é o que confirma o console **antes** de ligar qualquer adaptador. Esperado: rajadas com bit de **8,96 µs** (DEDUÇÃO, relatório 05, seção 3.2). Anote: houve rajadas? quanto tempo depois de ligar começaram?

Fotografe o J12 com as letras A, B, C marcadas. Etiquete os fios com a letra e a função.

## 3. Fase A: só escuta no boot

### 3.1 Ligação (scanner desligado, sem cabo de força)

- Adaptador DB9: GND do J12 → pino 5; TX do scanner (o de −5,6 V) → pino 2. **Pino 3 solto e isolado com fita.**
- Ponte ESP32: GND do J12 → GND do módulo; TX do scanner → RIN1 do MAX3232 (pino 13 do chip). DOUT1 solto. Chave de TX **aberta**.
- Confira duas vezes: nenhum fio no RX do scanner.

### 3.2 Checklist da captura

- [ ] Decida a fonte desta captura: original (PPQ-1003D) ou ATX. Anote. A partida difícil com a fonte original é um dos sintomas (`docs/pt-BR/hp815mfp-achados.md`, seção 2), então vale ter as duas.
- [ ] Decida o cabo FireWire: comece **desligado** do PC.
- [ ] Abra o programa **antes** de ligar o scanner:
  `python3 j12_console.py PORTA --fonte "original PPQ-1003D" --obs "FireWire desligado, sem papel"`
  (troque por `--baud 111607` se o laço da seção 1 funcionou nessa taxa).
- [ ] Comece a filmar o painel e o D4.
- [ ] No mesmo instante em que ligar o scanner, digite `liguei` e Enter. Isso grava o horário no log.
- [ ] Durante o boot, anote no próprio programa cada mudança de LED: `L3 pisca 2x`, `L2 aceso`, `L4 vermelho fixo`, `D4 piscando`. Cada Enter vira uma linha `NOTA` com horário.
- [ ] Espere até 60 s sem linha nova, ou 5 minutos no total.
- [ ] Opcional, ainda na mesma captura: ligue o cabo FireWire ao PC e digite `liguei FireWire`. Procure `pfi1 bus reset` logo depois (relatório 03, seção 6.1).
- [ ] `Ctrl+C`. O programa imprime o resumo: bytes, linhas, contagem de cada destaque e o nome dos arquivos.
- [ ] Repita com a outra fonte. Cada boot é um log separado.

Normal: um silêncio curto logo depois de ligar. O primeiro texto ("Starting exe...") só sai pelo fio depois que a tarefa `err` começa (FATO, relatório 05, seção 2.1 item 8). O painel só é atualizado no fim do boot (FATO, `docs/pt-BR/hp815mfp-achados.md`, seção 6), então painel apagado não diz onde parou; a última linha do console diz.

### 3.3 Se não vier nada ou vier lixo

| Resumo do programa | O que fazer |
|---|---|
| "nada recebido" e o osciloscópio **viu** rajadas no passo 4 | Problema de ligação: GND, pino 2 do DB9, ou adaptador TTL. Confira com o laço da seção 1. |
| "nada recebido" e o osciloscópio **não viu** rajadas | O J12 não é o console, ou o firmware parou antes da tarefa `err`. Use a tabela do relatório 05, seção 5.2 (RESET, UCS#, LEDs). Não insista no J12. |
| Aviso "muitos bytes estranhos" | Taxa: repita com `--baud 111607`. Se o adaptador não aceitar, use a ponte ESP32. Guarde o `.bin` mesmo assim: dá para reanalisar. |
| Texto limpo | Siga para a seção 4. |

Trocar o fio de escuta de pino é seguro **só** entre os pinos do J12 com o adaptador no pino 2 (entrada). Nunca ligue o pino 3 do DB9 (saída) nesta fase.

## 4. Ler o log de boot

Procure, nesta ordem:

1. **A última linha** antes do silêncio. Ela diz onde o boot parou.
2. `ini system failed to initialize` (`!! [INIT FALHOU]`) e a lista de erros que vem logo depois. Com erro ativo, o firmware imprime isso, mostra as estatísticas "dst SoftPower" e entra num laço sem fim (FATO, relatório 06).
3. `CBs found` / `CBs missing`: placas de câmera (relatório 04, seção 1).
4. `sci initializing`, `IMDB board with IEEE1394 present`, `1394 chip ... found`: a interface FireWire passou do autoteste (relatório 03, seção 6.1). `IM board NOT present` aponta para o barramento do J21.
5. `pfi1 bus reset` depois de ligar o cabo: o caminho da interrupção FireWire funciona (relatório 03).
6. Qualquer `ERROR` com número: confira em `analysis/pt-BR-raw/erros.md`.

## 5. Fase B: comandos somente-leitura

### 5.1 Antes

- [ ] Pelo menos um log de boot da fase A salvo (seção 8).
- [ ] Scanner parado: sem papel, sem escaneamento.
- [ ] Com o scanner **desligado**: ligue o RX do scanner. DB9: pino 3 → RX do scanner (o de 3 a 7 kΩ). Ponte ESP32: DOUT1 (pino 14 do chip) → RX do scanner.
- [ ] Nunca ligue o pino 3 do DB9 (ou DOUT1) no pino de −5,6 V: seriam duas saídas juntas.

### 5.2 Sessão

1. Abra antes de ligar: `python3 j12_console.py PORTA --baud 111607 --interativo --fonte "..."`. O boot também é gravado.
2. Ponte ESP32: feche a chave de TX agora. A ponte escreve `#ponte: TX para o scanner HABILITADO` no log.
3. Ligue o scanner. Espere o boot terminar (60 s sem linha nova).
4. Envie **um comando por vez**. Espere a resposta acabar (uns 2 s sem linha nova) antes do próximo. Ordem sugerida:

| # | Comando | Para quê |
|---|---|---|
| 1 | `hello` | Imprime a lista de comandos (FATO, HEX 0x4F6DC). Prova que o scanner recebe e responde. |
| 2 | `who are you` | Modelo, número de série, data do firmware |
| 3 | `show errors` | Erros ativos agora |
| 4 | `show status` | Modo, original, ajuste, sensores, perfis válidos |
| 5 | `show saferam` | Contadores de vida, erros, boots (só imprime) |
| 6 | `show stacks` | Uso de pilha das tarefas: mostra se todas existem |
| 7 | `show adjust` | Flags de ajuste suspenso |
| 8 | `show trace levels` | Níveis de trace por módulo |
| 9 | `show pmb` | Bloco de parâmetros (copie para o backup) |
| 10 | `show error list` | Catálogo de erros (longo) |
| 11 | `show trace` | Reenvia o anel de saída: provável cópia do log desde o boot (DEDUÇÃO). Pode levar ~6 s. |

Os outros itens de `comandos_seguros.txt` podem vir depois, com a mesma regra. Use `:nota` para anotar o que observar.

### 5.3 Se o scanner não responder

- Nem o eco das letras volta: confira o fio do RX (multímetro no pino 3 do DB9 com a porta aberta: −5 V ou menos). Com a ponte, confira a chave e a linha `#ponte:`.
- O log mostrou `ini system failed to initialize`: nesse laço o firmware mascara a interrupção do Timer 0 (FATO, relatório 06). Se o console ainda responde nesse estado é **NÃO VERIFICADO**. Anote "sem resposta após INIT FALHOU" e pare. Não tente outros comandos.

### 5.4 Nunca, nas fases A e B

- Nada fora da lista branca. O programa recusa sozinho; não edite a lista na hora para "destravar".
- Nada que comece com dígito, `+`, `/`, `*` ou `-`: abre o menu oculto de testes do firmware, com Motor UP/DOWN, load FPGAs, FRAM, CALIBRATE ATAC GUIDE (FATO, tabela VA 0x4CE314). O programa recusa.
- Enter sozinho: o programa não envia.
- Outro terminal (PuTTY, monitor serial do Arduino) ao mesmo tempo: ele não tem as travas. Use só o `j12_console.py`.
- `selftest noerr`, `boot mode`, `delete saferam now`, `store ...`, `erase ...`, `set ...`, `reboot`: fase C, depois do backup duplo.

## 6. Fase C (só para registro)

Não faz parte deste procedimento. Antes de qualquer escrita: backup duplo da SafeRam e dos parâmetros, SHA-256 anotado em `checksums/SHA256SUMS-backups.txt` (`backups/README.md`). O teste de `selftest noerr` sugerido no relatório 06 é escrita: entra aqui.

## 7. O que anotar (uma linha por boot ou sessão)

| Campo | Exemplo |
|---|---|
| Data e hora de início | 2026-12-07 09:12 |
| Fase | A (escuta) / B (comandos) |
| Fonte usada | original PPQ-1003D / ATX 450 W; +5 medido: 5,03 V |
| Adaptador e taxa | FTDI DSD TECH, 111607 / ESP32+MAX3232 |
| Pinos do J12 | A = GND, B = RX, C = TX (como na foto) |
| Cabo FireWire | desligado / ligado aos X s |
| Papel / guia | sem papel, guia abaixada |
| LEDs durante o boot | L1 verde em 0 s; L3 pisca 2x em 25 s; L4 vermelho fixo |
| LED D4 da interface | pisca desde 20 s |
| Rajadas no osciloscópio | sim, bit 8,9 µs |
| Última linha do console | "ini system failed to initialize" |
| Destaques do resumo | ERROR=1, INIT FALHOU=1, CBs found=1 |
| Partida | boa / difícil (quantas tentativas) |
| Arquivos | j12_2026-12-07_091200.log / .bin |
| Observações | |

Anote o horário de cada mudança de LED no próprio programa (Enter na fase A, `:nota` na fase B). Fica tudo na mesma linha do tempo do console.

## 8. Salvar e enviar para análise

1. Os arquivos ficam em `logs_j12/` (ou na pasta de `--pasta-log`): `j12_AAAA-MM-DD_HHMMSS.log` e `.bin`. Envie **os dois**.
2. Copie para `backups/` (fora do git) e para um segundo dispositivo. O log de `who are you` e `show sn` tem o número de série; o de `show pmb` tem parâmetros da máquina.
3. Anote o SHA-256 de cada arquivo:
   - Windows: `certutil -hashfile ARQUIVO SHA256`
   - macOS: `shasum -a 256 ARQUIVO`
   - Linux: `sha256sum ARQUIVO`
4. Junte num zip: os `.log` e `.bin`, a tabela da seção 7, o vídeo do painel e a foto do J12 com as letras. Nome sugerido: `AAAA-MM-DD_j12_faseA_fonte-original.zip`.
5. Mande o zip na conversa de análise. **Não publique no repositório** sem trocar o número de série por `XXXXXXXXXXXX`.

---

## English summary

Bench procedure for the J12 console: phase A listen-only (GND + scanner TX only; start `j12_console.py` before power-on, type notes for LED changes and timestamps), phase B read-only commands from the whitelist one at a time (`hello`, `who are you`, `show errors`, `show status`, `show saferam`...), phase C writes only after the double backup and outside this document. Lines starting with a digit or `+ / * -` open a hidden firmware test menu (motor, FPGA, FRAM) and are blocked. Record supply, adapter, baud, LED timeline and the last console line; send both `.log` and `.bin` files, and redact the serial number before publishing.
