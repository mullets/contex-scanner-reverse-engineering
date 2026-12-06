# 47 — Religamento automático do J18 (ESP32 + MOSFET)

Onda 2, madrugada de 6/dez/2026. Só leitura e pesquisa. Nada foi montado nem medido.
Lidos antes: REGRAS.md, ONDA2.md, relatórios 12, 19 e 24; `tools/esp32-monitor/scanner_monitor.ino`; `tools/console/esp32_j12_bridge/esp32_j12_bridge.ino`; `research/j12-console/02`; `analysis/links/05`; `design/psu-v2/01` e `06`; `docs/pt-BR/hp815mfp-registro-de-testes.md`.
Não repito o T8 (relé de partida atrasada) do relatório 24. Aqui ele vira ponto de partida.

Rótulos: **FATO** (fonte citada), **DEDUÇÃO**, **IDEIA** (sem prova, com o teste barato que confirma), **NÃO VERIFICADO**.

## Resumo

1. É viável: um "extensor" do J18 (plugue e tomada Mini-Fit Jr de 8 vias) com MOSFETs no lado positivo, comandado por um ESP32 que escuta o console J12. Se não aparecer texto em X segundos, ele corta, espera e religa. No máximo 5 vezes, depois desiste e avisa.
2. **Só vale a pena se o T8 (atraso fixo de 2 s) NÃO der 20/20.** Se o atraso sozinho resolver, fique com o relé temporizado: é mais simples e não põe programa no caminho da energia.
3. O maior valor talvez nem seja o conserto. É virar **bancada automática**: 100 partidas numa tarde, com taxa de sucesso medida para cada condição (PPQ, ATX, atraso, rampa).
4. Regra de ouro: **só cortar se o console estiver totalmente mudo.** Depois do primeiro byte, nunca cortar. Isso evita cortar no meio da gravação da EEPROM (SafeRam).
5. Não fazer antes de: mapear a pinagem do J18, confirmar que a falha é "console mudo" e saber a corrente da placa. Nunca usar módulo MOSFET de Arduino (eles cortam o negativo).

---

## Achados

### A. O que já sabemos e serve de base

| Item | Rótulo e fonte |
|---|---|
| O scanner só liga reencaixando o J18; com a ATX liga de primeira | FATO, `docs/pt-BR/hp815mfp-registro-de-testes.md`, linhas 3 e 5 |
| A placa de interface recebe 3,3 V direto da fonte, por cabo próprio (J2) | FATO, `design/psu-v2/01-requirements.md`, seção 3 |
| A LME pega seus fios por derivação no meio do chicote, antes do J18 | DEDUÇÃO, relatório 12, seção G. Portanto, tirar o J18 desliga só a SUC |
| Pinagem do J18 não publicada; hipótese 3,3 / GND / 5,3 / 12 V | FATO (ausência) e DEDUÇÃO, relatório 12, seções D e G |
| Mini-Fit Jr não foi feito para encaixar ou desencaixar com tensão | FATO (desenho Molex), relatório 12, linha 61 |
| Firmware sem watchdog: CPU que sai mal do reset fica parada até cortar a energia | FATO, `analysis/links/05`, seção 2.4 |
| Nada sai no console antes da tarefa de erro. Travamento cedo é silencioso. Primeira linha: `Starting exe...` | FATO, `analysis/links/05`, seção 2; `research/j12-console/02`, seção 4, linha 1 |
| Logo depois, a partida lê a EEPROM e atualiza o contador de partidas frias (`dst No. of cold-boots updated`) | FATO, `research/j12-console/02`, seção 4, linhas 6 e 12 |
| Já existem dois programas de ESP32: monitor de trilhos (divisores em GPIO34/35) e ponte do J12 (UART2 a 111 607 baud, via MAX3232) | FATO, `tools/esp32-monitor`, `tools/console/esp32_j12_bridge` |
| A psu-v2 rejeitou microcontrolador no caminho de proteção e prevê "ciclo de energia limpo" por botão, com ≥ 1 s desligado e trilhos descarregados | FATO, `design/psu-v2/06`, seções 3.1 e resumo; R-RAMP-06 em `01` |

### B. Peças e fatos externos

- **FATO**: o IRLB8721 (N, 30 V, TO-220) tem Rds(on) máximo de 8,7 mΩ com 10 V no gate e 16 mΩ com 4,5 V; limiar de gate de 1,35 a 2,35 V. https://www.infineon.com/assets/row/public/documents/24/49/infineon-irlb8721-datasheet-en.pdf ; resumo em https://components101.com/mosfets/irlb8721-mosfet-pinout-datasheet
- **FATO**: os módulos MOSFET comuns de Arduino (IRF520) são chave do lado baixo: cortam o negativo da carga. https://envistiamall.com/blogs/learn/irf520-24v-mosfet-driver-module-user-guide
- **FATO**: no ESP32 clássico, GPIO 0, 2, 4, 12 e 15 são pinos de "strapping" e têm estado imposto na partida. Não usar para comandar a chave. https://pcbcool.com/technical-guides/esp32-gpio-pinout-guide/

### C. Como montar (DEDUÇÃO, desenho conceitual)

**C1. Onde cortar: extensor no J18**
- Cabo curto: tomada Mini-Fit Jr 2x4 de um lado (recebe o plugue original), plugue 2x4 do outro (vai à placa). Nada é cortado no chicote original. Desfaz em 10 s.
- Copia exatamente o gesto que hoje funciona (tirar e pôr o J18), sem desgastar o conector.
- **O terra passa direto, sem chave.** Cortar o terra cria retorno por sinais e pelo cabo FireWire (relatório 24, notas do T8).
- A alternativa (cortar na saída da fonte, todos os trilhos) é mais limpa contra alimentação reversa, mas exige 10 A por trilho e carga de teste na PPQ (relatório 24, T7/T8).

**C2. Chave**
- 3,3 V e 5,3 V: um N-MOSFET de nível lógico (IRLB8721 ou parecido) **no lado positivo**, em seguidor de fonte. O gate é puxado para o **12 V da própria fonte**, que já está presente antes do J18. Com o 12 V, o gate fica 8,7 V acima no trilho de 3,3 V e 6,7 V acima no de 5,3 V. Isso basta para o MOSFET conduzir por completo.
- 12 V (se estiver no J18): um P-MOSFET pequeno, com gate puxado ao terra por transistor.
- Desligado por padrão: resistor entre gate e fonte (47–100 kΩ). Se o ESP32 morrer ou estiver sem energia, a chave fica aberta.
- Comando: GPIO do ESP32 (25, 26, 27, 32 ou 33) → NPN (BC337) → PNP (BC327) com emissor no 12 V → resistor → gates. Um capacitor no gate dá **rampa de 2 a 5 ms, sempre subindo**, parecida com a ATX e com o reencaixe.
- **Chave de desvio manual** em paralelo (ou jumper) para usar o scanner sem o ESP32.
- Fusível de lâmina por trilho depois da chave.
- **Queda de tensão (conta)**: com 5 A e 8,7–16 mΩ, a queda é de 45 a 80 mV. O 3,3 V tolera só ±0,1 V (`design/psu-v2/01`, R-V). Se a corrente medida passar de ~5 A, ponha dois MOSFETs em paralelo. **A corrente real da SUC não foi medida** (questão aberta 8).
- **NÃO VERIFICADO**: área de operação segura do MOSFET na rampa, que depende da capacitância de entrada da SUC (desconhecida). Com rampa de poucos ms deve ficar folgado; confirmar com a curva SOA do datasheet quando a capacitância for estimada.

**C3. Como o ESP32 sabe que falhou**
1. **Console J12 (principal)**: reaproveitar a ponte (MAX3232 em 3,3 V, só a linha de recepção). Critério: nenhum byte em T segundos depois de fechar a chave = falha.
2. **LED do painel por luz (reserva)**: fototransistor ou LDR colado no LED, sem ligação elétrica. Útil no Hawk, cujo console é outro (placa SUF; relatório 19, A10). Ressalva: o painel acende tarde (`analysis/links/05`, passo 12), então o tempo de espera é maior.
3. **IDEIA**: corrente do 5,3 V (sensor INA226 com resistor de 2 mΩ). CPU travada e CPU rodando devem puxar correntes diferentes. Teste barato: medir com o multímetro na faixa de 10 A, uma partida boa e uma ruim.
- O ESP32 também liga os divisores do monitor atual antes e depois da chave. Assim ele vê se a fonte está ligada, grava a rampa e confere se o trilho descarregou.

**C4. Lógica**
```
espera a fonte (12 V e 5,3 V firmes) + 2 s
tentativa = 1
laço:
  fecha a chave (rampa de 2–5 ms)
  se chegar QUALQUER byte no console em até T s -> DESARMA para sempre
     (não corta mais até a fonte ser desligada) e registra "ok na tentativa n"
  senão: abre a chave; espera trilhos < 0,3 V e pelo menos 2 s
     tentativa++; se tentativa > 5 -> desiste, LED vermelho, registra "falha"
```
- T: começar com 15 s e ajustar. O tempo real até `Starting exe...` é desconhecido. **DEDUÇÃO**: deve ser de poucos segundos, porque a cópia para a RAM é de ~400 KB. Medir em 10 partidas boas e usar 3 vezes o maior valor.
- Cada linha do registro: hora, tentativa, tempo até o primeiro byte, rampa de 3,3 V e de 5,3 V. Isso já é a estatística que falta para o relatório 24.

**C5. Custo aproximado** (lojas no Brasil; preço não conferido nesta rodada)
ESP32 DevKit e MAX3232 já previstos; 2–3 MOSFETs, transistores, resistores e capacitores, fusíveis de lâmina, 2 conectores Mini-Fit Jr 2x4 e terminais (onde comprar: relatório 28). Ordem de R$ 60–120 além do que já existe. NÃO VERIFICADO.

### D. Riscos

| Risco | Por quê | Como reduzir |
|---|---|---|
| Cortar no meio de uma gravação da EEPROM ou da flash | A partida grava o contador de partidas logo no começo (seção A) | Só cortar com console 100 % mudo. Desarmar no primeiro byte. Duas cópias com CRC na SafeRam dão alguma folga (`analysis/links/05`, 1.4), mas não abuse |
| Pinagem errada no extensor | 12 V no 3,3 V passa do máximo absoluto de 4,6 V das FPGAs (`design/psu-v2/06`, 1) | Matriz de continuidade do relatório 12 antes; medir cada pino do extensor sem a placa ligada |
| Alimentação reversa pela placa de interface | Com a SUC desligada, a placa de interface continua com 3,3 V e pode alimentar a SUC pelos sinais do J21 (relatório 24, H4) | É o mesmo que acontece hoje no reencaixe manual. Medir o T3 do relatório 24 antes. Se der tensão alta, cortar também o J2 com a mesma chave |
| Ciclos repetidos de energia | Cada partida bem-sucedida liga lâmpada e motores | Limite de 5 tentativas; na bancada automática, limite diário de partidas |
| Programa no caminho da energia | Erro de código pode deixar a chave fechada ou aberta | Desligado por padrão em hardware; chave de desvio; sem cortes depois de desarmar |
| Falha "não muda" | Se na falha o console mostrar texto (ex.: `ini system failed to initialize`) ou o LED Power estiver vermelho, o problema é outro | O ESP32 não age (há bytes). Ler o log |
| Uso sem ninguém por perto | Equipamento de rede elétrica, de 20 anos | Não deixar rodando à noite sem supervisão |

### E. Quando NÃO fazer

1. **Se o T8 der 20/20.** Fique com o relé temporizado, sem ESP32.
2. **Se a CAMP adotar a solução ATX + módulos** (que já liga sempre) ou a psu-v2. O religamento só faz sentido mantendo a PPQ original.
3. **Antes da primeira sessão do console** confirmar que a falha é "console mudo". Sem isso, o critério de detecção não tem base.
4. **Antes de mapear o J18** e de medir a corrente da SUC.
5. **Com módulo MOSFET de Arduino ou qualquer chave no negativo.**
6. **Como substituto de diagnóstico.** Ele esconde o defeito; não o conserta. Use primeiro como bancada de medição.

---

## O que isso muda para a CAMP

1. **Segunda (7/dez)**: nada a comprar para isto ainda. Fazer o que destrava: matriz de continuidade do J18 (relatório 12), T3 do relatório 24 e escutar o console numa partida boa e numa ruim.
2. **Depois**: montar o T8 (relé + temporizador, relatório 24). Contar 20 partidas.
   - 20/20 → deixar o relé. Fim.
   - Melhora, mas não 20/20 → montar este extensor com ESP32.
   - Não muda → o problema não é a forma da subida; o religamento automático serve só como bancada.
3. **Como bancada**, ele já vale: registra cada partida (tempo até o primeiro byte, rampas) e roda séries comparando PPQ, ATX, atraso e rampa.
4. **Programa**: juntar `scanner_monitor.ino` (divisores e captura da rampa) com `esp32_j12_bridge.ino` (escuta do console) e acrescentar a máquina de estados da seção C4. Manter a chave de TX da ponte aberta: este uso só escuta.
5. **Hawk G36**: o mesmo extensor serve se o conector reencaixado for identificado (relatório 24, T10). A detecção ali tem de ser pelo LED, até se conhecer o console da SUF.

## Fontes

Web (6/dez/2026):
- Infineon, IRLB8721PbF (datasheet): https://www.infineon.com/assets/row/public/documents/24/49/infineon-irlb8721-datasheet-en.pdf
- Components101, resumo do IRLB8721 (Rds a 4,5 V, limiar): https://components101.com/mosfets/irlb8721-mosfet-pinout-datasheet
- Envistia, módulo IRF520 é chave do lado baixo: https://envistiamall.com/blogs/learn/irf520-24v-mosfet-driver-module-user-guide
- PCBCool, pinos de strapping do ESP32: https://pcbcool.com/technical-guides/esp32-gpio-pinout-guide/

Arquivos locais:
- `/home/claude/agents/noite/12-pinagem-chicote.md`, `19-console-serial.md`, `24-teoria-partida.md`
- `/home/claude/repo/tools/esp32-monitor/scanner_monitor.ino`
- `/home/claude/repo/tools/console/esp32_j12_bridge/esp32_j12_bridge.ino`
- `/home/claude/repo/research/j12-console/02-comandos-e-protocolo.md` (seção 4)
- `/home/claude/repo/analysis/links/05-boot-flash-reset-serial.md`
- `/home/claude/repo/design/psu-v2/01-requirements.md`, `06-sequencing-reset-protection.md`
- `/home/claude/repo/docs/pt-BR/hp815mfp-registro-de-testes.md`

Buscas não feitas por economia: preços em lojas brasileiras e relatos de "power cycler" automático em outros equipamentos.
