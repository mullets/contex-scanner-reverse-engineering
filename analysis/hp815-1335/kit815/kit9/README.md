# Diagnóstico do foco e do traçado · SCANtest 02885

**No teste 9, a 815-02-R01 recebeu OK nas duas câmeras e na transição em 8 de 8 estados finais do teste 27.** Em dois deles a transição ficou no limite nominal. No teste 10, o traçado da 815-01-R03 reproduziu os sinais enviados. Esse teste é visual e não emite aprovação automática.

| Desfoque inicial σ | Teste 9 antes do 27 | Teste 9 depois do 27 | Menor transição final |
|---|---:|---:|---:|
| 0,050 mm | 4/4 | 4/4 | 0,9906 |
| 0,100 mm | 0/4 | 4/4 | 0,8000 |

## O que conferir na bancada

Confira também a transição AB. Nos casos pp e pn da segunda série, variamos só o desfoque simulado de A em uma cópia do estado final. Ao passar de σ = 0,060 para 0,061 mm, a transição caiu de 0,8000 para 0,7714 e recebeu Failed. A e B, vistas separadamente, continuaram OK. Os valores de σ descrevem o desfoque da imagem simulada e não indicam um deslocamento mecânico a executar. Os 14 resultados estão em `margem9.csv`.

## Procedimento

- Para cada par de câmeras, o ensaio lê os estados inicial e final de `direto050.json` ou `direto100.json`. Primeiro calcula o foco no centro da R01, a 120 mm do topo. Depois reproduz o traçado da R03 no suporte, a 60 mm do topo. São diagnósticos independentes, sem ajustar o equipamento ou transferir os controles de desfoque ao teste 11. O teste 27 é responsável pelas mudanças entre os dois estados.
- A projeção usa o mesmo modelo do 27, com posição X e Y em milímetros, inclinação a 205 mm do eixo, ampliação e σ por câmera. Rasterização de 1.200 ppi, níveis de 45 a 195 e duas linhas de 10.680 amostras com limites ativos simulados. A numeração dos dois PDFs preservou os perfis dos 34 registros quando comparados aos anteriores.
- Em `leituras.csv`, o teste 9 usa as indicações da Cam_Ajst.dll, com histórico reiniciado por leitura. Os limites nominais são 0,70 em A e B e 0,80 em AB, com margem de 0,005. O campo retorno9 indica se houve medida. Cada uma das oito geometrias finais recebeu dois controles negativos independentes. Um eleva σ de B a 0,100 mm. O outro eleva σ a 0,120 mm nos 13 mm de cada lado do centro, com retorno gradual até 18 mm. Nos 16 controles a DLL apontou falhas em B e AB. Linhas uniforme e nula ficaram sem medida.
- O teste 10 registrou 726.240 ordenadas em 34 perfis, sem diferenças entre o sinal de entrada e o traçado. A contagem de bordas usa limiar 110 nos intervalos ativos e serve apenas para comparar os sinais. Os controles planos também foram desenhados corretamente.
- O código x86 original das rotinas de foco e traçado foi executado no Unicorn, com proteção de escrita na seção de código e conferência em memória e em disco. Windows, interface MFC, aquisição, posição mecânica e respostas do scanner são simulados. Não houve ensaio da impressão no equipamento.

## Reprodução

Use `python verificar.py` para conferir os registros salvos. Basta a biblioteca padrão. Com a pasta irmã `kit27`, o verificador também confere os vetores e hashes de origem.

Para repetir a execução, mantenha os PDFs em `../kit` e os JSONs em `../kit27`, conforme `entradas.json`. Instale NumPy, SciPy, PyMuPDF, Unicorn 2 e dissect.util. Nesta pasta execute `python extrair.py ../cd2.iso`, `python medir.py` e `python verificar.py` com asserções ativas. A comparação opcional `python comparar.py` usa também `../CAMP_HP815_Foco_R01.pdf` e `../CAMP_HP815_Ajuste_Optico_R03.pdf`.
