# Etapas comuns à R24 e à R25

O ensaio repetiu o **teste 27, o ajuste fino pelo 9, a nova verificação do 27 e as leituras finais do 9 e do 10** com as folhas numeradas 815-01-R03 e 815-02-R01. Os oito pares terminaram com os mesmos vetores de câmera do M02. As folhas R24 e R25 partem desses vetores. Essas folhas só entram na etapa seguinte.

Os [32 registros de saída](comparacao.csv) coincidiram byte a byte com os do M02. A comparação inclui os controles, os históricos e os estados, com tamanho e SHA-256. Os estados transferidos estão em [direto050.json](kit27/direto050.json) e [direto100.json](kit27/direto100.json), campo `final`, na ordem A e B. Cada vetor contém posição X, posição Y, inclinação a 205 mm do eixo, ampliação e desfoque σ. Posições, inclinação e desfoque são expressos em milímetros do modelo.

| Verificação | Resultado da nova execução |
|---|---|
| Primeiro 27 com R03, guia simulada e R01 | 8/8 pares concluídos nas séries 050 e 100. As quatro partidas 120 pararam na etapa 13 |
| Foco após o primeiro 27 | 6/8. Em 100pp e 100pn o contraste AB foi 85/107 e a DLL indicou Failed |
| Refinamento e nova verificação no 27 | Os dois casos críticos ajustaram A. Os demais mantiveram a posição. As 32 seleções e releituras chegaram a 54 com ambas as câmeras OK |
| 9 final e estabilidade | 8/8 com AB de 107/108. As 520 combinações finais de posição e escala passaram. Mínimo AB de 107/110 |
| 10 final e controles | 34 perfis e 726.240 ordenadas sem divergência. O teste é visual, sem veredito automático |
| Controles de largura | As quatro variações de ±0,1% acionaram a etapa 48 e passaram na conferência. Os dois controles sem refinamento passaram no 27 e falharam no 9 |

A bancada isolou o ajuste de foco observando dez leituras válidas por posição. A R01 foi projetada pela integral do desfoque sobre suas 3.480 barras. A pasta `replica` e o arquivo `kit9/baseline.csv` correspondem à reexecução do modelo rasterizado anterior, usado como controle. Os dados efetivos do M02 vêm de `primeiro`, `kit9/malha.json`, `kit27` e [leituras.csv](kit9/leituras.csv). O giro de lente, a resposta óptica, a guia e o transporte são simulados. Nenhuma medida foi feita em papel impresso.

## Conferência independente

Execute `python -B conferir_comum.py` nesta pasta. Basta a biblioteca padrão. Os verificadores conferem as mensagens, as etapas, os controles, a transferência das geometrias e os hashes. Sem a pasta M02 original, a conferência usa os hashes do registro de comparação.

## Como refazer a execução

Em uma pasta nova, coloque `preparar.py`, `linha_base.py` e `conferir_comum.py`. Defina a variável de ambiente `M02` com o caminho absoluto da bancada M02 anterior, com as dependências locais restauradas. A emulação usa Python 3, PyMuPDF, Unicorn 2, NumPy e SciPy. A auditoria de recursos usa pefile. Os arquivos locais do firmware 1335, da versão 02885, das mídias, dos drivers e das referências têm os mesmos caminhos relativos usados na bancada M02.

A preparação só copia os módulos de execução e os dois PDFs numerados. Ela vincula os insumos locais por caminhos absolutos e exige pastas novas, sem os registros de saída. Os comandos abaixo estão em ordem sequencial. Nesta rodada as passagens independentes e os controles foram também executados em paralelo. O manifesto de entrada de `kit27` vem da leitura nova de `primeiro`. O controle rasterizado é calculado em uma pasta temporária separada. A comparação com os arquivos de resultado anteriores é a última operação.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 EDICAO=02885
python -B preparar.py "$M02"
python -B primeiro/recursos.py
python -B replica/bancada.py
python -B primeiro/bancada.py
cp primeiro/insumos.json kit27/insumos.json
python -B linha_base.py
python -B kit9/refinar.py
python -B kit27/rever.py
python -B kit27/controle.py
python -B kit27/largura.py
(cd kit9 && python -B medir.py && python -B estabilidade.py)
python -B conferir_comum.py --comparar "$M02"
```

O programa de comparação rejeita links ou arquivos compartilhados entre os resultados novos e antigos e exige identidade do conteúdo antes de gerar o CSV. As etapas subsequentes de alinhamento e manutenção para 40 e 42 polegadas são avaliadas separadamente.
