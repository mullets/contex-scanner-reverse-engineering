# Teste 11 · SCANtest 02885 · HP 815mfp

A R20 passou no critério de junção nas cinco resoluções nominais simuladas. A linha, as marcas de ambos os lados e as diagonais foram detectadas. R01 e R03 exercem outras funções e falharam como controles de identificação desta janela. O teste mede a emenda de duas imagens. Ele não confirma o IT8, o marcador de manutenção ou a cor.

## Origem e execução

O extrator lê o segundo volume da imagem HP V8.0. Verifica o registro de Stitch.dll no bloco 87304367 e o pai NTFS 22438, a instalação Contex. O fluxo de dados começa em 87304630. O SHA-256 da DLL de 172032 bytes é cd218d259949e719b5890453a7257cba89790dad6d49d961a9189fb1748b636d. A seção .text coincide com a 02746. O programa de ensaio exige a 02885. A seção de código fica protegida contra escrita e é comparada ao arquivo no final de cada caso.

O simulador entra na rotina 1810 da DLL, base 111E0000, e termina nas decisões do controlador. Executa a busca em 1BF0 e 7160, a segunda janela disparada por 1CDD, análise, diagramação dos comandos em 5E00 e CF50 e avaliação de resíduo em 75B0. Modela os serviços MFC, operações de equipamento e o fornecimento dos pixels no limite de 42F0 com processamento em 5310. O retorno de 42F0 representa captura entregue. O código de 7160 decide se a faixa está presente. A rotina de captura 1B60 roda sincronamente. O dispositivo assume geração 6, duas câmeras, compensação inicial zero, status disponível e janelas de quatro polegadas de largura centradas na folha. A principal inicia a 4,2 polegadas da entrada e tem 4 de altura. A reserva começa em 19,5 e tem 2,5. O que exceder os limites da página é branco. A posição é hipótese do modelo, não medida no transporte físico. As capturas seguintes usam sempre o perfil corrente de ambas as câmeras. Na repetição por 1AA8 o simulador chama de novo 1810 liberando o ponteiro da captura anterior e preservando o contador da DLL.

## Resultados

Os 85 casos de teste11.csv usam 200, 300, 400, 421 e 600 ppi. As resoluções são cenários numéricos. Em cada uma, R20 nominal marcou 3 + 3 traços e resíduo zero em três capturas. Ao apagar a janela principal, a reserva automática marcou 2 + 2 e resíduo zero em quatro capturas. O desfoque gaussiano de 0,14 mm também passou. A página branca e R01 e R03 pararam em 1D0A após duas tentativas de localizar a linha. Ao remover as diagonais, a saída 765D ocorreu nas cinco resoluções, mesmo com encerramento posterior do ciclo em 1ACE.

O critério de bancada exige 1ACE, pelo menos duas marcas por lado, diagonais válidas, desvio vertical absoluto até um pixel, resíduo absoluto até 0,75 pixel e nenhuma repetição solicitada. Isso evita aceitar o esgotamento de três tentativas ou a compensação entre erros X e Y. Por exemplo, deslocar a metade B em +2 pixels nos dois eixos pode produzir resíduo zero com erro vertical de dois pixels.

## Regulagem simulada

Os limites físicos FF/01 não foram medidos. A rotina C040 original recebe uma resposta sintética de 24 bytes. O trecho 6512–652A satura a correção fina conforme os limites. Cada cenário usa os mesmos limites nos três pares. O intervalo ±1000 em teste11.csv é deliberadamente permissivo, usado apenas como controle numérico sem saturação. O resultado nominal foi confirmado com ±4 e ±1. Os números desses controles não constituem parâmetros recomendados para o equipamento.

- Modelo 0, sem resposta mecânica entre capturas. Os deslocamentos são aplicados à metade direita da imagem.
- Modelo 1, tentativa de corrigir já pela medida grosseira. Deduz um pixel constante do valor horizontal e usa a diferença vertical da linha. Resolveu apenas 7 dos 25 desvios. O viés fixo de um pixel varia na prática com a discretização e é inadequado em parte das resoluções.
- Modelo 2, em ajuste11.csv. A primeira leitura move a imagem B em Y pela diferença de altura da linha arredondada. A segunda move em X pelo negativo da correção fina de 0xAC4. O cálculo da resposta usa somente as medições da DLL. Os deslocamentos iniciais não são consultados para decidir quanto corrigir. Foram 50 casos de desvio e 10 nominais. Todos chegaram a resíduo zero e erro vertical zero. Com limite ±1, em 15 casos foram necessárias duas tentativas. Com ±4 todos fecharam em uma. Trata-se de uma hipótese ideal de movimento discreto, sem atrito ou folga. Não estabelece o efeito mecânico dos comandos no aparelho.

As decisões, capturas e comandos dos 85 primeiros casos estão em rastros11.jsonl. Cada captura registra a janela 0 ou 1 e os deslocamentos X e Y. Cada envio registra os três bytes assinados da emulação e os campos de correção grosseira e fina. Nenhum comando foi enviado ao hardware. A emulação não inclui a interface inteira, trânsito FireWire real nem persistência.

## Reprodução

Para conferir os CSVs já entregues execute `python verificar11.py`. Para repetir a emulação use uma cópia de trabalho nesta pasta, com os três PDFs originais de grade11.py e Python com dissect.util, numpy, scipy, PyMuPDF e Unicorn 2.1.4. O volume HP é necessário para a extração local. Os ensaios regravam os CSVs e os rastros.

    python extrair11.py /caminho/cd2.iso
    export OPENBLAS_NUM_THREADS=1
    python grade11.py
    python ajuste11.py
    python verificar11.py

## Continuidade da regulagem mecânica

O ensaio continuar11.py transporta a geometria das quatro séries do teste 27 para a projeção da R20, nas cinco resoluções. A linha de junção está no meio da janela. Usamos o limite sintético ±4 e no máximo três ciclos. As 20 combinações identificaram os três traços de cada lado. O critério de emenda é mais exigente do que essa identificação.

| Resposta a cada comando | Casos que atingiram o critério |
|---|---|
| Modelo 0, mecanismo parado | 0/20 |
| Modelo 2, translação de uma imagem já montada | 5/20 |
| Modelo 3, nova projeção de cada câmera a partir da folha | 19/20 |

O modelo 2 pode preencher a borda de B com pixels já adquiridos por A. O modelo 3 mantém os mesmos comandos de correção, mas forma a nova imagem de B diretamente a partir do PDF, sem carregar amostras de A. A escolha influencia o resultado. Ainda não há medida de qual movimento o scanner executa de fato.

Na série np a 600 ppi, o modelo 3 pediu três correções horizontais de quatro pixels e terminou com resíduo de −1,671512 pixel e nova repetição solicitada. O refino óptico comparativo está descrito em ../serie27. Com a geometria refinada, a mesma DLL atingiu o critério em 20/20. O resíduo do caso np a 600 ppi caiu para −0,306738 pixel. O máximo absoluto entre os 20 resíduos foi 0,393373 pixel e o maior erro vertical absoluto foi 0,477459 pixel. A regra de refino foi formulada após observar a primeira rodada. As vinte combinações reutilizam os cenários iniciais.

Em folga11.csv há 16 verificações adicionais a 421 ppi. Cada posição refinada recebe um desvio fixo de ±0,025 mm em cada eixo de B nas quatro combinações de sinais. Não é um modelo de histerese. Os valores não são tolerâncias fornecidas pela HP.

Para repetir nesta pasta com os originais e a evidência de serie27 disponíveis, execute os comandos abaixo.

    python continuar11.py
    python continuar11.py --refino
    python folga11.py
    python verificar11.py
