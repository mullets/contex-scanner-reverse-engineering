# Kit numerado · teste 27 do SCANtest 02885

Nos oito cenários com desfoque inicial σ de 0,050 ou 0,100 mm, o assistente chegou à etapa 54 e as duas releituras sem movimento confirmaram ambas as câmeras. Os dezesseis históricos de cada série e os estados exportados são idênticos aos da bancada anterior com títulos antigos. Esta comparação se limita à região lida pelo modelo.

| Série | Resultado do par | Seleções | Aquisições |
|---|---|---:|---:|
| direto050 | 4 de 4 aprovados | 16 | 950 |
| direto100 | 4 de 4 aprovados após foco no assistente | 16 | 996 |
| direto120 | 0 de 4, parada na etapa 13 | 4 | 40 |
| controles | Só o nominal concluiu | 8 | 413 |

O controle travado chegou a 54 com dois OK ao selecionar A. Ao selecionar B, a ampliação continuou pendente em 48 por 24 leituras e a bancada interrompeu a espera. Esse caso mostra por que importa conferir a segunda seleção. O controle branco parou em 13. A R01 usada também no lugar da R03 chegou a 46 e retornou 4. As sequências aprovadas retornaram 3.

## Ordem dos alvos

A ordem vem das mensagens em inglês da DLL, conferidas por identificador em `recursos.py`. O assistente pode pedir novas trocas. Os números de etapa a seguir descrevem a simulação.

1. Quando solicitado, retire a guia original e monte o alvo óptico **815-01-R03** no gabarito. Confira o suporte Q1261-60038. A R03 não deve ser alimentada solta. A bancada usa o centro a 60 mm da base nas leituras 11 e 12. Recurso 0x1851.
2. Retire o alvo óptico e recoloque a guia original conforme o assistente. Na etapa 14, a simulação entrega 23 leituras de uma guia uniforme. Recurso 0x1858.
3. Quando solicitado, insira a **815-02-R01** pela abertura frontal para o foco. A bancada usa a faixa central a 120 mm e a mesma geometria das duas câmeras. Recursos 0x185D e 0x189C.
4. Retire a guia e a R01 quando o assistente indicar. Volte a montar a **815-01-R03** para o ajuste óptico. Na etapa 46, aguarde a detecção. Recurso 0x188C.
5. Confira A e B e repita a leitura de ambas sem novos movimentos. Os recursos 0x18A6 e 0x18A7 indicam, respectivamente, câmera OK e ajuste necessário. Em direto100, após A, o assistente ainda pedia ajuste de B. Só consideramos o par aprovado após B e as duas releituras com ambos os OK.

## Continuidade e limites

Cada vetor contém X e Y em mm, deslocamento por inclinação a 205 mm do eixo, fator de ampliação e σ do desfoque em mm. O primeiro vetor representa A e o segundo B. As letras p e n aplicam sinais opostos a 0,30 mm, 0,50 mm e 0,60 mm nos três primeiros campos. A ampliação inicial é 1. No foco virtual, cada ação diminui σ em 0,010 mm até 0,050 mm. Os demais passos virtuais são 0,05 mm em X, 0,10 mm em Y, 0,12 mm de inclinação e 0,01% em ampliação. Esses valores descrevem o modelo e não orientam giros de parafusos.

A bancada preserva o estado geométrico nas trocas de alvo. Em 44, após cada mudança de foco, recalcula a imagem da R03 para a reinserção. Ao selecionar a outra câmera, abre uma nova instância da DLL e conserva os dois vetores. As releituras bloqueiam os movimentos. Em direto100, nos casos pp e pn, A terminou com 0,36 mm de inclinação a 205 mm e σ de 0,060 mm, apesar dos dois OK. Os JSONs contêm os valores sem correção posterior.

As linhas de 10680 amostras por câmera vêm dos cortes do PDF rasterizados a 1200 ppi. A guia tem intensidade simulada 195 por canal, com estado 48 e presença 8 ao início e após duas consultas na reinserção. A emulação de transporte e os trechos do firmware 1335 são os de serie27. Ficam fora do ensaio a memória persistente de uma unidade, as tolerâncias do gabarito, o movimento real do papel, a qualidade de impressão e o estado físico dos CCDs. Os limites de desfoque são ensaios. A aprovação local não determina o resultado da emenda e da cor. Nenhuma instrução foi enviada ao scanner.

## Reprodução

Execute com as dependências e os insumos locais de `re27`, `serie27` e `serie9`, as pastas irmãs e os PDFs em `kit`. O carregamento da bancada verifica também os arquivos de referência antigos. As imagens de teste usam os PDFs numerados identificados em `insumos.json`.

    OPENBLAS_NUM_THREADS=1 EDICAO=02885 python -B kit27/bancada.py
    python kit27/recursos.py
    python kit27/conferir.py

O último comando usa somente a biblioteca padrão. Verifica continuidade, código da reinserção, veredictos, controles e os hashes de referência das três séries diretas. Se os PDFs e o manifesto do kit estiverem disponíveis, confere também seus hashes.
