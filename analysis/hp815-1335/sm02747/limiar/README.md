# Reconhecimento do marcador V2 no HP 815mfp

O Scanner Maintenance 1.1, build 02747, da imagem HP V8.0 usa **dois limiares**. O primeiro localiza o marcador. O segundo separa os bits. O número 02885 corresponde ao SCANtest. Esta série de 1.452 execuções x86 inclui 484 por revisão, com repetições de controle. O resultado se limita ao extrator do marcador até 0x424111, antes das conversões de cor. A captura foi simulada. A impressão, a óptica real, o fluxo completo do programa e a gravação no equipamento ficam fora deste ensaio.

## O que mudou na R21 e na R22

O PDF R20 pinta cada um dos 204 quadrados de tinta em uma operação independente. O antialiasing de PyMuPDF em 200 ppi produz linhas mais claras em algumas junções. A R21 mantém todos os quadrados nas mesmas posições, com lado de 1,5 mm e o mesmo preto K100. O gerador usa um único preenchimento vetorial e atualiza as três etiquetas de revisão e o título. A R22 preserva o marcador da R21. Na janela de 1.600 × 1.600 pixels, as diferenças entre R21 e R22 afetam 514 pixels de texto e nenhum dentro da região do marcador, x de 560 a 1069 e y de 500 a 759. As 484 decisões de identificação coincidiram. O limiar adaptativo divergiu uma vez, de 126 para 125, com preto 109 e fundo 255. Ambas falharam nesse caso.

Valores de 8 bits na janela superior direita da imagem digital, com 0 representando preto e 255 branco, renderização direta em 200 ppi.

| Ensaio | R20 | R21 e R22 |
|---|---:|---:|
| Nominal, preto 32 e fundo 255, T = 125 | V2 | V2 |
| Compressão anterior, piso de 60 + 0,52 × I, T = 94 | Falha nas barras | V2 |
| Menor T para o par de segmentos na compressão anterior | 104 | 76 |
| Maior nível de preto observado com V2 e fundo 255 | 83 | 99 |
| Maior nível de preto observado com V2 e fundo 192 | 62 | 93 |
| Menor fundo observado com V2 e preto 32 | 100 | 100 |
| Compressão após ruído de σ = 9 ou inclinação de 0,4°, separadamente | Falha | V2 |
| Compressão após desfoque de σ = 2 px | Falha | Falha |

Para testar os níveis preto e branco de forma independente, a curva linear mapeia 32 para o preto escolhido e 255 para o branco, arredondando ao inteiro mais próximo. Foram testados preto 0 a 133 em passos de um, fundo 52 a 119 em passos de um e 120 a 255 em passos de cinco. A grade conjunta tem cinco fundos e amostras mais densas perto das transições. Os limites observados são particulares a essa simulação e às entradas do extrator. Não equivalem a instruções de densidade para a gráfica.

## Decisões x86 verificadas

1. Em 0x424EC0 a 0x424F01, o programa soma os níveis dos pixels da janela, faz divisão inteira pela quantidade de pixels, divide por dois e armazena T em objeto + 0x1678. Em 0x423E7F, T igual a zero encerra a busca.
2. As duas chamadas de 0x426410, em 0x423ECE e 0x423F15, procuram segmentos horizontais de 100 pixels com inícios separados por 20 pixels a 200 ppi. As linhas podem ser distintas. Em 0x4264A6 a 0x4264AA cada pixel precisa ser menor ou igual a T. A coluna dupla_min mede o menor T possível para essa condição, combinando o menor máximo por segmento e o pior dos dois segmentos. A previsão independente coincidiu com a execução x86 em todos os casos, incluindo a rejeição especial de T zero.
3. Para a espessura, a rotina de 0x426500 exige início estritamente abaixo de T em 0x42658A e término acima de T em 0x42659A. A largura interpolada deve superar 20 pixels em 0x423F86 a 0x423F92. Por exemplo, a R22 com preto 94 e fundo 192 obtém T = 94 e passa nas janelas, mas não inicia a medição de espessura.
4. A busca dos quatro cantos em 0x424C00 chama 0x426680, 0x426770, 0x426860 e 0x426950. O primeiro canto exige cinco pixels estritamente abaixo de T. A entrada comprimida da R22 com desfoque de σ = 2 px alcançou o primeiro canto e falhou no segundo.
5. O construtor em 0x40C373 inicializa o corte dos dados em 100 no campo +0xD24 do subobjeto. A rotina 0x424990 amostra os 40 × 20 módulos. Em 0x40C651, 0x40C68D e 0x40C6BC, um módulo com valor inteiro **menor que 100** entra como bit escuro. Na R22 com fundo 255, a mudança do preto de 99 para 100 altera a contagem de 204 para zero módulos escuros. Com preto 32, baixar o fundo de 100 para 99 eleva essa contagem de 204 para 800.
6. O indicador V2 exige conjuntamente 0x424111, versão 2, arquivo IT8DATA.it8, quatro indicadores 1111, Lab do branco (95, 0, 0) e do preto (21, 0, 0). São os dados codificados nesta prova. O retorno 0x424111 isolado não comprova identificação. Ao apagar o conteúdo interno e manter as barras, o extrator alcança esse ponto, porém retorna versão 4 e 0000. Na R22 com fundo 99 e preto 32, os quatro indicadores são 1111, embora a versão e os valores Lab estejam incorretos. O programa também rejeitou janelas uniformemente brancas, zeradas e sem o marcador.

## Sensibilidade à rasterização e ao desfoque

O arquivo reamostrar.csv inclui rasterizações em 200, 600 e 1.200 ppi. As duas últimas usam média por blocos de 3 × 3 e 6 × 6 até 200 ppi. Em seguida são aplicados desfoques gaussianos de σ entre zero e 3 pixels em passos de 0,25, com cálculo em ponto flutuante e arredondamento. A série limiar.csv conserva o filtro direto de 8 bits para o caso anterior_blur. O teste em 600 ou 1.200 ppi não simula tinta, trama, papel ou o sensor.

Com contraste comprimido e sem desfoque adicional, a R20 passa após redução de 600 e 1.200 ppi. O mínimo das janelas cai de 104 para 86 e 81, respectivamente. A R22 passa nas três rasterizações, com mínimo 76. Portanto, a falha da R20 na renderização direta não justifica descartar uma cópia já impressa. Na R22 com contraste comprimido, as três séries passaram até σ = 1,5 px e falharam em σ = 1,75 px. Sem compressão, as três passaram até pelo menos σ = 2,5 px. A leitura física permanece pendente.

## Repetição

O verificador usa apenas a biblioteca padrão de Python e os dois CSV. Execute na pasta limiar.

    python verificar.py

Para regenerar, use Python 3.12, PyMuPDF 1.26.6, NumPy 2.3.5, SciPy 1.17.0 e Unicorn 2.1.4. Coloque a R20 no diretório pai e a cópia particular do SM.exe original na pasta limiar. O código confere os hashes dos insumos. O gerador de R22 fica na pasta alvo. As cópias dos binários e da referência IT8 não acompanham estes scripts.

    python gerar_r21.py
    (cd ../alvo && python gerar_r22.py)
    python limiar.py
    python reamostrar.py
    python verificar.py

A emulação executa o construtor em 0x40C370 e a identificação a partir de 0x423DA3. O programa recebe uma janela sintética de aquisição, sem coordenadas dos cantos. Os bytes do executável são mapeados até o deslocamento 0x65000, exclusivo. O intervalo 0x465000 a 0x465FFF começa zerado e é conferido em cada ensaio. O código original é protegido contra escrita e comparado ao arquivo. Há substitutos para registro, formatação, liberação do buffer e conversão de ponto flutuante do runtime. Nenhum deles determina o limiar, a localização, os bits ou o resultado. A execução para ao atingir 0x424111 ou a saída 0x424877. Estes resultados não autorizam gravar uma calibração de cor a partir da prova impressa.
