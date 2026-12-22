# Escala e esquadro antes de refilar a bobina R04

**As quatro réguas podem medir exatamente 1.000 e 500 mm mesmo quando os eixos formam 89,9°.** Nesse exemplo as duas diagonais entre réguas laterais passam a 1.165,390 e 1.163,601 mm. A diferença de 1,789 mm fica invisível a quem mede apenas os comprimentos impressos. Este estudo digital só vale para a página de bobina R04 de 609,6 × 1.145 mm, antes de remover qualquer margem.

![Guia dos oito centros de medição da bobina R04](pontos.svg)

## Medição no papel

1. Espere a impressão estabilizar. Apoie a peça inteira sem tração em superfície plana. Deixe o título CAMP no topo, com a página alta, olhando a face impressa. Verifique se as quatro réguas estão inteiras.
2. Use um instrumento conferido com alcance de pelo menos 1,23 m e resolução adequada. Meça em linha reta do centro da junção em T ao centro da outra. Na junção, o ponto é o encontro entre os eixos do traço longo e da barra curta. As marcas de corte ficam separadas por espaços e não servem como pontos. Não trace linhas no impresso.
3. Meça os 16 pares do [mapa](pontos.svg). Confira leituras repetidas, inclusive invertendo o sentido da medição. Para cada distância, estime um limite conservador para o erro absoluto total em mm, incluindo instrumento, repetibilidade, localização dos dois centros e alinhamento. Somente a resolução do instrumento pode subestimar o erro. Sem uma estimativa defensável, guarde as leituras e não infira a exatidão da impressão.
4. Preencha uma cópia da [ficha CSV](ficha.csv). Use `;` como separador e ponto ou vírgula decimal. Escreva `1000` para mil milímetros. Não misture unidades nem use separadores de milhar. O erro é um número positivo sem sinal, também em mm. Não use os valores de projeto para substituir leituras faltantes. Guarde o papel e o relatório antes de cortar.

| Eixos e pares | Distância nominal |
|---|---:|
| Laterais AD e BC | 1.000 mm |
| Transversais EF e HG | 500 mm |
| AB e DC | 596,7 mm |
| EH e FG | 1.117 mm |
| Diagonais AC e BD | 1.164,496 mm |
| Diagonais EG e FH | 1.223,801 mm |
| Ligações AE, BF, CG e DH | 75,894 mm |

Os dois grupos de réguas formam retângulos diferentes. Não há um retângulo de 500 × 1.000 mm com esses vértices. As casas decimais indicam valores de cálculo. A exatidão física depende da impressão e do instrumento.

## Como usar

O [avaliador](medir.py) usa Python 3.12 e NumPy. Execute a partir desta pasta com a ficha que preencheu.

```sh
python -B medir.py minha_ficha.csv > diagnostico.json
```

A saída traz as diferenças em mm, a lista de pares cujas diferenças excedem os erros informados e, quando o modelo permite, intervalos para a variação percentual de cada eixo e para o ângulo entre direita e baixo. Uma variação positiva significa expansão. Um intervalo que abrange zero não distingue o sinal do desvio naquele eixo. A comparação de ângulo usa 90°.

- **Indistinguível do nominal nos pontos** indica que os erros de medição admitidos podem encobrir desvios. Não há aprovação automática.
- **Desvio compatível com modelo afim** indica que uma única transformação linear dos eixos pode explicar as observações. Verifique a escala nos dois eixos e o esquadro separadamente.
- **Incompatível com modelo afim** pede nova conferência da ficha e dos pontos. Se persistir, procure deformação localizada ou erro de medição subestimado. Um ajuste de escala único pode ser insuficiente.
- **Inconclusivo** indica limites numéricos ou intervalos que permitem uma geometria degenerada.

O código de saída 0 indica que o cálculo retornou intervalos, inclusive para folhas deformadas. O código 1 indica resultado incompatível ou inconclusivo. O código 2 indica falha de entrada. O procedimento não estabelece tolerância do fabricante. Uma inversão sistemática dos nomes, unidade incorreta ou instrumento descalibrado pode gerar um resultado coerente e enganoso.

## Controles e limites

- [Exemplo de 89,9°](exemplo_89_9.csv). Com erro máximo simulado de 0,2 mm por distância e leituras arredondadas a 0,001 mm, o intervalo calculado foi de 89,877554° a 89,922384°. O erro foi escolhido para esta simulação.
- [Exemplo de deslocamento entre réguas](exemplo_deslocamento.csv). Deslocar o conjunto EFGH inteiro 1 mm para a direita preservou os 12 comprimentos dos dois retângulos. As quatro ligações curtas revelaram a inconsistência.
- Uma deformação de 1 mm restrita ao centro manteve todas as medidas externas. Depois da conferência, meça também a régua interna entre 10 e 110, a matriz e as faixas. Inspecione a trama internamente. Nem as medidas externas nem o modelo validam as cores, a qualidade do corte ou o funcionamento do scanner.

### Método reproduzível

A leitura vetorial localizou as oito junções do PDF. Recortes a 508 ppi confirmaram a orientação dos três braços de cada T. Os retângulos têm centros comuns. No quadro ABCD, X assume 6,45 ou 603,15 mm e Y assume 72,5 ou 1.072,5 mm. Em EFGH, X assume 54,8 ou 554,8 mm e Y assume 14 ou 1.131 mm. A origem é o canto superior esquerdo da página.

Para cada par com diferenças nominais de coordenadas x e y, o quadrado da distância prevista é `x² Gxx + y² Gyy + 2xy Gxy`. Os elementos de G representam os produtos escalares dos vetores impressos dos dois eixos unitários. Cada medida com erro máximo fornece dois planos limitantes. O programa cruza as restrições, examina os vértices da região resultante e verifica a positividade da matriz. As escalas vêm das raízes da diagonal. O ângulo usa o arco cosseno de Gxy dividido pelo produto das escalas. Os intervalos de ângulo são conservadores porque combinam extremos que podem não coincidir. O método não calcula probabilidade de aceitação.

Os [resultados](resultados.json) incluem 8.424 cenários de escala, ângulo e erro de leitura. As três grandezas simuladas ficaram dentro dos 25.272 intervalos correspondentes. Em 96 casos de alteração exclusiva do esquadro, as quatro réguas usuais permaneceram dentro dos erros informados em todos. As 16 medições distinguiram 81 desses casos. Os outros 15 ficaram indistinguíveis do nominal. A grade é deliberada e não estima taxas para uma gráfica. A viabilidade dos intervalos coincidiu com a programação linear do SciPy em 300 casos independentes da grade. O programa rejeitou 25 entradas inválidas.

Para reproduzir os ensaios use NumPy, PyMuPDF e SciPy nas versões da R04. Indique o PDF da bobina e uma pasta de saída nova. Os arquivos de exemplos, ficha e resultados coincidiram byte a byte em duas execuções.

```sh
python -B ensaios.py ../../inspecao/CAMP_HD_Ultra_Plotter_24_R04.pdf --saida nova_execucao
```

## Calculadora local

Baixe [CAMP_HD_Ultra_Medicao_R04B.html](CAMP_HD_Ultra_Medicao_R04B.html) e abra no navegador. Preencha as 16 distâncias e os erros antes de cortar a folha. O botão de exemplo troca temporariamente os dados pelos do caso de 89,9°. Use **Retomar minhas leituras** para sair da simulação. O CSV exportado usa o formato de medir.py. O arquivo HTML não envia nem armazena dados. Salve a ficha antes de sair.

Em [1.200 casos](teste_html.json), a calculadora e o programa Python deram o mesmo diagnóstico e a mesma lista de pares afastados do nominal. A diferença máxima entre os extremos numéricos antes da formatação do navegador e os limites arredondados pelo Python foi inferior a 0,000001. O [teste](teste_html.py) confere também dez valores inválidos, a reversão da simulação, a tela de 390 px e a exportação e releitura do CSV. Para repetir, use Playwright com Chromium e execute `python -B teste_html.py --saida nova_verificacao` nesta pasta.
