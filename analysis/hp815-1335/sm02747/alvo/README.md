# Localização e extração da carta IT8 no Scanner Maintenance 02747

A R22 é uma prova digital para o modelo de 42 polegadas. Na janela de classe 2 da simulação, o Scanner Maintenance encontrou os quatro cantos e as quatro marcas internas e extraiu 312 médias em sete resoluções. A R20 e a R21 pararam antes da primeira medição. A R22 preserva o marcador da R21, as faixas de alinhamento e as 288 cores digitais da R20.

**Limite de uso**. O ensaio verifica a geometria e a leitura de pixels. Uma reprodução impressa da carta da Agfa precisa de medição colorimétrica própria. Não gravar uma matriz de cor no aparelho com base nesta prova. Para demonstrar a diferença, ocultamos os 264 campos internos com um cinza constante. A extração retornou sucesso mesmo com erro de até 155 níveis. Uma página branca sem a moldura falhou nas três tentativas de controle.

## Janela obtida no código original

O ensaio usa a imagem do SM.exe com SHA-256 ec2e487179c9e592dfaed2f1ea43a05435c10a98427e341ca487f34bac520b70. A seção de código fica protegida contra escrita e é conferida no fim de cada execução. O intervalo 0x465000–0x465FFF permanece zerado no carregamento. Os recursos começam em 0x466000.

O script smalvo.py emula três segmentos de aquisição com geração 6, duas câmeras, índice A igual a zero e largura de leitura configurada em unidades de 1/1200 de polegada. O teste separado do marcador fundamenta a escolha da classe 2.

- Em 0x43FE2F–0x43FE4D o assistente define o campo +0x508, também acessado pelo objeto da imagem em +0x4A8.
- Em 0x402264–0x402339 a chamada a 0x4055D0 calcula o centro da câmera. No ramo de classe 2, 0x4129C0 seleciona o deslocamento pela largura arredondada informada pelo dispositivo. Para 42 polegadas ela fornece 3,33 polegadas. Para 36 polegadas, 0,67.
- Em 0x4025AB–0x4027CB o programa trunca X a décimos de polegada e converte as quatro medidas para unidades do scanner. Em 0x402979–0x402994 ele chama 0x42EB40 e grava o retângulo. A tabela janelas.csv permite conferir os controles. Na classe 2 de 42 polegadas o resultado foi X 3960, Y 1200, largura 9600 e altura 8400. A classe 1 no mesmo aparelho seleciona X 7800. O indicador +0x3C zerado acrescenta uma unidade a Y na primeira execução. Também testamos esse deslocamento.

Assim, usamos uma janela de 203,2 × 177,8 mm iniciada em X 83,82 mm e Y 25,4 mm. A correspondência entre o zero do scanner e a borda esquerda do PDF é uma hipótese de alimentação centralizada, sem deslocamento do papel. Não medimos o transporte nem capturamos tráfego FireWire. A configuração de 36 polegadas selecionaria X 15,24 mm. A R22 se destina à largura de 42 polegadas. O ensaio também testou a R20 com uma janela favorável iniciada em X 30,48 mm, contendo toda a carta. Essa tentativa falhou nas sete resoluções.

## Geometria e algoritmo

A rotina 0x4101F0 procura uma transição do fundo cinza para a moldura escura, partindo do meio da altura da janela. Em 0x4117E0 o programa compara os lados com 6 e 3,8 polegadas. A mensagem de diagnóstico arredonda a altura para 4, mas o valor binário em 0x455D68 é 3,8. A moldura da R20 mede 166,5 × 91,5 mm e fica abaixo dos 96,52 mm mínimos de altura. Além disso, sua borda esquerda fica fora da janela nominal. A falha efetivamente registrada foi FindDarkUp, antes da verificação final das dimensões.

Na R22 a moldura de 180 × 105,6 mm começa em X 95,42 mm e Y 61,5 mm da folha. Os passos de 7,5 mm em X e 6,6 mm em Y acomodam os 22 × 12 campos de cor e os 24 cinzas. A rotina 0x410AA0 procura quatro marcas claras internas. A rotina 0x411390 usa distâncias de 23 passos horizontais e 13 verticais para formar a grade. O novo desenho usa cinza de fundo e marcas de 92% em DeviceGray. A seleção em 0x411DD0 exclui pixels com algum canal 255 na estimativa inicial do máximo.

Cada execução passa pelo construtor 0x410110 e entra em 0x440C79 com a imagem RGB já rasterizada. O próprio assistente chama 0x4101E0 e escolhe os pontos. Não são fornecidas coordenadas dos campos. Em 0x411EB0 o programa calcula 264 médias de cor nas linhas 1–12 e colunas 1–22, além de 24 cinzas medidos duas vezes nas linhas 14 e 15, colunas 0–23. São 288 campos distintos. As chamadas 0x412021 e 0x41214D usam 0x425CF0 para obter as médias RGB. Cada resultado foi conferido por nova média do retângulo inclusivo correspondente sobre a imagem fornecida. O maior erro nessa conferência ficou abaixo de 0,000001 nível. O registro medidas.csv conserva os retângulos do caso nominal de 200 dpi e seus desvios.

A saída 0x440D54 representa conclusão da cópia dos 16 × 24 × 3 valores double para o buffer do assistente. A saída 0x440DD6 registra falha de localização. A matriz extraída é comparada byte a byte com a cópia. O ensaio substitui alocação, conversão de ponto flutuante para inteiro, formatação de diagnóstico e acesso a arquivos de log. Ele preserva as decisões sobre os cantos e as amostras. A leitura física e as etapas posteriores de ajuste e gravação ficam fora dessa execução.

## Resultados

A tabela agrupa os 100 casos de extracao.csv. As resoluções nominais foram 100, 150, 200, 300, 400, 421 e 600 dpi. As perturbações foram aplicadas individualmente a 100, 200 e 421 dpi. A coluna de extração conta o retorno do programa após a cópia. O erro máximo por canal compara as médias aos componentes digitais do PDF original, em escala 0 a 255. O limite de um nível é uma conferência de rasterização adotada na bancada.

| Entrada | Extrações concluídas |
|---|---:|
| R20 nominal e com janela contendo a carta inteira | 0/14 |
| R21 nominal | 0/7 |
| R22 nominal, com os 312 valores a menos de um nível por canal | 7/7 |
| R22 com ângulo de ±0,15° ou ±0,4° | 12/12 |
| R22 com desfoque gaussiano de 0,05 a 0,30 mm | 12/12 |
| R22 com ruído gaussiano de 3, 6 ou 9 níveis | 9/9 |
| R22 na faixa 25–220 ou 40–230 | 6/6 |
| R22 na faixa 60–190 | 0/3 |
| R22 com X ±5 mm, Y ±10 mm ou Y +1/1200 pol | 15/15 |
| R22 com X ±12 mm ou janela de classe 1 | 0/9 |
| Branco | 0/3 |
| Controle sem os campos coloridos, com moldura e marcas | 3/3 |

O desfoque de 0,30 mm chegou a alterar um canal em 10,37 níveis. O reconhecimento geométrico persistiu. A faixa de intensidade comprimida para 60–190 falhou na localização.

### Após a regulagem simulada

Em mecanica_alvo.csv os quatro pares da série de ajuste fino do teste 27 correspondem a duas geometrias distintas da câmera A. A simulação transporta os deslocamentos de A em milímetros, (+0,1 e +0,4) ou (−0,2 e −0,3), com desfoque de 0,05 mm, sem giro residual e com ampliação 1. As duas geometrias foram aplicadas a 200 e 421 dpi nas faixas 0–255 e 45–195. A R22 completou 8 de 8 extrações, com erro por canal inferior a 1,06 nível frente ao RGB reescalado. A R20 falhou nas oito. São cenários de bancada, sem tolerâncias físicas aferidas.

## Reprodução

Executar nesta pasta. A conferência dos CSVs dispensa os insumos privados.

    python verificar.py

Para repetir os ensaios, usar Python 3.12 com PyMuPDF 1.26.6, NumPy 2.3.5, SciPy 1.17.0 e Unicorn 2.1.4. Colocar uma cópia privada do SM.exe extraído conforme o roteiro de serieSM junto de smalvo.py, a R20 no diretório pai e o PDF da R21 na pasta irmã limiar. A simulação mecânica lê o arquivo evidencia.json.gz.b64 da pasta irmã serie27. Em uma cópia de trabalho, executar os comandos seguintes.

    python gerar_r22.py
    python leituras.py
    python mecanica_alvo.py
    python verificar.py

O primeiro comando gera CAMP_HP815_4200_Contex_R22.pdf. O segundo grava a matriz de trabalho privada R22.npy de 200 dpi e os CSVs. Nenhum original HP é distribuído.
