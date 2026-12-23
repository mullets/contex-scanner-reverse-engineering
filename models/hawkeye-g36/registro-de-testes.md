# Registro de testes – Hawk-Eye G36 (HC68A)

Diário de bancada. Uma linha por teste: data/hora, o que foi feito, resultado, rótulo (FATO/MEDIDO/RELATO/DEDUÇÃO). Conferir aqui antes de propor um teste.

## Situação inicial (antes de 17/dez/2026)

- **RELATO** (e-mails de 6/dez): o G36 **só liga depois de reconectar** um conector de energia, como o 815mfp fazia. Qual conector: ainda não anotado.
- **RELATO** (17/dez, 00h16): o G36 **tem erro de câmera**.
- **FATO**: até agora o G36 foi usado só como referência de medida para o 815mfp. Nenhum teste de diagnóstico foi feito nele.
- **FATO**: a "folha do Hawk" (6799D171) está com a CAMP.

## Conclusões até agora

- **FATO**: o G36 **conversa com o PC por USB** e o WIDEsystem o reconhece como "HAWK-EYE G36 (USB)". Logo a controladora (SUF), o firmware e a IMG estão rodando.
- **DEDUÇÃO**: 40-76 vem primeiro. A SUF tenta carregar a configuração no FPGA da placa da câmera (CBM) e o pino DONE do FPGA nunca sobe. Sem FPGA configurado, a câmera não responde, e daí sai o 40-35. O defeito está **na CBM, na alimentação dela ou no cabo SUF↔CBM**.
- **A confirmar**: o firmware 79 foi gravado neste scanner recentemente? A configuração do FPGA da câmera vem no pacote de firmware; um firmware errado ou gravação incompleta também daria 40-76.

- **DEDUÇÃO (17/dez 00h29)**: o molex da SUF é a entrada de energia da controladora. Pelo guia, por ele (ou junto dele) entram o 5,3 V e o 12 V da SMPS. O 3,3 V vem da LMF. É o mesmo quadro do 815mfp: lá, reencaixar o J18 da SUCF01 fazia ligar, e a fonte ATX resolveu de vez. Duas hipóteses: (a) a SUF trava quando os trilhos sobem devagar ou fora de ordem, e o reencaixe a quente dá uma subida rápida; (b) mau contato no próprio molex (pino oxidado/frouxo).

## Testes

| Data/hora | Teste | Resultado | Rótulo |
|---|---|---|---|
| 17/dez 00h18 (foto `fotos/2026-12-17-widesystem-erros-camera.png`) | WIDEsystem, aba Status, scanner "HAWK-EYE G36 (USB)" | Scanner mode "Not Ready. Error detected"; Original "Not ready. Original position unknown". Mensagens: **100-40076 CBx, FPGA CB done error** e **100-40035 CBx, Camera A not found**. Na área de trabalho do PC há um arquivo `fw60079-13…` (o pacote do firmware 79) | FATO (foto) |
| 17/dez 00h25 | Relato do Rafael | Para o G36 ligar, foi preciso **tirar e pôr o molex da placa** várias vezes, como no 815mfp. Ele acredita que o defeito é de **alimentação**. Qual molex: **o da placa-mãe (SUF)** (resposta 00h29) | RELATO |
| 17/dez | Leitura dos manuais | FSG/TSG e FSG/MTM (mesma família): para 40-35 a 40-50 e 40-75/40-76, a sequência é **lâmpada acesa? → SCANtest Test 7 → conectores bem encaixados → cabos não trocados → tensões nas placas → trocar a placa da câmera**; ordem de suspeita: CBx, SUx, cabos | FATO (manual) |


## 23/12/2026 — evidência fotográfica e reconhecimento pelo Scanner Maintenance

| Evidência | Observação | Classificação |
|---|---|---|
| IMG_6640.jpeg / IMG_6641.jpeg | Unidade aberta e placa CBM com etiqueta CBMB01(C); uma única montagem óptica central e uma câmera, também confirmada pelo operador | FATO fotográfico / RELATO |
| IMG_6651.jpeg / IMG_6659.jpeg (par de fotos) | Controladora SUF: etiqueta SUFD01(B) sobre FPGA Altera APEX; chips com etiquetas SUF 001-2, 002-1 e 003-1; quatro conectores multipinos alinhados e desocupados no instante da foto; conector J21 na parte superior. Pinagem e destinação de cada conector ainda não confirmadas | FATO fotográfico / NÃO VERIFICADO |
| Mesmo par de fotos | Scanner Maintenance exibe 55-105: equipamento reconhecido (booted) há 2 minutos, recomendação de aquecimento mínimo de 1 hora antes de manutenção. Não há imagem do status atual WIDEsystem nem resultado de scan | FATO fotográfico |

A ligação precisa ser remontada e conferida **com alimentação desligada** antes de energizar. Não presumir que os quatro conectores representam quatro câmeras físicas. Não trocar posições de flats ou alimentação pela aparência; identificar etiquetas e destinos com o equipamento desligado.

Próximos passos: após fechar o equipamento e confirmar estabilidade, respeitar a hora de aquecimento, fotografar o WIDEsystem Status (em particular se 100-40076 e 100-40035 continuam), registrar versão do firmware e do Scanner Maintenance, abrir SCANtest em diagnóstico somente leitura, verificar a topologia de câmera e preservar backup de parâmetros restaurável. Nenhum comando destrutivo ou gravação de calibração da R12 LAB.

As imagens originais foram fornecidas pelo operador; este registro textual não redistribui as fotografias.
