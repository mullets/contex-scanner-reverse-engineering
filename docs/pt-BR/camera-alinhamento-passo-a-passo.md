# Câmeras: passo a passo de verificação e alinhamento (manual Contex)

Data: 7/dez/2026. Resumo, com as nossas palavras, dos procedimentos do manual de serviço Contex FSG/MTM/001 (§4.1, §4.2, §5, §9.3, §9.6, §9.7, §10.1.8–10.1.14) e do adendo FSG/MTM/002 (§4.1–4.3). O manual não é publicado aqui.

Problema atual: **ERROR 32-144**, a câmera A não acha o fio de costura (0 fios); a câmera B acha o fio por volta do pixel 1088. O parâmetro do PMB espera os fios perto do pixel 1250. A câmera A já foi tirada e recolocada uma vez.

## 0. Antes de tudo: o que o manual exige

- **Computador conectado ao scanner com SCANtest 6 e Scanner Maintenance.** Todos os ajustes usam o "osciloscópio de software" do SCANtest 6 (Teste 9) e a costura automática (Teste 11). **Sem a conexão FireWire, não dá para seguir o manual.** Por isso a comunicação vem primeiro.
- Família do nosso scanner no manual: **Tx 36** (Cougar/Chameleon/Premier Tx 36). Alvos de papel:
  - Optical Adjustment Pattern **6779D127** (largura, centro e vertical);
  - Focus Pattern **6779D216**;
  - SM Calibration Sheet **6799D116** (folha 6779D126), para a costura automática e a calibração.
- O manual avisa: **não soltar nenhum parafuso de câmera sem ter os alvos à mão.**
- Largura de leitura alvo de cada câmera no Tx 36: **466,7 mm**.

## 1. Como a câmera é montada (para entender o que pode ter saído do lugar)

- A câmera fica sobre uma placa-base, presa por **3 parafusos de fixação** a uma plataforma soldada no chassi.
- Dois **pinos-guia** embaixo da placa-base entram em dois rasgos da plataforma; molas puxam a câmera para frente e para a esquerda, encostando os pinos na borda esquerda dos rasgos.
- **Parafuso de largura** (Scan Width Adjustment Screw): empurra a câmera para frente e para trás.
- **Placa traseira** (Back-Plate, com a placa CBI e o CCD): 3 parafusos próprios; a **alavanca de centro** (CCD Centering Lever) desloca o CCD de lado; as **alavancas de inclinação** (Vertical Tilt Levers) ajustam a altura de cada ponta da linha.
- **Roda de posição vertical** + **braço de alinhamento vertical** movido pelo **motor da câmera** (só a câmera A tem motor; a B é fixa).
- **Foco**: anel ou parafuso de trava no tubo da lente.

Se a câmera A foi tirada e recolocada sem os alvos, qualquer um destes pode ter mudado: pinos fora do encosto, largura, centro, inclinação ou foco.

## 2. Verificação sem computador (pode fazer já, scanner desligado)

Só olhar e conferir, sem soltar parafusos de ajuste:
1. Os 3 parafusos de fixação da câmera A estão apertados? A câmera está encostada para frente e para a esquerda, como a B?
2. Os pinos-guia estão dentro dos rasgos e encostados na borda esquerda?
3. O flat da câmera A está bem encaixado nas duas pontas?
4. O braço de alinhamento vertical está aproximadamente paralelo à placa traseira? A porca cilíndrica do fuso está no recorte do braço? A correia do motor está esticada?
5. O fio de costura: inteiro, encaixado nos entalhes das duas molas, com deflexão de 2–2,5 mm em cada mola (§9.3). Vidro e espelhos limpos.
6. Fotografar as duas câmeras de cima, do mesmo ângulo, para comparar a A com a B.

## 3. Sequência do manual com o computador conectado

Ordem obrigatória, porque os ajustes interferem entre si: **foco → largura → centro → vertical → conferência final → Scanner Maintenance.** O Teste 27 do SCANtest 6 é um assistente que guia por essa mesma sequência.

### 3.1 Perfis de luz (só verificação)
SCANtest 6 → Teste 9 → perfil "Uncorrected" → canal verde → Detail View "Light Profile" → escolher a câmera. Comparar com a figura do manual para o Tx 36. A vista "Light Profile" também **mostra a imagem do fio de costura**: é aqui que se vê se a câmera A enxerga o fio.

### 3.2 Foco (§4.2.4)
- Não soltar a câmera.
- Teste 9 → "Corrected" (se a câmera estiver muito fora, usar "Uncorrected" e fazer antes um ajuste grosso de foco e largura com o alvo óptico) → canal azul → "Light Profile".
- Passar o Focus Pattern até aparecer a faixa de 3,3 pares de linhas/mm.
- Soltar a trava do foco e girar o adaptador da lente até a maior amplitude (cerca de 5 divisões pico a pico).
- Critério: mínimo/máximo > 0,7 em cada câmera e > 0,8 na emenda entre as câmeras.
- O adendo FSG/MTM/002 diz: o foco vem otimizado de fábrica para as três cores; **só mexer se a largura não entrar na tolerância.** Depois de trocar a placa CBx, conferir a largura primeiro.

### 3.3 Largura de leitura (§4.2.5)
- Alvo óptico 6779D127, sub-padrão A, encostado no lado do painel e no fundo.
- Teste 9 → "Uncorrected" → verde → Detail View "Scan Width".
- Soltar só o suficiente os 3 parafusos da câmera e os 3 da placa traseira.
- Girar o parafuso de largura até a soma de unidades (traços pretos + espaços brancos) no começo e no fim da linha dar **6 ± 0,5**. Uma volta ≈ 0,6 unidade.
- Apertar empurrando a câmera para frente e para a esquerda.
- Conferir o foco de novo.

### 3.4 Centro do CCD (§4.2.6)
- Mesmo alvo e mesma vista.
- Soltar os 3 parafusos da placa traseira e mover a alavanca de centro até ter **3 unidades no começo e 3 no fim** (± 1).
- Apertar e conferir a vertical.

### 3.5 Posição vertical (§4.2.7)
- Alvo óptico, sub-padrão B; Detail View "Vertical Positioning".
- Soltar os 3 parafusos da placa traseira e mexer nas alavancas de inclinação até ver **8 traços pretos nas duas pontas** da linha, mantendo o centro.
- Se não der 8 nas duas pontas: alavancas na posição nominal (a do lado do conector na horizontal, a outra na vertical), soltar a trava do braço vertical e girar a roda de posição vertical até 8 traços.
- Apertar e deixar o braço vertical paralelo à placa traseira: no Teste 9, botões Forward/Reverse do motor (lento), ou à mão pela polia do fuso com o motor desmontado.
- Tolerância de manutenção: 4 a 12 traços no verde; diferença entre as pontas menor que 2 traços.
- Se nem assim der: adendo §4.1 (recentralizar a porca do fuso) e §4.2 (inclinação da câmera, buscando 16 traços somando as duas pontas).

### 3.6 Conferência final e costura (§4.2.8, §5.2)
- Repetir a conferência de 3.2 a 3.5.
- SCANtest 6 → Teste 11 → inserir a SM Calibration Sheet → "Vertical Alignment" → depois "Horizontal Stitching".
- Rodar **Scanner Maintenance** completo (ele também faz alinhamento vertical, costura e calibração).

## 4. O que fazer enquanto não há conexão

- A verificação mecânica da seção 2.
- Conseguir os alvos (6779D127, 6779D216) e a folha 6799D116, ou anotar as medidas do manual para reproduzir os alvos com precisão em gráfica. Isso ainda precisa de estudo.
- O firmware tem comandos de console com nomes ligados a câmera e costura: `show stitchwires`, `show adjust`, `get bgr line`, `osc view`, `cam param`, `motor start stop`. **Ainda não foram verificados no firmware quanto a efeitos** (podem mover o motor ou mudar parâmetros). Não usar antes da análise. Se algum for só de leitura, pode servir de "osciloscópio" pelo console e destravar a câmera sem o SCANtest.
