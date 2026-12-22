# Teste 9 do SCANtest 02885 · Como a DLL calcula AB

**Nos casos pp e pn da série 100, a DLL leu 84 níveis de contraste no fim da câmera A e 105 no início da B. A razão 84/105 deu 0,8000 e recebeu OK.** A indicação AB compara os contrastes nas extremidades. A posição da emenda precisa ser avaliada em outra etapa.

## Por que deu 0,8000

Na simulação da 815-02-R01 mantivemos as geometrias finais de `replica/direto100.json`. A tinha desfoque σ de 0,060 mm, B de 0,050 mm. Em um controle separado, zerar somente a inclinação residual de A preservou todos os bytes das linhas examinadas. Alterar somente o desfoque de A mudou os picos e vales do último bloco e, às vezes, a posição do próprio bloco.

| σ de A em mm | Pico − vale em A | Pico − vale em B | AB sem histórico anterior | Mensagem |
|---:|---:|---:|---:|---|
| 0,050 | 173 − 67 = 106 | 172 − 67 = 105 | 0,990566 | OK |
| 0,059 | 163 − 77 = 86 | 172 − 67 = 105 | 0,819048 | OK |
| 0,060 | 162 − 78 = 84 | 172 − 67 = 105 | 0,800000 | OK |
| 0,061 | 161 − 80 = 81 | 172 − 67 = 105 | 0,771429 | Failed |

Os índices em `janelas.csv` começam em zero no vetor concatenado de 21.360 amostras. As colunas de fim excluem o próprio índice. Em 0,060 mm, o bloco útil de A avalia centros de 9.168 a 9.313, inclusive. O primeiro bloco útil de B avalia de 11.643 a 11.778 em pp e a 11.780 em pn. Para obter os índices locais de B, subtraia 10.680. Há 137 blocos completos, com 57 válidos em A e 60 em B. Na projeção de 0,061 mm, o último bloco válido de A passa a usar centros de 9.046 a 9.194.

Esses valores de σ descrevem o espalhamento óptico simulado. Não permitem inferir o curso de um parafuso de ajuste ou a resolução efetiva da impressão. A comparação com inclinação zero vale para a faixa central e para o modelo usado aqui.

## Rotinas observadas

1. A entrada de relatório 0x11059470 chama 0x11058C60. A varredura em 0x11058F86–0x11058FA8 reserva 30 amostras em cada extremidade detectada pelo programa. Os pares de limites nativos neste ensaio são 676 e 9.363 em A, 11.396 e 20.683 em B.
2. Em 0x11059126–0x11059172, um ponto maior ou igual aos dois vizinhos conta como pico. Um menor ou igual aos dois conta como vale. Um patamar pode contribuir para ambas as listas. A rotina coleta 30 de cada, respeitando o limite individual. Ao encontrar ambas completas na iteração seguinte, reduz o bloco e avança um índice antes de iniciar o próximo. Descarta a cauda incompleta.
3. A seleção em 0x11058FCA–0x11059089 retira oito vezes o maior pico e o menor vale não nulo. Subtrai os últimos selecionados, contando empates. A bancada usa os padrões MaxCount = 30 e ReduceCount = 8 de 0x11058B50. Nos blocos usados para o AB há vales não nulos suficientes. Os blocos de preenchimento nulo têm contraste zero.
4. Em 0x110590AC–0x110590E0, só entram contrastes maiores que um. O objeto guarda o último contraste válido de cada câmera em +0x40 + 4i e o primeiro em +0x54 + 4i. Para AB, 0x11059314–0x11059348 usa os campos +0x40 e +0x58 e divide o menor pelo maior. O foco individual, calculado em 0x1105926C, usa a razão entre o menor e o maior contraste válido dentro da própria câmera. Se o máximo individual for inferior a 30, a rotina limita a razão a 0,10.
5. A inicialização em 0x11058A50 marca o histórico com −0,0001. O primeiro AB preenche todas as dez posições a partir de +0x1D8. A cada nova leitura válida, 0x11059355–0x110593B9 descarta a mais antiga, acrescenta a razão atual e multiplica a soma por 0,1. O valor médio fica em +0x2C8.
6. A comparação em 0x1105966E–0x11059695 usa o limite de transição do objeto em +0x2E8, com padrão 0,80, menos 0,005 em 0x11074D20. A rotina 0x110593E0 admite limites configurados. A bancada usa os padrões porque não há substituição correspondente na seção HP do INI de referência. O teste usa a precisão estendida do x87 na subtração. A diferença exata entre as constantes binárias de 0,80 e 0,005 excede o número de precisão dupla mais próximo de 0,795 em 5/2⁶⁰. No controle, 159/200 com média armazenada 0,795 recebeu Failed, enquanto 101/127 com média 0,795276 recebeu OK. A mensagem da DLL é mais informativa que o número arredondado na tela.

## Controles e repetição

Em `historico.csv`, preservamos a mesma instância de foco. A partir de 0,8000, a primeira captura com σ de A elevado a 0,061 mm ainda indicou OK com 0,797143. Uma linha nula não gerou medida nem mudou a média. A segunda captura válida nessa condição recebeu Failed com 0,794286. Depois de dez leituras com maior desfoque, a primeira em 0,050 mm ainda recebeu Failed e a segunda voltou a OK. Dez leituras válidas na nova condição substituíram todo o histórico.

As linhas alternadas sintéticas de `limites.csv` isolam o limiar. Com contrastes iguais a 29 em ambas as câmeras, AB indicou 1,00 e as duas câmeras falharam individualmente. Verifique A, B e AB em conjunto.

O programa observa os vetores de extremos em 0x11058FCA e os contrastes em 0x110590AC, sem alterar essas instruções. Uma segunda implementação confere cada bloco contra a DLL, partindo dos limites detectados por ela. A bancada mantém as hipóteses de aquisição de `kit9`. Não há leitura do scanner físico.

Execute `python verificar.py` para conferir os CSVs apenas com a biblioteca padrão. Para repetir a emulação, preserve as pastas irmãs `kit`, `kit9` e `kit27`, prepare os insumos originais conforme `kit9/README.md` e execute `python observacao.py` com asserções ativas. Os binários não são distribuídos.
