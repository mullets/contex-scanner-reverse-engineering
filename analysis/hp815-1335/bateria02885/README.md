# HP Designjet 815mfp · Verificação conjunta de R01, R03 e R20

**22 de dezembro de 2026. Resultados de emulação.** O foco, o ajuste óptico e a emenda atenderam aos critérios na série final. A leitura do marcador funcionou nas condições nominais. A calibração de cor, a impressão, o transporte do papel e o comportamento do equipamento real estão pendentes. Não houve gravação no scanner.

| Rotina | Entrada principal | Resultado e evidência |
|---|---|---|
| [9 · Foco](serie9/teste09.csv) | R01 | A 0,990566, B 0,820313, transição 0,990566. Os três indicadores ficaram em OK. |
| [10 · Osciloscópio](serie9/teste10.csv) | R03 e controles com R01 e R20 | Os 87 perfis foram traçados sem divergência em 1.858.320 pontos. A rotina não decide se a folha está aprovada. |
| [27 · Ajuste óptico](serie27/resultados.csv) | R03 e R01 | A e B chegaram a OK na etapa 54 em quatro combinações de desvios. Oito releituras preservaram o resultado sem movimento adicional. |
| [11 · Emenda](serie11/refino11.csv) | R20 | 5/5 nominais e 5/5 na busca de reserva. Com a geometria do 27, 19/20 na primeira série de novas projeções e 20/20 com refino. Mais 16/16 com perturbações a 421 ppi. |
| [Scanner Maintenance 1.1 · 02747](serieSM/README.md) | R20 | Marcador V2 e IT8DATA.it8 lidos em 9/9 janelas nominais e 36/36 com os ajustes finais. Houve 0/9 com contraste comprimido. Não executamos o fluxo de cor completo. |

## O que influenciou a regulagem

- **Foco primeiro.** Com desfoque elevado nas duas folhas, o 27 parou em 13. Com foco conferido pelo teste 9, as quatro combinações chegaram ao resultado positivo. A R01 é a folha de foco. A R03 é o molde de ajuste óptico para suporte. Não use a R03 como papel solto de calibração.
- **Conferir a emenda depois da óptica.** O OK do 27 ainda permitia um erro na emenda a 600 ppi. O refino comparou a assimetria das duas câmeras e simulou uma pequena mudança horizontal de B em dois cenários. No caso crítico o resíduo absoluto caiu de 1,672 para 0,307 pixel. O resultado depende do modelo de movimento, conforme a [comparação dos controles](serie11/README.md). Os comandos, deslocamentos e limites simulados não são instruções de regulagem física.
- **Preservar a escala.** Não alteramos os PDFs. A ampliação de 0,06% aplicada à câmera B no 27 não é ajuste de impressão. A R03 de ajuste óptico mede 1.100 × 120 mm. O nome distingue essa arte de outra prova R03 do teste 11. A R01 mede 1.066,8 × 240 mm e a R20 mede 1.066,8 × 600 mm.
- **Separar reconhecimento e cor.** O marcador é legível em condições nominais. Das 288 amostras digitais do IT8, 34 excedem a gama sRGB. Uma impressão pode alterar cor e contraste. O estudo não autoriza gravar uma calibração de cor baseada nessa cópia.

## Arquivos e repetição

Abra [teste10.html](serie9/teste10.html) localmente para comparar os sinais em A e B. Os relatórios detalhados estão em [9 e 10](serie9/README.md), [11](serie11/README.md), [27](serie27/README.md) e [Maintenance](serieSM/README.md). O ZIP inclui os três PDFs de entrada na raiz da pasta. No repositório, as folhas ficam na pasta provas do mesmo projeto.

Use Python 3 sem otimização e execute python conferir.py nesta pasta para conferir a integridade e os resultados arquivados sem precisar dos programas proprietários. A verificação não repete a emulação. A reprodução com os binários exige cópias locais da instalação, dos volumes da imagem HP e dos dados indicados nos relatórios. Não distribuímos esses originais. O SCANtest usado é a build 02885 da pasta Contex. A versão 02747 é a do aplicativo Scanner Maintenance dessa imagem, não outra build do SCANtest.
