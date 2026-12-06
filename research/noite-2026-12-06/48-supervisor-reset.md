# 48 — Supervisor de reset externo na SUCF01, somado ao RESET por diodo (sem cortar trilha)

Noite de 5→6/dez/2026. Só leitura e pesquisa. Nada foi medido nem montado.
Base: relatórios 20, 23 e 24 desta pasta; `analysis/links/05-boot-flash-reset-serial.md` (seções 2.4, 4 e 5); `design/psu-v2/06-sequencing-reset-protection.md` (seção 4.4, saída J_RST). Não repito o que eles já explicam: cito.

## Resumo

1. A ideia funciona **só** se o que hoje aciona o pino 110 for fraco (rede RC ou resistor). Se for uma saída de CI (IC57, CPLD IC4), o diodo vai brigar com essa saída. Aí é preciso injetar o sinal antes dela (na entrada MR do supervisor, se houver) ou desistir e usar o relé de partida atrasada (relatório 24, T8).
2. O RESET do 386EX é ativo em **alto**. O diodo só consegue **acrescentar ou alongar** o reset, nunca soltá-lo. Se numa partida ruim o pino 110 estiver **preso em alto**, a modificação não ajuda.
3. Peças: supervisor ativo em alto com saída push-pull (MAX810**M**, 4,38 V, ou MCP101-450), diodo **Schottky** (BAT85 ou BAT54, nunca 1N4148), capacitor de 100 nF e um jumper em série para ligar e desligar. Custo na faixa de R$ 10–30 (preço NÃO VERIFICADO).
4. Ponto de solda: nunca no pino da CPU (passo de 0,635 mm). Use o pad de um resistor da mesma rede, achado por continuidade com a placa desligada. Desfazer = tirar o jumper (na hora) ou dessoldar um fio.
5. Ordem: primeiro medir (relatório 23 §3.4 e T4 do relatório 24). Só fazer esta modificação se a captura mostrar reset curto, ausente ou trepidando numa partida ruim, com os trilhos bons.

---

## Achados

### A. Requisitos elétricos do pino RESET

| Afirmação | Rótulo | Fonte |
|---|---|---|
| RESET do 386EX é o pino 110, ativo em alto, entrada Schmitt, sem filtro de ruído, mínimo de 16 ciclos de CLK2 | FATO | `analysis/links/05` §2 (Manual 6.4.1); relatório 24 B2 |
| Há divergência 110 x 109 entre a tabela e uma figura. Tem de ser confirmado por continuidade | FATO | relatório 20, linha "Número do pino" |
| Nível alto válido no RESET: **VCC − 0,8 V** (4,2 V com 5,0 V). Nenhum pino pode passar de **VCC + 0,5 V** | FATO | relatório 24 B2 (datasheet Intel, cópia Rochester) |
| O firmware não liga watchdog e reinicia a CPU só pelo bit da porta 92h (por dentro), nunca pelo pino 110 | FATO | `analysis/links/05` §1.5 e §2.4 |
| Logo, segurar o pino 110 por mais tempo na partida não atrapalha nenhum reset feito por software | DEDUÇÃO | - |
| Gerador do reset: desconhecido. IC57 fica do lado oposto da CPU. Em frente ao pino 110 ficam o CPLD IC4 e uma fila de passivos (10 kΩ, rede de 4,7 kΩ, 1 kΩ, capacitores, 220 Ω) | FATO (fotos) | relatório 23 §1.3 |

### B. Supervisor escolhido

| Afirmação | Rótulo | Fonte |
|---|---|---|
| MAX810: saída push-pull, RESET ativo em **alto**. Fica alto enquanto VCC está abaixo do limiar e por pelo menos 140 ms depois | FATO | datasheet MAX803/809/810 (link em Fontes) |
| Limiares típicos do MAX810: L 4,63 V; **M 4,38 V**; T 3,08 V; S 2,93 V; R 2,63 V | FATO | idem |
| Tempo de reset: mín. 140 ms, típ. 240 ms, máx. 560 ms (SOT-23, −40 a 85 °C) | FATO | idem |
| SOT-23-3: pino 1 GND, pino 2 RESET, pino 3 VCC. Saída correta até VCC = 1 V | FATO | idem |
| Ignora quedas rápidas: 100 mV abaixo do limiar por até 20 µs não reseta (versões L/M). Recomenda 100 nF junto ao VCC | FATO | idem |
| O datasheet **não** dá o VOH do MAX810 acima do limiar. Só 0,8 × VCC com 150 µA, abaixo do limiar | FATO (ausência) | idem |
| MCP101 (Microchip): push-pull, ativo em alto, opções de 2,7 a 4,85 V pelo sufixo (-450, -475...), reset típico de 350 ms; TO-92 (sufixos DI/HI) ou SOT-23-3 | FATO (resumo de catálogo; pinagem e VOH não lidos) | radiolocman, listagem MCP101 |
| TL7705 (DIP-8, mais fácil de achar em loja física): saída em coletor aberto. Precisa de resistor de pull-up do lado do módulo | FATO (tipo de saída); pinagem e tempos NÃO VERIFICADOS | Digi-Key, TL7705AIP |

**Por que o limiar de 4,38 V (versão M) e não 4,63 V (L)** — DEDUÇÃO, com números medidos no `docs/pt-BR/hp815mfp-registro-de-testes.md`:
- Com a PPQ, o +5 fica em 4,95–5,03 V. Com a ATX, mediu-se **4,65 V**. Um supervisor de 4,63 V ficaria colado no limiar com a ATX e poderia segurar a CPU em reset para sempre.
- 4,38 V dá 0,27 V de folga com a ATX e ainda segura o reset durante toda a rampa de 50 ms da PPQ, mais 140–560 ms depois.

### C. Por que o diodo tem de ser Schottky (DEDUÇÃO, com os números do item A)

| Diodo | Queda típica com corrente baixa | RESET com +5 = 5,0 V | Exigido (VCC − 0,8) | Folga |
|---|---|---|---|---|
| Schottky (BAT85, BAT54) | ~0,25–0,35 V (NÃO VERIFICADO aqui; conferir o datasheet do diodo comprado) | ~4,7 V | 4,2 V | ~0,5 V |
| Silício (1N4148) | ~0,6–0,7 V | ~4,35 V | 4,2 V | ~0,15 V: **não usar** |

A folga do Schottky não depende do valor do +5, porque o supervisor é alimentado pelo mesmo +5 da CPU. Pela mesma razão, o sinal nunca passa de VCC + 0,5 V.

### D. Quando o "diodo no pino 110" funciona e quando não

A saída do supervisor vai ao ânodo do diodo; o cátodo vai à rede do RESET. Quando o supervisor está em alto, ele empurra o RESET para alto. Quando está em baixo, o diodo bloqueia e a rede volta a obedecer ao circuito original.

| O que aciona o pino 110 hoje | Diodo no pino 110? | Por quê (DEDUÇÃO) | O que fazer |
|---|---|---|---|
| **Rede RC ou resistor para o terra** (sem CI) | **Sim** | O resistor da placa só puxa para baixo; o supervisor vence e segura alto | Montar como na seção E |
| Supervisor da placa (IC57?) com saída push-pull | **Não** | Na janela em que o nosso quer alto e o da placa já está em baixo, as duas saídas brigam. Nível indefinido num pino sem filtro | Se o CI tiver entrada **MR** (a família TPS382x tem; relatório 23 §1.3), puxar o MR para baixo com um supervisor ativo em **baixo** (MAX809), por diodo com cátodo do lado do MAX809. O reset da placa inteira obedece |
| Saída do CPLD IC4 | **Não** | Mesma briga | Seguir a entrada de reset do CPLD (outro RC ou supervisor) e aplicar a linha 1 ou 2 lá. Se não achar: relé de partida atrasada |
| Pino 110 **preso em alto** na partida ruim | Inútil | O diodo só acrescenta reset | O defeito é o gerador ou um trilho que ele vigia; outro caminho |

A saída J_RST da fonte nova (psu-v2) traz o mesmo aviso: não ligar nada direto no pino 110 enquanto houver um driver push-pull na placa (`design/psu-v2/06` §4.4, aviso 1). Este relatório chega à mesma regra.

**Alternativa ainda menor, só para o caso RC — IDEIA:** soldar um capacitor maior por cima do capacitor original. Pela fórmula do relatório 24 (H1), com τ = 200 ms e rampa de 50 ms o pico do RESET dá 5 × 4 × (1 − e^−0,25) ≈ 4,42 V, quase no limite de 4,2 V. Fica pior que o supervisor e não reage a quedas curtas. Só como plano C.

### E. Circuito proposto (DEDUÇÃO a partir dos FATOS acima)

```
 +5 (laço +5, mesmo trilho da CPU) ──┬───────────── VCC (pino 3) MAX810M
                                     └─ 100 nF ─┐
 GND5 (pad grande) ─────────────────────────────┴── GND (pino 1)
                                                 RESET (pino 2) ── jumper J ── fio 30 AWG (≤ 10 cm) ──► ânodo BAT85
                                                                                      cátodo ──► pad da rede do pino 110
```

- **Diodo na ponta da placa**, encostado no pad. Com o supervisor em baixo, o diodo isola o fio e ele não vira antena num pino sem filtro (DEDUÇÃO).
- **Jumper em série**: tirar o jumper desliga a modificação sem solda. Isso permite o teste A/B (seção H).
- **Alimentar do +5, não do 5V_CAM.** O +5 é o trilho que a CPU usa (confirmar: relatório 23 §3.4 item 1). Assim o nível alto acompanha o VCC da CPU.
- Com MCP101 em TO-92 o módulo fica numa plaquinha perfurada, sem SMD. Com MAX810 (SOT-23) usar uma plaquinha adaptadora SOT-23→DIP.
- Com TL7705 (coletor aberto): pull-up de 10 kΩ do pino RESET para o +5, do lado do módulo, antes do jumper. Pinagem e capacitor de tempo: conferir o datasheet TI (NÃO VERIFICADO aqui).

**Teste do módulo na bancada, antes de tocar no scanner** (DEDUÇÃO; cobre o VOH que o datasheet não dá):
1. Alimente o módulo com uma fonte ajustável em ~4,2 V (abaixo do limiar). A saída fica em alto o tempo todo.
2. Ponha 10 kΩ do cátodo do diodo para o terra (simula um pull-down forte da placa).
3. Meça o cátodo: tem de dar **≥ VCC − 0,5 V** (≥ 3,7 V com 4,2 V). Se der menos, troque o supervisor ou o diodo.
4. Suba para 5,0 V: a saída tem de cair para ~0 V depois de 140–560 ms (osciloscópio, ou LED + resistor de 1 kΩ para ver).

### F. Como achar o ponto de solda seguro

Regras: scanner **fora da tomada**, J18 fora, pulseira antiestática. A CPU tem passo de 0,635 mm e o pino 110 fica entre o 109 (VCC) e o 111 (`analysis/links/05` §5.1). Com a placa desligada, encostar a ponta no pino não tem risco elétrico; o risco é só mecânico.

| # | Passo | Resultado esperado | O que conclui |
|---|---|---|---|
| 1 | Conferir a orientação da CPU: pinos 109/121/127 ↔ laço +5; 100/116/130 ↔ GND5 (relatório 23 §3.4 itens 1-2) | ~0 Ω | Numeração certa. Só então confiar em "110" |
| 2 | Ponta de agulha no pino 110; a outra ponta passeia pelos pads da fila de passivos entre a CPU e o IC4, pelas pernas do IC57, IC12, IC73 e pelas vias próximas | Um ou mais pads com ~0 Ω | Candidatos a ponto de solda. Anote qual lado de cada resistor tem continuidade (o outro lado vai ao terra, ao +5 ou a um CI) |
| 3 | No pad escolhido: resistência para GND5 e para +5, nos dois sentidos | Valor fixo (1 kΩ–100 kΩ) para o terra = resistor de pull-down. Leitura que sobe devagar = capacitor na rede. Muito alta = só entradas/saídas de CI | Monta o quadro da seção D |
| 4 | Pad escolhido ↔ pinos 109 e 111 | **Aberto** | Garante que não é a rede vizinha |
| 5 | Ligado, partida boa: tensão no pad | ~0 V | É mesmo o RESET (o 109 daria ~5 V) |
| 6 | **Teste do 1 MΩ** (ligado, partida boa): resistor de 1 MΩ do +5 ao pad, já soldado antes de ligar; medir o pad em mV | ~0 mV = saída de CI forte (diodo no 110 **não** serve). Dezenas de mV = resistor de pull-down: V ≈ 5 × Rpd / (Rpd + 1 MΩ) (10 kΩ → ~50 mV; 100 kΩ → ~450 mV) | Diferencia "RC" de "CI" sem saber o nome do CI. Com 1 MΩ o pad não sobe a ponto de resetar a CPU (DEDUÇÃO; limiar do RESET ≥ 4,2 V) |
| 7 | Partida ruim (painel apagado): tensão no pad | ~5 V = preso em reset: **não fazer a modificação**. ~0 V = reset solto: a modificação pode ajudar, se a captura mostrar pulso curto (relatório 20, linhas 1-2) | Decide se vale a pena |

Ponto preferido: a ponta de um resistor SMD que esteja na rede do pino 110 (por exemplo, o próprio pull-down). Evitar raspar máscara de vias. Evitar perna de CI, salvo se não houver outra opção.

Fixação: uma gota de solda com fluxo, ponta fina, ~320 °C, menos de 3 s. Fio wire-wrap 30 AWG preso com fita Kapton a cada 2–3 cm. Módulo preso com fita dupla face ou cola quente numa área livre, longe do X1 (50 MHz), do IC4 e do IC76 (que esquenta). Nada de epóxi ou cola instantânea.

### G. Como desfazer

1. **Na hora:** tirar o jumper. A placa volta ao circuito original, menos a capacitância do diodo (poucos pF; DEDUÇÃO).
2. **De vez:** encostar o ferro com fluxo no pad, puxar o fio; malha dessoldadora para o excesso; limpar com álcool isopropílico. Soltar o módulo e os fios do +5 e do GND5 do mesmo jeito.
3. Fotografar antes e depois, para registro no repositório.

### H. Como provar que funcionou

- 20 partidas pela tomada **com** jumper e 20 **sem**, alternando em blocos de 5. Mesma fonte, mesmo tempo desligado (relatório 24, T2). Anotar quantas partem.
- Com osciloscópio: RESET deve descer uma vez só, 140–560 ms depois de o +5 passar de 4,38 V (relatório 20, linhas 1-2).
- Comparar com o relé de partida atrasada (T8). Se os dois resolverem, o relé não exige solda e pode ser preferido. Se só o supervisor resolver, a placa tem um gerador de reset fraco (H1 do relatório 24 confirmada).

### I. Riscos e limites (DEDUÇÃO)

- Pegar o pino errado (109 x 110): o passo 5 da seção F evita.
- Ligar no pino 110 com um driver forte: resultado indefinido. O teste do 1 MΩ evita.
- Se o RESET da placa também vai a outros CIs (CPLD, IMDB pelo J21), eles também ficam mais tempo em reset. Isso é bom. Se esses CIs têm um reset próprio, ele **não** é alongado. A modificação não corrige, por exemplo, uma flash fora do modo de leitura (`analysis/links/05` §3, item 3: o RESET# da flash é outra rede, ativo em baixo).
- Não resolve H2 (CPLD não volátil com rampa ruim), H3 (carga mínima), H7 (contato) do relatório 24. Ajuda em H1. Em H4 pode ajudar em parte: dá um reset limpo depois que os dois trilhos estão bons.
- A borda de soltura vem do pull-down original. Se a rede for RC, a borda continua tão lenta quanto era antes; não piora.

### J. Onde comprar (NÃO VERIFICADO)

Não achei anúncio confirmado de MAX810, MCP101 ou TL7705 em loja brasileira numa busca curta. Sugestões:
- Lojas físicas da Rua Santa Ifigênia (São Paulo): pedir por "supervisor de reset MAX810M ou MCP101-450, ativo em alto". Aceitar equivalentes ativos em alto e push-pull com limiar de 4,3–4,4 V.
- Mercado Livre, vendedores de componentes (ex.: Santa Efigênia Componentes, Achei Componentes, Titronix, IMCB): buscar "MAX810", "MCP101", "TL7705", "BAT85", "placa adaptadora SOT23".
- Diodo BAT85/BAT43, capacitor de 100 nF, barra de pinos com jumper, placa perfurada, fio wire-wrap 30 AWG, fita Kapton, fluxo e malha: itens comuns em qualquer loja de eletrônica do Brasil.

---

## O que isso muda para a CAMP

1. **Não comprar nem soldar ainda.** Antes, fazer os passos 1-7 da seção F junto com o relatório 23 §3.4. O passo 6 (resistor de 1 MΩ) e o passo 7 (pino 110 numa partida ruim) dizem se esta modificação faz sentido.
2. **Se der "RC" e "reset solto na partida ruim":** comprar MAX810M ou MCP101-450, BAT85, 100 nF e jumper (~R$ 10–30). Testar o módulo na bancada (seção E) e montar com jumper.
3. **Se der "CI forte":** marcar o IC57 com foto macro (relatório 23 §4, item 4). Se for supervisor com MR, a versão "MAX809 no MR" resolve sem cortar trilha. Senão, ficar com o relé de partida atrasada (temas 24/T8 e 43).
4. **Se der "preso em alto":** esquecer esta modificação. O problema está no gerador de reset ou num trilho que ele vigia.
5. **Fazer sempre o A/B com o jumper** (20 + 20 partidas) e registrar no `docs/pt-BR/hp815mfp-registro-de-testes.md`.
6. Para a psu-v2: nada muda. Se esta modificação for montada, a saída J_RST da fonte nova continua desnecessária (`design/psu-v2/06` §4.4, aviso 6).
7. No Hawk (SUF), a mesma lógica vale, mas os pontos são outros. Ver o tema 49.

---

## Fontes

Web:
- Datasheet MAX803/MAX809/MAX810 (limiares por sufixo, tempo de reset, pinagem SOT-23, imunidade a quedas, VOH): https://cdn.sparkfun.com/assets/e/e/e/f/e/MAX809_Datasheet.pdf
- Microchip MCP101, resumo de catálogo (push-pull ativo em alto, sufixos de limiar, 350 ms típ., TO-92/SOT-23): https://www.radiolocman.com/datasheet/data.html?di=455571
- TL7705AIP na Digi-Key (saída em coletor aberto, DIP-8): https://www.digikey.com/en/products/detail/texas-instruments/TL7705AIP/13443805
- Busca de lojas no Mercado Livre (sem anúncio confirmado das peças): https://www.mercadolivre.com.br/pagina/santaefigeniacomponentes ; https://www.mercadolivre.com.br/pagina/acheicomponentes8049

Arquivos locais:
- `/home/claude/agents/noite/20-osciloscopio-partida.md` (divergência 110/109, capturas do RESET)
- `/home/claude/agents/noite/23-sucf01-partida.md` (§1.3 vizinhança do pino 110, §3.4 medidas do reset)
- `/home/claude/agents/noite/24-teoria-partida.md` (B2 níveis do RESET, H1 fórmula do RC, T8 relé)
- `/home/claude/repo/analysis/links/05-boot-flash-reset-serial.md` (§2 reset, §2.4 watchdog, §4 candidatos, §5.1 passo dos pinos)
- `/home/claude/repo/design/psu-v2/06-sequencing-reset-protection.md` (§4.4 J_RST e avisos)
- `/home/claude/repo/docs/pt-BR/hp815mfp-registro-de-testes.md` (+5 medido com PPQ e ATX)
