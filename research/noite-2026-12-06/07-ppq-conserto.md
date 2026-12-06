# 07 - Conserto da fonte Mean Well PPQ-1003D / placa PPQ-1003-R4

Data: 5-6/dez/2026. Só pesquisa e leitura. Nada foi medido na unidade da CAMP.
Base já lida (não repito aqui): `/home/claude/repo/research/psu/` relatórios 02, 03, 07, 11, 12, 13, 14 e 15, mais `docs/pt-BR/hp815mfp-registro-de-testes.md` e `hp815mfp-roteiro-de-bancada.md`.

Rótulos: **FATO** = lido na fonte citada. **RELATO** = alguém contou num fórum (lido por mim). **DEDUÇÃO** = raciocínio meu. **NÃO VERIFICADO** = não consegui confirmar.

## Resumo

1. O esquema desenhado à mão do Elforum **não pode ser recuperado** por meios públicos: o anexo sumiu da página e não há cópia no Internet Archive. Só o autor (Cat6) ou um login no fórum dariam acesso.
2. Pouca coisa nova nos fóruns: um caso russo em que o próprio FAN4803 derrubava o VCC (trocou o CI, resolveu) e um alerta polonês de 2026 de que **FAN4803 falsificados da China não funcionam**. Nada em turco ou espanhol além do que o repositório já tinha.
3. Ponto central: numa partida falha a fonte **está funcionando** (+5 V = 4,95 V). Então o circuito de partida do primário (15 kΩ, 2SC4242, zener 13,6 V) **não é o primeiro suspeito**. Os primeiros são a forma da subida dos trilhos, o 3,3 V do mag-amp e a carga mínima.
4. Abaixo está uma lista ordenada: primeiro 5 testes sem abrir a fonte, depois peças por bloco, cada bloco ligado ao que o osciloscópio mostrar.
5. Antes de comprar peças: descobrir **qual fonte o Hawk-Eye G36 usa**. Se for outra fonte com o mesmo defeito, o problema provavelmente está nas placas Contex, não na PPQ.

## Achados

### A. O esquema desenhado à mão do Elforum

- **FATO.** No post de 2011-04-08 (usuário Cat6), o texto diz que ele anexa uma foto do "esquema de alimentação do FAN4803CP2" e duas capturas do pino 7 ("tens pin 7.jpg" e "tens pin 7_2.jpg"). Ele escreve que o desenho mostra a partida pelo 2SC4242 e depois a alimentação pelo circuito do PFC, e que "o capacitor ao lado do CI está bom". Fonte: https://www.elforum.info/topic/33851-fan4803-ml4803/page/2/ (comentário 461058).
- **FATO.** Baixei o HTML bruto da página 2 e procurei qualquer marca de anexo (links de anexo, IDs de arquivo, imagens de post). Não há nenhuma. Só restam o texto e as imagens do próprio fórum (avatares, emoticons).
- **FATO.** A API de disponibilidade do Internet Archive não tem cópia nem do endereço atual (elforum.info/topic/33851...) nem do endereço antigo (elforum.ro/index.php?showtopic=33851). A consulta direta ao índice do arquivo foi bloqueada pela rede desta sessão; não consegui ir mais fundo.
- **FATO.** Em 2011-05-03 Cat6 diz que desenhou o esquema da placa inteira e desistiu do conserto. Esse desenho nunca foi postado (relatório 11 do repositório já tinha isso).
- **DEDUÇÃO.** Pelo texto, o desenho perdido mostra só o que o relatório 12 já descreve: 15 kΩ da rede retificada, 2SC4242 com zener de 13,6 V na base, capacitores de 1 µF, 4,7 µF e 470 µF, e o enrolamento do indutor do PFC assumindo depois. Perder a imagem não muda a lista de peças.
- **O que daria para fazer (não fiz, por regra):** o Rafael pode criar conta no Elforum e mandar mensagem privada ao Cat6 pedindo as imagens. O perfil é https://www.elforum.info/profile/182191-cat6/. É um tiro no escuro (2011).

### B. Falhas típicas de partida em fontes com FAN4803 / ML4803

O que já estava no repositório (relatórios 12 e 13), resumido em uma linha cada:
- Na família de controladores, os culpados **confirmados** foram: resistores do divisor do PFC sob cola condutiva, zener de 15 V em curto, eletrolítico do secundário, resistor do regulador de 3,3 V e o próprio CI. Nenhum relato confirmou o eletrolítico do VCC como culpado de partida intermitente nessa família.
- Numa fonte Mean Well com 2SK2850 (modelo não informado), os dois eletrolíticos pequenos do primário estavam com ESR alto (7 Ω e 20 Ω); trocar os dois resolveu (RELATO, electronicwerkstatt.de, já no relatório 12).
- Numa FSP300 com FAN4803, um capacitor pequeno do VCC "virou resistor" (168 Ω entre VCC e terra) (RELATO, forum-monitor 588985, já no repositório).

Novo nesta rodada:
- **RELATO (Rússia, 2008).** Fonte industrial ACE-816AP-RS com FAN4803: a chave que alimenta o CI abria, mas o VCC ficava em 2,5 V em vez de 16 V. O técnico trocou o FAN4803 e o tópico termina aí, sugerindo conserto. Lição: se o VCC não sobe, o CI pode estar puxando a tensão para baixo. https://forum-monitor.net.ru/threads/213708/
- **RELATO (Polônia, abril de 2026).** Um técnico procura FAN4803 original em DIP-8 porque "as falsificações da China não funcionam", mesmo com aparência idêntica. Lição: se o CI tiver de ser trocado, comprar só de distribuidor autorizado ou retirar de sucata conhecida. https://www.elektroda.pl/rtvforum/topic4171884.html
- **RELATO (Polônia, 2019).** Fonte 12 V 12,5 A com FAN4803 sem saída: os conselhos foram fusível, MOSFETs, resistores de potência, tensão no capacitor principal e no pino 7. Sem desfecho. Só confirma que o pino 7 (VCC) é o primeiro ponto a medir. https://www.elektroda.pl/rtvforum/topic3573431.html
- **Buscas sem resultado útil:** turco (donanimhaber, mekatronik, elektrikport), espanhol (yoreparo, forosdeelectronica), EEVblog e Badcaps com "FAN4803" (só casos já lidos ou de outros controladores). Nenhum relato novo de PPQ-1003 em nenhuma língua. Um tópico do Reddit sobre FAN4803 sem saída não abriu (site bloqueado para a ferramenta): NÃO VERIFICADO.

### C. Margem do circuito de partida (zener 13,6 V, 2SC4242, 15 kΩ)

- **FATO.** FAN4803: liga com VCC entre 11,5 e 12,5 V; desliga em 9,1 V (datasheet Fairchild, já no relatório 13: https://www.mouser.co.uk/ds/2/308/FAN4803-1122286.pdf).
- **RELATO.** Na placa PPQ-1003-R4 do Elforum, a partida é um seguidor de emissor: zener de 13,6 V na base do 2SC4242, alimentado por 15 kΩ da rede retificada (relatório 12).
- **DEDUÇÃO (conta minha).** Com zener de ±5 %, a base fica entre 12,9 e 14,3 V. Tirando cerca de 0,6-0,7 V da junção base-emissor, o VCC de partida fica entre cerca de 12,2 e 13,7 V. No pior caso (zener baixo e CI com limiar alto, 12,5 V) **o CI pode não ligar**. A tolerância real do zener é desconhecida.
- **DEDUÇÃO.** O 15 kΩ só fornece alguns mA. O CI mais o acionamento dos dois MOSFETs gasta mais que isso, então o enrolamento do indutor do PFC precisa assumir rápido. Com pouca carga o PFC chaveia pouco (relatório 13), e esse enrolamento entrega menos energia. Em rede de 127 V a corrente do 15 kΩ é cerca de metade da que há em 220 V (relatório 12). Tudo isso deixa a partida mais apertada com o scanner ainda em reset.
- **DEDUÇÃO importante.** Uma partida apertada no primário apareceria como **soluço**: os trilhos sobem um pouco, caem e tentam de novo antes de firmar. A placa poderia travar nessa subida "gaguejante" e continuar travada depois que a fonte firma em 4,95 V. Isso é testável no osciloscópio (passo 0.3 abaixo). Se a subida for limpa, o primário sai da lista.

### D. Por que "reconectar o J18" faz partir

- **FATO.** Numa partida falha, o +5 V mediu 4,95 V; numa boa, 5,03 V. O +3 V **não foi medido** numa partida falha. Com fonte ATX o scanner parte sempre. (`docs/pt-BR/hp815mfp-registro-de-testes.md`, linhas 1-3 e 5.)
- **FATO.** A sobretensão da PPQ trava até tirar da tomada; tirar só a carga não destrava (datasheet, relatório 07).
- **DEDUÇÃO.** Ao reconectar o J18, os trilhos já estão regulados. A placa recebe uma subida rápida (fração de milissegundo a poucos ms), parecida com a de uma ATX (0,1 a 20 ms, relatório 07). Na partida pela tomada, a PPQ sobe em cerca de 50 ms, com o 3,3 V vindo de um mag-amp que depende do 5 V. Então o que muda entre falha e sucesso é **a forma e a ordem da subida**, não a tensão final.
- **DEDUÇÃO.** Isso põe na frente: (1) carga mínima abaixo de 2 A no +5 V com a placa em reset; (2) 3,3 V atrasado, baixo ou com degrau (mag-amp); (3) subida com degrau ou soluço (capacitores de saída ou partida do primário). A trava de sobretensão (BT169D) fica por último: com ela disparada a saída seria zero, não 4,95 V.
- **DEDUÇÃO.** O Hawk-Eye G36 tem o mesmo sintoma. Não achei qual fonte ele usa (busca sem resultado; o Contex Cougar 36 usa outra, LME 6741A, relatório `equivalentes-erros/07`). Se o G36 tiver fonte diferente da PPQ, a causa comum mais provável é a sensibilidade das placas Contex à subida lenta, e trocar peças da PPQ pode não resolver.

## Lista ordenada para o sintoma "só parte reconectando o J18"

Segurança: tudo da etapa 0 e da etapa 1 é no **secundário** (até 24 V). A etapa 2 é no **primário** (cerca de 400 V): só com transformador de isolamento, ou com a fonte fora da tomada e 15 V externos no VCC, como no relatório 13. Descarregar o capacitor principal antes de tocar.

### Etapa 0 - sem abrir a fonte, sem comprar nada

| # | O que fazer | O que decide |
|---|---|---|
| 0.1 | Numa partida falha, medir com multímetro no J18: +3, +5, 12V_CAM e o 24 V | Se o +3 estiver baixo (perto de 2,9 V) ou o 12 V fora, o foco vai para o mag-amp e a carga mínima |
| 0.2 | Carga de teste em paralelo com o scanner: 2,5 Ω em dissipador no 5,3 V e 56 Ω 5 W no 12 V (valores do relatório 14). 20 partidas pela tomada com carga, 20 sem | Se passar a partir sempre com carga, a causa é carga mínima. Solução pode ser só deixar a carga fixa |
| 0.3 | Osciloscópio: disparo único no +5 V, 200 ms/div para ver os primeiros 2 s, CH +3 junto. Comparar com a ATX | Soluço (sobe e cai) aponta o primário (etapa 2). Degrau, recuo ou +3 atrasado apontam o secundário (etapa 1). Subida limpa e igual à boa aponta a placa, não a fonte |
| 0.4 | Abrir o Hawk-Eye G36 e fotografar a etiqueta da fonte | Fonte diferente com o mesmo defeito = olhar o reset das placas antes de gastar com a PPQ |
| 0.5 | Anotar se a tomada é 127 V ou 220 V. Se houver 220 V disponível, repetir 0.2 em 220 V (a PPQ aceita 90-264 V) | Se em 220 V partir sempre, o primário está no limite: etapa 2 |

Também pedir ao técnico que já mexeu na fonte **a lista do que ele trocou** (as fotos mostram soldas refeitas e um capacitor diferente, relatório 15). Isso evita trocar a mesma peça duas vezes.

### Etapa 1 - secundário (se 0.1 ou 0.3 apontarem para cá)

Em ordem:
1. **Eletrolíticos de saída do 3,3 V e do 5 V.** Medir ESR fora do circuito; trocar por 105 °C de baixa impedância, mesma capacitância e tensão igual ou maior. É o culpado confirmado mais comum na família (relatório 13). Valores: ler na placa (ilegíveis nas fotos atuais, relatório 15).
2. **Controle do mag-amp do 3,3 V:** SHR1 (provável TL431), transistor 2SA1020, os resistores do divisor e o capacitor pequeno dessa malha. Testar o TL431 fora do circuito; medir resistores. Atenção: TL431 e TLV431 não são trocáveis (relatório 15).
3. **Malha principal:** U5 (LM358P) e os dois optoacopladores U1/U2 (relato: PC123). Trocar os dois pelo mesmo código e faixa de ganho (relatório 06). Não esperar que isso sozinho resolva.
4. **Trimpots SVR1 e SVR2:** girar devagar com o multímetro ligado. Saltos na leitura = contato oxidado, trocar.
5. **Soldas e terminais:** refazer as soldas antigas com fluxo queimado e os terminais JST VH da saída (relatório 07).

### Etapa 2 - primário (só se 0.3 mostrar soluço ou 0.5 mostrar diferença entre 127 V e 220 V)

Em ordem (do mais barato e mais citado para o mais caro):
6. **Eletrolíticos pequenos do VCC:** dois de 1 µF/50 V, um de 4,7 µF/50 V e um de 470 µF/25 V (relato do Elforum; confirmar na placa). Trocar todos por 105 °C, sem confiar só no capacímetro: o problema é ESR (conselho do moderador no Elforum; caso resolvido no electronicwerkstatt).
7. **Zener de 13,6 V da base do 2SC4242:** tirar e medir a tensão de zener com fonte de bancada e resistor de 1-2 kΩ. Abaixo de cerca de 13,2 V, a margem some (conta da seção C). Trocar por zener de 13,6 V; não aumentar o valor por conta própria.
8. **Resistor de 15 kΩ:** medir fora do circuito. Resistor de alto valor sob tensão alta tende a subir de valor ou abrir (conhecimento geral de reparo, NÃO VERIFICADO para esta placa). Trocar pelo mesmo valor e potência.
9. **2SC4242:** medir fuga coletor-emissor e ganho fora do circuito. É peça de 400 V em TO-220.
10. **Diodo e resistor do enrolamento auxiliar do indutor do PFC:** existem pelo princípio do circuito, mas não estão identificados nas fotos (NÃO VERIFICADO). Medir diodo em modo diodo e resistor fora do circuito.
11. **FAN4803CP2:** só depois de tudo acima. Tem de ser a versão **-2** (67/134 kHz); a -1 não serve (relatório 02). Fugir de oferta barata de marketplace: há relato de falsificação que não funciona (Elektroda 2026).

### Etapa 3 - só se a saída for a zero e só voltar tirando da tomada

12. Caminho da sobretensão: zeners de 3,6 V e 5,4 V do secundário, o segundo optoacoplador e o tiristor SCR1 (BT169D). Com a medição atual (4,95 V numa falha) isso é improvável.

## O que isso muda para a CAMP

1. **Não comprar peças ainda.** Fazer primeiro a etapa 0 (multímetro, carga de teste e osciloscópio, que chega na semana de 7/dez). O resultado diz se vale abrir o primário.
2. **Medir o +3 V numa partida falha.** É a medida que falta e custa zero.
3. **Fotografar a etiqueta da fonte do Hawk-Eye G36.** Se não for uma PPQ-1003D, priorizar o reset da placa e a solução de partida com atraso que já está no projeto `design/psu-v2/06-sequencing-reset-protection.md`.
4. **Pedir ao técnico anterior a lista do que foi trocado.**
5. **Parar de reconectar o J18 com a fonte ligada** como rotina: estraga os contatos estanhados (relatório 07). Para testes, ligar e desligar pela tomada.
6. Se a etapa 2 for necessária, o kit mínimo é: 2 x 1 µF/50 V, 1 x 4,7 µF/50 V, 1 x 470 µF/25 V (todos 105 °C), 1 zener 13,6 V, 1 resistor 15 kΩ da mesma potência. Conferir valores na placa antes. Comprar em loja no Brasil (opções no relatório 05). FAN4803CP2 só de fonte confiável.
7. Esquema do Elforum: considerar perdido. Opcional: o Rafael pedir ao Cat6 por mensagem no fórum.

## Fontes

Novas nesta rodada:
- Elforum, tópico "FAN4803 (ML4803)", página 2, post de Cat6 de 2011-04-08 (HTML bruto conferido, sem anexos): https://www.elforum.info/topic/33851-fan4803-ml4803/page/2/
- Elforum, páginas 1 e 3: https://www.elforum.info/topic/33851-fan4803-ml4803/ e https://www.elforum.info/topic/33851-fan4803-ml4803/page/3/
- Internet Archive, API de disponibilidade (sem cópias): http://archive.org/wayback/available?url=elforum.ro/index.php?showtopic=33851 e http://archive.org/wayback/available?url=www.elforum.info/topic/33851-fan4803-ml4803/page/2/
- Forum Monitor (Rússia), ACE-816AP-RS com FAN4803, VCC em 2,5 V, CI trocado: https://forum-monitor.net.ru/threads/213708/
- Elektroda (Polônia), FAN4803 falsificado não funciona (2026): https://www.elektroda.pl/rtvforum/topic4171884.html
- Elektroda (Polônia), fonte 12 V com FAN4803 sem saída (2019): https://www.elektroda.pl/rtvforum/topic3573431.html
- Elektroda, lista de tópicos com FAN4803: https://poszukaj.elektroda.pl/szukaj,fan4803.html

Do repositório (base, não repetida):
- `/home/claude/repo/research/psu/12-schematic-hunt-and-siblings.md` (circuito de partida da PPQ-1003-R4, Electronica Pascual, electronicwerkstatt)
- `/home/claude/repo/research/psu/13-controller-startup-deep-dive.md` (números do FAN4803, culpados confirmados na família)
- `/home/claude/repo/research/psu/14-magamp-minload-ovp-deep-dive.md` (mag-amp, carga de teste)
- `/home/claude/repo/research/psu/07-startup-minload-protections.md`, `11-threads-read-in-full.md`, `15-photo-inventory-and-part-datasheets.md`, `06-optocoupler-tl431-feedback.md`, `02-fan4803-controller.md`, `05-capacitors-and-brazil-sources.md`
- `/home/claude/repo/research/equivalentes-erros/07-europa-leste-turco.md` (Cougar 36 usa fonte LME 6741A)
- `/home/claude/repo/docs/pt-BR/hp815mfp-registro-de-testes.md` (medições 4,95 V / 5,03 V / ATX)
- Datasheet FAN4803 (Fairchild REV 1.2.3): https://www.mouser.co.uk/ds/2/308/FAN4803-1122286.pdf
