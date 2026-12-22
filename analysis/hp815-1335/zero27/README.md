# HP 815mfp · Teste 27 · Origem zero

A execução integrada em bancada ficou pendente com as duas entradas. A R03 chegou à etapa 46 e a referência à 44. Nenhuma concluiu o assistente. O ensaio não autoriza usar a R03 como folha validada.

## Onde o zero interfere

Em CamAdjWz.dll, 10019B1E prepara o estado 1. Os caminhos 10019DC3 → 10019E9F e 1001A055 → 1001A105 usam acumulador inicial zero para o primeiro bloco. O campo +34 é o início do bloco e +3C é a primeira amostra ativa. Na primeira leitura RGB de ambas as entradas os valores de A são 0 e 676. B começa em 10680.

A rotina 1001A483 calcula para A um alvo 676 + 1702 = 2378. Em 1001A5B3 carrega em EAX a base do bloco. Verifica o alvo ECX contra zero e capacidade. Em 1001A5D6 testa EAX. A escrita em 1001A5D8 grava 4 no alvo sem modificar os flags. Em 1001A5DC o salto JLE usa o resultado do teste de EAX. Com zero, ZF está ligado. O destino 1001A89E grava estado 6 e retorna falso antes da escrita na base em 1001A602, da procura em 1001A6AA e da próxima câmera. A outra ponta tem checagem análoga em 1001A728–1001A774.

A alocação em 10020900–10020916 reserva capacidade + 10 e guarda o ponteiro em +188. A limpeza em 1002093D–10020944 inclui o byte zero. Os sentinelas 6A 6B 6E estão no fim. Os textos em 10035238 e 10035170 identificam m_bufferMarker. A capacidade observada foi 100785. Cam_Ajst.dll também tem a alocação em 11058310–11058326. A verificação de StitchWire_Start em 10021204 envolve outro campo, +1A8.

O limite estrito 0 < índice < capacidade aplicado também à base conflita com a indexação a partir de zero. É compatível com um erro de limite ou uma convenção de índice reservado. A intenção e a reprodução no aparelho físico permanecem em aberto. Nenhuma evidência justificou acrescentar uma amostra inicial.

## Correções e alcance

A execução começa pelo manipulador 1000C190 com 10012120, lê Camera_Adjust_Wizard do SCANtst6.ini e recolhe os parâmetros de criação da thread. Os campos Variation_SWU_Abs e Variation_SWU_Diff ausentes usam os padrões 1,0 e 0,5. A sequência registrada é 1 → 2 → 3 → 4 → 5 → 6 → 11 → 12 → 14 → 15 → 17 nos casos RGB principais. A seleção por 10011420 ou 100114A0 ocorre na 17. O avanço por 10007200 respeita o botão habilitado. Não se escreveu na origem. Há conferência do código mapeado e do arquivo no disco.

A bancada executa trechos x86 originais com Unicorn. Simula agendamento, serviços Windows, interface, transporte e sensores. O controle nativo em Linux repete trechos específicos com os bytes da DLL em 15 casos. Não há execução integral do XP ou equipamento conectado. Em 16 configurações do 1335, 83/04 alterou o fim de B de 10004 para 10034, mantendo o início ativo de A em 676. A janela especial altera os tamanhos transferidos. Nenhum desses controles comprova uma origem deslocada. Os dumps 1523 e 1527 identificam 815mfp build 1335. A referência G6C2W42_OpticalAdjustpattern.CON indicada pelo INI tem cabeçalho hp 800mfp build 496. É um perfil gravado e não reproduz uma regulagem mecânica em tempo real.

## Resultados e controles

O lote inicial de 28 casos contém 928 comandos, 522 leituras e 372 verificações de índice. Onze chegaram até a seleção na 17. Os demais ficaram na 13. As 18 execuções adicionais contêm 300 verificações. Os oito ensaios com A e B incluem duas escolhas de câmera e duas políticas do sensor por entrada. O sufixo 46_xy indica a câmera x e a presença simulada y caso a etapa 46 seja atingida.

- R03, perfil a 1200 dpi, desfoque 0,05 mm. Sem reinserção simulada, pedido 1 obteve 2. Com presença, pedido 2 obteve 4 por 16 ciclos seguidos nas duas seleções. 1001DD27 limpa +FB8. A validação em 1001DDDD ativaria o campo. 10004944 devolve 4 se inativo. 1000F744 exige 3. O par de B ficou em −1, −1 com ambas ativas.
- HP. O indicador +30 ficou em 0,0497 e 0,0479 contra 0,7000 e 0,6933 da R03. A comparação em 10013AA0 usa 0,65. Após a tela 43, a 44 repetiu pedido 9 com resposta 18 até o limite da bancada de 150 iterações externas. 1000F303 reconhece 18 e o laço pede nova medição. A política do sensor da 46 não chega a atuar.
- Dez controles de sinal, cinco por entrada. Com A escura em nível 0 ou 1, a própria DLL deu estado 5 a A e examinou B. B atingiu 1001DDDD com marcas 12688 e 19478 na R03 (135,567 mm), 12691 e 19476 na HP (135,869 mm). O indicador em mm usa a extensão ativa menos a distância entre marcas, vezes 25,4/421. Com A em nível 2 e o mesmo sinal em B, o retorno antecipado reapareceu. Ao transportar o sinal de B para o primeiro bloco, a origem continuou zero e a detecção foi interrompida. Esses controles isolam o efeito da ordem, todos pararam na etapa 13.

O próximo dado discriminante é uma captura real sincronizada dos campos +34, +3C, estados, +FB8 e respostas 1, 2 e 9, antes e depois da seleção. Alterar o desenho não resolve a comparação observada.

## Reprodução

Para conferir os registros descompactados, execute com Python 3 sem -O.

    python verificar.py
    python auditar.py
    python conferir.py

Para refazer a bancada, use esta pasta com nome zero27, no diretório dos arquivos de hashes.txt. Os originais e os perfis brutos não acompanham o pacote. Use Linux x86-64 com binutils, Python, unicorn, pefile, numpy, scipy e PyMuPDF. Execute do diretório pai, em cópia de trabalho, pois os resultados serão regravados.

    export OPENBLAS_NUM_THREADS=1
    sha256sum -c zero27/hashes.txt
    python zero27/hex1335.py
    python zero27/identificar.py
    python zero27/controle_fw.py
    python zero27/banco.py
    python zero27/nativo.py
    python zero27/ramos.py
    python zero27/verificar.py
    python zero27/auditar.py
    python zero27/conferir.py

marcas.csv registra o estado antes de cada instrução. ZF64 é a máscara de valor 64. ramos.csv mostra o primeiro cálculo de B disponível e o último evento. Os arquivos json.gz.b64 guardam sequências completas da instrumentação. O resultado parcial de B não constitui aprovação.
