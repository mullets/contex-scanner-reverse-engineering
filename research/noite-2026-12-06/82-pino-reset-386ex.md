# 82 - Pino de RESET do 386EX (PQFP-132): qual número vale

Data: 6/dez/2026. Só datasheet e manual. **Nada foi medido na placa.**

## Resumo

1. **Vale a Tabela 1: RESET = 110, CLK2 = 115.** Vizinhos: 109 = VCC, 116 = VSS. Conferi na **imagem** da Figura 2 e da Tabela 1 do datasheet Intel 272420-007 (p. 8 e 9). As duas dizem a mesma coisa.
2. **A figura não está errada.** O erro estava na **conversão da figura para texto** (da revisão -004) usada no repositório. Ela perdeu o rótulo "VSS" do pino 100 e renumerou tudo em sequência. Por isso deu 131 linhas e "RESET = 109".
3. RESET é **ativo alto**, entrada Schmitt, sem filtro de ruído. Tem de ficar alto por **pelo menos 16 ciclos de CLK2** (com CLK2 de 50 MHz: 320 ns). Nível alto válido: **VCC − 0,8 V** ou mais (4,2 V com VCC = 5,0 V). Baixo válido: até 0,8 V.
4. Conferência na placa (desligada): no lado dos pinos 100 a 132, a **terra** fica em 100, 116 e 130, e o **VCC** em 109, 121 e 127. Esse padrão não se repete deslocado. Se bater, o 110 é o RESET.

---

## Achados

### 1. Números dos pinos

| Afirmação | Rótulo | Fonte |
|---|---|---|
| Tabela 1 (PQFP-132): 100 VSS, 101 P1.0, 102 P1.1, 103 CLKOUT, 104-108 P1.2-P1.6, **109 VCC, 110 RESET**, 111 P1.7/HLDA, 112 DACK1#/TXD1, 113 EOP#/CTS1#, 114 WDTOUT, **115 CLK2, 116 VSS**, 117 DRQ0, 118 DRQ1/RXD1, 119 TRST#, 120 SMIACT#, 121 VCC, 122-126 P2.0-P2.4 (CS0#-CS4#), 127 VCC, 128 DACK0#/CS5#, 129 RXD0, 130 VSS, 131 TXD0, 132 P2.7 | FATO (visto na imagem da página) | Intel 272420-007, Tabela 1, p. 9 |
| Figura 2 (desenho "TOP VIEW") mostra os mesmos números: 110 RESET, 109 VCC, 115 CLK2, 116 VSS, 100 VSS | FATO (visto na imagem, ampliada) | Intel 272420-007, Figura 2, p. 8 |
| Na figura, o pino 1 (UCS#) é o primeiro do **lado esquerdo, em cima**, junto à marca redonda. Lado esquerdo 1-33 descendo; de baixo 34-66; direito 67-99 subindo; de cima 100-132, da direita para a esquerda (sentido anti-horário, vista de cima) | FATO | mesma figura, p. 8 |
| Outros terras e VCC do chip: VSS em 3, 17, 31, 36, 46, 64, 69, 83, 97, 100, 116, 130; VCC em 9, 15, 28, 38, 47, 60, 71, 81, 88, 109, 121, 127 | FATO | 272420-007, Tabela 1, p. 9 (confere com a cópia -004 em texto) |
| A cópia em texto da **Figura 2 da revisão -004** usada pelo repositório tem só 131 linhas: falta "VSS" no 100, e do 100 em diante tudo cai 1 (RESET 109, CLK2 114, P2.7 131). Tem outros erros de leitura ("TMRLCK", "TRH0#", "DAC/K0#") | FATO | `/tmp/r13/datasheets_chipdb_org_Intel_x86_386_datashts_27242004_PDF.md`, linhas 180-312 |
| Logo, o "deslocamento de 1" é **defeito da conversão para texto**, não do datasheet | DEDUÇÃO forte (a figura original da -007 está certa; a -004 original não foi vista em imagem) | - |
| Única diferença real entre revisões perto do RESET: pino 103 é **NC** na -004 e **CLKOUT** na -007 (a -007 vale para EXTB/EXTC; a -004 para EXSA/EXTA). RESET, CLK2, VCC e VSS são iguais nas duas | FATO | 272420-007 p. 1 e p. 9; cópia -004 linha 436 |
| Qual variante (EXTB/EXTC ou anterior) está na SUCF01 | NÃO VERIFICADO (marcação "QU80386EX25", sufixo não decodificado) | `analysis/pt-BR-raw/componentes.md` |

### 2. RESET: polaridade, nível e tempo

| Afirmação | Rótulo | Fonte |
|---|---|---|
| RESET é entrada tipo **ST** (Schmitt). "Suspende qualquer operação e põe o processador num estado de reset conhecido" | FATO | 272420-007, Tabela 4, p. 16; legenda ST na p. 12 |
| "A entrada RESET deve ficar **alta** por pelo menos **16 ciclos de CLK2**." Não há filtro de ruído especial; o sinal tem de ser limpo | FATO | Manual 272485-001 (fev/1995), seção 6.4.1, p. 6-11 |
| Com cristal/oscilador de 50 MHz no CLK2: 16 × 20 ns = **320 ns** mínimo | DEDUÇÃO (conta) | - |
| O datasheet não traz regra própria de reset na energização (tempo depois de VCC estável) | FATO (ausência na -007) | 272420-007, seções 5-6 |
| Nível (5 V): **VIHC mín. = VCC − 0,8 V**, máx. VCC + 0,3 V; **VILC** de −0,3 a **0,8 V**. Vale para CLK2, TRST#, RESET, SMI# e NMI | FATO | 272420-007, Tabela 9, p. 28 |
| Consequência: um RESET que só chega a ~3,3-4,0 V (saída de lógica 3,3 V, ou RC fraco) **não** é alto garantido com VCC = 5 V | DEDUÇÃO | - |
| Tempos em relação ao CLK2 (5 V, 25 MHz): preparo t25 = **5 ns**, retenção t26 = **3 ns**. São só para o RESET ser visto num ciclo certo; a entrada pode ser assíncrona | FATO | 272420-007, Tabela 11 (folha 2), p. 33, e nota da p. 32 |
| O relatório 23 citou 8 ns / 4 ns: deve vir de outra revisão. Não muda nada para o reparo | NÃO VERIFICADO | `23-sucf01-partida.md` §1.3 |
| A **descida** do RESET acerta a fase do relógio interno (CLK2 dividido por 2) | FATO | Manual 272485-001, seção 7.2.1, p. 7-7; datasheet -007 Fig. 16, p. 45 |
| Se BUSY# estiver baixo na descida do RESET, a CPU faz autoteste interno | FATO | 272420-007, p. 13 |

---

## Método de conferência na placa (desligada, fora da tomada)

Use o multímetro em continuidade ou ohms. **Não encoste nos pinos** (passo 0,635 mm): meça no capacitor de desacoplamento, num resistor ou numa via ligada ao pino. Se precisar tocar o pino, ponta bem fina e lupa.

1. **Achar a terra:** ponta preta no GND5 (ou na aba do IC76). Percorra o lado onde se espera 100-132. Devem dar ~0 Ω exatamente **3 pinos**: na contagem a partir do canto do 100, as posições 1ª (100), 17ª (116) e 31ª (130). **FATO** (Tabela 1).
2. **Achar o VCC:** ponta no laço +5 (ou +3, se a CPU estiver no 3,3 V). Devem bater 109, 121 e 127 (10ª, 22ª e 28ª posições). **FATO** (Tabela 1).
3. **Por que isso resolve:** se a numeração estivesse 1 deslocada, a terra cairia em 101/117/131, que são P1.0, DRQ1 e TXD0 (sinais, não terra). O padrão terra-VCC só encaixa num jeito. **DEDUÇÃO.**
4. **Reforço pelo outro lado da quina:** os pinos 97 (VSS) e 88 (VCC), no lado vizinho, também devem bater. **FATO** (Tabela 1).
5. **CLK2 = 115:** fica entre o 114 (WDTOUT) e o 116 (terra). Deve ter continuidade com a **saída do oscilador X1 de 50 MHz**, direto ou por um resistor de série baixo (dezenas de ohms). O resistor "22.." visto entre a CPU e o IC4 é candidato. **DEDUÇÃO** (candidato: NÃO VERIFICADO). Com a placa ligada e osciloscópio, o 115 mostra 50 MHz e o 103 (se for CLKOUT) mostra 25 MHz.
6. **RESET = 110:** fica **logo ao lado** do 109 (VCC). Siga a trilha dele até o gerador de reset (IC4, IC57 ou rede RC; ver relatório 23 §3.4).

Depois, ligado: pino 110 a ~0 V = reset solto (normal); acima de ~4,2 V = CPU presa em reset; entre 0,8 V e 4,2 V = nível **indefinido**, suspeito por si só. Para ver o pulso (mínimo 320 ns), só osciloscópio.

---

## O que isso muda para a CAMP

1. **Pode usar RESET = 110, CLK2 = 115** em todos os roteiros. A dúvida "a figura desloca 1" está fechada; falta só confirmar a **orientação** do chip na placa (passos 1-2, 10 minutos).
2. Corrigir no repositório (quando o Rafael quiser): a frase do roteiro de bancada (Bloco 3) e de `analysis/links/01` §0.1 e `05` devem dizer que o erro era da **conversão para texto**, não da figura.
3. Na medição do Bloco 3, anotar o valor exato do pino 110 numa partida ruim. Valor entre 0,8 e 4,2 V é uma pista nova (reset fraco ou de 3,3 V numa CPU de 5 V).

## Fontes

- Intel, *Intel386 EX Embedded Microprocessor* datasheet, nº 272420-007, out/1998 (p. 1, 8, 9, 12, 13, 16, 28, 32, 33, 45). Cópia: https://datasheet.octopart.com/FA80386EXTC33-Intel-datasheet-180113156.pdf (PDF escaneado; páginas vistas como imagem).
- Intel, mesmo datasheet, nº 272420-004 (cópia em texto): https://datasheets.chipdb.org/Intel/x86/386/datashts/27242004.PDF (convertida em `/tmp/r13/datasheets_chipdb_org_Intel_x86_386_datashts_27242004_PDF.md`).
- Intel, *Intel386 EX Embedded Microprocessor User's Manual*, nº 272485-001, fev/1995, seções 6.4.1 (p. 6-11) e 7.2.1 (p. 7-7): https://dosdays.co.uk/media/intel/272485-001_80386EX_Users_Manual_Feb95.pdf
- Repositório: `docs/pt-BR/hp815mfp-roteiro-de-bancada.md` (Bloco 3), `analysis/links/01-cpu-pins-chip-selects.md` §0.1, `analysis/links/05-boot-flash-reset-serial.md`; `agents/noite/23-sucf01-partida.md`.
