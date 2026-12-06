# 39 – Capturar o barramento J21 (SUCF01 ↔ IMDB01) com analisador lógico barato

## Resumo
1. O J21 leva o barramento de E/S do 386EX (CS0, 0x1000–0x17FF, 16 bits, 6 wait states) mais interrupções, DMA e relógios. São mais de 30 linhas. Um analisador de 8 ou 16 canais não pega tudo de uma vez, e não precisa.
2. O teste mais útil e mais barato usa **2 canais**: o pino XINT do TSB43AA82 (lado IMDB) e o pino INT4 do 386EX (lado SUC), enquanto o PC tenta conectar. Ele testa direto a hipótese H1 do Code 10 ("a interrupção não chega à CPU").
3. Os acessos da CPU aos registradores são lentos (ciclo de ~320 ns, por dedução). Um clone Saleae de 24 MHz basta para ver o ciclo. Um Pico com o firmware LogicAnalyzer (24 canais, 100 MS/s) decodifica endereço + dados.
4. Para achar os sinais sem esquema: partir dos **pinos conhecidos** do TSB43AA82 (datasheet) e do 386EX (já mapeado no repo) e seguir por continuidade até o J21, com tudo desligado.
5. Uma placa USB própria fica para depois (tema 40). A captura serve antes como diagnóstico.

## Achados

### A. O que passa pelo J21
- **FATO** (`repo/analysis/links/01-cpu-pins-chip-selects.md` §1 e §6): CS0# (pino 122 do 386EX) cobre E/S 0x1000–0x17FF, 16 bits, 6 wait states, READY interno. A placa IM usa INT1 (pino 82, IRQ 5) e INT4 (pino 93, IRQ 8), DRQ0 (117) e DACK0# (128).
- **FATO** (`repo/analysis/links/03-firewire-imdb-sbp2.md` §1 e §5): o TSB43AA82 ocupa 0x1000–0x11FF. O CPLD da IMDB fica em 0x17FC (ID 0x402) e 0x17FE (controle: bit 5 = reset do chip, bit 6 = dados volumosos). A IMDB é o slot 1: IRQ 8, vetor 0x70. O driver 1394 quase não usa o DMA da CPU.
- **FATO** (manual FSG/MTM/001, Fig. 3-13, em `agents/placa/man.txt` linhas 2545–2580): o diagrama da IMD mostra, entre a SUC e a IMD, "ADR/DATA BUS", duas linhas "CTRL", "DMA0" com 40 MHz (lado SCSI) e "DMA1" com oscilador de 49,152 MHz (lado 1394).
- **FATO** (manual §9.9): a placa de interface fica num compartimento próprio, presa por 3 parafusos, e "sai puxando". **DEDUÇÃO**: ela encaixa direto no J21, sem cabo. Com ela no lugar, os pinos do J21 não ficam expostos.
- **FATO** (mapa `repo/hardware/maps/06_J21_SW1_SW2_J12.png`): o J21 é um conector longo de 2 fileiras. Ao lado ficam o IC36 (CPLD "SUC.006-1"), IC16/IC45/IC15 (LCX16245) e IC40 (LCX16374). **DEDUÇÃO**: o barramento passa por esses buffers antes do J21. Então a continuidade do pino do 386EX até o J21 pode **não** ser direta.
- **FATO** (foto `repo/hardware/photos/2026-12-05_imdb01-J5-IC3-vazios.jpg`): a IMDB tem um cristal X2 marcado 24,576 MHz. **DEDUÇÃO**: é o cristal do PHY 1394 do TSB43AA82. Não é sinal do J21.
- **Contagem (DEDUÇÃO)**: D0–D15 (16) + A1 a ~A10 (cerca de 10) + CS0#, RD#, WR#, BHE#/BLE# (4) + INT1, INT4, DRQ0, DACK0# (4) + RESET + 1 ou 2 relógios + DMA1 (2?) ≈ 38–40 sinais.

### B. Velocidade necessária
- **FATO** (datasheet TI do TSB43AA82, §1.2): a interface de host aceita até 40 MHz, em modo paralelo ou multiplexado, 8 ou 16 bits.
- **DEDUÇÃO** (`01-cpu-pins` §7: relógio interno de 25 MHz; 6 wait states em CS0): um ciclo de E/S do 386EX dura cerca de 2 + 6 = 8 estados de 40 ns = **~320 ns**. O strobe RD#/WR# fica baixo por ~280 ns. A 24 MS/s (uma amostra a cada 41,7 ns) isso dá 6–7 amostras por strobe. Basta para ver o ciclo e ler o dado na borda de subida.
- **DEDUÇÃO**: se os dados de imagem passam pela interface "bulky" do chip com relógio próprio (talvez ligado aos 49,152 MHz do manual), 24 MHz **não** captura esse caminho. Precisa de 100 MS/s ou mais. Para o diagnóstico do Code 10 isso não importa: o LOGIN acontece antes de qualquer imagem.
- **NÃO VERIFICADO**: a frequência real do relógio BDICLK nesta placa.

### C. Níveis de tensão (cuidado)
- **FATO** (`repo/analysis/pt-BR-raw/componentes.md`): CPU Intel QU80386EX25 "TB"; buffers LCX (3,3 V); SRAM de 3 V; a IMDB recebe 3,3 V. O TSB43AA82 é 3,3 V (datasheet §1.1).
- **DEDUÇÃO**: o barramento no J21 é 3,3 V. **Medir antes com o multímetro**: o Pico não aceita 5 V nas entradas. Se aparecer 5 V em alguma linha, usar buffer (74LVC245) ou resistor em série.

### D. Como achar CS, RD/WR, IRQ, DMA sem esquema
1. **Lado IMDB, pelo chip** (FATO, datasheet TI §1.3, encapsulamento PGE de 144 pinos): XRD = pino 41, XWR = 44, ALE = 45, XCS = 47, XRESETL = 48, XINT = 91, DA0–DA15 nos pinos 37–39, 66–90 (lista no datasheet), BDICLK = 8. Com a placa fora e desligada, medir continuidade de cada pino até os contatos do J1 da IMDB. Escrever a tabela "pino do J1 → sinal".
   - **NÃO VERIFICADO**: se o chip da nossa IMDB é mesmo o PGE de 144 pinos (contar os pinos na foto). As notas da CAMP só dizem "TSB43AA82".
   - XCS e XRD podem vir do CPLD IC1 e não direto do J1. Se não houver continuidade, procurar no CPLD.
2. **Lado SUC, pela CPU** (FATO, `01-cpu-pins`): INT4 = 93, INT1 = 82, DRQ0 = 117, DACK0# = 128, CS0# = 122, RESET = 110. Seguir até o J21 (ou até o IC36 / buffers, se não for direto).
3. **Com a placa ligada, sem tabela nenhuma** (DEDUÇÃO): no boot, o firmware faz "walking 1" em 0x17FE e nos registradores C4h/BCh do chip (`03-firewire` §2). Esse padrão (1, 2, 4, 8…) aparece nas linhas de dados em ordem. Isso identifica D0–D15 e confirma a ordem. A linha que pulsa só durante esses acessos é o chip-select.
4. **Pino 1 e terra**: usar o terra do GND_T1 da IMDB ou do GND4 da SUC. Nunca pela carcaça.

### E. Como acessar os sinais com a placa ligada
- **IDEIA 1 (mais barata)**: fios finos (30 AWG, "wire-wrap") soldados em vias ou em resistores de série perto do TSB43AA82 e do 386EX, só nos 2 a 8 sinais do teste. Fácil de desfazer.
- **IDEIA 2**: clipes de teste (tipo "IC test hook") nos pinos do TSB43AA82. Passo de 0,5 mm: risco de curto. Só com lupa e clipe de qualidade.
- **IDEIA 3**: um extensor do J21 (placa intermediária macho/fêmea) que deixa a IMDB fora do compartimento, com pinos de teste. Exige saber o tipo exato do conector (fotografar e medir passo e contagem). É o melhor para a captura completa e para a futura placa USB. **NÃO VERIFICADO**: modelo do conector.
- **Pergunta aberta**: com a tampa do compartimento aberta (19 parafusos) dá para ver a IMDB com o scanner ligado? Se der, a IDEIA 1 fica fácil.

### F. Analisadores (resumo; compras no tema 68)
| Ferramenta | Canais / taxa | Serve para |
|---|---|---|
| Clone Saleae (chip FX2, 8 canais, 24 MS/s, programa PulseView/sigrok) | 8 / 24 MS/s | Teste da interrupção (D.1–D.2) e ciclos CS/RD/WR. **Não** decodifica 16 bits de dados + endereço juntos |
| Pico ou Pico 2 + firmware LogicAnalyzer (gusmanb) | 24 / 100 MS/s, 32 mil amostras, gatilho por borda e por padrão | Decodificar dado (16) + endereço baixo (4) + CS/RD/WR/INT (4). Gatilho em CS0# baixo |
| DSLogic (16 canais) | 16 / acima de 100 MS/s em buffer | Se um dia quiser o caminho de imagem |
- **FATO** (github gusmanb/logicanalyzer): "24 channel, 100Msps", "32k samples deep, edge triggers and pattern triggers".
- **DEDUÇÃO**: 32 mil amostras a 100 MS/s = 0,33 ms. Para o boot e o LOGIN, baixar para 10–25 MS/s (1,3–3,3 ms por captura) e disparar pelo padrão "CS0# baixo + endereço 0x18" (registrador de interrupção, 0Ch) ou pela borda do XINT.
- **DEDUÇÃO**: no PulseView, o decodificador "parallel" usa RD# ou WR# como relógio e monta a palavra. Com A1–A8 e D0–D15 dá para listar "leu/escreveu registrador X = valor".

### G. O que a captura permitiria
1. **Diagnóstico do Code 10 (já útil na segunda)**: ver se o XINT do chip pulsa quando o PC tenta o LOGIN, e se o INT4 chega à CPU. Se o XINT pulsa e o INT4 não → defeito no caminho (J21, IC36, trilha). Se nenhum pulsa → o chip nem recebeu o pedido (lado PC/cabo). Se os dois pulsam e o firmware não responde → software. Liga com H1 de `03-firewire` §4.7.
2. **Ver o diálogo do firmware com o chip**: ordem de escrita dos registradores no boot e no LOGIN. Isso é o "contrato" que uma placa substituta teria de cumprir (tema 40).
3. **Placa USB própria (longo prazo)**: só faz sentido depois de ter a tabela de pinos do J21 e a captura do LOGIN. Esforço alto (FPGA ou RP2350 imitando o chip). Ver tema 40.

## O que isso muda para a CAMP
1. **Antes de comprar qualquer coisa**: com a IMDB fora e tudo desligado, fotografar o J1 da IMDB e o J21 da SUC de frente (contar pinos, medir o passo) e fotografar o chip 1394 para contar os terminais.
2. **Teste T-INT (barato, ~2 canais)**: soldar um fio fino no XINT (pino 91 do chip, se for o PGE de 144 pinos) e outro no INT4 (pino 93 do 386EX), mais o terra. Ligar no clone Saleae ou no osciloscópio. Conectar o PC (VIA e iMac). Anotar se cada linha pulsa. Medir antes a tensão das duas linhas (esperado 3,3 V).
3. **Se o T-INT apontar para o caminho**: medir continuidade INT4 ↔ J21 ↔ J1 ↔ (CPLD ou XINT). Uma das duas placas principais testadas pode ter o mesmo defeito, e isso explicaria o Code 10 "desde sempre".
4. **Captura completa só depois**: Pico + LogicAnalyzer (24 canais), gatilho no XINT, salvando 2–3 ms ao redor do LOGIN. Guardar o arquivo no repositório (é captura nossa, não arquivo do fabricante).
5. **Não** ligar sinais 5 V no Pico. **Não** encostar clipes entre pinos de 0,5 mm com o scanner ligado.

## Fontes
- `/home/claude/repo/analysis/links/01-cpu-pins-chip-selects.md` (CS0, INT1/INT4, DRQ0/DACK0#, relógio 25 MHz)
- `/home/claude/repo/analysis/links/03-firewire-imdb-sbp2.md` (portas 0x1000–0x17FF, CPLD, IRQ 8, hipótese H1)
- `/home/claude/repo/analysis/pt-BR-raw/componentes.md` (386EX "TB", LCX, SRAM 3 V, J21)
- `/home/claude/repo/hardware/maps/06_J21_SW1_SW2_J12.png`; `/home/claude/repo/hardware/photos/2026-12-05_imdb01-J5-IC3-vazios.jpg`
- Manual Contex FSG/MTM/001, §3.9, Fig. 3-13 e §9.9 (texto em `/home/claude/agents/placa/man.txt`)
- Datasheet TI TSB43AA82 (Data Manual, 2003): http://www.datasheet.hk/download_online.php?id=1458488&pdfid=A5829506E521A696DE2970EB1EB5B4BC&file=0101%5Ctsb43aa82_1006221.pdf ; resumo TI: https://www.ti.com/lit/gpn/TSB43AA82A
- LogicAnalyzer para Pico: https://github.com/gusmanb/logicanalyzer
- Relatórios desta pasta: 03, 05, 06, 14 (não repetidos aqui)
