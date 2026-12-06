# 53 — SD One Plus 36 e "Flex A2": os outros dois scanners da CAMP

## Resumo
- Os dois são de uma geração nova (CIS, USB/rede, Windows 10/11 64 bits). **Nada a ver** com o problema de FireWire e de partida do 815mfp.
- SD One+ 36 (código TL53D): alimentado por USB 2.0 e por uma fonte externa de 19 V. Usa WIDEsystem + Nextimage. **Exige ativação por licença** (chave de licença), que fica presa à placa principal. A Contex já o classifica como "Legacy".
- "Flex A2" é quase certamente o **IQ FLEX** (código CA53E): mesa A2 com tela de toque, rede Gigabit/Wi-Fi e USB 3 para pendrive. Também exige ativação. O firmware continua recebendo atualizações (a última é de maio de 2026).
- Defeitos típicos nos dois: vidro sujo, calibração que falha, linhas e emendas (stitching) na imagem. O remédio é limpar e calibrar com a folha certa. A folha do SD One 36 custa entre US$ 316 e US$ 470 no exterior.
- Primeiro passo: achar a **chave de licença** e as folhas de calibração de cada um, e fotografar as etiquetas.

## Achados

### Contex SD One+ 36
- **FATO.** Lista de modelos no firmware 3.0.9: TL53D = SD One+ 36 e TM53D = SD One+ 24 (há também TA53D/TB53D, o SD One "sem +"). A versão 3.0.9-005 (build 112234) acrescentou suporte à nova licença do Nextimage 7. A partir da 3.0.9-004 não é mais possível desligar o modo de espera (limite de 1 a 60 min). Precisa do WIDEsystem 5.1 ou mais novo. [Notas de versão 3.0.9-005](https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/SD%20One%20MF/SDOnePlusReleaseNotes/Version%203.0.9%20-%20005.pdf)
- **FATO.** Na página da Contex, o modelo aparece como "Legacy" (o sucessor é o SD One X). Ficha: CIS, 600 dpi ópticos, largura de leitura de 36" (914 mm), papel de até 0,75 mm de espessura, conexão "USB with xDTR", Windows 11 64 bits, fonte externa de 100–240 VAC e 16 W. Vem com o Nextimage Free (com driver TWAIN). [contex.com/product/sd-one-plus](https://contex.com/product/sd-one-plus/)
- **FATO.** Pelo guia do usuário: PC com USB 2.0. O scanner precisa ser **ativado com a chave de licença** (online, ou manual com um código de ativação gerado em outro aparelho). Sem ativação, ele avisa que precisa ser ativado em até 50 horas. Erros aparecem no WIDEsystem, na aba Status. Um erro clássico é ligar o USB antes de instalar o WIDEsystem: o Windows mostra um ponto de exclamação amarelo, e é preciso remover o dispositivo e reinstalar. Se a atualização de firmware for interrompida, o scanner entra em "Safe Mode" e aceita o firmware de novo. [Guia SD One+ (PDF)](https://contex.com/wp-content/uploads/2018/05/UG_SD_One-plus.pdf)
- **FATO.** Pelo guia do usuário, em ordem: vidro sujo é a causa mais comum de falha na calibração ("Stitching … failed") e de linhas verticais. Depois de limpar, é preciso recalibrar, porque o scanner pode ter "memorizado" a sujeira. Se o vidro estiver riscado, troca-se o vidro. Uma folha de calibração danificada também causa riscos. (mesmo PDF)
- **FATO.** O manual de serviço (jun/2016, 86 páginas) traz a placa controladora "SULN/SULO", diagramas de blocos e de fiação, troca de CIS, motor, sensores, cabo USB, a rotina "Erase Parameter Block", a lista de códigos de erro e um capítulo inteiro sobre licença: troca de placa principal, troca temporária de placa e problemas de ativação. A fonte externa é de **+19 V CC** e tem proteção contra surto: quando ela atua, a fonte desliga por cerca de 3 minutos antes de voltar. [Manual de serviço no ManualsLib](https://www.manualslib.com/manual/1311035/Contex-Sd-OnePlus.html) (páginas 9, 14, 66–68 e 76–86)
- **FATO.** Folha de calibração: a do SD One 24 (2853D113) custa £ 179 no Reino Unido e serve para TM53D/TN53D/TD53D. A loja britânica também vende a do 36" para o TL53D. A contexparts.com anuncia uma "Calibration Sheet, SD One 36" por US$ 316,23 e uma "36" packed" (2852D112) por US$ 466,80. [contexspareparts.co.uk](https://contexspareparts.co.uk/contex-sd-one-spare-parts/) · [contexparts.com](https://www.contexparts.com/shop/consumable/calibration-sheets/calibration-sheet-sd-one-36/)
- **DEDUÇÃO.** A folha "SD One 36" da contexparts é a que serve no TL53D. A 2852D112 parece ser de outra família (IQ/HD). Confirmar o código com o revendedor antes de comprar.

### "Flex A2" = Contex IQ FLEX (provável)
- **FATO.** IQ FLEX, modelo **CA53E**: scanner de mesa A2 (18"×24"), que chega a A1 lendo em duas etapas, com CIS Canon de 1200×1200 dpi. Tem tela de toque própria, Ethernet Gigabit, Wi-Fi (por adaptador USB) e USB 3 para salvar em pendrive (4 a 128 GB). Pesa 35 kg. A mesa tem de ser plana, porque uma superfície torta "torce" o chassi e piora a imagem. [Guia IQ FLEX (PDF)](https://contex.com/wp-content/uploads/2018/05/UG13523-1C-IQFLEX.pdf)
- **FATO.** Também exige **ativação**: pela folha de ativação com QR code (online) ou digitando a chave de licença (offline). Para usar num PC: o WIDEsystem acha o scanner **pela rede** e o Nextimage o controla. Para salvar direto no PC ou na nuvem: programa Contex LINK. (mesmo PDF)
- **FATO.** Na calibração, coloca-se a folha com a face impressa para baixo e a seta no centro. O processo começa pela tela (Setup → Scanner → Calibration → Full Calibration) e leva cerca de 27 minutos. Se a calibração der erro, a causa mais comum é vidro sujo ou algum pedaço solto de papel no caminho óptico. [IQ Flex Calibration (PDF)](https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/IQFLEX/IQ%20Flex%20Calibration.pdf)
- **FATO.** O suporte continua ativo: software 4.1.1-024 (build 116402) de maio de 2026, com notas de versão para cada uma. Funciona no Windows 10/11 e Server 2019. [contex.com/support/software-iqflex](https://contex.com/support/software-iqflex/)
- **FATO** (já no repositório). O projeto aberto "contex-scanning" controla um IQ FLEX no Linux via WINE, usando a `ctx_scan_2000.dll` da Contex. `/home/claude/repo/research/equivalentes-erros/10-firewire-codigo10.md`
- **NÃO VERIFICADO.** Se o "Flex A2" da CAMP for outro modelo (por exemplo, o antigo **HD iFLEX**, que aparece na lista do Nextimage 5.4.9 do relatório 22), tudo acima sobre o IQ FLEX não vale. O código CA53E na etiqueta resolve a dúvida.
- **NÃO VERIFICADO.** Não achei o número de peça nem o preço da folha de calibração do IQ FLEX.

### Uso no acervo
- **DEDUÇÃO.** O SD One+ puxa o papel por rolos e aceita até 0,75 mm: serve para cópias e pranchas firmes. Para pranchas frágeis, rasgadas ou em cartão grosso, o IQ FLEX (de mesa, sem arrastar o papel) é a escolha mais segura, embora limitado a A2 (ou A1 com emenda).
- **DEDUÇÃO.** Os dois falam com Windows moderno. Com isso, podem entrar já no fluxo NextImage → TIF → CAMP Vision, sem esperar o 815mfp. Num teste rápido, o IQ FLEX pode até salvar direto num pendrive.

## O que isso muda para a CAMP
1. **Hoje:** fotografar a etiqueta de trás de cada um (modelo, código TL53D/CA53E, versão). Não publicar o número de série.
2. **Achar as chaves de licença** (folha "License Key Certificate" ou folha de ativação com QR code). Se não estiverem com a CAMP, pedir ao revendedor ou ao doador **antes** de reinstalar ou atualizar qualquer coisa. Sem a chave, uma placa trocada ou uma reativação pode deixar o scanner travado.
3. **Achar as folhas de calibração.** Se faltarem, pedir o preço a revendedores no Brasil (AKAD e Scansystem, ambos em São Paulo, já citados nos relatórios 16 e 18) antes de importar.
4. **Teste de 30 minutos para cada um:** limpar o vidro → ligar → (SD One+: instalar o WIDEsystem *antes* de ligar o USB; IQ FLEX: cabo de rede + WIDEsystem → Network → Add) → ver a versão de firmware e o estado no WIDEsystem → fazer uma leitura de teste → calibrar.
5. Se o SD One+ "morrer" de repente e voltar sozinho minutos depois, pensar primeiro na proteção da fonte de 19 V (cerca de 3 minutos), não na placa.
6. Baixar e guardar no QNAP o manual de serviço do SD One+ e o guia do IQ FLEX (uso interno; não republicar).
7. Criar `models/sd-one-plus-36/` e `models/iq-flex/` com os dados acima, só depois de conferir as etiquetas. É tarefa para o Rafael, porque este agente não escreve no repositório.

## Fontes
- https://contex.com/product/sd-one-plus/
- https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/SD%20One%20MF/SDOnePlusReleaseNotes/Version%203.0.9%20-%20005.pdf
- https://contex.com/wp-content/uploads/2018/05/UG_SD_One-plus.pdf
- https://www.manualslib.com/manual/1311035/Contex-Sd-OnePlus.html
- https://contex.com/support/license-and-activation/
- https://contexspareparts.co.uk/contex-sd-one-spare-parts/ e https://contexspareparts.co.uk/product/2853d113-contex-sd-one-24-calibration-sheet/
- https://www.contexparts.com/shop/consumable/calibration-sheets/calibration-sheet-sd-one-36/
- https://contex.com/support/software-iqflex/
- https://contex.com/wp-content/uploads/2018/05/UG13523-1C-IQFLEX.pdf
- https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/IQFLEX/IQ%20Flex%20Calibration.pdf
- Repositório: /home/claude/repo/models/README.md; /home/claude/repo/research/equivalentes-erros/10-firewire-codigo10.md; relatórios 08, 16, 18, 22 e 26 desta pasta
