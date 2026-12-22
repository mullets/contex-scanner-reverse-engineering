# SCANtest 02885 · Repetição do teste 27

A R03 é o alvo de ajuste óptico deste ensaio. A R01 é usada no foco. A R23 e a R24 são provas de alinhamento e entram aqui como controles. Nos quatro cortes de cada uma, a sequência dos sinais entregues ao teste 27 foi idêntica à da R20. As três folhas pararam em 13 nas duas seleções de câmera. A comparação abrange apenas os cortes simulados.

| Entrada óptica | Seleção A | Seleção B |
|---|---|---|
| R03 nominal com ajustes habilitados | 54, OK/OK | 54, OK/OK |
| R03 nominal sem movimentos | 54, OK/OK | 48, aguarda ampliação |
| R03 com desvio positivo e sem movimentos | 37 | 48 |
| R03 após ajuste conjunto, sem mover novamente | 4 de 4 em 54, OK/OK | 4 de 4 em 54, OK/OK |
| Referência HP .CON reproduzida sem movimento | 52, aguarda ajuste fino | 48, aguarda ampliação |
| R01 usada no lugar da R03 | 46, código 4 | 46, código 4 |
| R20, R23, R24 em 340, 508, 528 e 560 mm do topo | 13 nos 12 controles | 13 nos 12 controles |
| Branco uniforme | 13 | 13 |

OK/OK designa os dois recursos 0x18A6 observados em 54. O campo camera identifica qual câmera foi selecionada. Uma leitura positiva selecionando A não basta para validar a regulagem de B. Os 104 percursos incluem ensaios negativos e variantes de um mesmo arquivo. Houve 67 chegadas a 54 e 66 pares OK/OK. O caso menor_A, com redução horizontal de 0,1%, chegou a 54 com indicação de ajuste para B. Para a referência da HP foi usado o sinal .CON na aquisição óptica e a R01 nas etapas de foco. O .CON é estático. Ele superou 46 com código 3 nas duas seleções, porém o modelo interrompe a espera após 24 leituras na mesma etapa de ajuste.

## Regulagem simulada

- As séries pp, pn, np e nn variam o sinal dos deslocamentos iniciais de A e B. Para p foram usados +0,30 mm em X, +0,50 mm em Y e uma inclinação de +0,60 mm a 205 mm do eixo. Para n os sinais foram invertidos. Na simulação do teste 9, o desfoque gaussiano na R01 diminuiu de 0,120 a 0,050 mm. O primeiro conjunto de três indicações OK ocorreu na leitura 11 ou 12. O teste 10 conferiu as ordenadas exibidas, sem divergências.
- Mantivemos as posições ao trocar de câmera e reiniciamos o assistente por seleção. Em B, seis passos de ampliação simulada de 0,01% levaram o desvio de 0,5503902 a 0,0837668 ou 0,0843048. A tolerância da etapa 48 é 0,1. A posição da projeção variou por incrementos de 0,05 mm em X, 0,10 mm em Y e 0,12 mm a 205 mm para inclinação. A conferência posterior sem movimentos preservou os dois OK nas oito seleções.
- refino.csv registra oito verificações extras após a correção experimental de assimetria de SWU em B, com passo de +0,10 mm em pn, −0,10 mm em np e zero nos demais. Os quatro pares permaneceram com foco OK e sem divergências no traçado. As verificações da etapa 54 foram positivas nas duas câmeras.
- Os casos acoplado e reverso, com desfoque inicial de 0,120 mm aplicado também à R03, pararam em 13. Os 28 percursos com sinais opostos e desfoque de 0,050 a 0,110 mm chegaram a 54. São condições virtuais sem equivalência medida com o giro de parafusos, o suporte ou o foco do aparelho.

O motor x86 é o mesmo da pasta serie27. A DLL foi protegida contra escrita e conferida com o arquivo de origem. O início da origem de A em zero e o deslocamento de 400 amostras na busca são verificados nos registros. Os canais são calculados sobre um perfil do PDF rasterizado a 1.200 ppi. Sensores, aquisição, transporte e respostas mecânicas são simulados. Não houve ensaio físico, comunicação FireWire real ou gravação de calibração. A R03 é um molde experimental para o suporte óptico.

## Reprodução

Com Python padrão, execute o verificador em modo normal para conferir os CSVs sem os binários. A coluna sha256_sinais resume os registros ordenados de cada aquisição, incluindo etapa e hashes dos dois canais.

    python re27/verificar.py

Para repetir a emulação, prepare os mesmos originais e dependências de serie27 e serie9. Use as pastas irmãs serie27, serie9 e alvo. Os PDFs R23 e R24 ficam em alvo e a referência G6C2W42_OpticalAdjustpattern.CON na raiz, junto da R01, R03 e R20. Os comandos seguintes partem dessa raiz. O modo --gerar valida os registros JSON locais da emulação antes de construir os dois CSVs principais.

    export EDICAO=02885 OPENBLAS_NUM_THREADS=1
    python re27/lote.py nominal HP R23preto R23regua R23diag R23malha R01 R20preto R20regua R20diag R20malha branco mecanica inverso fixo controle centro vertical menor maior acoplado reverso
    python re27/lote.py R24preto R24regua R24diag R24malha
    python re27/lote.py pos050 neg050 pos060 neg060 pos070 neg070 pos080 neg080 pos090 neg090 pos100 neg100 pos110 neg110
    python re27/par.py
    python re27/refinar.py
    python re27/verificar.py --gerar
    python re27/verificar.py
