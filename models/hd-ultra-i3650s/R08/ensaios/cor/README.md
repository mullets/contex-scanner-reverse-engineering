# R08 com seta · Ajuste e verificação de cor

O código x86 do ScanTrustWorker 5.7.4 reconheceu a carta e concluiu o ajuste e a verificação nos cinco ensaios nominais da folha R08. A média ΔE76 de 108 campos foi 1,53226 em cada resolução. **Os 45 cenários principais deram os mesmos pixels de entrada, matrizes, eventos e resultados da R07.** A comparação vale para a janela da carta. A seta, a alimentação, a óptica e a impressão precisam de verificações distintas.

## Resultados

| Série | Casos | Retorno final zero | Parada na localização inicial | Parada na segunda localização | Média acima de 20 |
|---|---:|---:|---:|---:|---:|
| Principal, 200 a 1.200 ppi | 45 | 40 | 5 | 0 | 0 |
| Ampliada, 200 ppi | 98 | 70 | 18 | 2 | 8 |
| Ampliada, 600 ppi | 27 | 23 | 3 | 0 | 1 |

Os nove casos principais por resolução incluem a entrada nominal e variações de posição, inclinação, preto, desfoque, escala e expoente. As cinco falhas foram com piso de preto 10, código 0x8037020B. O parâmetro diz respeito ao sinal simulado de 8 bits. Não é um limite de L* nem uma especificação de tinta.

A série ampliada concluiu 93 dos 125 casos. Os registros históricos de referência dessa série foram gerados com a **R04** e arquivados na R07. Em comparação com esses registros, 19 cenários deixaram de falhar na localização e nenhum perdeu a aprovação. A R04 tem moldura de 0,50 mm e a R08, assim como a R07, usa 0,75 mm. O ganho sobre a R04 não pode ser atribuído à seta. As séries usam cenários sobrepostos, escolhidos para entender limites. As contagens não representam probabilidade real de aceitação.

Na segunda passagem com faixa branca local, 42 campos ficaram acima de ΔE00 10 e o máximo foi 55,96. Os campos afetados ficaram fora do conjunto decisório e a média ΔE76 da DLL continuou em 1,53226. A verificação do motor pode deixar passar esse defeito. Guardar as medidas de todos os 288 campos na prova impressa.

## Ensaios auxiliares

- A localização isolada em moldura.csv reconheceu a carta em 32 de 36 casos. Falhou com piso de preto 10 nas três resoluções e com desfoque de 0,20 mm a 200 ppi.
- A série espessura.csv modificou o retângulo externo somente em memória, preservando a abertura interna. Foram 28 acertos em 45 com 0,50 mm e 40 em 45 com 0,75 mm. A variante de 1,00 mm teve 8 acertos em 9 a 200 ppi. Só a espessura de 0,75 mm está no PDF entregue. A repetição nominal nas cinco resoluções consta em espessura_cadeia.csv.
- As cinco matrizes calculadas a partir dos centros da R08 coincidiram com as duas cópias solicitadas pelo ajuste em cada resolução. A média ΔE00 do ajuste a 600 ppi foi 1,13191. Ao deslocar em uma posição a associação dos campos, subiu para 22,84951. A conferência independente do ΔE00 teve diferença máxima de 0,000004 em relação à função x86.
- Os controles de gravação em memória, com falha simulada nos envios 0 e 1, devolveram o erro injetado 2. A etapa de verificação exercitou 26 testes de campos, 13 de imagem e três valores no comparador. O corte aceitou 19,999 e 20 e rejeitou 20,001. Sem a referência IT8 houve erro 0x8037020A. Invertem-se vermelho e azul no controle que retorna 0x80370212 por excesso de erro de cor. A matriz identidade retornou 0x84370408.

## Origem e reprodução

Os dados resumidos estão em [resumo.csv](resumo.csv) e [resumo.json](resumo.json). Os JSON por resolução registram códigos, hashes, eventos, matrizes e métricas. Os arquivos de campos guardam somente as imagens que chegaram ao cálculo. O [registro de origem](origem.json) identifica PDF, DLL, referência R220702.it8 e centros.

O PDF completo R08 com seta foi aberto diretamente. A janela nominal de 203,2 × 177,8 mm começa em x = 19,1 mm e y = 50,8 mm. A entrada linear vem da inversa sRGB aplicada à rasterização. A segunda passagem é calculada a partir da primeira com a matriz do Worker, com perturbações nos testes indicados. As respostas de aquisição, transporte e gravação são simuladas em memória. O ajuste e a verificação são executados no código x86 da DLL. Não foram feitas chamadas a um scanner ou gravações persistentes.

A reprodução usa o código de bancada arquivado na R07. O módulo de entrada verifica os binários e a tabela e também confere a integridade do CSV da versão histórica. Os testes da R08 usam o PDF novo ou os 4.320 registros do arquivo de centros em identificacao. Os rótulos R04_linear e R04_RGB ali e nos testes de campos são nomes históricos exigidos pelas funções de leitura. O roteiro associa o novo CSV à rotina em memória sem alterar os originais.

A partir desta pasta, com Python 3.12, as dependências em ../../../R07/r06/requirements.txt e a DLL local do build 97539, use uma pasta nova de saída. Para uma nova extração de centros, indique o respectivo arquivo também em --centros.

```sh
export OPENBLAS_NUM_THREADS=1
DLL="/caminho/ScanTrustWorker.dll"
PDF="../../CAMP_HD_Ultra_Full_Calibration_R08.pdf"
for grupo in principal ampliada controles moldura espessura nominal
do
    python -B rodar.py "$DLL" "$PDF" nova --grupo "$grupo" || exit 1
done
python -B conferir.py --resultados nova --exportar
```

Para conferir apenas os resultados arquivados, use `python -B conferir.py`. A opção --r07 indica a pasta completa da R07 se a árvore tiver outra localização.
