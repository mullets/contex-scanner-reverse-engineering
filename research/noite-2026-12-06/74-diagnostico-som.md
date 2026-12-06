# 74 - Diagnóstico pelo som, pelo cheiro e pelo olho (acoustic-diagnosis)

Data: 6/dez/2026. Só pesquisa e leitura. Nada foi medido na unidade da CAMP.
Base lida (não repito em detalhe): `repo/research/psu/03`, `11`, `13`, `15`; `repo/docs/pt-BR/hp815mfp-registro-de-testes.md`; relatórios 07, 24, 43 e 46 desta pasta.

## Resumo

1. O som mais útil é o **tique-taque** da fonte. Ele quer dizer que a fonte está tentando partir e desistindo. Já há três relatos com esse som: a mesma PPQ-1003D na Suécia, um 815mfp no Copytechnet e fontes de outras marcas.
2. Na partida falha da CAMP, o +5 V medido foi 4,95 V, ou seja, firme. **Se não houver tique-taque**, a fonte não está ciclando, e isso reforça a teoria "forma da subida / reset da placa" (relatório 24). **Se houver**, a suspeita volta para o primário da PPQ (relatório 07).
3. Teste barato: **um único vídeo de celular** (som + LEDs) da partida boa e da ruim, depois ver o áudio no Audacity ou no phyphox. Custo zero; 20 minutos.
4. Os sons da mecânica (ventoinha, lâmpada, motor de alimentação) servem de **relógio**: mostram até onde o firmware chegou. Isso combina com o console J12 e com o relatório 71.
5. Olho e nariz: a fonte já foi a uma oficina; cola escura sob componentes e capacitores estufados ainda **não foram descartados** porque as fotos não mostram a base das peças.

## Achados

### A. O que o som diz numa fonte chaveada

- **FATO (relato, mesma fonte).** Tópico sueco da PPQ-1003D de um HP cc800ps: todas as saídas sobem a cerca de 2/3 e caem, uns 70 ciclos por minuto, com ou sem carga. O dono trocou os eletrolíticos de 3,3 V e 5 V, não resolveu e ouvia um "tique fraco". Outro usuário respondeu que o tique é tentativa repetida de partida e mandou olhar as proteções de sobrecorrente e sobretensão. Fonte: `repo/research/psu/11-threads-read-in-full.en.md` (itens 8 e 9) e `13-controller-startup-deep-dive.en.md` (linha 121); tópico original: https://elektronikforumet.com/forum/viewtopic.php?t=64015
- **FATO (relato, mesmo scanner).** Copytechnet, HP 815mfp: unidade A morta com "tique leve" e sem LEDs; unidade B só liga a ventoinha e a lâmpada depois de tirar e recolocar o conector de energia da placa principal (o mesmo sintoma da CAMP). Sem causa achada. Fonte: `repo/research/psu/03-repair-reports-meanwell.en.md` (item 2); https://www.copytechnet.com/forum/technical-forums/fax-printer-technical-discussion/hp/70307-hp-designjet-815mfp-wide-format-scanner-won-t-turn-on-help
- **FATO (relatos, outras fontes).** Um tique a cada 0,7 s que às vezes "pega" depois de umas 40 tentativas (troca de todos os eletrolíticos não resolveu); uma fonte que só parte depois de 20 min ligada, com tique no defeito. Fonte: `repo/research/psu/03` (itens 13 e 15).
- **FATO (relato).** Num fórum, alguém descreve tique rápido numa fonte chaveada com os LEDs de tensão acendendo e apagando no mesmo ritmo. Ou seja, o som e a tensão andam juntos. https://www.electro-tech-online.com/threads/ticking-noise-on-a-switching-psu.106437/
- **FATO (relato).** EEVblog: um analisador de espectro Keysight chiava e não partia nas primeiras tentativas; os participantes apontaram capacitores internos da fonte. https://www.eevblog.com/forum/projects/strange-psu-noise-intermittent-startup-failure-(with-vid)/
- **DEDUÇÃO.** A fonte chaveia acima do que se ouve; o que se escuta são "rajadas" (liga-desliga do controlador) e vibração de núcleos com carga variável. Por isso o celular basta: ele grava o ritmo das rajadas, não a frequência de chaveamento.

### B. Como isso se cruza com o que a CAMP já mediu

- **FATO.** Partida falha com a PPQ: +5 V = 4,95 V (registro de testes, linha 2). Partida boa: +5 = 5,03 V, +3 = 3,23 V (linha 1). Fonte ATX: sempre parte.
- **DEDUÇÃO.** Uma fonte em hiccup não mostraria 4,95 V parado no multímetro; o valor ficaria pulando ou baixo. Então a expectativa é **silêncio** na partida falha da CAMP. Ouvir com atenção confirma ou derruba isso em segundos.
- **DEDUÇÃO.** Tabela de leitura do resultado:

| O que se ouve na partida falha | O que sugere | Próximo passo |
|---|---|---|
| Nada de diferente da partida boa, só falta a mecânica | Fonte estável; a placa não saiu do reset ou travou no boot | Relatório 24 (T8, relé atrasado) e 48 (supervisor de reset); console J12 |
| Tique regular (dezenas por minuto) vindo da PPQ | Fonte ciclando (proteção ou VCC do controlador) | Relatório 07: pino 7 do FAN4803 no osciloscópio, eletrolíticos do VCC |
| Chiado/zumbido que muda quando se mexe no J18 | Contato ruim no conector com carga variando | Relatório 46 (térmica) e 28 (chicote/terminais novos) |
| Estalo seco único ao reencaixar o J18 | Normal (faísca de carga capacitiva). Se o pino escurece, há desgaste | Olhar os pinos com lupa |

### C. A mecânica como relógio da partida

- **FATO.** O guia de defeitos da família diz que um scanner "morto" é aquele sem ruído de ventilador e sem LED aceso. Ou seja, o próprio fabricante usa o som da ventoinha como sinal de vida. `repo/research/equivalentes-erros/09-ingles-rebrands.md` (problema 19).
- **FATO.** O desenho mecânico de uma revisão da PPQ pede fluxo de ar de 18 CFM; a fonte depende de ventilação forçada. `repo/research/psu/01-ppq-1003d-datasheet-family.md` (linha 78).
- **NÃO VERIFICADO.** Se a ventoinha do 815mfp é ligada direto na fonte ou comandada pela placa principal. No Copytechnet (unidade B) a ventoinha só partiu após o reencaixe, o que sugere comando pela placa, mas não está provado.
- **DEDUÇÃO.** Se a ventoinha for comandada pela SUC, então "ventoinha parada" = "placa não chegou a ligar a ventoinha". Medindo no vídeo o tempo entre ligar e cada som (ventoinha, lâmpada, motor), dá para montar a linha do tempo da partida boa e ver onde a ruim para. **Primeiro teste barato:** seguir o fio da ventoinha até o conector (foto); se ele sai da PPQ, essa ideia cai.
- **Cuidado (DEDUÇÃO).** Se a ventoinha não gira na partida falha e o scanner fica muito tempo ligado assim, a PPQ pode esquentar. Não deixar mais de alguns minutos.

### D. Ferramentas baratas

- **FATO.** phyphox (grátis, Android e iOS, da RWTH Aachen) tem o experimento "Audio Spectrum", que mostra o espectro do microfone e a frequência mais forte. https://phyphox.org/experiment/audio-spectrum/ e https://phyphox.org/download/
- **IDEIA.** Mais simples ainda: gravar vídeo normal (com som), passar para o computador e abrir no Audacity (grátis). A forma de onda mostra cada tique; conta-se quantos por minuto e em que segundo começa a ventoinha.
- **FATO.** Estetoscópio de mecânico no Brasil: Vonder ~R$ 59 (Magazine Luiza), Planatc ES/I-1000 ~R$ 65 (Loja do Mecânico), outros ~R$ 67–92. https://m.magazineluiza.com.br/busca/estetoscopio+mecanico+deteccao+ruido/ ; https://www.lojadomecanico.com.br/subcategorias/3/816/estetoscopio
- **Segurança (DEDUÇÃO, importante).** A PPQ é aberta e o primário tem tensão de rede retificada (centenas de volts). **Não encostar haste metálica** em nada da fonte ligada. Alternativa sem risco: um pedaço de mangueira de aquário (plástico) como tubo de escuta, mantido a 1–2 cm das peças, sem tocar. Serve para dizer se o tique vem do transformador, do indutor do PFC ou da placa do scanner.

### E. Olho e nariz

- **FATO.** As fotos da PPQ da CAMP mostram sinais de conserto anterior (etiqueta "LIGA FONTE", soldas refeitas, etiqueta do FAN4803 no dissipador) e cola branca/cinza; **não dá para ver a base da maioria dos capacitores**. O próprio inventário pede fotos laterais na altura da placa. `repo/research/psu/15-photo-inventory-and-part-datasheets.md` (seção A.6 e item 12).
- **FATO (relatos).** Cola que escurece com calor e envelhece pode ficar levemente condutiva e corrosiva. Em fontes da família do FAN4803, um caso confirmado teve resistores de alto valor do divisor do PFC sob cola, lendo errado na placa e certo fora dela. https://www.reddit.com/r/audiorepair/comments/4epz1j/beware_of_conductive_glue_in_80s_amps/ ; https://siber-sonic.com/audio/carnage.html ; `repo/research/psu/13` (caso C1).
- **FATO (relatos).** Capacitor pequeno pode estar ruim **sem estufar**; um técnico recomenda trocar todos os eletrolíticos (exceto o grande) se não houver medidor de ESR. `repo/research/psu/11` (linha 176). Ou seja, olhar ajuda a achar, mas "parece bom" não absolve.
- **DEDUÇÃO.** O que procurar, em ordem: (1) topo ou base de capacitor abaulado ou com crosta; (2) cola **marrom-escura e dura** perto de resistores do primário ou do PFC; (3) placa escurecida em volta de resistores de potência (partida de 15 kΩ, relatório 07); (4) anel trincado em volta dos pinos de peças pesadas (transformador, indutores, CN2/CN3) e nos pinos do J18; (5) cheiro adocicado ou de peixe perto de um capacitor (eletrólito vazando) ou cheiro de queimado. Nada disso foi visto até agora; é lista de inspeção.

### F. Hawk-Eye G36

- **DEDUÇÃO.** O G36 tem o mesmo defeito de partida (reencaixar o conector). Gravar o mesmo vídeo nele. Se os dois ficam em silêncio na partida falha e com fonte estável, o defeito comum está nas placas Contex (relatório 49), não nas fontes.

## O que isso muda para a CAMP

1. **Na segunda, antes de qualquer compra (custo zero, 20 min):** filmar com o celular, com som, perto da PPQ e dos LEDs: 3 partidas falhas e 3 boas (após reencaixe), mais 1 com a ATX. Anotar no vídeo o segundo em que se liga a tomada.
2. **Ouvir a PPQ na partida falha com tubo plástico.** Tique = seguir o relatório 07 (VCC do FAN4803). Silêncio = seguir relatórios 24/43/48 (subida e reset). Isso escolhe qual kit comprar.
3. **Seguir o fio da ventoinha** até a origem (foto). Se vier da SUC, o som da ventoinha vira indicador grátis de "placa ligou".
4. **Fotos laterais da PPQ** na altura da placa, com lanterna rasante, para fechar a questão de cola escura e capacitores estufados (pedido antigo do `research/psu/15`).
5. Repetir o vídeo no Hawk-Eye G36.
6. Opcional: estetoscópio de mecânico (~R$ 60) só para a mecânica e a placa do scanner; **nunca** encostado na fonte ligada.

O tema rende pouco em termos de achado novo: o som do tique já estava no repositório. O valor aqui é usar o som como **teste de triagem de custo zero** que separa "fonte ciclando" de "fonte estável e placa sem partida".

## Fontes

- Repositório: `research/psu/01`, `03`, `11`, `13`, `15`; `research/equivalentes-erros/09-ingles-rebrands.md`; `docs/pt-BR/hp815mfp-registro-de-testes.md`.
- Elektronikforumet, PPQ-1003D: https://elektronikforumet.com/forum/viewtopic.php?t=64015
- Copytechnet, 815mfp não liga: https://www.copytechnet.com/forum/technical-forums/fax-printer-technical-discussion/hp/70307-hp-designjet-815mfp-wide-format-scanner-won-t-turn-on-help
- Electro-Tech-Online, tique em fonte chaveada: https://www.electro-tech-online.com/threads/ticking-noise-on-a-switching-psu.106437/
- EEVblog, chiado e partida intermitente: https://www.eevblog.com/forum/projects/strange-psu-noise-intermittent-startup-failure-(with-vid)/
- Cola condutiva: https://www.reddit.com/r/audiorepair/comments/4epz1j/beware_of_conductive_glue_in_80s_amps/ ; https://siber-sonic.com/audio/carnage.html
- phyphox: https://phyphox.org/experiment/audio-spectrum/ ; https://phyphox.org/download/
- Estetoscópios no Brasil: https://m.magazineluiza.com.br/busca/estetoscopio+mecanico+deteccao+ruido/ ; https://www.lojadomecanico.com.br/subcategorias/3/816/estetoscopio
