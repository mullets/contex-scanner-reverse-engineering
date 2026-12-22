# Scanner Maintenance 1.1 build 02747 • Ajuste e verificação de cor

O executável e o IT8 originais da instalação HP V8.0 ficam no computador de ensaio. Os scripts verificam os SHA-256 completos. O alvo nominal é o 815mfp/4200, geração 6, duas câmeras, largura declarada de 42 polegadas, transporte centrado e janela da classe 2. As imagens são sintéticas. O leitor do marcador usa cinza em 200 ppi e o localizador de amostras recebe RGB. Não há digitalização da prova impressa.

## Percurso verificado em blocos

1. Em marcador.py, após construir o descritor em 0x40C370, o trecho 0x423DA3 a 0x424877 faz a leitura e, quando aplicável, o processamento posterior dos campos. O ensaio usa o ramo sem conversão nativa de cor. Para os casos V2, 0x43FE52 a 0x440185 confere o descritor com o indicador de dispositivo simulado em zero. Há uma verificação separada na pasta limiar até 0x424111 que também exige os quatro indicadores 1111. Versão isolada não basta. O marcador indica IT8DATA.it8, branco Lab (95, 0, 0) e preto (21, 0, 0). Esses números são informações da arte de prova. Papel e tinta não foram medidos.
2. O campo de classe +0x4658 do assistente e a versão do marcador são campos distintos. O teste usa o caminho de classe 2 do assistente, também observado em 0x4443DB e 0x444682. A aquisição simulada tem origem X 83,82 e Y 25,4 mm. O código mede 312 retângulos na janela de 203,2 × 177,8 mm. As 264 cores e 24 cinzas, estes medidos duas vezes, ocupam uma matriz 16 × 24 × 3 de doubles com posições de reserva. O script transfere essa matriz para +0xA628 do objeto de cor. A R20 parou na localização nas três curvas, sem forçar coordenadas ou preencher o objeto com uma referência.
3. smcore.py executa os inicializadores globais, o construtor 0x409920, o carregamento do nome em 0x40A0A0 e o construtor 0x447FD0, incluindo 0x448270 e 0x448680. Uma emulação preliminar tratava o construtor como serviço de arquivo. A rotina recebia zero parâmetros livres, escrevia em uma posição de guarda em 0x44BDFD e entrava em 0x44AEAF. As matrizes ficavam nos valores iniciais. Com o construtor original, 0x448680 configura seis parâmetros, não houve entradas no caminho de guarda inválida e os coeficientes variaram com a imagem. Nenhum coeficiente inicial ou final foi corrigido manualmente. Só os resultados da execução corrigida integram as tabelas.
4. Os três padrões da seção Normalization foram lidos das constantes do programa. NTSC_G5 vale 214, SRGB_G5 vale 232 e MaxALE vale 20. O arquivo de configuração do equipamento do usuário pode substituir os padrões. No trecho do assistente a partir de 0x4414F2, 0x40B240 faz a normalização e 0x40A980 calcula a matriz. O leitor consome 302 linhas do IT8 original, incluindo 288 amostras. O ensaio observa a faixa de −2 a 2 para os nove coeficientes. As 18 matrizes foram aceitas nesse ponto, 0x4416B1 ou 0x4417EE.
5. A bancada modela o retorno do scanner multiplicando o vetor RGB de cada pixel pela matriz 3 × 3 calculada, arredondando e limitando cada canal a 0–255. Há também uma releitura sem a transformação, uma com ruído gaussiano de σ 3, uma com piso de 60 + 0,52 × I e outra com a faixa 60 a 190. O localizador é chamado de novo em cada imagem. O modelo de aplicação da matriz é uma hipótese. Não reproduz a cadeia de LUT, exposição e digitalização do firmware real.
6. A partir de 0x43F38E o assistente chama 0x40B240 e 0x40AE10, depois compara o ALE de verificação ao limite em 0x43F4D9 ou 0x43F583. O primeiro valor ALE, obtido durante o ajuste, não decide a aprovação final. O campo limite20 registra o ramo efetivo do programa. Os ramos 0x43F516 e 0x43F5E0 aceitam, 0x43F4E9 e 0x43F593 recusam. A célula vazia indica que a localização falhou antes dessa comparação.

## Segunda captura com a matriz aplicada

Valores de ALE do programa arredondados a três casas. As três revisões R22, R23 e R24 deram a mesma decisão nos casos abaixo. As cores dos 288 retângulos são as mesmas da R20.

| Entrada sintética por canal | NTSC | sRGB | Resultado no limite 20 |
|---|---:|---:|---|
| RGB direto do PDF | 20,011 | 23,898 | Ambos acima |
| 255 × (I / 255) elevado a 1,6 | 7,178 | 12,392 | Ambos abaixo |
| 255 × (I / 255) elevado a 2,2 | 4,310 | 8,860 | Ambos abaixo |

As curvas foram escolhidas para medir a sensibilidade ao modo de aquisição. Não há base para dizer que alguma descreve o CCD desta máquina. Na R24 com RGB direto e segunda leitura comprimida para 60–190, a carta foi localizada, mas o ALE subiu para 28,324 e 28,838. Nas duas curvas de potência com compressão adicional a mesma localização falhou. Esses casos mostram por que a aprovação geométrica não autoriza gravar a cor. A comparação independente em corcontrole usa ΔE00, grandeza distinta de ALE.

## Escopo da execução e reprodução

O código x86 das rotinas foi mantido protegido contra escrita e conferido no final. Os pontos de integração incluem memória e bibliotecas de execução do Windows, leitura por linhas, operações de texto, operações numéricas de runtime, eventos MFC, mensagens, saída de diagnósticos, imagens e estado do dispositivo. O modelo não testa uma sessão completa de Windows XP, a placa FireWire, a estabilização da lâmpada, a resposta do papel, o salvamento ou a releitura de configurações no scanner. Nenhum valor das tabelas deve ser enviado ao hardware.

- cor.csv e matrizes.json registram R20, R22 e R23. cor24.csv e mat24.json registram R24.
- marcador.csv inclui os controles R01 e R03. refino.csv contém 4 pares de geometrias de B × 3 alturas × 3 offsets × 2 contrastes por revisão, R23 e R24. Todos os 144 casos retornaram o descritor esperado e o ramo verificado do assistente. Algumas geometrias finais se repetem.
- emenda.csv e reteste11.csv usam Stitch.dll da 02885. A rotina reproduz a junção A/B e a janela de reserva. Os critérios de bancada são fim em 0x1ACE, sem 0x765D, pelo menos duas marcas de cada lado, erro vertical até 1, resíduo absoluto até 0,75 e sem pedido de repetição. As séries pp, pn, np e nn reproduzem a regulagem da bateria anterior do teste 27. O equipamento é simulado.
- Para repetir, executar nesta pasta com SM.exe, it8data.it8 e Stitch.dll privados, obtidos por extrair.py e extrair11.py na mídia HP. Colocar também SM.exe na pasta alvo. Usar os PDFs anteriores no diretório pai, R22 a R24 em alvo e os registros de serie27 conforme o README principal. Dependências adicionais incluem pefile, dissect.util e as bibliotecas de alvo. Executar o interpretador sem a opção de desativar asserts.

    python marcador.py
    python refino.py
    python cor.py
    python emenda.py
    python reteste11.py
    python verificar.py
