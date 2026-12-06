# 52 — Lotes de folha de calibração e arquivos .it8 da Contex

Pesquisa feita em 6/dez/2026. Só leitura. Não repete o relatório 17, que já achou a página da Contex e o número da folha do HD Ultra (6798G016 / 6779G014).

## Resumo

1. A lista oficial é pública e grátis: duas páginas da Contex, com cerca de 190 arquivos .it8, do mais antigo (1999) ao R261104 (nov/2026).
2. Cada .it8 descreve só o **alvo de cor IT8.7/2 de 5x7"** (288 quadradinhos) que vem colado na folha. Ele não descreve o scanner nem o número de série.
3. O alvo é comprado de terceiros: lotes "c/C…xx" são alvos **Agfa** (1999–2009); lotes "R + 6 dígitos" são alvos **Wolf Faust** (Alemanha) em papel Kodak.
4. Folha emprestada de outro HD Ultra "i" serve, desde que se use o .it8 do lote **dela**. Folha de outro modelo Contex (ex.: do 815mfp/Tx) **não** serve, porque o desenho da folha é outro.
5. O instalador do Scanner Maintenance que a CAMP já tem (/home/claude/fw) traz 37 .it8 dentro; lotes mais novos que 2005 têm de ser baixados.

## Achados

### 1. Onde está a lista

- **FATO.** Página 1 (de nov/2009 até hoje): https://contex.com/support/it8-data-files/ . Página 2 (antes de nov/2009): https://contex.com/support/it8-data-files-page-2/ . A página 1 foi atualizada em 25/nov/2026; o arquivo mais novo é R261104 (nov/2026).
- **FATO.** Os arquivos ficam num servidor da Amazon com endereço fixo: `https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/it8files/<LOTE>.it8` (visto nos links da página 2; baixei R170829, c90317xx e CD1201XX por esse caminho).
- **FATO.** A Contex manda copiar o arquivo para `C:\Program Files (x86)\Contex\WIDEsystem\IT8`. Ela diz que a folha "is marked with its production batch number" (vem marcada com o número do lote) e que o nome do arquivo é o próprio lote.
- **FATO.** Também estão na lista os arquivos originais que vinham no CD junto com a folha, para voltar ao ponto de partida.

### 2. O que tem dentro de um .it8 (aberto por mim)

- **FATO.** Os três arquivos abertos são texto puro no padrão **IT8.7/2**, com 288 medições cada (linhas A–L, colunas 1–22, mais a escala de cinza GS0–GS23), em valores XYZ e L\*a\*b\*.
- **FATO.** `R170829.it8`: cabeçalho "Wolf Faust - OEM", papel "Kodak Professional Endura Premier", produção 2017:08, "Batch Average Data" (média do lote).
- **FATO.** `c90317xx.it8` (1999) e `CD1201XX.it8` (produção 2003): cabeçalho "Agfa IT8", fabricante Agfa, gerado pelo FotoTune.
- **FATO.** O próprio Wolf Faust publica os arquivos de lote dos alvos que vende, com o mesmo padrão de nome (R = reflexivo, + ano/mês/dia). Dois nomes aparecem nas duas listas: R190114 e R210101. http://www.colorreference.de/targets/index.html
- **DEDUÇÃO.** A folha Contex é uma folha longa com marcas de alinhamento de câmera, faixas de cinza e um bloco legível por máquina, **mais** um alvo IT8 comum colado. O .it8 só corrige a cor desse alvo. Por isso o mesmo arquivo serve para qualquer folha que tenha um alvo daquele lote, em qualquer scanner que use aquela folha.
- **DEDUÇÃO.** Os tamanhos diferentes na lista (15, 20 e 25 KB) vêm só da formatação (tabulação ou espaços, cabeçalho maior), não de alvos diferentes: os três que abri têm o mesmo número de quadradinhos.
- **NÃO VERIFICADO.** Se o arquivo público do Wolf Faust com o mesmo nome dá o mesmo resultado que o da Contex. O da Contex diz "OEM" e "média do lote"; pode ter sido medido à parte. Usar sempre o da Contex primeiro.

### 3. Como achar o lote na folha

- **FATO.** Os formatos de lote que existem na lista são: `R` + 6 dígitos (ex.: R170829, de 2005 em diante); `c9`/`ca` + 4 dígitos + `xx` (ex.: c90317xx); `CC`/`CD`/`CE`/`CB` + 4 dígitos + `XX` (ex.: CD1201XX); e alguns soltos (C40209xx, 90317, 170828, 120702, it8data).
- **FATO.** O Open.NEXT cita a folha 6779G014 com "Charge R170829" ("Charge" é "lote" em alemão, a língua do Wolf Faust). https://github.com/Axotopia/contex_scanner_open
- **NÃO VERIFICADO.** Em que ponto exato da folha o lote está impresso. A Contex não diz. **DEDUÇÃO:** procurar perto do alvo colorido (quadradinhos coloridos com a escala de cinza embaixo), na legenda do alvo, onde os alvos Wolf Faust costumam trazer o código. Conferir também o envelope e o CD que vieram com a folha.
- **Regra prática:** o código certo é o que bate com um dos formatos acima. Não confundir com o número de peça (6779G014, 6779D126 etc.).

### 4. O que a CAMP já tem no computador

- **FATO (arquivo do fabricante, não publicar).** O instalador `ScannerMaintenance21-3185.exe` (em /home/claude/fw/in_sm; extraído em x_sm) traz uma pasta "IT8 files" com 37 arquivos: C40209xx, CB0801XX, os CC/CD/CE…XX, R050601 e R050602. Lista lida em `x_sm/Data1.hdr`. Traz também uma figura `IT8sheet.bmp`.
- **FATO (mesmo pacote, ReadMe.htm).** O Scanner Maintenance diz que a folha "contains an IT8 color chart and camera alignment markings" (tem um alvo IT8 e marcas de alinhamento das câmeras). Ele pede o "IT8 reference file" num diálogo com botão Browse, apaga o arquivo se for inválido, e tem uma função que diz se a folha está gasta e precisa ser trocada.
- **FATO (firmware 6G_1094, strings).** O firmware do 815mfp usa o branco do alvo IT8 para acertar o ponto branco de cada câmera, e tem o erro "40-139: An IT8 white patch was 0". Ver `analysis/pt-BR-raw/erros.md`, linha 161.
- **DEDUÇÃO.** A folha do 815mfp (6779D126, família Tx) usa o mesmo esquema. Pela descrição no Reddit ("alvo IT8 Agfa"), o lote dela deve ser um dos códigos Agfa (c9…/ca…/CC/CD/CE…). Se a CAMP achar essa folha, o .it8 provavelmente já está no instalador acima.
- **NÃO VERIFICADO.** Se o software do painel HP do 815mfp deixa escolher o .it8 ou usa um fixo.

### 5. Folha emprestada de outro scanner serve?

- **Outro HD Ultra "i" (folha 6779G014 / caixa 6798G016):** **sim** (DEDUÇÃO forte). O .it8 é do lote do alvo, não do scanner. Baixar o .it8 com o lote da folha emprestada e escolher esse arquivo na calibração.
- **Folha de outro modelo Contex no HD Ultra (ex.: 6779D126 do 815mfp, 2852D112 do IQ Quattro):** **não**. O alvo IT8 até pode ser parecido, mas as marcas de alinhamento, o tamanho e o bloco legível são de outro desenho. O manual do HD Ultra tem a mensagem "The calibration sheet was not recognized as the right sheet" (ver relatório 17).
- **Folha certa com .it8 errado (de outro lote):** o scanner calibra, mas a cor fica um pouco desviada. A Contex diz que lotes diferentes têm valores diferentes. Para acervo, evitar. **DEDUÇÃO:** como último recurso, usar o .it8 de lote mais próximo na data é melhor do que nenhum, mas registrar isso no relatório de digitalização.

## O que isso muda para a CAMP

1. **Antes de pedir folha emprestada**, pedir ao dono uma foto nítida do código do lote (perto do alvo colorido) e conferir se o arquivo existe na lista da Contex. Se não existir, a folha serve para alinhar câmeras, mas não para cor confiável.
2. **Baixar o .it8 antes do dia da calibração** e levar num pendrive. Copiar para `...\Contex\WIDEsystem\IT8` no PC do HD Ultra.
3. **Guardar uma cópia local da lista inteira** de arquivos .it8 (são uns 190 arquivos pequenos) no QNAP, com a data do download. Assim a CAMP não depende do site da Contex no futuro. Uso interno; não republicar.
4. **Procurar na CAMP folhas antigas** de qualquer Contex. Mesmo que não sirvam no HD Ultra, anotar número de peça e lote: a do 815mfp (6779D126) e a do Hawk-Eye (6799D171, segundo o relatório 17) têm uso próprio.
5. **No relatório técnico de cada digitalização**, registrar: modelo do scanner, número de peça da folha, lote e nome do .it8 usado. Isso é boa prática de acervo e custa nada.
6. **Para o Open.NEXT** (tema 50/51): ele aceita alvos IT8 avulsos. Um alvo Wolf Faust de 5x7" com arquivo de lote é o mesmo tipo de alvo que vem na folha Contex. **IDEIA**, primeiro teste barato: comparar, no Open.NEXT, a cor de uma digitalização calibrada com a folha oficial e com um alvo IT8 avulso do mesmo fabricante.

## Fontes

- Contex — arquivos IT8, página 1: https://contex.com/support/it8-data-files/
- Contex — arquivos IT8, página 2 (antes de nov/2009): https://contex.com/support/it8-data-files-page-2/
- Arquivos abertos: `.../it8files/R170829.it8`, `.../it8files/c90317xx.it8`, `.../it8files/CD1201XX.it8` em https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/it8files/
- Wolf Faust — alvos IT8 e arquivos de lote: http://www.colorreference.de/targets/index.html
- Open.NEXT (GitHub): https://github.com/Axotopia/contex_scanner_open
- Local, não publicar: /home/claude/fw/x_sm/Data1.hdr e /home/claude/fw/x_sm/ReadMe.htm (Scanner Maintenance 2.1); /home/claude/fw/out/fir_strings.txt (firmware 6G)
- Repositório: `analysis/pt-BR-raw/erros.md` (linha 161); relatório 17 desta pasta
