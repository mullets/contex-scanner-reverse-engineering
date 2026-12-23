# Verificação de cor do HD Ultra com a R04

O WIDEsystem 5.7.4 x86 retornou **0** na função de verificação de cor para as cinco imagens simuladas da segunda passagem. A média usada pelo programa foi **1,53226** e o limite inclusivo foi **20**. Esse resultado abrange a verificação da carta sob condições digitais controladas. A impressão, a aquisição óptica e a persistência da calibração no scanner continuam sem medição física.

## Como a imagem chegou ao motor

O perfil ToW42 identifica as tarefas de calibração e verificação de cor em `FullCalib.ini`. A identificação e o hash do perfil vêm de `r05/perfil/resultado_perfil.json`. O limite foi lido no código da DLL.

1. O ensaio de perfil fornece em `perfil/matrizes.json` a matriz obtida pelo código nativo a partir da primeira leitura linear simulada da R04.
2. Para cada resolução, o teste volta ao PDF do kit R04B. Renderiza uma área de 203,2 × 177,8 mm a partir de (19,1 mm, 50,8 mm), usando os métodos da R05. Aplica a curva inversa sRGB e arredonda para 8 bits. A matriz transforma cada pixel por `RGB @ M.T`. O resultado é arredondado para o inteiro mais próximo e limitado a 0–255. **A aplicação da matriz à imagem é uma hipótese sobre a segunda captura.** As duas passagens compartilham a mesma origem digital. A segunda não fornece uma validação independente da impressão.
3. O Unicorn executa a função x86 em `0x1014B650` da entrada até o retorno. O método usa o detector A em `0x101296B0`, o leitor da referência R220702, o cálculo de cor e a comparação da matriz. Cada resolução corresponde a uma invocação separada. O cenário simula disponibilidade da tarefa e indicador C1/7C, bit 0, desativado, o que resulta em uma leitura por invocação. A lista de resoluções serve para testar o comportamento do código e não identifica as resoluções que um aparelho escolheria.
4. O emulador substitui a aquisição em `0x1014B900`, as chamadas do driver, o sistema de arquivos Windows, as funções de log e serviços de execução como memória, arredondamento e potência. A consulta da matriz devolve os números do perfil em RAM. Nenhuma instrução é enviada ao scanner.

## Resultado da função de verificação

| Entrada em pixels | ppi | Média do motor | Retorno EAX |
|---|---|---:|---|
| Segunda passagem modelada | 200, 300, 400, 600 e 1200 | 1,53226 | `0x0` |
| Linear sem corrigir pixels, mesma matriz informada | 200 | 1,45090 | `0x0` |
| Prévia sRGB ou imagem branca | 200 | Carta não detectada | `0x8037020B` |
| Canais vermelho e azul trocados | 200 | 30,70701 | `0x80370212` |
| Referência IT8 ausente dos dois caminhos | 200 | Sem cálculo | `0x8037020A` |
| Pixels corrigidos, matriz informada igual à identidade | 200 | 1,53226 | `0x84370408` |

A correção aumentou ligeiramente a média neste modelo. A passagem pela verificação, por si só, não demonstra ganho de fidelidade.

O programa lê 288 amostras. Em `0x101A3EE0`, calcula a média aritmética **m_dALE** de 108 distâncias euclidianas em Lab (ΔE76), nas linhas A–L e colunas 1, 2, 3, 5, 6, 7, 9, 10 e 11. A comparação em `0x1014CD88` usa o valor 20 em `0x102CC3D8`. O ensaio isolado do comparador aceitou 19,999 e 20 e rejeitou 20,001.

Há uma verificação adicional em `0x1014B827`. Quando todas as diagonais ficam entre 0,999 e 1,001 e os demais coeficientes entre −0,001 e 0,001, inclusive, o programa considera a matriz próxima da identidade e retorna `0x84370408`. Mantendo os pixels fixos e mudando só o termo [0,1] da identidade na resposta simulada do driver, 0,001 produziu o erro e 0,0011 foi aceito. Esse experimento isola o comparador.

## Conferência dos campos

Os 26 ensaios de amostras começam em `0x1014CBCE`, após a localização da carta. O motor carrega a referência e chama `Calculate_dE` em `0x101A1F60`. O teste termina antes do acesso ao driver. Cada ΔE registrado pelo motor foi conferido com a distância entre os dois valores Lab, com diferença inferior a 0,0001.

- Com a matriz de 1200 ppi e arredondamento, a média independente dos 288 campos foi 2,10720. O maior ΔE foi 22,38541 em L13, fora dos 108 usados na decisão.
- Ao substituir por branco só os 180 campos excluídos, a média dos 288 subiu para 39,14707. A do motor permaneceu em 1,53226. Substituir só os 108 incluídos elevou a média do motor a 60,11768 e produziu erro. Isso demonstra a seleção usada nessa média, sem avaliar o efeito de tais alterações no detector ou na criação do perfil.
- A prévia RGB lida pelo método B da R05 e injetada diretamente no cálculo produziu 23,85504. No teste de imagem, o método A parou antes da comparação, durante o reconhecimento.
- Como controle de referência, converter Lab para RGB linear pelo motor e limitar à faixa da imagem resultou em 0,57489. O arredondamento desse RGB para 8 bits elevou o valor a 1,03470.

## Reprodução

Na raiz do pacote R06, com as dependências de `r05/requirements.txt` disponíveis e a DLL x86 da mesma versão, execute o comando abaixo. O teste confere por SHA-256 a DLL, a referência e o CSV de entrada. A opção `--matrizes` permite informar outro caminho para o arquivo gerado na etapa de perfil.

```sh
python cor/cor.py /caminho/ScanTrustWorker.dll novos_resultados
```

`decisoes.json` registra hashes, eventos, comparações e resultados. Em `ensaios_raster`, `ok_ale` registra a aprovação inicial da média e `retorno_eax` é o resultado efetivo da função. `estado` registra o primeiro ponto de decisão alcançado. Em `ensaios_campos`, `ok` se refere apenas à etapa de cálculo. `campos.csv` permite conferir 288 campos em cada uma das três condições detalhadas de 1200 ppi. A coluna `DE76_motor` fica vazia quando o campo foi excluído da média.

## Por que a etapa de ajuste informa 1,13191

A etapa de ajuste calcula um erro interno sobre 288 valores corrigidos de ponto flutuante. O script auxiliar lê os RGB corrigidos de `perfil/campos_600.csv`, obtém as coordenadas Lab pelo motor e recalcula a distância pelo método CIEDE2000. A média independente foi **1,13190951**, frente a **1,13190950** do motor de ajuste. A maior diferença absoluta por campo ficou abaixo de 0,000004. A concordância indica que o erro de ajuste é compatível com ΔE00. Para a decisão da segunda passagem há outra medida, ΔE76 em 108 campos, desta vez com imagem de 8 bits.

```sh
python cor/conferir_de00.py /caminho/ScanTrustWorker.dll
```
