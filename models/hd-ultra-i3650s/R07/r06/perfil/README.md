# HD Ultra i3650s • EmptyScan e CalibrationColor

**Resultado do ensaio digital.** O WIDEsystem calculou uma matriz 3 × 3 com os 288 campos simulados da R04. O ensaio também reproduziu dois finais normais da tarefa EmptyScan e diferenciou erros de aquisição. A aceitação da folha impressa permanece indeterminada. Os dados de câmera, a alimentação da folha e a resposta do firmware foram simulados. A matriz gerada aqui serve apenas para estudar essa entrada digital.

## Reprodução

A partir da raiz R06, com as dependências de `r05/requirements.txt` instaladas e a cópia local de `ScanTrustWorker.dll` x86 do WIDEsystem 5.7.4, execute em Python sem a opção de otimização `-O`.

```sh
python -B perfil/empty.py /caminho/ScanTrustWorker.dll --saida ensaio
python -B perfil/matriz.py /caminho/ScanTrustWorker.dll --saida ensaio
```

Ambos aceitam `--r05` para indicar outra localização da pasta R05. O padrão de saída é a pasta dos scripts. A leitura da DLL e dos arquivos de entrada confere a versão por SHA-256. O emulador Unicorn executa o código x86 em memória, sem carregar a DLL no Windows. Os scripts não se conectam ao dispositivo.

## Varredura EmptyScan

Em `ToW42/FullCalib.ini`, a tarefa vem depois de OscilloscopeStitchAndAlignment e antes de CalibrationColor. Em `MechCalib.ini` ela encerra a sequência. A seção EmptyScan especifica início em Y = 0, comprimento de uma polegada, 600 ppi, comando 0 e velocidade 100. Os seis parâmetros EnableLGO, EnableAddedSWPixels, EnableRandomStitching, EnableCorrelation, EnableLGM e EnableCFC valem 1.

O script reproduz esses parâmetros na estrutura da tarefa e executa de `0x100C4760` até o retorno. As consultas ao equipamento, ajustes de parâmetros físicos, transferência, cancelamento e esperas são simulados. As rotinas auxiliares externas de preparação e restauração da tarefa ficam fora do teste.

1. A tarefa configura três grupos de opções e verifica os retornos. Em `0x100C48CF`, chama `0x1013CF50`, que configura a janela por `0x1013D050` e recebe os dados por `0x1013CD30`.
2. A janela em `0x1013D242` tem modo 3, 600 × 600 ppi e origem zero. A largura assumida de 42 polegadas vem da resposta simulada à consulta C1/1C. A janela contém 50.400 × 1.200 unidades de 1/1.200 de polegada, equivalentes a 25.200 × 600 pixels nominais.
3. O ensaio fornece apenas contagens, com 75.600 bytes por linha e dez linhas por bloco. Esse tamanho exemplifica RGB de 8 bits por canal. O trecho observado soma as extensões informadas pelo equipamento, divide a quantidade recebida pelo comprimento de linha em `0x1013CEB2` e soma linhas inteiras. Nenhum valor RGB foi necessário nessa etapa.

| Condição emulada em `empty.json` | Retorno x86 |
|---|---|
| 600 linhas e indicação de fim 0x3B09 | 0 |
| Contador atinge 1.200 sem sinal de fim | 0 |
| Indicação imediata 0x3B0A, zero linhas | 0 |
| Capacidade de recepção C1/18 igual a zero | 0x84370388 |
| Primeiro bloco com um byte faltante | 0x84370389 |
| Falha 0x1234 na configuração inicial, janela ou leitura | 0x1234 em cada caso |

O limite interno de 1.200 usa a altura na base de 1.200 unidades. Em uma captura de uma polegada a 600 ppi, o fim pode ocorrer antes desse limite. O sucesso dessa rotina isolada não estabelece qualidade óptica nem reconhecimento da carta.

## Matriz de cor

No fluxo reconstruído, `0x100CC810` chama `0x1014B650`, que chega a `0x1014C110`. A leitura dos campos usa `0x101296B0`. A rotina comum chama Calculate_dE em `0x1014CC99`. Com o sinalizador de calibração ativo e leitura bem-sucedida, o desvio em `0x1014CD5D` leva à chamada da matriz em `0x1014CF2D`. O teste MAX_ALE do outro ramo pertence à verificação.

O script parte dos campos `R04_linear` extraídos por essa rotina em `r05/resultados/centros.csv`. Inicializa o objeto em `0x1019FAF0`, fornece escala 255, família 5 na consulta C1/80 e o parâmetro 1 da chamada. Mantém AdjustGainOffset no padrão zero. A referência é `r05/entradas/R220702.it8`.

| Trecho nativo executado | Resultado observado |
|---|---|
| 0x101A0EC0 → 0x101A4EB0 | Leitura da referência IT8 em memória |
| 0x101A4300 → 0x100FBA90 | Preparação de 288 pares de RGB lido e RGB derivado da referência Lab |
| 0x101A2240 → 0x101A282B → 0x101A349D | Cálculo da matriz, ramo da família 5 |
| 0x101A1050 → 0x101A11F8 | Aplicação, saturação, transformação em Lab e erro de cada campo por 0x100FB400 |

As funções auxiliares de arquivo, memória, formatação e matemática são simuladas. O laço dispensa o relatório interno entre `0x101A11F8` e `0x101A1458`. A execução termina em `0x101A147A`. A média, o percentil e o máximo são calculados em Python com os 288 erros nativos. As chamadas SetUnity e Set posteriores, o armazenamento em flash e uma segunda leitura física ficam fora do ensaio.

### Interpretação

- `matrizes.json` contém os coeficientes completos. Os mesmos RGB de entrada a 200, 300, 400, 600 e 1.200 ppi produziram matrizes idênticas. Para amostras em linhas, a aplicação nativa equivale a `clip(X @ M.T, 0, 255)`. Não houve arredondamento a 8 bits antes do cálculo interno do erro.
- `campos_600.csv` mostra entrada, referência interna, RGB corrigido, previsão em validação cruzada e erro interno. A comparação independente com a fórmula CIEDE2000 em 288 pares de valores Lab apresentou diferença máxima inferior a 0,000004. A média dos erros internos ΔE₀₀ foi 1,13191, o percentil 95 foi 3,70867 e o máximo foi 9,13990 em L13. Esses números pertencem à etapa de calibração. O VerifyColor avalia sua própria leitura.
- 38 referências internas apresentam um canal negativo, sendo 24 em R, 4 em G e 10 em B. Em L13, o vermelho de referência é −37,36 e a saída saturada é 0. Isso limita a comparação entre valores RGB digitais e a referência interna.
- `controles.json` compara a matriz nativa a um ajuste independente de mínimos quadrados sem intercepto, com cada linha da matriz dividida pela própria soma. A maior diferença absoluta entre coeficientes foi 1,34 × 10⁻¹⁵ ou menos no ensaio principal. A validação cruzada retira de cada vez uma fileira A a L ou a escala GS, treina com as demais e prevê os campos excluídos. Cada campo foi previsto uma vez. Todas as amostras provêm da mesma arte digital.
- A raiz do erro quadrático médio em níveis RGB foi 2,841 na entrada, 2,713 após a matriz antes da saturação, 2,899 após limitar a saída à faixa 0–255 e 2,771 na validação cruzada sem saturação. No controle negativo, a rotação dos RGB em uma posição manteve o cálculo de uma matriz, mas o erro em validação cruzada subiu para 51,229. Obter os coeficientes por si só não garante aprovação.
