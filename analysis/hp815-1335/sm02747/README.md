# HP 815mfp • Escolha da prova de alinhamento e verificação de cor

**22 de dezembro de 2026 · SCANtest 02885 e Scanner Maintenance 1.1 build 02747**

Para uma única prova de alinhamento, usar [CAMP_HP815_4200_Contex_R24.pdf](alvo/CAMP_HP815_4200_Contex_R24.pdf). O arquivo mede 1.066,8 × 600 mm. A R23 apresentou uma falha que a R24 resolveu nos ensaios do localizador. A R20 já impressa continua útil como prova de emenda. A R03 tem outro uso, como molde da regulagem óptica. Nenhuma revisão tem validação física ou colorimétrica no equipamento.

## Qual folha usar

| Ensaio | Folha indicada | O que foi observado |
|---|---|---|
| 9 • Foco | R01, 1.066,8 × 240 mm | A, B e transição em OK no cenário nominal. A R03 ficou abaixo do limite em B antes do ajuste. As folhas de calibração não deram medida nos dois cortes nominais. |
| 10 • Perfil do sinal | R03, 1.100 × 120 mm | A tela traça o sinal. Reproduzimos 192 perfis de várias folhas, 4.101.120 ordenadas sem divergência. Não existe um resultado automático de aprovação nessa rotina. |
| 11 • Junção das câmeras | R24 ou R20 já impressa | R23 e R24 atingiram o critério em 5/5 casos nominais, 5/5 com contraste reduzido, 5/5 na janela reserva e 20/20 após ajuste fino, por revisão. Os cinco brancos falharam em cada. A R03 e a R01 não serviram para essa janela. |
| 27 • Ajuste óptico | R03 no gabarito e R01 para a parte de foco | Com movimentos simulados, a R03 chegou à etapa 54 com A e B em OK. As oito releituras após a regulagem mantiveram os dois OK. R20, R23 e R24 pararam na etapa 13 como controles. |
| Maintenance • Marcador | R24 | Marcador V2 e IT8DATA.it8 reconhecidos na condição nominal e comprimida. Com contraste reduzido mais desfoque σ de 2 pixels há falha. |
| Maintenance • Carta e cor | R24 para prova geométrica | A carta foi localizada em 7/7 resoluções. A verificação numérica depende da resposta de aquisição. Não gravar calibração com esta reprodução sem referência medida e compatível. |

## O problema da R20 e a escolha da R24

Na R20 o PDF pinta 204 blocos pretos separadamente. A renderização direta a 200 ppi cria frestas claras entre blocos adjacentes. O localizador exige dois trechos de 100 pixels sob um limite adaptativo. Com contraste reduzido, o limite era 94 e o melhor par da R20 exigia 104. O marcador unificado da R24 precisou de 76. O código binário foi mantido. Em renderizações a 600 ou 1.200 ppi reduzidas a 200 ppi, a própria R20 voltou a passar. Por isso a falha digital não permite condenar a impressão existente.

O outro impedimento é independente do marcador. A moldura da R20 tem 91,5 mm de altura e começa antes da janela prevista para 42 polegadas. O código compara a altura a 96,52 mm. A rotina parou na busca da borda antes dessa comparação, inclusive com a carta inteira na janela. A R22 mudou a posição e a geometria da carta. A R23 clareou o fundo e passou na faixa de 60 a 190, mas perdeu a de 40 a 230 em 100, 200 e 421 dpi. A R24 separou os dois tons lidos pelo programa e recuperou ambas as faixas.

A R24 completou as 312 medições em 20/20 casos de ajuste mecânico simulado e 24/24 combinações de deslocamento, inclinação e contraste. A ±12 mm na horizontal, a localização falhou em 6/6 casos. Centralizar a prova pela sinalização. O sucesso do localizador com os campos internos cobertos mostra que reconhecer a moldura não garante a cor.

O cálculo de matrizes e a verificação foram executados em blocos do programa original, com a segunda captura simulada. Na R20 a tentativa terminou antes da coleta. Na R24, usando RGB direto e o limite padrão 20, o erro ALE foi 20,011 em NTSC e 23,898 em sRGB. Com duas curvas hipotéticas do sensor, os erros ficaram abaixo do limite. A curva do equipamento é desconhecida. Na comparação independente, 34 das 288 amostras originais sofrem recorte na representação sRGB. A cor física da reprodução pode diferir ainda mais.

## Impressão e uso

Fazer uma prova a 100%, em peça única, sem ajuste de página, corte de margens da arte ou melhorias automáticas. Conferir os 1.000 mm entre os centros das cruzes após secagem. Para o teste 11 usar a borda assinalada como entrada. A R03 é para montagem e conferência no suporte Q1261-60038. Não alimentar a R03 solta, não alterar sua escala para caber no transporte e não converter o ajuste óptico simulado de +0,06% em correção de impressão. Na simulação sem movimentos, B ficou esperando ampliação na etapa 48.

## Evidência e reprodução

- [Foco e perfil](re9/README.md) e [ajuste mecânico](re27/README.md).
- [Leitura do marcador](limiar/README.md), [posição da carta](alvo/README.md), [R23](alvo/R23.md) e [R24](alvo/R24.md).
- [Matrizes, segunda leitura e emenda](cor02747/README.md) e [controle de cor independente](corcontrole/README.md).

Execute `python conferir.py` na pasta extraída para conferir a integridade e os dez verificadores, sem os executáveis da HP. Para repetir a emulação, use uma cópia de trabalho. Reúna na raiz os PDFs R01 de foco, R03 de ajuste óptico e R20 e recupere as pastas serie9, serie27 e serieSM da [bateria 02885](https://github.com/mullets/contex-scanner-reverse-engineering/tree/main/analysis/hp815-1335/bateria02885). Obtenha os arquivos privados da mídia HP conforme os roteiros de cada módulo. Gere as revisões intermediárias com os scripts gerar_r21.py em limiar e gerar_r22.py, gerar_r23.py e gerar_r24.py em alvo. Apenas a prova R24 acompanha esta revisão para evitar troca de PDFs.

Não há comunicação física FireWire, mudança de firmware ou calibração gravada. Os resultados não estabelecem probabilidade de aprovação na máquina real.
