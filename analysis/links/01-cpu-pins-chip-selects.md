# 01 - Pinos da CPU 386EX, chip-selects e bits de GPIO vs. componentes da placa (SUCF01, firmware 6G_1094)

English version: [01-cpu-pins-chip-selects.en.md](01-cpu-pins-chip-selects.en.md)

## Resumo (pt-BR)

- O firmware programa CS0 (E/S 0x1000-0x17FF, placa IM via J21), CS1 (E/S 0x200-0x2FF, registradores de controle), CS2 (E/S 0x600, porta de dados do buffer duplo), CS3 (E/S 0x300-0x33F, sem uso encontrado) e CS6 (E/S 0x8000-0xBFFF, registradores dentro dos FPGAs). CS5 é desligado (o pino 128 fica como DACK0#). UCS e CS4 só são escritos na rotina de reboot (flash com A19=1; RAM em 0-0x7FFFF).
- A configuração dos FPGAs **não** usa GPIO do 386EX para nCONFIG/DCLK/DATA: esses três sinais saem de um registrador externo em E/S 0x2C0 (FLEX 6k: bits 15/13/14; APEX 20k: bits 12/9/10) e, para os FPGAs das placas de câmera, do registrador 0x2E0 (bits 1/0/2-5).
- Só os retornos são lidos por pinos da CPU: FLEX nSTATUS = P3.5 (pino 85), FLEX CONF_DONE = P1.2 (pino 104), APEX nSTATUS = P1.7 (pino 111), APEX CONF_DONE = P2.7 (pino 132).
- Console = SIO1 (TXD1 pino 112, RXD1 pino 118), divisor 7; com cristal de 50,000 MHz a taxa real calculada é ~111,6 kbaud (-3,1 % em relação a 115200). SIO0 (pinos 129/131) = enlace serial a 38400/19200.
- DMA: só o canal 0 (DRQ0 pino 117, DACK0# pino 128), modo fly-by, usado pela interface IM; interrupções da IM em INT1 (pino 82) e INT4 (pino 93).
- Não há nenhum acesso aos registradores do watchdog do 386EX, nem rotina de "kick" de watchdog externo. O reset por software é só de CPU, via porta 0x92.
- Os bits 0-2 de P2LTC (pinos em modo CS) são usados como memória do motivo do reboot (frio / quente / download).
- Não verificado: o componente físico de cada sinal (sem esquema nem continuidade), o que fazem P1.0/P1.1/P1.5/P1.3/P3.7, e a programação de UCS/CS4/PINCFG feita pelo boot block, que não está nesta imagem.
- Numeração de pinos: usei a Tabela 1 (PQFP-132) do datasheet; a transcrição da Figura 2 fica 1 abaixo a partir do pino 101.

---

## 0. Convenções e fontes

- **HEX** = endereço no mapa de arquivo da imagem do firmware (offset no arquivo = HEX - 0x20000; VA = 0x400000 + HEX). Todos os endereços de código abaixo são HEX.
- **FATO** = visto diretamente no código (endereço indicado), no texto local do datasheet ou numa foto. **FATO-EXT** = semântica de registrador tirada do Intel386 EX Embedded Microprocessor User's Manual (order no. 272485-002, capítulos 5, 14, 16, 17), lido online por uma ferramenta de extração de texto em 05/12/2026; ele não está entre os arquivos locais. **DEDUÇÃO** = inferência, com a base indicada. **NÃO VERIFICADO** = não estabelecido.
- Nada aqui foi medido na placa. Não existe esquema. Toda afirmação do tipo "chega ao componente X" é DEDUÇÃO, salvo indicação em contrário.
- Entradas locais usadas: `6G_1094.bin`, `rammap.pkl`, `agents/placa/386ex.md` (datasheet), `agents/placa/componentes.md` (levantamento por fotos), `agents/mapa/portas.md`, `modulos.md`, `console.md`, `agents/mapa_cpu/*.png`.
- Scripts escritos para esta nota: `tools/links/ex_disasm.py`, `ex_flow.py`, `ex_portsites.py`, `ex_callers.py`, `ex_bitops.py` (seção 11).

### 0.1 Fonte da numeração de pinos e a dúvida de deslocamento de um

- FATO (`agents/placa/386ex.md`): o texto do datasheet traz duas listagens para o PQFP de 132 pinos. A **Tabela 1** tem 132 entradas e lista pino 100 = Vss, 101 = P1.0, 110 = RESET, 115 = CLK2, 132 = P2.7. A transcrição da **Figura 2** tem só 131 entradas: falta o Vss do pino 100, então todo sinal de P1.0 em diante aparece com um número a menos (109 = RESET, 114 = CLK2, 131 = P2.7).
- DEDUÇÃO: a Tabela 1 é a correta. Base: é a única listagem com 132 entradas, e a listagem da figura é exatamente a Tabela 1 com uma entrada a menos.
- **Todos os números de pino desta nota são números da Tabela 1.** Para os pinos 1-99 as duas listagens concordam. Para os pinos 101-132, subtraia 1 para obter o número da transcrição da Figura 2.
- NÃO VERIFICADO: que IC2 é o PQFP de 132 pinos e onde fica o pino 1. O mapa existente `agents/mapa_cpu/mapa_cpu_foto16a938d3_upright.png` infere o pino 1 a partir de uma marca de canto e supõe 33 pinos por lado; os pinos não foram contados.

---

## 1. Chip-selects

Decodificação dos registradores (FATO-EXT, manual cap. 14): `CSnADH[9:0]` = CA15:6, `CSnADL[15:11]` = CA5:1. Num canal de E/S eles são comparados com A15:A6 e A5:A1; num canal de memória, com A25:A16 e A15:A11. `CSnADL` bit 9 = BS16, bit 8 = MEM (1 = memória), bit 7 = RDY (exige READY# externo), bits 4:0 = wait states. Um bit de máscara em 1 tira aquele bit de endereço da comparação. `CSnMSKL` bit 0 = CSEN. `P2CFG` bit n = 1 coloca CSn# no pino P2.n (n = 0..4). `PINCFG` bit 4 escolhe DACK0# (0) ou CS5# (1) e o bit 6 escolhe CS6# (0) ou REFRESH# (1); ambos vão a 0 no reset.

Todos os valores abaixo são FATO (código); as faixas de endereço decorrem da regra de decodificação acima.

| CS | Pino da CPU (Tabela 1) | Escrito em (HEX) | ADH / ADL / MSKH / MSKL | Região resultante | Barramento, wait states, READY | Destino na placa | Rótulo do destino |
|---|---|---|---|---|---|---|---|
| CS0# | 122 (P2.0/CS0#) | 0x448E8-0x4490E | 0x0040 / 0x0206 / 0x001F / 0xF801 | E/S 0x1000-0x17FF | 16 bits, 6 WS, ready interno | Placa de interface IM via J21 | DEDUÇÃO (forte), ver 1.1 |
| CS1# | 123 (P2.1/CS1#) | 0x44910-0x44936 | 0x0008 / 0x0205 / 0x0003 / 0xF801 | E/S 0x0200-0x02FF | 16 bits, 5 WS | Registradores de controle/estado 0x220-0x2F0, alojados numa lógica que funciona antes de os FPGAs serem carregados: IC4 e/ou IC36 | DEDUÇÃO, ver 1.2 |
| CS2# | 124 (P2.2/CS2#) | 0x44938-0x4495D | 0x0018 / 0x0202 / 0x0000 / 0x0001 | E/S 0x0600-0x0601 (uma palavra) | 16 bits, 2 WS | Porta de dados da memória do "buffer duplo" (SRAMs ISSI IC25/IC26/IC34/IC35 com os contadores de endereço LVC161) | DEDUÇÃO, ver 1.3 |
| CS3# | 125 (P2.3/CS3#) | 0x4495F-0x44984 | 0x000C / 0x0202 / 0x0000 / 0xF801 | E/S 0x0300-0x033F | 16 bits, 2 WS | Desconhecido. Nenhum acesso a 0x300-0x33F encontrado na imagem | NÃO VERIFICADO, ver 1.4 |
| CS4# | 126 (P2.4/CS4#) | só no stub de reboot: 0x4240D-0x42433 | 0x0000 / 0x0302 / 0x0007 / 0xF801 | memória 0x000000-0x07FFFF (512 KB) | 16 bits, 2 WS | RAM do sistema IC6/IC7 | DEDUÇÃO, ver 1.5 |
| CS5# | 128 (DACK0#/CS5#) | 0x44986 (só MSKL = 0) | - | desabilitado | - | O pino é usado como DACK0# (seção 6) | FATO que o canal está desabilitado; função do pino DEDUÇÃO |
| CS6# | 2 (CS6#/REFRESH#) | 0x4498F-0x449B5 | 0x0200 / 0x0206 / 0x00FF / 0xF801 | E/S 0x8000-0xBFFF | 16 bits, 6 WS | Registradores dentro do FLEX IC47 (pelo menos 0x8000-0x8002 e 0x8080) e do pipeline de imagem (APEX IC69), alcançados pelos buffers de barramento | DEDUÇÃO, ver 1.6 |
| UCS# | 1 | só no stub de reboot: 0x4243C-0x4246C | 0x0008 / 0x0302 / 0x03F7 / 0xF801 | memória, qualquer endereço com A19 = 1 | 16 bits, 2 WS | Flash IC5 | DEDUÇÃO, ver 1.5 |

- FATO: `P2CFG` = 0x7F em 0x448C0, então os pinos 122-126 levam CS0#-CS4# (e os pinos 129/131 levam RXD0/TXD0).
- FATO: a rotina de inicialização em 0x448E8 nunca escreve os registradores de UCS ou de CS4, e escreve só `CS5MSKL`. FATO: `PINCFG` é escrito uma única vez em toda a imagem (0x4539E, liga só o bit 5).
- DEDUÇÃO: as configurações de UCS e CS4 em tempo de execução, e os bits 2, 4 e 6 de `PINCFG`, vêm do boot block, que não faz parte desta imagem. Seus valores em tempo de execução são NÃO VERIFICADOS.
- FATO (datasheet): o 386EX tem barramento externo de dados de 16 bits. Isso contradiz a frase "barramento de 32 bits formado por IC6 + IC7" em `componentes.md`.

### 1.1 CS0 = placa IM

- FATO: as portas 0x1004-0x1021 são lidas pelo módulo `sci` com mensagens que citam uma contagem de FIFO e contadores de bloco de DMA (0xB4F66-0xB4FFA); 0x17FE/0x17FF recebem um teste de bit andante com mensagens que o chamam de "REG00" (0x54A1C-0x54B82).
- FATO (`modulos.md`): `sci` é a inicialização da placa IM (controlador SCSI).
- DEDUÇÃO: CS0# sai da placa por J21 em direção à placa IM. Base: J21 é o conector da IM em `componentes.md`; a rota não foi rastreada.

### 1.2 CS1 = registradores de controle 0x200-0x2FF

- FATO: registradores usados nesta faixa: 0x220, 0x230, 0x240, 0x250, 0x260, 0x270, 0x280, 0x2C0, 0x2E0, 0x2F0 (`portas.md` seção 3).
- FATO: 0x2C0 aciona as linhas de configuração dos dois FPGAs da placa (seção 3), e os bits 2, 3 e 4 de 0x2C0 são alternados pelos drivers da IM (0xAB43C..., 0xB7F2C..., ver saída de `ex_bitops.py`).
- DEDUÇÃO: 0x2C0 não pode estar dentro de IC47 nem de IC69, porque precisa funcionar enquanto os dois estão sem configuração. Os candidatos são as duas peças Altera pré-programadas com etiqueta de programa, IC4 (`SUC.001-1`) e IC36 (`SUC.006-1`), possivelmente com peças LCX16374/LCX245 como latch e buffer de releitura de fato. IC36 é a mais próxima de J21. Qual das duas: NÃO VERIFICADO.
- NÃO VERIFICADO: se os outros registradores de CS1 (0x240-0x2F0) ficam no mesmo dispositivo ou no FLEX. 0x2E0 e 0x280 só são necessários depois que o FLEX e o APEX estão carregados (seção 3.3), então podem estar em qualquer um.

### 1.3 CS2 = 0x600

- FATO: 0x600 é uma única porta de 16 bits, lida em laços para um vetor na RAM e escrita em três lugares (0x2CE2F, 0x2E6C1, 0x3266E; leituras em 0x4A19D, 0x56649...). FATO (`console.md`): o comando `show db` despeja os buffers duplos pelas portas 0x250 e 0x600.
- DEDUÇÃO: CS2# aciona a porta de dados do lado da CPU da RAM do buffer duplo. Base: texto do comando e a decodificação de uma palavra. As quatro SRAMs ISSI são atribuídas ao "buffer duplo" em `componentes.md` só com confiança média.

### 1.4 CS3 = 0x300-0x33F

- FATO: o canal está habilitado. FATO: uma varredura por imediatos de 16/32 bits em 0x300-0x33F não encontra uso de E/S (só constantes sem relação em 0x39A44, 0x3B2AD, 0x39AEF, 0x3C54D, 0x243E0, 0xB790B, 0x4241B).
- NÃO VERIFICADO: finalidade. Um número de porta calculado escaparia da varredura.

### 1.5 CS4 e UCS (stub de reboot)

- FATO: o stub em 0x42408-0x42470 é copiado (0x100 bytes) para o endereço 0x1000 e chamado lá (0x42608-0x42624). Ele roda com interrupções desligadas e faz, em ordem: `out 0x92, 0`; CS4 = memória 0-0x7FFFF; `P1LTC` = 0xFF; `UCSMSKL` = 0 (UCS desligado); UCS = memória com A19 = 1; `out 0x92, 3`.
- FATO-EXT: porta 0x92 bit 0 = reset só da CPU (os periféricos mantêm seu estado), bit 1 = portão A20.
- DEDUÇÃO: CS4# seleciona a RAM do sistema (IC6/IC7). Base: o stub executa em 0x1000 enquanto o UCS está desligado, e acabou de fazer o CS4 cobrir 0-0x7FFFF. Isso supõe linear = físico para a memória baixa.
- DEDUÇÃO: UCS# seleciona a flash IC5. Base: UCS é o canal ativo no vetor de reset, e o stub recria uma decodificação parecida com a de reset (A19 = 1) logo antes de resetar a CPU.
- NÃO VERIFICADO: tamanho da flash e o mapeamento da flash em tempo de execução. Decodificando só "A19 = 1", metade de cada megabyte não é selecionada, então o boot block precisa reprogramar o UCS (ou outro canal) depois do reset.

### 1.6 CS6 = 0x8000-0xBFFF

- FATO: logo depois de o FLEX informar CONF_DONE, e antes de o APEX ser carregado, o código escreve 0 em 0x8001 e 0x8002 (0x44B5B-0x44B6B).
- FATO: o tratador de interrupção do vetor 0x75 trabalha com o registrador 0x8080 (0x598CC), e essa mesma linha de interrupção fica mascarada durante a configuração do FLEX (0x44A74, 0x44AE5).
- DEDUÇÃO: 0x8000-0x8002 e 0x8080 são registradores dentro do FLEX IC47. Base: os dois fatos acima.
- FATO: 0x8002/0x8004 levam o par de acesso às câmeras, e 0x8016-0x801A o acesso à RAM de linha e de gama (`portas.md`). Qual FPGA os aloja: NÃO VERIFICADO.
- DEDUÇÃO: o barramento da CPU chega aos FPGAs pelas peças LCX16245 ao lado de IC47 (IC3, IC8) e pelos dois LCX245 (IC1, IC9). Base: só a posição (`componentes.md`); não rastreado.

---

## 2. Pinos de porta (P1, P2, P3)

Semântica (FATO-EXT, manual cap. 16): bit de `PnCFG` = 1 escolhe a função de periférico. No modo E/S, `PnDIR` = 0 dá uma saída push-pull de `PnLTC`; `PnDIR` = 1 dá uma saída open-drain, que é uma entrada de alta impedância quando `PnLTC` = 1. `PnPIN` lê o pino.

Valores de inicialização (FATO, 0x44898-0x448DD): `P1LTC` = 0xD4, `P1DIR` = 0xDC, `P1CFG` = 0x00; `P2LTC` = (antigo & 0x1F) | 0xA0, `P2DIR` = 0xA0, `P2CFG` = 0x7F; `P3LTC` = 0x3C, `P3DIR` = 0xBC, `P3CFG` = 0x0F. Depois, `P3CFG` |= 0x3C em 0x4542A.

| Pino | Nº (Tabela 1) | Modo após a inicialização (FATO) | Uso no firmware (FATO, HEX) | Sinal / componente na placa |
|---|---|---|---|---|
| P1.0 | 101 | GPIO, push-pull, em 0 | Nunca muda em tempo de execução; vai a 1 só por `P1LTC` = 0xFF no stub de reboot (0x42435) | NÃO VERIFICADO |
| P1.1 | 102 | GPIO, push-pull, em 0 | Igual a P1.0 | NÃO VERIFICADO |
| P1.2 | 104 | Entrada GPIO | Lido em 0x44B0C e 0x44B92; mensagem "FPGA 6k done warning" quando 0 | DEDUÇÃO: CONF_DONE do FLEX IC47 |
| P1.3 | 105 | GPIO open-drain, em 0 | Nunca lido nem alterado; liberado pelo stub de reboot | NÃO VERIFICADO |
| P1.4 | 106 | Entrada GPIO | Nunca lido | NÃO VERIFICADO |
| P1.5 | 107 | GPIO, push-pull, em 0 | Igual a P1.0 | NÃO VERIFICADO |
| P1.6 | 108 | Entrada GPIO (HOLD não selecionado) | Nunca lido | NÃO VERIFICADO |
| P1.7 | 111 | Entrada GPIO (HLDA não selecionado) | Lido em 0x44CD9, 0x44D18, 0x45192; mensagens "FPGA 20k status warning" / "status check failed" quando 0 | DEDUÇÃO: nSTATUS do APEX IC69 |
| P2.0-P2.4 | 122-126 | CS0#-CS4# | Ver seção 1. Os bits 0-2 do latch são reaproveitados como memória do motivo do reboot (seção 8) | Seção 1 |
| P2.5 | 129 | RXD0 | Recepção do SIO0 | Seção 5 |
| P2.6 | 131 | TXD0 | Transmissão do SIO0 | Seção 5 |
| P2.7 | 132 | Entrada GPIO (CTS0# não selecionado) | Lido em 0x44CEF e 0x44D5F; mensagem "FPGA 20k done warning" quando 0 | DEDUÇÃO: CONF_DONE do APEX IC69 |
| P3.0 | 74 | TMROUT0 | Passa para GPIO e fica em 1 durante cada carga de FPGA (0x44A3B-0x44A66, 0x44C4B, 0x44DFA), depois volta a TMROUT0 (0x44B6C, 0x44D34, 0x44EF9) | DEDUÇÃO: a saída do Timer 0 alimenta lógica do FPGA (seção 7) |
| P3.1 | 75 | TMROUT1 | Saída do Timer 1, ajuste de 1 kHz (0x778D6) | Destino NÃO VERIFICADO |
| P3.2 | 80 | INT0 | Nenhum tratador instalado para o vetor 0x09 | NÃO VERIFICADO |
| P3.3 | 82 | INT1 | Vetor 0x0D, interface IM 0 (seção 4) | DEDUÇÃO: interrupção da IM via J21 |
| P3.4 | 84 | INT2 (após 0x4542A) | Vetor 0x0E (seção 4) | DEDUÇÃO: interrupção de mudança de sensor |
| P3.5 | 85 | INT3 (após 0x4542A); sem tratador, fica mascarado | Nível do pino lido por `P3PIN` bit 5 em 0x44AEE, 0x44B40, 0x45178; mensagens "FPGA 6k status warning" / "status check failed" quando 0 | DEDUÇÃO: nSTATUS do FLEX IC47 |
| P3.6 | 86 | GPIO, push-pull, em 0 | Vai a 1 antes de `hlt` e é zerado depois (0x3417F-0x3418E, auxiliar 0x34708); pulsado em nível alto em 0x44248; zerado nos tratadores de interrupção da IM (0xB596A, 0xB59BA, 0xB49EE, 0xB4BA1) | DEDUÇÃO: saída "CPU ociosa / economia de energia". Destino NÃO VERIFICADO |
| P3.7 | 87 | GPIO open-drain, em 0 (COMCLK não selecionado) | Nunca lido nem alterado | NÃO VERIFICADO |

Notas:

- FATO: os nomes "status" e "done" dos quatro pinos de releitura dos FPGAs vêm das próprias mensagens do firmware. DEDUÇÃO: "6k" = FLEX EPF6016A (IC47) e "20k" = APEX EP20K200E (IC69), pelas famílias das peças.
- FATO: `P1LTC` é escrito só em 0x4489A e 0x42435; `P1DIR` e `P2DIR`, só na inicialização.
- DEDUÇÃO: 0xFF é o valor de reset de `P1LTC`, então a escrita no stub de reboot talvez só restaure o estado de reset antes do reset só da CPU. Se P1.0/P1.1/P1.5 indo a nível alto têm alguma função na placa (controle da flash ou do mapa, por exemplo) é NÃO VERIFICADO.
- FATO: não existe acesso aos registradores de modem do SIO (MCR/MSR em 0xF4FC, 0xF4FE, 0xF8FC, 0xF8FE), o que é coerente com P1.0-P1.4 serem GPIO simples.

---

## 3. Linhas de configuração dos FPGAs

Os três carregadores são chamados a partir de 0x44FA8 ("hsu initializing FPGAs"), que é chamado pela tarefa `ini` em 0x42EC4 e 0x42F6C. Cada carregador faz até três tentativas. Os bits saem com o LSB primeiro, e o bit de clock sobe numa segunda escrita.

### 3.1 FLEX 6k (IC47) - carregador 0x44A28, deslocador de bits 0x44BC8

| Linha | Onde | Evidência (FATO, HEX) |
|---|---|---|
| nCONFIG | registrador 0x2C0 bit 15 | Zerado em 0x44A7F-0x44A8A, atraso, ligado em 0x44A9C-0x44AA1, antes de qualquer dado |
| DATA0 | registrador 0x2C0 bit 14 | 0x44BEF (`or ax, 0x4000` quando o bit de dado é 1) |
| DCLK | registrador 0x2C0 bit 13 | 0x44BF5 (`or ax, 0x2000` na segunda escrita de cada bit) |
| nSTATUS | CPU P3.5, pino 85 | 0x44AEE, "FPGA 6k status warning" |
| CONF_DONE | CPU P1.2, pino 104 | 0x44B0C, "FPGA 6k done warning" |

- FATO: três pulsos de clock extras seguem o último byte (0x44C05-0x44C1F).
- FATO: a entrada 5 do PIC escravo é mascarada durante a carga e desmascarada depois (0x44A74, 0x44AE5).
- FATO: uma falha gera os índices de erro 0x4D (status) ou 0x4E (done) em 0x44B57 / 0x44BA8.

### 3.2 APEX 20k (IC69) - carregador 0x44C38, deslocador de bits 0x44D98

| Linha | Onde | Evidência (FATO, HEX) |
|---|---|---|
| nCONFIG | registrador 0x2C0 bit 12 | Zerado em 0x44C84-0x44C8F, ligado em 0x44CA1-0x44CA6 |
| DATA0 | registrador 0x2C0 bit 10 | 0x44DBF (`or ax, 0x400`) |
| DCLK | registrador 0x2C0 bit 9 | 0x44DC5 (`or ax, 0x200`) |
| nSTATUS | CPU P1.7, pino 111 | 0x44CD9, "FPGA 20k status warning" |
| CONF_DONE | CPU P2.7, pino 132 | 0x44CEF, "FPGA 20k done warning" |

- FATO: uma falha gera os índices de erro 0x4F / 0x50 (0x44D30, 0x44D76).

### 3.3 FPGAs das placas de câmera ("CB") - carregador 0x44DE8, deslocador de bits 0x44F58

| Linha | Onde | Evidência (FATO, HEX) |
|---|---|---|
| nCONFIG | registrador 0x2E0 bit 1 | Zerado em 0x44E37-0x44E42, ligado em 0x44E54-0x44E58 |
| DATA | registrador 0x2E0 bits 2-5, os quatro com o mesmo valor | 0x44F7F (`or ax, 0x3c`) |
| DCLK | registrador 0x2E0 bit 0 | 0x44F85 (`or ax, 1`) |
| nSTATUS | registrador 0x280 bit 10 | 0x44E9E, "FPGA CB status warning" |
| CONF_DONE | registrador 0x280 bit 11 | 0x44EB5, "FPGA CB done warning" |

- DEDUÇÃO: os quatro bits de dado idênticos alimentam até quatro placas de câmera em paralelo por J13-J16. Não rastreado.
- FATO: este carregador é pulado quando quem chama passa um argumento diferente de zero (0x45032, 0x45062).

### 3.4 Outros bits do registrador 0x2C0

- FATO: valor inicial 0x9064 (0x449F6): os dois bits nCONFIG em nível alto, bits 6, 5, 2 ligados.
- FATO: antes de um reboot, e na partida quando o latch do motivo do reboot é diferente de zero, o bit 4 é zerado e o bit 11 é ligado, logo depois de um pulso baixo-alto em 0x8015 bit 0 (0x425C9-0x425F0, 0x42E3A-0x42E61). Significado NÃO VERIFICADO.
- FATO: os bits 2, 3, 4 são usados pelos drivers da IM e os bits 5-6 pelo módulo `das` (0x59B87). Significado NÃO VERIFICADO.

### 3.5 Localização do bitstream

- FATO: os carregadores pegam os dados em VA 0x400000 + base + offset, onde a base vem de uma tabela de ponteiros ou, por padrão, é 0xB0000, e um contêiner com a tag 0x43545846 é verificado nessa base (0x44FD0). Sem a tag, são usados offsets e comprimentos fixos (0x45041-0x45066).

---

## 4. Pinos de interrupção

Roteamento (FATO-EXT, manual cap. 5): mestre IR0 = saída do Timer 0, IR1 = INT0, IR2 = escravo, IR3 = SIO1, IR4 = SIO0, IR5 = INT1, IR6 = INT2, IR7 = INT3 (INT0-INT3 habilitadas pelos bits 2-5 de `P3CFG`). `INTCFG` bit 0 coloca INT4 no IR0 do escravo, bit 1 coloca INT5 no IR1 do escravo, bit 2 coloca INT6 no IR5 do escravo (com SWAP = 0, interrupção de DMA no IR4 do escravo), bit 3 coloca INT7 no IR6 do escravo. IR2/IR3 do escravo = saídas do Timer 1/Timer 2, IR7 = watchdog.

FATO: `INTCFG` = 0x0F em 0x45432. Vetor base do mestre 0x08, base do escravo 0x70 (0x45439-0x45468). Máscara do mestre 0xFB e do escravo 0xFF após a inicialização. Os tratadores são instalados por 0x2AC08(vetor, ponteiro far).

| Fonte | Pino da CPU (Tabela 1) | Vetor | Tratador / instalação (FATO, HEX) | O que atende | Rótulo |
|---|---|---|---|---|---|
| Timer 0 | interno (saída também no pino 74) | 0x08 | 0x67C4C (instalação 0x67C3D); 0x777BC (instalação 0x7780D) | Tick de taxa variável, "hsu setting TMR0" | FATO |
| INT0 | 80 | 0x09 | nenhum | - | FATO: sem uso |
| SIO1 | interno | 0x0B | 0x204F8 (instalação 0x20B6C) | Recepção do console | FATO |
| SIO0 | interno | 0x0C | 0x200B8 (instalação 0x2016B) | Enlace serial | FATO |
| INT1 | 82 | 0x0D | 0xB4AAC, 0xB595C e mais três (instalações 0xB4981, 0xB4B71, 0xB4E4C, 0xB5428, 0xB593C) | Interface IM, instância com campo +0x58 = 0 | DEDUÇÃO: linha de interrupção 0 da IM via J21 |
| INT2 | 84 | 0x0E | 0x5403C (instalação 0x540AD), envia a mensagem 0x0C à mailbox `pss` | Módulo que lê os registradores de sensor 0x270/0x280 ("dsnReadSensors" em 0x5418C) | DEDUÇÃO: interrupção de mudança de sensor, acorda a tarefa de economia de energia |
| INT3 | 85 | 0x0F | nenhum | Pino lido como GPIO (nSTATUS do FLEX) | FATO |
| INT4 | 93 | 0x70 | 0xB4ADC, 0xB59AC e mais três (mesmos pontos de instalação de INT1) | Interface IM, outra instância | DEDUÇÃO: linha de interrupção 1 da IM via J21 |
| INT5 | 94 | 0x71 | 0x29628 (instalação 0x29699), envia a mensagem 0x0C a `pss`; desmascarada em 0x298E6 depois de escritas no registrador 0x240 | Lógica do painel / teclado em 0x240 | DEDUÇÃO |
| Timer 1 | interno (saída no pino 75) | 0x72 | 0x7786C (instalação 0x778CD), incrementa um contador | Base de tempo de 1 kHz | FATO |
| Timer 2 | interno (saída no pino 91) | 0x73 | 0x2AA48 (instalação 0x2ABE1) | Tick do kernel | FATO |
| DMA | interno | 0x74 | 0x5489C (instalação 0x5488D), "CPU DMA OUT END" | Fim de transferência do canal 0 de DMA | FATO |
| INT6 | 95 | 0x75 | 0x598CC (instalação 0x59A3F), trabalha com o registrador 0x8080 | `das` (lógica de atolamento / encoder) | DEDUÇÃO: saída de interrupção do FLEX IC47 (mascarada enquanto o FLEX é carregado) |
| INT7 | 96 | 0x76 | nenhum | O pino também é TMRGATE1 (seção 7) | FATO: sem tratador |
| Watchdog | interno (pino 114) | 0x77 | nenhum; o IR7 do escravo nunca é desmascarado | - | FATO |

- FATO: os drivers da IM escolhem sua linha numa tabela em HEX 0xCEF58: entrada 0 = IRQ 5, entrada 1 = IRQ 8. IRQ 5 = IR5 do mestre = INT1 e IRQ 8 = IR0 do escravo = INT4, segundo o roteamento acima.
- NÃO VERIFICADO: NMI (pino 90) e SMI# (pino 73); não se procurou tratador.

---

## 5. Portas seriais

FATO-EXT: `SIOCFG` bits 0/1 = 1 fazem SIO0/SIO1 usar o SERCLK interno como clock em vez do pino COMCLK; bits 6/7 = 0 deixam as entradas de modem nos pinos. `PINCFG` bit 2 escolhe DACK1# (0) ou TXD1 (1) no seu pino.

| Porta | Pinos (Tabela 1) | Configuração (FATO, HEX) | Uso | Caminho na placa |
|---|---|---|---|---|
| SIO1 | TXD1 = 112 (DACK1#/TXD1), RXD1 = 118 (DRQ1/RXD1) | Inicialização 0x45488 chamada de 0x42351 com 115200; `SIOCFG` = 7 (0x45587); LCR = 3 (8N1); IER = 1; divisor escrito em 0x45566-0x45577 | Console ("Starting exe...") | NÃO VERIFICADO. `componentes.md` dá IC48/IC72/J5 apenas como hipótese fraca |
| SIO0 | RXD0 = 129 (P2.5), TXD0 = 131 (P2.6) | Inicialização 0x20128 chama 0x45488 com a porta 0xF4F8; taxas 38400 ou 19200 (`portas.md`); `P2CFG` bits 5, 6 = 1 | Enlace com quadros que começam pelo byte 0x55 (`portas.md`) | DEDUÇÃO em `portas.md`: enlace com a placa de lâmpada/motor. Conector NÃO VERIFICADO |

- FATO: divisor = ((0xBDD8 / (baud >> 5)) + 1) >> 1 (0x45526-0x4553D). Para 115200 isso dá 7; para 38400 dá 20; para 9600 dá 81.
- DEDUÇÃO: com X1 = 50,000 MHz em CLK2, SERCLK = 12,5 MHz, então a taxa real do console é 12,5 MHz / (16 x 7) = cerca de 111,6 kbaud, 3,1 % abaixo de 115200. Base: SERCLK = CLK2 / 4 (lembrado do manual da Intel, não relido para esta nota) e a marcação de X1 em `componentes.md`; que X1 alimenta CLK2 é, lá mesmo, uma DEDUÇÃO. A constante da fórmula corresponde a um clock de 12,4416 MHz.
- FATO: esta imagem nunca liga o bit 2 de `PINCFG`. DEDUÇÃO: o boot block o liga; caso contrário o pino 112 levaria DACK1# e o console não teria saída.
- FATO: o canal 1 de DMA está mascarado (`DMAGRPMSK` = 2 em 0x54996), então o pino compartilhado DRQ1/RXD1 serve só como RXD1.
- FATO: nenhum acesso à unidade serial síncrona (0xF480-0xF48A). Os pinos 77, 78, 79, 98 não são usados por esta imagem.

---

## 6. Pinos de DMA

FATO-EXT: `DMACFG` = 0 escolhe os pinos DRQ0 e DRQ1 como fontes de requisição. `PINCFG` bit 4 = 0 coloca DACK0# no pino 128.

| Sinal | Pino (Tabela 1) | Evidência (FATO, HEX) | Caminho na placa |
|---|---|---|---|
| DRQ0 | 117 (DRQ0/DCD1#) | `DMACFG` = 0 em 0x54973; só o canal 0 é programado (destino em 0xF000/0xF087/0xF086, contagem em 0xF001/0xF098, requisitante em 0xF010/0xF011) em 0x5490C-0x549F2 | DEDUÇÃO: requisição da lógica da interface IM (J21, região de IC36) |
| DACK0# | 128 (DACK0#/CS5#) | CS5 desabilitado em 0x44986; registrador de modo 2 = 0xD0 (0x5498F), modo 0x48 ou 0x44 para as duas direções (0x549B5, 0x549EA) | DEDUÇÃO: strobe fly-by para a mesma lógica |
| DRQ1 / DACK1# | 118 / 112 | Canal 1 mascarado | Usados como RXD1 / TXD1 |
| EOP# / CTS1# | 113 | Não referenciado | NÃO VERIFICADO |

- FATO: a rotina fica na região do `sci` e o tratador da interrupção de fim de contagem imprime "CPU DMA OUT END" (0x548CC).
- NÃO VERIFICADO: o valor do bit 4 de `PINCFG` em tempo de execução (o boot block pode tê-lo mudado).

---

## 7. Timers e clock

FATO-EXT: `TMRCFG` bits 0/2/4 = 0 fazem os contadores usarem o prescaler interno como clock; bits 1/3/5 = 1 ligam o gate ao pino TMRGATEn. `PINCFG` bit 5 = 1 coloca TMROUT2/TMRCLK2/TMRGATE2 nos pinos 91/89/92.

| Item | Pinos (Tabela 1) | Configuração (FATO, HEX) | Notas |
|---|---|---|---|
| CLKPRS | - | 0x451D8 chamada com 0x7F2815: valor = 25.000.000 / f - 2 = 1 | DEDUÇÃO: saída do prescaler de cerca de 8,33 MHz a partir de um clock interno de 25 MHz |
| Timer 0 | TMROUT0 = 74 | 0x45228: `P3CFG` bit 0 = 1, `TMRCFG` bits 1:0 = 0, controle 0x34 (modo 2) | DEDUÇÃO: a saída vai para lógica do FPGA, porque o pino é forçado em nível alto durante toda carga de FPGA (seção 2). Uso NÃO VERIFICADO |
| Timer 1 | TMROUT1 = 75; gate em INT7/TMRGATE1 = 96 | 0x45308: `TMRCFG` bit 2 = 0, bit 3 = 1; controle 0x74 (modo 2) | FATO: a contagem é controlada pelo pino 96. Origem desse gate NÃO VERIFICADA |
| Timer 2 | TMROUT2 = 91 (ERROR#/TMROUT2) | 0x45398: `PINCFG` |= 0x20, `TMRCFG` bits 5:4 = 0; controle 0xB4 (modo 2) | Tick do kernel. Portanto, os pinos de coprocessador 89/91/92 não são sinais de coprocessador |
| CLK2 | 115 | - | DEDUÇÃO (`componentes.md`): 50 MHz vindos de X1 |

---

## 8. Reset, reboot e watchdog

- FATO: reboot por software = rotina 0x42478 (argumento 1 = frio, 2 = quente, 3 = pedido de download, tabela de saltos em 0x4262C), terminando no stub em RAM da seção 1.5, que reseta a CPU pelo bit 0 da porta 0x92.
- FATO: o motivo do reboot é guardado nos bits 0-2 de `P2LTC` (os pinos estão em modo chip-select, então o latch é uma memória livre que sobrevive a um reset só da CPU): frio = bit 2 zerado (0x4250B), quente = bit 1 zerado (0x425BC), download = bit 0 zerado (0x4257B). A inicialização preserva os bits 0-4 (0x448B3). O código de partida testa os bits invertidos em 0x42DC0, 0x42E12, 0x42E2D, 0x42E84, 0x43054, 0x377F3 e 0xB1BA4.
- FATO: nenhuma instrução da imagem carrega qualquer endereço de registrador do watchdog (0xF4C0-0xF4CA) em DX/EDX. A única coincidência de padrão de bytes (0x3CC54) é um push de ponteiro de string.
- FATO: nenhum tratador é instalado para a interrupção do watchdog (vetor 0x77) e o IR7 do escravo nunca é desmascarado.
- FATO-EXT: depois do reset, a unidade de watchdog roda como um timer livre de uso geral e pulsa WDTOUT (pino 114) periodicamente até o software mudá-la; ela só vira um watchdog travado depois de uma sequência específica de escritas.
- DEDUÇÃO: esta imagem não atende nenhum watchdog do 386EX. Se a placa ligasse WDTOUT ao RESET, a imagem seria resetada continuamente; então, ou WDTOUT não está ligado ao reset, ou o boot block para o timer. Qual dos dois: NÃO VERIFICADO.
- FATO: não se encontrou alternância periódica de nenhum bit de GPIO nos tratadores de timer examinados (0x67C4C, 0x777BC, 0x7786C, 0x2AA48). Um watchdog externo alimentado por um registrador no espaço de CS1/CS6 não foi procurado de forma exaustiva: NÃO VERIFICADO.
- FATO: caminho de economia de energia (0x33FEF-0x3401B, 0x3415A-0x34188): `PWRCON` = (antigo & 0xF6) | 6, depois P3.6 = 1, depois `hlt`. FATO-EXT: esse valor escolhe o modo idle com ready interno para o ciclo de halt.
- NÃO VERIFICADO: o que aciona o RESET (pino 110). `componentes.md` lista IC57, IC12 e IC73 como candidatos sem marcação.
- FATO: os pulsos de reset de nível de placa emitidos pelo firmware passam por registradores, não por pinos da CPU: 0x8000 bit 0 (0x44278), 0x8080 bit 0 (0x4507A), 0x8015 bit 0 e 0x8016 bit 0 (0x45136-0x45158).

---

## 9. Sinais não usados por esta imagem

FATO (nenhum acesso a registrador ou tratador encontrado): HOLD/HLDA e LOCK# (P1.5-P1.7 em modo GPIO), linhas de modem do SIO, pinos SSIO 77/78/79/98, COMCLK (pino 87), REFRESH# (os registradores de refresh 0xF4A0-0xF4A6 nunca são carregados), CS5#, INT0, INT3 e INT7 como interrupções, canal 1 de DMA.

---

## 10. Pontos em aberto e como fechá-los

1. Qual dispositivo contém o registrador 0x2C0 (IC4 ou IC36): continuidade de nCONFIG/DCLK/DATA0 do IC47 e de nCONFIG/DCLK/DATA0 do IC69 de volta a um pino do IC4 ou do IC36.
2. As quatro linhas de releitura: continuidade dos pinos 85, 104 da CPU (nSTATUS, CONF_DONE do FLEX) e 111, 132 (nSTATUS, CONF_DONE do APEX) até os pinos dos FPGAs. Isso também confere, num só passo, a inferência do pino 1 e a numeração da Tabela 1.
3. Caminho do console: continuidade dos pinos 112 e 118 até IC48/IC72/J5; espere cerca de 111,6 kbaud se X1 for mesmo 50,000 MHz em CLK2.
4. Destinos de P1.0, P1.1, P1.5, P1.3, P3.6, P3.7: continuidade dos pinos 101, 102, 107, 105, 86, 87.
5. WDTOUT (pino 114) e RESET (pino 110): rastrear os dois; verificar se estão ligados entre si.
6. Boot block: ler os primeiros 0x20000 bytes da flash daria a programação real de UCS/CS4/PINCFG.
7. CS3 (pino 125): verificar se o pino está ligado a alguma coisa.

---

## 11. Scripts (em `tools/links/`)

Todos recebem caminhos como argumentos e devem ser executados com `python3 -I`.

| Script | Finalidade |
|---|---|
| `ex_disasm.py` | Desmontar uma faixa e nomear as portas de registradores do 386EX |
| `ex_flow.py` | O mesmo, mais a resolução de ponteiros de string pelo mapa de strings da RAM |
| `ex_portsites.py` | Listar toda carga de números de porta dados, com as instruções seguintes |
| `ex_callers.py` | Encontrar quem chama uma função e mostrar os argumentos empilhados (usado para as instalações de vetores) |
| `ex_bitops.py` | Resumir as máscaras de and/or/test aplicadas a uma porta (uso por bit) |
