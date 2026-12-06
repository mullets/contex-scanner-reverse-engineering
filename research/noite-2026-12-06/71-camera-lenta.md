# 71 — Câmera lenta do celular na partida (phone-slowmo)

## Resumo

- Custa zero e vale fazer, mas **não resolve o defeito sozinha**. O que decide a partida (rampa da fonte e RESET) acontece em milissegundos ou menos, e o painel só acende **tarde**.
- O ganho real é um **registro padronizado** de cada tentativa: vídeo normal a 60 qps com som, do encaixe do J18 até 30 s depois. Use a câmera lenta (240 qps) só nos primeiros segundos e numa tomada em macro do próprio J18.
- O firmware tem padrões de LED bem definidos (boot, CRC ruim, autoteste, erro por placa). Pelo vídeo dá para separar "CPU morta" de "CPU viva mas parada", e isso ajuda a escolher o próximo teste.
- Também vale gravar a SUC aberta (LEDs D3-D5), mas o significado deles é desconhecido. Só serve para comparar a partida boa com a ruim.

## Achados

### FATO

| # | Achado | Fonte |
|---|---|---|
| F1 | O firmware tem uma tabela de piscadas por classe de erro. Boot = os três LEDs piscam juntos, 500 ms aceso e 500 ms apagado. CRC ruim no boot = os três a 100 ms. Autoteste = 100 ms. Erro de câmera A–F = Diagnostic aceso e Wait 1x–6x. Erro na SUC = Diagnostic aceso e Ready 1x; CB = 2x; chave de ID = 3x; IM = 4x; smart card = 5x. Erro geral = Diagnostic a 500 ms. Desligamento ACS = lampejo de 100 ms a cada 2 s. Cada pulso dura 250 ms, num ciclo de uns 3,5 s. | `/home/claude/repo/analysis/links/02-fpga-registers-peripherals.md` §3.3 |
| F2 | O painel tem 6 saídas: Wait, Diagnostic, Ready verde, Ready vermelho, Power verde e Power vermelho. "Amarelo" = verde + vermelho acesos juntos. Os bits do Power são forçados por cima de qualquer padrão de erro. | idem, §3.1–3.3 |
| F3 | O painel é acionado tarde. Painel apagado sozinho não diz nada. Os três LEDs piscando = Boot Mode (o bloco de boot está vivo). | `/home/claude/repo/analysis/links/05-boot-flash-reset-serial.md`, passo 12 |
| F4 | Sequência normal de partida no manual: confere a chave de ID e o smart card; faz o autoteste das placas (todos os LEDs acesos); posiciona o papel; aquece cerca de 3 min. Durante o boot e o autoteste: Power amarelo, Diagnostic vermelho, Wait amarelo, Ready amarelo. | Relatório 13 (FSG 7.1–7.2, ManualsLib p. 150–151) |
| F5 | LED Power vermelho = desligado por software ou em baixo consumo. É o teste T0 do relatório 24. | Relatórios 20 e 24 |
| F6 | Os três LEDs da SUC (D3-D5) servem só para depuração, segundo a Contex. Que sinais os acionam: NÃO VERIFICADO. | FSG 3.7.7; `02-fpga-registers-peripherals.md` §2.9 |
| F7 | O iPhone grava câmera lenta em 1080p a 240 qps na câmera traseira. Nos aparelhos Android, a taxa varia de modelo para modelo (NÃO VERIFICADO para o aparelho da CAMP). | [Apple, ajustes de vídeo](https://support.apple.com/pt-br/guide/iphone/iphc1827d32f/ios) |

### DEDUÇÃO

1. **Resolução no tempo.** 30 qps = 33 ms por quadro; 60 qps = 17 ms; 240 qps ≈ 4 ms. O padrão mais rápido do firmware é de 100 ms (F1). Então **60 qps já basta para ler os padrões**. A câmera lenta não traz nada a mais para os LEDs do painel.
2. **O que a câmera lenta não pega.** RESET e rampa da fonte duram de microssegundos a centenas de ms, e não acendem nenhum LED. Para isso, só o osciloscópio (relatório 20).
3. **Onde a câmera lenta ajuda:**
   - (a) **Faísca ou mau contato no J18.** Filmar o conector em macro e câmera lenta ao encaixar. Um arco, um encaixe torto ou um pino que entra depois dos outros aparecem. Isso conversa com a hipótese de sequência dos trilhos (relatório 24).
   - (b) **Lampejo curto na falha.** Se na partida ruim algum LED da SUC ou do painel piscar por menos de 50 ms e apagar, a CPU chegou a rodar e caiu. Isso aponta para reset repetido ou queda de trilho, não para "nunca partiu". A 30 qps um lampejo desses some.
   - (c) **Tempo entre o encaixe e o primeiro sinal** (ventilador, LED, estalo), com precisão de uns 4 ms. É útil para comparar a PPQ com a ATX.
4. **Leitura do vídeo, partida boa contra partida ruim:**

| O que se vê na falha | Quer dizer (DEDUÇÃO) | Próximo passo |
|---|---|---|
| Tudo apagado, nem lampejo, ventilador parado | Sem energia útil ou fonte em proteção | Medir a fonte (relatórios 07, 24) |
| Tudo apagado, ventilador gira | Fonte entrega algo; a CPU não chega ao painel | Osciloscópio no RESET, +5 e +3 (relatório 20). Console (relatório 19) |
| Lampejo curto nos LEDs da SUC e depois nada | A CPU partiu e caiu | Reset repetido ou afundamento do trilho; T8 do relatório 24 |
| Power vermelho | A CPU está viva e em standby | T0 do relatório 24: apertar a tecla Power |
| Os três piscando a 500 ms | Boot Mode (SW7 ou CRC) | Ver a chave SW7. Não gravar firmware |
| Os três piscando a 100 ms | CRC ruim no boot (F1) | Anotar. Não gravar nada; registrar para análise |
| Diagnostic aceso + Wait ou Ready contando N piscadas | Erro de placa (F1) | Contar as piscadas e cruzar com a tabela F1 |
| Igual à partida boa até certo ponto, depois para | Travou numa etapa conhecida (F4) | Anotar a etapa e o tempo |

5. **Cuidados com a câmera.** O balanço de branco automático pode mostrar o "amarelo" (verde + vermelho) como laranja ou branco. Trave a exposição e o foco (no iPhone, tocar e segurar na tela). Os LEDs do painel são de nível fixo, enviados por registrador serial (F2). Por isso não deve haver cintilação do LED no vídeo (DEDUÇÃO). Se aparecerem faixas, culpe a iluminação da sala, não o scanner.

### IDEIA (primeiro teste barato)

- **Claquete falada e relógio na imagem.** Antes de cada tentativa, dizer em voz alta: número da tentativa, fonte (PPQ/ATX), tempo desligado. Deixar no quadro um cronômetro com milésimos (outro celular ou a tela do PC). Isso permite alinhar o vídeo com o log do console ou do ESP32 (relatório 47) e com as capturas do osciloscópio.
- **O som como canal extra.** O áudio do vídeo registra o ventilador, os estalos do conector e o ruído da fonte. Comparar boa × ruim sem custo (ver o tema 74, diagnóstico pelo som).
- **O Hawk-Eye G36.** O console dele ainda não é conhecido (relatório 19, A10). Lá o vídeo dos LEDs é o principal sinal disponível. Use o mesmo protocolo.

## O que isso muda para a CAMP

1. **Na bancada de segunda, filmar toda tentativa** de T0 e T2 (relatório 24): celular apoiado (não na mão), quadro com o painel, a SUC (se aberta), o J18 e o cronômetro. Vídeo normal a 60 qps com som, do encaixe até 30 s depois.
2. **Gravar no mínimo 5 partidas boas (ATX) e 5 ruins (PPQ)** com o mesmo enquadramento. Nomear assim: `AAAAMMDD_tentNN_PPQ_5s_falhou.mov`.
3. **Fazer 3 a 5 tomadas em câmera lenta (240 qps) em macro do J18** no momento de reencaixar, para procurar arco ou pino que entra torto.
4. **Analisar quadro a quadro** num programa grátis (VLC, que avança um quadro por vez; ou Kinovea) e preencher uma coluna "LEDs/ventilador/estalo" na planilha do relatório 20.
5. **Segurança:** com a fonte aberta há 230 V. Ninguém segura o celular perto dela. Use apoio ou tripé. **Não** use os vídeos para decidir gravar firmware.
6. **Expectativa honesta:** o vídeo separa "nada" de "CPU viva" e acha mau contato visível. A causa elétrica da falha continua sendo trabalho do osciloscópio (relatório 20).

## Fontes

- `/home/claude/repo/analysis/links/02-fpga-registers-peripherals.md` §2.9, §3.1–3.3 (tabela de LEDs do firmware).
- `/home/claude/repo/analysis/links/05-boot-flash-reset-serial.md`, passo 12 e tabela de diagnóstico.
- Relatórios da noite: 13 (sequência de partida do FSG), 19 (console), 20 (osciloscópio e planilha), 24 (testes T0, T2, T8), 47 (religar automático e log).
- Apple, "Altere os ajustes de gravação de vídeo no iPhone": https://support.apple.com/pt-br/guide/iphone/iphc1827d32f/ios
