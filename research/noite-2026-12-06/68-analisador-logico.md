# 68 – Analisador lógico barato: o que comprar no Brasil e como usar no J12 e no RESET

Pesquisa de 6/dez/2026 (madrugada). Só leitura. Nada foi comprado.
Complementa `19-console-serial.md`, `20-osciloscopio-partida.md`, `23-sucf01-partida.md`, `39-j21-captura.md` e `repo/research/j12-console/`. Não repito o que já está lá (cabo FTDI, MAX3232, pinos do IC48, teste do pino 110).

## Resumo

1. Compre só o **clone Saleae de 8 canais e 24 MHz** (chip FX2), com o programa grátis **PulseView**. Custa de R$ 75 a R$ 166 no Brasil. DSLogic (~R$ 2 mil) não se justifica agora.
2. Ele **não substitui** o osciloscópio: não mostra rampa, ruído nem tensão intermediária. Ele **soma**: 8 sinais ao mesmo tempo, gravação longa e leitura automática da serial do console.
3. A melhor captura para a partida: trilhos (com divisor), RESET (pino 110), a saída serial da CPU e os LEDs da SUC, na mesma tela, partida boa contra partida ruim.
4. **Nunca** ligue o analisador direto no J12 (−5,6 V) nem em sinais acima de 5,25 V. Use o lado lógico do IC48 ou a saída do módulo MAX3232, e divisor para 5V_CAM e 12V_CAM.
5. Vale comprar junto com o osciloscópio: é barato e serve também para o teste da interrupção do J21. Mas **não é essencial para segunda**: o teste-chave (pino 110) se faz com multímetro.

---

## Achados

### A. Opções e preços (lojas no Brasil)

| Opção | O que é | Preço visto | Rótulo e fonte |
|---|---|---|---|
| Clone Saleae 8 ch / 24 MHz | Chip Cypress CY7C68013 (FX2), buffer 74HC245, sem memória própria (manda tudo pela USB) | Eletrogate R$ 74,90 (**indisponível** na página em 4/dez); Shopee R$ 99,75 no Pix; Mercado Livre R$ 109; Magalu R$ 112,40; Proesi R$ 165,66 | FATO (páginas: [Eletrogate](https://www.eletrogate.com/analisador-logico-usb-8-canais-24mhz), [Mercado Livre](https://www.mercadolivre.com.br/analisador-logico-8-canais-interface-usb-saleae-24mhz/up/MLBU3580949606), [Shopee](https://shopee.com.br/Analisador-L%C3%B3gico-8-Canais-Interface-Usb-Saleae-24mhz-i.311833730.12887360849), [Magalu](https://www.magazineluiza.com.br/analisador-logico-8-canais-c-interface-usb-saleae-logic-8ch-generico/p/jbj830k36k/cj/cdnl/), [Proesi](https://www.proesi.com.br/analisador-logico-usb-24mhz-8-canais-compativel-com-saleae.html)). Estoque e origem do envio: conferir na hora |
| Faixa de tensão do clone | −0,5 V a 5,25 V, limiar fixo | — | FATO ([sigrok, MCU123 Saleae Logic clone](https://sigrok.org/wiki/MCU123_Saleae_Logic_clone)). Vale para esse modelo; outros clones podem variar (NÃO VERIFICADO) |
| Raspberry Pi Pico 2 + firmware LogicAnalyzer | 24 canais, 100 MS/s, 32 mil amostras, gatilho por borda e padrão | Pico 2: R$ 99 (MakerHero no Mercado Livre), R$ 119,90 (Cellmaster) | FATO ([gusmanb/logicanalyzer](https://github.com/gusmanb/logicanalyzer); [Mercado Livre](https://lista.mercadolivre.com.br/pico-2-rp2350); [Cellmaster](https://www.cellmaster.com.br/produtos/placa-de-desenvolvimento-raspberry-pi-pico-2-rp2350-usb-c/)) |
| DSLogic Plus | 16 canais, até 400 MHz em 4 canais, com memória | R$ 1.999 (Mercado Livre) | FATO ([Mercado Livre](https://lista.mercadolivre.com.br/dslogic-plus)) |

- **DEDUÇÃO**: o clone FX2 é o certo para a CAMP agora. Os sinais da partida e do console são lentos (o mais rápido é a serial, bit de 8,96 µs). 24 MHz sobra.
- **DEDUÇÃO**: como o clone não tem memória e manda tudo pela USB, ele grava **vários segundos** a 1–2 MS/s sem problema (limite é a RAM do PC). É o que a partida pede: do encaixe do J18 até o primeiro texto do console.
- **DEDUÇÃO**: o Pico só ganha do clone com muitos canais e alta velocidade (J21, tema 39). As 32 mil amostras dão janelas curtas, ruins para a partida. Fica para depois.
- **NÃO VERIFICADO**: as entradas do Pico 1 (RP2040) são de 3,3 V e não aceitam 5 V. Se usar Pico, ponha divisor ou resistor em série em cada sinal de 5 V.

### B. O console J12 com o analisador

- **FATO** (repo `research/j12-console/01-hardware-e-adaptador.md`): J12 tem nível RS-232 (−5,6 V medido); console ~111 607 baud, 8N1; IC48 é provável transceptor família 3222.
- **DEDUÇÃO**: o analisador decodifica UART em **qualquer** taxa (no PulseView se digita 111607). Não sofre o problema de 115 200 dos cabos CH340/CP2102.
- Dois jeitos seguros de pegar a serial:
  1. **Lado lógico do IC48** (0–5 V). No 3222 TSSOP-20 a entrada lógica do transmissor é T1IN (13) ou T2IN (12). **NÃO VERIFICADO** qual deles é o TX da CPU e se o lado lógico é 5 V ou 3,3 V: medir com multímetro e confirmar por continuidade antes de soldar fio.
  2. **Saída do módulo MAX3232** (R$ 9,80, já indicado no repo), com o J12 ligado na entrada RS-232 dele. O analisador lê o pino RX lógico do módulo. Mais fácil, sem solda na SUC.
- **DEDUÇÃO**: o ganho real não é "ler o texto" (o cabo FTDI já faz isso). É ver **quando** o primeiro byte sai, na mesma escala de tempo do RESET e dos trilhos. Se numa partida ruim o RESET libera e nenhum byte sai, a CPU travou depois do reset.

### C. Captura sugerida para a partida (8 canais)

| Canal | Sinal | Cuidado | Rótulo |
|---|---|---|---|
| 0 | +5 (laço vermelho) | 5,03–5,1 V: no limite de 5,25 V. Ponha 10 kΩ em série | DEDUÇÃO |
| 1 | +3 (alça prata) | Direto | DEDUÇÃO |
| 2 | 5V_CAM | 5,27–5,3 V: **acima** de 5,25 V. Divisor 10 k / 10 k | DEDUÇÃO |
| 3 | 12V_CAM | Divisor 10 k / 4,7 k (dá ~3,9 V) | DEDUÇÃO |
| 4 | RESET da CPU, pino 110 (confirmar 109/110 como no relatório 23) | 0–5 V. 10 kΩ em série. Lembre: ativo **alto** | FATO do pino e polaridade: `23-sucf01-partida.md` |
| 5 | TX da CPU (lado lógico do IC48 ou saída do MAX3232) | Decodificar UART 111607, 8N1 | DEDUÇÃO |
| 6–7 | Dois LEDs de depuração da SUC (lado do resistor que vai ao chip) | O manual diz que os LEDs só servem para depuração. Mesmo assim, padrão diferente entre partida boa e ruim é pista | FATO do manual: `19-console-serial.md` A5. Uso: DEDUÇÃO |

- Taxa: 2 MS/s, 10 segundos. Gatilho: subida do canal 1 (+3).
- Terra: pad GND5 ou aba do IC76 (`20-osciloscopio-partida.md`).
- **DEDUÇÃO**: o limiar fixo transforma rampa lenta em "0 ou 1". Isso basta para medir a **ordem** e o **atraso** entre os trilhos e o RESET. A **forma** da rampa (degrau, oscilação, nível no meio) é trabalho do osciloscópio.

### D. Riscos

- **DEDUÇÃO**: o terra da USB do analisador liga o GND do scanner ao terra do PC. Mesma regra do osciloscópio USB: notebook **na bateria**, carregador fora (`20-osciloscopio-partida.md`, item 7).
- **DEDUÇÃO**: nada no lado primário da fonte, nada no J12 direto, nada acima de 5,25 V sem divisor.
- **DEDUÇÃO**: ponteiras tipo "garra de teste" escorregam em pinos finos. No pino 110 (passo fino do 386EX), prefira fio fino soldado num resistor ou via vizinha (mesma ideia do tema 39).

### E. Alternativa grátis com o que já existe

- **DEDUÇÃO**: o ESP32 do `tools/esp32-monitor` pode registrar o RESET e os LEDs com resolução de milissegundos. Pega a ordem dos eventos, mas não decodifica a serial ao mesmo tempo e não aceita 5 V nas entradas (precisa de divisor). Serve se o analisador atrasar.

---

## O que isso muda para a CAMP

1. **Segunda (7/dez)**: não depende do analisador. Faça o teste do pino 110 com multímetro (`23-sucf01-partida.md` §3.4 item 6) e o console com o cabo FTDI.
2. **Comprar junto com o osciloscópio**: 1 clone Saleae 8 ch FX2 (R$ 75–110, escolher loja com estoque e envio do Brasil) + um jogo de garras de teste e jumpers. Total estimado R$ 100–150. DEDUÇÃO.
3. **Instalar antes**: PulseView (sigrok) no notebook. No Windows, o clone precisa do driver WinUSB pelo Zadig (NÃO VERIFICADO nesta pesquisa; consta da documentação do sigrok).
4. **Primeiro teste barato**: ligar só o canal 5 (saída RX do módulo MAX3232) e o terra, numa partida boa. Se o PulseView decodificar texto legível a 111607, o analisador está validado. Depois somar RESET e trilhos e comparar com uma partida ruim.
5. **Não comprar agora**: DSLogic (R$ 2 mil) e Pico. O Pico 2 (R$ 99) entra só se o tema 39 (J21) for adiante.

## Fontes

- Eletrogate, analisador 8 ch 24 MHz: https://www.eletrogate.com/analisador-logico-usb-8-canais-24mhz
- Mercado Livre, analisador 8 ch: https://www.mercadolivre.com.br/analisador-logico-8-canais-interface-usb-saleae-24mhz/up/MLBU3580949606
- Shopee: https://shopee.com.br/Analisador-L%C3%B3gico-8-Canais-Interface-Usb-Saleae-24mhz-i.311833730.12887360849
- Magalu: https://www.magazineluiza.com.br/analisador-logico-8-canais-c-interface-usb-saleae-logic-8ch-generico/p/jbj830k36k/cj/cdnl/
- Proesi: https://www.proesi.com.br/analisador-logico-usb-24mhz-8-canais-compativel-com-saleae.html
- sigrok, clone FX2 (tensão, chips, sem memória): https://sigrok.org/wiki/MCU123_Saleae_Logic_clone
- gusmanb/logicanalyzer (Pico): https://github.com/gusmanb/logicanalyzer
- Pico 2 no Brasil: https://lista.mercadolivre.com.br/pico-2-rp2350 ; https://www.cellmaster.com.br/produtos/placa-de-desenvolvimento-raspberry-pi-pico-2-rp2350-usb-c/
- DSLogic Plus no Brasil: https://lista.mercadolivre.com.br/dslogic-plus
- Arquivos locais: `/home/claude/repo/research/j12-console/01-hardware-e-adaptador.md`; `/home/claude/agents/noite/19-console-serial.md`, `20-osciloscopio-partida.md`, `23-sucf01-partida.md`, `39-j21-captura.md`
