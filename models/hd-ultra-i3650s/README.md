# Contex HD Ultra i3650s · Full Calibration R08

**[PDF para impressão · R08 com seta central](R08/CAMP_HD_Ultra_Full_Calibration_R08.pdf?raw=true)** · [Verificação da R08](R08/) · [Papel e impressão](R07/IMPRESSAO.md) · [Análise da P8000](R07/p8000/)

Uma cópia de 1.105 × 593 mm em escala de 100%. A mesma folha é lida várias vezes no ciclo completo. A R08 acrescenta a seta no centro da borda de entrada e mantém os alvos da R07. A impressão e o funcionamento no scanner ainda precisam ser validados.

![Prévia da folha R08](R08/CAMP_HD_Ultra_Folha_R08.png)

## Ensaios anteriores e prova de bancada

[Prova gráfica A4](R07/folhas/CAMP_HD_Ultra_Prova_Grafica_A4_R07.pdf?raw=true) · [Folha 1.105 × 593 mm](R07/folhas/CAMP_HD_Ultra_Full_Calibration_R07.pdf?raw=true) · [Bobina de 24″](R07/folhas/CAMP_HD_Ultra_Plotter_24_R07.pdf?raw=true) · [Especificação para o laboratório](R07/IMPRESSAO.md) · [ZIP R07](pacotes/CAMP_HD_Ultra_Validacao_R07.zip?raw=true)

A R07 preserva a referência R220702, o marcador, a geometria das cinco câmeras e a abertura interna da carta. A moldura externa passou de 0,50 a 0,75 mm. Na emulação, a detecção avançou de 28 para 40 acertos em 45 pares. Os 40 cenários reconhecidos completaram a verificação de cor. O ensaio de calibração básica retornou sucesso inclusive num controle com o branco no lugar do preto. A aprovação física depende de medição da impressão e ensaio no equipamento.

Usar o A4 apenas para testar a impressão. O [mapa de medição](R07/medicao/centros.csv) indica os centros de 288 campos e duas faixas no A4 e na folha horizontal. A [ficha de impressão](R07/IMPRESSAO.md), o [mapa](R07/medicao/centros.csv) e o [gerador](R07/medicao/centros.py) são complementos do repositório. A [soma de verificação dos complementos](R07/ADICIONAIS.sha256) é separada para preservar a distribuição da R07.

## Histórico e reprodução

| Revisão | Conteúdo |
|---|---|
| [R08](R08/) | Seta no centro da borda de entrada. Uma folha para impressão |
| [R07](R07/) | [Relatório](R07/CAMP_HD_Ultra_Validacao_R07.pdf), [ciclo básico](R07/basico/CICLO.md), [alinhamento](R07/checagens/alinhar.json), [comparador de medições](R07/medicao/) e ensaios com a arte final |
| [R06](R07/r06/) | Perfis simulados, controle de emendas, cor, relatório e replay |
| [R05](R07/r06/r05/) | WIDEsystem, marcador e referência IT8 |
| [R04B](R04/estresse/) | Inspeção e esquadro |
| [R04](R04/) | Escala de cinzas, bobina, simulação de perfis ICC e processamento gráfico |
| [R03](R03/) · [R02](R02/) · [R01](#arquivo-da-r01) | Evolução da geometria e primeiras provas |

Os [oito pacotes originais](pacotes/) preservam as entregas de R01 a R07, incluindo R04B. A árvore da R07 incorpora a R06 e a R05 nas posições usadas pelos scripts. As ferramentas operam em memória. Os binários da Contex, os arquivos brutos do scanner e o TIFF particular ficam fora da publicação.

## Arquivo da R01

**CAMP · 22 de dezembro de 2026 · Prova experimental em escala real**

[PDF para a gráfica](CAMP_HD_Ultra_Full_Calibration_R01.pdf) · [Prévia SVG](CAMP_HD_Ultra_Full_Calibration_R01.svg) · [Ensaios digitais](testes/resultado.txt) · [Centros para medição](dados/posicoes.csv)

A R01 reconstrói a frente da folha **6779G014** do HD Ultra, família RA67G. O arquivo contém as referências Lab do lote IT8 **R220702** e o marcador da folha **Batch 180119**. O código comercial de reposição listado para o i3650s é **6798G016**, vendido como folha de 42″. A indicação de 42″ na peça também aparece no catálogo do modelo de 36″.

> **Ainda falta a prova física.** Uma impressora pode produzir um marcador legível e cores incorretas. Uma calibração com esse erro pode comprometer a reprodução de todo o acervo. Antes de usar o WIDEsystem, valide o impresso e confirme que consegue recuperar a calibração anterior. Sem uma forma de restauração, limite o ensaio à digitalização comum.

## Impressão e controle

1. Use o **PDF a 100%**, uma página de **1.105 × 593 mm**, sem ajuste, mosaico, expansão sem bordas ou correção fotográfica automática. Imprima em uma peça sobre mídia maior e refile nas dimensões da página. A rotação de 90° só é aceitável se o RIP mantiver a escala em ambos os eixos.
2. A referência física foi descrita em papel fotográfico semibrilho. Use um conjunto de impressora, tinta e papel com perfil ICC medido. Preserve Lab D50 no RIP, faça uma única conversão de cor para a saída e verifique se o papel permite reproduzir o branco. A prévia SVG usa sRGB, com recorte de cores fora da gama.
3. Confira **1.000 mm** entre as marcas **10 e 110** da régua. Confira também **60 × 30 mm** nas bordas externas do marcador e **90 mm** de altura na faixa escura. Verifique as linhas verticais com lupa. Se houver falhas ou uniões, ajuste a impressão. No verso, marque o centro da borda superior a **552,5 mm** de cada lateral. A borda superior é a que fica junto à carta e ao marcador.
4. Após estabilizar a impressão, meça os 288 campos com espectrofotômetro, em Lab D50, observador de 2° e fundo branco, com abertura menor que o campo. Use os [centros em mm](dados/posicoes.csv) a partir do canto superior esquerdo. Meça também as duas faixas em vários pontos ao longo da largura. Registre a variação espacial em separado. Compare cada série com os alvos W e B.
5. Faça uma digitalização comum da prova, sem correção automática. Confira as linhas e a identificação do marcador pelo leitor abaixo. A leitura pelo utilitário é independente do WIDEsystem. Para ensaio posterior no equipamento, consulte o procedimento do fabricante e verifique a orientação da folha. O relato de campo diverge do [manual do HD Ultra, p. 45](https://contex.com/wp-content/uploads/2018/06/UG_HD_Ultra-2.pdf#page=45), que indica face impressa para cima e seta centralizada. Consulte o assistente do equipamento antes de alimentar a folha.

## Como as medidas foram escolhidas

| Elemento | Valor adotado na prova | Evidência e limites |
|---|---|---|
| Formato | 1.105 × 593 mm | RELATO de duas medições físicas, a segunda com 1.104,9 × 593,7 mm. |
| Tamanho do arquivo de referência | 26.322 × 13.992 px a 600 ppi | MEDIDO. A área de digitalização equivale a 1.114,3 × 592,3 mm e inclui sobras. A régua interna serviu para corrigir o passo horizontal. |
| Carta de cor | 22 × 12 campos de 6,5 mm e 24 cinzas | MEDIDO. Posição inicial de A1 em x 51,75 e y 69,75 mm. Fundo, tipografia e traços periféricos aproximados. |
| Marcador | 40 × 20 módulos de 1,5 mm | MEDIDO. Canto superior esquerdo adotado em x 955,5 e y 64,5 mm. |
| Branco W e preto B | y 200,25 e 303,75 mm, altura 90 mm | MEDIDO no centro e arredondado. As duas faixas recebem os valores Lab da legenda como hipótese de reprodução. |
| Trama vertical | y 416,50 mm, altura 25,4 mm | MEDIDO. O ajuste à régua resulta em passo de aproximadamente 0,30483 mm. Adotados 0,3048 mm e 50% de cobertura nominal. |
| Régua | Divisões de 1 mm, números a cada 10 mm | MEDIDO. Marcas longas de 5 mm e curtas de 2 mm. |
| Diagonais | y 465,80 mm, altura 20 mm | MEDIDO. Passo perpendicular de 1,999 mm, adotados 2 mm a 45°. |
| Zigue-zague | y 496,75 mm, células a cada 5 mm | MEDIDO. Três ciclos por coluna, com fase alternada. Espessuras e início de fase estimados. |

Os dados de [medição das fotos](dados/medidas.json) descrevem os enquadramentos, incluindo margens. O [ajuste da régua](dados/regua.csv) usa 110 marcas na vista geral e 16 no detalhe. A dispersão residual do detalhe é de cerca de 0,022 mm. Esse número descreve o ajuste à imagem e não define a tolerância da peça. O desenho retifica a inclinação e arredonda as dimensões. A ordem de precisão do arquivo vetorial supera a das observações.

## Como se identifica esta folha

A [matriz](dados/marcador.txt) tem 267 módulos pretos e 533 brancos. O TIFF e a vista geral resultaram nos mesmos 800 módulos. As duas primeiras e as duas últimas linhas são barras inteiras. As 16 linhas centrais se dividem em metades de 20 bits. Em cada metade, a hipótese de 16 bits de dados e quatro de controle reproduz os [32 campos](dados/campos.csv) com a regra `max(0, quantidade_de_uns - 1)`. O controle não detecta toda alteração possível.

| Campo | Leitura | Rótulo |
|---|---|---|
| Versão | 7 | FATO, confirmado na legenda. |
| Identificador da carta IT8 | R220702 | FATO, oito caracteres à direita incluindo o espaço final. |
| Batch da folha | 180119 | FATO, seis dígitos ASCII à esquerda. |
| Branco W em L*, a*, b* | 95,4 / −0,5 / 2,3 | FATO, uma casa decimal impressa. |
| Preto B em L*, a*, b* | 24,0 / 0,0 / −0,8 | FATO, a legenda preserva o sinal de −0,0. |
| Campo 0x0029 | 41 em decimal | NÃO VERIFICADO, função desconhecida. |

DEDUÇÃO. Para os seis valores Lab, o leitor toma o bit mais alto como sinal, os sete seguintes como parte inteira e o último byte dividido por 255 como fração. O arredondamento coincide com a legenda. A implementação interna do fabricante permanece desconhecida.

As referências são médias do lote de julho de 2022, em papel FUJICOLOR Crystal Archive DP II. O PDF usa os valores da tabela para A1 a L22 e GS0 a GS23. Uma fotografia da carta não fornece essas medições. Não misture o marcador desta folha com tabelas de outros lotes. Para uso colorimétrico de produção, prefira uma folha original com sua tabela correspondente.

## Reprodução e ensaios

Use Python 3.12 no diretório desta pasta. Por padrão os comandos abaixo leem a tabela pública da Contex em memória e conferem seu SHA-256. Para uso local, troque `--baixar` pelo caminho do arquivo `R220702.it8`, conservando os bytes originais.

```sh
python -m pip install -r requirements.txt
python fonte/folha.py --baixar
python testes/verificar.py --baixar
```

A [verificação](testes/verificar.py) confere a página, as 288 amostras, as faixas, a régua e a trama. Também lê o marcador em quatro resoluções, altera um bit como controle negativo e testa o cálculo de diferença de cor com leituras simuladas. Os [resultados](testes/resultado.txt) registram o ensaio digital desta revisão. Nenhum teste gravou parâmetros em um scanner.

Para conferir uma digitalização, recorte apenas o marcador, incluindo as duas barras externas. Alternativamente, indique os limites em pixels com `--roi x0 y0 x1 y1`. A opção `--folha-600` é exclusiva do enquadramento original. O script de metrologia das fotos espera a vista geral de 1.536 × 709 e o detalhe de 709 × 1.536 px nos enquadramentos estudados. As imagens originais permanecem privadas.

```sh
python fonte/ler_folha.py marcador_recortado.tif
python fonte/ler_folha.py referencia.tif --folha-600
python fonte/medir.py geral.webp detalhe.webp medidas_locais
```

Para avaliar a impressão, preencha uma cópia de [medicao_modelo.csv](dados/medicao_modelo.csv) com leituras reais e ponto decimal. O utilitário calcula ΔE76 por campo e separa W e B do resumo da carta. O fabricante não forneceu uma tolerância neste estudo. O relatório quantifica os desvios e não certifica o impresso.

```sh
python fonte/conferir_cor.py R220702.it8 leituras.csv > desvios.csv
```

## Referências públicas

- [Contex · arquivos IT8](https://contex.com/support/it8-data-files/) e [tabela de referência R220702](https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/it8files/R220702.it8)
- [Contex · suporte do HD Ultra](https://contex.com/support/hd-ultra-2/)
- [Optimized Imaging · peças do HD Ultra i3650s](https://optimizedimaging.com/product.php?serial=Contex-HD-Ultra-i3650s-wideformat-scanners)

Estudo independente da CAMP. A prova não tem homologação da Contex. Os arquivos públicos excluem as fotos de referência, o TIFF e dados de identificação da máquina.
