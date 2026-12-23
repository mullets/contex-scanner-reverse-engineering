# Calibração e verificação encadeadas em RAM

O teste chama o método x86 `0x1014B650` duas vezes por resolução. Em 200, 300, 400, 600 e 1200 ppi, tanto a etapa de calibração quanto a verificação terminaram com **EAX igual a zero**. O ensaio usa o código de processamento do WIDEsystem 5.7.4 e substitui a aquisição, o sistema Windows e o driver por respostas em memória. O resultado confirma o percurso de cor neste cenário digital.

## Primeira passagem

- A inicialização em `0x100CC757` até `0x100CC791` ativa o modo de calibração. A família informada em C1/80 é 5, de acordo com o cenário ToW42. O bit 0 de C1/7C fica desativado. Cada chamada recebe uma única imagem.
- O detector lê a área da carta R04 linearizada. O programa abre a referência IT8 duas vezes, uma no cálculo inicial de diferença de cor e outra no ajuste. A média inicial é 1,45090. Em modo de calibração, o desvio em `0x1014CD5D` segue para o ajuste sem aplicar o comparador de 20. O campo `sinalizador_190` representa esse ramo e não certifica qualidade.
- O motor calcula os coeficientes em `0x101A0EC0` e os 288 erros de ajuste. A média ΔE00 é 1,13191 e o máximo é 9,13990. Os trechos auxiliares de log por campo e de organização dos relatórios foram omitidos entre `0x101A11F8` e `0x101A1458` e entre `0x101A147A` e `0x101A1E3E`. As funções matemáticas externas têm substitutos em memória.
- Em `0x1014CF82` e `0x1014CFAD` o programa chama `CColorMatrix::Set` com os tipos 0 e 1. O teste captura os nove coeficientes de cada chamada e simula retorno de sucesso. Ambas as matrizes coincidem exatamente com a matriz de `perfil/matrizes.json` na respectiva resolução. Esse arquivo serve para conferência.

## Segunda passagem

O teste renderiza de novo a carta digital e aplica a matriz capturada em `Set(1)`, com arredondamento a 8 bits. A consulta simulada `Get(1)` devolve essa mesma matriz. A função de verificação usa o comparador de diferença de cor e testa a proximidade da matriz à identidade. A média ΔE76 foi 1,53226 para os 108 campos selecionados. A descrição da seleção e dos controles de cor está em `cor/README.md`.

O teste usa duas instâncias separadas do emulador. O único estado transferido da primeira à segunda é a matriz capturada. Não há gravação física, confirmação de persistência ou medição de uma impressão. A imagem corrigida é um modelo matemático da resposta do aparelho.

## Falhas simuladas e reprodução

Para testar o tratamento de falha, o driver virtual devolveu o valor arbitrário 2 em `Set(0)` ou em `Set(1)` a 200 ppi. Nos dois cenários a função retornou 2. No primeiro, o segundo pedido sequer ocorreu. Isso confirma a propagação do erro de gravação simulado. O valor 2 não foi interpretado como código de diagnóstico do equipamento.

Na raiz do pacote R06, com as dependências de `r05/requirements.txt`, execute o comando abaixo. Os resultados de referência estão em `cor/calibracao.json`.

```sh
python cor/calibrar.py /caminho/ScanTrustWorker.dll nova_calibracao.json
```
