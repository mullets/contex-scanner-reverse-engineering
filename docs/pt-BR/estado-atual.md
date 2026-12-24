# HP 815mfp: estado atual

## ATUALIZAÇÃO — 23/dez/2026: o scanner funciona
**Resumo: o 815mfp liga, conversa com o PC pela FireWire e digitaliza pelo JETimage** (primeira digitalização completa em 18/dez, 16h45). O que ainda falta é ajuste de qualidade de imagem e a montagem definitiva da fonte. Os detalhes com hora estão no [registro de testes](hp815mfp-registro-de-testes.md).

| Parte | Estado | Rótulo e fonte |
|---|---|---|
| **FireWire** | Resolvido. O scanner não responde a S400; com o `ohci1394.sys` do XP alterado para valer o `SidSpeed=0`, o XP fala a S100 e o Código 10 some. | FATO, 15/dez 15h19; [como resolvemos](firewire-codigo-10-como-resolvemos.md); script [tools/xp-ohci1394-s100](../../tools/xp-ohci1394-s100/) |
| **PC** | iMac com Windows XP SP3 32 bits. | RELATO |
| **Fonte** | A PPQ-1003D original saiu. Com uma ATX (só 12 V) o scanner ligava **toda vez**. Uma ATX nova com PFC ativo **não ligou de primeira** em 18/dez. Plano: ATX + 4 reguladores LM2596 + conversor 12→24 V numa placa de acrílico (desenhos em `design/suporte-reguladores/`), ainda não montado. | RELATO, 18/dez 12h27; FATO (registros de 6/dez) |
| **Firmware** | Gravado o 079 (pacote `fw60079-1345`) em 18/dez. Versão anterior: Executable 1335. Conferir a nova na aba Info do WIDEsystem. | RELATO, 18/dez 14h59 |
| **Parâmetros (PMB)** | "Erase Parameter Blocks" rodado em 18/dez para tirar o 100-50195 (stitch write failed). O erro sumiu (a confirmar na aba Status). Stitching e calibração foram apagados e precisam ser refeitos no Scanner Maintenance. Confirmar se o `backup.pmb` foi copiado para fora da TEMP. | RELATO, 18/dez 15h28 |
| **Lâmpada** | Nova; o chicote estava desconectado em 15/dez e foi religado. Contador de horas não zerado. | RELATO, 15/dez 16h44 e 19h02 |
| **Câmeras** | Perfis de luz de volta a ~75% no Test 9. A câmera B melhorou com o ajuste; a A ainda tem as pontas baixas ("domo"). | FATO (fotos do Test 9), 18/dez 13h41 e 14h11 |
| **JETimage** | Funciona com 3 correções: configuração de fábrica do JETimage no registro, `ifl.dll` com 2 correções (offsets 71608 e 1ada5) e os componentes COM registrados de novo a partir de Program Files. Tudo no `corrigir-tudo-XP.bat`. | FATO, 18/dez 15h31–16h45; [tools/jetimage-patch](../../tools/jetimage-patch/) |
| **Instalação do zero** | O montador [tools/pacote-815mfp](../../tools/pacote-815mfp/) gera o pacote do XP a partir da recuperação oficial da HP (REL24.1), já com a correção do JETimage. Não foi rodado de ponta a ponta num XP limpo. | FATO (código), não testado inteiro |

**Primeira digitalização (18/dez 16h45), vista só pela foto da tela:** desalinhamento vertical de alguns pixels na emenda entre as câmeras; brilho desigual na metade esquerda; linha vertical fina na metade direita (sujeira no vidro?); borda esquerda da folha cortada. Falta medir no arquivo TIF.

**Próximos passos**
0. Pendências curtas de 18/dez, sem dono até agora: confirmar que o `backup.pmb` foi copiado para fora da TEMP (é a única cópia dos parâmetros antigos); ler a versão do firmware na aba Info do WIDEsystem; confirmar na aba Status que o 100-50195 sumiu; instalar a porta RS-232 (DB9) atrás do scanner, pedida em 16/dez.
1. Medir o TIF da digitalização de 18/dez (deslocamento na emenda, brilho por câmera, a linha).
2. Ajustar a inclinação da câmera A no Test 9, usando "Reference Image".
3. Refazer stitching e calibração no Scanner Maintenance, com a folha certa do 815 (não rodar o Test 11 com a folha do Hawk-Eye).
4. Montar a placa de reguladores v5 (24/dez: CPOWER 12→24 V no chassi, voltímetro do 24 V, chapa 188 × 70; [desenhos](../../design/suporte-reguladores/LEIA-ME.md)); investigar a partida com a fonte com PFC (RC de reset / supervisor).
5. Salvar as digitalizações no QNAP (FTP recomendado; o XP só fala SMB1).

---

## ATUALIZAÇÃO — 14/dez/2026
- SVR1 da PPQ ajustado: 5 V de 5,48 V para 5,22 V de média, com carga. A falha de partida continuou.
- Com as tensões certas, nenhuma troca de trilho do lado da fonte faz o scanner partir. **Reencaixar o J18 na placa principal faz.** Suspeitos: as soldas e o contato do J18 na placa e o reset da placa principal. Detalhes no registro de testes (14/dez).
- Mapa do J18: cinza = 5 V, marrom = 3,3 V, azul = GND, vermelho = 12 V; o J18 não tem 24 V.

## PAUSA — 10/dez/2026, 15h51
O Rafael pausou o projeto por tempo indeterminado. Este bloco resume onde tudo parou. O resumo de 7/dez continua abaixo como histórico.

**FireWire**
- FATO: com o iMac e o scanner na mesma régua, houve LOGIN SBP-2, TEST UNIT READY, INQUIRY e LOGOUT depois do comando 1Eh. Esse login foi feito pelo **firmware do iMac durante o boot**, não pelo XP (log de 10h32 de 9/dez). O lado FireWire do scanner responde corretamente.
- FATO: o XP do iMac mostra o Código 10 com o driver Contex 4.4.4.49877. O PC original com Windows 2000 só gera bus resets e nenhum ReadRequest.
- Próximo passo, quando voltar: instalar o WIDEsystem 3.9.1 build 38072 com o driver "HP Scanner (1394)" escolhido à mão; testar outra placa FireWire no PC original; fazer o SCANdump (2 cópias) assim que o scanner for reconhecido.

**Fonte PPQ-1003D**
- Recap completo: C44, C49 e C51 em 1200 µF low-ESR, e também o 8º capacitor. A fonte continua não ligando de primeira.
- RELATO: **a fonte do Vagner faz a mesma coisa**. DEDUÇÃO: a causa provavelmente está fora da fonte (a carga na partida, a montagem do teste ou um comportamento do próprio modelo). Os técnicos consultados dizem que as fontes estão boas.
- O FAN4803 é o U5. A PPQ-1003 está descontinuada; a Jasper CM305-M1230 (LVPS da Xerox 510DP) tem as mesmas tensões, mas ainda falta a pinagem.
- Próximo passo, quando voltar: DSO152 no 5 V do CN2, com carga, na tentativa que falha, para ver se o 5 V nunca sobe, se sobe e cai, ou se passa de 5,75 V antes de cair.

**Documentos de referência**
- [registro de testes](hp815mfp-registro-de-testes.md) · [fonte: componentes, compras e datasheet](fonte-ppq-lista-componentes.md) · [análise crítica da fonte](fonte-analise-critica-2026-12-09.md) · [retrospectiva da fonte](fonte-retrospectiva-2026-12-08.md)
- Mapa, esquema reconstruído e ficha de identificação: `hardware/maps/fonte/` (também publicados como artifact)
- Pendências de terceiros (10/dez): o rascunho ao Henrik não tinha sido enviado. **Superado em 18/dez:** e-mail com a solução enviado a Graham, Henrik e Mads. O projeto no Flux devia ser cancelado pelo Rafael até 10/dez.

---


**Revisado em: 7/dez/2026, noite (depois do encerramento da bancada às ~17h16).**

Este arquivo resume onde o reparo parou. Ele não traz medição nova. Os detalhes e as fontes estão no [registro de testes](hp815mfp-registro-de-testes.md), no [resumo do dia](hp815mfp-resumo-2026-12-07.md) e nos [logs do console](../../logs/console/).

Rótulos: **FATO** (lido em log, manual ou firmware), **MEDIDO** (instrumento), **RELATO** (dito pelo Rafael, não conferido), **DEDUÇÃO** (inferência), **HIPÓTESE** (a testar).

Veja também: [inventário de placas](../../hardware/inventario-placas.md), [tabela de hipóteses](hipoteses.md), [índice dos ensaios de 7/dez](../../experiments/2026-12-07/README.md).

## 1. Configuração montada no fim do dia

| Item | Estado | Rótulo e fonte |
|---|---|---|
| Placa principal | **SUC-RAFA**: SUCF00, REV 00h | FATO, [log 16h48](../../logs/console/2026-12-07-1648-boot-IMDB-rafael-sci3.txt) |
| Firmware | Boot code 0041 (20/set/2002), Firmware 0077, Executable 1335 (05/nov/2007), FPGA code 0021 (29/ago/2005) | FATO, mesmo log |
| Placa FireWire | **IMDB-RAFA**: TSB43AA82 revisão 4h, parafusada e aterrada ao chassi | FATO (log) e RELATO (fixação, 17h10) |
| Câmeras | Duas CBIA (A e B); "CBs found: AB OK" | FATO, log |
| Fonte | PPQ-1003D original | RELATO, registro 17h05 |
| Painel | Original, chave KBD 1Bh | FATO, log |
| Chave DIP de configuração | 1 ON, 2 OFF, 3 ON, 4 ON, 5 OFF, 6 ON, 7 OFF, 8 OFF = D2h (6 ON seleciona CBIA) | MEDIDO (leitura das chaves) e FATO (log mostra SCSI D2h) |
| Placa branca de fundo | Provisória, do Contex HD Ultra (6729D812R01) | RELATO |
| Alavancas de espessura | Empurradas para Normal (saiu de Extended Thickness) | RELATO, 15h28 |

### Parâmetros gravados no PMB (flash da SUC-RAFA)

| Campo | Valor | Quem gravou | Como desfazer (só documentado; não executar sem decisão do Rafael) |
|---|---|---|---|
| Formato e valores | Formato 2, valores padrão de fábrica desde o boot 6 | O firmware, sozinho ("PMB format has changed (3->2)") | Não se desfaz; exige recalibração |
| Halt adjust on error | on | Rafael, 16h | `halt adjust off` |
| Trace level sci | 3 | Rafael, ~16h48 | `set trace level sci 0` |
| Write counter | **1017** | — | — |
| Calibração | time stamp −1, perfis inválidos | — | Scanner Maintenance |

FATO: os três valores acima aparecem no [log 16h48](../../logs/console/2026-12-07-1648-boot-IMDB-rafael-sci3.txt) ("Halt adjust on error: on (off)", "Trace level sci: 3 (0)", "Write counter: 1017").

### Computadores

| Papel | Máquina | Estado |
|---|---|---|
| Console J12 | Notebook **campvision2**, adaptador FTDI com DB9, picocom a 111607 baud; acesso por SSH a partir do Mac mini | RELATO (registro 16h27) |
| Host FireWire do último teste | **iMac** branco Core 2 Duo, Windows XP SP3 (Boot Camp), FireWire Lucent/Agere ID 5811, WIDEsystem 5.0.1 Build 61487 | RELATO e FATO (kernel.log) |
| Host original | PC de painel **Advantech PPC-153T**, Windows 2000 SP4, placa FireWire VIA VT6306 | RELATO |

DEDUÇÃO: o cabo FireWire terminou ligado ao iMac. O registro não diz se o PC de painel ficou ligado ao mesmo barramento.

## 2. Falhas atuais

| Falha | O que se vê | Rótulo |
|---|---|---|
| FireWire | Windows XP no iMac: **Código 10**. Visualizador de eventos: origem sbp2port, dados **C0000185** (STATUS_IO_DEVICE_ERROR). Windows 2000 no PC de painel: "não está funcionando corretamente", código não anotado | RELATO (texto do evento não chegou ao repositório) |
| FireWire, lado do scanner | Com sci=3, nenhuma linha de login. `show scsi status`: "Login node ID: 3Fh" (ninguém logado), contadores de erro zerados | FATO, [log 16h36–17h18](../../logs/console/2026-12-07-1636-1718-console-mudar-trace-arquivo-picocom.txt) |
| Câmeras | **ERROR 32-144 / 32-244**: stitching falha. Câmera A: 0 fios. Câmera B: candidatos perto dos pixels 1088–1089 e 1368–1378. O PMB espera ~1250 | FATO, [boot 7](../../logs/console/2026-12-07-boot7-placa-rafa-cameras-ligadas.txt) e [log 16h27](../../logs/console/2026-12-07-1627-show-status-show-trace.txt) |
| Estado do scanner | Com halt adjust on, para em **NOT_READY** (modo 03h) depois do primeiro erro 32 | FATO, log 16h27 |
| Partida da fonte | A PPQ-1003D precisa de 1 a 4 tentativas (reencaixe do J18) para ligar | MEDIDO (contagem de tentativas no dia) |

## 3. Descobertas confirmadas em 7/dez

Só entram aqui itens com rótulo FATO ou MEDIDO. As deduções ficam na seção seguinte.

1. FATO: o J12 é o console. RS-232 de verdade, 111607 baud. Pino 3 = TX, pino 1 = terra, pino 2 = RX.
2. FATO: a SUC-VAGNER tem FPGA code 0026 e dá ERROR 40-76 com as câmeras CBIA, em qualquer câmera, porta ou fonte. A SUC-RAFA tem FPGA code 0021 e carrega as duas câmeras.
3. FATO: no boot 6 o firmware regravou o PMB da SUC-RAFA com padrões (formato 3 → 2). Não foi comando nosso.
4. FATO: o scanner estava em Extended Thickness ("pss EXT_THICK_ON") desde o boot 1. Isso suspendia o ajuste de partida.
5. FATO: o ajuste de ganho passa ("Adjust OK (BW)" e "(RGB)"). As câmeras entregam imagem.
6. FATO: `halt adjust on` e `set trace level` gravam na flash. Com halt adjust on, o laço de ajuste para em NOT_READY.
7. FATO: a IMDB-RAFA é detectada (TSB43AA82 4h). O chip responde ao barramento da CPU, grava e relê a Config ROM, e vê 2 nós sem erro.
8. FATO: a Config ROM segue o padrão SBP-2 (Unit_Spec 0x00609E, Command_Set 0x0104D8, tipo 06 = scanner, Model_ID 0x25).
9. MEDIDO: registradores do TSB43AA82 às 17h02. Bsy0 = 0 (não está "ocupado"), MAgtVld = 1, MAgtBsy = 0, AgntWr = 0.
10. FATO (cálculo do projeto sobre o log): os CRCs do root directory, do unit directory e das folhas de texto conferem. O CRC do cabeçalho do bus info block foi calculado como errado (gravado EBE1, esperado 848B). Limite: os logs públicos omitem o GUID, então esse CRC não se reproduz só com eles.
11. MEDIDO: +3,3V_A1 da IMDB-RAFA. Sem parafusos: 3,17–3,30 V (abaixo da faixa Contex de 3,3 ± 0,1 V). Aterrada: 3,20–3,35 V. Só multímetro; ruído rápido não foi medido.
12. FATO: a IMDB-VAGNER deu "IM board NOT present" (ERROR 60-29/60-32) depois de mexer no cabo. RELATO: o conector dela tem zinabre.
13. FATO: a chave DIP está certa para CBIA (D2h, posição 6 ON).

## 4. O que ainda é dedução ou hipótese

- DEDUÇÃO: o login SBP-2 não chega ao chip como escrita válida. Base: nenhum AgntWr, nenhuma linha de login com sci=3. Limite: um snapshot de registrador não prova ausência de escrita, porque o firmware limpa interrupções.
- HIPÓTESE: alimentação/ruído da PPQ, terra, reset, CRC da Config ROM, dano no PHY, firmware recusando login em NOT_READY ou falha do lado do Windows. Tabela completa: [hipoteses.md](hipoteses.md).
- HIPÓTESE: câmera A fora de posição ou de foco, ou placa branca inadequada. Mesma tabela.

## 5. Próximos três testes

Nenhum deles grava na flash. Nenhum exige trocar placa com o scanner ligado.

| # | Teste | O que separa | Roteiro |
|---|---|---|---|
| 1 | **Medições no chip TI** (multímetro, IMDB parafusada): M1–M6 ligado (3,3 V em vários pontos, 1,8 V do PWTST, /EN, TPBIAS das duas portas com cabo, CPS) e D1–D3 desligado (R0–R1, TPA/TPB para GND nas duas IMDBs, malha do conector) | Alimentação local do chip e dano numa porta do PHY | [estudo do chip, §4](firewire-ti-estudo-chip.md#4-medições-no-chip-multímetro-scanner-ligado-imdb-parafusada) |
| 2 | **Linux no iMac** (DVD live) com `firewire_sbp2` e `dmesg -wT` gravando, e o **console J12 gravando ao mesmo tempo** (sci=3 já está ligado) | Escrita host → chip falha, scanner responde erro SBP-2, ou login funciona (problema do Windows) | [estudo do chip, §5](firewire-ti-estudo-chip.md#5-teste-decisivo-ver-a-tentativa-de-login-pelo-computador) e [revisão, etapa D](hp815mfp-firewire-alimentacao-2026-12-07.md#etapa-d--observar-o-host-e-o-scanner-na-mesma-tentativa) |
| 3 | **Verificação mecânica da câmera A**, scanner desligado, sem soltar parafusos de ajuste: fixação, pinos-guia, flat, braço vertical, fio de costura, fotos de A e B do mesmo ângulo | Câmera A deslocada contra causa comum às duas câmeras | [passo a passo de câmera, §2](camera-alinhamento-passo-a-passo.md#2-verificação-sem-computador-pode-fazer-já-scanner-desligado) |

Depois desses três: decidir entre a comparação A–B–A de fonte ([revisão §5, etapa C](hp815mfp-firewire-alimentacao-2026-12-07.md#etapa-c--comparação-aba)), troca de placa ou investigação do firmware.

## Atualização da noite de 7/dez
- Fotos de todas as placas e das duas câmeras no Git (ver resumo do dia, seção "Noite").
- Câmera: cada câmera cobre ~640 mm, não 466,7 mm (Tx 36); o alvo 6779D127 não serve para largura/centro — ver research/noite-2026-12-07/04-cameras-alinhamento.md.
- Fonte continua suspeita principal do Rafael; próximo teste: ripple na IMDB + FireWire com fonte dentro das faixas + Linux no iMac.
