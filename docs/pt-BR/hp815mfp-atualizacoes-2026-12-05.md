# HP Designjet 815mfp: atualizações de 5/dez/2026

Fotos novas do dono (etiqueta, painel, chave de configuração, placa de câmera, placa FireWire do PC original) e cinco análises estáticas que ligam o firmware aos componentes da placa. O trabalho de firmware é **só estático**: nada das seções 5 e 6 foi medido no scanner. As fotos estão em [hardware/photos](../../hardware/photos/).

## 1. Etiqueta

- **FATO** (foto): a etiqueta diz **Contex, GB67M, Made in Denmark**, UL Listed I.T.E. E125496.
- **FATO** (manual de serviço): `GB67D` é o Cougar 36 / Cougar 36 Plus. A variante `M` não está na lista do manual.
- **FATO** (foto): a régua do scanner marca 42".
- **DEDUÇÃO**: GB67M é a variante OEM para a HP da plataforma Cougar 36, com área de leitura maior. Não confirmado.
- Ano de fabricação: não aparece na parte fotografada da etiqueta.

## 2. Painel: nomes dos LEDs

O painel HP tem disposição diferente do desenho Contex do manual, então nomeamos os LEDs por posição e tratamos a função como dedução até testar.

| Nome | Posição | Na foto | Função provável (manual 7.2) |
|---|---|---|---|
| **L1** | ao lado da tecla liga/desliga | verde | Power (verde/vermelho) |
| **L2** | meio, ícone de figura | apagado | Diagnostic (só vermelho) |
| **L3** | ícone de ampulheta | amarelo | Wait (amarelo) |
| **L4** | embaixo à esquerda, ícone de folha | vermelho | Ready (verde/vermelho, acompanha o papel) |

**Hipótese a testar**: se L4 for o Ready, L4 vermelho fixo sem papel significa "guia de originais em posição de espessura estendida" (manual 7.2); nessa condição o Wait pisca e o manual manda baixar a guia. Isso bate com o aviso "Lower original guide plate" do programa de teste. O defeito seria então o caminho do sensor da guia, não uma câmera. Foto parada não decide; um vídeo de 30 s e inserir uma folha (L4 deve mudar de cor se for o Ready) decidem.

## 3. Chave de configuração (ao lado do leitor de cartão)

Lida em duas fotos escuras, considerando ON o lado marcado "ON". Confiança média.

| Pos | Serigrafia | Leitura |
|---|---|---|
| 1 | SCSI ID | ON |
| 2 | SCSI ID | OFF |
| 3 | SCSI ID | ON |
| 4 | SCSI0 TERM. | ON |
| 5 | SCSI0 SYNC. OFF | OFF |
| 6 | SCSI1 SYNC. OFF | ilegível |
| 7 | BOOT MODE | OFF |
| 8 | TEST MODE | OFF |

O que as notas anteriores chamavam de "SW7" é a posição 7 desta chave. Não mexa em nenhuma posição.

## 4. Placa FireWire do PC original

PCI, três portas, **VIA VT6306** (código de data 0531 = semana 31 de 2005), regulador LM2574 para a alimentação do barramento. (FATO, foto.) O código de data sugere montagem a partir de meados de 2005 (DEDUÇÃO). A foto não diz se a placa funciona.

## 5. Ligação firmware ↔ hardware (análise estática)

Relatórios completos em inglês, cada um com resumo em português e rótulos FACT / DEDUCTION / UNVERIFIED:

| Relatório | Pontos principais |
|---|---|
| [01 Pinos da CPU e chip-selects](../../analysis/links/01-cpu-pins-chip-selects.md) | CS0 = E/S 0x1000-0x17FF (placa de interface, J21); CS1 = 0x200-0x2FF; CS2 = 0x600 (buffer duplo); CS6 = 0x8000-0xBFFF (registradores nas FPGAs). As linhas de configuração das FPGAs saem de um registrador externo em 0x2C0, não de GPIO da CPU. Só os retornos chegam a pinos da CPU: FLEX nSTATUS pino 85, CONF_DONE pino 104; APEX nSTATUS pino 111, CONF_DONE pino 132. DMA canal 0 (pino 117) e INT1/INT4 (pinos 82/93) atendem a placa de interface. Nenhum acesso a watchdog |
| [02 Registradores e periféricos](../../analysis/links/02-fpga-registers-peripherals.md) | Os registradores 0x240-0x2E0 existem antes da carga das FPGAs, logo ficam em lógica não volátil (IC4/IC36 ou registradores discretos). Os LEDs do painel saem em série por 0x240 (bit 15 dado, bit 10 clock); as teclas voltam por 0x280 bit 3. Sensores de papel: 0x280 bits 6-9, ativos em nível baixo; **o bit 8 é o sensor de espessura estendida (guia levantada)**. Lâmpada = 0x250 bit 2 (0 = ligada) |
| [03 FireWire / SBP-2](../../analysis/links/03-firewire-imdb-sbp2.md) | A ROM de configuração é respondida pelo chip sozinho; o login precisa que uma interrupção chegue à CPU, e o autoteste da partida (60-85) não testa essa interrupção. Login, INQUIRY e TEST UNIT READY não dependem do estado de erro do scanner; os comandos de trabalho retornam CHECK CONDITION enquanto houver erro de hardware travado. Após um reset do barramento, 20 s sem comando fazem o scanner reinicializar e resetar o barramento de novo, em laço. O CRC do bloco de identificação é calculado sobre tamanho errado |
| [04 Câmeras e caminho da imagem](../../analysis/links/04-cameras-image-path.md) | A detecção de câmera é um teste de eco por slot (bits de slot na porta 0x8002). O 30-14x dispara com mais de 200 ganhos saturados seguidos ou 1500 no total, isto é, pixel do perfil abaixo de 1/4 do alvo. A verificação para na primeira câmera que falha, então 30-141 sozinho indica que a câmera A passou. 30-141 pisca o **Wait** 2x; erro de placa de câmera (40-xx) pisca o **Ready** 2x. A correção não confere se a lâmpada acendeu |
| [05 Boot, flash, reset, serial](../../analysis/links/05-boot-flash-reset-serial.md) | O pacote traz o aplicativo e um estágio monitor de 16 bits, não o bloco de boot. Flash: blocos de parâmetros em 0x000000 e 0x010000, aplicativo em 0x020000, boot a partir de cerca de 0x1D0000. **A SafeRam não está na flash: é uma EEPROM I2C tipo 24C16** (IC12 é o candidato). Console = SIO1 para TX e RX (pinos 112/118), divisor 7: cerca de 111,6 kbaud com oscilador de 50 MHz, não 115200 exatos. Nada é impresso antes de a tarefa de erro rodar, então travamento cedo é silencioso |

### Correções às notas anteriores

- **J12**: o relatório 05 argumenta que o IC48 (TSSOP-20 com quatro capacitores em volta) parece um transceptor RS-232 e que −5,6 V no J12 bate com linha TX em repouso. Isso faz do J12 o **principal candidato a console**, o contrário do nosso "provavelmente não" anterior. As duas coisas são dedução; o osciloscópio no J12 durante a partida decide (esperar rajadas com bit perto de 8,96 µs).
- **Taxa**: cerca de 111,6 kbaud calculados, 3 % abaixo de 115200. Um terminal em 115200 costuma funcionar, mas pode mostrar caracteres errados de vez em quando.
- **IC47**: a leitura da foto é `EPF6016ATC100-3`. Resumos anteriores diziam EPF6010A.
- **Sem watchdog**: uma CPU que saia mal do reset não é recuperada por nada. Compatível com o sintoma do painel apagado, não é prova.
- **SafeRam**: um "backup da flash" não a cobre; a EEPROM precisa ser lida à parte.

## 6. O que isso acrescenta ao roteiro de bancada

1. Vídeo do painel citando L1-L4; inserir uma folha para identificar o L4.
2. Conferir o sensor da guia (espessura estendida) e seu mecanismo antes de qualquer coisa de câmera.
3. Em partida falha, com o osciloscópio: RESET (pino 110, ativo alto) e os quatro pinos de status/done das FPGAs (85, 104, 111, 132), medidos numa via ou componente passivo, nunca no pino.
4. Osciloscópio no J12 na partida (ponta 10x, sem adaptador ligado).
5. No Linux, deixar `dmesg -w` rodando 2 minutos e procurar resets de barramento a cada ~20 s.
6. Três resultados no FireWire: não enumera (hardware); enumera sem login (caminho da interrupção / J21); login funciona (o FireWire está bom, o driver tropeça no erro travado).
