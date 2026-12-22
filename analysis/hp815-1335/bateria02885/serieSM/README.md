# Scanner Maintenance do HP 815mfp

A imagem HP V8.0 contém Scanner Maintenance 1.1 build 02747. O número 02885 identifica o SCANtest na pasta Contex. Os ensaios desta pasta usam o SM.exe da imagem, com SHA-256 iniciado por ec2e4871. O arquivo IT8DATA.IT8 local identifica uma carta Agfa 5×7 C40209xx de fevereiro de 1994.

## Identificação em bancada

A R20 forneceu a versão 2, o nome IT8DATA.it8, branco Lab (95, 0, 0) e preto (21, 0, 0). Esses são dados inscritos no marcador. A impressão permanece sem medição.

| Entrada digital | Leitura e verificação do marcador |
|---|---|
| R20 nominal | 9 de 9 |
| R20 com ampliação simulada de B em 0,06% | 9 de 9 |
| Desfoque, ruído, inclinação de 0,4° ou reamostragem horizontal | 9 de 9 em cada grupo |
| Contraste comprimido para 52% mais nível 60 | 0 de 9 |
| Janela branca | 0 de 9 |
| R01 de foco e R03 de ajuste óptico como controles sem marcador | 0 de 3 em cada uma |

Foram 78 execuções do extrator. As janelas de 1.600 pixels de largura correspondem às 8 polegadas da direita a 200 dpi. Para R20 foram combinadas alturas de 1.600, 2.600 e 3.200 linhas e deslocamentos horizontais de −160, 0 e +160 pixels. A simulação de ampliação altera a aquisição interpolada na região de B, com eixo central do modelo óptico do teste 27. Cada perturbação foi aplicada isoladamente. A classe de folha sozinha é insuficiente para indicar reconhecimento, pois o campo pode valer 2 inclusive em branco.

O teste inicia após aquisição simulada, em 0x423DA3, para em 0x424111 antes da conversão de cor ou em 0x424877 se não houver decodificação. Em seguida, o trecho do assistente 0x43FE52–0x440185 verifica separadamente os dados versão 2, com o indicador de dispositivo simulado em zero. A seção de código original é conferida. Há substitutos para registro, liberação de memória e funções de runtime. Estas verificações não executam o processo integral do Scanner Maintenance nem a gravação de calibração.

## Referência IT8

A comparação independente lê os 288 comandos RGB do PDF e coteja a geometria e os valores com as 264 amostras e 24 cinzas do arquivo original convertidos de XYZ D50 para sRGB. A maior divergência foi inferior a 0,000001 por canal após limitar os valores ao intervalo RGB. **34 amostras estão fora da gama sRGB** e precisam desse recorte. Portanto a equivalência digital à conversão da carta não confirma fidelidade à carta medida. Não gravar correção de cor a partir dessa simulação.

## Repetição

Na pasta dos scripts, instalar PyMuPDF, NumPy, SciPy, Unicorn, pefile e dissect.util. Colocar os três PDFs no diretório pai. Usar uma cópia particular do primeiro volume original da imagem HP. Os binários e as amostras originais da carta ficam fora do pacote.

    python extrair.py ../cd1.iso
    python comparar.py
    python teste.py

Os resultados estão em marcador.csv e cores.csv. O campo assistente registra o ponto alcançado no teste separado do marcador. O arquivo cores.csv contém apenas divergências e indicadores de gama.

## Após o ajuste mecânico

O script refino.py aplica à janela direita da R20 as quatro geometrias finais da câmera B após o teste 27. Usa os parâmetros do arquivo de evidência da pasta serie27 antes da compensação digital de emenda. No arquivo refinoSM.csv, 36 de 36 janelas passaram pela identificação e pela verificação separada do assistente. As combinações repetem três alturas e três deslocamentos para cada geometria. O resultado não testa a leitura física da cor. Para reproduzir, execute python refino.py depois de extrair SM.exe e disponibilizar a R20 no diretório pai. O script verificar.py confere os resultados sem os originais.
