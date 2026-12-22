# 815-03-R24 • Teste 11 e Scanner Maintenance a 424 ppi

**Os oito estados pós-ajuste passaram no critério de alinhamento e junção.** A rotina vertical do teste 11 fez 79 envios F8 no conjunto. Cinco pares exigiram movimento e três já estavam dentro da tolerância vertical. A junção horizontal pediu correção nos oito. Ao reler os estados simulados do 11, o Scanner Maintenance não pediu novos movimentos verticais e manteve o valor horizontal nos dois envios de cada par. O maior erro final foi de 0,024345 pixel em Y e 0,338601 pixel em X.

## Sequência de bancada

O [manual de serviço HP](https://www.scribd.com/document/518970983/cc800-815-4200-series), capítulos 1 e 5, descreve o ajuste de câmeras e a manutenção. Depois do ajuste no 27, retire o alvo óptico, reinstale a guia original e a tampa. Os testes 9 e 10 são verificações. Na simulação, as duas verificações conservaram a posição final e o foco de A e B. Para a via de manutenção, saia do SCANtest e aguarde o reinício antes de abrir o Scanner Maintenance. Use a R24 pela borda marcada, centrada e com a impressão para baixo.

Se o técnico precisar isolar a emenda, o teste 11 inclui o ajuste vertical e a junção horizontal no SCANtest. O teste pode mudar o estado do scanner. Após fechar o SCANtest, aguarde o reinício antes da manutenção. O 11 foi executado separadamente na bancada para comparar as duas vias. A simulação conserva os valores de posição e junção através de uma nova instância de programa. Não houve gravação física, reinicialização de uma máquina ou medição de uma impressão.

| Arquivo por série | Estado da entrada | Resultado |
|---|---|---|
| teste11 | Saída do 27 conferida no 9 e no 10 | Ajustes do controlador vertical e da junção da Stitch.dll 02885 |
| persistido | Correções totais e primeiro byte eletrônico saídos do 11 | AVA e junção do SM 02747 repetidos sobre o estado anterior |
| pacoteA | Mesma saída do 27, sem passar pelo 11 | AVA e junção do SM em percurso independente |
| trilha | Capturas de cada etapa | Índice da janela, X de B, Y relativo e SHA-256 de cada imagem em cinza |
| resumo | Três percursos em cada um dos quatro pares | Posições, erros, contagem F8, byte lido, dois bytes enviados e decisão |

O nome sem sufixo corresponde a direto050, com desfoque inicial de 0,050 mm. O sufixo direto100 corresponde a 0,100 mm. As séries incluem estados finais repetidos. As vias compartilham os modelos de captura e movimento. A concordância entre elas mede a consistência do modelo.

## O que foi executado

1. A projeção conserva os dois vetores de `kit27` e os compara com as linhas finais de diagnóstico de `kit9/leituras.csv`. A primeira janela é um quadrado central de 4 polegadas iniciado a 4,2 polegadas do bordo de entrada. A reserva tem 4 × 2,5 polegadas a partir de 19,5 polegadas. A posição das janelas, a resposta em tons de cinza, o campo de cada CCD e o desfoque são hipóteses. Os controladores recebem os pixels rasterizados da R24 numerada e localizam os traços dentro da janela. A identificação do marcador e a medição IT8 são etapas separadas.
2. Na Stitch.dll, os endereços são relativos à base 111E0000. O construtor em 413F–41A2 fornece os valores 0,2, 0,1 e a sentinela 13091999. O controlador vertical começa em 1E50. As rotinas 7160, 7270 e 6820 leem a linha. A comparação usa a tolerância de 0,2 pixel do primeiro par. A tarefa 2890 chama 7A70 e os emissores AFA0 e B040 formam os pacotes F8. A saída favorável passa por 2564 e segue até o retorno 2579.
3. A junção entra em 1810 no **mesmo objeto**. A rotina 7550 consulta o valor real deixado no campo +B88 pela etapa vertical. Ela exige um desvio entre −1 e +1 pixel. O campo `porta` registra esse valor. O último quadro vertical permanece no buffer e é reutilizado na junção. A DLL pede mais dois quadros, após as duas escritas. A leitura eletrônica passa por C230. O resíduo vem de 75B0. Além do endereço de saída 1ACE, a conferência exige ao menos dois traços por lado, ausência do indicador de falha 765D, erro vertical absoluto até 1 pixel, resíduo absoluto até 0,75 pixel e pedido de repetição desativado.
4. No SM.exe os endereços são virtuais. AVA executa o controlador 43E01D, o cálculo 405B20 e os emissores 42C360 e 42C400. O alinhamento usa 0,2 pixel. A junção parte de 43D150, mede o resíduo em 405420 e verifica o intervalo de ±0,75 pixel. A captura simulada em 43D3D0 conserva as rotinas 402738–402765 e 404FD0 para processar a imagem. AVA e junção usam instâncias distintas, ligadas pelas posições simuladas.
5. O perfil emulado declara duas câmeras de geração 6 com suporte ao ajuste automático. O canal 0 desloca A. O modelo calcula a mudança de Y relativo como `−F8 × 0,00005 × 424 / 25400` por pacote assinado. O deslocamento de imagem de B em X é o negativo do primeiro byte assinado acumulado. A resposta sintética FF/01 fornece ±4 para a parcela fina. A correção grosseira pode superar esse intervalo. Não há alteração das instruções ou das tolerâncias originais. As emissões são registradas em memória, sem transporte FireWire. Ganho, direção física, folga, limites reais, persistência elétrica e comportamento do papel permanecem sem medição.
6. Para a etapa de cor, use o caso `["pp"]["424"]` ou outro par, com `entrada` representando a geometria final do 27. Os campos `dx`, `dy_A` e `dy_B` são posições **totais** em pixels a 424 ppi. O primeiro atua em B. O sentido positivo desloca a imagem à direita ou para baixo. Para outra resolução, multiplique por ppi/424. O campo `dy` é `dy_B − dy_A`. Em persistido, `ava.dy` representa apenas a mudança adicional. Somar as posições finais do 11 e do SM duplicaria o ajuste.

## Controles e limites

- Ao chamar a junção sem o alinhamento vertical, o valor inicial 13091999 faz o código sair em 187D antes de pedir imagem ou enviar ajuste.
- Com branco uniforme, a DLL consulta a segunda janela e termina em 1D0A sem medir nem mover.
- Ao registrar os envios sem mover a imagem em X, a rotina encerra em 1ACE na terceira tentativa, com erro de −4,298841 pixels e pedido de repetição ativo. Esse cenário reprova.

Os registros de 424 ppi de pacoteA coincidem com os da bancada anterior gamma11 quando excluído o novo campo de telemetria de leitura. Essa comparação cobre as janelas de junção. A compatibilidade da folha impressa, o marcador e a referência de cor precisam de verificações próprias.

## Reprodução

Com os diretórios irmãos kit9 e kit27, execute `python verificar.py` nesta pasta. A conferência usa a biblioteca padrão, cruza os estados e recalcula os movimentos, a continuidade dos quadros e os critérios dos três percursos. Os hashes das entradas privadas e do PDF são verificados se os arquivos estiverem presentes.

Para repetir a emulação, coloque o PDF em `../kit/815-03-R24.pdf`, e cópias locais de Stitch.dll e SM.exe nesta pasta. O código valida SHA-256, restringe escrita na seção de código e a compara com o original ao sair. A emulação usa Python com PyMuPDF, NumPy, SciPy e Unicorn. A aquisição, Windows, MFC e a interface de transporte foram simulados. Os binários proprietários não fazem parte da entrega.

    export OPENBLAS_NUM_THREADS=1
    python -B bancada.py
    python -B bancada.py --direto100
    python -B controles.py
    python -B verificar.py
