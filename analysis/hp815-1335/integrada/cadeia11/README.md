# R24 · Do teste 27 ao alinhamento e à junção

A entrada é o vetor final de cada câmera no teste 27. A simulação preserva a inclinação, a ampliação, a posição e o desfoque. A rotina de alinhamento vertical recebe a R24. A rotina de junção recebe outra projeção da mesma folha com a posição vertical que o primeiro cálculo deixou. A transferência para o ensaio de cor deve usar os campos dx, dy_A e dy_B, em pixels da resolução correspondente. O eixo X positivo desloca a imagem de B para a direita. Os valores verticais positivos deslocam a imagem da respectiva câmera para baixo. O campo dy representa dy_B menos dy_A.

## Resultado da sequência vertical e horizontal

Nas duas séries com a posição da câmera A ajustada pelo canal 0, os 40 percursos passaram no critério de bancada. O maior desvio vertical da etapa automática foi 0,151594 pixel e o maior resíduo horizontal foi 0,473466 pixel. A junção fechou no primeiro ciclo em todos. Na interpretação alternativa do canal 0, os 40 percursos também fecharam no primeiro ciclo, com máximos de 0,144915 e 0,492808 pixel. Isso verifica a estabilidade numérica sob as hipóteses descritas abaixo.

O controle que aplica apenas a parcela fina reproduziu a falha de np a 600 ppi nas duas séries e nas duas interpretações verticais. Com A móvel, após três ciclos o deslocamento horizontal ficou em 12 pixels e o resíduo em −1,306928. Ao aplicar ambos os envios, o deslocamento chegou a 13 pixels e o resíduo ficou em −0,316341. Os limites e o código do SM são os mesmos nas duas execuções. A resposta física ao pacote é a principal incerteza desse resultado.

## Como ler os resultados

Há duas entradas provenientes de cadeia27. O nome sem sufixo usa estados.json, com pré-foco, cujas geometrias finais coincidem com direto050.json. O sufixo direto100 usa direto100.json, sem pré-foco e com desfoque inicial de 0,100 mm. Em cada série as quatro combinações pp, pn, np e nn são projetadas em 200, 300, 400, 421 e 600 ppi. As resoluções são cenários da simulação. A coluna ok registra o critério de bancada em cada percurso. Os modelos compartilham entradas e intermediários. Seus resultados são correlacionados.

| Prefixo | Programa e realimentação | Finalidade |
|---|---|---|
| pacoteA | SM 02747. Canal 0 em A, primeiro byte da junção aplicado a B nas duas leituras | Hipótese principal |
| pacote | Mesmo controlador, canal 0 em B com sentido relativo equivalente | Sensibilidade à câmera vertical |
| avasmA, avasm | Mesma rotina vertical nativa, apenas a correção fina aplicada em X | Regressão do modelo de deslocamento |
| smvalid | SM 02747. Y inteiro na primeira leitura, correção fina na segunda | Comparação com SCANtest |
| juncao | Stitch.dll 02885 com a mesma projeção de smvalid | Comparação com SM |

Em juncao e smvalid, o Y se desloca pela medida arredondada da primeira linha de cada ciclo. As séries avasm e pacote usam o controlador vertical próprio e preservam Y fracionário em toda a etapa horizontal. O ensaio pacote reaproveita, sem recalcular ou corrigir, a trajetória vertical obtida em avasm. As instâncias de emulação de cada fase são separadas. A ligação conserva a geometria e as posições de imagem.

## O que roda no programa original

A seção de código do SM.exe 02747, SHA-256 ec2e487179c9e592dfaed2f1ea43a05435c10a98427e341ca487f34bac520b70, é protegida contra escrita e conferida no fim de cada emulação. O mapeamento conserva a área de zeros entre 465000 e 466000. O mesmo controle se aplica ao código da Stitch.dll 02885, SHA-256 cd218d259949e719b5890453a7257cba89790dad6d49d961a9189fb1748b636d. Os endereços do SM são virtuais em hexadecimal. A R24 é identificada pelo SHA-256 aac64ad8245aef630ee2dbbcbf2d4db0b5b9c59af5634afeaf98647dbec6ba23.

1. A janela primária de 4 × 4 polegadas começa a 4,2 polegadas da borda de entrada e fica centrada na largura da R24. A posição da janela e a projeção óptica são premissas do modelo de serie11. Cada captura do SM substitui a aquisição em 43D3D0 por uma projeção nova da folha. O código 402738–402765 mede o limiar, prepara as imagens e examina a linha. A rotina 404FD0 verifica se há faixa. O script interrompe uma aquisição inválida.
2. O alinhamento vertical automático em ava.py entra em 43E01D e acompanha os sinalizadores de cada par até a saída antecipada em 43E77B ou a decisão em 43E4BD. Os parâmetros 0,2 e 0,1 vêm de 401E9F–401EC5. As comparações de 43E172 e 43E84A usam a tolerância de 0,2 pixel para o primeiro par. O modo de partida padrão conserva o campo 12B8 em zero. A informação de capacidade da geração 6 é simulada. O controlador recebe duas câmeras e um bloco de identificação suficientemente longo para o ramo automático de 42D9C0.
3. O cálculo de movimento passa por 43EE30, pela tarefa 433A70 executada de forma síncrona e por 405B20. Os emissores 42C360 e 42C400 montam o diagnóstico F8 de cinco bytes. Cada registro em F8 contém a fase, o canal e o valor assinado de quatro bytes em ordem de rede. Os pulsos estão agrupados em trechos de até 1.000.000 unidades. A leitura registra a contagem de pulsos emitidos, o deslocamento Y relativo em pixels e a diferença vertical medida. O canal 0 é o único emitido para o primeiro par. O salto do canal 1 para os pares seguintes e a seleção manual em 43EC14 sugerem A como a câmera móvel e B como referência. A simulação alternativa testa o deslocamento equivalente da imagem de B.
4. O movimento é uma hipótese linear. Cada incremento do Y relativo é −pulso × 0,00005 × ppi / 25400. Isso equivale a 0,1 mm para dois pulsos de 1.000.000. Nem o ganho, nem a polaridade elétrica, nem a folga do motor foram medidos. A decisão de parar ou continuar vem das novas imagens e do código original.
5. A junção do SM em smvalid.py entra em 43D150, lê os limites por 403B00 e passa por 404B10 e 404B40. A decisão usa o resíduo de 405420, o intervalo de −0,75 a +0,75 pixel em 43D28C–43D2AA e até três ciclos. O final 43D342 também pode ocorrer por esgotamento de tentativas. O critério exige pelo menos dois traços de cada lado, desvio vertical absoluto até um pixel no cálculo de junção, resíduo no intervalo e ausência do pedido de repetição. Para avasm e pacote, exige ainda o sinalizador de alinhamento vertical obtido antes da junção.
6. Os três primeiros números de cada envio são os bytes assinados do comando em 42EA70, um por junção. Os dois últimos números são as correções internas grosseira e fina. Para duas câmeras o primeiro byte acumula os incrementos do par A/B. A leitura inicial é zero. Leituras subsequentes do estado devolvem o pacote já emitido. O limite sintético FF/01 de ±4 é aplicado ao incremento fino em 404272–40429A. A rotina soma esse incremento ao byte acumulado. O modelo pacote usa X de B igual ao negativo do primeiro byte assinado após cada envio. É uma interpretação da resposta do aparelho. O modelo avasm ignora o movimento associado à correção grosseira para medir a influência dessa hipótese.
7. O ensaio de comparação com SCANtest executa em serie11 o controlador da Stitch.dll desde o RVA 1810 até 1AA8 ou 1ACE. A comparação inclui os bytes, as capturas e todas as decisões com resíduo. As duas séries produzem o mesmo CSV em smvalid e juncao. O mesmo caso np a 600 ppi esgota três ciclos com resíduo de −1,671512 pixel no modelo de Y inteiro e X apenas fino.

O modelo simula MFC, chamadas Windows, condições de prontidão, transporte, limites do dispositivo e projeção de pixels. Os comandos foram registrados em memória. Não houve conexão FireWire, gravação em flash, persistência em equipamento real ou medição de papel impresso. O alinhamento e a junção não validam por si sós o marcador ou a cor.

## Reprodução local

Em uma cópia da pasta, mantenha os diretórios irmãos serie11, cadeia27 e alvo. Os dois binários originais são necessários só para repetir a emulação. Os scripts Python usam PyMuPDF, NumPy, SciPy e Unicorn 2.1.4. A conferência dos resultados salvos exige apenas Python e os dados da cadeia27. Execute com as asserções ativas.

    export OPENBLAS_NUM_THREADS=1
    for serie in "" "--direto100"
    do
        python cadeia11.py $serie
        python smvalid.py $serie
        for lado in "--A" ""
        do
            python ava.py $serie $lado
            python ava.py $serie $lado --pacote
        done
    done
    python verificar.py
