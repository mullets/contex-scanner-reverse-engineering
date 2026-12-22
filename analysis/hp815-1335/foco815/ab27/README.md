# Por que a câmera A avançou em σ de 0,060 mm

No SCANtest 02885, a DLL habilitou **Avançar** quando a medida de foco passou de 0,70. O operador simulado clicou na primeira oportunidade. A DLL não mede o σ da simulação nem procura o máximo de nitidez nesse ponto. Em 100pp e 100pn o quarto quadro da etapa 44 bastou. Na etapa 45 a média cresceu de novo sem nenhum movimento, porque o mesmo sinal atualizou o histórico.

O ensaio isolou a primeira seleção de A em 25 partidas, mantendo a passagem pela R03, guia, R01 e retorno à R03 quando solicitado. Os quatro casos principais reproduziram exatamente os hashes das leituras de A de replica/direto100.csv. Em 24 partidas A chegou a 54 com 0x18A6 e B ainda aguardava ajuste (0x18A7). Ao partir de 0,120 mm, a sequência parou em 13 antes de medir foco. O resultado de A isoladamente não valida o par.

## Por que a posição altera o resultado

Na projeção da R01, o primeiro traço está a cerca de 11,39 mm da borda esquerda. A DLL conta empates como extremos locais, reúne 30 máximos e 30 mínimos e usa o oitavo maior menos o oitavo menor. A varredura de extremos fica em 0x100214B6–0x1002150A, o cálculo do contraste em 0x1002135A–0x10021419 e a seleção dos blocos em 0x10021475–0x100214A0. Os parâmetros padrão 30 e 8 são carregados em 0x10020F32 e 0x10020F4B.

Com σ de 0,060 mm, o bloco que começa a coletar extremos na amostra 923 contém 11 picos brancos de valor 195 em dx de −0,30 mm, seis em zero e um em +0,30 mm. Só na primeira posição o branco entra no oitavo máximo. O contraste do bloco sobe de 83 para 117. O denominador da razão é o maior contraste entre **todos** os blocos. No sentido positivo, o maior veio de outro bloco e foi 84. Esse efeito explica os resultados do modelo com margem uniforme, sujeitos à posição da folha, ruído e impressão reais.

| Condição de A e partida de 0,100 mm | Razão da etapa 15 | Máximos nos quatro primeiros quadros da 44 | Média no quarto quadro | Quadros até avançar | σ final em mm |
|---|---:|---|---:|---:|---:|
| dx +0,30 mm, pp e pn | 20/21 limitada a 0,10 | 32, 46, 63, 84 | 0,787693 | 4 | 0,060 |
| dx −0,30 mm, np e nn | 20/85 | 91, 98, 106, 117 | 0,458054 | 7 | 0,050 |

Inverter só dx reproduz todo o histórico de np. Inverter a posição da outra câmera, mudar só dy de +0,50 para zero ou −0,50 mm, ou mudar a inclinação de +0,60 para zero ou −0,60 mm a 205 mm não alterou a série de pp.

## O que a DLL acumulou

- Em 0x100215E4–0x10021677 a rotina desloca a janela de dez valores. Calcula mínimo/máximo e limita a razão a 0,10 se o máximo for menor que 30. Quando o primeiro elemento após o deslocamento é negativo, inicializa os dez com a nova razão.
- Na etapa 15 o histórico de A começou com dez valores de −0,0001. Cada quadro da etapa 44 atualizou a janela duas vezes antes da comparação da interface. Em pp, os mínimos foram 30, 44, 61 e 82. As médias comparadas foram 0,26750, 0,43880, 0,61246 e 0,78769. Na etapa 45 a média bruta foi 0,96293.
- Em 0x1000F354 a interface limita a leitura a 0,85. Em 0x1000F50C–0x1000F531 compara estritamente com o limiar observado de 0,70. O controlador original da bancada dispara o clique em 0x1000F56E na primeira oportunidade. Os observadores extras apenas leem memória e registradores.
- Ao começar entre 0,060 e 0,090 mm em incrementos de 0,010, a série positiva foi da 17 para a 46 sem chamar a 44. Na partida em 0,070 a janela inicia com 61/63, enquanto uma chegada a 0,070 a partir de 0,100 conserva amostras anteriores. Portanto, chegar à mesma posição não implica ler a mesma média.
- A partir de 0,100, trocar apenas o passo de 0,010 por 0,005 deixou σ em 0,075. Passo 0,012 levou a 0,052. Passos 0,015, 0,020 e 0,025 chegaram ao piso do modelo em 0,050. Esses números são larguras gaussianas simuladas, sem conversão para giros de parafuso. Vale confirmar a transição A–B pelo teste 9 depois do ajuste.

## Conferência e repetição

Execute `python -B conferir.py` nesta pasta para conferir as três tabelas com a biblioteca padrão. O verificador também cruza a primeira seleção com replica/direto100.csv quando disponível. Em passos.csv, a última média de cada série é a de 45 e as anteriores são da 44.

Para repetir as execuções, use a estrutura original da bancada com kit27, re27, serie27, serie9, kit e os insumos privados da versão 02885. Execute na ordem `python -B medir27.py`, `python -B historico.py`, `python -B resumir.py`, `python -B borda.py` e `python -B conferir.py`. O segundo script adiciona observadores de leitura em quatro partidas. O terceiro compara os hashes de aquisição com os casos sem esses observadores. O quarto reconstitui o bloco de borda em Python. As dependências da emulação e os binários proprietários não fazem parte desta pasta. Nenhum comando foi enviado ao equipamento.
