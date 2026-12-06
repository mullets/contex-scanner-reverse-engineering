# 40 – Placa de interface própria (USB/Ethernet) no lugar da IMDB01: desenho conceitual

Data: 6/dez/2026. Rótulos: **FATO** (fonte: endereço no firmware, arquivo ou link), **DEDUÇÃO**, **IDEIA** (sem prova, com o primeiro teste barato), **NÃO VERIFICADO**.
Endereços "HEX" seguem a convenção do repositório (offset no arquivo = HEX − 0x20000). Nada foi gravado no scanner nem no repositório.

## Resumo

1. Há três jeitos de fazer uma placa própria. O firmware pode achar que conversa com um **TSB43AA82** (FireWire), com um **NET2270** (USB 2.0 da IMFA) ou com um **ISP1181** (USB 1.1 da IMBB). Imitar o chip USB é **bem mais simples**: o próprio firmware já fala USB com o PC. Imitar o FireWire obriga a placa a fazer o papel do PC no protocolo SBP-2, e ainda exige um programa próprio no PC.
2. Achado novo: os dados de imagem passam pelo **DMA canal 0 do 386EX**, nos drivers FireWire e USB 2.0 (rotina HEX 0x5490C). Isso corrige o relatório 03, que dizia que o driver 1394 não usa o DMA da CPU. Consequência: o fluxo fica limitado a uns poucos MB/s (DEDUÇÃO). Um RP2350 com PIO, ou uma FPGA pequena, dá conta disso.
3. O NET2272 (sucessor do NET2270) tem um registrador "NET2270 legacy", feito para rodar firmware escrito para o NET2270 (FATO, driver Linux). Esse é o caminho de menor esforço, se o chip ainda existir à venda (NÃO VERIFICADO).
4. Nada disso começa sem duas coisas: a pinagem do J21 (tema 39, analisador lógico) e o log do J12. Uma placa IMEA/IMFA usada (relatório 06) continua mais barata e mais rápida que qualquer projeto próprio.
5. Esforço estimado (DEDUÇÃO): de 1 a 3 meses de fins de semana no caminho USB, e de 4 a 8 meses ou mais no caminho que imita o FireWire.

## Achados

### 1. O que o firmware espera da placa (o "contrato")

**1.1 Parte comum a qualquer placa IM** (vale para os três caminhos)
- **FATO** (`analysis/links/03-firewire-imdb-sbp2.md` §1.3 e §2.1; HEX 0x54A1C, 0x54B90): na faixa de E/S do CS0 (0x1000–0x17FF, 16 bits, 6 estados de espera; `analysis/pt-BR-raw/portas.md`), o firmware faz duas coisas. Primeiro testa um registrador de 16 bits em 0x17FE ("REG00", walking-1 e walking-0). Depois lê o **ID da placa em 0x17FC**: 0x402 = IMDB, 0x202 = IMBB (só USB 1.1), 0x701 = IMFA (FireWire + USB 2.0) etc.
- **FATO** (relatório 06 §2): o ID sozinho escolhe o driver. Nesse trecho o código não confere o modelo HP.
- **FATO** (03 §5; HEX 0xB586C, tabela 0xCEF58): no slot 1, a placa usa o **IRQ 8, vetor 0x70**. No slot 0, IRQ 5, vetor 0x0D.
- **FATO, novo** (desmontagem desta noite): a rotina HEX **0x5490C** programa o **DMA canal 0 do 386EX**. Ela escreve endereço, contagem e página (portas 0xF000/0xF001, 0xF086/0xF087, 0xF098) e o modo em 0xF00B. O modo 0x48 vai da memória para a placa; o modo 0x44 vai da placa para a memória. Quem chama:
  - o driver FireWire `dfi`, em HEX 0xBCB3D (envio, sentido memória→placa) e 0xBD1EA (recepção);
  - o driver USB 2.0 `dus` (NET2270), em HEX 0xB7EF2, 0xB7FB2, 0xB95AC, 0xB9D71, 0xB9E6E, 0xBA60F e 0xBA7AF.
  A rotina de fim de DMA ("[CPU DMA OUT END]", HEX 0x548CC) e a HEX 0x549FC mascaram o IR4 do PIC escravo.
- **DEDUÇÃO forte**: as linhas DRQ0/DACK0# (e talvez EOP#) do 386EX chegam à placa IM pelo J21. A "DMA1" do diagrama da Contex (FSG/TSM/001, Fig. 3-13) seria esse par. O relatório 03 (§4.4) só procurou acessos diretos às portas 0xF0xx e não viu a chamada a 0x5490C. A conclusão de lá ("o driver 1394 nunca programa o DMA da CPU") deve ser corrigida.
- **DEDUÇÃO** (386EX a 25 MHz, `analysis/links/01-cpu-pins-chip-selects.md`; CS0 com 6 esperas): cada ciclo de 16 bits leva uns 320 ns. Isso dá no máximo ~6 MB/s no barramento da placa IM, e menos na prática. O link com o PC não precisa passar disso.
- **DEDUÇÃO**: o 386EX roda a 5 V (relatório 01), então o J21 deve ter níveis TTL de 5 V. Uma placa com RP2350 ou FPGA de 3,3 V precisa de buffers tolerantes a 5 V (família 74LVC/74LVCH16245). A IMDB01 tem buffers IC7/IC8 que provavelmente fazem esse papel (03 §5).

**1.2 Caminho A – imitar o TSB43AA82 (o que o ONDA2 pediu)**
- **FATO** (03 §1.2): o driver usa cerca de 35 registradores de 32 bits do chip. Cada um é acessado como duas palavras de 16 bits (porta = 0x1000 + 2×registrador; +4 = metade alta). Grupos principais:
  - versão (00h);
  - controle e interrupção (08h, 0Ch, 10h);
  - acesso ao PHY e bus reset (20h, 24h);
  - estado e limpeza das FIFOs (2Ch–40h): ATF, ARF, MTQ, MRF, CTQ, CRF;
  - agentes SBP-2 (44h–5Ch);
  - montagem de pacotes (70h–78h) e leitura das FIFOs (80h–88h);
  - Config ROM (8Ch, F8h, FCh);
  - dados volumosos (90h–CCh, E4h).
- **FATO** (03 §2.2): o autoteste do boot exige três coisas no registrador 00h: a versão 0x4300820x, a inversão de endianness ao escrever FFFFFFFF e a volta ao escrever 0. Exige também o eco de walking-1 nos registradores C4h e BCh. Se falhar, sai o erro 60-85, e o boot entra no laço de falha (relatório 14).
- **FATO** (03 §4.3–4.4): o firmware é o **alvo** SBP-2. Ele espera receber do lado do cabo um ORB de LOGIN. Depois manda duas leituras para obter o EUI-64 do "PC", escreve a resposta de login e os blocos de status e recebe ORBs de comando de 11 quadlets, com o CDB SCSI.
- **DEDUÇÃO**: para imitar o chip, a placa nova precisa ser **o chip e também o PC**. Ela tem de:
  - responder aos registradores;
  - simular as FIFOs e gerar as interrupções certas (Breset, MOREnd, COREnd, AgntWr…);
  - inventar o LOGIN e responder às leituras do EUI-64;
  - colocar na CRF os comandos que chegam do PC;
  - entregar os dados por DMA.
  Do lado do PC não sobra nenhum driver pronto: só um "túnel SCSI" próprio. É o caminho mais trabalhoso.
- **IDEIA**: expor o túnel como **alvo iSCSI** (Ethernet) com um LUN do tipo 6 (scanner). Com isso o PC veria um dispositivo SCSI "de verdade". **NÃO VERIFICADO**: se o iniciador iSCSI do Windows aceita o tipo 6 e se o WIDEsystem chega até ele (por SPTI ou ASPI). Primeiro teste barato: um alvo iSCSI de software no Linux (por exemplo, o LIO com um dispositivo de passagem) apresentando um LUN do tipo 6 a um Windows. Isso se faz sem placa nenhuma.

**1.3 Caminho B – imitar a placa USB 2.0 (IMFA, chip NET2270)**
- **FATO** (HEX 0xB5E40–0xB5E79): o firmware detecta o NET2270 lendo a base+0x3A e esperando 0x5A. Depois escreve 0x23 no ponteiro de registrador (base) e lê o dado (base+2) como revisão ("USB2 chip NET2270 (%02Xh) found").
- **FATO** (driver Linux `net2272.h`/`net2272.c`, v5.10): no NET2272, o registrador 0x23 é o `CHIPREV_LEGACY` e deve valer 0x40. O próprio driver explica que ele existe para que "firmware de NET2270" rode no NET2272. O 0x1D é o SCRATCH (0x3A/2 = 0x1D, o que bate com o acesso do firmware a 0x3A). O NET2272 também tem pedido de DMA por DREQ/DACK/EOT (registrador DMAREQ 0x1C).
- **DEDUÇÃO**: um NET2272 de verdade numa placa nova, com um CPLD pequeno para o ID 0x701 e o REG00, seria uma "IMFA caseira". O firmware usaria o driver USB 2.0 dele, e o PC veria um scanner Contex USB 2.0 legítimo. **NÃO VERIFICADO**: compatibilidade de pinos e de temporização entre NET2270 e NET2272, e se o chip ainda é vendido.
- **Problema** (FATO, relatório 06 §2): o ID 0x701 também cria o **FireWire no slot 0**, que faz o autoteste do TSB43AA82. Não existe ID "só USB 2.0". **DEDUÇÃO**: a placa teria de imitar também o pedaço do TSB43AA82 que o autoteste lê (registradores 00h, BCh e C4h no endereço do slot 0, que ainda não foi achado), senão o boot dá 60-85. Além disso, o slot 0 depende de o IRQ 5 estar ligado no J21 da SUCF01 (NÃO VERIFICADO, relatório 06).

**1.4 Caminho C – imitar a IMBB (USB 1.1, chip ISP1181)**
- **FATO** (relatório 06 §2): o ID 0x202 (IMBB) carrega **só** o driver USB 1.1, no slot 1, o mesmo slot da IMDB. Não há FireWire no slot 0, então o problema da seção 1.3 não existe aqui.
- **IDEIA**: um RP2350 imitaria os registradores do ISP1181 (o datasheet da NXP é público) e usaria a **própria porta USB full-speed** dele para falar com o PC. Seria um único chip principal.
- **Limite**: USB 1.1 dá cerca de 1 MB/s na prática. A Contex vendeu modelos USB 1.1 (Chameleon/Cougar) com este mesmo firmware, então o scanner deve aguentar um PC lento. **DEDUÇÃO**: ele digitalizaria mais devagar, mas funcionaria. **NÃO VERIFICADO**: se o WIDEsystem aceita o ID HP pelo USB (mesma dúvida do relatório 06).

### 2. Hardware possível

| Bloco | Opção | Por quê | Rótulo |
|---|---|---|---|
| Barramento do 386EX | **RP2350B** (48 GPIO, PIO) | Um ciclo de ~320 ns dá ~48 ciclos de PIO a 150 MHz. Projetos como o PicoGUS já imitam placas ISA com o RP2040. | DEDUÇÃO |
| Barramento (alternativa) | FPGA pequena: **iCE40** (UP5K/HX4K) ou Gowin (Tang Nano 9K) | Registradores em RAM interna, leitura com tempo garantido. É a opção segura se o 386EX não esperar o sinal READY#. | DEDUÇÃO |
| Risco de tempo | O dado precisa estar no barramento ~200 ns depois do RD#. Com o RP2350 isso é apertado, se a resposta depender de software. | Conferir se o CS0 aceita READY# externo (configuração de chip-select do 386EX). | NÃO VERIFICADO |
| Níveis | 74LVC(H)16245 alimentado em 3,3 V | Entradas toleram 5 V; saída de 3,3 V passa no limiar TTL de 2,0 V. | DEDUÇÃO |
| Link com o PC | USB FS nativo do RP2350 (caminho C); FT232H em FIFO síncrona (USB 2.0, até ~40 MB/s); Ethernet W5500 ou LAN8720 | Qualquer uma passa dos poucos MB/s que o DMA entrega, menos o USB FS. | DEDUÇÃO |
| Alimentação | 5,3 V e 3,3 V do J2 da IMDB (relatório 06) | O nosso 3,3 V medido é 2,9 V: corrigir a fonte antes. | FATO (relatório 06) |
| Placa | PCBWay, 4 camadas, formato da IMDB01 | Medir a IMDB01 e o conector do J21 antes de desenhar. | DEDUÇÃO |

### 3. Esforço e riscos (DEDUÇÃO, para uma pessoa em fins de semana)

| Etapa | A (imitar FireWire) | B (IMFA com NET2272) | C (IMBB com RP2350) |
|---|---|---|---|
| Pré-requisito: pinagem do J21 + log do J12 + captura do barramento (tema 39) | 2–4 fins de semana | igual | igual |
| Lógica na placa | Muito grande: ~35 registradores, 8 FIFOs, interrupções, DMA e o SBP-2 do lado do PC | Pequena: CPLD de ID + falso autoteste do slot 0 | Média: modelo dos registradores do ISP1181 + ponte para o USB nativo |
| Software no PC | Programa próprio (ou iSCSI, sem prova) | Nenhum, se o WIDEsystem aceitar | Nenhum, se o WIDEsystem aceitar |
| Peça crítica | nenhuma obsoleta | NET2272 (disponibilidade NÃO VERIFICADA) | nenhuma obsoleta |
| Total | 4–8 meses ou mais | 1–2 meses, se houver o chip | 1–3 meses |
| Maior risco | tamanho do trabalho; driver de PC | chip; slot 0 e IRQ 5 na SUCF01 | tempo de leitura; velocidade baixa; WIDEsystem com ID HP |

Riscos comuns:
- Ligar algo errado no J21 pode danificar a SUCF01. Usar só a segunda placa principal e alimentação limitada nos primeiros testes.
- O erro 60-83 ("IMx, wrong board version installed") existe, mas não se sabe quando dispara (relatórios 06 e 14).
- Nada disso resolve o problema de partida (J18) nem o 3,3 V baixo.

## O que isso muda para a CAMP

1. **Não começar a placa agora.** A ordem é: (a) log do J12; (b) se o Code 10 continuar, testar uma estação com FireWire TI (já planejado); (c) procurar uma IMEA/IMFA usada (relatório 06). A placa própria só vale se as três falharem.
2. **Corrigir o relatório 03 §4.4** no repositório (quando o Rafael quiser): o driver 1394 usa o DMA canal 0 do 386EX por meio da rotina HEX 0x5490C. Isso também entra na captura do tema 39: **incluir DRQ0, DACK0# e EOP# nos canais do analisador**, além de CS0#, RD#, WR#, INT4 e D0–D15.
3. **Se for fazer, começar pelo caminho C (IMBB falsa com RP2350)**:
   - primeiro teste barato: uma placa que só devolve o ID 0x202 em 0x17FC e passa no teste do REG00. O console do J12 deve mostrar "IMBB board with USB 1.1 present". Isso prova o barramento e a decodificação antes de escrever qualquer código USB.
   - depois imitar o ISP1181 aos poucos, guiado pelas mensagens "ISP1181:" e "dus/pus" do console.
4. **Caminho B em paralelo e sem custo**: procurar o NET2272 em lojas no Brasil e na PCBWay (serviço de peças). Se existir, vira a "IMFA caseira", mas só depois de achar o endereço do slot 0 no firmware e confirmar o IRQ 5 no J21.
5. **O caminho A (imitar o FireWire) fica como último recurso.** O teste do iSCSI pode ser feito sem placa, num PC com Linux, se alguém quiser explorar a ideia.
6. Peças só depois do teste do ID: placa RP2350B, dois 74LVCH16245, conector igual ao do J21, PCB na PCBWay. Preços NÃO VERIFICADOS.

## Fontes

- Firmware HP 6G_1094 (arquivo do fabricante, análise local, não publicado). Desmontagem desta noite com `tools/links/fwq.py`: HEX 0x548CC, 0x5490C, 0x549FC, 0xBCB3D, 0xBD1EA, 0xB5E40–0xB5E79; quem chama 0x5490C e 0x549FC; strings "dus …", "pus …", "NET2270:", "ISP1181:".
- Repositório: `analysis/links/03-firewire-imdb-sbp2.md` (registradores, autoteste, SBP-2, slots e IRQs); `analysis/links/01-cpu-pins-chip-selects.md` (386EX a 25 MHz); `analysis/pt-BR-raw/portas.md` (CS0); `docs/pt-BR/sem-firewire.md` (caminho 3).
- Relatórios desta pasta: 06 (placas IM, IDs, slots, J2, 3,3 V), 14 (laço de falha, erro 60-85).
- TI TSB43AA82 (interface de host de 16/8 bits até 40 MHz; DMA "bulky"): https://www.mouser.com/datasheet/2/405/texas%20instruments_tsb43aa82-1209126.pdf e https://www.ti.com/lit/gpn/TSB43AA82A
- NET2270 (datasheet): https://www.farnell.com/datasheets/390081.pdf ; NET2272: https://docs.broadcom.com/doc/NET2272r1A_data_book_v1.92_31Oct05.pdf
- Driver Linux NET2272 (registrador "NET2270 legacy" 0x23 = 0x40, SCRATCH 0x1D, DMAREQ 0x1C): https://github.com/torvalds/linux/blob/v5.10/drivers/usb/gadget/udc/net2272.c e `net2272.h` (mesma pasta)
- Precedente de RP2040 imitando placa de barramento antigo: PicoGUS, https://github.com/polpo/picogus (citado de memória como exemplo; não conferido nesta noite)
