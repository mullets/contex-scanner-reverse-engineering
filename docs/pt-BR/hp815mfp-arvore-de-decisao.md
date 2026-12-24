# 72 — Árvore de decisão para a bancada de segunda, 7/dez/2026

> **Atualização 24/dez/2026 — leia antes.** Este documento é de 6–7/dez, da fase de busca do defeito. Desde então: o **Código 10** foi resolvido (o scanner não responde a S400; XP forçado a S100: [como resolvemos](firewire-codigo-10-como-resolvemos.md)); a **câmera sem sinal** era o chicote da lâmpada desconectado (15/dez 19h02); a **partida** funciona com fonte ATX (a PPQ-1003D saiu); o **100-50195** sumiu com o Erase Parameter Blocks; e o scanner **digitaliza pelo JETimage** desde 18/dez. Situação de hoje: [estado atual](estado-atual.md). O texto abaixo fica como histórico; não refaça testes daqui sem conferir o [registro de testes](hp815mfp-registro-de-testes.md).

## Resumo
1. Hoje não se grava nada. Primeiro vêm os testes que custam zero e só leem. Depois os que pedem console ou osciloscópio. Compra só no fim do dia, conforme o resultado.
2. Partida (A): numa partida falha, a fonte funciona (+5 = 4,95 V). A pista líder é a forma da subida ou o reset da placa, não o nível de tensão (DEDUÇÃO, rel. 24). O teste-chave é o pino 110 (RESET) numa partida ruim.
3. Código 10 (B): o painel mostra erro em todo boot. Com erro "travado", o firmware fica visível no FireWire, mas recusa os comandos (FATO, rel. 14). Pista líder: o Código 10 vem desse erro do scanner, não do chip VIA (DEDUÇÃO forte, NÃO VERIFICADO).
4. Hawk (C): fotos, LED Power, `lsusb` e SCANdump. Sem gravar nada.
5. Painel SKD sempre ligado: o risco está **confirmado** no firmware (rel. 79).

Legenda: **F** = FATO (fonte entre parênteses) · **D** = DEDUÇÃO · **NV** = não verificado · "rel." = relatório desta pasta · Risco: 0 = nenhum, B = baixo, M = médio.

---

## 0. Regras que não se quebram (ler antes de ligar a tomada)

1. **Painel SKD deste scanner sempre conectado e bem encaixado**, inclusive em todo reencaixe do J18 e na bancada por etapas. Nunca o painel de outro scanner. Se a chave lida for diferente da guardada, o firmware grava os valores padrão e apaga stitching e calibração. Sem painel, 3 das 4 leituras possíveis apagam (F, firmware 0x37E12–0x37EAE, rel. 69 e 79). O erro 147 não impede a gravação (F, rel. 79).
   - Com console: em **toda** partida, conferir `Switches: KBD: 1Bh`. Valor diferente, `ERROR 147` ou `Using stored KBD switch setting`: desligar na tomada e conferir o cabo do painel antes de seguir.
   - A gravação só acontece depois de o console mostrar texto. Console mudo = nada gravado (F, rel. 79).
2. **Backup duplo antes de qualquer gravação.** Segunda não tem gravação. No começo de cada sessão, salvar `show pmb` e `show saferam` como texto, em 2 aparelhos, com SHA-256 (`backups/README.md`). Isso é só uma cópia em texto: ainda não existe imagem da flash (F, `backups/README.md`).
3. **Nunca nível TTL no J12.** Ali há −5,6 V (MEDIDO). Só cabo USB-RS232 de verdade (FTDI + DB9) ou módulo MAX3232. Nada de USB-TTL, ESP32, Arduino ou analisador lógico direto no J12 (rel. 14 e 68, `research/j12-console/03`).
4. **Não mexer** na chave de ID (DIP Scanner ID), nem em SW7 (boot), SW8 (autoteste do leitor de cartão), SW1 ou SW2 (rel. 13 e 15).
5. **Só comandos da lista branca** (desde 6/dez inclui `show readjust`, relatório 80), e só pelo `j12_console.py`: fase A só escuta, fase B usa `--interativo`. Nada que comece com dígito, `+ / * -` (menu oculto: nenhum teste é só leitura, F rel. 56). Proibidos: `selftest` (inclusive `noerr`), `set err`, `reboot`, `cold boot`, `boot mode`, `erase…`, `store…`, `delete saferam`, `show lm`, `adjmethod`, `show dummy`. No Linux: nada de `sg_raw`, WRITE BUFFER ou SEND DIAGNOSTIC. No PC: nada de Scanner Maintenance, firmware, Erase Parameter Blocks, nem mudar timer ou energia no WIDEsystem.
6. **Primário da fonte proibido** (cerca de 400 V). Meça só o secundário, com o terra num GND confirmado. Para abrir a fonte: tomada fora, esperar 5 min, descarregar com 10 kΩ 5 W e confirmar 0 V. Osciloscópio USB põe o terra do PC na ponta: use notebook na bateria. Use um instrumento por vez (osciloscópio sem o Mac ligado).
7. **Partidas pela tomada.** O reencaixe do J18 com tensão estraga o contato (Molex; rel. 12 e 24). Use só quando o teste pedir, contando cada vez.
8. Fotografe antes de mexer. Apague o número de série de qualquer log ou dump antes de compartilhar.

**Conflitos entre fontes (resolvidos aqui):**
- O rel. 15 lista `show lm` e `adjmethod` como "só leitura". **Não são.** Vale a lista branca: `show lm` conversa com a placa LM e `adjmethod` grava.
- A troca dos cabos J13↔J14 está no roteiro (Bloco 4), mas o rel. 15 adverte que a correção pode gravar um perfil. **Fica para depois do backup.**
- Mac do teste: **iMac branco** (confirmado pelo Rafael em 6/dez). Os iMacs brancos Intel têm EFI de 32 bits: o Linux tem de ser i386, ou dar boot em modo legado pelo Boot Camp (tecla Option).
- No macOS, a falta de login SBP-2 é o esperado (F, rel. 34). O "passo 0" do `kit-xp-imac.md` está desatualizado.

---

## A. Partida difícil

Pontos de partida:
- Numa partida falha, +5 = 4,95 V. A ATX parte sempre, mesmo com +5 = 4,65 V e +3 = 3,16 V (F, registro de testes, linhas 2 e 3). Então não é um limiar de tensão (D).
- No teste com a ATX, os plugues VH originais do chicote foram alimentados por pinos de jumper (F, foto 7a04b9bd, rel. 12). Logo, o lado do J18 era o mesmo nos dois casos. O contato do J18 pesa menos; o contato do CN2/CN3 da PPQ continua suspeito (D). **Confirmado pelo Rafael em 6/dez (T1): a ATX alimentou os plugues originais do chicote.** Com o mesmo J18, a ATX parte sempre e a PPQ não: a causa fica na PPQ (subida ou CN2/CN3) ou na reação da placa à subida dela, não no J18 (D).

| Nó | Teste | Resultado → o que significa | Próximo passo | Custo · tempo · risco |
|---|---|---|---|---|
| **A1** | Numa partida falha, sem tocar em nada: olhar o LED Power e apertar a tecla Power. Filmar painel e SUC a 60 qps com som. Ouvir a PPQ com um tubo plástico (rel. 24 T0, 71, 74) | LED vermelho e o scanner liga pela tecla → desligamento por software (H9, D) · Tique-taque → a fonte tenta partir e desiste → primário da PPQ (rel. 07, etapa 2) · Silêncio e LED apagado → fonte estável, placa não parte | H9: anotar e parar. Tique: ir à A8 e ao rel. 07. Silêncio: A2 | 0 · 15 min · 0 |
| **A2** | Desligado, J18 fora: lupa no J18 e no CN2/CN3. Resistência de cada trilho até GND. Elemento entre 5V_CAM e +5 (ohm e diodo, nos dois sentidos). Pinos 109/121/127 da CPU até +5/+3. Pino 110 até IC57, IC4 e passivos próximos, para achar quem gera o RESET e um ponto seguro para medir (rel. 23 §3.3–3.4, rel. 12 matriz) | Curto → parar e investigar · Pino 110 ligado direto a uma perna do IC57 ou do IC4 → o RESET vem de um CI (o supervisor externo do rel. 48 sai da lista) · Ligado só a R/C → rede RC (o supervisor do rel. 48 é possível) | A3 | 0 · 40 min · 0. Nunca encostar a ponta no pino da CPU (passo de 0,635 mm): use um passivo. A dúvida 110 × 109 é real (F, roteiro) |
| **A3** | T2: tempo desligado de 5 s, 1 min e 10 min antes de religar (5 partidas cada). T3: J18 fora, fonte ligada, medir +3 e +5 nos laços. Repetir algumas partidas **sem o cabo FireWire** (rel. 24, rel. 58) | Falha só com 5 s → carga residual (H5, provável que não) · +3/+5 acima de ~0,5 V com o J18 fora → a placa recebe alimentação por outro cabo (H4) · Melhora sem o cabo FireWire → realimentação pelo cabo | A4 | 0 · 30 min · B (T3 é medida com tensão, só no secundário) |
| **A4** | **Pino 110 com multímetro** numa partida boa e numa ruim (rel. 23 §3.4 itens 5–7) | Boa ~0 V (normal) · Ruim **~5 V** → CPU presa em reset: culpa do gerador de reset ou de um trilho que ele vigia · Ruim **~0 V** → reset liberado e CPU travada: rampa, memória ou boot | ~5 V: A6, com foco no RESET. ~0 V: A6, com foco nos trilhos | 0 · 15 min · B. **O teste mais valioso do dia** |
| **A5** | Console, fase A (se o cabo RS-232 já chegou): gravar a partida boa e a ruim desde a tomada (`research/j12-console/03`) | Ruim **muda** → travou antes da tarefa `err`: reset, CPU ou flash · Ruim com texto → a CPU rodou; ver a última linha · `Switches: KBD` diferente de 1Bh → regra 0.1 | Mudo: A6. Com texto: ramo B2 | 0 · 30 min · 0 (só escuta) |
| **A6** | Osciloscópio (se chegou): T4 = RESET + 5V_CAM; T5 = 5V_CAM + +3, depois +5 + +3; T6 = as mesmas capturas com a ATX. Meta mínima: 5 boas e 5 ruins, mesmo ajuste (rel. 20 e 24) | RESET curto ou ausente só nas ruins → reset sensível à subida (H1) · Degrau ou recuo na rampa → H2 · +3 acima do +5 no início → ordem de subida (H4) · Rampas e RESET iguais nas boas e ruins → contato (H7) ou coincidência | H1, H2 e H4: A9 (relé). H7: A8 | 0 (aparelho a caminho) · 60–90 min · B |
| **A7** | Bancada por etapas, placa no lugar, PPQ original: soltar J13–J16, depois a LME, depois a IMDB; 10 partidas por etapa. **Painel SKD sempre ligado** (rel. 69) | A falha some numa etapa → a última carga retirada está envolvida (corrente de partida, alimentação reversa ou contato) · Falha com só SUC + painel + cartão → o problema é a SUC ou a PPQ | Tirar a SUC para medir o verso só no segundo caso. Usar primeiro a SUC **reserva** | 0 · 60 min · B. Sem a IMDB aparecem 60-29/60-32 e o laço de falha: é o esperado (F, rel. 58) |
| **A8** | T9: queda em mV por pino de CN2/CN3 e do J18, com a placa rodando. Lupa nas soldas do CN2/CN3 (boletim Contex FSF/TSB/002). Mexer no chicote com o scanner ligado (rel. 13 e 24) | Centenas de mV num pino, anel de trinca ou reinício ao mexer → contato (H7) | Refazer as soldas do CN2/CN3 e crimpar terminais novos (vale fazer de qualquer forma) | 0 · 20 min · B |
| **A9** | *(compra)* T7: carga de teste de 2,5 Ω/25 W no 5,3 V e 56 Ω no 12 V; 20 partidas com e 20 sem (rel. 24, rel. 07 §0.2) | Passa a partir sempre com a carga → carga mínima (H3): deixar a carga fixa | Não resolveu: T8 | ~R$ 30–40 · 1 h · B (esquenta) |
| **A10** | *(compra)* T8: relé de partida atrasada (~2 s) entre a PPQ e o J18, numa extensão Mini-Fit, com a carga do T7 do lado da fonte. Versão B (MOSFET) dá rampa limpa e ajustável (rel. 24, 43) | 20/20 → a causa é a forma ou a ordem da subida: deixar como correção provisória · Melhora sem chegar a 20/20 → religamento automático com ESP32 (rel. 47) · Sem efeito → H7 ou H9 | Definitivo: ATX + módulos (~R$ 120, `solucao-barata-fonte.md`) ou psu-v2 | R$ 110–190 · 2–3 h · M (pinagem do J18 NV: confirmar antes) |

---

## B. Código 10

Pontos de partida:
- Código 10 em 3 PCs, 2 placas IMDB, 2 portas e 2 cabos, também em modo boot (F, registro, linha 10). Também no PC original da HP com Windows 2000 e placa VIA (F, rel. 31 e 37).
- O iMac com FireWire TI lista o scanner (F, registro, linha 15).
- O painel mostra Diagnostic + 2 piscadas (F, registro, linha 6). Um erro "travado" põe o firmware no laço `ini system failed to initialize`. Nesse estado o scanner aceita LOGIN, INQUIRY e TEST UNIT READY, e os outros comandos voltam com erro de hardware (CHECK CONDITION, chave 4) (F, rel. 14).
- O chip VIA é suspeito fraco: não há errata nem relato que o condene para SBP-2 (F/D, rel. 27).

| Nó | Teste | Resultado → o que significa | Próximo passo | Custo · tempo · risco |
|---|---|---|---|---|
| **B1** | O vídeo da A1: qual LED pisca, **Ready ou Wait**, e quantas vezes | Ready 2x → placa de câmera (40-xx, travado → laço, F rel. 14) · Wait 2x → 30-141, perfil de luz (se trava o boot: NV) | B2 | 0 · 5 min · 0 |
| **B2** | Console com o cabo FireWire ligado. Fase A: procurar `ini system failed`, `pss FATAL_ERROR`, `CBs missing`, linhas `ERROR`, `Setting old errors:`, 60-85, `IMDB board with IEEE1394 present`, `pfi1 bus reset` (campo "error code"), `pfi1 SBP LOGIN`, `auto bus reset` a cada ~20 s. Fase B: `who are you`, `show errors`, `show scsi status` (sem cabo, com cabo, depois do Código 10), `show status`, `show saferam`, `show pmb`, `show trace` (rel. 14, 56, 59) | Laço + erro → **tratar o erro primeiro**: o Código 10 é provavelmente consequência (D) · `pss CONTINUE: INITIALIZING->WARMING_UP` sem erro → boot normal, o Código 10 tem outra causa · Login buscado sem leitura do EUI-64, ou "error code" diferente de 0 → interrupção da IMDB/J21 (H1/H2, rel. 33) | Erro: identificar (câmera, LM, cartão) com `analysis/pt-BR-raw/erros.md`. Boot normal: B3 e B4 | 0 (com o cabo) · 45 min · 0 |
| **B3** | macOS, Bloco 5 do roteiro: `system_profiler` e os `ioreg`; rodar o `ioreg` 3 vezes, com 10 s entre elas | Nada aparece → hardware (cabo, PHY, IMDB) · Valores certos (0x0008C3, 0x609E, 0x010483, 0x0104D8) → ROM boa · Some e volta a cada ~20 s → laço de reset do firmware confirmado | B4 | 0 · 30 min · 0 |
| **B4** | Linux em pendrive no mesmo Mac: `dmesg`, `xxd` da `config_rom` (CRCs do rel. 35), `sg_inq`, `sg_turs`, `sg_requests`, junto com o console gravando (roteiro, Bloco 6) | `logged in` + `sg_requests` com **sense key 4** → o scanner está travado em erro: confirma H4, o Código 10 vem dele · Login ok e sense limpo → **scanner bom, o problema é o Windows** · `ORB reply timed out` 5x / `failed to login` → o scanner não responde (estado ou IMDB) · `failed to reconnect` → janela de 1 s perdida (rel. 34) · Não enumera → hardware | H4: voltar ao erro (B2). Scanner bom: B5/B6. Hardware: TPBIAS, segunda IMDB, J21 (rel. 39) | 0 · 45 min · 0 |
| **B5** | XP no iMac (Boot Camp), como Administrador. **Antes de qualquer driver:** IDs de hardware (esperado `SBP2\CONTEX__&HP_815MFP_______&CMDSETID104D8`) e o código sem driver. Ligar o log do setupapi; `devcon stack`; Visualizador de Eventos, fonte `sbp2port`. Um só pacote: WIDEsystem 3.9.1 (.zip). Abrir o programa menos de 20 s depois do scanner aparecer (rel. 34, 35, 36, `kit-xp-imac.md`) | Código 28 sem driver → normal · **Código 10 sem pacote nenhum** → a falha está no login, nenhum INF resolve · `SCANNER_BOOT` no ID → modo boot · Evento 9 do `sbp2port` → tempo esgotado · Funciona → **SCANdump na hora** (primeiro backup real), 2 cópias | Funcionou: estação provisória. Falhou igual ao VIA: lado do scanner | 0 · 1–2 h · B |
| **B6** | PC VIA, só depois: Visualizador de Eventos (`sbp2port`). Se houver Windows 10: evento Kernel-PnP 411 / `pnputil /enum-devices /problem`. Latência PCI no BIOS (32 ou 64), outro slot, Linux no mesmo PC (rel. 27, 36) | `0xC00000B5` → tempo esgotado, lado do scanner · `0xC0000010` → driver ou comando · Linux loga nessa placa → o chip VIA está inocente | Só comprar placa TI se o scanner logar no Linux e falhar só no VIA | 0 · 1 h · 0 |

---

## C. Hawk-Eye G36 (bloco curto)

Mesmas regras: chave Scanner ID e DIP intocadas; não gravar o firmware 79; nada de Scanner Maintenance 2.1; nada de timer ou energia no WIDEsystem (rel. 16, 54).

| Nó | Teste | Resultado → o que significa | Custo · risco |
|---|---|---|---|
| C1 | Fotografar a etiqueta da "SMPS tipo 2", o borne TB2 e **qual conector** é reencaixado (rel. 24 T10) | Conector da fonte (TB2 ou entrada da SUF) → reset no +5 ou ordem de subida · Conector da LMF → +3. A fonte não é PPQ (F, rel. 16): causa comum na controladora plausível (D, rel. 49) | 0 · 0 |
| C2 | Na falha: LED Power | Vermelho → desligado por software (segurar a tecla Power) · Apagado → falha real · Todos acesos e parados → travou no Init | 0 · 0 |
| C3 | Linux em pendrive + cabo USB: `lsusb` na partida boa e na ruim | `0CEF:0050/0051` → firmware rodando · `0CEF:0000` → modo boot · **Nada** na ruim → a placa não rodou firmware: reset ou ordem das tensões (D, rel. 54) | 0 · 0 |
| C4 | Multímetro em boa e ruim: TB2 (5,3 / 12,5 / 24 V), LMF TP8 (3,3 V), SUF "+3", "+5", 5V_CAM. Osciloscópio: o mesmo par do 815mfp (+3 e 5V_CAM) | Comparar boa × ruim, como na A6 | 0 · B |
| C5 | XP + WIDEsystem 3.6.3 (.zip) por USB → **SCANdump primeiro** (2 cópias, sem publicar). Apagar os dumps velhos e gerar um novo | 30-141 (câmera B) no dump → artefato: o Hawk só tem câmera A (F, rel. 16) | 0 · B |

---

## Lista de compras mínima (semana de 7/dez, só lojas no Brasil)

| Item | Para quê | Preço visto | Quando |
|---|---|---|---|
| Cabo USB-RS232 com chip FTDI + DB9 fêmea com borne + jumpers Dupont (`compras-domingo.md`) | Console J12 (A5, B2, regra 0.1) | R$ 142–250 + R$ 27–32 + ~R$ 10 (Mercado Livre) | **Já**, se ainda não chegou |
| Resistor de 2,5 Ω ≥25 W (em dissipador) + 56 Ω 10 W | Carga do T7 (A9), também usada no T8 | R$ 30–40 (rel. 43) | Esta semana |
| Kit do relé atrasado: temporizador 12 V, relés 40 A com chicote, IRLB3034, passivos, extensão Mini-Fit 2x4 com terminal **Molex genuíno** do lado do J18 | T8 (A10) | R$ 110–190 (rel. 43; IRLB3034 preço NV) | **Só se** A4/A6 apontarem rampa ou reset |
| Opcional: clone Saleae 8 canais FX2 + garras; spray congelante + fita isolante preta | Captura longa, teste frio/calor (rel. 46, 68) | R$ 100–150; ~R$ 30–50 (NV) | Não é necessário para segunda |

## O que NÃO comprar agora

- Placa FireWire TI (R$ 520–550): só se o scanner logar no Linux (B4) e falhar só no VIA.
- Qualquer "cabo/adaptador USB↔FireWire" (não funciona com SBP-2) e o adaptador Thunderbolt da Apple (rel. 38).
- PPQ nova (R$ 2.056, Printertec), kit de recapeamento e FAN4803 (há falsificados) antes do osciloscópio (rel. 07, 08).
- Peças de câmera, correia, folha de calibração, Nextimage (rel. 15, 22).
- Câmera térmica: alugar só se a A8 não fechar (rel. 46). DSLogic, placa PCILynx ou nosy, placa SCSI sem a IMDA, Mac PowerPC, fonte de servidor (a ATX já basta), raio-X (risco para a flash) (rel. 33, 42, 32, 45, 70).
- Módulo MOSFET de Arduino (corta o negativo) e kit Mini-Fit genérico para o plugue do J18 (rel. 28, 47).

## Trazer de volta

Vídeos nomeados (`AAAAMMDD_tentNN_PPQ_falhou`), tabela boa/ruim com tensões e pino 110, logs `.log` e `.bin` do J12 (com `Switches: KBD`), `show pmb` e `show saferam` em texto com SHA-256, os `fw_*.txt` do Mac, o `dmesg` do Linux, a saída do `lsusb` do Hawk e as fotos (J18 frente e verso, CN2/CN3, etiqueta da fonte do Hawk).

## Fontes
Relatórios 01–74 e 76–79 desta pasta (75 e 80 não existiam). Os mais usados: 03, 07, 12, 13, 14, 15, 16, 20, 23, 24, 27, 33–36, 43, 47–49, 54, 56–59, 68, 69, 71, 74 e 79. Do repositório: `docs/pt-BR/hp815mfp-roteiro-de-bancada.md`, `hp815mfp-registro-de-testes.md`, `kit-xp-imac.md`, `compras-domingo.md`, `solucao-barata-fonte.md`, `research/j12-console/03-procedimento-de-bancada.md`, `tools/console/comandos_seguros.txt`, `backups/README.md`. E `PENDENTES.md`, cuja única pendência, a folha 6798G016 = 6779G014, já estava resolvida e não afeta segunda.
