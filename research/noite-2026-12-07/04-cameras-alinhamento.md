# 04. Câmeras do 815mfp: geometria da costura, verificação mecânica da câmera A, alvos e placa branca

Estudo noturno de 7/dez/2026. Complementa, sem repetir, o [passo a passo de alinhamento](../../docs/pt-BR/camera-alinhamento-passo-a-passo.md) e a seção 2 de [hipoteses.md](../../docs/pt-BR/hipoteses.md) (C1–C4).

Convenções: **[fato]** vem com a fonte (seção e página impressa do manual Contex FSG/MTM/001, do adendo FSG/MTM/002, da lista de peças SOG/PLS/013 que vem no mesmo PDF, de um log ou de uma página da web). **[dedução]** é raciocínio meu. **[não verificado]** é hipótese sem prova. O manual é do fabricante e não é reproduzido aqui: os trechos são resumidos e as figuras só são citadas.

---

## 0. Resumo

1. **Correção de base.** O 815mfp **não tem a geometria do Tx 36.** Os logs contam 64080 pixels por linha (2 câmeras × 3 cores × 10680). A ficha da HP diz 21.360 pixels, 424 ppi ópticos e 42" de leitura. O Tx 36 usa CCD de 7500 pixels e campo de 466,7 mm por câmera. Cada câmera do 815mfp vê **cerca de 640 mm**, com **cerca de 0,060 mm por pixel** no papel.
2. Por isso o alvo **6779D127 (Tx 36) não serve** para medir largura e centro no 815mfp. O 6779D107 (Cougar 36, 516 mm por câmera) também não. O manual que temos não lista alvo óptico para esta geometria. O **Focus Pattern 6779D216** serve, porque mede foco e não posição.
3. Pelo padrão do PMB, a câmera A deveria ver o fio perto do pixel **9600**, a 114 px (~7 mm) da zona mascarada, que começa em 9714. A B deveria ver perto de **1250** e vê em **1088**.
4. **[dedução]** A explicação mais simples para "A = 0 fios" é que, na câmera A, a imagem do fio caiu **além do pixel 9714** (na máscara) ou longe da janela de busca. Bastam ~7 mm de deslocamento lateral no papel. Isso equivale a menos de 1 mm no pino-guia ou a uns décimos de milímetro no CCD. Foco ruim e fundo ruim atrás do fio, só na linha de visada da A, são as outras duas causas fortes.
5. O fio deslocado sozinho **não explica**: moveria a imagem nas duas câmeras no mesmo sentido, e a A ainda o veria perto de 9440.
6. Há um teste barato que mapeia a janela da câmera A **sem SCANtest**, só com o console: uma linha preta fina numa fita branca colada na placa de fundo, a distâncias conhecidas do fio (seção 3.4).
7. A placa branca errada **pode atrapalhar sim**: dobra ou emenda perto do centro, posição sem batente e a paralaxe do fio. Os 3 candidatos da B em 1368–1378 (~17 mm ao lado do fio) têm cara de defeito do fundo. Ela não explica sozinha o "0 na A". Teste: cartão branco fosco liso.

---

## 1. Qual geometria vale para o 815mfp

- **[fato, log `2026-12-07-1627-console-arquivo-picocom.txt`, linhas 15 e 50]** "Number of pixels in next lines scanned: 64080" e o registro "hp 815mfp ... (LFS - CBIA)". 64080 = 2 × 3 × 10680.
- **[fato, adendo FSG/MTM/002 §2, p. 5]** Na tabela de placas, a câmera **CBIA** aparece nos modelos de CCD **3 × 10680** e **424 dpi** (Sx 25). Os modelos de 7500 pixels usam CBK.
- **[fato, FSG/MTM/001 §2.5, p. 16–17]** A família Tx 36 tem CCD de **7500 × (3+1)**, 400 dpi e placa CBF. **[fato, §4.2.5, p. 99]** O campo por câmera do Tx 36 é 466,7 mm, e o do Cougar/Chameleon 36 é 516 mm.
- **[fato, ficha HP 5981-6809EEE, 2003]** O 815mfp tem dois CCDs tri-lineares com **21.360 pixels** (trincas RGB), **424 ppi** ópticos, área máxima de leitura de **106,7 cm (42")** e documento de até 109 cm (43"). [hp.it-shop.bg/uploaded/3/3/dj815mfp.pdf](https://hp.it-shop.bg/uploaded/3/3/dj815mfp.pdf)
- **[dedução]** O campo de uma câmera é aproximadamente pixels ÷ dpi óptico. Isso confere com o manual em dois casos: Tx 36 (7500 / 466,7 mm ≈ 408 dpi, nominal 400) e Cougar 25 (10680 / 635 mm ≈ 427 dpi, nominal 424). No 815mfp: 10680 / 424 dpi ≈ **640 mm por câmera**, **0,0599 mm/pixel** (~60 µm) no plano do papel. Dois campos de 516 mm (Cougar 36) não cobririam 42", então o 815mfp tem óptica própria, mais próxima da do Cougar 25.
- **[dedução, confere]** Com as máscaras do log (seção 2.1), a imagem útil vai do pixel 676 ao fio na A e do fio a 10004 na B: (9600 − 676) + (10004 − 1250) = 17.678 px. A 424 dpi isso dá ≈ **1059 mm**, perto dos 1067 mm (42") da ficha. A diferença de ~8 mm cabe na diferença entre o padrão do PMB e o valor real desta unidade.
- **Consequência para os documentos:** a família Tx 36 vale para eletrônica e FireWire (IMD), mas **não para as medidas ópticas**. As linhas "Tx 36", "466,7 mm" e "6779D127" do passo a passo precisam dessa ressalva.

---

## 2. Interpretação geométrica dos números

### 2.1 O que os logs dizem

| Item | Valor | Fonte |
|---|---|---|
| Parâmetro de busca (PMB) | "Camera A/B stitch wires: 1250, 4, 9600, 4" (igual para A, B e BW) | log 1627, linhas 153–156 |
| Posição guardada do fio | "Stitchwire position" (0, 0) em todas as câmeras | log 1627, linhas 185–194 |
| Máscaras | A: 676 e 966 px; B: 966 e 676 px | log 1627, linhas 248 e 251 |
| Limiar | "Peak(G) (level: 170)"; nível de ajuste 230,230,230 | log 1627, linhas 332 e 1636 |
| Câmera B | pixel 1088–1089, largura 2,95–3,05 px, pico 109–114 | logs 1627 e 1636-1718 (linha 741) |
| Câmera B, boot 7 | 3 candidatos: 1368 / 1371 / 1378 (larguras 2,0 / 5,8 / 7,4; picos 135 / 167 / 160) → "3 wires found" | boot7, linhas 316–331 |
| Câmera A | sempre "0 wires found" | todos os logs de 7/dez |
| Mensagem extra | "STITCH: lStitchDiff > 500 (0 108850)" | log 1627, linha 335 |
| Motor de câmera | "Time, Camera motor: A=12481 B=0" s | log 1627, linha 305 |

Leituras **[dedução]**:
- "1250, 4, 9600, 4" parece ser **posição esperada e largura nominal** de dois fios possíveis por câmera: um no começo do CCD (~1250) e um no fim (~9600), cada um com uns 4 px. Numa máquina de 3 ou 4 câmeras, as do meio têm fio dos dois lados. Aqui, a **B usa o de 1250** (achou 1088, perto) e a **A usa o de 9600**.
- As máscaras são espelhadas: o lado de 966 px é o lado da sobreposição nas duas câmeras. Na **A**, o fim do CCD (pixels altos) é o lado do fio. Na **B**, o começo (pixels baixos). Então os eixos de pixel das duas câmeras correm no **mesmo sentido** físico.
- Pixels mascarados: A > 10680 − 966 = **9714**; B < **966**. O 9600 esperado da A fica só **114 px (~6,8 mm) antes da máscara**. O 1250 da B fica 284 px depois, e o 1088 achado fica 122 px depois.
- "lStitchDiff > 500 (0 108850)": 108850 = 1088,50 px × 100. O firmware mede o fio com precisão de 1/100 de pixel e compara com a posição guardada, que é **0** porque o PMB voltou ao padrão. A diferença passa de 5,00 px e ele avisa. Isso também se vê nos candidatos 136814, 137133 e 137807 = 1368,14, 1371,33 e 1378,07. **[não verificado]** Pode ser que, mesmo quando a A achar o fio, o firmware recuse a primeira costura por essa diferença até o Teste 11 ou o Scanner Maintenance gravarem posições novas. Isso ainda precisa ser lido no firmware.

### 2.2 Onde cada câmera deveria ver o fio, em milímetros

Escala **[dedução]**: ~0,060 mm/px no plano do papel. O fio fica alguns milímetros mais perto da câmera, então a escala no fio é uns 0,5% diferente, o que é desprezível aqui.

| | Câmera A | Câmera B |
|---|---|---|
| Centro óptico do CCD (aprox.) | px 5340 | px 5340 |
| Fio esperado (PMB) | **9600** (+4260 px ≈ **255 mm** do eixo) | **1250** (−4090 px ≈ 245 mm do eixo) |
| Fio achado | nenhum | **1088** (−4252 px ≈ 255 mm do eixo) |
| Margem até a máscara | 114 px ≈ 6,8 mm | achado: 122 px ≈ 7,3 mm |
| Margem até a ponta do CCD | 1080 px ≈ 65 mm | achado: 1088 px ≈ 65 mm |

- **[dedução]** A sobreposição dos dois campos é ~1080 + 1250 ≈ 2330 px ≈ **140 mm**. A conta independente dá o mesmo: 2 × 640 mm − 1067 mm úteis − 2 × 40 mm de máscara externa ≈ 130 mm.
- **[dedução]** Na B, o fio está **162 px (~9,7 mm) mais perto da ponta** do que o padrão do PMB. Como o PMB é o padrão de fábrica e não a calibração desta unidade ([registro](../../docs/pt-BR/hp815mfp-registro-de-testes.md), "PMB no formato 3"), isso **não prova defeito na B**. Mostra que a geometria real difere do padrão em ~160 px.
- **[dedução]** A janela de busca da B vai pelo menos de 1088 a 1378, ou seja, ±160 px em torno de 1250, começando logo depois da máscara. Por simetria, a janela da A deve ir de uns 9300 até 9714. Se a imagem do fio na A estivesse entre 9300 e 9714, com contraste, ela apareceria.

### 2.3 O que "0 na A" sugere (com "Adjust OK")

- **[fato, logs]** "Adjust OK (RGB)" e "Adjust OK (BW)" passam com as duas câmeras. A câmera A entrega imagem, vê fundo claro em quase toda a linha e a lâmpada atende.
- **[dedução]** Então a A não está desligada, nem às escuras, nem olhando muito fora da placa branca. O problema está **só na região do fio**: posição, contraste ou fundo.
- **[dedução]** Se a imagem da A se deslocou para **pixels mais altos**, o fio entra na máscara (> 9714). Isso acontece quando o campo da A "foge" do centro do scanner, em direção à ponta externa da A. Bastam **+114 px ≈ 7 mm** no papel.
- **[dedução]** Uma alternativa sem defeito mecânico: se a geometria real for simétrica à da B (campo de cada câmera ~160 px mais "aberto" que o padrão), o fio da A estaria em ~9600 + 162 = **9762**, também dentro da máscara. A B estaria no limite e a A já do lado de fora. Nesse caso nada "quebrou": os valores padrão do PMB é que não servem a esta unidade. Mesmo assim, o conserto é recentrar o CCD da A, o mesmo do caso mecânico.
- **[fato, §4.1, p. 80]** Todas as câmeras menos uma têm motor; o motor gira a roda de posição vertical pelo braço de alinhamento. **[fato, log]** Só a A acumula tempo de motor, então a B é a referência fixa.
- **[dedução]** O motor só inclina a linha da A no sentido do avanço do papel (Y). Ele **não desloca a imagem na largura** (X). O fio corre no sentido do avanço (Fig. 5-2, p. 132, é um corte com o fio de frente a trás entre duas molas). Então a linha da A cruza o fio em qualquer posição vertical razoável. **O motor e o ajuste vertical não explicam o "0 fios"**, a não ser que o braço tenha saltado do fuso e a câmera esteja muito inclinada. Isso se vê olhando (seção 3).

### 2.4 Paralaxe: por que A e B olham pontos diferentes da placa branca

- **[fato, §5.1 e Fig. 5-1, p. 130–131]** O fio fica abaixo do vidro, do lado das câmeras. Cada câmera o vê por um ângulo diferente, e por isso a costura depende da distância entre o fio e o original.
- **[dedução]** A linha de visada de cada câmera passa pelo fio e continua até a placa branca. Os pontos de fundo atrás do fio são **diferentes para A e B**, separados por cerca de 2 × (altura fio→placa) × tan(ângulo). Exemplo ilustrativo: fio ~255 mm fora do eixo, câmera a ~1 m do vidro (distância **não medida**), 5 mm do fio à placa. Cada câmera vê o fundo ~1,3 mm para um lado do fio, ~2,5 mm de separação ao todo.
- **[dedução]** Uma dobra, emenda, risco ou sombra de poucos milímetros na placa pode ficar atrás do fio **só para a A**. Nesse caso o vale do fio fica sem contraste, ou largo demais para ser aceito. A B continua achando o fio. Isso torna a hipótese C3 (fundo) compatível com um defeito de uma câmera só, o que o [hipoteses.md](../../docs/pt-BR/hipoteses.md) listava como argumento contra.

### 2.5 Causas possíveis e o que confirmaria cada uma

| # | Causa | Mecanismo | Confirma (sem SCANtest) | Confirma (com SCANtest 6) |
|---|---|---|---|---|
| A1 | **Centro do CCD da A** (alavanca de centro ou placa traseira mexida) | imagem desliza em X; fio > 9714 | placa traseira deslocada em relação à carcaça, comparando com a B (3.2 d); teste da linha preta (3.4) mostra a janela da A deslocada | Teste 9, Scan Width: unidades assimétricas (por exemplo 1 no começo e 5 no fim) (§4.2.6, p. 109) |
| A2 | **Câmera A girada na plataforma** (pino-guia fora do rasgo ou fora do encosto esquerdo) | giro pequeno → deslocamento lateral grande no papel (≈ distância × ângulo; 0,4° a 1 m ≈ 7 mm) | folga entre pino e borda esquerda do rasgo (3.2 b); base não assentada; distância da lente A ao fio diferente da lente B ao fio (3.3) | Scan Width assimétrico **e** centro não corrige com a alavanca |
| A3 | **Largura da A** (câmera mais perto ou mais longe; parafuso de largura sem encostar no chassi) | muda a escala; fio a 4260 px do eixo se desloca 1% → 43 px | ponta do parafuso de largura sem contato; diferença de posição da base A × B no eixo óptico (3.2 a, c). Precisa de erro grande (~2–3% ≈ 15–20 mm) para explicar sozinha | Scan Width: soma ≠ 6 ± 0,5 (§4.2.5, p. 99) |
| A4 | **Foco da A** (adaptador da lente girou no manuseio) | vale do fio raso e largo, não desce abaixo de 170 | trava do foco frouxa; fita de cobertura rasgada; profundidade do adaptador diferente da B (3.2 f) | Teste 9 + Focus Pattern: mín./máx. < 0,7 (§4.2.4, p. 94–95); o manual cita esta causa no erro 32 (§7.4, p. 153) |
| A5 | **Fundo ruim atrás do fio, só na visada da A** (placa errada, dobra, emenda, sem batente) | contraste some ou vale fica largo demais | trocar por cartão branco fosco liso na faixa do fio e ver se aparece um fio para a A e se os candidatos da B se reduzem a um | Teste 9, Light Profile, mostra a imagem do fio (§4.2.2, p. 88) |
| A6 | **Sujeira ou poeira branca** no fio ou no vidro na faixa da A | fio "curto" ou mascarado | lanterna rasante: poeira clara no fio; manchas no vidro (§7.4, p. 153) | idem |
| A7 | **Padrão do PMB não serve a esta unidade** | fio real da A em ~9760, dentro da máscara, mesmo com a câmera "boa" | teste da linha preta (3.4): se a escala e o deslocamento da A forem simétricos aos da B, é isto | Teste 11 / Scanner Maintenance regravam a costura |
| A8 | **Câmeras trocadas no cabo** (a do motor ligada na porta B) | a busca de 9600 iria para a câmera errada | seguir o flat da câmera **com motor** até a porta que o firmware chama de A. **[dedução]** Pouco provável: a B achou o fio perto de 1250, como esperado para a B | — |
| A9 | **Fio deslocado** (troca de lâmpada: §9.4, p. 162, pede para não tocar no fio) | moveria a imagem nas **duas** câmeras no mesmo sentido | fio fora dos entalhes ou deflexão das molas fora de 2–2,5 mm (§9.3, p. 162) | — **[dedução]** Sozinho não explica: a A veria o fio em ~9440 |
| A10 | **Posição guardada = 0** ("lStitchDiff > 500") | firmware pode recusar a 1ª costura | leitura do firmware: o que acontece depois do aviso | Teste 11 grava posições novas |

Ordem de suspeita **[dedução]**: A1/A2 (a câmera foi tirada e recolocada sem alvos) ≥ A5 (placa improvisada, dobrada no meio) > A4 > A7 > o resto.

---

## 3. Roteiro de verificação mecânica da câmera A (sem SCANtest, sem perder ajustes)

Regra: **nenhum parafuso de ajuste é solto.** Não mexer nos 3 parafusos de fixação da câmera, nos 3 da placa traseira, na trava do foco, na trava do braço vertical, nos 3 parafusos da lente nem nos do suporte do motor (Fig. 4-44, p. 121). O manual pede os alvos à mão antes de soltar qualquer um deles (§6.1.5, p. 142). Scanner desligado e desconectado; tampa superior aberta (cap. 8). Use luvas sem pó; não tocar no fio nem no vidro.

### 3.1 Antes de medir: marcas e fotos

1. **Marcas de testemunha reversíveis.** Fita crepe fina atravessando cabeça de parafuso e chapa (ou placa traseira e carcaça), com um traço de lápis. Assim qualquer movimento futuro aparece. Não riscar o metal.
2. **Fotos de referência das duas câmeras**, com o celular apoiado (mesma altura, mesmo ângulo, flash desligado e luz lateral), e uma régua metálica no quadro para escala:
   - vista de cima de A e B juntas;
   - cada câmera de frente (lente), de trás (placa traseira e CBIA), do lado do motor e do lado oposto;
   - close de cada ponto da Fig. 4-44: alavanca de centro, as duas alavancas de inclinação, roda de posição vertical e braço, porca cilíndrica no recorte do braço, correia e suporte do motor, trava do foco e fita de cobertura, ponta do parafuso de largura, os dois pinos-guia nos rasgos (com espelho de dentista e lanterna), as molas;
   - fio de costura nas duas molas (entalhe) e no meio; vidro na faixa do fio; placa branca na faixa central, com luz rasante.
3. Anotar a etiqueta de cada câmera e de cada flat (qual porta).

### 3.2 Comparação A × B com paquímetro e régua

As duas câmeras são mecanicamente iguais, exceto pelo motor da A. A diferença entre elas é o que interessa. Medir **três vezes** e anotar média e dispersão.

a. **Posição da base no eixo óptico (largura).** Do canto da placa-base até uma referência fixa da plataforma soldada, no sentido frente–trás, em A e em B. **[dedução]** Diferença > ~1 mm merece atenção: a largura muda ~0,6 SWU por volta do parafuso (§4.2.5, p. 100), e 1 SWU ≈ 1 mm no papel (seção 4.1).
b. **Pinos-guia.** Com lâmina calibradora (0,05 mm), ver se cada pino encosta na **borda esquerda** do rasgo (§4.1, p. 79). Folga num pino só = câmera girada (A2). **[dedução]** 0,7 mm de folga com ~100 mm entre pinos ≈ 0,4°, o que basta para ~7 mm no papel se a distância óptica for ~1 m.
c. **Parafuso de largura.** A ponta precisa estar **encostada** no chassi pela mola (§4.1, p. 79). Medir o comprimento exposto (cabeça → chapa) em A e B. Lâmina de 0,05 mm não pode passar entre ponta e chassi.
d. **Placa traseira × carcaça (centro do CCD).** Medir a distância da borda da placa traseira até a borda da carcaça **nas duas pontas** (lado do conector e lado oposto), em A e B, e fotografar o ângulo da alavanca de centro. **[dedução]** O deslocamento no CCD vira deslocamento no papel multiplicado pela ampliação (≈ 640 mm ÷ comprimento ativo do CCD; passo do pixel da CBIA **não verificado**). Para um CCD de ~43 mm, a ampliação é ~15×, e **~0,5 mm no CCD ≈ 7 mm no papel**. Diferenças de décimos de milímetro A × B já importam.
e. **Alavancas de inclinação.** Posição nominal: a do lado do conector na horizontal e a outra na vertical (§4.2.7, p. 112). Fotografar o ângulo e medir a altura da placa traseira nas duas pontas, A × B.
f. **Foco.** Trava apertada? Fita de cobertura inteira (§4.1, p. 80)? Com a haste de profundidade do paquímetro, medir da face frontal da carcaça até a face do adaptador da lente, em 3 pontos, A × B. O ponto da lente deve estar para cima (§4.1, p. 80). É só referência e não é crítico.
g. **Braço vertical e motor (só A).** Braço aproximadamente paralelo à placa traseira; porca cilíndrica assentada no recorte; suporte do motor na posição mais alta, com a correia esticada (§4.2.7, p. 112; §9.6, p. 163–164). Medir onde a porca está no fuso (distância às duas pontas). O adendo FSG/MTM/002 §4.1 (p. 27) recomenda a porca no meio do fuso como posição inicial.
h. **Assentamento.** Base plana sobre a plataforma, sem sujeira ou parafuso preso embaixo. Lâmina de 0,05 mm em volta da base, A × B.

### 3.3 Posição do fio em relação às lentes (medida grosseira, mas útil)

- Medir na largura (X), com régua metálica longa, a distância de uma referência fixa (por exemplo a borda esquerda do vidro) até: o centro da lente A, o centro da lente B e o fio, no meio do vidro e nas duas molas.
- **[dedução]** Com a câmera olhando direto para o vidro, o eixo óptico cai sobre a mesma coordenada X da lente. Se houver espelho, usar o ponto em que o eixo encontra o vidro. A B vê o fio a ~4252 px ≈ **255 mm** do eixo. A A, se estiver no padrão, a ~4260 px ≈ **255 mm**. As duas distâncias "lente → fio" devem ser parecidas. Diferença de mais de ~5 mm aponta posição ou giro da A (A2).
- A inclinação do fio é a diferença de X entre as duas molas dividida pelo comprimento do fio. **[dedução]** Com poucos milímetros de diferença entre as linhas de A e B no sentido Y, uma inclinação pequena muda a posição em poucos pixels. Não explica o erro, mas vale registrar.
- Deflexão do fio em cada mola: **2–2,5 mm** (§9.3, p. 162; Fig. 5-2, p. 132); fio nos entalhes.

### 3.4 Teste opcional da "linha preta" (só o console J12, sem mexer em ajuste)

- **[fato, §7.4, p. 153]** Sujeira na placa branca em frente ao fio é lida como imagem de fio. **[fato, boot 7]** O console lista cada candidato com pixel, largura e pico.
- **[dedução]** Isso dá um "osciloscópio" de pobre. Cole na placa branca, do lado do vidro, uma tira de etiqueta branca fosca com **uma linha preta de 0,2–0,3 mm** (caneta técnica ou impressão a laser). Coloque a linha **do lado da câmera A** do fio, a distâncias medidas (por exemplo 10, 20 e 30 mm), uma de cada vez, e ligue. Se a A estiver viva, deve aparecer um candidato para a A, num pixel ≈ (fio_A − d / 0,060). Com dois pontos se obtém a escala e se extrapola onde está o fio na A. Uma linha no meio da janela (~9450) mostra se a A detecta alguma coisa ali.
- Cuidados: a tira não pode passar sobre os sensores de papel; a placa-guia fica abaixada em Normal (o ajuste de partida só roda assim); retirar a tira depois. Não usa SCANtest e não grava nada além do que o firmware já grava a cada partida.
- Se a linha a 10–20 mm do fio aparecer para a A e o fio não, o fio está na máscara (A1, A2 ou A7). Se nem a linha aparecer, o problema é contraste ou foco da A (A4, A5) ou a janela está muito deslocada.

### 3.5 O que levar ao técnico ou ao SCANtest depois

Fotos e tabela A × B; posição medida do fio; resultado do teste da linha preta. Com o FireWire funcionando, a ordem do manual continua: foco → largura → centro → vertical → conferência → Scanner Maintenance (§4.2.4–4.2.8, p. 94–113).

---

## 4. Os alvos

### 4.1 Optical Adjustment Pattern 6779D127 (e o 6779D107)

**[fato, §4.2, p. 86; lista de peças SOG/PLS/013, p. 9; tabela de ferramentas, p. 193]**
- 6779D127R01 = "Optical Adjustment Pattern, 36", 2 Cam", para Cougar/Chameleon/Premier Tx 36. O 6779D107R01 é o de 40", 2 câmeras, para Cougar/Chameleon/Premier 36. As figuras são a 4-46 (p. 123) e a 4-47 (p. 124).
- Composição (Fig. 4-45 a 4-47; §4.2, p. 87): em cada câmera há três sub-padrões. **A**, de largura (traços pretos e espaços brancos iguais; cada traço ou espaço é 1 SWU), fica nas duas pontas do campo. **B**, de posição vertical (degraus), fica logo para dentro. **C** é um campo de linhas finas para foco grosso, no resto do campo.
- Medidas que estão no texto:
  - Largura: a soma de SWU vistos no começo e no fim da linha deve ser **6 ± 0,5**, com pelo menos um traço preto nítido em cada ponta. A tolerância equivale a ~0,10% da largura. Uma volta do parafuso ≈ 0,6 SWU (§4.2.5, p. 99–100).
  - Centro: **3 SWU no começo e 3 no fim, ± 1** (§4.2.6, p. 109).
  - Vertical: 16 traços pretos em degraus de **0,15 mm**, **2,25 mm** do 0 ao 16. Alvo: **8 traços** nas duas pontas. Manutenção aceita de 4 a 12 no verde, com diferença entre pontas < 2 (§4.2.7, p. 111–113).
  - Alinhamento do alvo no scanner: empurrado para o lado do painel e para trás (§4.2.5, p. 100).
- **O que não está no manual:** as figuras são desenhos vetoriais sem cotas. Faltam a largura do SWU em milímetros, a distância entre os grupos A, a posição dos degraus em relação à borda de referência, o material e a espessura. A loja lista as duas peças com caixa de 45 × 10 × 6 polegadas e 10 lb, o que sugere peça rígida ou embalada em tubo (**não verificado**).
- **[dedução]** SWU ≈ **1 mm**: 0,5 SWU ≈ 0,10% de ~470–520 mm ≈ 0,47–0,52 mm. Isso vale para os dois modelos.
- **[dedução importante]** Os grupos A precisam cair nas pontas do campo de cada câmera: ~466,7 mm de distância no 6779D127 e ~516 mm no 6779D107. No 815mfp o campo é **~640 mm**. Com qualquer dos dois alvos, as pontas do campo cairiam fora dos grupos A, e a contagem de SWU não teria sentido. **Nenhum alvo óptico do manual que temos serve para largura e centro do 815mfp.** Deve existir um alvo da HP ou Contex para esta geometria (42", 2 câmeras, 424 dpi), não identificado. A parte B (vertical) e a C (foco grosso) funcionariam em qualquer alvo, desde que caiam no campo.

### 4.2 Focus Pattern 6779D216

**[fato, §4.2, p. 86; §4.2.4, p. 94–95; Fig. 4-51, p. 128; lista de peças p. 9]**
- 6779D216R01 = "Focus Pattern, 40"", usado nos 36/40" de 2 câmeras (Cougar 36, Tx 36, Chroma/Crystal Tx 40) e também no XL 42 (adendo).
- Três faixas paralelas ao longo de todo o comprimento: em cima, **0,10 mm de traço e 0,10 mm de espaço (5 pl/mm)**; no meio, **0,15 + 0,15 mm (3,33 pl/mm)**; embaixo, **0,35 + 0,35 mm (1,43 pl/mm)**. Uma seta indica o centro do scanner. O ajuste usa a faixa de 3,3 pl/mm. Critério: amplitude máxima (~5 divisões pico a pico) e mín./máx. > 0,7 em cada câmera e > 0,8 na emenda, medido sobre a imagem do fio.
- **[dedução]** Este alvo **serve ao 815mfp**: ele mede nitidez, não posição, e é mais comprido que 42". Precisa estar em linha com o fio para o critério da emenda.

### 4.3 Dá para reproduzir com precisão?

| Alvo | O que pede | Reprodução | Veredito **[dedução]** |
|---|---|---|---|
| Focus 6779D216 | linhas de 0,10/0,15/0,35 mm, bordas limpas, contraste uniforme ao longo de ~1 m | **fotolito** (filme de fotoplotter de PCB ou gráfica de pré-impressão, 2400–4000 dpi) laminado sobre papel branco fosco, ou impressão a jato em papel fotográfico fosco a 1200+ dpi; laser 600 dpi não serve para 0,10 mm | **Sim, com boa chance**, para foco relativo. O critério é de uniformidade (mín./máx.), não de contraste absoluto. Filme de 0,1–0,18 mm mexe pouco no foco. Fazer em uma peça só, ou em duas emendadas fora da faixa central |
| Sub-padrão B (vertical) | degraus de 0,15 mm, 16 níveis | fotolito (erro ~±0,01–0,02 mm) | **Sim** para alinhar A com B (relativo). **Não** para a posição absoluta, sem a cota da borda de referência |
| Sub-padrão A (largura/centro) | grupos de traços de ~1 mm a ~640 mm um do outro no 815mfp, com erro ≲ 0,1–0,2 mm | fotolito tem precisão, mas o formato máximo comum é ~600 × 750 mm, quase no limite de um campo; poliéster muda ~20 ppm/°C e com a umidade | **Possível, mas sem a especificação** (posição dos grupos, número de traços, SWU exato) é desenho por dedução. Erro de escala aceitável é ~0,1% |
| Folha SM 6799D116 | IT8 da Agfa medido por lote, áreas branca, preta e cinzas, faixa com régua e hachuras, etiqueta com valores W/B e nome do arquivo `.it8` (Fig. 6-2, p. 144) | as áreas cinza e o padrão de costura dariam para imprimir; o **IT8 com dados de referência por lote não** | **Não reproduzir.** Comprar usada |

Observação **[fato, §4.2, p. 86; §4.2.1–4.2.7]**: os alvos só são lidos pelo "osciloscópio de software" do SCANtest 6 (Teste 9). **Sem FireWire funcionando, nenhum alvo ajuda**, exceto o truque da linha preta (3.4), que usa a busca do fio do próprio firmware.

### 4.4 A folha SM 6799D116 ("6779D126")

- **[fato, §5.2, p. 133; §6.1.7, p. 142; tabela p. 193; lista de peças p. 9]** "SM Calibration Sheet, 40", packed", **6799D116** (R01 na tabela de ferramentas). Serve aos 36/40" de 2 câmeras, Tx 36 incluído. É usada no Teste 11 (alinhamento vertical e costura horizontal) e no Scanner Maintenance (costura, calibração básica com as áreas branca e preta, calibração de cor com o IT8).
- **[fato, busca no texto]** "6779D126" **não aparece** no manual que temos. Na lista de peças descontinuadas da Contex existe **6729D126R02**, que é eixo de rolos de 25". **[dedução]** "6779D126" no passo a passo é provavelmente erro de digitação de 6799D116.
- **[dedução]** Para o 815mfp, de 42", a folha de 40" pode ser estreita demais. O manual do XL 42 usa 6799D171 (42"). Um anúncio do eBay diz que uma folha "36"" foi "testada com o HP 815mfp" (abaixo). **Antes de comprar, confirmar** o comprimento e se o software do 815mfp aceita.

### 4.5 Onde comprar / quem tem (consultado em 7/dez/2026)

| Item | Onde | Preço e situação | Fonte |
|---|---|---|---|
| Optical Adjustment Pattern 36" 2 Cam, **6779D127R01** | contexparts.com (EUA) | US$ 1.873,76, "Add to cart" (estoque não confirmado) | [link](https://www.contexparts.com/shop/service-tools/optical-adjustment-pattern-36-2-cam/) |
| Optical Adjustment Pattern 40" 2 Cam, **6779D107R01** | contexparts.com | US$ 1.820,22 | [link](https://www.contexparts.com/shop/replacement-parts/optical-adjustment-pattern-40-2-cam/) |
| Focus Pattern 40/42", **6779D216R01** | wholesalescanners.com | US$ 354,00 | [link](https://www.wholesalescanners.com/Contex-Large-Format-Scanners-Parts-and-Accessories.html) |
| SM Calibration Sheet 40", **6799D116** | contexparts.com | **descontinuada** (página de peças fora de linha) | [link](https://www.contexparts.com/discontinued-model/) |
| idem | printer-plotter.ru (Moscou) | marcada como "arquivo", sem preço | [link](https://printer-plotter.ru/aksessuary-i-opcii/dlya-skanerov/contex/calibration-sheet-36-in-40-in-6799d116/) |
| "Scanner Calibration sheet 36" HP DesignJet 815mfp, Vidar, OCE" (usada, "imperfeições, testada com 815mfp") | eBay, vendedor EVM Co, Annapolis (EUA) | US$ 199,99 ou oferta; frete nos EUA ~US$ 14,52; envio ao Brasil não confirmado | [link](https://www.ebay.com/itm/256701187443) |
| White Background Plate 40", **6729D803R01** | contexparts.com | descontinuada | [link](https://www.contexparts.com/discontinued-model/) |

- **[fato]** Há um pedido público no Reddit (r/ScanSnap), de outra pessoa, procurando fotos e detalhes da folha Contex 36/40" (6799D116). Ninguém confirmou ali que tenha uma para vender.
- **[dedução]** Comprar o 6779D127 (~US$ 1.900) **não resolve** o 815mfp (seção 4.1). Prioridades: (1) Focus 6779D216, se o foco da A for suspeito; (2) a folha usada do eBay, depois de confirmar o comprimento, porque o Scanner Maintenance a exige depois de qualquer ajuste; (3) perguntar a técnicos HP antigos ou a revendas que atenderam o 815mfp/4200 se existe alvo óptico de 42" e 2 câmeras e qual o número.

---

## 5. A placa branca errada atrapalha a costura?

Fatos:
- **[fato, §7.4, p. 153]** Sujeira no vidro ou na White Background Plate **em frente ao fio** pode ser lida como várias imagens do fio e dar erro 32. **[fato, §7.4, p. 152]** O erro 30 também costuma vir de sujeira no vidro ou na placa.
- **[fato, §9.11, p. 165–166]** A placa entra pela ponta da placa-guia e é presa por um batente com 2 parafusos. Depois da troca, rodar o Scanner Maintenance. **[fato, §6.1.7, p. 142]** Limpar vidro e placa antes da calibração.
- **[fato, lista SOG/PLS/013 p. 7]** Placas listadas: 40" = **6729D803R01**, 25" = 6729D806R01, 42" = 6729D816R01. **[fato, contexparts.com]** Também existe 36" = 6399E123R01. **[fato, busca web, 7/dez]** "6729D812" não aparece em nenhuma lista nem loja encontrada.
- **[relato, registro 15h25/15h35]** A placa do HD Ultra (6729D812R01) foi encaixada "como deu", **sem batente**, e pode estar **amassada no meio**, justamente onde fica o fio.
- **[fato, boot 7]** Numa das voltas a B achou 3 candidatos juntos (1368–1378), com larguras 2–7 px, e o erro virou "3 wires found".

Deduções:
1. **Sim, pode atrapalhar, e de três jeitos:** (a) **dobra, emenda ou marca** na faixa central gera vales falsos. Os candidatos 1368–1378 ficam a ~280–290 px ≈ **17 mm** do fio, do lado da B: um defeito do fundo nesse lugar explica bem o boot 7. (b) Pela **paralaxe** (2.4), um defeito a 1–3 mm do fio pode ficar atrás do fio só na visada da A e apagar o contraste. (c) Sem batente, a placa pode ter **escorregado na largura** ou ficado torta ou empenada. A dobra pode ter vindo parar no centro, e uma ponta pode ficar aquém do campo de uma câmera nas bordas externas (risco de erro 30, que não apareceu agora).
2. **Ela sozinha provavelmente não explica o "0 na A".** A B, com o mesmo fundo, acha o fio de forma estável em 1088–1089 (larguras ~3, picos 109–114). E a hipótese mecânica da A tem a seu favor o fato de a câmera ter sido tirada e recolocada. Mas a hipótese A5 só se descarta com um teste.
3. **Teste barato (sem computador e sem SCANtest):** cobrir a faixa central (±50 mm do fio) com **cartão branco fosco, liso e sem emenda**, bem plano, preso por fora da área de leitura, e ligar. Se aparecer um fio na A, ou se a B ficar com um candidato só, o fundo era parte do problema. O teste da linha preta (3.4) pode ser feito na mesma sessão, sobre esse cartão.
4. **[dedução]** Brilho e cor diferentes do branco certo são absorvidos pela correção de perfil de luz ("Adjust OK" passa). O que importa é **lisura, ausência de marcas e posição**.
5. **[não verificado]** A espessura ou a altura da placa do HD Ultra pode mudar a distância do fundo ao fio. Isso não muda a posição do fio na imagem, mas muda o foco do fundo e a separação da paralaxe. A **posição do fio no original**, que define o valor de costura (§5.1, p. 130), depende da altura do original, e por isso o manual pede Scanner Maintenance depois de trocar a placa.
6. Na volta ao normal: placa 6729D803R01 (ou equivalente de 42" do 815mfp, a confirmar) com batente, limpa, e Scanner Maintenance com a folha SM.

---

## 6. Próximos passos sugeridos (sem gravar nada no scanner)

1. Verificação mecânica da seção 3 (fotos e tabela A × B).
2. Cartão branco fosco atrás do fio, e depois o teste da linha preta, com o console gravando (`tools/console/j12_console.py`, só leitura).
3. No firmware (análise estática): achar a janela de busca do fio (constantes perto de 1250/9600/966/676), o que significa "outside stitching area" e o que acontece depois de "lStitchDiff > 500". Isso diz se o 9714 é mesmo o limite da A.
4. Atualizar o passo a passo: ressalva de que a geometria óptica do 815mfp não é a do Tx 36, e "6779D126" → 6799D116.
5. Procurar o alvo óptico próprio do 815mfp/4200 (42", 2 câmeras, 424 dpi) com técnicos HP antigos.

## 7. Fontes

- Contex FSG/MTM/001 (rev. 060511): §2.2.1 p. 12–13; §2.5 p. 16–17; §4.1 p. 79–81, Fig. 4-1 a 4-4 p. 82–85; §4.2 p. 86–88; §4.2.4 p. 94–95; §4.2.5 p. 99–100; §4.2.6 p. 109; §4.2.7 p. 110–113; Fig. 4-44 p. 121; Fig. 4-46/4-47 p. 123–124; Fig. 4-51 p. 128; §5.1–5.2 p. 130–133, Fig. 5-1/5-2 p. 131–132; §6.1.5–6.1.7 p. 142, Fig. 6-2 p. 144; §7.4 p. 152–153; §9.3–9.6 p. 162–164; §9.11 p. 165–166; tabela de ferramentas p. 193. Adendo FSG/MTM/002: §2 p. 5; §4.1 p. 27. Lista de peças SOG/PLS/013: p. 7 e 9. Texto em `/home/claude/agents/placa/man.txt` (fora do repositório); PDF `cougar_36.pdf` (fora do repositório).
- Logs: `logs/console/2026-12-07-1627-console-arquivo-picocom.txt`, `2026-12-07-1636-1718-console-mudar-trace-arquivo-picocom.txt`, `2026-12-07-boot7-placa-rafa-cameras-ligadas.txt`.
- Ficha HP Designjet 815mfp (5981-6809EEE, 2003): https://hp.it-shop.bg/uploaded/3/3/dj815mfp.pdf
- Lojas: contexparts.com (6779D127R01, 6779D107R01, página de peças descontinuadas); wholesalescanners.com (6779D216R01); printer-plotter.ru (6799D116); eBay item 256701187443.
