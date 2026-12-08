# 14 — Capturar as 4 saídas da PPQ-1003D na partida com o ESP32 (boas x ruins)

Escrito em 7→8/dez/2026 para a bancada de 8/dez. Rótulos: **[fato]** = lido no repositório, no código ou em documentação citada; **[dedução]** = raciocínio ou conta minha, ainda não medido; **[não verificado]** = plausível, sem confirmação.

## Resumo

1. A ferramenta nova é `tools/esp32-monitor/partida4/partida4.ino`. Ela registra **3,3 / 5,3 / 12 / 24 V** ao mesmo tempo, dispara sozinha na subida e guarda os 200 ms de antes. Grava ~1,2 s em ritmo rápido e mais ~6 s a 1 ms, e manda cada captura pela USB como CSV. No notebook, `registra_partidas.py` salva um arquivo por partida e pergunta se ela foi **boa ou ruim**. Depois, `analisa_partidas.py` compara os dois grupos e gera tabela e gráficos.
2. Taxa esperada: **~4 a 6 kHz por canal** com 4 canais, ou seja, um ponto a cada 0,2 ms [dedução]. O sketch mede e imprime a taxa real no boot. Para rampas de 50 ms (a PPQ declara 50 ms [fato]) isso dá ~250 pontos por subida. Sobra para ver tempo de subida, ordem, recuo, soluço e quedas de milissegundos.
3. Divisores (mesmos fatores do requisito R-MON-02 da fonte nova [fato]): 10k/10k (3,3 V), 22k/10k (5,3 V), 33k/4k7 (12 V) e 150k/10k (24 V). Depois de cada divisor vão 1 kΩ em série e 4,7 nF para o GND. Mesmo com a fonte em sobretensão (OVP), o pino fica abaixo de 2,2 V. O resistor de cima fica **soldado na ponta**, junto do ponto de medida.
4. **O ESP32 não vê ripple de alta frequência.** Ficam de fora o chaveamento de 67/134 kHz, os picos de microssegundos e as quedas de ~20 µs (que os supervisores de reset ignoram). Isso continua sendo trabalho do osciloscópio. O ESP32 vê a **forma** das 4 subidas ao mesmo tempo, coisa que o DSO152 (1 canal) não vê.
5. Amanhã: montar os divisores (~1 h), calibrar com o multímetro (comando `k`) e fazer **10 partidas boas + 10 ruins** no cenário A (chave/tomada), sempre do mesmo jeito. Em seguida, rodar a análise. Ao mesmo tempo, deixar o DSO152 no RESET ou no 5V_CAM.

---

## 1. O que existia e o que mudou

| Item | Antes (`scanner_monitor.ino`) [fato] | Agora (`partida4/partida4.ino`) |
|---|---|---|
| Canais | 2 (GPIO34 = 3,3 V, GPIO35 = 5 V) | Até 6 no ADC1. Padrão: 34 = 3V3, 35 = 5V3, 32 = 12V, 33 = 24V; extras 36 e 39 desligados |
| Ritmo | O mais rápido possível, sem período fixo | Período fixo, medido no boot (mínimo 200 µs por rodada); fase lenta de 1 ms |
| Janela | 4000 pares (fração de segundo) | ~200 ms antes + ~1 s rápido + ~6 s lento (12 000 rodadas) |
| Disparo | Qualquer trilho > 300 mV | Qualquer trilho > 10 % do **seu** nominal, 2 leituras seguidas; manual (`t`); queda > 8 % depois da partida (`QUEDA`) |
| Saída | Resumo; CSV só com o comando `c` | Resumo + CSV automático entre `#INICIO_CAPTURA` e `#FIM_CAPTURA`, com fator, ganho e período no cabeçalho |
| Calibração | Só pelo fator no código | `k NOME mV` com a leitura do multímetro; ganho gravado na flash (Preferences) |
| Escuta da serial do scanner | GPIO16 | Retirada: o console agora vai pelo J12 direto no notebook (picocom) [fato, registro de testes 7/dez]. Misturar os dois fluxos estragaria o CSV |

O sketch antigo continua na pasta, para referência.

### Como o código foi testado (honesto)

- [fato] Compilou sem avisos com `g++ -Wall -Wextra` e cabeçalhos falsos do Arduino. Rodou no PC com um ADC simulado (rampas, recuo, queda, desliga/religa). Dispara, grava as 12 000 rodadas, despeja, rearma e captura de novo.
- [fato] O fluxo `simula_partidas.py → registra_partidas.py --de-arquivo → analisa_partidas.py` rodou de ponta a ponta. A análise achou os três defeitos plantados nas partidas "ruins" simuladas: recuo de 15 % no 3,3 V, 5,3 V mais lento e pulso antes da subida (aparece como `tentativas = 2`). Os números simulados **não são medições**.
- [não verificado] Não compilei com o pacote ESP32 oficial (a instalação do arduino-cli foi bloqueada neste ambiente). As funções usadas são da API documentada do arduino-esp32: `analogReadMilliVolts`, `analogSetPinAttenuation(pin, ADC_11db)`, `analogReadResolution` e `Preferences`. Se der erro de compilação, a causa mais provável é a versão do pacote. Anote a mensagem.

## 2. Qual ESP32 e quanto ele amostra

- [fato] O repositório supõe "ESP32 clássico (DevKit com WROOM-32 ou WROVER)" (`tools/console/esp32_j12_bridge`, `scanner_monitor.ino`). O modelo exato que o Rafael tem **não está registrado**. Ao ligar, o sketch imprime `chip ESP32-D0WD...` ou parecido. Se aparecer S2, S3 ou C3, os pinos do ADC são outros e a tabela `CANAIS` precisa mudar.
- [fato, doc. Espressif arduino-esp32] Com atenuação de 11 dB, o ESP32 clássico mede de ~150 mV a ~3100 mV no pino. A linearidade boa vai até ~2,45 V [dedução, nota usual da Espressif]. Por isso os divisores deixam o nominal em ~1,5-1,65 V e o pior caso de OVP abaixo de 2,2 V.
- [dedução] Cada `analogReadMilliVolts` leva da ordem de 15-50 µs, conforme a versão do pacote. Com 4 canais, uma rodada leva 60-200 µs. O sketch mede isso no boot (`uma rodada de 4 canais leva X us`) e escolhe um período fixo 15 % maior, com mínimo de 200 µs. Resultado esperado: **4-6 kHz por canal**.
- [dedução] O modo contínuo (DMA, `analogContinuous`) amostraria bem mais rápido, mas entrega médias por quadro e não tem marca de tempo por amostra. Fica como melhoria se 0,2 ms se mostrar pouco. Para rampas de 50 ms, não é.
- [dedução] Os canais de uma rodada são lidos em sequência (3V3, 5V3, 12V, 24V), então há ~3 leituras de defasagem entre o primeiro e o último (~50-150 µs). Diferenças de ordem menores que ~0,5 ms não contam: a análise marca como "igual" qualquer diferença de tempo abaixo de 0,5 ms.

## 3. Divisores, filtro e proteção

| Trilho | R cima | R baixo | Fator | Pino no nominal | Pino no pior caso | Corrente | Zona morta no trilho* | Filtro (1k + 4,7 nF) |
|---|---|---|---|---|---|---|---|---|
| 3,3 V | 10 kΩ | 10 kΩ | 2,00 | 1,65 V | 2,15 V (OVP máx. 4,3 V [fato]) | 0,17 mA | < 0,30 V | ~5,6 kHz |
| 5,3 V | 22 kΩ | 10 kΩ | 3,20 | 1,66 V | 2,11 V (OVP máx. 6,75 V [fato]) | 0,17 mA | < 0,48 V | ~4,3 kHz |
| 12 V | 33 kΩ | 4,7 kΩ | 8,02 | 1,50 V | 1,80 V (com 14,4 V) | 0,32 mA | < 1,2 V | ~6,6 kHz |
| 24 V | 150 kΩ | 10 kΩ | 16,0 | 1,50 V | 1,75 V (com 28 V) | 0,15 mA | < 2,4 V | ~3,3 kHz |

\* [dedução] Abaixo de ~150 mV no pino o ADC lê zero. Por isso o "10 %" do 24 V (2,4 V) fica na borda da zona morta. Para o 12 V e o 24 V, use **t50** e **t90**, não t10. A análise mede todos, mas a ordem é calculada pelo t50.

Valores de OVP: `research/psu/README.md` (3,6-4,3 V no 3,3 V; 5,75-6,75 V no 5 V) [fato]. O OVP do 12 V e do 24 V não está no repositório; 14,4 V e 28 V são margens minhas [dedução].

Por que cada peça [dedução]:
- **R de cima soldado na ponta.** O fio longo até o ESP32 só carrega sinal limitado por dezenas de kΩ. Se ele encostar no chassi ou no GND, a corrente fica abaixo de 1 mA e nada acontece com o scanner.
- **1 kΩ em série + 4,7 nF no pino.** O capacitor dá carga para o amostrador do ADC, o que reduz o erro com divisor de alguns kΩ. Junto com o divisor, forma um passa-baixas de 3-7 kHz que reduz o serrilhado (*aliasing*). O 1 kΩ limita a corrente se algo passar do limite.
- **Diodos de grampo (opcionais, recomendados):** um Schottky do pino para o 3V3 **do ESP32** e outro do GND para o pino (BAT85 ou BAT43, axiais; ou um BAT54S SMD). Eles só conduzem se houver erro de ligação, por exemplo o fio de 24 V no divisor de 3,3 V: 12 V no nó, ~1,3 mA limitado pelos resistores. Sem eles, quem segura é o diodo interno do ESP32, o que é aceitável com 1 mA, mas sem margem.
- Precisão: com resistores de 1 %, o fator pode errar até ~2 %. A calibração com o multímetro (comando `k`) corrige isso no próprio ponto.

Regras de segurança (valem sempre):
1. O ESP32 vai **só no secundário** (saídas CC da fonte, chicote, placa SUC). Nada no primário, no CN1, no dissipador HS1 nem no lado esquerdo da LME (rede e ±200 V da lâmpada [fato, manual §3.4]).
2. **Nunca** ligar os pinos 3V3, 5V ou VIN do ESP32 ao scanner. O ESP32 é alimentado só pela USB do notebook.
3. GND do ESP32 em **um** ponto só, e todos os R de baixo nesse mesmo GND.
4. Notebook **na bateria** durante as capturas (carregador fora). [fato] O cabo RS-232 do J12 já liga o GND do notebook ao do scanner. O ESP32 não cria um terra novo, mas o carregador poderia criar um segundo caminho até o terra da tomada. Não se sabe se o secundário do scanner é aterrado [fato: NÃO VERIFICADO no relatório 20].
5. Liga e desliga: **USB do ESP32 primeiro, scanner depois**. Para desmontar, **scanner fora da tomada primeiro**. Com o ESP32 desligado e o scanner ligado, entra um pouco de corrente pelos pinos ([dedução] ~0,2 mA; não queima, mas evite).
6. Prender e soltar garras e agulhas só com o scanner **fora da tomada**.

## 4. Onde ligar

[fato] O manual do scanner **não publica a pinagem do J18** (relatório 12, §D). Do manual saem só a saída da fonte (CN2/CN3) e os pontos de teste da SUC. Na saída da fonte, a ordem física é: 3,3 V ×3, GND ×5, 5,3 V ×3, 12 V, 24 V. A numeração do manual Contex e a da Mean Well começam por pontas opostas (relatório 12, §A). Cores deduzidas: marrom = 3,3 V, azul = GND, cinza = 5,3 V, vermelho = 12 V, escuro = 24 V [dedução, **medir antes**]. Pontos de teste na SUC: laços **+3**, **5V_CAM**, **12V_CAM**, **+5** e **GND2** [fato]. O 24 V não vai ao J18; ele vai à LME (J10 pino 6) [fato/dedução, relatório 12].

**Configuração A (recomendada para amanhã): as 4 saídas na própria fonte.** É ela que responde "a fonte sai diferente nas partidas ruins?".
- Agulha por trás (*back-probe*) nos plugues VH do CN2/CN3: alfinete de aço fino ou agulha de ponta de prova enfiada pelo lado dos fios, ao longo do terminal, até tocar o metal. Prenda com fita Kapton. Um fio por trilho (um dos 3 de 3,3 V e um dos 3 de 5,3 V bastam) e um GND (um fio azul do CN3) [dedução].
- Identifique cada fio **antes**, com o scanner fora da tomada, por continuidade: fio → laço +3, 5V_CAM e 12V_CAM na SUC, e fio do 24 V → J10 pino 6 da LME. Assim não é preciso medir com a fonte ligada.
- Limitação: no cenário B (reencaixar o J18 com a fonte ligada), a saída da fonte já está em pé e o disparo de subida não acontece. Nesse caso, use a configuração B, ou digite `!t` logo antes do reencaixe (captura manual de ~7 s).

**Configuração B: o lado da placa.** Garras de micro-gancho nos laços +3, 5V_CAM e 12V_CAM. GND do ESP32 no GND2. O 24 V continua na fonte (o divisor do 24 V vai junto, com o seu GND no mesmo ponto: GND2). Essa configuração vê a partida pelo J18 (cenário B) e a queda no chicote.

**Configuração C (6 canais, se sobrar tempo):** a A completa, mais 5V_CAM no GPIO36 (22k/10k) e +3 no GPIO39 (10k/10k). Ative `X36` e `X39` na tabela e troque os nomes, por exemplo para `CAM5` e `SUC3`. Com o GND do ESP32 na fonte, a diferença fonte − placa mostra a queda no fio de ida. A queda no retorno, meça uma vez com o multímetro entre GND2 e o GND do CN3 [dedução].

## 5. Esquema de ligação

```
 LADO DO SCANNER (secundário)                 PLAQUINHA PERTO DO ESP32                    ESP32 DevKit
 ----------------------------                 ------------------------                    ------------

 3,3 V (fio marrom/CN3) ---[10k]--fio--+---------------------+--[1k]--+----------------- GPIO34
                     (na ponta)        |                     |        |
                                     [10k]                   |      [4,7nF]   (D1: pino->3V3 do ESP32)
                                       |                     |        |       (D2: GND->pino)
 5,3 V (fio cinza/CN2)  ---[22k]--fio--+--...  [10k] ao GND  +--[1k]--+----------------- GPIO35
 12 V  (fio vermelho)   ---[33k]--fio--+--...  [4k7] ao GND  +--[1k]--+----------------- GPIO32
 24 V  (fio escuro)     ---[150k]-fio--+--...  [10k] ao GND  +--[1k]--+----------------- GPIO33
                                       |                              |
 GND (fio azul/CN3) -------------------+============ barra de GND ====+----------------- GND
                         (fio mais grosso, 1 ponto só)

 USB do ESP32 ------------------------------------------------------------------ notebook (na bateria)
 3V3 / 5V / VIN do ESP32: NÃO LIGAR a nada do scanner (D1 vai ao 3V3 DO PRÓPRIO ESP32, só isso)
```

Detalhe de um canal:

```
 trilho o---[R_cima]---o------------o---[1k]---o----> GPIO
         (na ponta)    |                       |
                    [R_baixo]               [4,7nF]   D1 (BAT85): GPIO -> 3V3 do ESP32 (catodo no 3V3)
                       |                       |      D2 (BAT85): GND -> GPIO (catodo no GPIO)
 GND   o---------------o-----------------------o----> GND do ESP32
```

Montagem [dedução]: R de baixo, 1k, capacitor e diodos numa plaquinha perfurada ao lado do ESP32. Os fios até a ponta são trançados com o fio de GND (fio "sinal + GND" juntos, até ~50 cm). Use termorretrátil sobre o resistor de cima e etiquete cada fio com o trilho.

## 6. Calibração (scanner ligado e parado, ~10 min)

1. Com tudo desligado, ligue só a USB do ESP32 e abra o `registra_partidas.py`. A tela deve mostrar `esperando a partida` e a configuração. `!r` deve dar perto de 0 em todos os canais (abaixo da zona morta).
2. Ligue o scanner e espere estabilizar (~1 min). Meça com o multímetro **no mesmo ponto da agulha** (entre a agulha e o GND usado pelo ESP32) e anote.
3. Digite, um por vez: `!k 3V3 3301`, `!k 5V3 5281`, `!k 12V 12190`, `!k 24V 24100` (com os seus valores lidos). O ESP32 recusa ganhos fora de 0,8-1,2: isso indica resistor ou fator errado.
4. `!r` de novo: os 4 valores devem bater com o multímetro dentro de ~0,5 %. Os ganhos ficam gravados e saem no cabeçalho de cada CSV.
5. Desligue. Daqui em diante, cada desligar → ligar é uma captura.

## 7. Disparo e o que cada captura contém

- Armado (`esperando a partida`): o primeiro trilho que passar de 10 % do nominal em 2 leituras seguidas dispara. O CSV começa ~200 ms **antes**, e por isso um pulso curto seguido de zero (como o visto com a ATX na régua em 7/dez [fato]) aparece.
- Fase rápida ~1 s, fase lenta ~6 s: a lenta pega a placa começando a puxar corrente (FPGAs, motores).
- Depois fica vigiando: queda de mais de 8 % em relação à média → captura `QUEDA` (no máximo uma a cada 15 s). Todos abaixo de 5 % por 0,5 s → `fonte desligou` e rearma.
- Durante o despejo pela USB (~4 s a 921 600 baud) o ESP32 **não** amostra. Espere o `>>> Pxxx gravada` antes de desligar de novo.
- `t` / `!t` faz uma captura manual. `a` rearma. `d` despeja de novo.

## 8. No notebook

```
sudo apt install python3-serial python3-numpy python3-matplotlib
ls /dev/ttyUSB* /dev/ttyACM*        # o adaptador do J12 e o ESP32 aparecem como portas diferentes
python3 registra_partidas.py --porta /dev/ttyUSB1 --pasta capturas/2026-12-08 --fonte PPQ --cenario A
```

- Para saber qual porta é o ESP32: desconecte a USB dele e veja qual some. O picocom do J12 continua na outra porta, ao mesmo tempo.
- Se 921 600 baud der lixo: troque `BAUD_USB` no sketch e use `--baud 460800` (o despejo fica ~2× mais lento).
- Depois de cada partida o script mostra um resumo (t50, recuo e queda por trilho) e pergunta: `b` = boa, `r` = ruim, `n` = não sei. Pode acrescentar observação, por exemplo `r painel apagado, LED âmbar`. `m P004 b` corrige depois. `f ATX` e `c B` mudam fonte e cenário das próximas.
- O tempo desligado antes de cada partida é preenchido sozinho, a partir da mensagem `fonte desligou`.
- `sessao.log` guarda cada linha com a hora do notebook. Para casar com o console, rode o picocom com registro em arquivo (`picocom -b 111607 --logfile ...`, como já é feito [fato, logs de 7/dez]) e compare pelo relógio.

Análise:

```
python3 analisa_partidas.py capturas/2026-12-08              # boas x ruins
python3 analisa_partidas.py capturas/2026-12-08 --janela-ms 300
```

Saídas: `metricas.csv` (uma linha por partida × trilho), `comparacao.txt` e os gráficos `curvas_subida.png` e `curvas_completas.png`. Nos gráficos, há um painel por trilho; as boas aparecem em azul contínuo e as ruins em laranja tracejado.

| Métrica | O que é | Por que importa [fato onde citado] |
|---|---|---|
| `t50_ms`, ordem | Quando cada trilho chegou a 50 %; ordem e atraso em relação ao 5V3 | A PPQ não garante ordem; a ATX sim (relatório psu/08) |
| `t10_90_ms` | Tempo de subida | FPGAs: ≤ 100 ms e monotônica [fato, psu/08 §1] |
| `recuo_mV` | Maior volta para trás durante a subida (depois de suavizar ~1 ms) | Monotonicidade (FPGAs) |
| `tentativas` | Subiu acima de 10 % e voltou abaixo de 5 % antes de firmar | Soluço, dente de serra ou pulso antes da subida |
| `overshoot_pct`, `pico_mV` | Passou do nível logo após subir; maior valor | OVP com trava: 5,75 V / 3,6 V no pior caso inferior [fato] |
| `queda_pct`, `n_quedas95` | Menor valor depois de firmar (99 %), em % do nível | 386EX precisa de ≥ 4,5 V; supervisores classe L disparam em 4,50-4,75 V [fato, psu/08] |
| `nivel_subida_mV`, `final_mV` | Nível logo após subir e no fim (~6 s) | Carga mínima de 2 A no 5 V [fato]; queda quando a placa começa a puxar corrente |

A tabela marca **SEPARA** quando as faixas de boas e ruins não se cruzam, e **igual** quando a diferença fica abaixo da resolução (0,5 ms para tempos, 1 % do nominal para tensões). Com menos de 3 partidas num grupo, ela avisa `[poucas amostras]`.

## 9. O que o ESP32 NÃO consegue ver

| Fenômeno | Vê? | Por quê [dedução, salvo indicação] | Use |
|---|---|---|---|
| Ripple de chaveamento (PWM 134 kHz, PFC 67 kHz [fato, psu/02]) | **Não** | Amostra a ~5 kHz; o filtro de ~4 kHz atenua 134 kHz ~30× (100 mVpp viram ~3 mV, abaixo do ruído) | Osciloscópio, método Mean Well (20 MHz, par trançado, 0,1 µF + 47 µF [fato, psu/08 §7]) |
| Picos e oscilações das bordas de chaveamento (MHz) | **Não** | Idem | Osciloscópio com mola de terra curta |
| Quedas de ~20-50 µs (supervisores ignoram até ~20 µs/100 mV [fato, psu/08 §4]) | **Não** | Menores que 1 período | DSO152 em Single, disparo em descida |
| Ripple de 120 Hz (dobro da rede) | Sim, se > ~30-80 mVpp no trilho | Ruído do ADC × fator do divisor | Confirmar com o DSO152 a 2-5 ms/div |
| Valor absoluto | ±2-3 % sem calibrar; ~0,5 % calibrado | Não linearidade do ADC, tolerância dos resistores | Multímetro |
| Abaixo da zona morta (0,3 / 0,48 / 1,2 / 2,4 V no trilho) | Lê zero | ADC < ~150 mV no pino | — |
| Borda rápida do reencaixe do J18 (< 1 ms) | Só o "antes" e o "depois" | Resolução de 0,2 ms | DSO152 a 1 ms/div |
| Ordem entre trilhos com diferença < 0,5 ms | Não confiável | Defasagem dentro da rodada | Osciloscópio de 2 canais |
| Eventos durante o despejo (~4 s após cada captura) | Não | ESP32 ocupado com a USB | Esperar a gravação |
| RESET da CPU, nSTATUS, CONF_DONE | Não, nesta configuração | Fora do escopo (precisaria de outro divisor no X36/X39) | DSO152 |

Em resumo: o ESP32 responde **"as subidas, a ordem e as quedas lentas mudam entre partidas boas e ruins?"**. Ele **não** responde "a fonte tem ripple fora da especificação?".

## 10. Lista de material

| Item | Qtde | Observação |
|---|---|---|
| Resistor 10 kΩ 1 % 1/4 W (filme metálico) | 4 | 3V3 (cima e baixo), 5V3 e 24V (baixo); +2 se usar X39 |
| Resistor 22 kΩ 1 % | 1 | +1 se usar X36 |
| Resistor 33 kΩ 1 % | 1 | |
| Resistor 4,7 kΩ 1 % | 1 | |
| Resistor 150 kΩ 1 % | 1 | |
| Resistor 1 kΩ | 4 (6) | Série no pino |
| Capacitor cerâmico 4,7 nF (472) | 4 (6) | 10 nF (103) também serve: filtro ~2× mais lento, ainda bom para rampas de ms |
| Diodo Schottky BAT85 ou BAT43 (axial) | 8 (12) | Opcional, recomendado (2 por canal). Alternativa SMD: BAT54S |
| Placa perfurada pequena ou protoboard | 1 | Protoboard serve para amanhã; contatos frouxos dão leitura ruidosa |
| Fio flexível fino colorido (26-28 AWG) | ~3 m | Trançar sinal + GND |
| Micro-ganchos de teste (garra tipo "gancho"/"anzol") | 4-6 | Para os laços da SUC (config. B) |
| Alfinetes de aço finos ou agulhas de back-probe | 6 | Para os plugues VH (config. A) |
| Fita Kapton, termorretrátil, etiquetas | — | |
| Cabo USB **de dados** para o ESP32 | 1 | Cabo só de carga não enumera |

Onde comprar [não verificado: estoque e preço não conferidos hoje]:
- **Rua Santa Ifigênia (centro de SP)**: resistores 1 %, capacitores, diodos, garras e placa perfurada, no balcão. É o mais rápido para amanhã cedo.
- On-line: Eletrogate, Baú da Eletrônica, Usinainfo e FilipeFlop (kits de resistores 1 % com 30+ valores costumam incluir todos os da tabela). Mercado Livre para agulhas de back-probe ("ponta de prova agulha multímetro").
- Conectores VH para um adaptador "T" definitivo (carcaças VHR-5N/VHR-8N, terminais SVH-21T-P1.1): ver `research/noite-2026-12-06/28-compras-chicotes.md` [fato].

## 11. Passo a passo para amanhã

**Em casa, antes (30 min)**
1. Instalar o pacote ESP32 no Arduino IDE. Abrir `tools/esp32-monitor/partida4/partida4.ino`, gravar e abrir o monitor serial a 921 600. Conferir o modelo do chip e a linha `uma rodada de 4 canais leva X us`. **Anotar X** e o período escolhido.
2. No notebook: `python3 simula_partidas.py > /tmp/sim.txt`, depois registrar e analisar o simulado (README da pasta) para ver o fluxo funcionando.

**Na bancada, scanner fora da tomada (60-90 min)**
3. Montar a plaquinha: R de baixo, 1k, 4,7 nF e diodos. Ainda sem ligar ao scanner, conectar ao ESP32 e testar cada entrada pela ponta (R de cima) com uma pilha de 1,5 V. O `!r` deve dar ~1,5 V, com erro de poucos %. A bateria de 9 V só pode ir nas entradas de **12 V e 24 V**: nas de 3,3 V e 5,3 V ela passa do limite do pino.
4. Identificar os fios na saída da fonte por continuidade (CN3/CN2 → +3, 5V_CAM, 12V_CAM na SUC; 24 V → J10 pino 6 da LME). Fotografar e anotar as cores.
5. Soldar o R de cima na ponta de cada fio, isolar com termorretrátil e colocar as agulhas por trás dos plugues (configuração A). GND num fio azul do CN3. Prender tudo com fita; nada solto perto da fonte.
6. Conferir com o ohmímetro: nenhum curto entre as pontas; cada ponta mostra R_cima + R_baixo até o GND.

**Ligando (15 min)**
7. Notebook na bateria. USB do ESP32 → `registra_partidas.py`. Só depois, o scanner na tomada.
8. Calibrar (seção 6). Anotar os valores do multímetro também na planilha.

**Capturas (1-2 h)**
9. Cenário A (chave traseira ou régua), PPQ, J18 sempre conectado. Para cada partida:
   - esperar `esperando a partida`;
   - ligar e esperar o `>>> Pxxx gravada`;
   - ver o painel por ~30 s e responder `b` ou `r` com observação (LED, console);
   - desligar e esperar o tempo combinado antes da próxima. Alterne: algumas a frio (≥ 10 min desligado) e outras a quente (30 s); o tempo vai sozinho para a coluna `desligado_s`.
   - Meta: **10 boas + 10 ruins**. Uma partida ruim não deve ser "consertada" com o reencaixe do J18 dentro da mesma captura: desligue e ligue de novo.
10. Opcional: 3 partidas com a ATX (`f ATX`), para referência. O 5,3 V da ATX fica em ~4,9 V [fato, 7/dez]; o disparo em 10 % não muda com isso.
11. Opcional, cenário B: mude para a configuração B (`c B`) e faça no máximo 3 reencaixes, lembrando que o Mini-Fit não foi feito para conectar com tensão [fato, relatório 12].
12. Ao mesmo tempo: DSO152 no RESET (se o ponto estiver soldado) ou no 5V_CAM, em Single. Anote o número Pxxx em cada foto da tela.

**Depois (15 min)**
13. `python3 analisa_partidas.py capturas/2026-12-08`. Ler primeiro "O QUE SEPARA BOAS DE RUINS", depois os gráficos.
14. Copiar a pasta `capturas/2026-12-08` para o repositório (`logs/fonte/2026-12-08/`) e lançar o resumo no registro de testes.

## 12. Como ler o resultado

| O que separa as ruins | Leitura [dedução] | Próximo passo |
|---|---|---|
| Recuo, degrau ou tentativas ≥ 2 num trilho | Rampa não monotônica ou soluço da fonte | Capacitores de saída, mag-amp do 3,3 V, partida do controlador (relatórios psu/14 e 07) |
| t50 ou ordem diferente (ex.: 3,3 V depois do 5,3 V só nas ruins) | Sequência da fonte varia; a placa é sensível à ordem | Confirmar com o DSO152 e o RESET; relé atrasado ou supervisor (relatórios 43 e 48) |
| Queda depois de firmar maior nas ruins (ex.: 5,3 V < 5,0 V) | Fonte fraca sob carga ou contato | Medir a queda no J18; carga mínima de 2 A |
| Pico perto de 5,75 V / 3,6 V | Risco de OVP com trava | Relatório psu/14 |
| **Nada separa** (curvas iguais nas boas e nas ruins) | A diferença está depois da fonte: RESET, clock, FPGA, ou em algo rápido demais para o ESP32 | RESET no DSO152 (relatório 20, versão 1); ripple no osciloscópio |

O último caso é um resultado útil: mostra que a forma das saídas da fonte não explica a partida ruim.

## Fontes

Repositório: `tools/esp32-monitor/scanner_monitor.ino`; `tools/console/esp32_j12_bridge/esp32_j12_bridge.ino`; `research/noite-2026-12-06/20-osciloscopio-partida.md`, `12-pinagem-chicote.md`, `28-compras-chicotes.md`, `47-religar-automatico.md`, `68-analisador-logico.md`; `research/psu/README.md`, `01-ppq-1003d-datasheet-family.md`, `02-fan4803-controller.md`, `08-load-requirements-and-ripple-measurement.md`; `design/psu-v2/01-requirements.md` (R-MON-01 a 05), `09-test-and-bring-up-plan.md` §3.7; `docs/pt-BR/hp815mfp-registro-de-testes.md` (7/dez: DSO152, ATX, fonte original, J18). Manual de serviço Contex (privado, não copiado): seções de tensões da SMPS e da SUC; sem pinagem do J18.

Web: Espressif, arduino-esp32, API do ADC (atenuações e faixas do ESP32, `analogReadMilliVolts`, modo contínuo): https://docs.espressif.com/projects/arduino-esp32/en/latest/api/adc.html (lida em 7/dez/2026).
