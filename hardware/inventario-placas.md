# Inventário de placas e equipamentos do HP 815mfp

**Revisado em: 7/dez/2026, noite.**

Códigos curtos usados no projeto a partir daqui. Cada linha diz de onde vem a informação. Números de série e GUID/EUI-64 ficam de fora de propósito.

Rótulos: **FATO** (log, manual, etiqueta), **MEDIDO**, **RELATO** (dito pelo Rafael), **DEDUÇÃO**.

Veja também: [estado atual](../docs/pt-BR/estado-atual.md), [identificação detalhada das placas do Vagner](ids-placas-vagner.md), [índice dos ensaios de 7/dez](../experiments/2026-12-07/README.md).

## Resumo

| Código | Peça | Versões | Onde está (fim de 7/dez) |
|---|---|---|---|
| SUC-RAFA | Placa principal SUCF00 | REV 00h; Boot 0041, Firmware 0077, Executable 1335, FPGA 0021 | Montada no scanner |
| SUC-VAGNER | Placa principal SUCF01 (emprestada) | REV 01h; Boot 0041, Firmware 0077, Executable 1335, FPGA 0026 | Fora do scanner (local não registrado) |
| IMDB-RAFA | Placa FireWire IMDB | TSB43AA82 revisão 4h | Montada, parafusada e aterrada |
| IMDB-VAGNER | Placa FireWire IMDB (emprestada) | TSB43AA82 revisão 3h | Retirada para limpar o zinabre |
| CAM-A / CAM-B | Placas de câmera CBIA06L | — | Montadas no scanner |
| PPQ-1003D | Fonte original | Recap parcial anterior | Montada no scanner |
| PPC-153T | PC de painel Advantech (host original) | Windows 2000 SP4; placa FireWire VIA VT6306 | Bancada |
| iMac | iMac branco Core 2 Duo | Mac OS X 10.6 e Windows XP SP3 | Bancada; último host do FireWire |
| campvision2 | Notebook do console J12 | picocom, FTDI | Bancada |

## SUC-RAFA: placa principal SUCF00 (nossa)

- FATO, logs: "Hardware: SUCF00", "REV: 00h", Boot code 0041 (20/set/2002), Firmware 0077, Executable 1335 (05/nov/2007), FPGA code 0021 (29/ago/2005). Área de FPGA começa em 150000h.
- FATO, logs: KBD 1Bh. SCSI lido como DBh no boot 6 e D2h a partir das 16h27 (o PMB passou a guardar D2h).
- FATO: PMB regravado com padrões pelo firmware no boot 6 (formato 3 → 2). Hoje: halt adjust on, trace sci=3, write counter 1017.
- FATO, SafeRam: 2513 digitalizações, 102 calibrações, última calibração em 4/12/2017, 567 boots.
- RELATO: antes de 7/dez dava o mesmo erro de câmera que a SUC-VAGNER.

| Hora (aprox.) | Teste | Resultado | Log |
|---|---|---|---|
| ~15h | Boot com IMDB-VAGNER e câmeras | FPGA 0021, "CBs found: AB OK"; PMB regravado (3 → 2), write counter 1014 | [boot 6](../logs/console/2026-12-07-boot6-placa-rafa-cameras-ligadas.txt) |
| 15h28–15h35 | Ajuste de partida fora do Extended Thickness | Adjust OK (BW/RGB); ERROR 32-144/32-244; 10-159; 30-140/141, 30-240/241 | [boot 7](../logs/console/2026-12-07-boot7-placa-rafa-cameras-ligadas.txt) |
| 16h | `halt adjust on` | Para em NOT_READY no primeiro erro 32 | registro 16h (sem log próprio) |
| 16h27 | `show status`, `show trace` | NOT_READY; write counter 1016; backup em texto do PMB e da SafeRam | [1627 status/trace](../logs/console/2026-12-07-1627-show-status-show-trace.txt), [1627 picocom](../logs/console/2026-12-07-1627-console-arquivo-picocom.txt) |
| ~16h40 | Boot depois de travar o console | "IM board NOT present" (IMDB-VAGNER) | [1640](../logs/console/2026-12-07-1640-boot-IM-board-NOT-present.txt) |
| ~16h48 | `set trace level sci 3` e boot com IMDB-RAFA | Write counter 1017; Config ROM impressa | [1648](../logs/console/2026-12-07-1648-boot-IMDB-rafael-sci3.txt) |

## SUC-VAGNER: placa principal SUCF01 (emprestada pelo Vagner)

- FATO, logs: "Hardware: SUCF01", REV 01h, Boot 0041, Firmware 0077, Executable 1335, FPGA code 0026 (05/jul/2004). Área de FPGA em 160000h. Write counter 156.
- FATO, SafeRam: 4946 digitalizações, 536 boots no primeiro log. Detalhes: [ids-placas-vagner.md](ids-placas-vagner.md).
- DEDUÇÃO forte (registro, 14h29): o pacote 0026 traz o FPGA de câmera Altera; as CBIA usam Xilinx. Por isso o 40-76.

| Hora (aprox.) | Teste | Resultado | Log |
|---|---|---|---|
| ~12h | IMDB-VAGNER, ATX, câmeras desligadas | Tudo OK menos 40-35/40-36 (câmeras ausentes) | [boot 1](../logs/console/2026-12-07-boot1.txt) |
| ~13h20 | Câmeras ligadas, ATX | 40-76 (FPGA CB done error) | [boot 2](../logs/console/2026-12-07-boot2.txt) |
| ~13h45 | Fonte original | Igual ao boot 2 | [boot 3](../logs/console/2026-12-07-boot3-fonte-original.txt) |
| ~13h55 | Uma câmera de cada vez, portas 1 a 4, mesmo flat | 40-76 em todas | [boot 4](../logs/console/2026-12-07-boot4-camera-esquerda-flat-grande-porta-01.txt), [boot 5 p1](../logs/console/2026-12-07-boot5-camera-direita-flat-grande-porta-01.txt), [p2](../logs/console/2026-12-07-boot5-camera-direita-flat-grande-porta-02.txt), [p3](../logs/console/2026-12-07-boot5-camera-direita-flat-grande-porta-03.txt), [p4](../logs/console/2026-12-07-boot5-camera-direita-flat-grande-porta-04.txt) |

## IMDB-RAFA: placa FireWire (nossa)

- FATO, log 16h48: "IMDB board with IEEE1394 present", "hfi chip ID: 43008204 82044300", "1394 chip TSB43AA82 (4h) found".
- RELATO: estava sem parafusos; foi presa e aterrada ao chassi às ~17h10.
- MEDIDO (multímetro, contra GND_T1): sem parafusos 3,17–3,30 V e 5,17–5,30 V; aterrada 3,20–3,35 V e 5,32 V; R34 5,35 V. GND_T1 × chassi antes de aterrar: 20–70 mV.
- MEDIDO, 17h02: Bsy0 = 0, MAgtVld = 1, MAgtBsy = 0, AgntWr = 0. `show scsi status`: nenhum login.
- NÃO VERIFICADO: marcação física e encapsulamento do chip (144 terminais?).

| Hora (aprox.) | Teste | Resultado | Log |
|---|---|---|---|
| ~16h48 | Primeiro boot | Detectada; 2 nós, error code 0; Config ROM SBP-2 completa | [1648](../logs/console/2026-12-07-1648-boot-IMDB-rafael-sci3.txt) |
| 16h53–16h57 | XP no iMac: Desativar/Ativar | Código 10; sbp2port C0000185; nenhuma linha no console | [1636–1718](../logs/console/2026-12-07-1636-1718-console-mudar-trace-arquivo-picocom.txt) |
| 17h02 | `inw reg`, `show scsi status` | Agente livre; nenhum login | mesmo log |
| 17h10–17h13 | Depois de aterrar; troca de porta | Bus resets normais; ainda sem login | mesmo log |

## IMDB-VAGNER: placa FireWire (emprestada pelo Vagner)

- FATO, logs: "1394 chip TSB43AA82 (3h) found".
- FATO, log 16h40: depois de mexer no cabo FireWire, "IM board NOT present", ERROR 60-29 e 60-32, "ini system failed to initialize". Painel: diagnóstico pisca + Ready 4x.
- RELATO: zinabre no conector, por baixo. Placa retirada para limpar.
- DEDUÇÃO forte: o mau contato nesse conector explica o "NOT present".

| Hora (aprox.) | Teste | Resultado | Log |
|---|---|---|---|
| ~12h–14h | Com SUC-VAGNER (boots 1–5) | Detectada, 2 nós sem erro | boots 1–5 acima |
| ~15h | Com SUC-RAFA; Win2000 | Código 1, depois "não funciona" com driver Contex 3.0.4.2127 | [boot 6](../logs/console/2026-12-07-boot6-placa-rafa-cameras-ligadas.txt) |
| 16h15–16h24 | Win2000 (PPC-153T) e XP (iMac) | Win2000 sem comunicação; XP Código 10; console vê 2 nós | registro; [1627 picocom](../logs/console/2026-12-07-1627-console-arquivo-picocom.txt) |
| 16h31 | Troca de porta | "of 3 nodes" | [1627 picocom](../logs/console/2026-12-07-1627-console-arquivo-picocom.txt) |
| ~16h40 | Boot depois de travar | "IM board NOT present" | [1640](../logs/console/2026-12-07-1640-boot-IM-board-NOT-present.txt) |

## CAM-A e CAM-B: placas de câmera CBIA06L

- FATO (etiqueta): uma placa lida como **CBIA06L**. NÃO VERIFICADO no registro: a etiqueta da segunda. DEDUÇÃO: a SUC-RAFA carrega as duas com o mesmo pacote, o que é coerente com duas CBIA.
- FATO, manual Contex: com CBIA, as duas câmeras têm de ser CBIA e a chave DIP 6 tem de estar ON.
- MEDIDO (osciloscópio, ATX): D3 embaixo 4,77–4,92 V (abaixo do mínimo de 5,1 V). Fonte original: 5,25–5,35 V.
- FATO, flat: 6736D130PL0204; conector J501 de 50 pinos.
- RELATO: a câmera A já foi tirada e recolocada. Só ela tem motor.
- FATO, boot 7 e log 16h27: a câmera A não acha fio; a B acha candidatos (pixels 1088–1089 e 1368–1378).
- RELATO: os flats foram trocados de porta com o scanner ligado, sem mudança.

| Hora (aprox.) | Teste | Resultado | Log |
|---|---|---|---|
| ~13h45 | Tensões nas CBIA | Ver acima | registro |
| ~13h55 | Uma de cada vez na SUC-VAGNER | 40-76 nas duas | boots 4–5 |
| 15h31 | Ajuste com a SUC-RAFA | Adjust OK; 32-144/32-244 | [boot 7](../logs/console/2026-12-07-boot7-placa-rafa-cameras-ligadas.txt) |

## PPQ-1003D: fonte original

- RELATO: já passou por recap parcial com técnico, sem mudança.
- MEDIDO: partidas em 7/dez precisaram de 1 a 4 tentativas. Sem a falha, 5,3 V das câmeras em 5,25–5,35 V.
- Não medido ainda: subida e ripple na partida. Pesquisa: [research/psu/](../research/psu/).

## PPC-153T: PC de painel Advantech (host original)

- RELATO: Windows 2000 5.00.2195 SP4, registrado para "HP DJCC", Pentium III, ~256 MB. Restaurado com os CDs de recuperação. Software do scanner "System" 3.0.4 build 02809; driver Contex A/S 3.0.4.2127.
- FATO (foto de 5/dez): placa FireWire VIA VT6306 no único slot.
- Resultado em 7/dez: scanner aparecia desativado; reativado e reiniciado; continua "não está funcionando corretamente", código não anotado.

## iMac branco

- RELATO: Core 2 Duo T7400 2,16 GHz, 2 GB. Windows XP Professional SP3 (Boot Camp), WIDEsystem 5.0.1 Build 61487 ("Final XP Edition").
- FATO, kernel.log do Mac OS X 10.6: FireWire OHCI Lucent ID 5811.
- MEDIDO: no Mac OS X, System Profiler mostra "Contex / hp 815mfp", Model 0x25; `ioreg` vê o aparelho ~60–70 s após ligar.
- Resultado no XP: Código 10 com as duas IMDBs; evento sbp2port C0000185.

## campvision2: notebook do console

- RELATO: recebe o console J12 pelo adaptador FTDI com DB9; picocom `-b 111607`, com gravação em arquivo (`-g`). Acesso por SSH a partir do Mac mini.
- DEDUÇÃO: é a mesma máquina Linux citada no boot 1 ("Linux, picocom"); o registro não diz isso de forma explícita.
