# 55 — Reaproveitar câmeras CCD, lentes, motor e chassi do 815mfp (ccd-reuse)

## Resumo
1. Cada câmera do 815mfp é uma placa CBE com CCD Sony **ILX550K** (10680 × 3 pixels, cor), conversor Wolfson, FPGA e RAM de linha. É um bom sensor, mas a placa sozinha não "fala" com nada.
2. O FPGA da CBE é carregado pela placa principal (SUC) a cada partida. Sem a SUC, a CBE fica muda. Usar a câmera fora do scanner exige refazer essa parte. Isso é projeto de meses, não de fim de semana.
3. Projetos como o Project Gigapixel provam que dá para reaproveitar CCD de scanner. Mas lá o alvo era um CCD pequeno de Epson, e o produto final foi uma câmera artística, não um scanner de acervo calibrado.
4. Veredito realista: desmontar o 815mfp para montar um scanner aberto **não vale a pena** para a CAMP. Mais útil: manter o 815mfp inteiro como doador de peças, vender peças ou, para pranchas frágeis, montar uma estação de reprodução com câmera (sem reaproveitar o CCD).
5. Só faz sentido estudar a CBE se a ideia for um projeto de extensão com universidade (temas 40 e 62), sem prazo.

## Achados

### O que tem dentro da câmera
- **FATO** (manual Contex FSG/MTM/001, §2 e Fig. 3-5, p. 11 e 38; texto em `/home/claude/agents/placa/man.txt`): nos modelos com placa CBE, cada câmera tem um CCD de 10680 × 3 pixels a 424 dpi. O diagrama de blocos da CBE mostra: CCD **ILX550K** → amplificador diferencial → dois "Wolfson Scanner Controller" (pixels pares e ímpares: amostragem, ganho, offset, ADC) → correção de perfil de luz → FPGA → RAM de linha → dados de imagem para a SUC. Clock com multiplicador de 40 MHz / 10 MHz.
- **FATO** (mesmo manual, §3.5.1): a CBE pede +5,3 V, +3,3 V e +12 V (este para o CCD e o motor da câmera). Gera +4,85 V na própria placa.
- **FATO** (manual, §3.5.6): o motor de alinhamento vertical é comandado por um CI na própria CBE.
- **FATO** (foto do dono, `hardware/photos/2026-12-05_camera-board-CBE.jpg`; relatório 15): a etiqueta diz CBE; o 815mfp usa dois cabos de câmera (J13 e J14). O CCD fica atrás da placa e não aparece na foto.
- **FATO** (manual, §9.7 citado no relatório 15): placa de câmera, placa de montagem e CCD vêm juntos e "nunca se desmontam". Depois de trocar, é preciso centrar o CCD e alinhar com padrões.
- **FATO** (`analysis/links/04-cameras-image-path.md` e relatório 15): o firmware da SUC carrega o FPGA de cada câmera no boot (linhas de clock, dado, status e done). O arquivo dessa carga está no firmware do fabricante, que **não pode ser publicado**.
- **NÃO VERIFICADO**: datasheet público do ILX550K. Achei folhas de sensores irmãos da Sony (por exemplo o ILX555K, também 10680 × 3; https://www.digchip.com/datasheets/parts/datasheet/453/ILX555K.php), mas não a do ILX550K. Também não identifiquei o número exato do chip Wolfson.

### O que os projetos abertos mostram
- **FATO** (Hackaday, jul/2026): o Project Gigapixel usou o CCD Sony de um Epson V370 atrás de uma lente de médio formato. Ele reaproveitou **o ADC e o gerador de tempos do próprio scanner**, ligados a um Raspberry Pi 5 e um RP2350, e precisou de muito trabalho para alinhar as linhas R, G e B. https://hackaday.com/2026/07/20/hackaday-europe-2026-project-gigapixel/ — página do projeto: https://hackaday.io/project/202945-project-gigapixel-linear-ccd-camera
- **FATO** (Hackaday, nov/2025): outro projeto parecido usou CCDs lineares de scanners Kodak para uma câmera de 3 gigapixels, com bastante engenharia reversa. https://hackaday.com/2025/11/07/medium-format-3-gigapixel-camera-puts-it-all-on-the-line-sensor/
- **FATO** (DIY Book Scanner): os scanners de livros abertos usam câmeras fotográficas comuns, não CCD linear (ex.: "The Archivist", até 30 × 38 cm). https://diybookscanner.org/archivist/
- **DEDUÇÃO**: o OpenFlexure é um microscópio. Não serve de base para scanner de grande formato. Não achei nenhum scanner aberto de grande formato com CCD linear.

### Viabilidade (DEDUÇÃO)
- **Caminho A — usar a CBE inteira (como o Gigapixel fez com a placa do Epson)**: exigiria descobrir o protocolo do cabo J13/J14, reproduzir a carga do FPGA (sem poder distribuir o arquivo da Contex) e ler os dados com um FPGA ou RP2350 no lugar da SUC. É praticamente o mesmo esforço do tema 40 (substituir a interface), só que mais fundo. Risco alto, meses de trabalho.
- **Caminho B — usar só o CCD ILX550K com eletrônica nova**: exige datasheet (não achado), placa analógica nova e tirar o CCD da montagem, o que a própria Contex diz para nunca fazer. Inviável para a CAMP.
- **Mecânica**: reaproveitar o chassi como alimentador de folhas com câmeras novas seria reconstruir o scanner inteiro: transporte de papel, lâmpada, espelhos, alinhamento de duas câmeras, costura e calibração. O resultado dificilmente chegaria à qualidade de um scanner comercial calibrado, que é o que um acervo precisa.
- **Peças avulsas que servem para qualquer projeto**: motor de passo, lente e vidro. **FATO** (repositório, `research/equivalentes-erros/`, anúncio de vendedor do Reino Unido): conjunto de câmera Q1261-60034 a cerca de €71, motor de passo Q1261-60018 a cerca de €71, placa "SV Camera Drive" Q1261-60011 a cerca de €571. **DEDUÇÃO**: isso indica que a máquina inteira vale mais como doadora para outro 815mfp/4200/Contex do que desmontada para um projeto caseiro.
- **DEDUÇÃO**: o Hawk-Eye G36 usa outra placa de câmera (CBM/CBK, relatório 15). Peças de câmera do 815mfp não servem nele.

## O que isso muda para a CAMP
1. **Não desmontar o 815mfp para "reaproveitar o CCD".** Se ele não tiver conserto, guardar inteiro como doador. Placas SUC, CBE, fonte, lâmpada e vidro servem para outros donos do modelo (tema 66) ou para trocar por peças.
2. **Antes de qualquer descarte**, fotografar etiquetas das placas (sem número de série) e registrar no repositório, para anunciar peças ou trocar com outras instituições (tema 65).
3. **Para pranchas frágeis**, a alternativa realista não é CCD reaproveitado: é uma estação de reprodução com câmera fotográfica (estilo DIY Book Scanner ou mesa de reprodução), com costura de imagens. Isso pode até ser melhor que alimentação por rolos para originais delicados. Primeiro teste barato: fotografar uma prancha A1 em partes com a câmera que a CAMP já tem e costurar no Hugin ou similar.
4. **Se surgir parceria com universidade** (temas 40 e 62), a CBE pode virar tema de TCC: medir com osciloscópio os sinais do cabo J13 numa partida boa, como fez o Gigapixel. Sem prazo e sem depender disso para o acervo.
5. Primeiro teste barato que confirmaria ou mataria o Caminho A: com o scanner funcionando, capturar com analisador lógico as linhas de carga do FPGA e de dados no cabo J13 (mesmo método do tema 39). Se os dados de pixel saírem em barramento paralelo simples, o caminho fica um pouco menos difícil. Continua sendo um projeto longo.

## Fontes
- Manual de serviço Contex FSG/MTM/001 (texto local `/home/claude/agents/placa/man.txt`): §2 (p. 11), §3.5 (p. 35–38, Fig. 3-5), §9.7.
- `/home/claude/repo/analysis/links/04-cameras-image-path.md`; `/home/claude/repo/hardware/photos/2026-12-05_camera-board-CBE.jpg`; relatório `15-erro-camera.md`.
- Preços de peças: `/home/claude/repo/research/equivalentes-erros/` (anúncios eBay de vendedor do Reino Unido).
- Hackaday, "Hackaday Europe 2026: Project Gigapixel": https://hackaday.com/2026/07/20/hackaday-europe-2026-project-gigapixel/
- Project Gigapixel: https://hackaday.io/project/202945-project-gigapixel-linear-ccd-camera
- Hackaday, câmera de 3 gigapixels com CCD de Kodak: https://hackaday.com/2025/11/07/medium-format-3-gigapixel-camera-puts-it-all-on-the-line-sensor/
- DIY Book Scanner, The Archivist: https://diybookscanner.org/archivist/
- Datasheet do sensor irmão ILX555K: https://www.digchip.com/datasheets/parts/datasheet/453/ILX555K.php
