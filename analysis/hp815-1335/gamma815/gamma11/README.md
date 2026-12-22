# Conferência da R24 em 421 e 424 ppi

As oito combinações de estado do teste 27 chegaram ao critério vertical e horizontal do SM 02747 em ambas as resoluções simuladas. Os registros de 421 ppi foram recalculados e coincidem integralmente com os de cadeia11, inclusive os pulsos simulados e as capturas. Em 424 ppi o maior erro vertical absoluto na última aquisição do alinhamento foi de 0,024345 pixel. O maior resíduo de junção foi de 0,338601 pixel. A junção que aplica ambos os envios fechou em um ciclo para cada estado.

Somente a lista de resoluções de ava.py foi alterada frente à bancada cadeia11. O arquivo pacoteA.json usa a primeira série de quatro estados e pacoteAdireto100.json a segunda. Em cada arquivo, as chaves pp, pn, np e nn contêm os resultados de 421 e 424. O campo dx é o deslocamento horizontal da imagem B. dy_A é o vertical de A e dy_B é zero. Todos se referem à resolução de execução. Para projetar o mesmo deslocamento físico em outra resolução, multiplique pelo quociente entre a resolução de destino e a de origem.

O canal vertical 0 foi associado à câmera A e o movimento horizontal ao primeiro byte acumulado da junção A/B. O ganho de movimento e os limites FF/01 permanecem hipóteses de simulação. Os arquivos avasmA e avasmAdireto100 conservam o controle com apenas a correção fina horizontal. Ver a descrição completa em cadeia11. Não foram enviados comandos ao scanner físico.

Use nesta pasta os mesmos insumos locais da bancada cadeia11. A conferência dos registros salvos dispensa os binários.

    export OPENBLAS_NUM_THREADS=1
    python ava.py --A
    python ava.py --A --pacote
    python ava.py --A --direto100
    python ava.py --A --direto100 --pacote
    python verificar.py
