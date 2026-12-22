# Domínio de sinal no SM 02747

**O cálculo de cor trata os valores dos patches como proporcionais à luz.** Para simular o PDF digital da R24, a conversão inversa de sRGB chegou mais perto da referência Agfa que uma potência 2,2 ou a aplicação direta dos códigos RGB. Isso indica como interpretar o desenho digital. A curva efetiva do papel, da iluminação, do sensor e do processamento anterior à leitura da grade continua por medir. Não aplique esta conversão ao PDF para impressão com base neste ensaio.

## Ensaio de linearidade

A bancada executou 40AE10 em cada modo com três grupos de 108 trios RGB, totalizando 648 avaliações. Cada modo incluiu a escala neutra de 0 a 255, os três canais isolados em 255 e 128 e 62 misturas adicionais. Os ganchos de observação leram o RGB em 4492D0, as primárias e o ganho em 448890, o XYZ e o branco em 449650 e o Lab calculado em 449550. Os registros estão em rampa.csv e rampa.json.

| Medida | Modo 1 | Modo 2 |
|---|---:|---:|
| Y de 128 dividido por Y de 255 | 0,501961 | 0,501961 |
| Erro máximo na rampa contra a reta Y/Y255 = código/255 | 1,11 × 10⁻¹⁶ | 1,11 × 10⁻¹⁶ |
| Erro quadrático médio em raiz contra a inversa de sRGB | 0,208019 | 0,208019 |

Na mesma entrada 128, a inversa sRGB daria 0,215861 e a potência 2,2 daria 0,219520. A comparação foi feita antes do cálculo de diferença de cor. O resultado independe do limite de ALE.

## Fórmula verificada

O SM lê os valores da grade de 16 × 24 × 3 em O + A628. A seleção em 40A580 e 40A2D0 conserva as colunas 1, 2, 3, 5, 6, 7, 9, 10 e 11 das linhas A até L. O conjunto enviado ao cálculo de cor em 40A690 e 40A750 contém 108 elementos. As escalas de cinza são armazenadas também, mas estão fora desses 108 elementos.

A rotina 40B240 armazena 100 × W / 255². Em 449347 ou 44935F o multiplicador de 0,01 resulta em W / 65025. Os valores padrão de W são 214 e 232. Para RGB de entrada em unidades de 0 a 255, o XYZ observado é **M × RGB × W / 65025**, com RGB como vetor coluna. M representa a matriz de primárias selecionada na previsão. A matriz de correção calculada para o scanner é um objeto distinto. As sondas de verificação não pressupõem que uma segunda aquisição física tenha conservado os códigos da primeira.

| Bloco e modo | Seletor observado | Matriz de primárias | W |
|---|---|---|---:|
| Cálculo 40A980, NTSC | 0x0F | 0x4577B0 | 214 |
| Cálculo 40A980, sRGB | 0x19 | 0x4577F8 | 232 |
| Verificação 40AE10, NTSC | 0x0F | 0x4577B0 | 214 |
| Verificação 40AE10, sRGB | 0x0F | 0x4577B0 | 232 |

A diferença entre as duas linhas do modo sRGB é reproduzível com um só objeto, na ordem cálculo 1, cálculo 2, verificação 1, verificação 2. Em 40AC51 o cálculo do segundo modo grava 1 em O + CA34. Na verificação, 40AFF9 grava zero nesse campo. A seleção de 409D37 leva a tabelas distintas, mantendo a escala do segundo modo em 40B0D5. O registro sequencia.json usa a mesma grade da R24 nas quatro chamadas para isolar esse efeito.

Para calcular Lab, 449650 divide XYZ por [0,9642, 1, 0,8249]. Para cada componente normalizada t, usa f(t) = ∛t acima de 0,008856 e f(t) = 7,7867 × t + 16/116 abaixo ou no limiar. Com esses valores, L = 116 fY − 16, a = 500 (fX − fY) e b = 200 (fY − fZ). O maior erro entre a previsão independente e os valores x86 foi de 2,23 × 10⁻¹⁶ em XYZ ou menor e de 5,69 × 10⁻¹⁴ em Lab ou menor. Durante a otimização as chamadas de potência em 44B9E0 e 44BB30 também usaram 1/3 e 2/3 em cálculos ligados ao espaço Lab. A bancada modela a função matemática externa _CIpow pela potência de dupla precisão e observa os operandos solicitados pelo código original.

## O que a R24 representa

Em referencia.py comparamos as 108 amostras da grade nominal a 200 ppi com os XYZ originais divididos por 100. A ordem dos dados da Agfa foi conferida contra os registros efetivamente carregados pelo programa. Para essa comparação de codificação do arquivo, aplicamos a matriz de primárias 0x4577F8 com branco unitário aos códigos de 0 a 1. Ela é distinta da verificação posterior do scanner, que usa o ganho W. A última coluna admite um único fator escalar de mínimos quadrados, igual para todos os campos e canais.

| Interpretação dos códigos do PDF | Raiz do erro quadrático médio em Y | Em XYZ | Em XYZ com ganho ajustado |
|---|---:|---:|---:|
| Direta | 0,225014 | 0,208993 | 0,062530 |
| Potência 2,2 | 0,004028 | 0,003900 | 0,003098 |
| Inversa sRGB | 0,002205 | 0,002281 | 0,001738 |

A inversa sRGB foi definida no ensaio por v/12,92 até 0,04045 e por ((v + 0,055)/1,055) elevado a 2,4 acima disso. O desvio do RGB direto persiste mesmo removendo um fator de escala. O arquivo referencia.csv contém os números completos. Uma impressão precisa de medição independente para testar se a combinação real reproduz esses valores.

## Reprodução

Use cópias locais de SM.exe 02747 e it8data.it8 nesta pasta. Os hashes são verificados pelo adaptador de cadeiaSM/smcore.py. O arquivo ../alvo/R24.npy pode ser gerado por grade.py em alvo a 200 ppi. Seu SHA-256 é 86e55b492187b7401c74e67a656f972731b9eb95ad42359e41bf225c59a518f0. A execução requer NumPy, pefile e Unicorn. Os dados salvos podem ser conferidos só com Python.

    python dominio.py
    python dominio.py --sequencia
    python referencia.py
    python verificar.py

A emulação protege e confere a seção de código. O adaptador modela serviços externos, leitura do IT8 e operações de biblioteca. Esta etapa trabalha sobre valores de amostras em memória e exclui a aquisição física, o firmware e a gravação no aparelho.
