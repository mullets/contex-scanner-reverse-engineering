# Teste de envio à gráfica

**Entregue o PDF vetorial em Lab D50.** O RIP deve fazer uma única conversão para o perfil de saída medido com a combinação real de impressora, tinta, resolução e papel. Caso o serviço só aceite RGB, a melhor alternativa entre as testadas para conservar a cor foi ROMM RGB em 16 bits por canal com o perfil incorporado. Confirme que o serviço respeita o perfil e a profundidade de bits. Preserve também a resolução necessária às linhas finas.

O resultado é uma previsão digital. Nenhum dos perfis de exemplo representa a impressora contratada pela CAMP. Antes da calibração do scanner, meça as amostras e as faixas na prova física. A [análise de cor](../validacao/COR.md) descreve o avaliador das medições.

## Resultado de ida e volta

Usei Little CMS 2.16 em perfis ICC instalados no sistema. A entrada são os 288 campos Lab efetivamente gravados no PDF, conferidos com a tabela do lote, e as duas faixas de referência W e B. Os cinco perfis passaram por cinco configurações de renderização a 8 e 16 bits por canal. São 50 cenários e 14.500 comparações com a origem. Algumas configurações produzem exatamente a mesma transformação com os perfis instalados.

Na tabela, a ida usa intenção colorimétrica absoluta e 16 bits. O retorno usa sempre colorimetria absoluta, sem compensação do ponto preto, para prever a cor do código de dispositivo sem desfazer a compressão aplicada na ida. O perfil RGB representa um intermediário de arquivo. Os perfis CMYK representam duas condições de impressão de exemplo. Média, percentil 95 e máximo são ΔE00 das 288 amostras. W e B ficam à parte.

| Código | Perfil | Média | P95 | Máximo | Campo | W | B |
|---|---|---:|---:|---:|---|---:|---:|
| P01 | FOGRA39L Coated | 1,721 | 5,962 | 11,464 | L19 | 0,783 | 0,452 |
| P02 | Artifex CMYK SWOP do Ghostscript | 3,557 | 10,033 | 13,797 | L19 | 4,286 | 0,816 |
| P03 | sRGB | 0,399 | 3,316 | 9,324 | L13 | 0,001 | 0,003 |
| P04 | Compatível com Adobe RGB (1998) | 0,062 | 0,046 | 3,035 | L15 | 0,002 | 0,004 |
| P05 | Artifex ROMM RGB | 0,0014 | 0,0036 | 0,0091 | GS21 | 0,002 | 0,002 |

A precisão do RGB amplo importa. O máximo do ROMM RGB passou de 1,873 a 8 bits para 0,0091 a 16 bits. Já o sRGB manteve um erro máximo acima de 9 em ambas as profundidades. O perfil SWOP previu L* 88,73 para o papel sem tinta, abaixo do alvo W de 95,4. Com os dois CMYK, o campo GS23, cuja referência é L* 4,71, retornou L* 8,20 e 13,55. O leitor do marcador não detectaria essa perda de contraste.

### Intenção e compensação do ponto preto

Testei perceptual, relativa, relativa com compensação do ponto preto (BPC), saturação e absoluta. A 16 bits, a média do FOGRA39L em modo relativo passou de 3,32 para 3,49 ao ativar BPC. A média do SWOP passou de 7,35 para 6,44. A intenção absoluta minimizou a média da carta nos dois exemplos CMYK, mas o modo relativo com BPC reduziu ligeiramente o maior erro em SWOP. Teste esses parâmetros com o ICC real antes de escolher. Perfis, drivers e mecanismos de conversão diferentes podem mudar o resultado.

[Resumo dos 50 cenários](icc_resumo.csv) · [ΔE00 por amostra](icc_campos.csv) · [Identificação dos perfis e controles](icc_perfis.json)

O resumo informa também L* de W, B e GS23, quantas das 23 transições GS não reduziram L* e a menor distância ΔE00 entre passos adjacentes. O arquivo de campos contém os IDs nas linhas e os mesmos códigos de ensaio do resumo nas colunas. Nenhum corte numérico de aprovação física foi aplicado.

## Cadeia até o CMYK

Comparei cada saída direta com seis alternativas que passam por um arquivo RGB. As duas rotas diretas repetem controles do ensaio principal. A saída CMYK é de 16 bits e a intenção é absoluta em todas as etapas. O modelo não inclui reamostragem, retícula, textura do papel nem variação da impressora.

| Intermediário | Maior alteração frente ao envio direto em FOGRA39L | Maior alteração frente ao envio direto em SWOP |
|---|---:|---:|
| sRGB, 8 bits | 8,602 | 7,373 |
| sRGB, 16 bits | 8,539 | 7,328 |
| Compatível com Adobe RGB (1998), 8 bits | 2,377 | 1,388 |
| Compatível com Adobe RGB (1998), 16 bits | 2,415 | 1,317 |
| ROMM RGB, 8 bits | 1,772 | 1,924 |
| ROMM RGB, 16 bits | 0,012 | 0,016 |

Os números são as maiores distâncias ΔE00 entre duas previsões da mesma amostra, uma com intermediário e uma sem. O envio direto em Lab teve a menor média de erro frente aos 288 alvos em ambas as saídas. Veja [FOGRA39L](cadeia_P01.csv) e [SWOP](cadeia_P02.csv). Nos dois arquivos, RGB01, RGB02 e RGB03 correspondem respectivamente a P03, P04 e P05.

## Testar o perfil da gráfica

É necessário o ICC bidirecional da condição real, RGB ou CMYK, e a biblioteca compartilhada [Little CMS 2](https://github.com/mm2/Little-CMS). Os scripts usam os formatos e parâmetros da [interface pública](https://github.com/mm2/Little-CMS/blob/master/include/lcms2.h). Use os arquivos locais com os nomes abaixo ou ajuste os caminhos. A execução a partir da raiz da revisão não requer rede. Escolha destinos novos.

```sh
python inspecao/prova_icc.py R220702.it8 folha.pdf grafica.icc --destino resultado_grafica
python inspecao/cadeia_icc.py R220702.it8 folha.pdf grafica.icc sRGB.icc rommrgb.icc --csv rotas.csv
```

Para reproduzir as tabelas, informe os perfis na ordem abaixo. Na última linha, troque o primeiro perfil pelo de outra saída e altere também o nome do CSV para repetir a cadeia. Os hashes identificam as cópias exatas usadas. As tabelas Lab e os próprios ICC não estão embutidos nos resultados.

```sh
python inspecao/prova_icc.py R220702.it8 folha.pdf FOGRA39L_coated.icc default_cmyk.icc sRGB.icc compatibleWithAdobeRGB1998.icc rommrgb.icc --destino nova_rodada
python inspecao/cadeia_icc.py R220702.it8 folha.pdf FOGRA39L_coated.icc sRGB.icc compatibleWithAdobeRGB1998.icc rommrgb.icc --csv nova_rodada/cadeia_P01.csv
```

## Controles

Verifiquei Lab para Lab nos 290 alvos, com diferença máxima absoluta de 0,0000076 por coordenada. No perfil sRGB interno do Little CMS, preto, branco e vermelho puro foram convertidos a Lab D50 e comparados com os valores de controle arredondados. A maior discrepância por coordenada ficou abaixo de 0,005. Os três códigos retornaram idênticos em 8 e 16 bits. Os limites internos desses controles testam o software. A execução não emite certificado de impressão.
