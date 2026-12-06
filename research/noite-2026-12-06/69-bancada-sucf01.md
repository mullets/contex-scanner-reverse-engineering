# 69 — Bancada da SUCF01 fora do scanner (bench-jig)

Pesquisa de 6/dez/2026. Só leitura (manual de serviço, firmware 6G_1094 em análise estática, relatórios 12, 14, 24, 43, 47, 56–59). Não repete o que esses relatórios já dizem.

## Resumo

1. Dá para ligar a SUCF01 sozinha: a placa usa só **+3,3 V e +5,3 V**. Sem câmeras, LME e IMDB ela para no laço "ini system failed to initialize", mas o **console J12 e o painel continuam vivos**. Para estudar a partida e o console, isso basta.
2. **Achado novo (firmware): nunca ligar a SUC sem o painel SKD.** Numa partida a frio, se a chave de ID lida for diferente da guardada, o firmware grava valores padrão e **apaga stitching e calibração** guardados na flash da própria SUC. Sem painel, o valor lido é imprevisível.
3. Sem o leitor de cartão: inofensivo (usa a chave SCSI guardada). Sem o smart card: erro 148 e laço, sem gravar nada que eu tenha visto.
4. Tirar as cargas muda a carga da PPQ. Se a partida ruim sumir na bancada, isso já é um resultado (a causa envolve as cargas). Por isso, começar com a "bancada no lugar": placa dentro do scanner, cargas desligadas uma a uma.
5. Usar primeiro a **SUC reserva** na bancada, não a que está com a calibração boa.

---

## Achados

### 1. O que a placa precisa para ligar

- **FATO** (manual de serviço FSG/MTM/001, seção 3.3.7, `agents/placa/man.txt` ~linha 1558): +3,3 V alimenta SUC, CBE/CBF, IMB/IMD e SKD; +5,3 V alimenta LME, CBE/CBF, SUC, IMB/IMD e MDA; +12 V vai para LME, câmeras, motor da câmera e ventoinha; +24 V só para o driver de motor na LME.
- **DEDUÇÃO**: na bancada, SUC + IMDB + painel precisam só de 3,3 V e 5 V. O 12 V só serve para uma ventoinha externa. O 24 V não é necessário.
- **FATO** (manual 3.3.7 e 3.6, linha ~1773): a ventoinha do scanner é ligada no J7 da LME e controlada por NTC. **DEDUÇÃO**: sem a LME, a placa fica sem ventilação. Pôr uma ventoinha de 12 V comum soprando a placa.
- **FATO** (relatório 12): a pinagem do J18 não está publicada, mas a do lado da fonte (CN2/CN3) está no manual. O teste com ATX já foi feito ligando os plugues originais do chicote por pinos. **DEDUÇÃO**: a bancada pode usar o mesmo chicote e o mesmo método, sem precisar descobrir a pinagem do J18.

### 2. Painel (SKD) e chave de ID: o risco que importa

- **FATO** (manual 3.10.4, linha ~2650): a chave de ID fica no painel SKD. O aviso do manual: se a chave lida na partida for diferente da guardada na flash da SUC, "todos os outros parâmetros (stitching, calibração básica e de cor) voltam ao padrão". Depois é preciso recalibrar com o Scanner Maintenance.
- **FATO** (firmware, análise estática; endereços no formato HEX do `tools/links/fwq.py`):
  - A leitura do painel (0x296D8 → 0x50D9C) devolve "revisão do teclado" + chave. Se a revisão não for 1 ou 2, o código cai numa leitura alternativa por varredura de linhas na porta 0x280 (0x5122C).
  - Se a chave lida for 0: erro 147 "Invalid Scanner ID Switch setting" (0x377E2) e usa a chave guardada. Seguro.
  - Se for diferente de 0: numa partida a frio usa o valor lido. Só usa o guardado se o latch P2LTC indicar reinício quente ou de download (0x377F3–0x37827; significado dos bits em `analysis/links/01-cpu-pins-chip-selects.md`).
  - Depois, se os 5 bits baixos diferirem do guardado: "mml keyboard switch has changed (..), writing default PMB values" (0x37E12–0x37E44).
- **DEDUÇÃO**: sem o painel, a varredura da porta 0x280 lê linhas soltas. Se der 0, nada se perde. Se der outro valor, a calibração guardada pode ser apagada. Não dá para saber qual dos dois sem testar, e o teste é justamente o que se quer evitar.
- **NÃO VERIFICADO**: se o caminho do erro 147 (tabela de modelos, passada 6, relatório 57) pula essa comparação. Não segui o fluxo inteiro.
- Consequência prática: o painel vai junto para a bancada, com o cabo original. Também não usar o painel de outro scanner (Hawk etc.): a chave seria outra.

### 3. Leitor de cartão, smart card e chave SCSI

- **FATO** (firmware 0x3776C–0x377BB): a chave DIP do leitor de cartão (a chave "SCSI") é lida numa porta. Se vier 0xFF (sem placa), usa o valor guardado ou o padrão 0xD2. Não grava nada.
- **FATO** (relatório 14): sem smart card, erro 148 "Invalid or no smart card detected", que é travado. A partida para no laço, com console vivo.
- **FATO** (firmware 0x386D8–0x3872A): com o scanner já ligado, a troca ou retirada do cartão gera erro 238 ou reinício em modo 2. Não vi gravação de padrão nesse caminho.
- **NÃO VERIFICADO**: onde o leitor de cartão se liga na SUC (qual cabo). Levar o leitor e o cartão junto, como estão, evita a dúvida e o erro 148.

### 4. O que acontece sem câmeras, LME e IMDB

- **FATO** (relatório 14): câmera ausente (erros 35–38), LME (220) e outros são erros travados. Todos levam ao laço "ini system failed to initialize", que não para o console nem o FireWire.
- **FATO** (relatório 58): sem a IMDB, o console funciona e aparecem os erros 60-29/60-32.
- **DEDUÇÃO**: na bancada, a partida "boa" fica definida assim: aparece texto no J12 até "mml initializing" e a lista de erros esperados. A partida "ruim" é o console mudo (critério do relatório 47).
- **FATO** (relatório 59): o firmware guarda erros antigos na flash e pode recarregar até 16 deles no boot. **DEDUÇÃO**: os erros da bancada (câmera, LME) podem reaparecer depois, com a placa de volta no scanner. Anotar data e hora de cada sessão para não confundir.

### 5. Riscos e cuidados

| Risco | Cuidado |
|---|---|
| Apagar a calibração (seção 2) | Painel sempre ligado. Primeiro com a SUC reserva. Antes, gravar o log completo de uma partida boa (só leitura, relatório 56). |
| Ligar e desligar o Mini-Fit com tensão (relatório 12) | Na bancada, ligar e desligar pelo PS_ON da ATX ou por chave no lado da fonte. Não ficar reencaixando o J18. |
| Curto na mesa ou nos parafusos | Base isolante, espaçadores nos furos, nada metálico solto por perto. |
| Eletricidade estática | Pulseira aterrada, placa sempre no saco antiestático quando fora. |
| Superaquecimento | Ventoinha 12 V externa. Não deixar ligada sem ninguém olhando. |
| Terra do osciloscópio USB ligado ao terra do PC (relatório 20) | Todos os terras (ATX, placa, PC) juntos e conhecidos antes de medir. |
| Fiação errada no chicote | Primeira vez com fonte de bancada com limite de corrente, se houver. Conferir com multímetro antes de ligar a placa. |
| SW7/SW8 do leitor de cartão | Não mexer (relatório 13). SW8 ligada roda o autoteste completo. |

### 6. A ideia principal: bancada por etapas, não de uma vez

- **DEDUÇÃO**: o relatório 24 aponta como causa provável a forma da subida de tensão com a PPQ. A forma da subida depende da carga. Tirar câmeras e LME muda essa carga. Então a bancada não serve só para "trabalhar mais confortável": ela é um teste de divisão.
- Sequência proposta, sempre com a PPQ original (a ATX sempre liga, então não mostra o defeito):
  1. **No lugar**: SUC dentro do scanner. Soltar os cabos de câmera (J13–J16), depois a LME, depois a IMDB. Contar partidas boas em 10 tentativas em cada etapa (critério: texto no J12).
  2. Se a falha sumir numa etapa, a última carga tirada está envolvida (corrente de partida, alimentação reversa ou contato).
  3. Se a falha continuar só com SUC + painel + cartão, o problema está na própria SUC/PPQ. Aí vale tirar a placa do scanner para medir o verso e o RESET com conforto.
- Vantagem do "no lugar": não precisa de extensões de cabo nem de saber o comprimento dos flats.

## O que isso muda para a CAMP

1. **Regra nova para todas as sessões**: nunca ligar a SUC sem o painel SKD conectado. Incluir no roteiro de bancada.
2. Fazer a bancada primeiro com a **SUC reserva**. A placa com a calibração boa só depois.
3. Antes de qualquer teste com cargas soltas, gravar o log do J12 de uma partida boa completa, com o scanner montado. É a referência ("Switches: KBD: 1Bh", cartão 1840, IMDB).
4. Rodar a sequência da seção 6 com a PPQ: 10 partidas por etapa, anotando boa/ruim. Isso não custa nada e se encaixa antes do relé temporizado (relatórios 43 e 47).
5. Material: ventoinha 12 V, base isolante, espaçadores, pulseira antiestática. Itens comuns. Não precisa de PCB nem de compra especial.
6. Só montar a placa toda fora do scanner se a etapa 3 da seção 6 mostrar que a falha está na SUC.

## Fontes

- Manual de serviço Contex FSG/MTM/001 (060511), texto em `/home/claude/agents/placa/man.txt`: 3.3.7 (trilhos e consumidores), 3.6 (ventoinha no J7 da LME), 3.10.4 (chave de ID e aviso de perda de parâmetros), 3.11.4 (chave do leitor de cartão).
- Firmware 6G_1094 (arquivo do fabricante, não publicar), `/home/claude/fw/out/6G_1094.bin` com `/home/claude/repo/tools/links/fwq.py`: 0x296D8, 0x50D9C, 0x5122C, 0x3776C–0x37844, 0x37E12–0x37E44, 0x386D8–0x3872A. Textos: "mml keyboard switch has changed", "Using stored KBD switch setting", "Using default SCSI switch setting".
- `/home/claude/repo/analysis/links/01-cpu-pins-chip-selects.md` (bits do P2LTC).
- Relatórios desta pasta: 12, 13, 14, 20, 24, 43, 47, 56, 57, 58, 59.
- Pesquisa na web: não fiz. O tema depende do manual e do firmware, não de fontes externas.
