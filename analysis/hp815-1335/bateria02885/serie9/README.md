# HP 815mfp · SCANtest 02885 · Testes 9 e 10

A DLL Cam_Ajst.dll foi recuperada do segundo volume da imagem HP. A bancada executa o código x86 das rotinas identificadas em Unicorn com proteção contra escrita e conferência da seção executável. As importações de Windows, MFC, configuração, desenho e apresentação são simuladas. Não houve aquisição física ou execução de todas as telas do programa.

## 9 · Foco

A DLL calcula os limites em 11057DC0, mede o contraste em 11058C60, atualiza as médias em 11059220 e escolhe os textos OK e Failed em 11059470. O registro intercepta os argumentos de sprintf. Os limites padrão são 0,70 por câmera e 0,80 na transição A/B com margem de arredondamento de 0,005. O retorno 1 sozinho significa que houve cálculo.

Com R01 na faixa central a 1200 dpi e desfoque gaussiano de 0,050 mm, A obteve 0,990566, B obteve 0,820313 e a transição obteve 0,990566. A DLL aprovou os três. A sequência foco_00 a foco_14 simula a refocagem de 0,120 até 0,050 mm preservando o histórico de dez leituras da DLL. Os três critérios foram atendidos a partir da 11ª leitura.

Na R03 com o mesmo desfoque B ficou em 0,693333, abaixo do limite. Repetir com ampliação óptica simulada de B de +0,06% deu 0,70 nas duas e 1 na transição. A R20 nos cortes de 528 e 560 mm a 0,050 mm de desfoque não gerou medida. Um corte de 528 mm em condições de alta nitidez pode dar OK. A folha designada para foco é a R01.

## 10 · Conferência visual

A cópia em 1105A670 e o traçado em 1105BB8D reproduziram as 21.360 ordenadas de cada um dos 87 perfis sem divergência. A verificação inclui o traçado da R03 antes e durante seis passos de ampliação de B de 0,01%. Perfis uniformes e nulos também são desenhados. A rotina visual não dá aprovação automática. Correlações e contagens de bordas do CSV são auxiliares da bancada e não critérios da HP.

## Reprodução

Use Python 3, PyMuPDF, NumPy, SciPy, Unicorn 2.1.4 e dissect.util. Execute python extrair.py cd2.iso com a mídia original e reúna no diretório os PDFs e a referência CON listados em hashes.txt. Rode python medir.py para refazer os CSVs. Para verificar os CSVs já gerados basta python verificar.py com a biblioteca padrão.

As coordenadas y são medidas em mm desde o topo. O modelo monocromático usa duas linhas de 10.680 amostras, campos estimados, zonas ativas do firmware 1335 e intensidades de 45 a 195. A ampliação muda somente a projeção em B ao redor do eixo óptico. Não corresponde a uma prescrição de ajuste físico ou de escala de impressão.
