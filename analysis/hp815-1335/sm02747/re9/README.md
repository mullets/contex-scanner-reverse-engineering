# HP 815mfp · SCANtest 02885 · Testes 9 e 10

**A R01 é a folha de foco. A R03 é a folha de ajuste óptico.** As R20, R23 e R24 entram aqui como controles de troca de folha. Estes ensaios de foco e traçado não verificam o reconhecimento da folha de calibração.

A bancada executou as rotinas x86 da Cam_Ajst.dll recuperada do segundo volume da imagem HP. O código da DLL ficou protegido contra escrita e foi conferido após cada perfil. Foram simulados aquisição, configuração, Windows, MFC e desenho. O ensaio não incluiu o hardware nem a interface completa do programa.

## Teste 9 · Foco

Resultados em 1.200 dpi de rasterização, com desfoque gaussiano de 0,050 mm e coordenadas medidas desde o topo da folha.

| Folha e faixa | A | B | Transição | Indicação da DLL |
|---|---:|---:|---:|---|
| R01 a 120 mm | 0,990566 | 0,820313 | 0,990566 | OK nas três |
| R03 a 60 mm | 0,700000 | 0,693333 | 1,000000 | B abaixo do limite |
| R03 a 60 mm com ampliação de B de +0,06% | 0,700000 | 0,700000 | 1,000000 | OK nas três |
| R20, R23 e R24 a 528 e 560 mm | — | — | — | Sem medida |

A DLL define os limites em 11057DC0, mede o contraste em 11058C60, atualiza as médias em 11059220 e escolhe os textos OK e Failed em 11059470. A bancada captura os argumentos de sprintf. Os limites padrão são 0,70 por câmera e 0,80 na transição, com margem de arredondamento de 0,005. O retorno 1 indica cálculo, inclusive com falha.

A varredura independente combina três resoluções de rasterização e cinco desfoques. Uma linha de calibração a 528 mm pode dar OK em condições de alta nitidez. O teste 9 não distingue a folha pelo nome. No corte de 100 mm que atravessa a carta de cores, as três revisões falharam em A e na transição. Esse corte é um controle, sem relação com a avaliação da cor pelo Scanner Maintenance.

## Simulação mecânica

A série foco_00 a foco_14 levou o desfoque da R01 de 0,120 a 0,050 mm, preservando o histórico de dez leituras da DLL. A indicação ficou OK nos três critérios a partir da 11ª leitura. Na série largura_00 a largura_06, só a projeção óptica de B variou, em passos de 0,01%. Desde o primeiro passo a R03 atingiu os limites em ambas as câmeras, sem margem adicional.

As séries fino_pp, fino_pn, fino_np e fino_nn repetem as quatro geometrias finais simuladas no teste 27. O arquivo geometrias.json registra, para A e B, deslocamentos x e y em mm, inclinação, ampliação e desfoque. Esses dados correspondem ao campo depois dos pares de resultados fino do teste 27. Nos quatro casos, R01 e R03 receberam OK nos três critérios. A R03 permaneceu exatamente em 0,70 nas duas câmeras. As cartas de calibração ficaram sem medida a 528 e 560 mm. A escala de impressão deve permanecer original. A ampliação simulada não prescreve ajuste dos parafusos.

## Teste 10 · Conferência visual

A cópia em 1105A670 e o traçado em 1105BB8D reproduziram as 21.360 ordenadas de cada um dos 192 perfis, totalizando 4.101.120 sem divergência. A rotina também desenha linhas uniformes e nulas. **O teste 10 não fornece aprovação automática.** Correlação com a referência HP e contagem de bordas são medições auxiliares da bancada, sem limite atribuído à HP.

Os hashes dos sinais das R20, R23 e R24 coincidiram nas 40 combinações por revisão a 528 e 560 mm. A 100 mm os sinais das três cartas diferiram, tanto na condição nominal quanto com B ampliada. O controle confirma que as revisões foram processadas separadamente. Os 87 casos comuns com a bateria anterior foram reproduzidos com resultados iguais em ambos os CSVs.

## Repetição

Para conferir a coerência dos resultados basta executar `python verificar.py` com Python 3.10 ou posterior. Para reproduzir o ensaio, use Python 3.12, PyMuPDF 1.26.6, NumPy 2.3.5, SciPy 1.17.0, Unicorn 2.1.4 e dissect.util. A partir da pasta dos scripts, execute `python extrair.py cd2.iso` com a mídia original. Reúna os PDFs e a referência CON listados em hashes.txt, mantenha geometrias.json na pasta e execute `python medir.py` e depois `python verificar.py`.

O modelo monocromático usa duas linhas de 10.680 amostras, campos estimados, zonas ativas do firmware 1335 e intensidades de 45 a 195. Cada condição começa sem histórico, exceto a série de refocagem. As duas tabelas CSV compartilham as seis primeiras colunas para identificar cada ensaio.
