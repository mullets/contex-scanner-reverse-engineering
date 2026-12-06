# 49 — Causa comum: SUC (815mfp) x SUF (Hawk-Eye G36)

Onda 2, madrugada de 6/dez/2026. Só leitura. Nada foi medido.
Base: relatórios 13, 16, 23, 24 e 48 (não repito o que eles já dizem). Fontes novas: guia técnico do Hawk FSH/TSG/001 (texto lido pelo Scribd) e manual FSG/MTM/001 (texto local).

## Resumo

1. **Nenhum dos dois manuais descreve o circuito de reset.** Não há esquema, supervisor, "power good" nem jumper. Pelos manuais, não dá para provar que o reset é o mesmo.
2. **Achado novo:** o guia do Hawk cobre três modelos. Os Hawk HA68A e HB68A usam placa **SUC** (SUCL e SUCN), da mesma família da SUCF01. Só o HC68A (o da CAMP) usa a SUF.
3. A SUC e a SUF têm, na borda da placa, a **mesma árvore de energia**: recebem 5,3 V e 12 V da fonte e 3,3 V de fora (PPQ no 815mfp; placa LMF no Hawk). Geram na própria placa o +5 (5,1 V) a partir do 5,3 V e o 1,8 V da APEX. Os pontos de teste têm os mesmos nomes e tolerâncias.
4. A seção da SUF no guia é **cópia** do texto da SUC (cita ATAC e placa MDA, que o Hawk não tem). Isso sugere que a SUF é derivada da SUC.
5. Conclusão: uma causa comum na controladora é **plausível**, mas não provada. A correção "do lado da placa" (relé de partida atrasada, supervisor externo) tem boa chance de servir aos dois. Primeiro é preciso medir o mesmo par de sinais nos dois.

---

## Achados

### A. Quem usa qual controladora

| Afirmação | Rótulo | Fonte |
|---|---|---|
| O guia FSH/TSG/001 (10/07/2006) cobre HA68A, HB68A e HC68A. Tabela 1.1: HA/HB usam SUC (seção 2.8); HC68A usa SUF (seção 2.9) | FATO | FSH/TSG/001 §1.1, §2.8, §2.9 (Scribd 272729363) |
| Marcações: HA68A = **SUCLdd**; HB68A = **SUCNdd**; HC68A = **SUFBdd** | FATO | FSH/TSG/001 §2.8.3 e §2.9.3 |
| A SUCL também aparece nos Chroma/Crystal XL 42 e Sx 25 | FATO | relatório 06 (FSG/MTM/002 §3.4) |
| O 815mfp usa a SUCF01 | FATO | REGRAS.md; fotos da placa |
| A SUC tem chaves SW1/SW2 de "controle de download" (compatibilidade de hardware). A seção da SUF **não** cita essas chaves | FATO (presença/ausência no texto) | FSH/TSG/001 §2.8.4; FSG/MTM/001 §3.7.5 |
| O firmware 6G_1094 do 815mfp já tem o HC68A na tabela de modelos, imprime "Hardware: SU%c..." e tem a mensagem "mml default to a SUC board" | FATO | `/home/claude/fw/out/fir_strings.txt` (offsets bbee3, bbf06); relatório 16 |
| O firmware trata SUC e SUF como variantes da mesma "SUx", com detecção por letra | DEDUÇÃO | strings acima |
| A SUF tem a mesma CPU 386EX | **NÃO VERIFICADO** (o guia não diz; é provável, pela mesma família de firmware) | — |

### B. Árvore de energia: igual na borda da placa

| Ponto de teste | SUC no 815mfp (FSG §3.7.1) | SUC no Hawk HA/HB (FSH §2.8.1) | SUF no Hawk HC (FSH §2.9.1) |
|---|---|---|---|
| 12V_CAM | 12 V +1/−0 | igual | igual |
| 5V_CAM | 5,3 V +0/−0,2 | igual | igual |
| +3 | 3,3 V ±0,1 | igual, "vem da LMF" | igual |
| +5 | 5,1 V +0,1/−0,2, "derivado do 5,3 V na SUC" | igual | igual, "derivado do 5,3 V na SUF" |
| APEX_SUP | 1,8 V ±0,1 | igual, "derivado do 3,3 V" | igual |
| APEX_PLL | 1,8 V ±0,05 | igual, "derivado do 3,3 V" | igual |

- **FATO**: a tabela acima vem dos dois manuais (FSG/MTM/001 §3.7.1; FSH/TSG/001 §2.8.1 e §2.9.1).
- **FATO**: o texto da SUF diz que o 12V_CAM e o 5V_CAM também alimentam o "motor de elevação (ATAC)" e a "placa MDA (ATAC)". A MDA só existe no Magnum XL 54 (FSG §3.14). É o mesmo texto da SUC no FSG.
- **DEDUÇÃO**: a Contex copiou a seção da SUC para a SUF. Indício de projeto derivado, não prova de circuito igual.
- **FATO novo para o relatório 23**: o guia do Hawk diz que, na SUC, o APEX_SUP e o APEX_PLL são **derivados do 3,3 V**. O relatório 23 deixou aberta a entrada do IC76 (MIC29302).
- **DEDUÇÃO**: na SUCF01, o IC76 provavelmente também é alimentado pelo +3. Confirmar com continuidade do pino 2 do IC76 ao laço "+3".
- **FATO**: o painel (SKDA no 815mfp, SKDH no Hawk) tem um **microcontrolador próprio** ("keyboard controller"), tecla Power e regulador próprio de 3,3 V. FSG §3.10 (Fig. 3-15).

### C. O que os manuais NÃO dizem

- **FATO**: nenhum dos dois traz esquema, gerador de reset, supervisor de tensão nem sinal de "power good". Os dois dizem "sem jumpers" e "sem ajustes" na controladora, e que os três LEDs dela são só para depuração.
- **FATO**: o único "circuito que só se rearma tirando a energia" descrito no FSG é o da placa MDA (ATAC, só Magnum XL 54). Não se aplica ao 815mfp nem ao Hawk. FSG §3.15, nota 2.
- **NÃO VERIFICADO**: as figuras de layout da SUC do Hawk (Fig. 2-6) e da SUF (Fig. 2-7). O proxy bloqueou as imagens do Scribd. Elas mostrariam só os pontos de teste, mas talvez revelem a posição de componentes para comparar com as fotos da SUCF01.

### D. O que é comum e o que não é

| Elemento | Comum? | Rótulo |
|---|---|---|
| Firmware 6G, sem watchdog | Sim (mesma família; watchdog só verificado no 815mfp) | FATO no 815mfp / DEDUÇÃO no Hawk |
| +5 da CPU feito na placa a partir do 5,3 V | Sim | FATO (manuais) |
| 3,3 V vindo de **fora** da controladora | Sim (PPQ x LMF) | FATO |
| 1,8 V da APEX feito na placa a partir do 3,3 V | Sim | FATO no Hawk-SUC; DEDUÇÃO na SUCF01 e na SUF |
| Microcontrolador do painel + soft power | Sim | FATO (manuais; relatório 16) |
| Fonte | Não (PPQ-1003D x "SMPS tipo 2") | FATO |
| Origem do 3,3 V | Não (mesma fonte x outra placa) | FATO |

**DEDUÇÕES:**

1. Os dois scanners têm, na entrada da controladora, **dois trilhos independentes** (+3 e 5,3 V), sem sequência garantida, e um +5 gerado depois. Se o reset da CPU olhar só um deles (ou for uma rede RC no +5), uma subida lenta ou fora de ordem do outro pode deixar a CPU ou a APEX travadas. Isso vale para as duas placas. Reforça as hipóteses H1 e H4 do relatório 24.
2. No Hawk, o 3,3 V e o 5,3 V vêm de fontes físicas diferentes. A ordem fica ainda mais aleatória. Bate com o Hawk ter o mesmo sintoma com outra fonte.
3. **IDEIA**: o microcontrolador do painel também tem reset próprio e decide o soft power. Se ele subir mal, o scanner fica "desligado por software" (LED Power vermelho ou apagado), mesmo com a controladora boa. Também seria comum aos dois. Teste barato: anotar o LED Power e tentar segurar a tecla Power numa partida ruim, antes de reencaixar o conector.

---

## O que isso muda para a CAMP

1. **Mesmo teste nos dois, mesmos pontos.** Com o osciloscópio, na partida a frio: canal 1 no laço "+3", canal 2 no laço "+5" (ou 5V_CAM). Os laços têm os mesmos nomes na SUCF01 e na SUFB. Comparar partida boa x ruim. Custo zero além do osciloscópio.
2. **No Hawk, primeiro descobrir qual conector "conserta"** (relatório 24, T10). Se for o da fonte (TB2 ou entrada de 5,3 V na SUF), o 3,3 V da LMF já estava lá: aponta para o reset no +5 ou para a ordem 3,3-antes-de-5. Se for o da LMF, aponta para o +3.
3. **Uma correção para os dois**: se as capturas mostrarem o mesmo padrão, o relé de partida atrasada (relatório 43) que corta e liga **juntos** o 5,3 V e o 3,3 V na entrada da controladora serve para os dois. No Hawk, ele precisa pegar o 5,3 V da SMPS **e** o 3,3 V que vem da LMF. Preparar o kit com dois contatos.
4. **Supervisor externo (relatório 48)**: só se o ponto de reset for achado nas duas placas. A SUF é outra placa; os pontos de solda serão outros. Fotografar a SUFB dos dois lados, em alta resolução, ao redor da CPU.
5. **Continuidade de 2 minutos na SUCF01**: pino 2 do IC76 → laço "+3". Se bater, o 1,8 V da APEX depende só do 3,3 V externo. Aí um +3 lento atrasa a APEX, e o firmware pode dar erro de FPGA (50-7x/50-80). Vale procurar esses códigos no console numa partida ruim.
6. **Numa partida ruim, antes de reencaixar**: olhar o LED Power e segurar a tecla Power por alguns segundos. Se acordar, o problema é de soft power/painel, não de reset da controladora.
7. **Placa doadora**: SUCL e SUCN (Hawk HA/HB, Chroma/Crystal XL 42, Sx 25) são da família da SUCF01. Ao procurar placas usadas (relatório 41), essas variantes servem para **comparar componentes** de reset por foto. Não troque placa entre modelos: as chaves SW1/SW2 e a letra da SUx são conferidas pelo firmware ("SU board type is wrong").

---

## Fontes

- Contex FSH/TSG/001 rev. 1.0 (10/07/2006), guia técnico HA68A/HB68A/HC68A, §1.1, §2.3, §2.4, §2.8, §2.9: https://www.scribd.com/document/272729363/FSHTSG1-1-0-contex-scanner-sm (texto lido; figuras bloqueadas pelo proxy)
- Contex FSG/MTM/001 (11/05/2006), §3.7 (SUC), §3.10 (SKD, Fig. 3-15), §3.14–3.15 (MDA): texto local `/home/claude/agents/placa/man.txt` (arquivo do fabricante, não publicar); cópia pública: https://www.scribd.com/document/252620203/FSG-TSM-001-2-4
- Firmware 6G_1094, strings (só leitura, não publicar): `/home/claude/fw/out/fir_strings.txt`
- Relatórios desta pasta: 06 (famílias de placa), 13, 16 (Hawk), 23 (SUCF01, IC76), 24 (teoria da partida, T10), 43 (relé), 48 (supervisor)
- `/home/claude/repo/analysis/links/05-boot-flash-reset-serial.md` (sem watchdog; RESET ativo em alto)
