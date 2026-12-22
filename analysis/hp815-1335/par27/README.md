# HP 815mfp · SCANtest 02885 · Teste 27

**Resultado de bancada em 22/12/2026.** A DLL original 02885 reconheceu as marcas da R03 com as duas câmeras ativas e a origem de A em zero. Nos dois percursos principais com Foco R01 e Ajuste Óptico R03, o assistente selecionou o recurso 0x18A6 para ambas as câmeras na tela 54. A seleção de B exigiu ajuste óptico simulado. A validação física continua pendente. O resultado não se estende ao Scanner Maintenance, à folha R20 ou à impressão.

## Qual instalação usar

As duas mídias são volumes da mesma imagem Ghost HP V8.0. Na imagem examinada, o atalho Scanner Test program e App Paths apontam para `C:\Program Files\Contex\SCANtest6\SCANtst6.exe`, build 02885. A outra instalação fica em `C:\Program Files\hp\SCANtest6`, build 02746. A versão do executável aparece em Propriedades → Versão. As DLLs têm o mesmo tamanho. Confira o SHA-256 do par local em hashes.txt antes de comparar resultados. Não misture módulos. A imagem de recuperação não confirma qual instalação está ativa em outro computador.

O firmware 6G_1335.fir está na pasta principal da imagem. O 0621 pertence à pasta antiga do cc800ps. Nenhum firmware foi gravado. Emulamos rotinas de 1335, construção de comandos e transporte com os módulos originais da imagem (série Windows 2000, apesar do nome histórico xp.py). A bancada não executa uma pilha FireWire física.

## Sequência principal

No arquivo resultados.csv, filtre por kitR03_lente_.050 e kitHP_lente_.050. Cada linha é uma entrada independente pelo assistente, escolhendo a câmera indicada no fim do nome.

| Entrada e câmera escolhida | Foco usado na comparação em 44 | Resposta em 46 | Resultado |
|---|---:|---:|---|
| R01 + R03 · A | 0,8500 | 3 | 54 · A e B OK |
| R01 + R03 · B | 0,8203 | 3 | 54 · A e B OK, após ajuste de B |
| R01 + referência HP · A | 0,8500 | 3 | 52 · espera ajuste vertical |
| R01 + referência HP · B | 0,8203 | 3 | 48 · espera ajuste de largura |

As leituras do perfil HP são fixas. O arquivo G6C2W42_OpticalAdjustpattern.CON apontado pelo INI do 815 tem cabeçalho hp 800mfp build 496. A comparação mantém as amostras desse arquivo nas etapas ópticas. Com o perfil HP também no lugar da folha de foco, o fluxo para na 44.

A simulação representa a placa-guia por sinal uniforme na etapa 14 e fornece a faixa central da R01 na 15 e de 42 a 45. A R03 retorna em 46. A linha vem do centro do PDF a 1200 dpi, com geometria de aquisição estimada e janelas do firmware. O modelo reduz o desfoque gaussiano da leitura da R01 de 0,120 para 0,050 mm ao simular refocagem. Na etapa 48, o controlador lê o erro exibido, modifica a ampliação simulada de B em passos de 0,01% ao redor do eixo óptico e aguarda nova leitura. Em seis passos o erro passou de 0,55039 para 0,08408. O arquivo R03 e a origem do bloco permaneceram inalterados. Esses valores não representam voltas de parafuso nem recomendação de redimensionar a arte. Com ampliação fixa, B permaneceu na etapa 48.

## Por que mudou de 4 para 3

- A inicialização em 100199C2 limpa o indicador por câmera em +FB8 a cada análise. Em 02746, 1001A5B3 lê a origem zero, 1001A5DC salta para 1001A89E e o detector retorna antes de examinar B. Os dois indicadores ficam em zero.
- Na 02885, 1001A5B5 calcula o fim da janela somando 400 ao alvo. Para A, a janela começa em 2378 e termina em 2778. A origem continua zero. As duas marcas de A ficaram em 1876 e 8670. As de B em 12688 e 19478 no modelo inicial.
- 1001DDDD ativa o indicador de cada par válido. 10004944 consulta a câmera selecionada. 10004951 devolve 3 se ativo e 1000495D devolve 4 se inativo. 1000F744 verifica 3 e 1000F824 repete a solicitação ao receber 4. etapa46.csv registra os hashes dos dois sinais e os indicadores na decisão.
- Em 44, 18 significa medição disponível. 1000F50C exige valor estritamente maior que 0,70 depois do limite superior de 0,85. A triagem anterior usa 0,65. Em 48, o erro absoluto deve ser menor que 0,1. A checagem de 54 é mais permissiva. A aprovação de B na seleção de A, sozinha, seria insuficiente.
- 10011042 escolhe 0x18A6 (Camera %c is OK), 1001106A escolhe 0x18A7. O registro em 1001106F captura o ID antes da apresentação. O controle uniforme em 54 reprovou as duas câmeras nas duas seleções. O controle com desfoque só em 54 conservou o resultado positivo. O foco vem de medição anterior.

## Alcance e repetição

Os 64 casos incluem controles deliberadamente negativos e variações de entrada. Há 18 execuções da 02746 e 46 da 02885. Não interpretar a proporção de chegadas a 54 como probabilidade de aprovação. Os modos escura removem ou reduzem o sinal de A para diagnóstico. HPmix alterna perfis. Os modos f, s, ciclo, ideal e auto isolam foco, geometria e ampliação. Os casos kit usam a R01 nas etapas de foco. O fim da execução é a decisão por câmera na 54 ou a espera por um dado ou ajuste. A bancada simula Windows, interface, sensores, trocas de padrão e agendamento. As rotinas de cálculo são x86 originais, com a seção executável protegida contra escrita e comparada ao arquivo. Não houve impressão, calibração de cor, escrita no equipamento ou execução do assistente em um Windows real.

Para verificar os registros sem os binários, use Python 3 sem -O e execute `python auditoria.py` nesta pasta. O programa reconstitui os três CSVs e confere a origem, os indicadores, os sinais e os resultados.

Para repetir a emulação, use uma cópia chamada par27, Python 3.11+ e requirements.txt. Execute do diretório pai. Use as mídias originais e os arquivos nas posições de hashes.txt. Os PDFs do repositório estão em ../provas em relação a esta pasta. Os binários proprietários não fazem parte deste pacote. Os comandos de ensaio regeneram as evidências.

    python par27/instalacoes.py cd1.iso cd2.iso
    python par27/pairing.py cd1.iso cd2.iso
    python par27/cd2.py cd2.iso cd2
    sha256sum -c par27/hashes.txt
    python par27/hex1335.py
    python par27/confronto.py
    python par27/controle_fw.py
    export OPENBLAS_NUM_THREADS=1
    EDICAO=02746 python par27/ensaios.py
    export EDICAO=02885
    python par27/ensaios.py
    python par27/ciclo.py
    python par27/negativos.py
    python par27/kit.py
    python par27/lente.py
    python par27/auditoria.py

A R03 é um molde experimental de ajuste óptico para suporte rígido. Evite alimentar o papel solto. A arte foi preservada na escala original.
