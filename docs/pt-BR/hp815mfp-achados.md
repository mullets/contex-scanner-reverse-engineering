# HP Designjet 815mfp: achados

> **Atualização 24/dez/2026 — leia antes.** Este documento é de 6–7/dez, da fase de busca do defeito. Desde então: o **Código 10** foi resolvido (o scanner não responde a S400; XP forçado a S100: [como resolvemos](firewire-codigo-10-como-resolvemos.md)); a **câmera sem sinal** era o chicote da lâmpada desconectado (15/dez 19h02); a **partida** funciona com fonte ATX (a PPQ-1003D saiu); o **100-50195** sumiu com o Erase Parameter Blocks; e o scanner **digitaliza pelo JETimage** desde 18/dez. Situação de hoje: [estado atual](estado-atual.md). O texto abaixo fica como histórico; não refaça testes daqui sem conferir o [registro de testes](hp815mfp-registro-de-testes.md).

> **Estado em 7/dez/2026:** este arquivo consolida achados antigos; [resumo da sessão](hp815mfp-resumo-2026-12-07.md) e [revisão alimentação/FireWire](hp815mfp-firewire-alimentacao-2026-12-07.md) têm precedência. J12 funciona; câmeras CBIA carregam na SUCF00 própria, FPGA0021; SUCF01 emprestada usa FPGA0026 e falhou no carregamento. Há erro de stitching e Código 10 ainda sem causa isolada.


> Atualizado por [hp815mfp-atualizacoes-2026-12-05.md](hp815mfp-atualizacoes-2026-12-05.md): o J12 passou a principal candidato a console, a SafeRam é EEPROM I2C, o modelo de fábrica é Contex GB67M, os LEDs do painel se chamam L1-L4.
Rótulos: FATO, MEDIDO, RELATO, DEDUÇÃO, NÃO VERIFICADO (veja o README). Fotos anotadas em [hardware/maps](../../hardware/maps/).

## 1. Hardware

| Item | Valor | Rótulo |
|---|---|---|
| Placa principal | Própria SUCF00 (FPGA0021); emprestada SUCF01 (FPGA0026), conforme logs de 7/dez | FATO (console; demais componentes abaixo referem-se às fotos analisadas) |
| CPU | IC2, Intel 386EX, versão de 25 MHz, oscilador X1 de 50 MHz (CLK2) | FATO |
| FPGAs | IC47 Altera FLEX EPF6016ATC100-3; IC69 Altera APEX EP20K200E. Ambas recarregadas a cada partida. IC4 e IC36 são outras lógicas Altera | FATO |
| Flash / RAM | IC5 flash AMD (firmware, parâmetros, bloco de boot); IC6 e IC7 RAM ST M68AW511A | FATO |
| Câmeras | Duas placas CBIA identificadas em 7/dez; carregam na SUCF00 própria. Preservar identificação dos cabos e consultar logs antes de alterar portas | FATO / mapa físico completo pendente |
| Placa de interface | IMDB01 no J21: controlador FireWire TI TSB43AA82, 3,3 V da fonte via J2 | FATO |
| Painel | J5, 26 pinos | FATO |
| Fonte | Mean Well **PPQ-1003D**: +3,3 V 10 A, +5 V 10 A, +12 V 2 A, +24 V 0,3 A; controlador FAN4803CP-2 | FATO (etiqueta, datasheet) |
| Conector de força | J18 (Molex Mini-Fit 2x4) | FATO |
| Chaves | SW1/SW2 são só pads. Existem o DIP de Scanner ID e o SW7 (boot mode) | FATO |
| Gerador de reset | Desconhecido (IC57, IC12, IC73, IC48 não lidos) | NÃO VERIFICADO |

## 2. Alimentação

Datasheet da PPQ-1003D (FATO): carga mínima de 2 A no 5 V e 0,2 A no 12 V; só 3,3 V e 5 V são ajustáveis; tolerância total no 5 V de ±3 %; partida de 800 ms; subida de 50 ms; corrente de partida a frio de 50 A; OVP nos dois canais principais trava até religar a rede; não há sinal de power-good.

Medido na placa com a fonte original, partida boa, 4/dez/2026 (MEDIDO): 12V_CAM 12,19 V, 5V_CAM 5,27 V, +3 3,23 V, +5 5,03 V, APEX_SUP 1,79 V. Todos dentro do manual.

- Partida difícil = fonte original: com uma fonte ATX de PC o scanner parte de primeira. MEDIDO, n=1 por condição. Que a fonte original é a causa é DEDUÇÃO forte; o mecanismo não se conhece.
- Em partida falha o +5 leu 4,95 V; em partida boa, 5,1 V. A ATX roda a placa com +5 = 4,65 V e parte. Logo, uma explicação de "limiar de 5 V" fica **enfraquecida**. Restam: rampa/sequência, resistência do contato do J18, outro trilho mudando com o trimpot, afundamento transitório. (DEDUÇÃO)
- A ATX não serve como definitiva: 5V_CAM 4,98 V e +5 4,65 V ficam abaixo dos limites do manual e ela não tem ajuste. (MEDIDO)
- A queda de 5V_CAM para +5 (0,24 V na PPQ, 0,33 V na ATX) provavelmente não é diodo em série. O elemento não foi identificado. (DEDUÇÃO)
- É preciso reencaixar o J18 várias vezes para o painel ligar com a PPQ. Aponta para contatos do J18 ou saída da PPQ. (sintoma RELATADO; causa NÃO VERIFICADA)

## 3. LEDs do painel e erros

**Histórico até 5/dez:** o scan-dump 30-141 repetiu o mesmo erro com scanner desligado e não é evidência válida de erro real. Em 7/dez, usar os erros textuais dos logs: 40-76 com placa emprestada e 32-144/32-244 de stitching na própria.

Tabela 7.3.1 do manual (FATO, p.147-148): *Diagnostic* piscando com **Wait** 1-4x = correção da câmera A-D falhou (erros 30-140..143). Com **Ready** 1x = SUC, 2x = CBE/CBF, 3x = ID de scanner inválido, 4x = IMB/IMD, 5x = smart card. Os três LEDs piscando juntos = Boot Mode (SW7).

- 30-141 é falha de perfil de luz: mais de 200 pixels consecutivos ou 1500 no total sem chegar ao branco. Causas listadas pelo manual: vidro ou fundo branco sujo, posição vertical/alinhamento, lâmpada não acende, calibração básica corrompida, placa CBE com defeito.
- **Em aberto**: se a unidade do dono pisca Ready ou Wait 2x. Isso decide entre "placa de câmera / FPGA" (Ready 2x, erros 40-xx) e "perfil de luz" (Wait 2x, 30-141). Um scan-dump mostrou 30-141 (câmera B), o que daria Wait 2x. (NÃO VERIFICADO)
- Sem a placa de interface o painel mostra Ready 4x; reencaixada, volta a 2x. (MEDIDO)
- No firmware o LED mostra só a *classe* do último erro, não a câmera. Tirar o cabo de uma câmera não muda o piscar. (FATO, firmware)

## 4. FireWire

- O Windows enumera o dispositivo ("HP Scanner 1394" / "Contex IEEE1394 SBP-2") mas dá **Código 10** em 3 PCs, 2 placas de interface, 2 portas, 2 cabos, também em modo boot. O LED D4 da interface pisca. (MEDIDO/RELATO)
- Valores esperados da ROM de configuração segundo o firmware: vendor `0x0008C3`, Unit_Spec `0x609E`, SW_Version `0x010483`, Cmd_Set `0x0104D8`, S100. A porta de ID da placa lida pelo firmware é `0x17FC` (IMDB = `0x402`). (FATO, firmware)
- O Windows ler o nome do dispositivo **não** prova que a placa de interface está sã. O macOS mostra enumeração e SBP-2 LUN (login), mas não o INQUIRY SCSI. O Linux (`firewire-core`, `sbp2`: `config_rom`, `dmesg`, `lsscsi`) decide se o login funciona. (DEDUÇÃO)
- Contex WIDEsystem 5.0.1 é a última versão que declara Windows XP; Windows 2000 não consta em nenhuma versão. (FATO)

## 5. Console serial de depuração (firmware)

**Atualização:** ligação e funcionamento foram demonstrados em 7/dez. A identificação SIO0/SIO1 abaixo é análise anterior; não invalida o J12 já testado.

- A análise estática anterior inicializa SIO1 primeiro e identifica configuração nominal de 115200; a conexão física J12 já foi demonstrada a 111607 baud. Identificar a rota interna SIO0/SIO1 é questão de mapeamento separada.
- **Confirmado em 7/dez:** J12 é o console RS-232, 111607 baud, 8N1, com adaptador FTDI RS-232. A leitura anterior de −5,6 V é compatível com esse nível; a dedução de que não era console foi superada. Não ligar adaptador TTL ou ESP32 diretamente. Ligação no [resumo](hp815mfp-resumo-2026-12-07.md).
- O console dispõe de comandos de consulta e de comandos que movem, testam ou gravam. Para uso, seguir a [lista branca documentada](../../tools/console/comandos_seguros.txt) e o modo só escuta da ferramenta; não classificar `selftest`, `test im` ou `fantest` como simples leitura apenas pelo nome. Escrita, calibração e acesso livre a registradores exigem análise específica.

## 6. Sequência de partida (firmware, impressa no console)

1 monitor configura CPU e serial → 2 `Starting exe...` → 3 `OS started` → 4 tarefas de erro e LED → 5 `ini Reading SafeRam.` → 6 identifica placa, chaves, cartão, modelo → 7 `IMDB board with IEEE1394 present` ou `IM board NOT present` → 8 caminho do papel e ID da flash → 9 teste de registradores e leitura do painel → 10 `Loading FPGA 6k/20k/CB... OK` → 11 testes de memória → 12 placa de lâmpada/motor → 13 `sci initializing... done` → 14 `pkb initializing...`. **O painel só é atualizado no passo 14**, então painel apagado não diz onde parou. A última linha do console diz. (FATO)

## 7. Pacote de firmware 1094

- `fw60060-1094.exe` contém `6G_1094.fir`, `CtxPrgm.exe`, sete imagens de FPGA e `sixth.tbl`. O firmware cobre o 815mfp (ID `1B`). (FATO)
- Tabela de erros: 246 entradas de 20 bytes (detalhes em [analysis/pt-BR-raw/erros.md](../../analysis/pt-BR-raw/erros.md)). Prefixos: 50 = SU (unidade de scan/FPGA/flash), 60 = IM (interface), 40 = CB (câmeras), 70 = motor/lâmpada/ventoinha, 30/32 = correção/stitch (significado DEDUZIDO).
- O bloco de boot fica em setor separado da flash (cerca de 0x1D0000-0x1FFFFF) e **não** está no pacote. Boot morto exige programador externo no IC5; reconstruir sem dump é inviável. (FATO / DEDUÇÃO)
- O firmware aceita READ BUFFER sem limite por SCSI/SBP-2. Não testado em hardware. (FATO no código, NÃO VERIFICADO na prática)

## 8. Nunca fazer sem backup duplo

Erase Parameter Blocks / profiles, delete saferam, store calibration, set número de série, boot mode ou gravação de firmware, `out reg`, mudar o DIP de Scanner ID (apaga stitching/calibração), trocar câmeras de slot.
