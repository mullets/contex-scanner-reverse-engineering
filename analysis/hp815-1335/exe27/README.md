# HP 815mfp • SCANtst6 02746 e o teste 27

**A R03 continua sem validação para impressão.** O início do primeiro bloco é calculado como zero pela DLL neste percurso. A falha persiste ao incluir a fábrica, o despacho e o construtor do diálogo. A hipótese de que o emulador interpretou incorretamente o salto perdeu força. A causa de o assistente atingir esse percurso no scanner real continua em aberto.

## Entrada recuperada

O grupo hp 815mfp do INI inclui CamAdjWz.dll e G6C2W42_OpticalAdjustpattern.CON. Os recursos 1838h e 183Bh da DLL formam “27. Camera Adjustment Wizard”. Os endereços abaixo são virtuais hexadecimais.

1. O EXE em 40F4E5 prepara GetProcAddress para MakeInstanceOfDerrivedClass. A bancada resolve o nome pela tabela PE e retoma em 40F4FC. Em 40F53D o EXE chama a fábrica 10003450. Ela devolve uma lista de um objeto com tabela virtual 1002F64C.
2. A bancada fornece o nó selecionado e o resultado da enumeração. Em 40C3C3 o EXE guarda o identificador no contexto +354h. A outra atribuição em 41116C usa a seleção entre dispositivos e foi apenas inspecionada. Em 40ED00 o EXE percorre a lista em +35Ch. Em 40ED24 chama o segundo método virtual com o objeto em ECX e o identificador na pilha. O retorno aponta para 40ED27. O índice da lista fica no EXE.
3. O método 100037E0 cria a pilha. Em 100038D2 lê o argumento e em 100293AC grava o identificador no objeto do scanner +1BCh. Os construtores 10017850 e 10006680 inicializam o diálogo e o painel. A bancada anterior escrevia o argumento na pilha e pulava esses construtores. A nova entrada vai até 10003A04, com abstração do registro em 100038C1 e das importações MFC. A interface modal e a enumeração não são executadas integralmente.
4. No primeiro bloco, 10019DC3 e 1001A055 zeram EDI e ESI. As instruções 10019E9F e 1001A105 gravam a base em +34h. A primeira amostra acima de 1 vai para +3Ch. São campos distintos. No RGB da R03, 676 + 1702 produz ECX 2378. Em 1001A5B3, EAX recebe a base 0. TEST em 1001A5D6 estabelece ZF. MOV grava a marca 4 sem mudar os flags. JLE em 1001A5DC leva a 1001A89E e ao estado 6. Nesse percurso o SWU permanece em −1. Deslocar o primeiro traço da folha não muda essas duas instruções que zeram a base.

## Comparação

Os 32 casos reproduzem byte a byte resultados.csv e comandos.csv de hp27. São 1160 comandos e 662 leituras. Dez variantes RGB da R03, quatro controles de divisão e a referência HP RGB chegaram à etapa 17 e reprovaram em 1000CDA9. Dezessete encerraram na 13, incluindo seis R03 monocromáticas. Em 30 casos o teste de base ocorreu 436 vezes, sempre com EAX zero e ZF ativo. Os dois controles de zeros não chegaram à comparação.

Seis controles adicionais repetem R03 e HP RGB alternando identificadores 1 e 4660 e índices de lista 0 e 10. Os nós anteriores são sintéticos. Não se presume que o índice 10 seja a posição real no menu. Os comandos e as comparações coincidiram com os casos de base.

nativo.S executa em Linux x86-64 trechos compatíveis extraídos diretamente da DLL por .incbin, com laços e preparação de contexto externos. Reutiliza os dois planos da primeira análise e o deslocamento observado. Reproduziu os dois inícios zero, a amostra 676, a marca e o estado 6 nos 19 casos RGB que chegaram à comparação, incluindo quatro perfis dos dumps que terminaram na 13. É uma checagem local independente da execução de instruções pelo Unicorn. Os dados de entrada ainda vêm do modelo. O programa não carrega o Windows nem executa a DLL inteira em modo nativo.

A bancada usa trechos do firmware 1335 e da pilha XP, páginas de consulta modeladas, eventos de interface e perfis derivados do PDF. Não simula toda a óptica, o transporte físico, o kernel ou a alimentação de uma folha inteira. A referência CON é um controle de dados sem comprovação de aprovação física. A próxima comparação útil é registrar no XP com o 815mfp os estados por câmera antes de 1001A483, as páginas de consulta e a sequência de chamadas do diálogo para verificar se a máquina segue o mesmo caminho. Nenhuma alteração da origem ou do código da DLL foi aplicada.

## Reprodução

Confira o material sem binários com Python 3 e python exe27/verificar.py. Para repetir tudo em Linux x86-64 use binutils, pefile, Unicorn, dissect.util, PyMuPDF, NumPy e SciPy. Em uma pasta de trabalho com exe27 e os originais indicados em hashes.txt, execute os comandos abaixo. A extração da ISO é opcional se orig já estiver completa. O EXE e o INI precisam estar no diretório de trabalho. Use cópia de trabalho, pois os resultados serão recriados.

    python exe27/recuperar.py HP80_CD1.iso
    cp orig/6G_1335.fir orig/CamAdjWz.dll .
    python exe27/identificar.py
    python exe27/hex1335.py
    export OPENBLAS_NUM_THREADS=1
    python exe27/banco.py
    python exe27/nativo.py
    python exe27/verificar.py
    python exe27/controle.py

nativo.py consome os planos temporários gerados por banco.py e conserva somente os hashes no rastro publicado. Para repeti-lo, execute banco.py novamente. Não estão incluídos binários proprietários. Os dois CSVs de comparação usam CRLF.
