# 15 - Inventário de fotos da PPQ-1003D e fatos de datasheet das peças identificadas

English version: [15-photo-inventory-and-part-datasheets.en.md](15-photo-inventory-and-part-datasheets.en.md)

Data da pesquisa: 2026-12-05. Escopo: (A) o que realmente pode ser lido nas fotos locais da nossa unidade; (B) fatos de datasheet das peças identificadas, mais o histórico das marcas de capacitor.

Rótulos: **VERIFICADO** = lido com clareza na foto indicada / lido na página baixada; **PARCIAL** = parte da marcação lida, o resto escondido ou borrado; **NÃO VERIFICADO** = resultado de busca ou só o título, página não lida; **DEDUÇÃO** = meu raciocínio, não é leitura nem afirmação de fonte. Confiança de leitura nas tabelas: NÍTIDO / PARCIAL / PALPITE / ILEGÍVEL.

## Resumo (pt-BR)

- Abri todas as imagens das duas pastas. Só 7 fotos distintas mostram a fonte (mais 3 recortes do lado da solda e 1 figura do manual); o resto é placa lógica, FireWire, painel, etiquetas e DIP switches.
- Leituras seguras: controlador **FAN4803 CP2** (Fairchild, lote B26AD), **U5 = LM358P** (Texas), capacitor principal **Rubycon 85 °C 100 µF** (tensão escondida pela etiqueta), placa **PPQ-1003-R4 / 2001-11-02 / carimbo 0309**, filmes "223J 100V" e ".15J100", capacitor X2 MKP.
- Leituras parciais: **SCR1** parece **BT169D** (lê-se "?T169D / W 31"); um eletrolítico pequeno perto de ZD1 marca **"47 µF, -40+105 °C"** (pode haver vírgula escondida: não comprar por esta leitura); C9 só mostra "105 °C".
- Ilegíveis nas fotos atuais: **U1/U2 (optoacopladores), SHR1 (referência), todos os capacitores de saída, todos os zeners, RTH1, os semicondutores dos dissipadores e o valor dos trimpots**.
- **A fonte já foi reparada antes**: há etiqueta de oficina ("LIGA FONTE") no lado da solda, etiqueta manuscrita "CI 8 pinos DIP FAN4803" no dissipador e várias soldas refeitas à mão com fluxo queimado, inclusive nos 8 pinos de um CI DIP (provavelmente o FAN4803) e em vários componentes de dois terminais. Um capacitor de capa azul/violeta destoa dos demais.
- Layout: U1 e U2 ficam sobre um rasgo de isolação entre os dois dissipadores; U5 (LM358P) e SHR1 estão do lado secundário; SCR1 está do lado primário, colado ao FAN4803 (coerente com trava de sobretensão, dedução).
- Pesquisa: PC123 é do tipo "isolação reforçada" e as faixas de ganho são diferentes das do PC817 (L/M/N/E contra A/B/C/D); EL817 e LTV-817 têm Vceo de 35 V contra 80 V dos Sharp; TL431 (2,495 V, até 36 V) e TLV431 (1,24 V, até 6 V) não são trocáveis e a marcação no corpo os distingue.
- Marcas de capacitor: não achei declaração oficial da Mean Well; relatos de fórum mostram CapXon, Jamicon, Samxon, Elite e Rubycon em fontes Mean Well. Na nossa, o único fabricante lido é Rubycon (no capacitor principal). A "praga dos capacitores" (1999-2007) atingiu sobretudo marcas taiwanesas de baixa impedância.
- No fim há a lista exata de fotos que faltam para fechar a lista de peças.

---

## Parte A - Inventário de fotos

### A.0 Quais arquivos mostram a fonte

Todos os arquivos `.jpg`/`.png` em `/home/claude/agents/fonte/` e `/mnt/user-data/uploads/` foram abertos (folhas de contato de cada arquivo único, depois recortes em resolução total das fotos da fonte). Os arquivos `t_*.jpg` em `agents/fonte/` são cópias reduzidas dos uploads, com o mesmo nome em estilo de hash; `s1.jpg`/`s2.jpg` são folhas de contato. Doze uploads são duplicatas idênticas byte a byte (listadas entre parênteses).

| Foto da fonte (nome curto usado abaixo) | Arquivo | Vista |
|---|---|---|
| **TOP** | `/mnt/user-data/uploads/a80da3a3-image.jpg` (= `ffb179d0`) | Placa inteira vista de cima, lado dos componentes |
| **OUT** | `/mnt/user-data/uploads/ba75d96b-image.jpg` (= `eb455701`) | Extremidade de saída e transformador principal |
| **CTRL-1** | `/mnt/user-data/uploads/dd9762f9-image.jpg` (= `dda84c05`) | Optoacopladores, U5, SHR1 (melhor vista da área de realimentação) |
| **CTRL-2** | `/mnt/user-data/uploads/ad16e932-image.jpg` (= `cf4e22b8`) | Dissipador do secundário, U5, optoacopladores, parte do primário |
| **CTRL-3** | `/mnt/user-data/uploads/a25935f7-image.jpg` (= `f74454a2`) | Oblíqua: marcação do U5, FAN4803, C9, área do ZD1 |
| **PRI** | `/mnt/user-data/uploads/7b8ee6e0-image.png` (= `b8c71720`) | Oblíqua baixa do canto de controle do primário (melhor foto isolada) |
| **BULK** | `/mnt/user-data/uploads/5d372f49-image.png` | Close da etiqueta do capacitor principal e do FAN4803 |
| **SOLDER** | `/mnt/user-data/uploads/2ac6c574-image.jpg` (= `7920a25d`); detalhes `/home/claude/agents/fonte/p1.jpg`, `p2.jpg`, `p3.jpg` | Lado da solda |
| Figura do manual | `/home/claude/agents/fonte/m33-033.png` | "Fig. 3-1 SMPS Test Points" do manual de serviço (desenho, não a nossa unidade) |

Não são a fonte (ignorados): placa controladora do scanner e detalhes (`02605ca3`, `16a938d3`, `1c0c6a94`, `208ae351`, `62291901`, `96eeb895`, `bb06deb4`, `c7c55faf`, `fd.jpg`, `j18a.jpg`, `z1`-`z5.jpg`), placas FireWire/câmera com TSB43AA82 (`1b4a6492`, `1d4418a4`, `202a77bd`, `211a1315`, `28d25479`, `2b6ba571`, `2bd2c900`, `355d88bb`, `4b420978`, `4bec4970`, `4e5cc18a`, `4f1e8982`, `52d08118`, `71c42430`, `7fffbc2f`, `b31fe7e5`, `c625fa1c`, `da84baaf`, `df2022d7`, `ef921fba`, `ff2666d9`), placa FireWire do PC (`38ebe2c9`), painel do operador (`61180cb8`), DIP switches (`a1c28908`, `aabdc2b4`), plaqueta de identificação (`a37fc864`), interior do scanner (`eaca760d`), captura de tela da tabela de tensões (`23c25509`), páginas do manual (`m24`, `m49`, `m50`).

Os recortes de trabalho estão em `/home/claude/agents/fonte/crops/` (41 arquivos). Os seis mais úteis foram copiados para `/home/claude/repo/hardware/photos/psu-crops/`:

| Arquivo | Mostra |
|---|---|
| `primary-controller-area_FAN4803_SCR1_C9_ZD8_RTH1_bulk-cap.jpg` | Da PRI: FAN4803, marcação do SCR1, C9, capacitor de 47 µF, ZD8, footprint do RTH1, impressão do capacitor principal, capacitor X2 |
| `feedback-area_U1-U2-optos_U5_SHR1_isolation-slot.jpg` | Da CTRL-1 (girada para a posição normal): U1, U2 sobre o rasgo, U5, SHR1, designadores dos resistores |
| `U5_LM358P_marking.jpg` | Da CTRL-3: logotipo da TI e "LM358P" |
| `small-electrolytic-near-ZD1_47uF-105C_partial.jpg` | Da PRI: o capacitor "47 µF -40+105 °C" |
| `output-capacitors-tops-only_unreadable.jpg` | Da OUT: os capacitores de saída (mostra por que não podem ser lidos) |
| `solder-side_reworked-joints-burnt-flux_spark-gap.jpg` | Do `p1.jpg`: soldas refeitas à mão, fileira de ilhas DIP-8, centelhador em dente de serra |

### A.1 Placa, etiquetas, parte mecânica

| Item | Marcação lida | Conf. | Foto / região | Lado | Notas |
|---|---|---|---|---|---|
| Serigrafia da PCI | `PPQ-1003-R4`, `2001-11-02`, carimbo matricial `0309`, `HZ` num círculo, `94V0`, nome do projetista na borda | NÍTIDO | TOP centro; CTRL-1; CTRL-2 | - | DEDUÇÃO: `0309` é um carimbo de data de produção (ano 03, semana 09, ou o inverso); a revisão do layout da placa é de nov. 2001. Isso é mais antigo que o "2005" do brief; o carimbo é o que a foto mostra. |
| Etiqueta da unidade (enrolada no capacitor principal) | `MODEL:PPQ-1003D`; `INPUT: 100-240VAC 1.65A 50/60Hz`; `OUTPUT: V1 +3.3V 10A, V2 +5V 10A, V3 +12V 2.0..., V4 +24V 0.3...` | NÍTIDO (últimos dígitos de V3/V4 cortados) | BULK; PRI | - | Confere com as especificações do datasheet no relatório 01. |
| Fusível | Serigrafia `F 4A/250V`; fusível de cartucho em presilhas | PARCIAL | TOP canto inferior direito | Primário | Impressão do corpo não visível. |
| Texto de advertência | "...PROTECTION AGAINST FIRE REPLACE ONLY WITH SAME TYPE AND RATING OF FUSE" | NÍTIDO | PRI; CTRL-1/2 | - | Corre ao longo da borda da placa ao lado do CN1, dos optoacopladores e do U5. |
| CN1 | `CN1`, `AC/N`, `AC/L`; conector branco | NÍTIDO | TOP; PRI | Primário | Entrada CA. |
| Conectores de saída | Dois conectores brancos com capa lado a lado, pinos contados 8 + 5; designadores não legíveis | PARCIAL | TOP em cima; OUT | Secundário | DEDUÇÃO: CN3 (8 pinos) e CN2 (5 pinos), conforme o datasheet no relatório 01. |
| LED1 | `LED1`, LED verde | NÍTIDO | TOP canto superior direito | Secundário | Indicador de saída presente (DEDUÇÃO). |
| Dissipadores | Dois perfis de alumínio aletados; o do primário carrega 2 peças de tamanho TO-220 parafusadas, o do secundário pelo menos 2 | PARCIAL | TOP; OUT; CTRL-2 | Ambos | As marcações das peças estão viradas para o dissipador ou na sombra: ILEGÍVEL. |

### A.2 Capacitores eletrolíticos

Os diâmetros são estimativas comparadas com o corpo do DIP-8 (erro de pelo menos 2 mm). "Posição" usa a serigrafia legível mais próxima; quando o designador do próprio capacitor está escondido, isso é dito.

| Designador / posição | Marcação lida | Conf. | Foto / região | Lado | Provável função (DEDUÇÃO) |
|---|---|---|---|---|---|
| Capacitor principal (`C5` está impresso ao lado; não é certo que seja o designador desta peça) | `Rubycon`, `CE 85°C`, `...V 100µF(M)`; disco branco no topo impresso `IMPACT`; dígitos da tensão escondidos sob a etiqueta do modelo | Marca, 100 µF, 85 °C NÍTIDO; tensão e série ILEGÍVEL | PRI centro; BULK; TOP | Primário | Armazenamento do barramento do PFC. O "CE" antes da temperatura é um código de tipo impresso em eletrolíticos japoneses, não um nome de série (DEDUÇÃO; existe um tópico de fórum sobre marcações "CE", mas não foi lido: https://www.badcaps.net/forum/general-topics/general-capacitor-questions-issues/90967-old-capacitor-series-with-ce-markings?p=1613804 , NÃO VERIFICADO). Diâmetro de cerca de 22-25 mm. |
| `C9` (ao lado de D1, R6, C1 e do capacitor X2) | `-40+105°C` na capa; valor e tensão no lado escondido | PARCIAL (só temperatura) | PRI esquerda; CTRL-3 embaixo | Primário | Capacitor pequeno (cerca de 5 mm) a poucos cm do controlador: candidato a desacoplamento do VCC ou da partida do controlador. Precisa ser lido. |
| Capacitor ao lado de `ZD1` / `J22`, entre o FAN4803 e o dissipador do primário (designador próprio escondido; `C14` impresso perto) | `47µF` (uma vírgula decimal ou um dígito inicial pode estar escondido pela curvatura, então 4,7 µF não está excluído), `-40+105°C`, marca de alívio; tensão não visível | PARCIAL | PRI direita; CTRL-3 centro | Primário | O outro candidato a reservatório do VCC do FAN4803 (fica ao lado de ZD1, D13, R37 e SCR1). Ler antes de encomendar. |
| `C21` (ao lado de `D7`) | Só fragmentos da borda | ILEGÍVEL | OUT canto inferior esquerdo; TOP | Primário | Capacitor pequeno (cerca de 5 mm) ao lado do indutor do PFC: acionamento de portão ou alimentação auxiliar. |
| Capacitor de capa azul/violeta ao lado de C21 / `D5` | Só fragmentos de borda "10" e "0" | ILEGÍVEL | OUT canto inferior esquerdo; TOP | Primário | Cerca de 8-10 mm. A cor da capa difere de todos os outros capacitores da placa: ou outra marca/série de fábrica, ou uma substituição (DEDUÇÃO; ver A.6). |
| Capacitor pequeno no canto do primário abaixo do azul (serigrafia `C2?`) | nenhuma | ILEGÍVEL | TOP à esquerda do capacitor principal | Primário | Auxiliar. |
| Capacitor pequeno de topo cinza entre o capacitor principal e o indutor do PFC | nenhuma | ILEGÍVEL | TOP | Primário | Desconhecido. |
| Dois capacitores pequenos lado a lado perto de `C48`, ao lado de `SHR1` e de um zener | Fragmentos de borda ("3", "0") | ILEGÍVEL | CTRL-1 direita; TOP | Secundário | Ficam na área da referência / amp-op: alimentação do amp-op e compensação da malha ou partida suave (DEDUÇÃO). |
| Cinco capacitores na borda de saída (quatro em fila atrás dos conectores, um entre os dois toroides) | Capa preta, alívio em "K" de três linhas; fragmentos de borda "40", "°C", "25", "2" | ILEGÍVEL (nenhum valor, tensão ou marca completos) | OUT em cima; TOP em cima | Secundário | Filtros de saída dos trilhos de 3,3 V e 5 V (maiores correntes). Cerca de 10 mm cada. |
| Um capacitor no canto junto ao `SVR1` | Capa preta, alívio em K | ILEGÍVEL | CTRL-2 canto superior direito; TOP | Secundário | Filtro de saída do 12 V ou do 24 V (DEDUÇÃO). Cerca de 10 mm. |
| Um capacitor pequeno entre as duas peças azuis de filme/cerâmica perto do `LED1` | nenhuma | ILEGÍVEL | TOP canto superior direito | Secundário | 24 V ou pós-filtro (DEDUÇÃO). |

Contagem: 15 eletrolíticos vistos (7 no primário, incluindo o principal, 8 no secundário). Pode haver mais escondidos sob as abas dos dissipadores.

### A.3 Circuitos integrados, optoacopladores, referência, SCR, transistores

| Designador | Tipo | Marcação lida | Conf. | Foto / região | Lado | Provável função (DEDUÇÃO) |
|---|---|---|---|---|---|---|
| DIP de 8 pinos junto a `C15`/`C16`/`C17`/`C18` (designador próprio escondido) | Controlador PFC + PWM | Logotipo "F" da Fairchild, `B26AD`, `FAN4803`, `CP2` | NÍTIDO | CTRL-3 centro; PRI; BULK | Primário | Controlador. Soldado direto (nenhum soquete visto). |
| `U5` | Amp-op duplo, DIP-8 | Logotipo da Texas Instruments, linha de lote parcialmente legível (termina como `...A0BRG`), `LM358P` | Tipo NÍTIDO; linha de lote PARCIAL | CTRL-3 canto superior esquerdo (recorte `a25_U5.jpg`); posição na CTRL-1 | Secundário | Amplificador de erro da malha do mag-amp (3,3 V) e/ou comparador de OVP; fica entre SHR1 e os optoacopladores. |
| `U1` | Optoacoplador de 4 pinos | Corpo escuro, impressão fraca em várias linhas, não legível em nenhuma ampliação | ILEGÍVEL (posição NÍTIDA) | CTRL-1 canto superior esquerdo; CTRL-2 | Liga primário/secundário | Um dos dois é a realimentação principal, o outro o OVP (diagrama de blocos, relatório 01). Qual é qual não dá para saber pelas fotos. |
| `U2` | Optoacoplador de 4 pinos | Mesmo corpo do U1; impressão não legível | ILEGÍVEL (posição NÍTIDA) | CTRL-1; CTRL-2 | Liga os dois lados | Como acima. |
| `SHR1` | TO-92 | Serigrafia `SHR1` legível; costas arredondadas viradas para a câmera | ILEGÍVEL (posição NÍTIDA) | CTRL-1 direita; CTRL-2 | Secundário | Referência shunt (esperada da família TL431, não confirmada). Ao lado de `C41`, `R58`. |
| `SCR1` | Peça tamanho TO-92, face plana para a câmera | Duas linhas: `?T169D` (primeiro caractere cortado, parece "B" ou "3") e `W 31` | PARCIAL: coerente com **BT169D**; não certo | PRI centro (recorte `7b8_SCR1.jpg`) | Primário | Trava do desligamento por sobretensão (o optoacoplador de OVP dispara o SCR, que mantém o controlador desligado até a CA ser retirada). Fica ao lado do FAN4803, `R27`, `R37`. |
| TO-92 perto de `R37` / `R43` / `R4x` (designador escondido) | Transistor ou regulador | nada visível (costas arredondadas) | ILEGÍVEL | CTRL-2 embaixo; CTRL-3; TOP | Primário | Elemento série de partida / VCC ou buffer do opto. O diagrama de blocos do datasheet menciona um "active start circuit" (relatório 01). |
| TO-92 perto de `D21` / `D22` / `R77` | Transistor ou referência | nada visível | ILEGÍVEL | OUT esquerda; TOP canto superior esquerdo | Secundário | Transistor de reset do mag-amp (fica junto ao trimpot perto de R78/R83 e do toroide verde). |
| TO-220 isolado perto do capacitor de capa azul / `D5` | Dispositivo de potência, aba metálica | nada visível | ILEGÍVEL | TOP à esquerda do capacitor principal | Primário | Desconhecido (diodo do PFC ou um regulador). |

### A.4 Diodos, zeners, termistor, trimpots, passivos, magnéticos

| Designador | Tipo | Marcação lida | Conf. | Foto / região | Lado | Provável função (DEDUÇÃO) |
|---|---|---|---|---|---|---|
| `ZD1` | Zener de vidro, corpo com faixa vermelha | Impressão do corpo não legível | Posição NÍTIDA, valor ILEGÍVEL | PRI direita; CTRL-3 | Primário | Grampo do VCC do FAN4803 (ao lado do capacitor de 47 µF e do J22). |
| `ZD8` | Diodo de vidro, corpo marrom-avermelhado escuro | nada legível | Posição NÍTIDA, valor ILEGÍVEL | PRI esquerda; TOP | Primário | Perto de CN1/C27/RTH1 e do controlador: grampo num nó de sensoriamento ou de VCC. |
| `ZD7`, `ZD10` | Zeners de vidro ao lado do trimpot do canto | nada legível | Designadores PARCIAL (`ZD7` nítido, `ZD10` lido de cabeça para baixo), valores ILEGÍVEL | CTRL-2 canto superior direito; TOP canto superior direito | Secundário | Zeners de limiar de OVP dos trilhos de 5 V e/ou 3,3 V. |
| Zener perto de `C48` / `R53` / `D18` | Zener de vidro | Serigrafia começa com `ZD`, o resto escondido | PARCIAL | CTRL-1 direita | Secundário | Área da referência/OVP. |
| `D1`, `D3`, `D4`, `D5`, `D7`, `D13`, `D18`, `D21`, `D22`, `D24` | Diodos axiais pequenos | Designadores legíveis; impressão do corpo não | Designadores NÍTIDO | TOP; OUT; CTRL-1/2/3 | D1-D7, D13 primário; D18-D24 secundário | D1/D3 ficam entre o capacitor principal e C9 (caminho do retificador de partida / VCC); D24 fica ao lado de L4. |
| `D12`, `D14` | Diodos axiais pretos maiores, lado a lado | Impressão presente, não legível | ILEGÍVEL | CTRL-3 (recorte `a25_D12_D14.jpg`) | Primário | Retificadores do enrolamento auxiliar (VCC) ou do snubber. |
| `RTH1` | Contorno impresso; um disco verde encapsulado por imersão está sobre o footprint; há um furo aberto na placa dentro do contorno | Serigrafia NÍTIDA; corpo sem marcação na face visível | PARCIAL | PRI esquerda; TOP canto inferior direito | Primário | Limitador de corrente de partida NTC em série com a entrada CA. |
| `SVR1` | Trimpot branco de uma volta, fenda em cruz | Serigrafia `SVR1` (lida de cabeça para baixo); valor não visível | PARCIAL | CTRL-2 canto superior direito; TOP | Secundário | A figura do manual de serviço (`m33-033.png`) rotula o SVR1 como ajuste do +5,3 V e o SVR2 como ajuste do +3,3 V. |
| Segundo trimpot perto de `R78`, `R83`, `R82`, `C52` | Mesmo tipo | Designador escondido | PARCIAL (só posição) | OUT esquerda; TOP canto superior esquerdo | Secundário | SVR2 (DEDUÇÃO a partir da figura do manual). |
| Capacitor X (caixa grande creme na entrada) | Filme | `MKP`, `X2`, `...00/56/B`, logotipos de homologação; linha do valor cortada | PARCIAL | PRI esquerda | Primário | Filtro de EMI. `.../56/B` é o final de um código de categoria climática. |
| Capacitor de filme verde encapsulado por imersão acima do FAN4803 | Filme | `223J 100V` | NÍTIDO | BULK; PRI | Primário | 22 nF de temporização/filtro no controlador. |
| Dois capacitores de filme em caixa creme (um em `C15`, um ao lado de `C18`/ZD8) | Filme | `.15J100` num deles; o outro está virado para o outro lado | NÍTIDO (um) | CTRL-3; PRI; TOP | Primário | 0,15 µF 100 V: desacoplamento do controlador (possivelmente desacoplamento do VCC) e compensação. |
| Capacitores de filme verdes encapsulados por imersão `C16`, `C17`, `C18`, `C33`, `C57`, `C52` | Filme | Nenhuma impressão visível | Designadores NÍTIDO | CTRL-1; CTRL-3 | C16-C18 primário; C33, C52, C57 secundário | Redes de compensação. |
| `C11`, outros discos azuis | Disco cerâmico (segurança/snubber) | nada legível | Designador NÍTIDO | OUT; TOP | Primário / ligando os lados | C11 com o resistor grande `R10` ao lado do transformador: snubber. |
| Peça axial laranja ao lado de `R37` | Capacitor cerâmico axial ou indutor | nenhuma | ILEGÍVEL | PRI embaixo; CTRL-3 | Primário | - |
| Transformador principal | Transformador de ferrite com fita amarela | Etiqueta `CA3305?902` (um dígito sobrescrito a caneta; lê-se 5 ou 6) | PARCIAL | OUT; TOP | Liga os lados | Transformador principal do PWM. |
| Indutor do PFC (núcleo EE, fita amarela) | Indutor | Adesivo manuscrito `9400`; pequena etiqueta impressa na fita não legível | PARCIAL | TOP canto inferior esquerdo | Primário | Indutor do boost (com enrolamento auxiliar, segundo a prática do FAN4803, relatório 02). |
| Indutor de modo comum da entrada (carretel seccionado, armação preta) | Indutor | `12280V` e um logotipo de segurança | NÍTIDO | TOP embaixo no centro | Primário | Filtro de EMI. |
| `L4` | Toroide pequeno, núcleo encapsulado escuro, cerca de 10 espiras de fio grosso, composto branco na base | Serigrafia `L4` | NÍTIDO (designador) | OUT esquerda; TOP à esquerda do transformador | Secundário | **Reator saturável do mag-amp do trilho de 3,3 V** (núcleo de laço quadrado encapsulado com poucas espiras, entre o secundário do transformador e o dissipador do secundário, D24 ao lado). DEDUÇÃO, não leitura. |
| Toroide de núcleo verde, poucas espiras grossas | Indutor de saída | nenhuma | - | OUT; TOP canto superior esquerdo | Secundário | Indutor de saída do 3,3 V (perto do segundo trimpot e do conector de 8 pinos). |
| Toroide com fios vermelhos, vários enrolamentos de fios diferentes | Indutor de saída acoplado | nenhuma | - | TOP canto superior direito; CTRL-2 | Secundário | Indutor acoplado do 5 / 12 / 24 V. |
| Pequena bobina de ar/bastão entre os capacitores de saída | Indutor | nenhuma | - | OUT | Secundário | Filtro de segundo estágio (pi). |

### A.5 Fatos de layout que sugerem o circuito (todos DEDUÇÃO a partir do que se vê)

1. **Fronteira de isolação.** U1 e U2 ficam lado a lado diretamente sobre um rasgo fresado na placa (a mesa aparece através dele na CTRL-1 e na CTRL-2); no lado da solda, dois centelhadores em dente de serra e faixas largas de laminado nu marcam a mesma fronteira (`p1.jpg`). Tudo do lado U5/SHR1 dos optoacopladores é secundário; tudo do lado R19/R22 é primário.
2. **Grupo de controle do secundário.** SHR1, dois eletrolíticos pequenos, um zener, o U5 (LM358P) e os LEDs dos optoacopladores estão dentro de cerca de 3 cm, entre os dois dissipadores. Uma referência tipo TL431 mais um amp-op duplo é o que uma fonte precisa para uma malha principal (5 V) mais um segundo regulador (mag-amp para o 3,3 V) mais OVP.
3. **Grupo de controle do primário.** FAN4803, três capacitores de filme verdes, dois filmes em caixa de 0,15 µF, um filme de 22 nF, C9, o capacitor de "47 µF", ZD1, ZD8, SCR1 e um TO-92 estão todos no canto ao lado do CN1. O SCR1 ao lado do controlador combina com uma trava de OVP que precisa da retirada da CA para rearmar, que é o que o datasheet afirma (relatório 01).
4. **Caminho de partida.** Vários resistores em série (R5, R6 e vizinhos) e os diodos D1/D3 vão da área do capacitor principal em direção a C9 e ao controlador. Um TO-92 perto de R37/R43 poderia ser o elemento de "partida ativa". Não é rastreável pelas fotos.
5. **Mag-amp.** L4 (toroide encapsulado) ao lado do transformador, um TO-92 e um trimpot junto ao toroide verde: coerente com um pós-regulador mag-amp no 3,3 V com seu próprio circuito de reset.
6. **Indício de carga mínima.** Nenhum resistor de sangria grande é visível no lado de saída visto de cima; a carga mínima documentada de 2 A no 5 V (relatório 01) é coerente com isso.

### A.6 Sinais de conserto anterior, cola e descoloração

| Observação | Onde | Conf. | Significado (DEDUÇÃO) |
|---|---|---|---|
| Etiqueta de oficina "LIGA FONTE" com uma grade numerada de datas e marcas de caneta | SOLDER, centro | NÍTIDO | A unidade passou por uma oficina pelo menos uma vez. |
| Etiqueta manuscrita no dissipador do secundário: "CI 8 pinos DIP FAN4803" com uma palavra riscada | TOP; OUT | NÍTIDO | Alguém identificou (e possivelmente trocou) o controlador. |
| Soldas refeitas à mão com resíduo marrom de fluxo queimado: um grupo de ilhas 2 x 4 de um DIP-8; pelo menos quatro soldas grandes de dois terminais; uma fileira ao longo da borda do conector de saída; agrupamentos perto de um canto da placa | `p1.jpg`, `p2.jpg`, `p3.jpg`, SOLDER | NÍTIDO (retrabalho); a que peças pertencem não está estabelecido | As soldas de onda de fábrica na mesma placa são limpas e brilhantes, então estas foram refeitas depois. O grupo DIP-8 provavelmente é o FAN4803 (confere com a etiqueta). As soldas de dois terminais podem ser capacitores ou dispositivos de potência que foram trocados ou ressoldados; associá-las ao lado dos componentes na bancada. |
| Um eletrolítico de capa azul/violeta entre outros de capa preta | TOP; OUT | NÍTIDO (cor), origem desconhecida | Possível capacitor não original. |
| Rabisco de caneta sobre a etiqueta do transformador; adesivo manuscrito "9400" no indutor do PFC | OUT; TOP | NÍTIDO | Anotações de bancada de um conserto anterior. |
| Mancha rosa/vermelha na borda da placa entre `C25`/`R37` e o texto de advertência | PRI; CTRL-3; TOP | NÍTIDO (mancha), causa desconhecida | Parece tinta ou corante, mais do que carbonização; inspecionar. |
| Leve escurecimento do laminado em volta do resistor grande `R10` / `C11` e sob os resistores de potência do primário | OUT | PARCIAL | Envelhecimento térmico normal de um resistor quente neste tipo de laminado; conferir as soldas. |
| Cola | Composto branco/creme na base de L4 e perto de C21; composto cinza entre os capacitores de saída | PARCIAL | Nenhuma cola marrom-escura e endurecida é visível destes ângulos, mas a base da maioria dos capacitores não pode ser vista. |
| Estufamento ou vazamento | Todos os topos de capacitor visíveis estão planos; nenhum resíduo de eletrólito visto | PARCIAL (só topos) | Não prova que os capacitores estejam bons; a perda de ESR não dá sinal externo. |

---

## Parte B - Fatos de datasheet das peças identificadas

Só as peças lidas com confiança NÍTIDO ou PARCIAL são tratadas como "nossas". Optoacopladores e a referência são tratados como famílias candidatas porque o brief pede a comparação; **o tipo deles na nossa placa ainda é desconhecido**.

### B.1 Capacitor principal: Rubycon, 100 µF, 85 °C (série e tensão não lidas)

| Fato | Rótulo | Fonte |
|---|---|---|
| A família snap-in de 85 °C atual da Rubycon, USC, tem vida sob carga de 3000 h, 10-450 V, com faixas de -40/-25 a +85 °C. | VERIFICADO | https://www.mouser.com/new/rubycon/rubycon-usc-snap-in-electrolytic-capacitors/ |
| Uma peça Rubycon atual de 100 µF 400 V 85 °C (400USG100MEFCSN22X25) é um snap-in de 22 x 25 mm com 3000 h a 85 °C. | VERIFICADO (tamanho deduzido pela página a partir do part number) | https://www.digikey.com/en/products/detail/rubycon/400USG100MEFCSN22X25/3564963 |
| O diâmetro de 22-25 mm estimado pela foto confere com essa classe de peça; a série, a tensão (400 ou 450 V) e a montagem (snap-in ou com terminais) do original não são conhecidas. | DEDUÇÃO | fotos PRI, BULK |
| Substitutos de 105 °C com estoque no Brasil já estão listados no relatório 05 (Rubycon TXW/QXW, Nichicon UTF, Chemi-Con KXJ, KEMET ESU). | VERIFICADO lá | relatório 05 |
| Significado do disco branco "IMPACT" no topo: nada encontrado. | NÃO VERIFICADO | a busca devolveu só anúncios de distribuidores |

Nota sobre envelhecimento (DEDUÇÃO): uma peça de uso geral de 85 °C de 2003 ao lado de um indutor de PFC já passou de qualquer número de vida nominal, mas capacitores principais costumam perder capacitância devagar; uma peça principal fraca aparece como menor tempo de sustentação e mais ripple de 100/120 Hz, não como falha de partida. Teste: capacitância a 100/120 Hz e ESR; no osciloscópio, ripple do barramento (medição no lado primário, transformador de isolamento obrigatório).

### B.2 Eletrolíticos pequenos de 105 °C (C9, o capacitor de "47 µF", capacitores de saída): séries modernas candidatas

A marca/série original deles não foi lida, então nenhum datasheet original pode ser citado. Fatos sobre as séries de substituição usuais:

| Série | Fatos | Rótulo | Fonte |
|---|---|---|---|
| Rubycon **ZLH** | Descrita como miniaturizada, de vida longa, baixa impedância; -40 a +105 °C; 6,3-100 V; 6.000-10.000 h a 105 °C. Exemplos (100 kHz): 100 µF 50 V 8x11,5 mm 0,074 ohm / 724 mA; 470 µF 16 V 8x11,5 0,056 ohm / 945 mA; 1000 µF 16 V 10x16 0,028 ohm / 1760 mA; 1000 µF 10 V 10x12,5 0,039 ohm / 1330 mA; 2200 µF 10 V 10x23 0,018 ohm / 2250 mA; 470 µF 35 V 10x16 0,028 ohm / 1760 mA. Nenhum 47 µF 50 V na tabela lida. | VERIFICADO | https://sy-dep-epc-lpc.web.cern.ch/components/datasheets/epc-lpc%20(converters)/ZLH-Aluminium-Capacitor_Rubycon.pdf |
| Rubycon **YXF** | Tipo miniatura de vida longa e baixa impedância; -40 a +105 °C; 6,3-250 V; vida sob carga de 2.000-10.000 h. 1000 µF 10 V 10x12,5: 0,16 ohm / 580 mA. | VERIFICADO (outras linhas saíram embaralhadas na extração e não são citadas) | https://www.electrokit.com/upload/product/40522/40522001/e_YXF.pdf |
| Nichicon **UPW** | Tipo de baixa impedância para fontes chaveadas; -55 a +105 °C; 6,3-100 V; 15-15.000 µF; 2.000-8.000 h. | VERIFICADO | https://www.nichicon.com/en-us/products/aluminum-electrolytic-capacitors/miniature-aluminum-electrolytic-capacitors/high-reliability-type/upw/ |
| Panasonic **FR** | Série radial com até 10.000 h a 105 °C. | VERIFICADO (só a página de resumo; tabelas de ESR não lidas) | https://na.industrial.panasonic.com/products/capacitors/aluminum-electrolytic-capacitors/aluminum-electrolytic-capacitors-radial-lead-type/series/83367 |
| Chemi-Con **KYB** (sucessora da KYA na família KY) | Baixa impedância, 105 °C; -40 a +105 °C; 6,3-100 V; 8.000 h (6,3-10 V) e 10.000 h (16-100 V). | VERIFICADO | https://www.chemi-con.co.jp/products/relatedfiles/capacitor/catalog/KYBLL-e.PDF |

Comparando as duas tabelas da Rubycon (DEDUÇÃO): para o mesmo capacitor de 1000 µF 10 V 10x12,5 mm, a ZLH tem cerca de um quarto da impedância da YXF e mais que o dobro da especificação de ripple. Um projeto de 2001 muito provavelmente usou uma peça classe YXF ou mais antiga, então ZLH/KYB/FR são um degrau abaixo em ESR, dentro da faixa de "até um fator de algumas vezes" recomendada no relatório 05, e longe dos valores de polímero.

Para os capacitores pequenos do primário (C9 e o de 47 µF), qualquer uma dessas séries em 50 V serve depois que o valor verdadeiro for lido; manter a mesma capacitância, porque a temporização de partida e de hiccup do FAN4803 depende dela (relatório 02).

### B.3 SCR1 = BT169D (leitura PARCIAL)

| Fato | Rótulo | Fonte |
|---|---|---|
| BT169D: 400 V em estado bloqueado, 0,8 A RMS / 0,5 A médio, portão sensível com corrente de disparo máxima de 200 µA, tensão de disparo do portão máxima de 0,8 V, corrente de manutenção máxima de 5 mA, TO-92; listado como ativo (WeEn). | VERIFICADO | https://www.digikey.co.uk/en/products/detail/ween-semiconductors/BT169D-112/1155208 |
| Como o portão precisa só de microampères, um transistor/optoacoplador de acionamento com fuga, ruído no portão ou a falta de um resistor portão-catodo podem dispará-lo; uma vez travado, fica ligado enquanto circular mais que a corrente de manutenção. | DEDUÇÃO | a partir dos números acima |
| Teste de bancada fora do circuito: 9-12 V através de cerca de 1 k ohm (corrente de anodo acima de 5 mA); ele deve bloquear até que o portão seja ligado ao anodo através de cerca de 47 k ohm e depois continuar ligado até a alimentação ser interrompida. No circuito: com a CA desligada e o capacitor principal descarregado, conferir que anodo-catodo não está em curto. | DEDUÇÃO | - |
| Relevância para o defeito: um SCR que dispara de forma marginal daria "morta até ciclar a CA", não "parte depois de reconectar o lado CC". | DEDUÇÃO | contexto do relatório 07 |

A ordem exata dos pinos tem de ser tirada do PDF do fabricante antes da troca; ela não aparecia na página lida.

### B.4 U5 = LM358P (NÍTIDO)

| Fato | Rótulo | Fonte |
|---|---|---|
| A marcação no topo da peça PDIP é "LM358P". | VERIFICADO | https://www.ti.com/lit/gpn/lm358b |
| Alimentação de 3-30 V; a faixa de entrada inclui o trilho negativo e para cerca de 1,5 V abaixo de V+ (2 V na faixa de temperatura); offset de 3 mV típ. / 7 mV máx.; 0-70 °C; pinos: 1 OUT1, 2 IN1-, 3 IN1+, 4 V-, 5 IN2+, 6 IN2-, 7 OUT2, 8 V+. | VERIFICADO | idem |
| O LM358B melhorado (offset máximo de 3 mV, 36 V, -40 a 85 °C, ESD de 2 kV) não é oferecido em PDIP nesse datasheet; a pinagem é a mesma. | VERIFICADO | idem |
| A unidade irmã do fórum tinha um HA17358A (um tipo 358 de outro fabricante), então qualquer LM358/LM258 DIP-8 genuíno é um substituto funcional. | DEDUÇÃO (o relato da irmã está no relatório 06) | - |
| Amp-ops bipolares como este não se desgastam; trocar só se uma medição mostrar defeito (por exemplo, saída presa, entradas que não se acompanham na região linear). Instalar soquete só se a placa já estiver sendo retrabalhada. | DEDUÇÃO | - |

### B.5 Optoacopladores U1/U2 (tipo na nossa placa NÃO LIDO): o que precisa coincidir

| Parâmetro | Sharp PC123 | Sharp PC817X | Everlight EL817 | Lite-On LTV-817 |
|---|---|---|---|---|
| Tensão de isolação | 5 kV rms, 1 min | 5,0 kV rms, 1 min | 5000 V rms, 1 min | 5000 V rms, 1 min |
| Declaração de isolação | Chamado de tipo com isolação reforçada; distância de isolação interna mín. 0,4 mm; distância de escoamento de 8 mm só nas versões com terminais largos | UL1577 "double protection"; distância de escoamento não informada na ficha lida | Distância de escoamento não informada na ficha lida | Distância de escoamento não informada na ficha lida |
| VDE | Opcional (DIN EN 60747-5-5) | Não mencionado na ficha lida | Aprovação VDE listada nas características | Opcional; encomendado com "-V"; a nota do encapsulamento diz que "V" é impresso para a opção VDE |
| CTR (IF 5 mA, VCE 5 V) | 50-400 % | 50-600 % | 50-600 % | 50-600 % |
| Marcas de faixa | nenhuma 2,5-20 mA; L 2,5-7,5; M 5-12,5; N 10-20; E 5-10 mA (corrente de coletor a 5 mA, ou seja, L 50-150 %, M 100-250 %, N 200-400 %, E 100-200 %) | A 4-8 mA; B 6,5-13; C 10-20; D 15-30 mA (A 80-160 %, B 130-260 %, C 200-400 %, D 300-600 %) mais faixas combinadas | L 50-100 %; A 80-160; B 130-260; C 200-400; D 300-600 | L 50-100 %; A 80-160; B 130-260; C 200-400; D 300-600 |
| Faixa no corpo | Marca de faixa impressa | Marca de faixa impressa ao lado da marca do anodo, marca da fábrica e código de data | A marca de faixa "pode ou não ser marcada"; letra da fábrica T/C; ano e semana | Marca de faixa opcional; letra da fábrica W/Y; ano com 2 dígitos e semana |
| VCEO | 80 V | 80 V (35 V para códigos de data de maio de 1997 a julho de 2002) | 35 V | 35 V |
| Pinos | 1 anodo, 2 catodo, 3 emissor, 4 coletor | igual | (não está no texto lido) | (não está no texto lido) |
| Fonte (todas VERIFICADO na ficha baixada) | https://www.mouser.com/datasheet/2/365/PC123XxYSZ1B_e-1360258.pdf | https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/8886/PC817X.pdf | https://www.mouser.com/datasheet/2/143/EL817M_EL817S-1165962.pdf | https://www.mouser.com/catalog/specsheets/Lite-On_LTV-8x7%20series.pdf |

Os valores percentuais entre parênteses para as peças Sharp são minha conversão dos limites de corrente de coletor a 5 mA (DEDUÇÃO por conta).

Consequências para a substituição (DEDUÇÃO, salvo quando uma fonte é citada):
- As quatro famílias compartilham o footprint DIP de 4 pinos e a especificação de 5 kV, então são mecanicamente intercambiáveis, mas **as letras de faixa não significam a mesma coisa entre famílias** (um Sharp PC123 "M" é 100-250 %, próximo de um 817 "B", não de um 817 "A"). Ler o tipo e a letra de faixa do original, depois escolher a faixa que se sobrepõe.
- O CTR do optoacoplador da malha principal faz parte do ganho da malha. Uma faixa muito mais alta aumenta o ganho e pode causar instabilidade; uma muito mais baixa pode deixar o controlador incapaz de puxar para baixo com carga leve. Para o optoacoplador de OVP a faixa importa menos.
- Se os originais são de tipo com isolação reforçada ou de terminais largos (distância de escoamento de 8 mm), o substituto tem de ser da mesma classe e forma de terminais. Nossos optoacopladores parecem montados sobre um rasgo, o que sugere que o projeto dependia da distância de escoamento; medir o espaçamento entre fileiras (7,62 ou 10,16 mm) antes de encomendar.
- Para uma peça relevante para a segurança, comprar de distribuidor autorizado e preferir uma versão com marca VDE; o optoacoplador é o único componente aqui que fica entre a rede e a lógica do scanner.
- Peças com VCEO de 35 V (EL817, LTV-817) só são adequadas se o lado do transistor nunca vir mais que isso; num FAN4803 o circuito do pino de realimentação funciona a partir do VCC (grampeado abaixo de cerca de 18 V, relatório 02), então espera-se que isso esteja bem, mas confirme onde o coletor se liga.

Envelhecimento: a nota de aplicação da Würth atribui a perda de CTR ao LED e a modela como acelerada pela corrente direta e pela temperatura; no modelo dela (80 °C, 5 mA, contínuo) a perda média é no máximo 5 % e o limite de 2 sigma mantém pelo menos 87 % do CTR inicial ao longo de 25 anos. VERIFICADO, https://www.we-online.com/components/media/o303314v410%20ANO006b%20EN.pdf . DEDUÇÃO: para uma peça de qualidade com alguns mA, 20 anos de serviço não explicam por si só um defeito de partida; trocar os dois é um seguro barato, não uma cura provável (mesma conclusão do relatório 06). Teste de bancada: 5 mA no LED (por exemplo, 5 V e 820 ohm), 5 V no coletor através de 100 ohm até um multímetro; a corrente de coletor dividida por 5 mA é o CTR; comparar a peça velha com a nova.

### B.6 Referência SHR1 (tipo NÃO LIDO): TL431 versus TLV431

| Fato | TL431 | TLV431 | Rótulo / fonte |
|---|---|---|---|
| Tensão de referência | 2,495 V típ.; graus 2 % (2,440-2,550 V), A 1 %, B 0,5 % | 1,24 V típ.; 1,5 %, A 1 %, B 0,5 % | VERIFICADO: https://www.ti.com/lit/gpn/tl431 e https://www.ti.com/lit/gpn/tlv431 |
| Tensão de catodo | 36 V máx. recomendado | 6 V máx. recomendado (7 V absoluto) | VERIFICADO, idem |
| Corrente de catodo mínima para regular | 0,4 mA típ., 1 mA máx. (grau padrão) | 55 µA típ., 80-100 µA máx. | VERIFICADO, idem |
| Corrente de catodo | 1-100 mA | 0,1-15 mA | VERIFICADO, idem |
| Marcação de topo TI no TO-92 | `TL431C`, `TL431AC`, `TL431I`, `TL431AI`, `T431B`, `Z431B` | `V431AC`, `TV431B` | VERIFICADO, idem (adendos de encapsulamento) |
| Ordem dos pinos no TO-92 | não extraída com clareza da ficha do TL431 | 1 catodo, 2 anodo, 3 REF | VERIFICADO só para o TLV431 |
| TL432 | Mesma peça elétrica com catodo e REF trocados nos encapsulamentos SMD pequenos | - | VERIFICADO, ficha do TL431 |

Como saber na nossa placa (DEDUÇÃO): ler a face plana (outros fabricantes imprimem por exemplo "431", "KA431", "AZ431" mais uma letra de grau); e medir REF-anodo com a fonte funcionando: cerca de 2,5 V indica uma peça classe TL431, cerca de 1,24 V uma classe TLV431. Um trilho de 5 V regulado através de um divisor funciona com qualquer uma, mas o divisor foi calculado para uma delas, então colocar a outra muda a tensão de saída por um fator de dois no termo da referência. Um TLV431 nunca deve ser colocado onde o catodo possa passar de 6 V (por exemplo, se o LED do optoacoplador for alimentado pelo trilho de 12 V). Trocar pela mesma tensão de referência e pelo mesmo grau de tolerância ou melhor.

### B.7 Zeners (valores NÃO LIDOS) e RTH1

- Zeners pequenos de vidro desse estilo são peças DO-35 de 500 mW cujo tipo é impresso no vidro em caracteres minúsculos ou codificado; dados típicos da família: https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/3530/BZX55C-Rev.08.pdf (NÃO VERIFICADO: localizado, não lido).
- Teste (DEDUÇÃO): levantar um terminal e injetar 1-5 mA de uma fonte de bancada através de um resistor em série (por exemplo, 30 V e 10 k ohm); a tensão sobre o diodo é a tensão zener dele. Comparar com a função: espera-se um grampo de VCC de FAN4803 na parte média a alta da faixa de 10 a 19 V (relatório 02); espera-se que os zeners de OVP fiquem um pouco acima de 3,3 V e 5 V. Um zener de VCC com fuga (joelho suave perto do limiar de partida de 12 V) é uma causa reconhecida de falha de partida, então ZD1 e ZD8 merecem uma verificação de fuga em cerca de 11 V.
- Limitador de corrente de partida NTC: a TDK cita trincas (estresse mecânico nas soldas ou no corpo) como a falha mais comum de termistores e descreve disparo térmico quando a corrente nominal é excedida. VERIFICADO, https://product.tdk.com/en/techlibrary/applicationnote/failure-modes-countermeasures-of-ntc.html . Essa página trata de NTCs em geral, não do serviço de limitação de corrente de partida. Teste (DEDUÇÃO): a resistência a frio deve ser de alguns ohms a algumas dezenas de ohms e cair quando aquecido; procurar trincas finas e ressoldar as soldas. Um NTC não pode causar o sintoma "parte depois de reconectar o lado CC".

### B.8 X2 e capacitores de filme

- O código de três números em capacitores de filme é a categoria climática: temperatura mais baixa (40 significa -40 °C), temperatura mais alta e o número de dias do ensaio de calor úmido a 95 % UR e +40 °C (IEC 60068-1). VERIFICADO, https://forum.digikey.com/t/climatic-category-on-film-capacitors/2952 . Nossa peça mostra `...00/56/B`, coerente com 40/100/56 (DEDUÇÃO para os primeiros dígitos escondidos).
- DEDUÇÃO: capacitores X2 sobre a rede perdem capacitância com a idade; isso afeta só a EMI conduzida, não a partida. Medir enquanto a placa estiver fora; trocar pelo mesmo valor e classe X2 se tiver perdido mais de cerca de 20 %.

### B.9 Quais marcas de capacitor a Mean Well usou, e histórico de falhas

| Afirmação | Rótulo | Fonte |
|---|---|---|
| Nossa unidade (carimbo 0309): o capacitor principal é Rubycon. Nenhuma outra marca de capacitor é legível. | VERIFICADO na foto | PRI, BULK |
| Uma Mean Well MWP-606 com capacitores trocados por um membro de fórum continha CapXon GL/GS/KM, Jamicon TK, Samxon LP/KM e um Rubycon YXG; nenhum capacitor dela teve falha confirmada; o ano da unidade não é informado. | RELATO (lido na página) | https://www.badcaps.net/forum/troubleshooting-hardware-devices-and-electronics-theory/troubleshooting-power-supplies-and-power-supply-design/68243-recapping-mean-well-mwp-606?p=1317565 |
| Um lote de unidades Mean Well intermitentes (modelo não informado) tinha capacitores de valor pequeno, de marcas escritas pelo participante como "Capcon and Elite", com ESR de duas a dez vezes a de peças novas (0,47 µF, 10 µF, 47 µF em 50 V); uma troca parcial de capacitores as recuperou. | RELATO (lido na página) | https://www.badcaps.net/forum/troubleshooting-hardware-devices-and-electronics-theory/general-electronics-technical-discussion/3153889-meanwell-switching-power-supplies-intermittent-every-capacitor-under-100uf |
| Uma declaração oficial da Mean Well citando seus fornecedores de capacitores não foi encontrada; o artigo da Mean Well sobre vida útil devolveu "page not found". | NÃO VERIFICADO | https://www.meanwell.com/newsInfo.aspx?c=5&i=739 |
| Praga dos capacitores: falhas acima do esperado de eletrolíticos de alumínio não sólidos de 1999 a 2007; a maioria das peças afetadas foi fabricada em 1999-2003 e falhou em 2002-2005; principalmente séries de baixa ESR / baixa impedância / alto ripple, em especial de alguns fabricantes taiwaneses; as marcas citadas no artigo são Tayeh, Choyo e Chhsi. | VERIFICADO | https://www.wikiwand.com/en/articles/Capacitor_Plague |
| Causa dada: um eletrólito à base de água copiado sem seus aditivos estabilizadores, que corrói a folha e gera hidrogênio; os sintomas são capacitores estufados ou com alívio aberto. A Rubycon aparece no artigo como dona da fórmula original, não como fabricante afetado. | VERIFICADO | https://en.wikipedia.org/wiki/Capacitor_plague |
| Uma "lista negra" muito copiada inclui CapXon, Su'scon, Teapo, Lelon, Fuhjyyu, Tayeh, OST e outros; vários participantes a contestam e culpam o calor e o projeto por algumas entradas; Rubycon, Panasonic, Nichicon e Chemi-Con são citadas como respeitáveis. | RELATO (lido na página) | https://www.eevblog.com/forum/chat/bad-cap-manufacturers/msg373175 |
| Uma referência sobre fontes classifica os fabricantes japoneses (Rubycon, Chemi-Con, Nichicon, Panasonic e outros) em primeiro lugar; Teapo, SamXon, Elite e outros como segundo escalão; Jamicon e CapXon terceiro; Su'scon, Lelon, Ltec, Fuhjyyu e outros quarto; e enfatiza que a série importa tanto quanto a marca. | VERIFICADO | https://www.tomshardware.com/reviews/power-supplies-101,4193-5.html |
| Nenhuma fonte foi encontrada documentando falhas do tipo praga especificamente em fontes Mean Well de 2004-2006. | NÃO VERIFICADO (resultado negativo) | - |

O que isso significa para a nossa unidade (DEDUÇÃO): os capacitores de saída e os capacitores pequenos do primário precisam ter a marca lida. Se forem CapXon, Jamicon, Samxon ou Elite, a evidência de fórum acima (peças pequenas de 50 V com ESR derivando para cima) apoia trocar todos os eletrolíticos pequenos, começando pelos dois perto do FAN4803. Se forem Rubycon como a peça principal, a idade sozinha (mais de 20 anos) ainda justifica a troca de capacitores planejada, mas a expectativa de achar uma peça claramente ruim é menor.

---

## Fotos ainda necessárias

Tirá-las com a placa fora do scanner, a CA desligada da tomada e o capacitor principal descarregado e medido (abaixo de 5 V). Usar luz do dia ou uma lâmpada difusa de lado, sem flash; celular a 20-30 cm e zoom de 2x em vez de chegar mais perto; um assunto por foto; tocar para focar na impressão; tirar duas fotos de cada.

1. **Topos do U1 e do U2**, de cima, com luz rasante de um lado (a impressão é gravada a laser e só aparece com a luz em ângulo baixo). Necessário: logotipo do fabricante, tipo, letra de faixa, marca "V", código de data. Também uma vista lateral mostrando a forma dos terminais, e medir o espaçamento entre fileiras com uma régua no quadro.
2. **Face plana do SHR1**: fotografar na horizontal a partir do lado do transformador (a face plana está virada para longe da borda da placa nas fotos atuais). O mesmo para o **TO-92 perto de R37/R43** e o **TO-92 perto de D21/D22**.
3. **Face plana do SCR1**, de frente e em foco, para confirmar "BT169D" e a segunda linha.
4. **Cada eletrolítico de lado, em toda a volta** (duas ou três fotos de cada, para cobrir todo o texto da capa): C9; o capacitor junto a ZD1/J22; C21; o capacitor de capa azul; os capacitores pequenos junto ao capacitor principal; os dois junto a SHR1/C48; os cinco capacitores de saída; o capacitor junto ao SVR1; o capacitor pequeno junto ao LED1. Necessário para cada um: marca, letras da série, µF, V, temperatura e o designador serigrafado ao pé dele. Pode ser preciso um espelho de dentista, ou fotos depois de retirar os parafusos do dissipador, para a fileira de saída.
5. **Capacitor principal**: levantar a borda da etiqueta do modelo (ou fotografar do lado do indutor do PFC) para ler a tensão e as letras da série ao lado de "Rubycon"; uma foto da base para ver se é snap-in ou com terminais, com uma régua sobre o diâmetro.
6. **Todos os zeners** (ZD1, ZD7, ZD8, ZD10 e o que fica perto de C48), em macro, girados para que o lado impresso fique para cima; listar a que serigrafia cada um pertence. Se a impressão for ilegível, medi-los como em B.7.
7. **Corpo do RTH1** pelas duas faces, e a impressão do corpo do fusível.
8. **Semicondutores nos dois dissipadores**: fotografar ao longo do dissipador a partir de cada extremidade, na altura da placa; se a impressão continuar escondida, anotá-la depois de desparafusar durante a troca de capacitores. Incluir o TO-220 isolado perto de D5.
9. **Trimpots**: topo e lateral dos dois, para ler o código de valor e confirmar qual é SVR1/SVR2.
10. **Serigrafia dos conectores de saída** (CN2/CN3 e marcas do pino 1) e quaisquer rótulos de trilho impressos perto dos conectores.
11. **Lado da solda, quatro fotos de quadrantes sobrepostas, de frente e nítidas**, mais uma da placa inteira com a mesma orientação de uma foto de cima (espelhar depois). Isso permite associar as soldas refeitas aos componentes e rastrear o caminho de partida do primário.
12. **Vistas laterais na altura da placa** (câmera na altura da placa a partir de cada um dos quatro lados) para procurar cola escura sob os componentes e bases de capacitor estufadas.
13. Close da **mancha rosa** na borda perto de C25/R37 e do laminado em volta do **R10**.
