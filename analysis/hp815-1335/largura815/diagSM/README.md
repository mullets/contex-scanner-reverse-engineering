# Janelas de leitura no HP 815mfp

O Scanner Maintenance 02747 usa a largura declarada pelo aparelho para localizar o marcador e a carta IT8. Nos 38 cenários do firmware 1335, essa largura foi **42″**. Para uma folha de 40″ centralizada, mantenha os pedidos do 815 e desconte 25,4 mm de cada coordenada X ao desenhar no papel. O modelo pressupõe um eixo de alimentação comum aos dois formatos.

| Medida horizontal a partir da borda esquerda | 815-03-R24, 42″ | 815-04-R25, 40″ |
|---|---:|---:|
| Início da janela do marcador | 863,60 mm | 838,20 mm |
| Extremos do marcador | 937 a 997 mm | 911,6 a 971,6 mm |
| Início da janela de cor | 83,82 mm | 58,42 mm |
| Extremos da moldura IT8 | 95,42 a 275,42 mm | 70,02 a 250,02 mm |

Medi as formas vetoriais dos dois PDFs em `posicoes.csv`. A posição do marcador vai de 65 a 95 mm de altura nos dois modelos. A moldura vai de 61,5 a 167,1 mm. O SHA-256 da R25 é `d9b5b8085b1d825b9ee18ef2f29c0e79b60133bdc1e76444c956706181a6c422`.

## Origem da largura

- O código do firmware em 0x43A318 produz a página INQUIRY C1. Em 0x43A6B5 usa o campo de perfil em 0x488E4. Nos produtos 38 e 39, com índices de placa de 0 a 18, o campo C1 + 0x1C a + 0x1F foi 00 00 C4 E0, ou 50.400 unidades de 1/1.200″. A coluna C1_42 é o byte no deslocamento hexadecimal 0x42 e indica os 79 bytes do SET WINDOW. C3 + 8 informa 424 ppi. O ensaio executou os seletores e geradores dessas páginas com inicialização parcial, sem ligar um scanner.
- No SM, 0x42D100 lê C1 pelo ponteiro +0x1C8. A rotina 0x42D150 converte para polegadas. O status 0x80 do transporte tem outra função nesse trecho. Quando o byte +1 foi zero, a entrada 0x423A00 devolveu 0x3A00 sem enviar SET WINDOW. Os valores simulados 1 e 18 deram as mesmas janelas. A análise está restrita a esses pedidos.
- Em 0x423AAD a largura menos 8″ determina X do marcador. A execução de 0x423A00 a 0x41E9B5 chegou ao comando SCAN com 200 ppi, 8 bits e janela de 8 × 16″. O trecho 0x423DA3–0x423E3A limita a busca a 1.600 linhas quando a quantidade recebida supera 2.600. Se recebeu 2.600 ou menos, conserva a altura observada. A tabela `corte.csv` inclui os dois lados do limite.
- Na classe 2, 0x4022DE chama 0x4129C0. Esta lê a largura arredondada por 0x430010. Para 42″ escolhe 3,33″, truncado para 3,3″, e envia X igual a 3.960, com janela de 8 × 7″ a 424 ppi e 24 bits. No controle separado, alteramos somente a cópia de C1 em RAM para 48.000. O marcador passou a X 32″ e a cor a 2,6″. Este é um dispositivo hipotético de 40″.
- Em `pedidos.csv`, cada série usa a mesma instância para um marcador e quatro pedidos de cor. O código 0x42EB40 incrementa o contador global 0x464F94 módulo dez. Com contador inicial zero, +0x3C zerado e sem pedidos intermediários, Y foi 1 para o marcador e 1.202 a 1.205 para a cor, em unidades de 1/1.200″. Uma sessão com outros pedidos pode iniciar em outra fase.

O ensaio dos comandos emula o transporte pronto, com status inicial explícito. Encerra cada pedido no SCAN e parte da hipótese de classe 2 e matriz identidade para gerar os quatro pedidos de cor. O reconhecimento abaixo verifica a classe separadamente. A bancada não mede o avanço do papel nem grava correções no equipamento.

## Faixa externa da R25

Na janela do marcador de 1.600 colunas, a R25 centralizada ocupa 1.400. As 200 restantes estão à direita do papel. Testei quatro fundos uniformes nessa faixa, nos níveis 0, 128, 195 e 255. Para cada um, usei intensidade direta e conversão sRGB para luz linear, desfoque gaussiano σ de 0,05 mm e Y de +1/1.200″. As duas curvas são controles geométricos sem o processamento completo de cor do firmware.

O código original do SM identificou a classe 2, versão 2 e IT8DATA.it8 em **8/8** casos da R25 e **2/2** da R24. Ao cobrir o marcador, ambos os controles falharam. O limiar da R25 variou de 108 a 125. Esse ensaio restringe-se à identificação com os quatro fundos definidos. A cor real do suporte, a alimentação e a impressão continuam sem medição física.

## Reprodução

A partir da raiz do pacote, execute `python -B diagSM/conferir.py`. A conferência usa a biblioteca padrão e compara os hashes dos PDFs quando presentes. Para regenerar as tabelas, instale as dependências da bancada, incluindo Unicorn, pefile, NumPy, SciPy e PyMuPDF. Use as pastas irmãs kit, kitSM, alvo e cadeiaSM com os módulos do ensaio. São necessários os insumos privados 1335ff.bin na raiz, SM.exe em kitSM e alvo e it8data.it8 em kitSM. Os executáveis e o arquivo de calibração não acompanham esta pasta.

    python -B diagSM/janela.py
    python -B diagSM/posicoes.py
    python -B diagSM/limite.py
    python -B diagSM/conferir.py
