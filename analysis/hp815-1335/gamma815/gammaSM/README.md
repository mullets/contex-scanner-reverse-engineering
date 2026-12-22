# Aquisição IT8 no Scanner Maintenance 02747

O SM pediu **424 × 424 dpi, 24 bits, gama 1,0** nos dois modos, tanto no início do cálculo quanto no da verificação. Este ensaio mede os pedidos de aquisição. Ele termina logo após a chamada SCAN e não decide se a folha é aceita. A imagem física, a curva óptica do sensor, o retorno do scanner e o resultado colorimétrico ficam fora deste ensaio.

## Evidências

* `perfis.csv` reúne 38 combinações do firmware 1335. Os dois perfis HP 815mfp, índices 38 e 39, e seletores de placa de 0 a 18 produzem C1[0x42] = 79, C1[0x44] = 3, C3[8..11] = 424 e C4[36..39] = 4096. O ensaio executa os trechos de seleção e 0x43A318 do firmware, depois 0x42CB80 do SM. Os seletores representam entradas de software e não comprovam 19 placas físicas distintas.
* `capturas.csv` contém quatro séries com quatro inícios cada. A ordem escolhida exercita cálculo 1 e 2 e verificação 1 e 2 sem recomeçar o objeto. As duas primeiras séries usam os perfis 38 e 39 com o tipo de hardware simulado 3. A terceira usa tipo 1 e muda o byte 68 da janela de 25 para 100. A última testa o seletor de gama em condição artificial. Nenhuma série executa a máquina de estados inteira do assistente.
* `variacao.csv` isola 0x42EB40. O contador global em 0x464F94 avança módulo 10 antes de calcular Y. Com dispositivo +0x3C igual a zero, a sequência começa em 1201, passa por 1209 e retorna a 1200. O controle com +0x3C igual a um preserva Y = 1200. Outras chamadas anteriores podem mudar a fase inicial.

## Caminho executado

O ponto de partida é 0x440B50 no cálculo ou 0x43EF70 na verificação. Os dois passam por 0x43DDB0, pelo trabalhador 0x4339A0 e pelo modo de aquisição 1 em 0x402050. A rotina 0x42D2C0 lê a resolução na C3. Em 0x402770, o SM prepara a gama 0x42DC70, a janela 0x42ED70 e a aquisição 0x42F910. A captura dos argumentos da API ocorre antes de retornar sucesso simulado. A execução termina em 0x402AC8.

O SEND FA/02 antecede o SEND 03/00. No estado sintético usado, FA/02 leva três valores iguais a 255 e 276 nos modos 1 e 2 do cálculo, respectivamente. Na verificação aparecem 254 e 276 e um WRITE BUFFER 01/07 com a matriz identidade inicializada para o ensaio. Os valores FA/02 e a matriz dependem dos dados de calibração e não representam parâmetros medidos no scanner.

A tabela de gama do SEND 03/00 tem 12.288 bytes. Os três canais são idênticos. Com gama 1 cada posição i gera a parte inteira de i/16. Ao ligar artificialmente o byte +0xA81 antes da primeira leitura, a gama passa a 2,2 e cada posição gera a parte inteira de 255 × (i/4095) elevado a 1/2,2. A potência se aplica só à fração. A rotina apaga o byte e as três leituras seguintes voltam à gama 1. As colunas de hash permitem conferir tanto um canal quanto o envio completo.

O construtor zera o seletor em 0x401F47. A escolha ocorre em 0x4028D0 e a limpeza em 0x402913. Esses são os três únicos acessos explícitos encontrados pelo deslocamento +0xA81. O monitor de escritas da emulação confirma os zeros nas rotas percorridas. A chave BasicCalibration/UseNativeColor em 0x40D1C3 alimenta o campo +0x31 da configuração. Não foi identificado vínculo de uma chave INI com o seletor de gama. Um acesso indireto na interface fora dos trechos executados continua possível.

A janela mede 79 bytes, dos quais 71 compõem o descritor. Os campos inteiros de resolução e posição estão em ordem de byte mais significativo primeiro. X = 3960, Y nominal = 1200, largura = 9600 e altura = 8400 em unidades de 1/1200 de polegada. O campo de composição é 5 e a profundidade é 24. O parâmetro de SCAN é um byte zero.

## Reprodução

Para conferir os CSVs com Python 3, execute `python verificar.py`. A verificação calcula as duas tabelas independentemente, confere hashes e decodifica os campos da janela.

Para repetir a execução, instale Unicorn 2 para Python, NumPy e pefile. Coloque `SM.exe` e `it8data.it8` da versão 02747 nesta pasta e `1335ff.bin` no diretório imediatamente acima. Execute nesta pasta `python medir.py` seguido de `python verificar.py` sem a opção de otimização. Os programas validam os hashes de entrada. A referência IT8 é exigida pela infraestrutura comum e não é processada até o ponto de parada.

O carregador conserva o código executável do SM com proteção contra escrita. O ensaio simula o sistema operacional, a interface, o agendamento do trabalhador MFC, os resultados do transporte e os dados de identificação de geração 6 com revisão 1335. Entre SET WINDOW e SCAN, 0x42DA90 lê o estado via READ 0x80. O transporte simula a presença de folha por uma resposta de 21 bytes com o bit 3 do byte de índice 6 ligado. Isso evita uma chamada adicional de posicionamento em 0x42DE57. Os auxiliares 0x4393B0 e 0x43A960 são omitidos. A classificação da folha é uma condição inicial. A área dos pixels é reutilizada a cada início truncado. As páginas C1, C3 e C4 são geradas pelo firmware e inseridas na memória do dispositivo simulado. Os registros são argumentos do SM na fronteira com a API, não tráfego coletado de um cabo FireWire.
