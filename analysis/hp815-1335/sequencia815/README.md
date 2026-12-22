# HP 815mfp • Ordem de serviço e repetição das três provas

**22 de dezembro de 2026** · SCANtest 6 build 02885 e Scanner Maintenance 1.1 build 02747

Use o [roteiro de uma página](CAMP_HP815_Sequencia_de_Bancada.pdf) para acompanhar a troca de material. O serviço das câmeras exige um técnico qualificado. Os nomes R01, R03 e R24 identificam as provas do projeto. A HP descreve os padrões originais. A equivalência física das reproduções continua pendente.

## Ordem de trabalho

No [manual de serviço da HP](https://www.scribd.com/document/518970983/cc800-815-4200-series), capítulos 1 e 5, a via guiada é o teste 27. A montagem começa com o padrão óptico no suporte. O assistente pede a guia original para os ajustes internos, depois a folha de foco e novamente o suporte óptico. A posição e a largura são interdependentes. Após centralizar, nivelar e ajustar a largura, conferir o nível e o centro. Na bancada, isso corresponde a R03 montada, guia original, R01 na faixa central e R03 montada. Siga a tela em cada câmera. Não transportar a R03 como original solto.

Retirar o alvo, restaurar a guia e a tampa, sair do SCANtest e aguardar o reinício. Na manutenção comum, a [HP orienta a limpeza e pelo menos uma hora de aquecimento](https://support.hp.com/us-en/document/bpp03637) antes do alinhamento e da calibração. O assistente de manutenção trata o alinhamento vertical, a emenda e as cores. A folha de manutenção entra com a face impressa para baixo e a marca central alinhada. Os testes 9 e 10 são diagnósticos. Se for necessário verificar o alinhamento em separado, o 11 inclui as rotinas de alinhamento vertical e junção horizontal. O teste 11 pode persistir alterações na memória da máquina.

## Resultados desta rodada

| Módulo | Resultado |
|---|---|
| [9 e 10](todas9/README.md) | R01 satisfaz os três critérios nas cinco geometrias de foco nominal. A R03 falha na câmera B antes da regulagem e fica no limite depois. O 10 reproduz 102 perfis x86 e não emite aprovação automática. |
| [27](todas27/README.md) | O conjunto óptico R03 e foco R01 chega à etapa 54 com OK nas duas câmeras nas oito releituras após ajuste. Sem movimento, a geometria inicial deixa B aguardando ajuste em 48. Usar R24 no lugar do gabarito interrompe a sequência em 13. |
| [11](todas11/README.md) | R24 cumpre o critério em 5/5 resoluções e 20/20 casos após regulagem simulada. Inclinação de +0,15° excedeu o critério vertical em 600 ppi, embora a rotina tenha terminado. |
| [Identificação](todasSM/marcadores.csv) | R24 fornece V2 e IT8DATA.it8 nas quatro respostas sintéticas. R01 e R03 não têm o marcador necessário. |
| [Cores](todasSM/cores.csv) | Os dois espaços só passaram juntos na hipótese de entrada sRGB linearizada. RGB direto e as duas condições de contraste comprimido não passaram. Não gravar calibração de cor com uma reprodução sem referência medida compatível. |

O ensaio reaproveita as geometrias pós-ajuste das quatro séries anteriores. Executa trechos x86 originais e verifica o código em memória. As capturas, o mecanismo, a aplicação da matriz à segunda captura, o Windows e a comunicação são modelados. Os registros representam módulos ligados por sinais e cenários comuns, sem uma execução contínua em Windows XP, no barramento FireWire ou nas peças da máquina.

## Scanner Maintenance e dimensões

A página 5-13 do manual de serviço cita uma folha de manutenção de 40 polegadas. A [ficha da HP](https://impredu.com/wp-content/uploads/2017/02/HP-PLOTTER-DESIGNJET-815-MFP.pdf) informa largura máxima de leitura de 42 polegadas. A R24 tem 1.066,8 × 600 mm. Simulamos duas larguras ativas com a mesma folha centrada. O programa encontrou os 312 retângulos nas três resoluções de cada cenário. Reduzir a arte pelo fator 40/42, centralizando-a no campo de 42 polegadas, conservou a identificação do marcador em 200 ppi e impediu a localização da borda direita em 100, 200 e 421 ppi. O controle de corte lateral só simula a região do marcador e da carta. Ele não avalia o corte da régua ou a alimentação. Não cortar nem reduzir a arte. Ver [larguras.csv](todasSM/larguras.csv).

Para cor, [sequencia.py](todasSM/sequencia.py) aplica a mesma função de resposta na primeira captura e na segunda. A releitura multiplica o RGB pela matriz calculada, arredonda e limita os valores a 8 bits. O segundo controle aplica desfoque gaussiano de 0,4 pixel e deslocamento de +0,6 na vertical e −0,8 na horizontal antes da conversão. Os valores medidos nos interiores dos campos coincidiram nas duas releituras. O leitor do marcador e a carta são executados em blocos. A carta recebe o ramo de 42 polegadas, classe 2, em 200 ppi.

| Entrada | ALE NTSC | ALE sRGB |
|---|---:|---:|
| RGB direto | 20,011 | 23,898 |
| Conversão inversa da curva sRGB | 3,944 | 9,051 |
| 60 a 190 | 23,413 | Matriz recusada antes do ALE |
| 40 a 230 | 23,896 | 27,472 |

MaxALE padrão de 20. Em 60 a 190 o primeiro coeficiente sRGB foi 2,364, acima do limite de 2. Não alteramos o limite nem a folha para contornar essa verificação. A resposta real do sensor, a referência de cor da impressão e a configuração do usuário são desconhecidas.

## Como conferir

Rode `python conferir.py` na raiz da pasta extraída para verificar os hashes e os resultados sem instalar software HP. Para repetir a emulação em uma cópia de trabalho, use os arquivos privados já descritos em [sm02747](https://github.com/mullets/contex-scanner-reverse-engineering/tree/main/analysis/hp815-1335/sm02747) e [bateria02885](https://github.com/mullets/contex-scanner-reverse-engineering/tree/main/analysis/hp815-1335/bateria02885). Reúna na raiz as pastas alvo, re27, serie9, serie11, serie27 e os PDFs das revisões anteriores, conforme os documentos dos testes. Use o extrator original para SM.exe e it8data.it8 em todasSM e uma cópia de SM.exe em alvo. Dentro de todasSM execute `python sequencia.py` e `python larguras.py`. O código de conferência usa somente a biblioteca padrão. Nenhum executável HP ou arquivo de referência IT8 é distribuído.
