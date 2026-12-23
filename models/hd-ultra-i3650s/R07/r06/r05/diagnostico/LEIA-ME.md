# Largura registrada no diagnóstico do i3650s

Nos dois SCANdump de 9 de novembro de 2026, os 16 cabeçalhos dos perfis de osciloscópio registram a mesma largura de **50.400 unidades de 1/1.200 pol.**, ou **42 pol. (1.066,8 mm)**. Cada arquivo contém quatro perfis corrigidos e quatro sem correção, em cinza e RGB, a 600 e 1.200 ppi. São dois registros da mesma unidade com configuração repetida. Todas as leituras indicam cinco câmeras, geração 9, família 5, WIDEsystem 5.7.4 build 97539 e firmware 57947. O contador por câmera dos perfis brutos inclui amostras que podem estar fora da área útil ou em sobreposição.

Em uma folha de 1.105 mm, uma janela **hipotética** de 42 pol. centrada iria de 19,10 a 1.085,90 mm. A extremidade nominal do primeiro cinza GS0 fica em 45,25 mm e a extremidade direita do marcador em 1.015,50 mm. Sob essa hipótese, as folgas seriam de 26,15 mm à esquerda e 70,40 mm à direita. Esse cálculo usa as coordenadas do PDF R04, sem compensação de corte ou inclinação. A largura registrada sustenta o uso desse cenário no teste. A janela específica usada pelo assistente ainda depende do comando de captura. Os arquivos de diagnóstico não contêm uma cópia identificada da página 0xC1 do comando INQUIRY.

O campo SM.log estava vazio nos dois arquivos. Também não havia erro da série 55 no campo Error de ErrorLog.txt. Esses registros antecedem o desenho da prova e não permitem concluir se ela passou pelo assistente. Há referências históricas a versões anteriores da instalação nos logs. A versão analisada corresponde aos cabeçalhos das capturas.

## Firmware de referência

No [pacote oficial da Contex](https://contex.com/support/hd-ultra-2/), build 57947, a tabela de mensagens do componente Nios distingue o valor zero em campo branco IT8 (40139), a referência de branco e preto associada ao código de barras (40262) e a posição absoluta (40263). O JSON traz os endereços de cada registro e da mensagem no arquivo .ctx. A tabela abrange diversos modelos e tipos de sensores. A presença de uma mensagem não prova que esse modelo e esse procedimento a utilizam. Os números são internos à tabela de firmware e diferem dos códigos 55 do assistente.

## Como repetir

O script lê apenas arquivos locais em Python 3. Para examinar os dois diagnósticos próprios, use o comando abaixo, substituindo os nomes pelos arquivos locais.

```sh
python ler_diagnostico.py primeiro.con segundo.con
```

Para incluir a tabela de mensagens da versão analisada, baixe o ZIP de firmware indicado em `diagnostico.json` e use o comando abaixo. O script examina os dados em memória e dispensa a instalação ou execução do atualizador.

```sh
python -m pip install cabarchive==0.2.5
python ler_diagnostico.py --firmware HDUltra.zip primeiro.con segundo.con
```

Também é possível usar apenas `--firmware HDUltra.zip` sem os arquivos de diagnóstico. Os dados do aparelho foram reduzidos aos campos técnicos relevantes. Nomes dos arquivos de origem, identificação individual, logs brutos e binários do fabricante ficam fora deste material.

## De onde vem o campo ScannerWidth

O teste complementar emula as instruções x86 do SCANdump.exe e da GS.Calib.Scanner.dll do WIDEsystem 5.7.4 em memória, com a página INQUIRY sintética já preenchida. O SCANdump consulta GetInt32 com página 0xC1, deslocamento 0x1C e valor padrão zero. A DLL compõe o inteiro do byte mais significativo para o menos significativo. O executável passa o resultado ao formato ScannerWidth(1/1200)=%d. A emulação para antes de formatar o texto. Os quatro pontos de chamada transferiram os três valores testados sem transformação, em **12 de 12 casos**. Os controles incluem a largura de 36 pol. e um valor não redondo de 48.713 unidades.

Nos caminhos examinados, o valor 50.400 impresso nos diagnósticos corresponde aos bytes **00 00 C4 E0** em C1[0x1C..0x1F]. Essa inferência sobre a origem do campo usa o aplicativo da versão registrada nos arquivos. Não houve captura da comunicação USB. O resultado também não comprova a janela solicitada nas etapas de leitura do código e de cor.

```sh
python -m pip install pefile unicorn
python validar_largura.py pasta_com_os_dois_binarios_extraidos
```

O script verifica os SHA-256 esperados e configura em memória apenas os objetos, a página e o endereço da importação necessários à leitura. O resultado salvo está em `largura.json`.
