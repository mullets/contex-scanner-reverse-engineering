# 04 - Dá para usar o scanner Contex (SBP-2/SCSI por FireWire) sem Windows?

Pesquisa da noite de 5→6/dez/2026. Só leitura. Rótulos: **FATO** (com fonte), **DEDUÇÃO** (com base), **NÃO VERIFICADO**.

## Resumo

1. **Sim, em princípio.** O protocolo de comandos está documentado: a Contex publicou o documento FSS/ICD/005 ("Interface Control Documentation"), que cobre os scanners SCSI da **6ª geração em diante**. Nosso firmware é o 6G_1094. O mesmo documento vale para SCSI, FireWire (SBP-2) e USB.
2. Os opcodes do documento batem com a tabela de comandos achada no nosso firmware. Os códigos de erro de câmera (04/91/xx) também.
3. O Linux já faz a parte difícil: o `firewire-sbp2` reconhece a unidade, faz o login e entrega um `/dev/sgN`. Com `sg3_utils` (`sg_inq`, `sg_raw`) dá para mandar comandos à mão. No macOS antigo, a Apple oferece o `SCSITaskDeviceInterface` para esse tipo de aparelho.
4. **Não existe programa pronto.** SANE e VueScan não suportam Contex. O SDK da Contex só fala USB e rede, e só no Windows.
5. Viável escrever um programa próprio, mas **só depois** de provar que o login SBP-2 funciona no Linux (teste já previsto no roteiro de bancada). Há lacunas da 6ª geração e comandos perigosos que gravam na flash.

---

## Achados

### A. O protocolo: documento FSS/ICD/005 da Contex

- **FATO.** O repositório `MerlijnWajer/contex-scanning` tem dois ramos: `master` e `dlls`. **Não existe** ramo chamado `documentation`, embora o README fale dele. Os documentos estão no ramo `dlls`, pasta `docs/`: `Interface Control Documentation.pdf` (92 páginas, FSS/ICD/005, revisão 1.0.58, out/2018) e `LowLevelSDK.pdf` (17 páginas, SDK 14.0). Fonte: https://github.com/MerlijnWajer/contex-scanning (ramo `dlls`, conferido em 5/dez/2026).
- **FATO.** A introdução do ICD diz que ele define a interface lógica dos scanners SCSI da Contex "from generation 6 and onwards", incluindo SBP-2 (FireWire) e USB, seguindo o SCSI-2 (X3.131-1994). ICD p. 5.
- **FATO.** A tabela de comandos do ICD (p. 8) marca todos os 14 comandos como suportados na geração 6: INQUIRY 12h, OBJECT POSITION 31h, READ 28h, READ BUFFER 3Ch, RECEIVE DIAGNOSTIC 1Ch, RELEASE UNIT 17h, REQUEST SENSE 03h, RESERVE UNIT 16h, SCAN 1Bh, SEND 2Ah, SEND DIAGNOSTIC 1Dh, SET WINDOW 24h, TEST UNIT READY 00h, WRITE BUFFER 3Bh.
- **FATO.** Nota de versão do SDK no site da Contex: a documentação da 5ª geração e anteriores foi tirada do ICD; o SDK atual "suporta todos os scanners de 9ª geração e alguns outros". Fonte: https://contex.com/wp-content/uploads/2018/06/Release-Note.pdf
- **FATO.** Muitos campos do ICD trazem notas por geração ("Not defined for 6th generation scanners", "Not defined for 6th and 9th..."). Ou seja, a 6ª geração ainda é tratada no texto, com exceções marcadas.
- **FATO.** O que o ICD descreve, por comando (resumo meu):
  - INQUIRY: dados padrão (tipo de dispositivo 6, fabricante, produto, revisão) e páginas VPD 00h, C0h a C8h (firmware, autoconfiguração, resoluções, cor, câmeras, calibração, aparelho, painel) e FFh (só no modo boot). ICD p. 8-42.
  - SET WINDOW: cabeçalho + descritor de janela de cerca de 75 bytes. Resolução X/Y, canto superior esquerdo, largura e comprimento em 1/1200 polegada, composição (0 P&B, 2 cinza, 5 cor), bits por pixel, compressão (nenhuma ou RLE da Contex), velocidade, nitidez, espaço de cor etc. ICD p. 81-87.
  - SCAN: 1 byte de parâmetro (janela 0 para começar, 1 para retomar depois de pausa por buffer cheio). ICD p. 80-81.
  - READ / SEND: o byte 2 do CDB é o "código do tipo de dado" e os bytes 4-5 o "qualificador". Código 00h = imagem; 80h/00h = estado do scanner (modo, estado do original, posição, erros de ajuste e de emenda das câmeras, sensores); 03h = gama; FDh = calibração; 8Bh = rede etc. ICD p. 44-62.
  - Leitura de imagem: pedir o tamanho de buffer informado no INQUIRY; o scanner devolve o que tem e responde CHECK CONDITION com ILI; o REQUEST SENSE seguinte dá o resto. ICD p. 46-47.
  - Formato RLE para P&B: cada byte é uma corrida, bit 7 = branco/preto, 7 bits de comprimento, 0 = fim de linha. ICD p. 47.
  - Lista de chaves de sense e códigos de erro de hardware. ICD p. 75-80.
- **FATO.** O `simplescan.cpp` do mesmo repositório (exemplo da Contex adaptado) mostra a ordem usada na prática: abrir, RESERVE UNIT, OBJECT POSITION (carregar), ler estado (READ 80h/00h) até "original carregado" (30h), SET WINDOW, SEND gama, SCAN com 1 byte, ler pixels por câmera (READ FFh/02h), laço de READ de imagem, OBJECT POSITION (descarregar), RELEASE. Fonte: `simplescan.cpp` no ramo `master`.

### B. O ICD bate com o nosso firmware 6G_1094

- **FATO** (repositório, `analysis/links/03-firewire-imdb-sbp2.md` seção 4.5): a tabela de despacho SCSI do firmware tem os mesmos 14 opcodes do ICD, mais GET WINDOW 25h e GET DATA BUFFER STATUS 34h.
- **FATO** (mesma nota, seção 4.5): o INQUIRY do firmware devolve tipo 6 e 7Fh para LUN diferente de zero. O ICD (p. 8-9) diz o mesmo.
- **FATO** (strings de depuração do firmware, só lidas): "psp%c READ: %02Xh %04Xh %u" e "psp%c SEND: %02Xh %04Xh %u". **DEDUÇÃO:** código de 1 byte + qualificador de 2 bytes + comprimento, o mesmo leiaute de CDB do ICD.
- **FATO** (ICD p. 79) e repositório (`analysis/pt-BR-raw/erros.md`, seção 4.6 da nota 03): os erros de hardware de câmera usam chave 04, ASC 91h. Os dois lados batem.
- **DEDUÇÃO:** o ICD descreve o protocolo que o nosso scanner fala. As exceções da 6ª geração precisam ser conferidas campo a campo (ver Lacunas).

### C. Linux: como o scanner aparece

- **FATO** (repositório, `research/equivalentes-erros/10-firewire-codigo10.md` §2.8): o `drivers/firewire/sbp2.c` atual casa unidades com Unit_Spec_ID 0x609E e versão 0x010483. A Config ROM do scanner anuncia exatamente esses valores (nota 03, seção 3).
- **FATO** (código atual do `sbp2.c`, baixado em 5/dez/2026): depois do login o driver chama `__scsi_add_device`. A limitação de 128 kB por transferência só vale para aparelhos da lista de exceções. Fonte: https://raw.githubusercontent.com/torvalds/linux/master/drivers/firewire/sbp2.c
- **FATO:** scanners e trocadores de mídia não têm driver SCSI "de alto nível" próprio no Linux. Só são acessados pelo nó genérico `sg`. Fonte: página de manual do `lsscsi`, http://rpm.pbone.net/manpage_idpl_51858964_numer_8_nazwa_lsscsi.html ; documentação do driver sg: https://www.kernel.org/doc/html/v6.0/scsi/scsi-generic.html
- **DEDUÇÃO:** se o login der certo, `lsscsi -g` mostra uma linha do tipo "scanner" com um `/dev/sgN`. Não aparece `/dev/sdX`.
- **FATO:** o `sg_raw` (sg3_utils) manda qualquer CDB de 6 a 256 bytes, com dados de entrada ou saída. Fonte: https://manpages.debian.org/testing/sg3-utils/sg_raw.8.en.html
- **FATO:** o mantenedor do FireWire no Linux (Takashi Sakamoto) se comprometeu a manter o suporte até pelo menos 2029. Fonte: https://www.phoronix.com/news/Linux-6.18-Firewire
- **DEDUÇÃO:** quando o Linux manda o INQUIRY logo depois do login, o temporizador de ~20 s do firmware ("sem comando, reset de barramento", nota 03 §4.2) para de disparar. Um programa que fica parado muito tempo sem comandos pode ver resets; nesse caso basta mandar TEST UNIT READY de tempos em tempos. **NÃO VERIFICADO.**

### D. macOS

- **FATO:** o driver SBP-2 da Apple (`IOFireWireSerialBusProtocolTransport`) casa com Command_Set 66776 (= 0x104D8) e Command_Set_Spec_ID 24734 (= 0x609E). São os valores da ROM do scanner. Fonte: `Info-IOFireWireSerialBusProtocolTransport.plist` em https://github.com/apple-oss-distributions/IOFireWireSerialBusProtocolTransport
- **FATO:** para aparelhos de outros tipos, "such as scanners", a família SCSI da Apple oferece o `SCSITaskDeviceInterface`, que deixa um aplicativo ser o driver do aparelho. Fonte: Apple, *SCSI Architecture Model Device Interface Guide* (cópia espelhada): https://leopard-adc.pepas.com/documentation/DeviceDrivers/Conceptual/WorkingWithSAM/WWS_SAMDevInt/WWS_SAM_DevInt.html
- **FATO** (repositório, `research/projetos-abertos/hackaday.md`): o macOS 26 Tahoe tirou o FireWire.
- **DEDUÇÃO:** no iMac branco (FireWire TI, macOS antigo) um programa em C com `SCSITaskDeviceInterface` poderia mandar os mesmos comandos. Em Mac novo, não. **NÃO VERIFICADO:** se o macOS antigo faz o login e publica o nó SCSI para um tipo 6 sem driver do fabricante.

### E. Software pronto: não há

- **FATO:** VueScan 9.8.60 (18/nov/2026) lista 42 fabricantes; Contex, Vidar e Colortrac não estão entre eles. Fonte: https://www.hamrick.com/vuescan/supported-scanners.html . A lista HP do VueScan não tem DesignJet (repositório, `research/equivalentes-erros/03-alemao.md`).
- **FATO** (repositório, `10-firewire-codigo10.md` §2.8): a lista de aparelhos do SANE não tem Contex, Vidar, Colortrac nem HP DesignJet. http://www.sane-project.org/sane-mfgs.html
- **FATO:** o SDK atual da Contex "supports only USB and network connected CONTEX scanners", em Windows 7 a 10. `LowLevelSDK.pdf` p. 4.
- **DEDUÇÃO:** o caminho do `contex-scanning` (WINE + DLL da Contex) não serve para o 815mfp: a DLL não fala FireWire.
- **FATO (achado novo):** existe um projeto aberto recente, **Open.NEXT** (`Axotopia/contex_scanner_open`, GPL-3.0, último commit 5/nov/2026). Ele controla um Contex HD Ultra i4250s (9ª geração) no Ubuntu, **por Ethernet**, sem software da Contex. Usou o ICD e o SDK do `contex-scanning` como referência e captura de tráfego para o resto. Faz calibração das 5 câmeras no próprio PC. Bloqueia no código as gravações de WRITE BUFFER que vão para a flash. Fontes: https://github.com/Axotopia/contex_scanner_open e https://axoworks.com/articles/ai-and-the-ecology-of-e-waste (29/out/2026).
- **DEDUÇÃO:** o Open.NEXT não serve direto para o 815mfp: o transporte é TCP/UDP e usa CDBs de 16 bytes com particularidades da rede. Mas a camada de protocolo dele (`ctx/proto/`: CDBs, janela, sense) é separada do transporte (`ctx/net/`). Trocar o transporte de rede por um transporte `sg` (ioctl SG_IO) é um caminho plausível.

---

## Seria viável um programa próprio?

**DEDUÇÃO, com base nos achados A-D:** sim, desde que o login SBP-2 funcione. O trabalho é de software comum (Python ou C no Linux), não de engenharia reversa pesada, porque o protocolo está escrito.

### Comandos necessários, em ordem (fonte: ICD + `simplescan.cpp`)

| Passo | Comando | Onde está documentado | Risco |
|---|---|---|---|
| 1 | TEST UNIT READY (00h), REQUEST SENSE (03h) | ICD 3.13, 3.7 | nenhum |
| 2 | INQUIRY (12h) padrão e VPD 00h, C0h, C1h... | ICD 3.1 | nenhum |
| 3 | READ 80h/00h (estado do scanner) | ICD 3.3.11 | nenhum |
| 4 | RESERVE UNIT (16h) | ICD 3.8 | baixo |
| 5 | OBJECT POSITION (31h), carregar papel | ICD 3.2 | move papel |
| 6 | SET WINDOW (24h) | ICD 3.11 | baixo |
| 7 | SEND 03h (gama), se exigido | ICD 3.3.4, 3.10 | baixo |
| 8 | SCAN (1Bh) com 1 byte = 0 | ICD 3.9 | move papel |
| 9 | READ 00h (imagem) em laço, tratando ILI/sense | ICD 3.3.1-3.3.3 | nenhum |
| 10 | OBJECT POSITION (descarregar), RELEASE UNIT (17h) | ICD 3.2, 3.6 | baixo |

### Comandos proibidos até entendermos melhor

- **FATO (ICD):** WRITE BUFFER (3Bh) acessa memória não volátil; vários buffers são de FLASH (ex.: ID 4, ID 8, A0h "special flash"); o modo 101b grava microcódigo. ICD 3.4 e 3.14.
- **FATO (ICD):** SEND DIAGNOSTIC (1Dh) com código 02h põe o scanner em modo de programação. ICD 3.12.2.
- **FATO (ICD):** SEND com código FDh salva, zera ou reseta calibração na FLASH. SEND 8Bh muda IP. ICD p. 46.
- **DEDUÇÃO:** o programa deve ter uma lista de bloqueio no código, como o Open.NEXT faz. Firmware 6G_1094 e calibração da unidade são insubstituíveis.

### Primeiro teste de bancada (só leitura), se o Linux fizer login

```
sudo modprobe sg
lsscsi -g                       # procurar a linha "scanner" e o /dev/sgN
sg_inq /dev/sgN                 # INQUIRY padrão
sg_vpd -p 0 /dev/sgN            # páginas VPD que a 6ª geração implementa
sg_turs /dev/sgN; sg_requests /dev/sgN
# READ estado do scanner: código 80h, qualificador 0000h, 28 bytes
sg_raw -r 28 /dev/sgN 28 00 80 00 00 00 00 00 1C 00
```

O CDB da última linha foi montado a partir do ICD 3.3.1 (DEDUÇÃO). Byte 0 da resposta = modo do scanner (04h pronto, 05h erro); byte 1 = estado do original.

### Esforço (estimativa, DEDUÇÃO)

- Ler estado e INQUIRY: horas, com `sg3_utils`.
- Primeira imagem em cinza, sem gama nem ajustes: poucos dias a poucas semanas para quem programa em Python/C no Linux.
- Programa de uso diário (cor, P&B com RLE, recortes, salvar TIFF, tratar erros e papel preso): semanas. Calibração continua sendo feita pelo próprio scanner (ver Lacunas).

---

## Lacunas (honestas)

1. **Pré-requisito não provado:** ninguém viu ainda o Linux fazer login neste scanner. Se o login falhar (hipóteses H1-H3 da nota 03), nenhum programa resolve. O teste é o Bloco 6 do roteiro de bancada.
2. **Geração 6 incompleta no ICD:** a edição de 2018 foi escrita para a 9ª geração; a 6ª aparece só em notas. Não sabemos quais páginas VPD o 6G_1094 implementa (a string " page %02Xh " no firmware sugere que há páginas). `sg_vpd -p 0` responde isso.
3. **GET WINDOW (25h) e GET DATA BUFFER STATUS (34h)** existem no firmware e não estão na tabela do ICD. O Open.NEXT usa 34h na 9ª geração. Formato para a 6ª geração: NÃO VERIFICADO.
4. **Limite de transferência no Linux:** o ICD pede READ de imagem do tamanho do buffer do scanner. Se for maior que o limite do host, será preciso ler em pedaços. O firmware tem uma mensagem de retransmissão de buffer que sugere que leitura curta é tratada. NÃO VERIFICADO.
5. **Unidade HP:** o 815mfp pode se anunciar como "hp", não "Contex" (nota 03 §3). Se o firmware HP exige algum passo extra que o software HP faz (ex.: reserva, modo cópia), não sabemos.
6. **Calibração:** na 6ª geração a correção das câmeras parece ser feita dentro do scanner (FPGA/flash). DEDUÇÃO. O erro de câmera que aparece no scandump pode virar CHECK CONDITION chave 4 nos comandos de varredura (nota 03 §4.6). Se isso acontecer com o scanner bom, teremos de entender o motivo antes de digitalizar.
7. **Direitos:** o ICD é "propriedade da Global Scanning", liberado para avaliação técnica. Podemos ler e programar a partir dele. **Não** devemos republicar o PDF no nosso repositório; basta citar o link.
8. **Hawk-Eye G36 (Vidar Nova 36e):** não pesquisei se usa o mesmo protocolo. NÃO VERIFICADO.

---

## O que isso muda para a CAMP

1. **Fazer o teste de login no Linux antes de qualquer outra coisa** (Bloco 6 do roteiro). Usar o iMac branco (chip TI) com um Linux live, ou um PC com placa FireWire TI. Guardar `dmesg`, `lsscsi -g` e a saída de `sg_inq`. Isso decide se o caminho "sem Windows" existe.
2. **Se o login funcionar:** rodar só os comandos de leitura da seção acima (INQUIRY, VPD 00h, TUR, REQUEST SENSE, READ 80h/00h). Nada de WRITE BUFFER, SEND DIAGNOSTIC ou SEND FDh/8Bh.
3. **Guardar uma cópia local** do ramo `dlls` do `contex-scanning` (os dois PDFs) fora do repositório público, como referência de trabalho. Citar só o link no repositório.
4. **Programa próprio:** começar pequeno, em Python, com transporte `sg` (ioctl SG_IO). Estudar a camada `ctx/proto/` do Open.NEXT (GPL-3.0) como base, trocando o transporte de rede pelo `sg` e usando CDBs SCSI-2 normais. A lista de bloqueio de comandos perigosos entra desde o primeiro dia.
5. **Integração com o fluxo da CAMP:** um programa Linux pode salvar TIFF direto no QNAP e entrar no fluxo do CAMP Vision sem passar pelo Windows (DEDUÇÃO).
6. **Bônus para o HD Ultra i3650 (sem folha de calibração):** o Open.NEXT faz calibração das câmeras no PC num HD Ultra i4250s ligado por Ethernet. Vale verificar se o i3650 tem porta de rede e, se tiver, testar o Open.NEXT **só em modo leitura** antes de comprar folha nova. Compatibilidade com o i3650: NÃO VERIFICADA.
7. **Manter o plano B:** a estação Windows com FireWire TI (caminho 1 de `docs/pt-BR/sem-firewire.md`) continua sendo o caminho mais rápido para voltar a digitalizar. O programa próprio é investimento de médio prazo.

---

## Fontes

Externas (acessadas em 5/dez/2026):
- MerlijnWajer/contex-scanning, ramos `master` e `dlls` (ICD FSS/ICD/005 rev. 1.0.58; LowLevelSDK 14.0; `simplescan.cpp`): https://github.com/MerlijnWajer/contex-scanning
- Contex, nota de versão do SDK: https://contex.com/wp-content/uploads/2018/06/Release-Note.pdf
- Open.NEXT (Axotopia): https://github.com/Axotopia/contex_scanner_open
- AxoWorks, relato do Open.NEXT (29/out/2026): https://axoworks.com/articles/ai-and-the-ecology-of-e-waste
- IvanRolero/WideScan (aplicativo Windows sobre a DLL da Contex; só referência): https://github.com/IvanRolero/WideScan
- Linux `sbp2.c`: https://raw.githubusercontent.com/torvalds/linux/master/drivers/firewire/sbp2.c
- Driver sg do Linux: https://www.kernel.org/doc/html/v6.0/scsi/scsi-generic.html
- Manual do lsscsi (scanners só via sg): http://rpm.pbone.net/manpage_idpl_51858964_numer_8_nazwa_lsscsi.html
- sg_raw: https://manpages.debian.org/testing/sg3-utils/sg_raw.8.en.html
- FireWire no Linux até 2029: https://www.phoronix.com/news/Linux-6.18-Firewire
- Apple, IOFireWireSerialBusProtocolTransport (Info.plist): https://github.com/apple-oss-distributions/IOFireWireSerialBusProtocolTransport
- Apple, SCSI Architecture Model Device Interface Guide (espelho): https://leopard-adc.pepas.com/documentation/DeviceDrivers/Conceptual/WorkingWithSAM/WWS_SAMDevInt/WWS_SAM_DevInt.html
- VueScan, scanners suportados: https://www.hamrick.com/vuescan/supported-scanners.html
- SANE, fabricantes: http://www.sane-project.org/sane-mfgs.html (via repositório)

Internas (repositório local, só lidas):
- `analysis/links/03-firewire-imdb-sbp2.md` (Config ROM, LOGIN, tabela SCSI, testes no Linux/macOS)
- `research/equivalentes-erros/10-firewire-codigo10.md` §2.8; `research/equivalentes-erros/03-alemao.md`
- `research/projetos-abertos/hackaday.md`, `research/projetos-abertos/catalogo.md`
- `docs/pt-BR/sem-firewire.md`, `docs/pt-BR/hp815mfp-roteiro-de-bancada.md`
- Strings de depuração do firmware 6G_1094 (só lidas; arquivo não publicado)
