# 73 — Visão computacional nas fotos das placas (ai-vision-board)

Pesquisa feita em 6/dez/2026. Só leitura. Fotos analisadas: `/home/claude/repo/hardware/photos/` e `hardware/maps/`.

## Resumo

- **Upscale por IA não serve para ler marcação de peça.** Ele inventa detalhes que parecem certos. Para número de peça, isso é pior que não ler.
- As marcações que faltam (IC48, flash, capacitores da PPQ) **não estão nas fotos**: estão fora do ângulo, fora de foco ou sem reflexo. A solução é **fotografar de novo do jeito certo**, não processar mais.
- O truque que mais rende é de **patrimônio**, área da própria CAMP: **RTI** (várias fotos com a luz em ângulos diferentes; programa grátis RelightLab). Serve para ler gravação a laser fraca em chip, como serve para inscrição em moeda.
- Para o **mapa das placas**: **PCB ReTrace** (grátis, roda no navegador, nada sai do computador) junta close com foto geral, liga frente e verso e exporta netlist para o KiCad.
- O Claude já faz bem o que os detectores de componentes fariam. Não vale treinar modelo (YOLO etc.) para uma placa só.

## Achados

### 1. O que as fotos atuais têm e o que falta

- **FATO (arquivos):** as fotos do dia 5/dez têm 1179×2556 px (celular, foto inteira). A foto da IMDB01 tem só 406×824 px. Os mapas em `hardware/maps/` foram feitos à mão com script (`tools/maps/gen_map.py`), e o do 386EX ficou ótimo porque a marcação dele é grande e nítida.
- **FATO (relatórios):** marcações dadas como ilegíveis: **IC48** ("marcação fraca e ilegível de três linhas", `research/j12-console/`), **chip da flash** do firmware ("modelo e tamanho ilegíveis"), vários **capacitores, zeners e TO-92 da PPQ-1003D** (tabelas em `research/psu/`).
- **FATO (teste feito agora):** apliquei realce de contraste local clássico (CLAHE, OpenCV, sem IA) em `psu-crops/output-capacitors-tops-only_unreadable.jpg`. Melhora um pouco a textura, mas **não aparece texto novo**: o valor dos capacitores está impresso na lateral da capa, virada para longe da câmera. Nenhum processamento recupera o que não foi fotografado.
- **DEDUÇÃO:** isso vale para quase todos os casos "ILEGÍVEL" da PPQ (costas de TO-92 viradas para a câmera, lateral de capacitor). Precisa de nova foto, de outro ângulo.

### 2. Super-resolução por IA (Upscayl, Real-ESRGAN, "enhance" de celular)

- **FATO:** a super-resolução generativa cria detalhes que não batem com a imagem original; os autores chamam isso de "alucinações" e dizem que as métricas comuns de qualidade não as detectam ([arXiv 2507.14367](https://arxiv.org/abs/2507.14367)).
- **DEDUÇÃO:** numa marcação como "MAX3222", o modelo pode "desenhar" um 2 onde havia um 3, com aparência perfeita. Para identificação de peça, usar **só** como dica, nunca como leitura. Toda leitura tem de ser conferida na foto original ou com o multímetro.
- **FATO:** o que funciona de verdade é **juntar várias fotos reais**: empilhamento de foco. O `focus-stack` (PetteriAimonen) é grátis, código aberto, roda em Linux e Mac ([GitHub](https://github.com/PetteriAimonen/focus-stack)). Junta 5–15 fotos com foco em alturas diferentes numa só, tudo nítido. Bom para a placa com peças altas (PPQ) e para chip baixo ao lado de capacitor alto.

### 3. Luz: o truque que resolve a maioria das marcações a laser

- **FATO (relato de técnicos):** gravação a laser em chip aparece bem com a superfície limpa e **luz chegando de lado**; se não aparece, provavelmente há sujeira ou fluxo espalhado ([EEVblog, "Easy way to read chip IDs"](https://www.eevblog.com/forum/beginners/easy-way-to-read-chip-ids/)). Outro conselho no mesmo fórum: fotografar com a luz em vários ângulos ([EEVblog](https://www.eevblog.com/forum/repair/just-a-shot-in-the-dark-(-ic-identification-help-)/)).
- **FATO:** **RTI** (Reflectance Transformation Imaging) é exatamente isso, formalizado: várias fotos com a câmera parada e a luz mudando de direção; o programa calcula uma imagem em que você "gira a luz" depois, na tela. É técnica de museu ([Smithsonian MCI](https://mci.si.edu/reflectance-transformation-imaging)).
- **FATO:** **RelightLab** (CNR-ISTI, Itália) é grátis e aberto, substitui o antigo RTIBuilder e também calcula mapa de normais (relevo) ([página oficial](http://vcg.isti.cnr.it/software_apps/relightlab/), [GitHub](https://github.com/cnr-isti-vclab/relight)). Tem opção para alinhar fotos quando a câmera mexeu um pouco (`relight-cli -a`).
- **FATO:** há pesquisa de RTI feita só com celulares comuns ([arXiv 2210.09821](https://arxiv.org/abs/2210.09821)) e um sistema caseiro com Arduino ([PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC9139674/)).
- **IDEIA:** a gravação a laser é um relevo raso. O **mapa de normais** do RelightLab mostra relevo, não cor. Deve tirar do escuro marcações que nenhuma foto comum mostra. **Primeiro teste barato:** IC48 na bancada, celular num tripé ou apoiado, lanterna do outro celular em 12–24 posições em volta (ângulo baixo), RelightLab no Mac. Custo zero, ~30 min.

### 4. Ferramentas para montar o mapa das placas

| Ferramenta | O que faz | Custo / licença | Fonte |
|---|---|---|---|
| **PCB ReTrace** | No navegador, sem enviar nada a servidor. Lista de peças sobre a foto; **junta close com foto geral automaticamente (OpenCV)**; sobrepõe frente e verso para seguir vias; traça ligações e exporta netlist para **KiCad** e SPICE; gera esquema | Grátis (AGPLv3). Ativo: commit em 26/nov/2026; 46 estrelas | [GitHub](https://github.com/dev-lab/pcb-retrace) |
| **pcbRE** | Duas fotos (frente e verso), clica em 3–4 vias iguais, ele alinha; depois você marca e nomeia pads. Python simples (numpy, Pillow, Tk) | Grátis (MIT). 7 estrelas, parado desde mai/2026 | [GitHub](https://github.com/lukasloetkolben/pcbRE) |
| **PCB Tracer** | Digitalizar placa a partir de fotos, mapear peças | Grátis | [GitHub](https://github.com/rpelorosso/pcb-tracer) (não testei) |
| **focus-stack** | Empilhamento de foco | Grátis | ver item 2 |
| **RelightLab** | RTI e mapa de relevo | Grátis | ver item 3 |
| **Logos de fabricantes** | Identificar o fabricante pelo logotipo do chip | Grátis | [Elnec, IC logos](https://www.elnec.com/en/support/other/ic-logos/) |

- **DEDUÇÃO:** o PCB ReTrace casa com o que a CAMP precisa: a SUCF01 tem dois lados, e ver a IMDB01 e a SUC "em raio-X" (frente sobre verso) ajuda a seguir RESET, J18 e J21 sem desmontar de novo. Como é local, as fotos não vão para lugar nenhum.
- **DEDUÇÃO:** detectores de componentes treinados (YOLO, datasets de PCB) servem para fábrica, com milhares de placas iguais. Para duas ou três placas, Claude + olho humano + multímetro é mais rápido e mais confiável.

### 5. Como o Claude entra nisso

- **FATO (repositório):** os mapas atuais já foram feitos com o Claude lendo as fotos e um script desenhando por cima. Funcionou bem onde a foto era boa.
- **DEDUÇÃO:** o gargalo é a foto, não a IA. Um protocolo de foto padronizado (abaixo) melhora tudo o que vem depois: leitura pelo Claude, mapa no PCB ReTrace, comparação entre as duas SUCF01.
- **NÃO VERIFICADO:** se a leitura do Claude em imagem RTI/mapa de normais é melhor que em foto comum. Testar com o IC48.

## O que isso muda para a CAMP

1. **Não usar upscale por IA** para ler peça. Se alguém usar, marcar o resultado como "palpite" e conferir.
2. **Protocolo de foto na bancada de segunda** (custo zero, só celular):
   - Placa limpa (álcool isopropílico no chip se tiver fluxo).
   - Celular parado (tripé ou pilha de livros), sem zoom digital; chegar perto e usar a lente macro se o celular tiver.
   - Para cada chip ilegível (IC48, flash, IC3 se houver): **12–24 fotos com a luz de lanterna em ângulo baixo, girando em volta**. Guardar todas.
   - Para peças altas (PPQ): 5–10 fotos mudando só o ponto de foco (tocar na tela em alturas diferentes).
   - Para capacitores e TO-92 da PPQ: fotografar **a lateral** de cada um, girando a placa. É o único jeito de ler valor e tensão.
   - Foto inteira de frente e de verso de cada placa, bem perpendicular, com luz difusa (dia nublado na janela).
3. **Processar no Mac:** RelightLab para os chips; focus-stack para as peças altas; PCB ReTrace para juntar tudo num mapa das duas faces da SUCF01 e da IMDB01, com netlist exportável para o KiCad.
4. **Ganho extra:** RTI é técnica de acervo. A mesma montagem serve para pranchas com relevo, carimbos secos e assinaturas apagadas do acervo da CAMP. O teste no IC48 é também um teste para o acervo.
5. **Prioridade baixa em relação à partida:** isso ajuda a documentar e a achar o RESET/J18, mas não conserta nada sozinho. Fazer junto com as medições, não no lugar delas.

## Fontes

- Alucinação em super-resolução generativa: https://arxiv.org/abs/2507.14367
- EEVblog, leitura de chips com luz lateral: https://www.eevblog.com/forum/beginners/easy-way-to-read-chip-ids/ e https://www.eevblog.com/forum/repair/just-a-shot-in-the-dark-(-ic-identification-help-)/
- RTI, Smithsonian: https://mci.si.edu/reflectance-transformation-imaging
- RelightLab: http://vcg.isti.cnr.it/software_apps/relightlab/ e https://github.com/cnr-isti-vclab/relight
- RTI com celular: https://arxiv.org/abs/2210.09821 ; RTI caseiro: https://pmc.ncbi.nlm.nih.gov/articles/PMC9139674/
- focus-stack: https://github.com/PetteriAimonen/focus-stack
- PCB ReTrace: https://github.com/dev-lab/pcb-retrace
- pcbRE: https://github.com/lukasloetkolben/pcbRE
- PCB Tracer: https://github.com/rpelorosso/pcb-tracer
- Logos de fabricantes (Elnec): https://www.elnec.com/en/support/other/ic-logos/
- Arquivos locais: `hardware/photos/`, `hardware/maps/`, `tools/maps/gen_map.py`, `research/j12-console/`, `research/psu/`
