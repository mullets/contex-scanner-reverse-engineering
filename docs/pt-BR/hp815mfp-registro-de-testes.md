# HP Designjet 815mfp: registro de testes

Acrescente sessões novas no fim. Anote data, o que fez, o que mediu e o que foi só palpite.

## Sessão 1: 4/dez/2026 (dono na bancada, análise em paralelo)

| # | Teste | Resultado | Rótulo |
|---|---|---|---|
| 1 | Trilhos na placa principal, fonte original, partida boa | 12V_CAM 12,19, 5V_CAM 5,27, +3 3,23, +5 5,03, APEX_SUP 1,79 V; painel apagado x aceso quase igual | MEDIDO |
| 2 | Trilhos com fonte original em partida falha | +5 = 4,95 V | MEDIDO |
| 3 | Trilhos com fonte ATX de PC | Parte de primeira. 5V_CAM 4,98, +5 4,65, +3 3,16 V (abaixo do manual) | MEDIDO |
| 4 | Teste do trimpot da fonte | n=1, inconclusivo | MEDIDO |
| 5 | J18 reencaixado várias vezes | O painel só liga após replugar várias vezes com a PPQ | RELATO |
| 6 | Padrão de LEDs | Diagnostic vermelho + 2 piscadas; Ready ou Wait não anotado | RELATO / NÃO VERIFICADO |
| 7 | Placa de interface removida | Painel mostra Ready 4x (classe IMB/IMD); volta a 2x ao reencaixar | MEDIDO |
| 8 | Desligar cada câmera | O piscar não muda | MEDIDO (consistente com o firmware) |
| 9 | Scan-dump do programa de teste | Erro 30 (correção, câmera B) = 30-141, mais aviso "Lower original guide plate"; guia baixada mas o sensor não lê; depois erro de execução | RELATO |
| 10 | FireWire em 3 PCs, 2 placas IM, 2 portas, 2 cabos | Windows dá o nome; Código 10; também em modo boot; D4 da interface pisca | MEDIDO |
| 11 | Tensões no J12 | 0 V, 0 V, −5,6 V (scanner ligado) | MEDIDO |
| 12 | Fotos da fonte, placa principal, placas IM | Usadas na lista de componentes e nos mapas | FATO |
| 14 | Scan-dump sem o scanner ligado | Dá o mesmo 30-141 e o aviso da placa-guia: **a linha 9 é artefato do programa, não erro real** (informado em 5/dez) | RELATO |
| 16 | Placa principal e fonte | Duas placas principais testadas; a fonte original já foi a um técnico (recap parcial) e nada mudou. Osciloscópio próprio (modelo chinês simples) chega na semana de 7/dez | RELATO |
| 17 | Chip FireWire do lado do computador | PC com Code 10: controlador **VIA**. iMac branco Core 2 Duo: FireWire nativo **Lucent/Agere (ID 5811)**, corrigido em 7/dez pelo kernel.log (antes estava anotado como Texas Instruments), e lá o scanner aparece na lista de dispositivos (linha 15). Ainda não testado: Windows no iMac (Boot Camp) e `ioreg` do SBP-2 | RELATO |
| 15 | iMac branco Core 2 Duo, FireWire nativo (não VIA) | O Relatório do Sistema → FireWire mostra o scanner: a Config ROM é lida também fora da placa VIA. Login SBP-2 ainda não verificado (falta `ioreg`) | RELATO |
| 13 | Erro de câmera e Código 10 com cada fonte | Os dois erros aparecem **com a fonte original e com a ATX** (informado em 5/dez) | RELATO |

Interpretação até agora:

- A fonte original participa da partida difícil (a ATX faz partir). Mecanismo desconhecido. Um simples limiar de 5 V é improvável.
- (6/dez, informado pelo Rafael) No teste da linha 3, a ATX alimentou os **plugues originais do chicote**: o J18 era o mesmo nos dois casos. A partida difícil fica na PPQ (forma da subida ou conectores CN2/CN3) ou na reação da placa a essa subida, não no contato do J18. O Mac do teste é o iMac branco.
- 30-141 aponta para perfil de luz (vidro, lâmpada, calibração) mais que câmera morta, mas a classe do LED precisa ser confirmada.
- A falha de FireWire é comum a todos os PCs e placas IM, então está no lado do scanner (placa principal, J21, estado do firmware) ou na pilha SBP-2 do Windows. O teste Mac/Linux separa os dois.
- (5/dez) Como os dois erros aparecem com duas fontes diferentes, uma dentro e outra fora da faixa, a fonte (nível ou ripple) fica improvável como causa deles. A partida difícil continua sendo um problema separado, da PPQ.

## Sessão 2: prevista para seg. 7/dez/2026

Veja [hp815mfp-arvore-de-decisao.md](hp815mfp-arvore-de-decisao.md) (ordem dos testes) e [hp815mfp-roteiro-de-bancada.md](hp815mfp-roteiro-de-bancada.md) (detalhes). Resultados entram aqui.

## Ferramentas feitas para os testes

| Ferramenta | Para quê |
|---|---|
| [`tools/esp32-monitor`](../../tools/esp32-monitor/scanner_monitor.ino) | Grava a subida dos trilhos de 3,3 V e 5 V na partida, avisa quedas e repassa uma escuta serial. Só divisores de tensão; nunca ligue os pinos 3V3/5V do ESP32 ao scanner |
| [`tools/maps`](../../tools/maps/) | Desenha mapas de pinos sobre fotos das placas |

### 7/dez/2026: osciloscópio FNIRSI DSO152, fonte ATX, ponto +5 da placa principal (terra em GND2)
- [medido] Em regime (AUTO, 2 V/div): Vmax 4,77 V, Vmin 4,52 V, média 4,55 V, Vpp 0,25 V. O Vpp pode estar inflado pela garra de terra longa; repetir com mola de terra curta.
- [medido] Partida ligando a régua (Single, borda de subida, 1 V/div, 10 ms/div, janela de 100 ms, disparo perto de 3,5 V): um pulso estreito de 4,34 V logo no disparo; depois a linha volta a 0 V (Vmin 0,01 V) até o fim da janela. Com o disparo em 2,5 V apareceu um pulso de 3,32 V.
- [dedução] O pulso é um transitório no instante em que a régua liga. A subida de verdade da ATX vem depois dos 100 ms que cabem na tela: pela norma ATX, a saída pode demorar até centenas de ms para subir depois da tomada. O DSO152 só vai até 10 ms/div, então não pega isso.
- [dedução, a testar] Se a fonte original também der um pulso curto, depois um intervalo em zero e depois uma subida lenta, isso é candidato forte para confundir o circuito de reset (capacitor do reset carregado em parte pelo pulso). Com a ATX o scanner parte mesmo com o pulso.
- Próximo: ligar a ATX pelo PS_ON (régua já ligada) para medir a subida sem o transitório da tomada; depois repetir com a fonte original e comparar.

### 7/dez/2026: console J12 e FireWire no iMac (fonte ATX)
- [medido] J12 pino 3 contra o terra da placa: parado em −5,6 V (Vmax −5,62 V, Vmin −5,90 V). Na partida aparecem rajadas de pulsos indo até cerca de +5 V e voltando. Isso confirma que o pino 3 é a saída TX do console, em nível RS-232 de verdade. Nunca ligar TTL ou ESP32 direto nele.
- [medido, vídeo] Com o osciloscópio em 10 µs/div, os pulsos têm largura da ordem de 10 µs, ou seja, um ou dois bits de uns 9 µs. Isso bate com a taxa de 111607 baud tirada do firmware [dedução: a conta é aproximada, feita pelo vídeo].
- [medido] O scanner partiu com a ATX, mas o painel continua piscando o padrão de busca de câmera.
- [medido] No iMac branco, o System Profiler mostra no FireWire: fabricante "Contex", modelo "hp 815mfp", Model 0x25, Unit Spec ID 0x609E, Unit Software Version 0x10483, Firmware Revision 0x0 e uma sub-unidade "hp 815mfp SBP-LUN". Isso confirma os valores que o relatório 35 tirou da Config ROM, e o Model_ID 0x25, que estava como dedução, passa a ser fato. O GUID (EUI-64) foi omitido aqui de propósito, porque identifica o aparelho.
- [dedução] A sub-unidade SBP-LUN vem da Config ROM; ela não prova que houve login (relatório 34). Quem prova o login é o Linux.
- [medido] `ioreg` em laço a cada 10 s no iMac, com o comando dado com o scanner desligado e o scanner ligado logo depois: de 09:48:57 a 09:49:57 nada aparece; às 09:50:07 surge "hp 815mfp" com FireWire Node ID 65472 (0xFFC0, nó 0) e fica igual nas leituras de 09:50:17 e 09:50:27 (o resto da tela ficou fora da foto). O scanner entra no barramento cerca de 60 a 70 s depois de ligado e não sai dele nesse intervalo.
- [dedução] Num barramento de só dois nós, um reset de barramento devolve o mesmo Node ID. Então o Node ID igual não prova que não houve reset; prova só que o objeto do aparelho não sumiu. Próxima leitura: contador de geração ou log do kernel.
- [medido] `/var/log/kernel.log` do iMac: as únicas linhas de FireWire são "FireWire (OHCI) Lucent ID 5811 built-in now active ... max speed s400", uma por boot (a de hoje às 09:34:39). Não há nenhuma linha de SBP-2, de erro ou de reset ligada ao scanner. O controlador do iMac é Lucent/Agere, não Texas Instruments como estava anotado.
- [dedução] O Mac OS X 10.6 não registra resets de barramento por padrão, e sem driver da HP o macOS nem tenta o login SBP-2. Então o log limpo não prova que o barramento esteja estável; prova só que o Mac não tentou falar com o scanner. O próximo passo é o login de verdade (ferramenta no Xcode ou Linux).
- **[correção, 7/dez à noite, research/firewire-2026-12-08/09]** A dedução acima está errada: pelo código aberto da Apple, o transporte SBP-2 do macOS (IOFireWireSerialBusProtocolTransport) casa com Command_Set 0x0104D8 / Spec_ID 0x609E, exatamente os do scanner, e **tenta o login sozinho** (até 8 vezes), sem driver da HP. Os logs desse transporte só existem em compilação de depuração, o que explica o kernel.log limpo. Então o Mac **provavelmente tentou** o login. Teste de custo zero: MacBook/iMac no macOS + console J12 gravando, e `ioreg -p IOService -w0 -l -r -c IOSCSIPeripheralDeviceNub` (apagar o GUID antes de publicar).

### 7/dez/2026: primeiro boot completo capturado no console J12
**Placas usadas: placa principal SUCF01 e placa FireWire IMDB emprestadas pelo Vagner**, montadas no nosso chassi (painel, chicote, fonte ATX). As nossas placas ainda não foram testadas no console. Tudo o que vem do PMB, da SafeRam e da calibração abaixo é da placa do Vagner, não do nosso scanner.

Montagem: J12 pino 3 (TX) no pino 2 do DB9, J12 pino 1 (terra) no pino 5, J12 pino 2 (RX) solto. Adaptador FTDI com DB9, Linux, `picocom -b 111607`. Câmeras A e B **desconectadas de propósito**. Log completo, sem o número de série: [`logs/console/2026-12-07-boot1.txt`](../../logs/console/2026-12-07-boot1.txt).

- [medido] Com o DB9 ligado, o repouso do pino 3 cai de −5,6 V para cerca de −1 V, mas o texto chega perfeito a 111607 baud. A taxa tirada do firmware está confirmada.
- [medido] Versões: Boot code 0041 (20/set/2002), Firmware 0077, Executable 1335 (05/nov/2007), FPGA 0026 (05/jul/2004). CRC32 da flash OK. Flash AMD AM29LV160DB.
- [medido] `Switches: KBD: 1Bh, SCSI: DBh, VAR: 06h, REV: 01h`. A chave do painel SKD está certa (1Bh), igual à gravada no PMB ("Keyboard switch: 1Bh").
- [medido] "Smart card scanner type: 1840", "IMDB board with IEEE1394 present", chip "TSB43AA82 (3h) found". Modelo "Contex hp 815mfp ... (USB id 37)". 37 = 0x25, o mesmo Model ID lido no FireWire do iMac.
- [medido] Os dois PMBs (400000h e 408000h) são válidos; usa o PMB1. Write counter 156, Error flags: None, Number of reboots 0.
- [medido] Calibração: "Calibration time stamp: -1"; perfis mono e cor "invalid"; "dfs checking PFB block 500000h ... invalid" e "mml profile FLASH values are not valid". O scanner carrega valores padrão (CSC identidade, stitch 0, white points 255).
- [medido] Teste de hardware: registradores SU, FPGA 6k/20k/CB carregadas, motor (10 kHz, direção, halt, posição) e todas as RAMs OK. Falha só em "CBs missing: AB", com ERROR 40-35 (câmera A não encontrada) e 40-36 (câmera B não encontrada), e no fim "ini system failed to initialize".
- [medido] FireWire: "pfi1 bus reset", "bus ID 3FFh, node ID 1h of 2 nodes", depois "node ID 0h of 2 nodes", error code 0h. A placa vê o barramento e o outro nó.
- [medido] "WARNING: FLASH boot sector is unprotected".
- [medido] Estatísticas da SafeRam: 4946 digitalizações, 536 boots (28 frios, 27 quentes), 10 calibrações, 141 gravações do PMB na flash, 2637 cargas de documento, 1.204.333 erros, 125.805.974 s ligado (cerca de 34.900 h) e 50.928.059 s de lâmpada (cerca de 14.150 h). "Selftest status: 0".

Deduções:
- [dedução] O pisca de "procurando câmera" e o "ini system failed to initialize" vêm das câmeras desconectadas. Com o sistema sem inicializar, o scanner fica em estado de erro, o que explicaria o Code 10 / NOT READY no host **neste** arranjo. O teste de FireWire só vale com as câmeras ligadas.
- [dedução] As placas do Vagner (principal e IMDB) funcionam no nosso chassi: motor, FPGAs, RAMs e FireWire passam no teste. Isso não diz nada ainda sobre as nossas placas.
- [dedução] A calibração e as estatísticas ficam na flash da placa principal. A calibração inválida e os 4946 scans são da placa do Vagner. A calibração do nosso scanner, se ainda existir, está na nossa placa principal: ela é a peça a proteger e copiar primeiro. Nada de "erase" ou "adjust" em nenhuma das duas sem backup duplo.
- [dedução] O boot sector desprotegido aumenta o risco de qualquer comando que grave na flash. Mantém a regra: só comandos da lista segura.

Próximo passo: (1) com as placas do Vagner, reconectar as câmeras A e B e capturar `boot2.txt`; (2) depois, trocar pelas nossas placas e capturar `boot3.txt` só escutando, para ler o PMB, a calibração e as estatísticas do nosso scanner.

### 7/dez/2026: boot 2 — placas do Vagner com as câmeras A e B ligadas
Log: [`logs/console/2026-12-07-boot2.txt`](../../logs/console/2026-12-07-boot2.txt). Mesmo arranjo do boot 1 (placas do Vagner, fonte ATX), agora com os dois cabos de câmera ligados.

- [medido] Mudou a carga do FPGA das câmeras: "Loading FPGA CB..." seguido de três "FPGA CB done warning" e "ERROR 40-76: CBx, FPGA CB done error". No boot 1, sem câmeras, a mesma carga deu "OK".
- [medido] O teste de eco continua "CBs missing: AB" (40-35 e 40-36). Fim: "ini system failed to initialize" com 40-35, 40-36 e 40-76.
- [medido] Todo o resto igual ao boot 1: SU, FPGA 6k/20k, motor, RAMs, TSB43AA82 OK. Desta vez não apareceu "pfi1 bus reset" (cabo FireWire provavelmente sem computador do outro lado).
- [fato, relatório 04] A carga do FPGA das câmeras é uma só para todas as placas: um fluxo, uma linha de status e uma de done (porta 0x280 bit 11). "Done error" = status alto mas done baixo depois de 3 tentativas.
- [dedução] Sem câmera, nada segura o done em baixo e a carga "passa" (boot 1). Com as câmeras ligadas, pelo menos uma placa CBE não termina a configuração e segura o done em baixo. Como os FPGAs Altera só entram em operação quando o done comum sobe, uma placa ruim deixa as duas sem responder: por isso A e B somem juntas.
- [dedução] Suspeitos, por ordem: alimentação de uma ou das duas CBE, um cabo de câmera (linhas de clock, dado ou done), uma placa CBE.

Próximo teste, sem gravar nada: ligar uma câmera de cada vez (só A, depois só B) e ver se a carga passa e qual letra aparece em "CBs found". Junto, medir nas CBE com o scanner ligado: +5,3 V (C46), +12 V (C14), +3,3 V (C32), +4,85 V (C125).

### 7/dez/2026: identificação das placas de câmera
- [medido] Etiqueta da placa de câmera: **CBIA06L**. É a família CBI (marcação "CBIAdd", dd = revisão), não CBE nem CBF.
- [fato, boot 1 e 2] O firmware escolheu o registro "hp 815mfp ... (LFS - CBIA)" e avisou "Changed model due to switch setting". O firmware em uso (Executable 1335) é posterior ao Build 1172.
- [fato, manual de serviço Contex, nota da troca CBEA → CBIA] A CBIA usa outro CCD e exige firmware Release 61 Build 1172 ou mais novo. O scanner não detecta qual placa está instalada: a chave 6 do SCSI ID tem que estar ON com CBIA. Em scanner de 2 câmeras, as **duas** placas têm de ser CBIA.
- [fato, manual] Pontos de teste da CBI (Fig. 3-2 do FSG/MTM/002): terra em J701 pinos 3 e 4; D3 embaixo +5,3 V; D3 em cima +5,0 V; D2 em cima +5,0 V; D4 embaixo +12 V; D4 em cima +11,6 V; C301 embaixo +3,3 V; C308 embaixo +1,8 V.
- [dedução] Se uma das câmeras for CBEA e a outra CBIA, o fluxo de FPGA da CBIA não configura a CBEA, o done comum fica em baixo e dá exatamente 40-76 com A e B ausentes. Conferir a etiqueta das duas.

### 7/dez/2026: tensões nas duas CBIA e boot 3 com a fonte original
Placas do Vagner (as estatísticas seguem a mesma contagem: boots 537 → 539). Câmeras A e B ligadas. Terra no J701 (pino 3/4) de cada CBIA. Valores mín–máx do osciloscópio. As câmeras foram chamadas de "direita" e "esquerda" porque ainda não se sabe qual é A e qual é B.

| Ponto (esperado) | Direita, ATX | Esquerda, ATX | Fonte original |
|---|---|---|---|
| C301 embaixo (3,3 ±0,1) | 3,20–3,32 | 3,22–3,35 | — |
| C308 embaixo (1,8 ±0,1) | 1,67–1,75 | 1,70–1,92 | — |
| D2 em cima (5,0 ±0,15) | 4,82–4,92 | 4,82–4,95 | — |
| D3 embaixo (5,3 +0/−0,2; mín. 5,1) | **4,80–4,92** | **4,77–4,90** | **5,25–5,35 nas duas** |
| D3 em cima (5,0 ±0,15) | 4,73–4,85 | 4,77–4,87 | — |
| D4 embaixo (12 +1/−0) | 12,02–12,15 | 12,02–12,15 | — |
| D4 em cima (11,6 ±0,6) | 11,35–11,60 | 11,57–11,70 | — |

- [medido] Com a ATX, o 5,3 V que chega nas câmeras fica em ~4,9 V, abaixo do mínimo de 5,1 V do manual. Com a fonte original fica em 5,25–5,35 V nas duas. O resto está dentro da faixa já com a ATX (o D3 em cima da direita encosta no limite inferior).
- [medido] A fonte original não partiu na primeira tentativa (painel apagado, console mudo); partiu depois de reencaixar o J18. O pino 110 não foi medido nessa falha.
- [medido] Boot 3 com a fonte original ([log](../../logs/console/2026-12-07-boot3-fonte-original.txt)): idêntico ao boot 2. Três "FPGA CB done warning", ERROR 40-76, "CBs missing: AB", 40-35/40-36, "ini system failed to initialize". O painel continua piscando o erro de câmera.
- [dedução] A alimentação das câmeras não é a causa do 40-76: com 5,3 V certo o erro continua igual. Ficam: uma das placas CBIA (ou uma CBEA misturada), um cabo de sinal, ou o lado da placa principal que carrega o FPGA das câmeras (este último menos provável, porque sem câmeras a carga dá "OK", mas não descartado).

Próximo teste: uma câmera de cada vez (só a direita, depois só a esquerda), gravando o boot, e conferir a etiqueta da segunda câmera.

### 7/dez/2026: uma câmera de cada vez, nas quatro portas (relato por voz, fonte original, placas do Vagner)
- [medido] Só a câmera da esquerda, porta 1, flat "grande": três "FPGA CB done warning", 40-76, câmeras A e B "not found".
- [medido] Só a câmera da direita, porta 1, mesmo flat: igual.
- [medido] Câmera da direita com o mesmo flat nas portas 2, 3 e 4: igual nas três.
- [medido] Partidas com a fonte original: 3, 2, 1 e 4 tentativas até ligar (falha de partida de sempre).
- [medido] Etiqueta do flat: **6736D130PL0204** (código interno Contex; nenhum resultado público na busca).
- [fato, manual FSG/MTM/002 Fig. 3-2] O conector de cabo da CBI (J501) é de 2 × 25 = 50 pinos, com caixa e chave no meio.
- [dedução] As duas câmeras falham sozinhas, em qualquer porta, sempre com o mesmo flat. Ficam o flat e o lado da placa principal que carrega o FPGA das câmeras (as linhas são comuns às quatro portas). Próximo teste: o outro flat.

### 7/dez/2026: hipótese principal para o 40-76 — pacote de FPGA de câmera errado na placa do Vagner
- [fato, boots 1–5] A flash da placa do Vagner tem "FPGA code 0026" (pacote SUCA00_0026). O firmware escolheu o registro "(LFS - CBIA)".
- [fato, tabela `sixth.tbl` do pacote 6G_1094, não publicada] Para o 815mfp (variante F00, ID 0x1B) o pacote lista **dois** arquivos de FPGA: `SUCA00_0026.fpg` e `SUCA09_0018.fpg`.
- [fato, arquivos .fpg locais] O trecho da placa de câmera dentro de cada pacote é de outro fabricante de FPGA:
  - SUCA00_0026: 49.739 bytes, cabeçalho `FF FF 62 7D 15`, formato Altera (o mesmo estilo do FLEX 6000 da placa principal).
  - SUCA09_0018: 234.456 bytes, cabeçalho `FF FF FF FF 55 99 AA 66`, que é a palavra de sincronismo Xilinx (AA 99 55 66) com os bits invertidos, como o carregador envia (LSB primeiro).
- [dedução forte] 234.456 bytes é o tamanho exato do bitstream de um Xilinx Spartan-IIE XC2S300E. O fluxo Altera do pacote 0026 nunca configuraria um FPGA Xilinx: o DONE fica em baixo e dá 40-76, com qualquer câmera, porta, cabo ou fonte. É exatamente o que se viu.
- [fato, manual Contex] A CBIA "exige firmware novo"; a troca CBEA → CBIA vinha com CD de firmware.
- [dedução] O pacote 0026 serve às CBEA; as CBIA precisam do 0018. A placa do Vagner deve ter vindo de um 815mfp com CBEA. A nossa placa principal, que trabalhou com estas CBIA, deve ter o 0018.
- [não verificado] Qual FPGA está de fato na CBIA (ler o chip grande); e como o 0018, maior (524.197 bytes no .fpg), cabe na faixa de flash 160000h–1CFFFBh.

Testes, sem gravar nada: (1) ler a marcação do maior chip da CBIA; (2) boot com a **nossa** placa principal e as câmeras, olhando a linha "FPGA code" e o "Loading FPGA CB".
- [relato, 7/dez] Segundo o Rafael, as placas do Vagner são idênticas às nossas, e a nossa placa principal dava o mesmo erro de câmera antes.
- [dedução] Se a nossa placa também tiver o pacote 0026, a hipótese do FPGA vale para as duas, e nenhum cabo resolve. Confirmar lendo a linha "FPGA code" num boot com a nossa placa (só escutar) e o chip grande da CBIA. Se confirmar, as saídas são: gravar o pacote 0018 (escrita na flash; só com backup duplo e decisão do Rafael) ou usar câmeras CBEA.

### 7/dez/2026, tarde: boot com a NOSSA placa principal (relato por voz; log a anexar)
- [relato] Nossa placa principal (o log mostra SUCF00) com a IMDB do Vagner, câmeras CBIA ligadas, fonte original (partiu na 2ª tentativa), FireWire ligado. Console: **"FPGA code 0021"** (2005); **"Loading FPGA CB... OK"**. A placa do Vagner tem 0026.
- [relato] O painel saiu do pisca de câmera: power verde, diagnóstico apagado, ampulheta amarela (aquecendo), folha vermelha; com papel, a folha ficou laranja. Console: "pfi1 bus reset ... node ID 0h of 2 nodes, error code 0h" três vezes ao ligar o PC, depois "pss ... warming up / adjusting" e "ppw power up adjustment adjusting".
- [relato] Windows: "IEEE 1394 SBP2 Device" primeiro com **Código 1** (sem driver), não mais Código 10. Depois de instalar o driver Contex A/S 3.0.4.2127 (não assinado; usa scsiscan.sys), "este dispositivo não está funcionando corretamente", sem número de código.
- [relato] Depois de ~30 min a ampulheta não apagou (ajuste ainda em andamento ou travado).
- [fato] O 40-76 da placa do Vagner é coerente com a hipótese do pacote de FPGA: 0026 (CB Altera) falha; 0021 carrega as CBIA. Qual CB o pacote 0021 traz: não verificado (não está entre os .fpg locais).
- [dedução] Com o ajuste preso, o firmware ainda não está "pronto", o que explicaria o driver falhar. Próximo: o log completo deste boot, para ver onde o ajuste para.
- [relato, 15h] `show status` (digitado no console, com a nossa placa): modo 07h ADJUSTING, PIO state "ready adjust", adjust status 08h, adjust error 00h, setting error 00h, sensor status 0006h, "Profile not valid", calibration stamp −1. Depois disso o fio de envio do console foi solto.
- [relato] Uma digitação errada mostrou a lista do menu oculto de testes ("Run test:"). Pela foto, nenhum teste rodou. Regra reforçada: digitar só pela ferramenta `tools/console/j12_console.py`, nunca começar linha com número, nunca Enter vazio.
- [relato] **Faltava a White Background Plate** (a placa branca do Original Guide Plate): o Rafael tinha passado para o outro scanner. [fato, manual] Peça Contex 6729D803R01 ("White Background Plate, 40\""), que serve aos modelos de 36"; o manual pede rodar o Scanner Maintenance depois de trocar.
- [dedução] Sem o fundo branco o ajuste não acha a referência e pode ficar em ADJUSTING sem fim. Teste: recolocar a placa branca, ligar e ver se a ampulheta apaga.
- [relato] A placa branca que estava no 815mfp foi usada no Contex HD Ultra; ela tem a etiqueta **6729D812R01** e estava mais limpa. [fato] Esse número não aparece na lista de peças do manual que temos (lá estão 803/806/814/816); pode ser outra versão ou o código de outro modelo.
- [relato, 15h25] Com a placa branca do HD Ultra colocada na placa-guia (sem batente; encaixada como deu), a ampulheta continuou acesa; console "ppw power up adjusting". Luz do papel vermelha sem papel.
- [fato, manual FSG/MTM/001 §6/§7.2] Aquecimento normal: **cerca de 3 minutos**; pode ser pulado apertando **Forward e Reverse juntos**. A correção do perfil de luz e o stitching da partida só acontecem com a placa-guia **abaixada na posição Normal**. LED Ready: sem papel = apagado (Normal) ou **vermelho (Extended Thickness)**; com papel = verde (Normal) ou **amarelo (Extended Thickness)**.
- [fato, logs] Todos os boots de hoje têm "pss EXT_THICK_ON" e "mml setting ext. thickness: on".
- [dedução forte] O scanner está em modo Extended Thickness (LED vermelho/laranja + console), e por isso não faz o ajuste de partida. Causa provável: um dos dois Media Thickness Adjustment Sliders (nas pontas) puxado para fora, ou a placa-guia não assentada até embaixo. Os detectores ficam sob as tampas laterais. Teste: empurrar os dois sliders para a posição Normal, assentar a placa-guia e ver se o LED Ready apaga sem papel e a ampulheta sai.
- [correção] " Ha!" **existe** no firmware (HEX 0xC2332): é a resposta do console a comando desconhecido. Antes eu tinha procurado só "HA!" em maiúsculas. A foto confirma: cada linha de lixo digitada recebeu " Ha!"; "Show" com S maiúsculo também (comandos são minúsculos).
- [relato, 15h28] Com os dois Media Thickness Sliders empurrados para dentro, a luz vermelha do papel apagou (saiu de Extended Thickness) e o ajuste de partida começou de verdade.
- [medido, foto do console 15h31] O ajuste roda em laço, bancos 0 e 1:
  - "ccd Loading pixel offset values... cancelled (no valid profile)", "ccd Adjustment level: (230,230,230)", "ccd Unable to detect saved light profiles!", "ccd Using current light profile", "No valid profiles - Normal Stitch".
  - **"Adjust OK (BW)"** e **"Adjust OK (RGB)"**: o ajuste de ganho das câmeras passa (as câmeras entregam imagem).
  - "Found wires:" vazio, e **ERROR 32-144 / 32-244: Stitching of Camera A/B failed (unable to stitch camera A: 0 wires found; camera B: 0 wires found; last pixel on camera A / first pixel on camera B is outside stitching area)**. "pad skipped check scanner clean".
  - O LED de diagnóstico (pessoa) pisca em vermelho = condição de erro (erro 32).
- [fato, manual §5 e §7.4] O Stitching Wire é um fio esticado sob o vidro, na área em que as duas câmeras se sobrepõem; as duas precisam ver uma e só uma imagem dele. Causas listadas para o erro 32: sujeira no vidro ou na White Background Plate em frente ao fio; poeira branca no fio; fio partido; câmera fora de foco ou de centragem (ajuste de câmera); e, por último, "Erase Parameter Blocks + Scanner Maintenance" ou troca da SUC.
- [dedução] "0 wires" nas **duas** câmeras aponta primeiro para algo comum às duas: o próprio fio (fora de lugar ou partido), o fundo branco atrás dele (a placa do HD Ultra, de outro código, pode não cobrir a área do fio ou estar fora de posição) ou falta de perfil de luz válido. Ajuste mecânico das duas câmeras ao mesmo tempo é menos provável.
- Próximo, sem gravar nada: olhar o fio sob o vidro no meio da largura (inteiro, esticado, no lugar); limpar o vidro dos dois lados sem empurrar o fio; conferir que a placa branca cobre toda a largura e está assentada; religar e ver se aparece "Found wires" com valores. "Erase Parameter Blocks" está **proibido** sem backup duplo.
- [relato, 15h35] O Stitching Wire está inteiro, esticado no meio, levemente inclinado. A placa branca do HD Ultra pode ter amassado no meio; teste com papel branco liso atrás do fio. Ao levantar a placa-guia o console mostrou "mml setting ext. thickness: on, switch right" (o detector de espessura da direita responde).
- [relato] A lâmpada já foi trocada antes; não se sabe se o Lamp Driver (LME) foi ajustado depois.
- [fato, manual §3.4.2–3.4.3] O ajuste do Lamp Driver (P2, LED3/LED4 da LME, TP7) só deve ser feito com **lâmpada nova**; regular com lâmpada usada baixa a luz. LED3 e LED4 acesos = estabilização dentro da faixa; **LED4 apagado = trocar a lâmpada**. A metade esquerda da LME está em tensão de rede (±200 V em TP3/TP5).

### 7/dez/2026: logs da nossa placa (boot 6 e boot 7)
**Montagem (confirmada pelo Rafael):** placa principal **nossa** (SUCF00) + placa FireWire **IMDB do Vagner**. A nossa IMDB ainda não foi testada.

Logs: [boot 6](../../logs/console/2026-12-07-boot6-placa-rafa-cameras-ligadas.txt), [boot 7](../../logs/console/2026-12-07-boot7-placa-rafa-cameras-ligadas.txt).

- [medido] Nossa placa: "Hardware: SUCF00", REV 00h, número de série vazio, FPGA code 0021 (29/ago/2005), **mmlGetFpgaStartAdr=150000h** e CRC de 150000..1CFFFB (na do Vagner: 160000h). [dedução] A área de FPGA começa 64 KB antes, o que dá lugar a um pacote maior, coerente com o fluxo Xilinx maior da CBIA.
- [medido, importante] No boot 6 o firmware escreveu na flash sozinho: "Both PMB's valid, using PMB0", "**mml PMB format has changed (3->2), writing default PMB values**", seguido de "setting ... to default values" (CSC, wolfson, offsets, white point, profiles, lens, stitch wires) e "**mml storing calibration to FLASH... (profiles invalid) "-1"**". Write counter 1014. Os valores do PMB antigo (formato 3) da nossa placa foram trocados pelos padrões. O bloco de perfis (PFB 500000h) já estava inválido.
- [dedução] Um PMB no formato 3 indica que a placa já rodou um firmware mais novo que o 1335. Ao voltar ao 1335 (formato 2), o firmware reescreve o PMB com padrões. Não foi provocado por comando nosso. Consequência: os valores de stitching e de câmera deste scanner precisam ser refeitos (Scanner Maintenance / SCANtest 6 Test 11).
- [medido] SafeRam da nossa placa: 2513 digitalizações, 102 calibrações, última calibração 4/12/2017, 567 boots, motor de câmera A 12.481 s, Born On Date 161799.
- [medido] No fim do boot 6 aparece "Run test: 4" (o menu de testes recebeu o dígito 4). Um dígito só roda o teste depois de Enter; o log termina sem Enter. [dedução] O teste 04 (Motor UP) não rodou.
- [medido, boot 7] Ao mexer na placa-guia: "ERROR 10-159: Paper jammed", "pad ALERT: No AMP RAM banks are valid for scanning!". Numa das voltas a câmera B achou 3 candidatos a fio nos pixels 1368, 1371 e 1378 (larguras 2,0/5,8/7,4; picos 135/167/160) com "STITCH: lStitchDiff > 500"; a câmera A, nenhum.
- [medido, boot 7] Depois apareceram ERROR 30-240/30-241 e 30-140/30-141: "Unable to readjust analog offset" (even/odd, R/G/B) nas duas câmeras, e "Skipped linearization and stitching because offset adjustment failed". [dedução] O offset analógico é o nível de escuro; abrir a tampa ou o vidro com o ajuste rodando deixa entrar luz e faz esse ajuste falhar. Não abrir nada durante o ajuste.
- [relato] Os flats das câmeras foram trocados de porta com o scanner ligado (risco elétrico); sem mudança no resultado.

### 7/dez/2026: chave DIP de configuração (ao lado do leitor de smart card) e a comunicação
- [fato, serigrafia] 1–3 SCSI ID, 4 SCSI0 TERM., 5 SCSI0 SYNC. OFF, 6 SCSI1 SYNC. OFF, 7 BOOT MODE, 8 TEST MODE.
- [fato, console] As duas placas principais leem "SCSI: DBh" e "Changed model due to switch setting" → registro "(LFS - CBIA)". [fato, rel. 57] A troca de registro acontece quando o bit 0x20 da chave SCSI está apagado. [fato, manual Contex] Com CBIA, a chave 6 tem de estar ON. Conclusão: a posição 6 está fazendo o papel de seletor de CBIA, coerente com as câmeras.
- [fato, logs] O boot segue "REBOOTING - STARTING EXECUTABLE" (não está em BOOT MODE, que apareceria no Windows como SCANNER_BOOT) e não entra em modo de teste (o painel ficaria com Power apagado e diagnóstico vermelho fixo).
- [fato, manual Contex] Com firmware ≥ Build 1172, SCSI ID não pode ser 0 (senão o firmware supõe a chave 6 ON). Os bits de ID de DBh não são todos zero.
- [dedução] Nada na chave explica a comunicação. ID, terminação e sync valem para placas SCSI; com IMDB (FireWire) o que importa da chave é a posição 6 (CBIA), que está certa. O Windows "não funciona" provavelmente porque o scanner fica preso no laço de ajuste (erro 32), sem chegar a READY.
- [relato/fonte] Fotos de nov/2024 no post da HP Community (19/nov/2024): estante, painel, interior com a placa de câmera; nenhuma mostra a chave DIP.
- [medido, Rafael 15h52] Posições da chave: 1 ON, 2 OFF, 3 ON, 4 ON, 5 OFF, 6 ON, 7 OFF, 8 OFF (corrige a leitura incerta de 5/dez, que tinha a 6 ilegível).
- [dedução forte] Lendo posição 1 = bit 0 e ON = 0, isso dá **D2h**, exatamente o valor que o PMB imprime entre parênteses ("SCSI switch: DBh (D2h)"). A chave 6 ON = bit 5 em 0 = seleção de CBIA, como manda a nota da Contex. BOOT MODE e TEST MODE desligados.

### 7/dez/2026: como sair do laço de ajuste (análise estática do 6G_1094)
- [relato] O Rafael já tirou e recolocou uma câmera deste scanner; ela pode estar fora de posição (centragem/foco), o que explicaria a câmera A nunca achar o fio.
- [fato, HEX 0x5ADC1–0x5AFB7, tarefa pad] O ajuste de partida roda em laço por banco (0/1) e modo (cor/PB). Se todos os modos passam, marca o banco como válido (RAM 0x57380[banco] = 1). Se algum falha, espera ~1 s e tenta de novo, **para sempre**. Só sai do laço se o campo do PMB "Halt adjust on error" (+0x2BC) estiver ligado: aí posta a mensagem 8 (erro) ao supervisor pss e liga o flag "suspend adjust" 0xA (0x5AF73–0x5AF99).
- [fato] `halt adjust on` (HEX 0x48B5C → 0x3CA28) grava o campo +0x2BC e chama 0x40B98, que salva o PMB na flash. É escrita. Desfaz com `halt adjust off`.
- [fato] `unadjust` liga o flag volátil "suspend adjust" 2 (0x33618), sem gravar na flash no trecho lido; não leva a READY.
- [fato, log] "pad ALERT: No AMP RAM banks are valid for scanning!": nenhum banco ficou válido. [dedução] Mesmo saindo do laço, não vai digitalizar até um ajuste passar (precisa achar o fio).
- [dedução] Caminho: (1) salvar `show pmb` e `show saferam` em texto (o PMB atual já é o padrão de fábrica, regravado no boot 6); (2) `halt adjust on` pela ferramenta do console, com --permitir-escrita e decisão do Rafael; (3) religar e ver se o Windows conecta; (4) SCANtest 6 Test 9 (imagens do fio, centragem das câmeras) e Scanner Maintenance. Não verificado: se o scanner em estado de erro aceita o SCANtest.

### 7/dez/2026, 16h: `halt adjust on` gravado (decisão do Rafael)
- [relato] Fio de envio religado (J12 pino 2 → DB9 pino 3). Os comandos foram digitados direto no picocom (não pela ferramenta `j12_console.py`).
- [relato] `show pmb` → saiu o bloco de parâmetros; `show saferam` → saíram as estatísticas. **Os dois textos precisam ser anexados** (foto ou arquivo); ainda não chegaram ao repositório.
- [relato] `halt adjust on` → o scanner respondeu "OK". [fato, rel. de hoje] Esse comando grava o campo +0x2BC do PMB e salva o PMB na flash. Para desfazer: `halt adjust off`.
- [relato] Scanner desligado e religado; aquecendo. O Windows ainda mostrava o ponto de exclamação durante o aquecimento.
- [dedução, não verificada] Com o flag ligado, na primeira falha de stitching o firmware deve parar de repetir, avisar o erro ao supervisor e suspender o ajuste, continuando ligado e respondendo no console. Se o FireWire passa a funcionar nesse estado, ainda é preciso ver.
- [relato, 16h10] Com `halt adjust on`, o laço **parou**: na primeira falha de stitching o scanner foi para NOT_READY ("pad ALERT: No AMP RAM banks are valid for scanning!" continua) e o LED de diagnóstico (pessoa) pisca devagar em vermelho, com Power verde. Confirma a análise do 0x5AF73.
- [relato, 16h15] PC de painel original da HP: Windows 2000 5.00.2195 SP4, registrado para "HP DJCC", x86 Family 6 Model 8 Stepping 10, 261.688 KB de RAM, papel de parede com menus da HP, "System Version 8.0". No Gerenciador de Dispositivos o scanner aparecia desativado; Rafael reativou e o Windows pediu para reiniciar. Próximo: o mesmo teste no iMac com Windows XP (drivers mais novos), um computador por vez no FireWire.
- [relato] No PC de painel, o software do scanner informa "System" versão **3.0.4 build 02809** (o Rafael leu como "ID System"; provavelmente o WIDEsystem da Contex, a confirmar pelo nome na tela). O driver instalado hoje era Contex A/S 3.0.4.2127.
- [relato + fonte] O PC de painel original é um **Advantech PPC-153T** (painel de 15" com touchscreen, Pentium III 850 MHz), restaurado com os dois CDs de recuperação. Pela ficha da Advantech ele tem um único slot PCI/ISA; a placa FireWire fica nele (foto de 5/dez: placa VIA VT6306). Antes de reiniciar, o Gerenciador de Dispositivos dizia "este dispositivo não está funcionando corretamente" (com o scanner parado em NOT_READY pelo halt adjust).
- [relato, 16h22] Depois de reiniciar o Windows 2000, o scanner continua sem comunicar. Mensagem no Gerenciador de Dispositivos: "Este dispositivo não está funcionando corretamente e pode ser necessário substituí-lo. Entre em contato com o fabricante do dispositivo para obter auxílio." Número do código ainda não anotado. Scanner continua em NOT_READY (halt adjust). Próximo: FireWire no iMac com Windows XP, cabo desligado do PC de painel.
- [relato, 16h24] iMac com Windows XP: o XP pediu driver na hora; instalado o driver da Contex por "instalar de uma lista". Resultado: **Código 10**. No console, ao ligar o FireWire no iMac: "pfi1 bus reset" (duas vezes) e "pfi1 bus ID 3FFh, node ID 0h of 2 nodes, error code 0h". Nenhuma outra linha.
- [fato, firmware 6G_1094] Formato da mensagem: "pfi%c bus ID %Xh, node ID %Xh of %d nodes, error code %Xh" (HEX 0xF40CB). [dedução] O chip FireWire do scanner (TSB43AA82) vê o barramento com 2 nós (o scanner e o iMac), sem erro: cabo e camada física estão bons. Bus ID 3FFh é o valor padrão de "barramento local".
- [fato, firmware] Existem mensagens de login SBP-2 ("Login node ID: %02Xh, EUI64...", "pfi%c SBP %s" com LOGIN/QUERY_LOGINS/RECONNECT etc.). Elas não apareceram. [incerto] Nos boots anteriores (Win2000 com Código 1) também não apareceram, então podem depender de nível de trace; não dá para concluir que o computador nunca tentou o login.
- [fato] Comandos de console existentes: "show trace levels", "show trace", "set trace level", "show errors", "show scsi status". Ainda não verificado se "set trace level" grava na flash.

### 7/dez/2026, 16h27: `show status` e `show trace` pelo SSH (log: logs/console/2026-12-07-1627-show-status-show-trace.txt)
- [relato] Rafael entrou por SSH do Mac mini no notebook (campvision2) e abriu o picocom com `-g console-1627.txt`. Digitou `show status`, `show tracelevel` (resposta "Ha!", comando inexistente) e `show trace level`.
- [fato, log] `show trace level` imprimiu o **buffer de trace guardado na RAM**: o boot inteiro, o erro de stitching e tudo depois. Não houve reboot: "Time since boot" é 1340 s no começo e no fim. [dedução] O console aceita o prefixo `show trace` e ignora o resto. Serve para recuperar o boot sem religar.
- [fato, show status] Scanner mode 03h (NOT_READY), Stitch errors 01h, Adjust errors 00h, Profiles not valid, Calibration stamp -1, sense state 3A84.
- [fato, boot no buffer] Executable 1335 (5/nov/2007), Boot 0041, FPGA 0021. "Both PMB's valid, using PMB1", write counter 1016 (era 1014 no boot 6: +2 desde então, uma delas o halt adjust). "Halt adjust on error: on (off)" confirma a gravação. O texto completo do PMB e da SafeRam ficou neste log: **é o backup em texto que faltava**.
- [fato] Nesta tentativa a câmera B achou um fio no pixel 1089 (largura 2,95, pico 109); a câmera A, nenhum. Parâmetro de busca "Camera A/B stitch wires: 1250, 4, 9600, 4".
- [fato] Depois do NOT_READY: vários "bus reset", um "node ID 0h of 1 nodes" (cabo tirado do PC da HP) e de novo "of 2 nodes" (iMac). Nenhuma linha de login.
- [fato, PMB] Níveis de trace existentes: ccd, err, hsu, hts, mml, pad, pio, pop, sci, sns, ppw, pcd, todos em 0. Não há módulo "pfi" na lista.
- [fato, firmware HEX 0x3B3E8] `set trace level` aceita níveis 0 a 5, grava o nível no PMB (+0x1C + módulo) e chama 0x40B98 (salva o PMB na flash). **É escrita na flash.**
- [fato, firmware HEX 0x34DF8] O "sense state" do `show status` vem de uma tabela fixa indexada pelo estado do papel (variável RAM 0x482C0), com 17 posições: 3A80, 3A00, 3A80, 3A82, 3A82, 3A82, 0, 0, 0, 0, 3A86, 3A80, **3A84** (posição 12), 3A81, 3A00, 3A83, 3A83. O valor vai para 0x4829C. [dedução] É um código SCSI: ASC 3Ah = "medium not present" (sem documento), com ASCQ 80–86 próprio da Contex para cada situação. Só 4 estados (posições 6 a 9, provavelmente com papel carregado) dão 0 (pronto). Sem papel o scanner sempre responde 3Axx, e isso é normal para scanner de alimentação. **Não explica o Código 10.**
- [fato, HEX 0x547BF] Outra rotina trata 3A00, 3A80–3A82 e 3A84–3A85 juntos, como uma classe à parte dos outros erros.
- [correção] Na conversa por voz eu disse que as chaves tinham sido mexidas e por isso o SCSI passou de DBh para D2h. Errado: o Rafael só leu as chaves. Em boots anteriores o PMB guardava DBh e mostrava a chave real entre parênteses ("DBh (D2h)"). Agora o PMB já está em D2h, então só aparece um valor. [incerto] Essa mudança no PMB veio de uma das gravações automáticas (contador 1014 → 1016).
- [relato, 16h31] Depois de o Rafael trocar a porta FireWire: "pfi1 bus ID 3FFh, node ID 0h of 3 nodes, error code 0h". [dedução] Agora há 3 aparelhos no barramento: o scanner e mais dois. Provavelmente os dois computadores ligados ao mesmo tempo, pelas duas portas da IMDB.
- [relato, 16h42] Scanner religado depois que o console parou de responder (o eco das letras sumiu e o LED de diagnóstico ficou vermelho fixo; depois do religamento o boot apareceu normal). Durante o aquecimento, no painel: **diagnóstico vermelho pisca 1 vez e a luz verde pisca 4 vezes**, em ciclo.
- [fato, manual Contex FSG/MTM/001 §7.3.1] Diagnóstico piscando + Ready piscando 4x (Wait apagado) = "Error on IMB/IMD-Board" (a placa FireWire, hoje a IMDB do Vagner). Wait piscando 4x seria "Correction of Camera D failed", que não se aplica a um scanner de 2 câmeras. [a confirmar] Qual LED pisca verde: o Ready (último) ou o Power. O firmware tem "ERROR 60-85: IMx, 1394 chip error"; procurar ERROR 60 no console.

### 7/dez/2026, ~16h40: placa FireWire (IMDB) deixou de ser detectada (log: logs/console/2026-12-07-1640-boot-IM-board-NOT-present.txt)
- [relato] Sequência: o Rafael trocou o cabo FireWire de porta (o console passou a mostrar "of 3 nodes"); depois o console parou de responder (sem eco das letras), com o LED de diagnóstico vermelho fixo. Scanner desligado e religado.
- [fato, log] No boot novo: "**IM board NOT present**" (antes, em todos os boots de hoje: "IMDB board with IEEE1394 present" e "1394 chip TSB43AA82 (3h) found"). Sem placa, o firmware tenta as portas SCSI e dá "ERROR 60-29: IMx, SCSI 0 reset error, ID=2 SYNC TERM" e "ERROR 60-32: IMx, SCSI 1 reset error"; "pss FATAL_ERROR: INITIALIZING->NOT_READY"; "**ini system failed to initialize**". Não houve aquecimento nem ajuste. show status: pio state=NOT_READY, sense state=0000.
- [fato] Bate com o código do painel (diagnóstico pisca + Ready 4x = "Error on IMB/IMD-Board", manual §7.3.1).
- [dedução] A IMDB do Vagner sumiu do barramento interno. Causas possíveis, sem ordem de probabilidade: placa saiu um pouco do encaixe ao mexer no cabo; mau contato no conector placa-mãe/IMDB; defeito na IMDB que apareceu agora (o travamento anterior do console pode ter sido o começo). O "3 nodes" pouco antes pode ter relação, não verificado.
- Próximo: desligar, tirar e reencaixar a IMDB, conferir o conector e religar. Se continuar "NOT present", testar a nossa IMDB. `set trace level` adiado: não houve gravação; trace continua 0 e write counter 1016.

### 7/dez/2026, ~16h48: `set trace level sci 3` gravado e primeiro boot com a NOSSA IMDB (log: logs/console/2026-12-07-1648-boot-IMDB-rafael-sci3.txt)
- [relato] Com a IMDB do Vagner ainda ausente, o Rafael digitou `set trace level sci 3` (decisão dele, depois de errar duas vezes: "Set level trace sci 3 Ha!", "Set trace ek Ha!"). Resposta: "Set trace level sci 3 OK!" e o scanner reiniciou.
- [fato, log] No boot seguinte: "Trace level sci: 3 (0)", write counter **1017** (era 1016), "No of writes to Flash PMB: 3143", usando PMB0. **Gravação na flash feita.** Para desfazer: `set trace level sci 0`.
- [relato] Conector da IMDB do Vagner com **zinabre** (oxidação) por baixo. A placa foi tirada para limpar depois. [dedução forte] Mau contato nesse conector explica o "IM board NOT present" que apareceu depois de mexer no cabo.
- [fato, log] Com a **IMDB do Rafael**: "IMDB board with IEEE1394 present", "hfi chip ID: 43008204 82044300", "**1394 chip TSB43AA82 (4h) found**" (a do Vagner mostrava **(3h)**: revisão de chip diferente). O barramento vê 2 nós, error code 0. **A nossa IMDB funciona** na parte que dá para ver até aqui.
- [relato] No Windows o scanner apareceu primeiro sem o ponto amarelo e, logo depois, com ele.
- [fato, log, só visível com sci=3] O firmware imprime a Config ROM IEEE 1212 que grava no chip ("WRITE/READ CONFIG ROM", 0x00 a 0x80, leitura igual à escrita). Decodificação:
  - Bus info: 0420EBE1, "1394", 00FF2000 (max_rec=2), GUID em 0C/10 (OUI 0008C3 da Contex + número de série da placa; não publicado).
  - Root directory: Vendor ID 0x0008C3; descritor de texto "Contex"; Node capabilities 0x0083C0; Unit directory em 0x28.
  - Unit directory (10 entradas): Unit_Spec_ID 0x00609E e Unit_SW_Version 0x010483 (**SBP-2**), Command_Set_Spec_ID 0x00609E e Command_Set 0x0104D8 (**SCSI/SPC**), Management_Agent CSR offset 0x004000, Unit_Characteristics 0x000A08, chave 0x3D = 4, **Logical_Unit_Number 0x060000 (tipo de dispositivo 06 = scanner, LUN 0)**, Model_ID 0x000025 (=37, o "USB id 37" do boot), texto "hp 815mfp".
  - [dedução] Config ROM completa e no padrão SBP-2. O Windows enumera o aparelho por ela, e foi por isso que ele apareceu antes de o scanner ficar pronto. Se o Código 10 aparecer, a falha deve estar depois, no login SBP-2 ou nos comandos SCSI. Com sci=3 isso deve aparecer no console.
- [relato, 16h53] IMDB do Rafael + sci=3, scanner em NOT_READY depois do mesmo ERROR 32-144 (câmera B achou fio no pixel 1088). No XP: Desativar, esperar, Ativar. O ponto amarelo continuou (Código 10). **O console não mostrou nenhuma linha nova**, nem bus reset.
- [dedução, não verificada] Ou o Windows não manda o login SBP-2 (a falha seria do lado do Windows, antes de falar com o scanner), ou o nível 3 do sci não imprime o login (as mensagens "Login node ID" e "pfi%c SBP %s" existem no firmware, mas não achei o que as libera). Tentei ler o nível exigido pelo cabeçalho de cada mensagem na tabela de textos: todas têm o mesmo formato, então ele não indica nível.
- [fonte, contex.com/support/software-widesystem-older] WIDEsystem **5.0.1 Build 61487** está marcado como "Final XP Edition" (jan/2015). [fonte, Copytechnet "how to install an hp4200 815mfp scanner on windows 7"] Um usuário fez o 815mfp funcionar no Windows 7 com o WIDEsystem **3.9.1 Build 38072**, trocando manualmente o driver do "Contex hp815mfp IEEE 1394 SBP2 Device" para Contex A/S → "HP Scanner (1394)". [fonte, bancos de drivers] O driver 1394 da Contex no WIDEsystem 4.4 é o ctxwia.inf 4.4.0.49877 (2013), com ID de hardware no formato SBP2\CONTEX__&...&CMDSETID104D8. O CMDSETID104D8 bate com o Command_Set 0x0104D8 da Config ROM.
- [relato, 16h55] Computador do teste XP: o iMac (Core 2 Duo T7400 2,16 GHz, 2 GB) com Windows XP Professional versão 2002 SP3, WIDEsystem 5.0.1 Build 61487. FireWire do iMac: Lucent/Agere, ID 5811 (visto no ioreg do Mac OS X 10.6 em 7/dez), controlador OHCI que costuma funcionar bem com SBP-2. [dedução] Com controlador OHCI bom e a versão final do WIDEsystem para XP, a combinação de software está certa. Falta saber o motivo do Código 10, pelo Visualizador de eventos e pelos arquivos do driver.
- [relato, 16h57, por voz; o texto do evento ainda não chegou a este registro] Visualizador de eventos do XP: erro com origem **sbp2port** na hora do Ativar, com C0000185 nos bytes de dados. [fato, Windows] 0xC0000185 = STATUS_IO_DEVICE_ERROR. [dedução] O sbp2port (o driver do Windows que faz o login SBP-2) chegou a tentar falar com o scanner e recebeu erro de E/S, e o console do scanner (sci=3) não registrou nada. Hipóteses a separar: a escrita do login no Management Agent (CSR 0x004000) não é aceita ou não recebe resposta do chip TSB43AA82; ou o firmware não atende login enquanto está em NOT_READY.
- [fato, firmware] O nível de trace do sci fica no PMB +0x1C+8 = **+0x24**. É esse o nível de depuração `[[0x102B4]+0x24]` que libera as mensagens do pfi (análise links/03, §6.1). [dedução forte] Com sci=3 as linhas "pfi1 SBP LOGIN" e " - node ID…EUI64" teriam aparecido se o firmware recebesse o login. **O firmware não recebeu login nenhum**, e mesmo assim o sbp2port do Windows deu STATUS_IO_DEVICE_ERROR. As linhas "pfi1 bus reset" aparecem, então a interrupção da IMDB chega à CPU: a hipótese H1 (IRQ morta) cai.
- [hipótese nova, a testar] O chip pode estar respondendo "ocupado" (bit Bsy0 do registrador 08h do TSB43AA82, que manda ack_busy a todo pacote recebido) ou com o Management Agent desligado (MAgtVld do registrador 44h). Teste só de leitura pelo console, com o comando `inw reg` (aceita 0x…): `inw reg 0x1014` (metade alta do reg. 08h; Bsy0 = bit 0800h, ACArbOn = 0100h), `inw reg 0x108c` (metade alta do reg. 44h; MAgtVld = 8000h, MAgtBsy = 4000h), `inw reg 0x101c` e `inw reg 0x1018` (registrador de interrupção 0Ch). Não ler as portas 0x1100–0x1114 nem 0x11FC: são FIFOs e a leitura consome dados.
- [medido, 17h02, console, IMDB do Rafael, NOT_READY, depois de o XP dar Código 10] Leituras só de leitura dos registradores do TSB43AA82 (metade alta = porta+4):
  - `inw reg 0x1014` (reg. 08h Control, metade alta) = **C500h**: bit 0800h (**Bsy0**) **desligado**; bit 0100h (ACArbOn, que o firmware liga) ligado, o que confere com o mapeamento das metades. Bits TI 0, 1 e 5 também ligados (significado a conferir no datasheet).
  - `inw reg 0x108c` (reg. 44h ORB fetch control, metade alta) = **9008h**: **MAgtVld = 1** (8000h), **MAgtBsy = 0** (4000h); bits 1000h e 0008h ligados (a conferir).
  - `inw reg 0x101c` / `inw reg 0x1018` (reg. 0Ch Interrupt) = 0006h / 7400h: bits TI 13, 14, 17, 18, 19 e 21 pendentes, nenhum deles na máscara que o firmware habilita (TI 0, 2, 4, 24, 26–29, 31). **AgntWr (TI 31) = 0 e MOREnd (TI 26) = 0.**
  - [dedução forte] O chip **não** está respondendo "ocupado" (hipótese Bsy0 cai), e o Management Agent está **ligado e livre**. Mesmo assim nenhum ORB de login foi buscado. O pedido de login do Windows não chega ao chip como escrita válida no Management Agent, ou o Windows desiste antes de mandá-lo. Isso aponta para o caminho host → cabo → PHY/link na escrita, ou para algo que o Windows lê e rejeita antes do login.
- [medido, 17h02] `show scsi status`: "1394 unit 1 (IDLE,IDLE)"; "Bus ID 3FFh, node ID 0h of 2 nodes, EUI64: [GUID omitido]"; "**Login node ID: 3Fh, EUI64: FFFFFFFFFFFFFFFFh**" (ninguém logado); 0 quads in CRF; 0 DT/DR/AT/MT/CT1/CT2 errors; "Scanner not reserved"; "psp idle". [dedução forte] Confirma pelo próprio firmware: **nenhum login foi aceito** desde o boot, e o chip não registrou nenhum erro de transação.
- [relato, ~17h00] Antes dessas leituras o FireWire "caiu sozinho" e houve um bus reset sem ninguém mexer. [dedução] Ligação instável. Junto com "lê a Config ROM, mas o login nunca chega", isso volta a apontar para a camada física/alimentação do chip: o 3,3 V da IMDB (o TSB43AA82 precisa de pelo menos 3,0 V; no início do projeto o trilho foi medido baixo) ou o cabo/conector. **Próximo:** medir o 3,3 V na IMDB com o scanner ligado e testar outro cabo FireWire.
- [fato, manual Contex FSG/MTM/001 §3.9.1 e Fig. 3-12, placa IMD; a IMDB deve ter os mesmos pontos, a confirmar na placa] Pontos de teste da placa de interface, medidos em relação a **GND_T1**: **+3,3V_A1** (silkscreen; o manual chama "+3.3V_D1"), ao lado direito do chip FireWire IC6 = **+3,3 V ± 0,1 V**; **+5,0V_D1** = +5,2 V (+0/−0,2); **R34, lado de cima** = +5,3 V (+0/−0,2); D2 catodo = +5,0 V (só termination power do SCSI, não existe na IMDB). A alimentação entra pelo J2 (4 pinos). Nenhum ajuste na placa.
- [medido, 17h05, Rafael, multímetro, IMDB do Rafael, fonte original PPQ-1003D, scanner em NOT_READY] **+3,3V_A1 → GND_T1: oscila entre 3,17 V (mínimo) e 3,30 V (máximo).** [fato] Faixa do manual Contex: 3,3 V ± 0,1 V (mínimo 3,20 V). O mínimo lido fica **abaixo da faixa** e a variação é de ~130 mV num multímetro (que mostra só a média lenta, então os vales reais podem ser mais fundos). [dedução] Não chega a provar a causa (o chip TI funciona a partir de ~3,0 V), mas é o primeiro desvio de especificação achado no caminho do FireWire e combina com "leitura curta passa, escrita do login some" e com a ligação caindo sozinha. Próximo: medir o 3,3 V na saída da fonte e no J18 para separar queda nos fios de fonte fraca; se a fonte estiver no limite, subir o 3,3 V no trimpot da PPQ-1003D até ~3,35 V medidos na IMDB.
- [medido, 17h05, IMDB do **Rafael**] **+5,0V_D1 → GND_T1: oscila entre 5,17 V e 5,30 V.** [fato] Faixa do manual: +5,2 V +0/−0,2 (5,0 a 5,2 V); o máximo lido passa 0,1 V do limite. [dedução, a verificar] Os dois trilhos oscilam com a **mesma amplitude (~130 mV)** e, ao que parece, juntos. Isso sugere que quem varia é a **referência de terra** da IMDB (mau contato no terra do J2 ou do J21) ou uma modulação comum vinda da fonte/carga, e não um regulador isolado. Teste para separar: medir os mesmos pontos com a ponta preta no terra da placa principal (ou no chassi) em vez do GND_T1, e medir a diferença entre GND_T1 e o terra da placa principal (deveria ser ~0 V).
- [medido, 17h07, IMDB do Rafael] Diferença entre **GND_T1 da IMDB e o chassi** do scanner: varia de **0,2 a 0,7** (unidade a confirmar: V ou mV). [dedução, depende da unidade] Se forem centenas de mV, há uma diferença grande de terra entre a placa de interface e o chassi. O cabo FireWire liga esse terra ao terra do computador, e correntes pelo cabo/blindagem explicariam a ligação instável e as transações perdidas. Se forem décimos de mV, é normal.
- [relato, 17h08] A IMDB do Rafael está **sem os parafusos de fixação** (a figura do manual mostra furos de fixação nos cantos da placa). [dedução forte] Sem parafusos, o terra da placa e a blindagem dos conectores FireWire ficam ligados ao chassi só pelos pinos do J21/J2. Isso explica a diferença de terra contra o chassi, a oscilação igual nos dois trilhos e, com o cabo FireWire ligado ao terra do computador, a ligação instável. Próximo: desligar, parafusar a placa com todos os parafusos e espaçadores metálicos, medir de novo GND_T1 × chassi (esperado ~0) e o 3,3 V, e repetir o Desativar/Ativar no XP com sci=3.
- [correção de unidade, 17h08] A diferença GND_T1 × chassi é **0,02 a 0,07 V (20 a 70 mV)**, não 0,2 a 0,7. [dedução] É moderada e variável, compatível com placa sem parafusos (terra só pelo conector), mas sozinha não explica uma falha grande. Parafusar a placa continua sendo o próximo passo.

### 7/dez/2026, 17h10: IMDB aterrada e CRC da Config ROM
- [relato/medido, Rafael] IMDB do Rafael **presa e aterrada ao chassi**. Medidas com ela aterrada: +3,3V_A1 entre 3,20 e 3,35 V, +5,0V_D1 = 5,32 V, R34 (lado de cima) = 5,35 V, "bem mais estável". Antes: 3,17–3,30 / 5,17–5,30 / 5,20–5,32 V. O ponto D2 não tem o componente (0 V; é o termination power do SCSI, que não existe na IMDB).
- [log, 17h13] Depois de aterrar e trocar a porta: bus resets normais ("of 1 nodes" com o cabo fora, "of 2 nodes" com o cabo de volta, error code 0h). **Continua sem nenhuma linha de login.** [dedução] O aterramento estabilizou as tensões, mas não resolveu: a falta de login não vinha (só) do terra.
- [fato, cálculo sobre a Config ROM real lida no console, CRC-16 da IEEE 1212 conferido nos outros blocos] CRCs: root directory 0F09 **certo**; unit directory EB10 **certo**; folhas de texto FAD7 e B260 **certas**; **cabeçalho do bus info block: gravado EBE1, correto 848B → ERRADO.** Confirma na prática o bug apontado pela análise estática (links/03 §3: o firmware calcula esse CRC sobre 0x420 quadlets em vez de 0x20).
- [hipótese, NÃO VERIFICADA] Se o barramento 1394 do Windows (1394bus.sys) marcar o nó como de ROM inválida por causa desse CRC, o sbp2port pode falhar com STATUS_IO_DEVICE_ERROR **sem mandar nenhum pacote de login**, que é exatamente o que vimos (Windows dá erro, chip sem AgntWr, firmware sem login). Contra: o Windows leu e mostrou nome e IDs do aparelho, e não se sabe se este mesmo firmware (Executable 1335, nov/2007) já funcionou com o PC de painel original. A favor de o firmware ter sido trocado em algum momento: no boot 6 o PMB estava no formato 3 e o firmware atual usa o formato 2 ("PMB format has changed (3->2)"), ou seja, quem gravou o PMB era um firmware mais novo que o atual.
- [relato, 17h16, Rafael] **Pendência da fonte:** continua o problema de partida da fonte PPQ-1003D. [hipótese do Rafael, a testar] Ruído da fonte pode estar por trás dos erros de FireWire. [dedução] Combina com as oscilações de ~130 mV vistas hoje nos trilhos da IMDB antes do aterramento, mas o login continuou ausente com as tensões estáveis no multímetro. O multímetro não mostra ruído rápido, então só osciloscópio no +3,3V_A1 (e no J18) separa isso. Teste barato que separa as duas hipóteses: alimentar o scanner pela solução DC-DC (docs/pt-BR/solucao-barata-fonte.md) e repetir o Desativar/Ativar.
- Encerrado às ~17h16. Estado deixado: placa principal do Rafael, IMDB do Rafael aterrada, **halt adjust on** e **trace sci=3** gravados no PMB (write counter 1017). Para desfazer quando calibrar: `halt adjust off` e `set trace level sci 0`.
- [arquivos, 17h20] Os arquivos que o picocom gravou no notebook foram copiados para o repositório: logs/console/2026-12-07-1627-console-arquivo-picocom.txt (16h27–16h31, IMDB do Vagner) e logs/console/2026-12-07-1636-1718-console-mudar-trace-arquivo-picocom.txt (16h36–17h18: IM board NOT present, sci=3, boot com a IMDB do Rafael, inw reg, show scsi status 2×; GUID omitido). O console-1627-vamos-mudar-trance-level.txt veio vazio. O boot7 enviado é igual ao que já estava no repositório.

- **[fato, Rafael, 8/dez 12h06]** O log de 12h01 foi com a fonte trocada (qual fonte: a confirmar) e o scanner ligado em **220 V**. Resultado: as duas câmeras acham 0 fios (ontem a B achava em ~1088) e o FireWire continua sem nenhuma linha de login.
- **[fato, Rafael, 8/dez 12h10]** A fonte do teste era a **PPQ-1003D do Vagner** (outra unidade), em 220 V. **Também não ligou de primeira.** A lâmpada acende no ajuste e todas as tensões estão boas. [dedução] Com duas PPQ diferentes falhando na partida, e em 220 V (onde o circuito de partida tem o dobro de folga), o defeito de partida não é de uma unidade de fonte nem da rede de 127 V: aponta para o lado do scanner (subida da tensão × reset da placa principal, carga no J18) ou para o projeto da PPQ com esta carga. Com a ATX ligou de primeira.
- **[medido, 8/dez 12h17]** `inw reg 0x101c` = **0016h** (em 7/dez 17h02 era 0006h). A diferença é o bit 0010h, que pelo estudo research/firewire-2026-12-08/05 é **HdrErr: o chip recebeu pelo menos um pacote com cabeçalho corrompido (CRC errado)**. 0x108c = 9008h (agente livre, login não buscado), 0x1088 = 0F00h, 0x10c4 = FA00h, 0x10c0 = 0000h, 0x1018 = 7400h. [dedução] Primeira evidência direta de problema na camada física (cabo, porta, PHY, terminação, alimentação/PLL ou velocidade S400): pacotes chegam corrompidos e o chip os descarta sem resposta, o que explicaria o login que nunca chega. Ressalvas: mapa de bits tirado do datasheet da variante A-EP; uma leitura só; condição do teste: PPQ do Vagner, 220 V.
- **[medido, 8/dez 12h20] Outra porta da IMDB:** o HdrErr (bit 0010h do 0x101c) continua. Logo depois de um bus reset o registrador volta a 0006h (a interrupção apaga os bits) e **em poucos segundos volta a 0016h**. Login continua ausente (9008h, 0F00h, show scsi status igual). [dedução] Pacotes corrompidos chegam de forma repetida, nas duas portas: não é a porta. Suspeitos: cabo, controlador do PC, PHY/PLL do TSB43AA82, alimentação da IMDB, velocidade S400. Teste A–B seguinte: mesma leitura com a ATX no lugar da PPQ, e com outro cabo.
- **[medido, 8/dez 12h24] MARCO: com outro cabo FireWire, pela primeira vez o pedido de login chegou ao firmware.** Console: `pfi1 MANAGEMENT_REQ: IDLE->REQUEST`, `dfi1 read empty MRF (10000000h)`, `pfi1 ML_PFI_AGENT_WRITTEN` (o PC escreveu no agente de gerência), depois `pfi1 TX_ERROR: REQUEST->IDLE` e `pfi1 MAN TX ERROR`. [dedução] O cabo antigo corrompia os pacotes (HdrErr); com o novo, a escrita do login passa. A nova falha é na **transmissão do scanner para o PC** durante o login (busca do ORB / leitura do EUI-64 / resposta), ou a fila MRF chegou vazia. Próximo: ler 0x101c, 0x10c4, 0x10c0, 0x1088, 0x108c e show scsi status logo após; repetir; Linux/Mac para ver a resposta do lado do PC.
- **[medido, 8/dez 12h26]** Segunda tentativa igual. `0x101c` = **0004h** (HdrErr sumiu com o cabo novo). `0x10c4` = **F210h** (padrão FA00h) — bit 0010h = **MTErr**: o chip aceitou a escrita do login e **falhou ao buscar o ORB na memória do PC**, o que bate com "read empty MRF" e "MAN TX ERROR". `0x10c0` = 0000h; `0x108c` = 9008h. O contador "MT errors" do show scsi status continua 0 (conta outra coisa). [dedução] Causas possíveis da busca falhar: o PC não responde à leitura do ORB (endereço/node ID do ponteiro, driver), resposta corrompida ou em velocidade que o chip não aceita, ou tempo esgotado. O lado do PC (Mac ioreg / Linux com firewire_ohci debug) diz qual.

### 8/dez 12h37 — IMDB do Vagner + cabo novo: novo erro "50-217 DRFEND: IDLE"
- **Fato:** boot normal (chip TSB43AA82 rev. 3h, ROM gravada, 2 nós). Até 12h36: nenhuma tentativa de login, todos os contadores em 0.
- **Fato:** depois de mexer no cabo do lado do PC: 8 vezes "ERROR 50-217: pfi event (DRFEND: IDLE)", nenhuma linha MANAGEMENT_REQ e um "node ID 5h of 2 nodes" (incoerente).
- **Fato (firmware, research/firewire-2026-12-08/01):** DRFEnd é a interrupção TI29, "fim de transferência na fila de recepção de dados" (DRF), usada na fase de dados de um comando, depois do login. A máquina de comandos estava em IDLE (sem login), então o firmware acusa 50-217 e reinicia o pfi.
- **Dedução:** com a IMDB do Vagner, o chip sinaliza movimento na fila de dados sem login nenhum. Esse comportamento é diferente do da IMDB do Rafael (lá, o login chegava e a busca do ORB falhava com MTErr).
- **Fato (12h39):** `0x101c` = **0014h** (bit 0010h = HdrErr ligado de novo); `0x10c4` = FA00h (padrão, sem MTErr); DR errors = 0.
- **Comparação (fato):** com o mesmo cabo novo, a IMDB do Rafael deu `0x101c` = 0004h (sem HdrErr) e o login chegou. A IMDB do Vagner dá 0014h (HdrErr) e o login não chega.
- **Dedução:** a IMDB do Vagner (ou a porta usada nela) recebe pacotes com cabeçalho corrompido. Os "DRFEND: IDLE" podem ser lixo caindo na fila de dados (não provado). A IMDB do Rafael é a melhor das duas para continuar; a falha restante nela (MTErr) aponta para a busca do ORB na memória do PC.
- **Fato (12h40):** `0x101c` = 0014h de novo (leitura enviada depois do pedido de trocar a porta; troca a confirmar).

### 8/dez 12h57 — Lado do Mac (iMac5,1, Mac OS X 10.6 build 10A432, FireWire nativo Lucent/Agere ID 5811, s400)
Log: `logs/mac/2026-12-08-1257-imac-10.6-firewire-ioreg.txt` (GUIDs omitidos). O relógio do Mac está 1 h adiantado (horário de verão antigo): 13:44 no Mac = 12:44 real.
- **Fato:** o Mac lê a Config ROM do scanner inteira (`IOFireWireDevice`, Vendor "Contex", Model 0x25, "hp 815mfp", s400), apesar do CRC EBE1.
- **Fato:** a pilha SBP-2 da Apple se liga ao scanner: `IOFireWireUnit` → `IOFireWireSBP2Target` → `IOFireWireSBP2LUN` (Management_Agent_Offset 16384 = 0x4000 → FFFF F001 0000; Unit_Characteristics 0x0A08 = timeout de 5 s, ORB de 32 bytes).
- **Fato:** `IOFireWireSerialBusProtocolTransport` (o driver que faz o login) está anexado, mas **`!registered, !matched`**: não terminou de iniciar. Não existe `IOSCSIPeripheralDeviceNub` do scanner (só o DVD interno).
- **Fato:** system.log 12:44 real: "ICANotifications framework timed out waiting for a FireWire device with GUID … to become ready!" (o Captura de Imagem esperou o scanner e desistiu).
- **Fato:** o kernel.log não tem nenhuma linha de erro do SBP-2 (a Apple não registra falha de login por padrão).
- **Fato:** em 4/dez e 7/dez outro aparelho Contex (outro GUID, prefixo 0008C3) teve exatamente o mesmo resultado (SBP2LUN sem disco/scanner + timeout do ICANotifications).
- **Dedução:** do lado do Mac, o login é tentado e não completa. Isso bate com o lado do scanner (MANAGEMENT_REQ → MAN TX ERROR, MTErr = o chip não conseguiu buscar o ORB de login na memória do Mac).
- **Fato (Rafael, 13h01):** os testes das 12h20–12h30 (MANAGEMENT_REQ → MAN TX ERROR, MTErr) foram no **mesmo iMac5,1, rodando Windows XP** (Boot Camp). Ou seja: o mesmo controlador FireWire Lucent/Agere, com outro sistema.

### 8/dez 13h06 — IMDB do Rafael + cabo novo, iMac em Mac OS X 10.6
- **Fato:** o macOS tentou o login sozinho, de cara: MANAGEMENT_REQ → read empty MRF → AGENT_WRITTEN → TX_ERROR → MAN TX ERROR, 3× seguidas. É a mesma sequência do Windows XP às 12h24.
- **Fato:** com a IMDB do Vagner, o mesmo macOS não produziu nada no console (pedido corrompido, HdrErr).
- **Dedução:** a falha não depende do sistema operacional (XP e 10.6 dão o mesmo resultado). O que é comum aos dois: o controlador FireWire do iMac (Lucent/Agere ID 5811), o cabo novo, a IMDB do Rafael e o firmware 1335 do scanner. Lembrete: outro Contex (outro GUID) parou no mesmo ponto neste iMac em 4 e 7/dez.

### 8/dez 13h07 — HdrErr de volta e exceção 13 com reinício sozinho
- **Fato:** com a IMDB do Rafael e o cabo novo, `0x101c` = **0016h**: HdrErr voltou (às 12h24, nas mesmas condições, deu 0004h). `0x10c0` = 0000h (o firmware não transmitiu).
- **Fato:** uma linha digitada saiu emendada ("inw reg 0x108cinw re 0x108c…") e foi recusada ("out of range!"). Logo em seguida: "pss FATAL_ERROR: WARMING_UP->NOT_READY", 2× "ERROR 15: PROCESSOR EXCEPTION 13, protection fault in process 56" (na 1ª, CS:EIP=0018:FFFFFFFF, ou seja, salto para endereço inválido), "dfi1 saving id", "REQUESTING DOWNLOAD (0)", desconexão dos barramentos e reinício. O boot seguinte foi normal (Executable 1335, chip 4h, 2 nós).
- **Dedução (não provada):** duas causas possíveis para a exceção: (a) estouro do buffer da linha de comando pela linha emendada; (b) corrupção de memória por outro motivo (FireWire em erro repetido, alimentação). O HdrErr intermitente com o cabo novo enfraquece a hipótese "só cabo".
- **Regra nova:** um comando por linha, colado (não digitado); se a linha sair errada, apagar e não emendar outra por cima.
- **Fato (13h09–13h18), depois do reinício automático:** `inw reg 0x10c4` e `inw reg 0x101c` respondem "Ha!" (comando não reconhecido). `show scsi status` responde, mas **duas vezes idêntico e truncado**: "0 quads i CRF" (falta o "n") e faltam as 10 linhas de contadores.
- **Dedução:** um corte idêntico duas vezes no mesmo ponto não é perda aleatória de caracteres na serial. Isso aponta para a memória do scanner (textos e tabela de comandos) corrompida desde a exceção 13, e o reinício automático não a recarregou. A confirmar com um boot a frio.
- **Fato (Rafael, 13h21):** depois da exceção 13, o scanner reiniciou e **ficou em modo boot** (painel "Contex Scanner Boot").
- **Explicação (fato, analysis/links/05 §1.5):** "REQUESTING DOWNLOAD" é a rotina de reboot no modo 3. Ela grava o pedido de download nos bits 2:0 do P2LTC (um registrador de rascunho do 386EX) e reseta só o núcleo da CPU pela porta 92h. Esses bits sobrevivem a esse reset; um RESET real (desligar da tomada) põe o P2LTC em FFh. **Dedução:** o bloco de boot leu o pedido e ficou em modo download; o "Ha!" e a saída truncada são do bloco de boot, não do firmware principal. Um boot a frio deve voltar ao normal. Nada indica gravação na flash.
- **Cuidado:** em modo boot, nenhum programa da Contex/HP deve ser aberto no iMac (o modo boot aceita gravação de firmware).

### 8/dez 13h21 — Boot a frio: saiu do modo boot, mas "IM board NOT present"
- **Fato:** o boot a frio rodou o firmware principal (Executable 1335, testes de hardware OK), ou seja, saiu do modo boot.
- **Fato:** **"IM board NOT present"** com a IMDB do Rafael instalada (às 13h07 ela foi detectada: chip 4h). Sem IMDB, o firmware tenta a interface SCSI: "ERROR 60-29/60-32: SCSI 0/1 reset error", "pss FATAL_ERROR", "ini system failed to initialize".
- **Fato:** nada foi gravado: Write counter da PMB = 1017 (igual a 7/dez 16h48 e 8/dez 12h32); "No of writes to Flash PMB" = 3143 (igual); última calibração 4/12-2017 (igual); boots 575 → 577 (o reinício da exceção + este).
- **Dedução (hipótese principal agora):** mau contato no encaixe da IMDB na placa principal. Explicaria juntos: a IMDB que some entre boots (7/dez e agora), o HdrErr que vai e volta com o cabo novo e, possivelmente, a exceção 13 (falha no barramento da CPU durante um acesso à IMDB). Ainda não provada.
- **Fato (13h26, boot 1 depois do reencaixe):** "IMDB board with IEEE1394 present". PMB igual (1017). Captura parcial.
- **Fato (13h30, costura):** Adjust OK (RGB). Câmera **A: 0 fios**; câmera **B: 1 fio** no pixel 1089, largura 3,05, pico 109 (o limiar impresso é 170). ERROR 32-144, "lStitchDiff > 500 (0 108850)", FATAL_ERROR ADJUSTING->NOT_READY, "No AMP RAM banks are valid for scanning!". Ao meio-dia as duas câmeras tinham dado 0 fios.
- **Fato (13h32, IMDB reencaixada, cabo ligado, ainda sem tentativa de login):** `0x101c` = **0416h** = Phypkt (0400h, pacote PHY recebido; normal em bus reset) + **HdrErr (0010h)** + CySec + Cyst. **Dedução:** o reencaixe fez a placa voltar a ser detectada, mas não acabou com os pacotes corrompidos. Próximo teste A–B–A: mesma leitura com a fonte ATX (que parte de primeira).

### 8/dez 19h45 — Resposta de Henrik Rasmussen (ex-Contex/Global Scanning, 35 anos de casa)
- **Dicas da rede de contatos dele (relato):** usar uma versão de Windows suportada, com o WIDEsystem instalado; alguns scanners antigos e certas versões do Windows precisavam de um arquivo **.ini**; SCSI e FireWire eram exigentes quanto à **marca e ao modelo da placa** e ao **cabo (no máximo 1,8 m)**; **PC e scanner devem estar na mesma fonte de energia, principalmente no mesmo terra**.
- **Dedução:** a dica do terra comum casa com o HdrErr intermitente. Teste para 9/dez: iMac e scanner na mesma tomada/régua; cabo FireWire ≤ 1,8 m.
- Rascunho de resposta criado no Gmail (não enviado), com o estado atual e duas perguntas: o nome do .ini e as placas FireWire recomendadas.

### 9/dez 10h15 — Fonte do Rafael com C40 corrigido (4,7 µF)
- **Fato (Rafael):** a fonte liga, mas **não ligou de primeira**.
- Pendente antes do próximo teste: trocar C44/C49/C51 por 1200 µF (valor de fábrica, visto na fonte do Vagner) e o C43 por 22 µF 50 V; medir/trocar o Ketuo junto ao dissipador; medir 5 V e 3,3 V.
- **Fato (10h17, fonte do Rafael recapada, IMDB do Rafael, iMac, 2 nós):** `0x101c` = **0416h**: o HdrErr continua com a fonte recapada (ainda com os 2200 µF HYNCDZ e o Ketuo não trocado). **Dedução:** o recap feito até agora não eliminou os pacotes corrompidos. Próximos testes: mesma tomada/régua para iMac e scanner (dica do Henrik), cabo ≤ 1,8 m, outro computador.

### 9/dez ~10h20 — MARCO: primeiro login SBP-2 aceito e comandos SCSI respondidos (iMac em **Windows XP** (Boot Camp), ambos na mesma régua)
Log: `logs/console/2026-12-09-1020-PRIMEIRO-LOGIN-SBP-OK-imac-xp.txt`
- **Fato:** depois de reconectar (bus resets, scanner como nó 1 de 2), o Mac OS 10.6 fez o login completo: MANAGEMENT_REQ → leitura do EUI-64 do host → **"pfi1 SBP LOGIN"** → resposta de login e status escritos na memória do iMac ("SBP status: NO ADDITIONAL INFO") → agente de comandos ativo.
- **Fato:** o iMac mandou comandos SCSI e o scanner respondeu: **TEST UNIT READY** (GOOD) e **INQUIRY** de 4 bytes (dados enviados, DTTEND, GOOD), várias vezes; depois **1Eh (PREVENT ALLOW MEDIUM REMOVAL)** → "ERROR 150: Invalid SCSI command (1Eh)", CHECK CONDITION; em seguida o iMac fez **SBP LOGOUT**.
- **Dedução:** o caminho FireWire funciona de ponta a ponta (login, ORB, dados, status). O logout depois do 1Eh é o comportamento esperado do macOS, que não tem driver de scanner e trata o aparelho como armazenamento genérico. Não é falha.
- **O que mudou desde a última falha (MTErr):** fonte recapada (C40 corrigido para 4,7 µF) e, pelo plano, iMac e scanner na mesma régua (dica de terra comum do Henrik). Falta confirmar qual das duas mudanças resolveu.
- `0x101c` lido logo antes da reconexão = 0416h (HdrErr ainda marcado); reler agora.
- **Próximo:** Windows XP no mesmo iMac, mesma régua, com o WIDEsystem → primeiro scan e **SCANdump (primeiro backup real, 2 cópias)** antes de qualquer outra coisa.
- **Correção (10h24):** o login foi no **Windows XP** do iMac, e o Gerenciador de Dispositivos **continua mostrando o Código 10**.
- **Dedução, nova fronteira:** a falha deixou de ser no transporte (o login, os ORBs, os dados e o status funcionam) e passou para a pilha de drivers do Windows. A sequência TEST UNIT READY → INQUIRY (4 bytes) → 1Eh PREVENT ALLOW MEDIUM REMOVAL rejeitado (sense 05/20/00, comando inválido) → LOGOUT bate com um driver que tenta iniciar o aparelho, recebe CHECK CONDITION e desiste, e o Windows marca o Código 10. Falta saber **qual driver** está ligado ao aparelho (o da Contex/WIDEsystem ou um genérico) e se o .ini citado pelo Henrik é o que falta.
- Próximo: PC original HP (Windows 2000 + WIDEsystem) na mesma régua; no XP, anotar Propriedades → Driver (provedor, arquivos) e Detalhes → IDs de hardware.
- **Fato (10h26, XP do iMac):** o driver ligado ao scanner é da **Contex**, data **1/2/2013**, versão **4.4.4.49877**. Então não é um driver genérico do Windows: o Código 10 vem com o driver da Contex. A comparar com a versão do driver no PC original (Windows 2000).

### 9/dez 10:32 — Login SBP-2 no boot do iMac, ANTES do Windows carregar

- **Fato:** reiniciando o iMac (destino XP), o scanner registrou LOGIN → TEST UNIT READY → INQUIRY (4 bytes) ×3 → 1Eh (ERROR 150, sense 05/20/00) → LOGOUT, antes do Windows abrir. Log: `logs/console/2026-12-09-1032-login-sbp-firmware-imac-antes-do-windows.txt`.
- **Fato:** a sequência de comandos é idêntica à do log das 10:20 ("primeiro login"). EUI64 do iniciador no log: 8000000180000001h.
- **Dedução:** quem fez o login foi o firmware EFI do Mac, que varre o FireWire procurando disco de boot; o scanner não é disco, então ele faz logout. O log das 10:20 provavelmente também foi o firmware, não o driver do XP.
- **Consequência:** o lado FireWire do scanner (PHY, link, SBP-2, SCSI) responde corretamente a um iniciador. O Código 10 continua sendo do lado Windows/driver. Ainda não há prova de que o driver do XP chegou a fazer login.

### 9/dez 11:12 — PC original (Windows 2000): nenhuma tentativa de login

- **Fato (relato do Rafael):** com o PC original da HP, o scanner não registra nenhum SBP LOGIN no console.
- **Pendente:** saber se aparecem bus reset e ReadRequest (leitura da config ROM) nesse PC.
- **Fato (console, 11:12):** 15 bus resets seguidos, quase todos com 2 nós (um com 1 nó); o node ID do scanner alterna entre 0h e 1h. **Nenhum ReadRequest**: o PC não lê a config ROM do scanner. No iMac, um ReadRequest aparecia logo depois do bus reset.
- **Dedução:** o PC não chega à etapa de identificar o scanner, porque as leituras não chegam ou chegam corrompidas. Os resets repetidos indicam um link instável ou um host que fica tentando de novo. Próximo passo: ler 0x101c (o bit HdrErr 0010h indica pacotes corrompidos) e confirmar que o PC está na mesma régua.
- **Fato (11:18):** com o PC W2000, após religar o scanner, 0x101c = 0416h. É o mesmo valor visto com o iMac, onde as leituras e o login funcionaram.
- **Dedução:** o HdrErr nesse registrador não separa o PC do iMac; pode ser um bit que fica preso desde o boot. A diferença tende a estar no PC (controladora 1394 ou a pilha do Windows 2000).
- **Fato (11:20):** desativar e reativar a controladora 1394 no Windows 2000 não mudou nada: continuam só os bus resets, sem ReadRequest.

### 14/dez/2026 — Bancada: picos das saídas da PPQ, ajuste do SVR1 e isolamento de trilhos
Instrumento: FNIRSI DSO152, X1, DC, trigger Single na borda de subida, 10–20 ms/div. Relatos do Rafael por voz.

**Picos na partida, fonte SEM carga** (MEDIDO): 3,3 V → Vmax 3,84 V; 5 V → Vmax 5,91 V (média 5,35 V, Vpp 0,76 V); 12 V → Vmax 13,27 V; 24 V → Vmax 23,45 V.

**Com o scanner como carga** (MEDIDO): 24 V → Vmax 20,4 V; 12 V → Vmax 13,0 V; 5 V → Vmax 5,81 V numa partida que falhou; 3,3 V → Vmax 3,44 V.

**Ajuste do SVR1** (FATO): com o scanner ligado, a média do 5 V estava em 5,48 V. O SVR1 foi baixado até **5,22 V** de média, como na fonte do Vagner. Depois disso: pico de 5,27 V, ripple de 90 mVpp e uma componente de ~123 kHz. Resultado: **todas as partidas continuaram falhando**. DEDUÇÃO: a proteção de sobretensão do 5 V não explica a falha.

**24 V** (MEDIDO): com o scanner funcionando, o pino do 24 V da PPQ ficou em **17,7 V** parado (Vpp 0,04 V). Ligando o 24 V por um conversor de 12→24 V a 24,5 V, a partida **continuou falhando**. O Rafael considera que o 24 V não tem defeito; o valor fica registrado como medido.

**Isolamento de trilhos** (RELATO):
- 3,3 V e 5 V pela ATX, o resto pela PPQ: não ligou (nem com o reencaixe; a montagem do teste ficou incerta).
- Liga e desliga, do lado da fonte, só do 12 V, só do 24 V, do 5 V e de cada um dos três pinos de 3,3 V do CN3, um por vez: nenhum fez o scanner partir.
- **Reencaixar o Molex J18 na placa principal**: ligou depois de três tentativas.

**J18 (lado da placa principal)** (RELATO): 2 fios cinzas = 5 V, 2 marrons = 3,3 V, 3 azuis = GND, 1 vermelho = 12 V. **Não tem 24 V no J18.** Pinos sem escurecimento nem oxidação visível.

**DEDUÇÃO:** os níveis de tensão não explicam a falha. O que faz o scanner ligar é mexer no J18 do lado da placa, e não nos conectores da fonte. Ficam dois suspeitos: o contato ou a solda do J18 na placa principal, e o reset da placa principal ao ligar.
**Próximos passos:** olhar as soldas do J18 por baixo da placa principal; medir o 5 V e o 3,3 V direto nos pinos do J18, do lado da placa, numa partida que falha e depois numa que funciona, e comparar.

### 14/dez/2026, 12h — Fontes misturadas (ATX + PPQ), na mesma régua, terras unidos
(RELATO do Rafael, por voz)
- 12 V pela ATX e o resto pela PPQ: **não ligou** de primeira.
- 5 V pela ATX e o resto pela PPQ: **não ligou**; foram precisos 4 reencaixes do J18.
- **3,3 V pela ATX** (a ATX deu **3,60 V**) e o resto pela PPQ: **ligou sozinho, sem mexer no conector, só que demorando mais.** Repetido pela régua: "demora mais, mas liga".
- A ATX sozinha, alimentando tudo: liga.
- Desligar o cabo da placa da lâmpada e do motor não mudou nada.

**DEDUÇÃO:** o trilho que faz diferença é o **3,3 V**. Com o 3,3 V da PPQ a placa não sai do reset; com o 3,3 V da ATX, um pouco mais alto, ela sai. Isso combina com o relato de 2024 do próprio aparelho no Copytechnet (3,3 V em 2,9 V) e com a hipótese de um supervisor de reset da placa sensível ao nível ou à subida do 3,3 V.

**Próximo teste (barato e reversível):**
1. Com tudo pela PPQ, medir o 3,3 V **parado (AUTO)** nos fios **marrons do J18, do lado da placa**, numa partida que falha.
2. Se estiver abaixo de ~3,3 V, marcar a posição do **SVR2** e subir um pouco até ~3,35–3,40 V no J18 (faixa do datasheet: 3,14–3,63 V; a OVP pode disparar a partir de 3,6 V, então não passar de ~3,45 V).
3. Fazer 10 partidas.

**Peças do 3,3 V da PPQ, se ele não segurar a tensão** (base: `research/psu/14`): reator do mag-amp (o toroide de núcleo verde), retificador do 3,3 V (um dos SBL3040PT), indutor e capacitores de saída do 3,3 V, Q4 (2SA1020, já trocado), D21, D22, R76, R77, R78, R85, SVR2 (cursor sujo) e a referência (TL431 ou metade do LM358).

### 14/dez/2026, 12h30 — Leitura do manual Contex contra os resultados do dia
- **FATO (manual Contex §3.7.1 e §3.9.1, compilado em `research/fonte-2026-12-08/10`):** na placa principal, a alça "+3" deve ter 3,20–3,40 V, a "+5" 4,90–5,20 V e a "5V_CAM" 5,10–5,30 V. Na IMDB, o +3,3V_A1 deve ter 3,20–3,40 V; o 3,3 V chega à IMDB direto da fonte, pelo J2.
- **FATO (registro, 4/dez):** com a PPQ, numa partida boa, a placa tinha +3 = 3,23 V. Com a **ATX**, a placa tinha +3 = **3,16 V**, abaixo do manual, e **mesmo assim partiu de primeira**.
- **DEDUÇÃO:** o nível do 3,3 V sozinho não explica a falha (a ATX parte com 3,3 V mais baixo). O que muda quando o 3,3 V vem da ATX é **o momento em que ele sobe** em relação ao 5 V. Na PPQ, o 3,3 V sai de um mag-amp que tira energia do enrolamento do 5 V, e por isso tende a subir **depois** do 5 V. No reencaixe do J18 com a fonte já estável, os trilhos chegam juntos. Na ATX, o 3,3 V acompanha o 5 V. **Hipótese principal: atraso do 3,3 V em relação ao 5 V na partida (sequência), e não o nível.**
- **Teste com o DSO152 de um canal** (o osciloscópio é a bateria, isolado): **USB desconectado**, ponta no 5 V e **garra no 3,3 V** (fios cinza e marrom do J18), DC, 1 V/div, 10 ms/div, Single, subida, cerca de 1 V. A tela mostra 5 V − 3,3 V. Em regime, cerca de 1,9 V. Se o 3,3 V atrasa, aparece um pico até ~5 V antes de cair para 1,9 V; a largura desse pico é o atraso. Repetir com o 3,3 V vindo da ATX e comparar. **Nunca fazer com o DSO152 ligado ao USB:** a garra passa a ser terra e dá curto no 3,3 V.

### 14/dez/2026, 12h25 — CONFIRMADO: com o 3,3 V da ATX e o resto da PPQ, o scanner liga de primeira
- **RELATO:** com as duas fontes na mesma régua (3,3 V pela ATX; 5 V, 12 V e 24 V pela PPQ), o scanner **ligou de primeira**, desligando e religando pela régua. O 3,3 V da ATX no J18 tinha média de 3,40 V, de 3,35 a 3,50 V, com 0,20 Vpp de ripple.
- **RELATO:** só com o 3,3 V (a ATX ligada e a PPQ desligada), a lógica do scanner acendeu e o painel piscou a folha verde 1× e a pessoa vermelha 1×.
- **Conclusão (forte):** o defeito de partida está no **trilho de 3,3 V da PPQ** (o mag-amp e o controle dele), ou na forma como ele sobe em relação ao 5 V.

**Roteiro de diagnóstico do 3,3 V da PPQ (tudo pela PPQ, scanner como carga)**
1. **Multímetro no J18 (fios marrons), com o scanner no estado de falha:** 3,3 V parado. Se estiver **baixo** (abaixo de ~3,2 V), a fonte não sustenta a carga do 3,3 V (reset de mais, falta de folga, retificador ou reator). Se estiver **normal**, o problema é o tempo de subida (sequência).
2. **Osciloscópio na subida do 3,3 V** (CN3 ou J18), Single e 10 ms/div: procurar degrau, patamar ou subida lenta. Depois, o teste diferencial 5 V − 3,3 V (USB desconectado).
3. **Desligado, fora do circuito:** R76, R77, R78 e R85; D21 e D22; SVR2 (as duas pontas e o cursor); o retificador do 3,3 V (um dos SBL3040PT) em teste de diodo; o reator do mag-amp (toroide de núcleo verde) sem continuidade com o resto; os eletrolíticos de saída do 3,3 V (ESR).

### 14/dez/2026, 13h — XP no iMac (mesma régua): driver e IDs
- **RELATO:** com o cabo FireWire ligado depois do XP carregar, o Windows achou um hardware novo, "Contex HP 815MFP IEEE 1394 SBP2 Device". Nos dispositivos de imagem não havia driver da Contex, então foi instalado o **WIDEsystem 3.6.3**, que já estava no PC. Depois de reiniciar, o Windows achou "HP MFP 1394" e instalou o driver. Resultado: **Código 10**. O driver mostrado é o scsiscan.sys.
- **RELATO:** no console, depois que o Windows carregou, apareceram **só bus resets**, sem leitura nem login, mesmo tirando e pondo o cabo de novo.
- **RELATO (Detalhes do dispositivo):** Device Instance ID `SBP2\CONTEX_HP815MFP...&LUN0\0008C3...` (o restante, que é o GUID, foi omitido aqui pela regra). Os IDs de hardware incluem `SBP2\CONTEX_HP815MFP...` e `GenScanner`.
- **DEDUÇÃO:** o ID real começa com `SBP2\CONTEX_HP815MFP`, e não bate com nenhuma das duas entradas conhecidas do ctxwia.inf (`SBP2\HP______&SCANNER...` ou `SBP2\CONTEX__&SCANNER_00...`). O Windows caiu no genérico (`GenScanner` → scsiscan.sys). Isso pode explicar o Código 10. Próximo passo: ler a lista completa de IDs de hardware (com o `CMDSETID`) e procurar nos .inf da 3.6.3, da 3.9.1 e do recovery a linha que casa com `CONTEX_HP815MFP`.

### 14/dez/2026, 16h50 — Menu oculto de testes e "who are you" (fotos IMG_6211/6212)
- **FATO (console):** teste 29 → "FPGA CB registers... CBs found: AB OK"; "AMP-RAM test not complete for this scanner"; "LINE RAM... No support". Testes 01, 02, 03 e 06 → "SU register N... OK". Testes 04 e 05 (motor) → "not supported".
- **FATO:** logo depois do teste 06: **ERROR 15: PROCESSOR EXCEPTION 13, protection fault in process 12** (CS:EIP 0018:0042AA1C), "dfi1 saving id: Contex hp 815mfp", **REQUESTING DOWNLOAD (0)**, "pss FATAL_ERROR: NOT_READY->NOT_READY". É a mesma exceção 13 de 8/dez, e o scanner entrou em modo de download (boot). Saída já conhecida: **desligar de verdade**, esperar ~10 s e ligar com o painel conectado. Não mandar firmware.
- **FATO ("who are you"):** "Generic scanner support OFF (**Vendor select Primary**)"; "Contex hp 815mfp (Generic name hp 815mfp) (LFS - CBIA) (USB id 37)"; "LFS, generation 6, SUCF00-1Bh"; Firmware 0077 (Jan 01 1999), Boot code 0041 (Sep 20 2002), **Executable 1335** (Nov 05 2007), FPGA code 0021 (Aug 29 2005). A lista do `hello` inclui os comandos **`vendor`**, `cam reset`, `set err`, `powerdown`, `selftest`, `lifetest`, `marvin`, entre outros.
- **DEDUÇÃO (pista para o Código 10):** o Windows recebe o ID `SBP2\CONTEX_HP815MFP...`, e os INF conhecidos esperam `SBP2\HP______&SCANNER...` ou `SBP2\CONTEX__&SCANNER_00...`. O firmware tem o ajuste "Vendor select" (Primary/Secondary) e "Generic scanner support" (OFF), que devem mudar o nome que o scanner informa ao PC. **Não rodar `vendor`**: o tratador não está no 6G_1094 que temos (que é o build 1094; o aparelho roda o 1335), então não dá para conferir se ele grava a SafeRam. Antes, perguntar ao Henrik ou à Contex o que "Vendor select Secondary" e "Generic scanner support ON" fazem, e qual ID cada um gera.
- **Lembrete:** já está documentado (`research/firewire-2026-12-08/03`) que o CRC da Config ROM do scanner está errado (EBE1, deveria ser 848B).
- **14/dez, 17h — Revisão (DEDUÇÃO corrigida):** com o WIDEsystem 3.6.3, o Windows **casou** o ID e instalou o driver "HP MFP 1394", e mesmo assim deu Código 10. Então o ID `CONTEX_HP815MFP` não é o que impede o driver de carregar, e o "Vendor select" fica como pista fraca. A hipótese que combina com o que vimos hoje (nenhum login depois que o Windows carregou; o firmware EFI do iMac fez login normalmente) continua sendo a **F4 (CRC da Config ROM errado: EBE1 em vez de 848B)**: o Windows marca a ROM como inválida e o sbp2port falha sem mandar login.
- **Firmware:** não há documentação pública do comando `vendor`, e ele não existe no 6G_1094. O único pacote de firmware que temos (6G_1094, de 2005) é **mais antigo** que o instalado (Executable 1335, de 2007) e monta a Config ROM com a mesma rotina, portanto com o mesmo CRC errado. **Gravar o 1094 seria rebaixar a versão sem corrigir o CRC e com risco de inutilizar o scanner. Não gravar.**
- **14/dez, 17h — `hello` no 1335** (log em logs/console/2026-12-14-1700-hello-exec1335.txt). FATO: lista idêntica à tabela do 6G_1094 até `stop limit`; só `freq limit` e `vendor` são novos. Todos os outros já estão classificados em analysis/pt-BR-raw/console.md e na lista branca tools/console/comandos_seguros.txt. `vendor` e `freq limit` seguem sem tratador lido: não rodar.
- **14/dez, 17h05 — Sessão de comandos + cold boot** (log: logs/console/2026-12-14-1705-comandos-e-cold-boot.txt; serial e GUID ocultos).
  - FATO: `show scsi ids` → CHIP 0 e 1 ID 2. `show errors` → só 32-144. `show status` → NOT_READY, Stitch errors 01h, "Profiles not valid". `show stacks` normal.
  - FATO: `set scsi id` e `reconnect` foram digitados com erro e o scanner respondeu "Ha!" (não reconhecido). **Nada foi gravado por eles.**
  - FATO — **MUDANÇA GRAVADA NA FLASH:** `set autoload timeout` sem número gravou **0 ms**. Antes era 1000 ms em todos os logs anteriores. Write counter do PMB passou de 1017 para 1018. Efeito provável: o papel é puxado sem a espera de 1 s ao ser inserido. Não afeta FireWire nem fonte. Para voltar: `set autoload timeout 1000` (sintaxe `<ms>`, research/j12-console/02), quando o usuário decidir.
  - FATO: `abs pos` e `fr test` rodaram (motor) → "dist= 0" e erro 50-122 "position unknown", porque o scanner está NOT_READY.
  - FATO: `cold boot` reiniciou normalmente. Config ROM idêntica (bus-info CRC continua errado). Contadores SafeRam: 2513 scans, 590 boots, 207149 erros, última calibração 4/12/2017.
- **14/dez, 17h13 — Comandos `show` após o cold boot** (log: logs/console/2026-12-14-1713-comandos-show.txt).
  - FATO: `show scsi status` → 2 nós no barramento, **nenhum login** (Login EUI64 FFFF…), **todos os contadores de erro em 0**. Idêntico aos logs de 8 e 9/dez. O FireWire do scanner está ativo; o cold boot não o desligou.
  - DEDUÇÃO: zero erros e zero tentativas significam que o PC nem chegou a mandar comandos ao scanner. Combina com o Windows rejeitar a identificação (F4) antes de tentar o login.
  - FATO: câmeras sem calibração (`show gm` e `show lpdisp` tudo 0; stitchwires nos valores de fábrica 1250/9600; "Readjust UNKNOWN"). `show adjust` mostra "Suspend adjust flags: ERROR" depois da falha do 32-144. `show lostpixels` exige trace mml 1 (não alterado).
- **14/dez, ~17h25 — Autoload timeout restaurado.** O usuário digitou `set autoload timeout 1000`; o scanner respondeu ok (relato por voz, sem log colado). PENDENTE: no próximo boot, conferir que o PMB mostra "Autoload timeout [msec]: 1000". O Write counter deve passar de 1018 para 1019.
- **14/dez, ~19h — Fonte:** os 2 SBL3040PT foram trocados por MBR3045PT. Sem mudança na falha de partida (relato).
- **14/dez, 23h05 — RELATO:** o usuário já rodou o "Rescue Disk" (o do manual de serviço para "No scanner found") em algum momento antes. Resultado e data não registrados; não repetir. Pendente: anotar quando foi e o que aconteceu.
- **14/dez, 23h06 — RELATO:** o cabo FireWire também já foi trocado. Com o Rescue Disk, a troca de cabo e a IMDB do Vagner, a sequência do manual de serviço para "No scanner found" está esgotada.
- **15/dez, 08h20 — Análise do WIDEsystem 3.9.1 (arquivo do Kiran, só leitura):** os dois INF (XP e 2000) têm a entrada exata `SBP2\Contex__&HP_815MFP_______&CmdSetId104d8` ("hp 815 mfp (1394)"). **Corrige a DEDUÇÃO da linha ~445** (o ID casa sim com uma entrada). No INF do XP essa entrada usa `STI.SBP2Section` do sti.inf do Windows (a existência dessa seção no XP SP3 está NÃO VERIFICADA); a genérica "Hp Scanner (1394)" usa `STI.SCSISection`. Detalhes e testes: research/firewire-2026-12-08/11-widesystem-391-analise.md.
- **15/dez, 08h23 — RELATO:** o cabo FireWire em uso tem **1,5 m e é novo** (atende à dica ≤ 1,8 m do Henrik).
- **15/dez — Plano: reforçar todo o terra do scanner** (já feito antes: IMDB parafusada e aterrada em 7/dez; PC e scanner na mesma régua em 14/dez). Roteiro em docs/pt-BR/terra-reforco-plano.md.
- **15/dez — Engenharia reversa estática dos drivers 3.9.1:** no FireWire o driver de kernel é todo da Microsoft. A DLL Contex só usa os IOCTLs públicos do scsiscan; o INF tem IDs de "SCANNER_BOOT"; no x64 o 815mfp pode usar "HP Scanner (1394)" ou "Chroma Tx 40". Detalhes em research/firewire-2026-12-08/12-engenharia-reversa-drivers.md.
- **15/dez — Imagens de fábrica analisadas (HP 24.1 XPe e HP80 Win2000 do 815mfp):** nas duas, o scanner FireWire usa ctxhp.inf → Ctx.SBP2 (STI, CtxScsi.dll) com **scsiscan.sys 5.00.2195.x (Windows 2000)**; na XPe a HP trocou o scsiscan do XP por esse. No nosso XP está o ctxwia.inf 4.4.4 (WIA) com o scsiscan do XP. Teste proposto em research/firewire-2026-12-08/13-… (não feito).
- **15/dez — Preparados (não executados):** kit de fábrica para o XP (ctxhp.inf + CtxScsi.dll 56424 + scsiscan.sys 2195.1) no Mac mini, e roteiro do recovery do PC de painel com os HP80 (Ghost; contém 6G_1335.fir e 6G_0621.fir — não gravar firmware). Roteiro em docs/pt-BR/roteiro-kit-fabrica-xp-e-recovery-painel.md.
- **15/dez 10h11 — Escolhido o caminho C** (kit de fábrica no XP do iMac). Scripts de apoio (backup, cópia, desfazer) em tools/xp-kit-fabrica/ e no kit do Mac mini (os arquivos da HP/Contex não vão para o git).
- **15/dez 12h09 — Teste C (kit de fábrica no XP), resultado:** driver ctxhp.inf ("hp 815 mfp (1394)", Contex 2/1/2001 1.0.0.1) instalado, mas **continua com triângulo amarelo**; o scsiscan.sys continua 5.1.2600.5512 (a troca não ficou). Evento sbp2port ID 4: ErrorCode C0040004, UniqueErrorValue **0x438**, FinalStatus C0000185. Engenharia reversa do sbp2port 5512: 0x438 = falha do START do LUN; C0000185 só nasce quando o INQUIRY interno pós-login não tem resposta → a escrita de login do Windows não chega ao scanner. O scsiscan não influi. Detalhes: research/firewire-2026-12-08/15-sbp2port-0x438.md.
- **15/dez 12h19 — SidSpeed = 0 (S100) na controladora Agere FW323 do iMac (Enum\PCI\VEN_11C1&DEV_5811...\Device Parameters):** RELATO "Continua" — Código 10 / triângulo amarelo continua. (A confirmar: se o evento sbp2port 0x438 se repetiu e se o console mostrou login.) Velocidade fica menos provável como causa.
- **15/dez 12h24 — Console (`show scsi status`) depois do teste SidSpeed=0:** "1394 unit 1 (IDLE,IDLE)", "Bus ID 3FFh, node ID 0h of 2 nodes, EUI64: [REDACTED]", **"Login node ID: 3Fh, EUI64: FFFFFFFFFFFFFFFFh"** (nenhum login), 0 quads in CRF, 0 erros DT/DR/AT/MT/CT1/CT2, scanner não reservado, psp idle. Confirma: com S100 a escrita de login do Windows também não chega ao scanner; nenhum erro de recepção no chip.
- **15/dez 12h25 — Correção:** o ioreg do Mac OS X já foi feito em 8/dez 12h57 (log logs/mac/2026-12-08-1257-...) e o macOS já tentou login sozinho em 8/dez 13h06 (MANAGEMENT_REQ → AGENT_WRITTEN → MAN TX ERROR, MTErr). Não repetir. Próximo pedido ao Rafael: leituras só-leitura do chip (0x101c, 0x1018, 0x1064, 0x10c4, 0x10c0, 0x108c, 0x1074) logo depois de o Windows tentar o login, para ver se hoje o pacote chega em outro endereço (ARFRxd) ou corrompido (HdrErr).
- **15/dez 12h26 — Leituras do chip após o XP tentar o login (driver ctxhp, SidSpeed=0):** `0x101c` = **0006h** (sem HdrErr), `0x1064` = **1000h** (ARF vazia: nenhum pedido comum chegou), `0x10c4` = **FA00h** (sem MTErr), `0x10c0` = 0000h, `0x1074` = 1000h (MRF vazia); `show scsi status`: login 3Fh, 0 quads, 0 erros. Leituras erradas por digitação: `in reg 0x1018` (8 bits) = 00h e `inw reg 0x108` (porta fora do chip) = 5000h — refazer `inw reg 0x1018` e `inw reg 0x108c`. Scanner estava em NOT_READY (ERROR 32-144 stitching, halt adjust on).
- **Dedução:** nenhum pacote do Windows chegou ao chip — nem no agente de login, nem em outro endereço (ARF vazia), nem corrompido (sem HdrErr). Junto com a engenharia reversa (o sbp2port trata o login como "pendente/ok" e falha no INQUIRY), a escrita de login do XP **não está saindo para o cabo** ou vai para outro nó. Diferente de 8/dez 12h24, quando uma escrita de login chegou (AGENT_WRITTEN). Falta confirmar no Visualizador de eventos que houve um evento sbp2port novo nesta tentativa.
- **15/dez 12h34 — Boot com "IM board NOT present"** (log: logs/console/2026-12-15-1234-boot-IM-board-NOT-present.txt). Executable 1335, Hardware SUCF00, write counter **1019**, Autoload timeout **1000** (as duas verificações pendentes conferem). A IMDB (placa FireWire) **não foi detectada** neste boot; seguem ERROR 60-29 / 60-32 (SCSI 0/1 reset error) e "ini system failed to initialize". Nos boots anteriores de hoje ela aparecia ("1394 unit 1", 2 nós). [dedução] Detecção intermitente da IMDB (conector, encaixe, alimentação ou mexida durante o reforço do terra). Já aconteceu em 7/dez com a IMDB do Vagner (resolvido reencaixando). Próximo: desligar, descarregar C5, reencaixar a IMDB e conferir no boot "IMDB board with IEEE1394 present".
- **15/dez 12h34 — Leituras depois desse boot:** `0x1014` = 0000h, `0x1018` = 0000h, `0x108c` = 0000h (esperado C500h / ≠0 / 9008h). Chip FireWire não inicializado — coerente com "IM board NOT present". As leituras de 12h26 (0006h, 1000h, FA00h) eram de antes do reinício, com a IMDB presente.
- **15/dez 12h38 — IMDB de volta e chip aberto:** `0x1014` = **C500h** ×3 (Bsy0 desligado, transmissor/receptor ligados), `0x108c` = **9008h** (agente de login válido e livre), `0x1018` = 4400h (só bits de ciclo; sem ARFRxd, sem AgntWr). Hipótese "chip respondendo ocupado" **descartada**. Algumas linhas saíram emendadas ("out of range!"); em 8/dez uma linha emendada precedeu a exceção 13 — copiar e colar uma linha por vez.
- **Dedução consolidada:** o scanner está pronto para receber o login e nada chega dele quando o XP tenta (nem no agente, nem em outro endereço, nem corrompido). Em 9/dez o Windows 2000 do PC de painel também não mandou nada. macOS (8/dez) e o firmware EFI (9/dez) mandaram. → O bloqueio é na pilha 1394 do Windows (1394bus/sbp2port) antes de pôr a escrita no cabo. Próximo: engenharia reversa do caminho da escrita de login no sbp2port/1394bus (endereço, geração, nó de destino).
- **15/dez 12h50 — Pendrive Linux para o iMac preparado:** carregador GRUB EFI de 32 bits (oficial Ubuntu) com menu embutido para o Debian live 13.8 standard (ISO baixando no Mac mini), opções com `modprobe.blacklist=firewire_sbp2 firewire_ohci.debug=3`; extras: linux-firewire-utils, lsscsi, sbp2_login_manual.py. Passo a passo em tools/pendrive-linux-imac/LEIA-ME.txt.
- **15/dez 13h17 — Login SBP-2 do firmware EFI do iMac (tela do Option, antes do Debian)** (log: logs/console/2026-12-15-1317-login-efi-imac-menu-option.txt): MANAGEMENT_REQ → AGENT_WRITTEN → GET_EUI64 → **SBP LOGIN** (iniciador EUI64 8000000180000001h, o mesmo de 9/dez) → status "NO ADDITIONAL INFO" → laço TEST UNIT READY ("mrs forced GOOD") / INQUIRY 4 bytes (GOOD). Depois de um bus reset (scanner vira nó 0, iMac FFC1h) o login se repete e funciona. **Fato:** hoje, com a IMDB reencaixada, o caminho FireWire do scanner funciona com o mesmo iMac e cabo; o XP do mesmo iMac não manda nada. Reforça: o bloqueio é na pilha 1394 do Windows.
- **15/dez 13h18 — Pendrive, 1ª tentativa:** menu do GRUB apareceu; opção 2 (nomodeset) → tela preta com cursor "_" (o kernel não recebeu framebuffer do EFI de 32 bits). Carregador refeito com `gfxpayload=keep` + gfxterm/UGA (md5 db0990eb44104bae2007349cdae8ead8).
