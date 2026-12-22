# HP 815mfp · firmware 6G 1335 e aquisição RGB do IT8

O firmware programa uma tabela de gama para os três canais. O pedido normal do Scanner Maintenance 02747 produz uma rampa quase linear. Os comandos de branco e preto também ajustam uma tabela de linearidade separada, cujo conteúdo original depende do scanner. **A curva física completa continua desconhecida.**

## Resultados medidos no x86

Foram reproduzidas isoladamente as 16 capturas de `gammaSM/capturas.csv`, incluindo a série que liga o controle de gama no SM. Quatro ensaios adicionais separam as causas dos efeitos. Cada linha parte dos dados de fábrica e da RAM de linearidade sintética. O histórico da sequência no SM está no CSV de entrada. O ensaio de firmware reinicia a cada linha.

| Pedido do SM | Branco enviado | Branco interno | Saída da RAM para entrada 2048 |
|---|---:|---:|---:|
| Cálculo 1 | 255 | 214 | 2440 |
| Cálculo 2 | 276 | 232 | 2251 |
| Verificação 1 | 254 | 213 | 2452 |
| Verificação 2 | 276 | 232 | 2251 |

O preto foi zero em todos. A última coluna pressupõe uma rampa sintética de 0 a 4095. O controle com RAM quadrática produz 1126 no lugar de 2251 com o mesmo branco 232 e a mesma gama. Isso demonstra a dependência da tabela da unidade.

| Ensaio | LUT[512] | LUT[1024] | LUT[1536] | Diferenças em 2048 posições contra i >> 3 |
|---|---:|---:|---:|---:|
| Inicialização sem SEND 03 | 64 | 128 | 192 | 0 |
| SM com gama 1,0 | 63 | 127 | 191 | 510 |
| Controle 2,2 do SM | 135 | 185 | 223 | 2030 |

A saída em `lut.json` é a sequência normal de 4096 bytes **por canal** da porta 0x801A. Para 0 ≤ i < 2048, a fórmula exata observada é `max(0, (i-2)//8)`. Os 2048 índices seguintes contêm 255. O deslocamento de dois índices é efeito do limitador. Nada aqui prova qual índice o circuito apresenta à porta para determinada refletância.

## Caminho executado

- O firmware original reside em memória somente leitura e execução, com base 0x420000. Foram carregados os registros de inicialização e executados trechos de seleção dos perfis 38 e 39. O teste combina o perfil 38 com a placa 0 e a tabela virtual 0x4D4F90, e o 39 com a placa 18 e 0x4D5008. São escolhas de simulação. Ambos usam a tabela de transporte 0x4D4F34. O tipo de transporte do aparelho físico não foi sondado.
- O manipulador SEND 0x42FA98 recebe os campos de comando já separados na RAM. Com FA/02 chama 0x4A5EAC. Para as entradas ensaiadas 0x4A5F6C calcula `w=(214*cmd+127)//255`. O bloco de linearidade em 0x4A67BC lê as portas 0x8017 e 0x8018 e grava nelas a curva ajustada. Com preto zero, 0x4A6FA3 calcula `min(4095,max(0,(255*(L[i]-L[0])+w//2)//w))` para rampas crescentes. O script confere cada um dos 4096 valores em quatro bancos por câmera e duas câmeras. Se os pontos não mudam, 0x4A6D92 pode reutilizar a configuração anterior.
- A identidade de fábrica vem de 0x43BE18. Quando a captura inclui WRITE BUFFER 01/07/00, 0x431DF8 interpreta os nove coeficientes de 16 bits em ordem de bytes de rede e 0x43CA98 grava a matriz. O SM usou identidade para controle de transporte. Um ensaio adicional transmite uma matriz assimétrica. Os valores são emitidos por colunas, duplicados nas portas 0x8020 a 0x8025. A coluna `matriz` apresenta os valores já divididos por dois, na ordem de envio.
- Na inicialização 0x4A854C cria três rampas `i >> 4`. No SEND 03/00 o firmware exige 12288 bytes nestes perfis. 0x4762BC limita por canal a variação para 156 milésimos por índice, derivados de `(2500+8)//16`, e arredonda com `(a+500)//1000`. O script reconstrói os bytes do SM e compara o SHA-256 ao da captura antes de usá-los.
- O manipulador SET WINDOW 0x431098 processa os 79 bytes de cada janela, conserva posição, área e formato RGB de 24 bits a 424 dpi e ajusta o bloco para 103 linhas e 1048576 bytes. Os manipuladores chamados retornam zero em todos os casos. A etapa SCAN é retomada em 0x4AAC5B com o código interno 0x100 usado em 0x43577A e 0x435845. O descritor passa por 0x4766CC e 0x476E3C. O modo interno é 2, inversão zero, espaço 0 e saturação 100.
- Em 0x48410D o firmware configura a linearidade. Em 0x48411A chama 0x4829EC, que seleciona a rotina RGB 0x482AA2 e envia os índices pares da RAM seguidos por 2048 bytes 255 em cada canal. Em 0x484137 chama 0x48151C para a matriz. A execução termina em 0x48413F. Essa sequência comprova a ordem de programação dos registradores. A ordem de processamento dos pixels pela matriz e pela gama continua em aberto.

## Reprodução e limites

Use Python 3 com Unicorn 2.1.4 e o firmware local de SHA-256 `0372b6cfd1e70e23b997348962ade8cc94c47f322149af9242fdb3215258dcb1`. O firmware não integra a entrega.

```
python gamma.py /caminho/1335ff.bin ../gammaSM/capturas.csv
python verificar.py
```

O segundo comando usa só a biblioteca padrão e os três resultados locais. Confere fórmulas, hashes, controles e amostras, sem executar o firmware.

O ensaio substitui somente o registro de mensagens de 0x420F48, modela portas em memória, contador de tempo 0xF040, scanner disponível e parado, e ponteiros para configuração e transporte. O código carregado é conferido novamente ao final. Ficam fora do ensaio a inicialização completa, o agendamento de tarefas, a transferência FireWire física, a escolha inicial do comando SCAN pelo sistema operacional do scanner, a curva individual dos CCDs, os dados persistidos e o processamento de imagem no circuito. A leitura virtual dos registradores de linearidade usa uma rampa idêntica nos oito bancos ou uma curva quadrática no controle. Estes números servem para reproduzir a programação de cor e avaliar hipóteses sobre uma captura. A aceitação da folha e a calibração física precisam de evidência separada.

## Matrizes da R24

A segunda série, em `retorno.py`, pega as matrizes quantizadas pelo SM nas verificações da R24, empacota em ordem de rede e percorre o firmware para os dois perfis HP. O campo de branco, os 79 bytes da janela e o envio de gama vêm das capturas da mesma ordem. A bancada lê os valores efetivamente emitidos nas portas e divide por dois. Em saturação 100, para as matrizes deste ensaio o bloco iniciado em 0x4817C2 soma 50 antes de dividir por 100, com truncamento em direção a zero. Assim, um coeficiente negativo inteiro sobe uma unidade. Isso também ocorre se a matriz enviada já sofreu o arredondamento do SM.

| Modo | Coeficientes originais alterados | Saída normalizada |
|---|---|---|
| NTSC | −9 | −8 |
| sRGB | −27, −1, −3 | −26, 0, −2 |

`retorno.json` registra quatro confirmações. Para a simulação principal, `../gammaR24/portas.py` obtém esses valores durante a execução do SM. Também transmite as matrizes específicas de cada controle. A memória da emulação do firmware reinicia a cada verificação. O assistente conserva seu estado e a geometria durante as quatro leituras. A ordem de escrita por colunas permite reconstruir a matriz. O controle de transposição testa a incerteza sobre a aplicação no circuito.
