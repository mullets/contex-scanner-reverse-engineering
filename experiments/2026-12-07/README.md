# Ensaios de 7/dez/2026: índice

**Revisado em: 7/dez/2026, noite.** Uma linha por ensaio, em ordem de hora. Horários marcados "~" são aproximados pelo registro ou pela hora do commit. O texto completo de cada ensaio está no [registro de testes](../../docs/pt-BR/hp815mfp-registro-de-testes.md). Códigos das placas: [inventário](../../hardware/inventario-placas.md). Estado final: [estado atual](../../docs/pt-BR/estado-atual.md).

Abreviações: SUC-R = placa principal SUCF00 (nossa); SUC-V = SUCF01 (Vagner); IMDB-R / IMDB-V = placa FireWire nossa / do Vagner.

| Hora | Objetivo | Configuração | Resultado | Log |
|---|---|---|---|---|
| 09h50 | Ver o scanner no FireWire do Mac | iMac Mac OS X 10.6, `ioreg` em laço; fonte ATX | Aparece ~60–70 s após ligar, Node ID fixo; kernel.log sem SBP-2 | registro (sem log) |
| ~11h00 | Subida do +5 na partida | ATX, DSO152 no +5 da placa principal | Pulso de 4,34 V na tomada; subida real fora da janela de 100 ms | registro (sem log) |
| ~11h30 | Confirmar o TX do console | J12 pino 3, osciloscópio | RS-232 de verdade (−5,6 V em repouso), bits de ~9 µs | registro (sem log) |
| ~12h00 | Primeiro boot no console | SUC-V + IMDB-V, ATX, câmeras desligadas | Console a 111607 baud; FPGA 0026; 40-35/40-36 | [boot1](../../logs/console/2026-12-07-boot1.txt) |
| ~13h20 | Boot com câmeras | SUC-V + IMDB-V, ATX, câmeras A e B | ERROR 40-76 (FPGA CB done error) | [boot2](../../logs/console/2026-12-07-boot2.txt) |
| ~13h45 | Tensões nas CBIA e fonte original | SUC-V + IMDB-V, PPQ-1003D | D3 5,25–5,35 V com PPQ (4,8–4,9 V com ATX); 40-76 igual | [boot3](../../logs/console/2026-12-07-boot3-fonte-original.txt) |
| ~13h55 | Uma câmera por vez, quatro portas | SUC-V, PPQ, flat 6736D130PL0204 | 40-76 em todas; partidas com 1–4 tentativas | [boot4](../../logs/console/2026-12-07-boot4-camera-esquerda-flat-grande-porta-01.txt), [boot5 p1](../../logs/console/2026-12-07-boot5-camera-direita-flat-grande-porta-01.txt), [p2](../../logs/console/2026-12-07-boot5-camera-direita-flat-grande-porta-02.txt), [p3](../../logs/console/2026-12-07-boot5-camera-direita-flat-grande-porta-03.txt), [p4](../../logs/console/2026-12-07-boot5-camera-direita-flat-grande-porta-04.txt) |
| ~15h00 | Testar a nossa placa principal | SUC-R + IMDB-V, PPQ, câmeras, Win2000 | FPGA 0021, "CBs found: AB OK"; PMB regravado (3 → 2); Windows Código 1 | [boot6](../../logs/console/2026-12-07-boot6-placa-rafa-cameras-ligadas.txt) |
| 15h00 | Ver por que o ajuste não termina | SUC-R + IMDB-V, `show status` | ADJUSTING, sem erro; placa branca faltando | registro (sem log) |
| 15h25 | Placa branca provisória | Placa do HD Ultra na placa-guia | Ampulheta segue acesa | registro (sem log) |
| 15h28–15h35 | Sair do Extended Thickness | Alavancas de espessura para dentro | Ajuste roda; Adjust OK; ERROR 32-144/32-244 | [boot7](../../logs/console/2026-12-07-boot7-placa-rafa-cameras-ligadas.txt) |
| 15h52 | Ler a chave DIP | Leitura visual | D2h; posição 6 ON (CBIA) | registro (sem log) |
| 16h00 | Parar o laço de ajuste | `halt adjust on` (grava na flash) | OK; às 16h10 para em NOT_READY | registro (sem log) |
| 16h15–16h22 | Host original | PPC-153T, Win2000 SP4, VIA VT6306, IMDB-V | Reativado e reiniciado; "não está funcionando corretamente" | registro (sem log) |
| 16h24 | Host com XP | iMac XP SP3, Agere, WIDEsystem 5.0.1, IMDB-V | Código 10; console vê 2 nós, error code 0 | registro (sem log) |
| 16h27 | Recuperar o boot sem religar | `show status`, `show trace` | NOT_READY; write counter 1016; backup em texto do PMB e SafeRam | [1627 status/trace](../../logs/console/2026-12-07-1627-show-status-show-trace.txt), [1627 picocom](../../logs/console/2026-12-07-1627-console-arquivo-picocom.txt) |
| 16h31 | Trocar porta FireWire | IMDB-V | "of 3 nodes" | [1627 picocom](../../logs/console/2026-12-07-1627-console-arquivo-picocom.txt) |
| ~16h40 | Boot depois de o console travar | SUC-R + IMDB-V | "IM board NOT present", 60-29/60-32 | [1640](../../logs/console/2026-12-07-1640-boot-IM-board-NOT-present.txt) |
| ~16h48 | Trace sci=3 e nossa IMDB | SUC-R + IMDB-R, `set trace level sci 3` (grava na flash) | Write counter 1017; TSB43AA82 4h; Config ROM SBP-2 completa | [1648](../../logs/console/2026-12-07-1648-boot-IMDB-rafael-sci3.txt) |
| 16h53–16h57 | Login no XP com trace | IMDB-R, iMac XP, Desativar/Ativar | Código 10; sbp2port C0000185; nenhuma linha no console | [1636–1718](../../logs/console/2026-12-07-1636-1718-console-mudar-trace-arquivo-picocom.txt) |
| 17h02 | Registradores do chip | `inw reg` (só leitura), `show scsi status` | Bsy0 = 0, MAgtVld = 1, sem AgntWr; nenhum login | [1636–1718](../../logs/console/2026-12-07-1636-1718-console-mudar-trace-arquivo-picocom.txt) |
| 17h05–17h08 | Tensões da IMDB-R | Multímetro contra GND_T1, PPQ, placa sem parafusos | 3,17–3,30 V; 5,17–5,30 V; GND_T1 × chassi 20–70 mV | registro (sem log) |
| 17h10–17h13 | IMDB aterrada | IMDB-R parafusada ao chassi; troca de porta | 3,20–3,35 V e 5,32 V; bus resets normais; ainda sem login | [1636–1718](../../logs/console/2026-12-07-1636-1718-console-mudar-trace-arquivo-picocom.txt) |
| ~17h15 | CRC da Config ROM | Cálculo sobre a ROM do log 16h48 | Root, unit e folhas certos; cabeçalho EBE1 contra 848B esperado | [ferramenta de CRC](../../tools/firewire/CRC-LEIAME.md) |
