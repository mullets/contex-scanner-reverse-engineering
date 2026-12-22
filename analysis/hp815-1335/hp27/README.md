# HP 815mfp • Teste 27 com componentes recuperados do CD 1

**A R03 não passou na emulação.** A referência G6C2W42 falhou no mesmo ponto. Este resultado não autoriza impressão nem determina se o scanner físico rejeita a folha.

## Recuperação

O CD HP80_CD1.iso de 735238144 bytes contém CDR00001.GHO. O extrator fornecido lê os blocos zlib diretamente da ISO e descomprime as unidades NTFS em LZNT1 quando necessário. Os nove arquivos extraídos coincidem por SHA-256 com os registros anteriores em hashes.txt, incluindo CamAdjWz.dll, ctx_scan_2000.dll, CtxScsi.dll, ctxhp.inf, scsiscan.sys, sbp2port.sys, 1394bus.sys, ohci1394.sys e 6G_1335.fir. O CD 2 não é necessário para esses nove arquivos. As cópias do XP SP3 independente têm outros hashes e ficaram fora desta série. Os códigos exclusivos dos fabricantes permanecem fora do repositório.

O FIR confere em 28150 registros HEX. A imagem de trabalho preenche lacunas com FF conforme [estudo anterior](../transporte27). Isso é uma hipótese sobre a flash e não altera o FIR original. Não instalar os componentes para reproduzir a análise.

## Caminho de dados

Executamos trechos dos binários em Unicorn x86. A DLL do assistente decide o percurso a partir da validação em 10007343. O código executável da DLL e o arquivo são comparados com o original. As importações de ambiente e os eventos da interface são simulados. Os endereços estão em hexadecimal.

1. A biblioteca ctx_scan_2000 prepara o descritor. CtxScsi de 100031B8 a 100031E8 prepara DeviceIoControl com código 190012h e 44 bytes de entrada.
2. Para comandos de dez bytes, scsiscan de 116D1 a 1170C valida o descritor e aplica o comprimento via 1083C. A alocação de kernel é simulada. O modelo usa limite de 65536 bytes e 17 páginas. Comandos de seis bytes passam diretamente à cópia.
3. A rotina de sbp2port entre 15911 e 15946 copia o comando para a área de doze bytes do ORB, com o bloco de requisição montado em memória simulada. O comando 44 dos casos que atingem a decisão é SEND 80/01. Seu comprimento de CDB muda de zero para um pelo tamanho do descritor. O efeito do byte adicional no dispositivo não foi simulado. Cada uma das 15 diferenças observadas corresponde a esse comando.
4. Os campos de comando do ORB de 83/04 e FF/02 alimentam o código do firmware. O build 1335 devolve os limites e prepara as respostas de comprimentos. Os tamanhos de entrada vêm dos perfis ou dos controles indicados. Para FD usamos modo de firmware 2 e para FC usamos 4. A tentativa de usar diretamente o modo interno 1 da DLL deu 21360 bytes para RGB, incompatível com os 64080 dos dumps. A correspondência escolhida reproduz os comprimentos, mas ainda precisa de confirmação em uma captura do barramento.
5. Os drivers ohci1394 e 1394bus foram recuperados e verificados. Não executamos o kernel completo, DMA, login SBP-2 ou transações físicas. A seleção de descritor, os sensores, as respostas de conclusão e o movimento do papel permanecem modelados. Não houve gravação no scanner.

## Origem de A

A amostra ativa de A é 676 na R03. O bloco de A começa no índice 0. A DLL zera EDI em 10019DC3 e grava em 10019E9F. Na segunda passagem zera ESI em 1001A055 e grava em 1001A105. A rotina 10025B40 converte o tamanho de A de bytes para amostras em RGB. Esse comprimento determina o início de B.

No primeiro percurso RGB padrão, 1001A5AE lê 676 de +3C. ECX chega a 2378. A instrução seguinte em 1001A5B3 recarrega EAX com o início do bloco de +34. O teste em 1001A5D6 deixa ZF ligado. A escrita intermediária não muda as flags. 1001A5DC desvia para 1001A89E e grava estado 6. Os estados 6 e 7 impedem a entrada em 1001B216. O valor de SWU permanece em −1. Não houve escrita externa na origem.

A alteração experimental da divisão FF/02 em −30, −1, +1 e +30 amostras preservou o total e o perfil. A origem B mudou para 10650, 10679, 10681 e 10710. A origem A permaneceu em zero e os primeiros ativos em 676 e 11646. São controles sintéticos, não medições do scanner. O desvio observado decorre do caminho da DLL. Não está demonstrado se o equipamento real segue esse mesmo caminho.

## Resultado e reprodução

32 execuções, 1160 comandos e 662 leituras de imagem. Dez casos RGB da R03, quatro controles de divisão e uma referência RGB chegaram por 11, 12, 14, 15 e 17 a 1000CDA9. Os demais 17 encerraram na 13 sem decisão da etapa 17. As variações estáticas e de avanço curto seguem o [ensaio de buffers](../fw27). O teste não digitaliza fisicamente toda a folha.

Com Python 3, dissect.util, Unicorn, PyMuPDF, NumPy e SciPy, a partir da pasta que contém hp27, os dois dumps, a R03 e a referência CON indicados em hashes.txt, execute sem -O em diretório novo.

    python hp27/recuperar.py HP80_CD1.iso
    cp orig/6G_1335.fir orig/CamAdjWz.dll .
    python hp27/hex1335.py
    OPENBLAS_NUM_THREADS=1 python hp27/banco.py
    python hp27/verificar.py

O último comando também funciona isoladamente com a biblioteca padrão, arquivo.py e trace.json.gz.b64. origens.csv mostra os registradores antes da instrução indicada. 4294967295 representa −1. comandos.csv separa a solicitação inicial, o CDB do XP e o campo de comando do ORB. resultados.csv distingue reprovação de encerramento sem decisão.
