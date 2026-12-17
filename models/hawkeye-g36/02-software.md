# 02 – Software, drivers e firmware do Hawk-Eye G36 (HC68A)

Os arquivos da Contex **não** ficam no git. O script `tools/pacote-hawkeye-g36/baixar_pacote.sh` baixa todos dos servidores oficiais na sua máquina.

## 1. O que a Contex oferece para o G36

| Item | Versão | Data | Rótulo |
|---|---|---|---|
| Firmware | v79 build 1345 (`fw60079-1345.zip`, na pasta "HD Ultra" do servidor) | jun/2008 | FATO |
| WIDEsystem (driver + utilitários) | 3.6.3 build 26795 | jan/2009 | FATO |
| Scanner Maintenance (calibração) | 2.1 build 3185 | out/2005 | FATO |
| Manual do operador | edição ago/2006 (`Opguide_WFS_600`), a primeira que cobre o HC68A | 2006/2007 | FATO |
| Sistemas | Windows **32 bits**: 2000, XP, Server 2003, Vista. Mac PowerPC 10.2.8–10.4 só por FireWire | — | FATO |

Fonte: https://contex.com/support/hawkeye/

## 2. Versões mais novas que podem servir

- **FATO**: a página de serviço da Contex lista o **SCANtest 7.9.6 build 44461** cobrindo o **HAWK-EYE G36 (HC68A)**, e diz que a compatibilidade com 64 bits vale para a "série G (incluindo G600, G25, G18, **G36**)". https://contex.com/support/service-information
- **FATO**: o Scanner Maintenance **2.4.2 build 44461** (mai/2012) roda do XP ao Windows 7 de 32 e 64 bits. A versão 2.1.2 corrigiu "scanner não detectado depois de Erase Parameter Block".
- **NÃO VERIFICADO**: se o SM 2.4.2 aceita o HC68A. O procedimento da AKAD para o G36 mostra telas do SM **2.3.2**, então algo acima de 2.1 funciona.
- **FATO**: o SM 2.1 **não traz perfil ICC para a CBMA** (câmera do G36), só para CBCA, CBEA, CBFA, CBIA e CBKA. Prefira um SM mais novo.
- **FATO**: WIDEsystem 3.8.1 e 3.9.1 já listam **Windows 7 Professional 32 bits**; as notas não trazem lista de scanners.
- **FATO**: WIDEsystem 5.0.1 build 61487 é marcado "Final XP Edition" (jan/2015). Nas notas do 5.7.3, o G36 já não aparece.
- **FATO**: a Contex UK põe o HC68A na lista de **não compatíveis com Windows 11**.

**Ordem de teste sugerida** (já está no pacote):
1. **Windows XP SP3 32 bits** + WIDEsystem 3.6.3 (a combinação oficial). O iMac branco com XP serve.
2. Windows 7 32 bits + WIDEsystem 3.9.1; se não reconhecer, 3.8.5 → 3.7.0 → 3.6.3.
3. Windows 7 **64 bits**: só com o driver `ctxwia.inf` 4.4.0.49877 (2013) instalado à mão. NÃO VERIFICADO no G36.

## 3. USB: o caminho sem o problema do FireWire

- **FATO**: o G36 tem **USB 2.0** na placa IMG (480 Mbit/s; funciona em USB 1.1, só mais lento). Instale o WIDEsystem **antes** de ligar o cabo.
- **FATO** (banco Treexy, `ctxwia.inf`): IDs USB da Contex, fabricante `0CEF`:

| ID | Significado |
|---|---|
| 0CEF:0050 | Scanner Contex (firmware rodando) |
| 0CEF:0051 | Scanner com marca Vidar (Nova 36e) |
| 0CEF:0000 | Scanner em **modo boot** (firmware parado) |

- **Teste sem driver e sem gravar nada**: ligar o USB num PC com Linux em pendrive e rodar `lsusb`.
  - Nada aparece → a controladora/IMG não sobe (partida, reset ou alimentação).
  - 0000 → firmware parado no boot.
  - 0050/0051 → scanner bom; o problema fica só na partida ou na câmera.
- **FATO** (firmware 6G do 815mfp): existe o erro "60-82: IMx, USB chip error" e o chip USB é um **NET2270**.
- **FATO** (Graham, 13/nov): nas placas de interface com FireWire e USB, o **FireWire falhava mais** que o USB (porta de mais corrente, fácil de danificar puxando o cabo). Mais um motivo para usar USB.
- **FATO** (lição do 815mfp, 16/dez): no FireWire, o Código 10 do Windows XP foi resolvido **forçando o barramento 1394 em S100** (patch do `ohci1394.sys`). Se o G36 for usado por FireWire, aplicar o mesmo.

## 4. Dicas de quem trabalhou na Contex (Henrik, 8/dez)

- Usar a versão de Windows suportada, com o WIDEsystem instalado.
- "Alguns scanners e Windows antigos precisavam de um arquivo **.ini**" (nome não informado; perguntado, sem resposta).
- FireWire e SCSI eram exigentes com marca e modelo da placa, e o **cabo não pode passar de 1,8 m**.
- PC e scanner **na mesma tomada**, sobretudo pelo terra.

## 5. Programas de digitalização

- **FATO**: o WIDEimage NET 3.0.12 lista o G36 (Vista/XP). Era o programa original.
- **FATO**: o Nextimage 1.5.x lista o G36. O Nextimage 4.5.2 já não lista.
- **FATO** (815mfp, 16/dez): o JETimage (ifl.dll 1.0.0.5) trava na aba Copy se não houver impressora configurada nele. Pode acontecer igual com o G36.

## 6. SCANdump

- **FATO**: o SCANdump grava a memória não volátil do scanner num arquivo na pasta TEMP (notas do WIDEsystem 3.6.3).
- **Fazer antes de qualquer teste** e guardar 2 cópias. O dump tem o número de série: o Rafael autorizou publicar dumps com série no caso do 815mfp; para o G36, confirmar antes de subir.
- Se aparecer erro de **câmera B** (30-141, 30-241), apagar os dumps antigos da TEMP e gerar de novo: o Hawk não tem câmera B.

## 7. Firmware

- Não gravar o firmware 79 agora. Só depois do SCANdump e se um erro da faixa de firmware (50-100 a 50-217) pedir.
- **FATO**: o firmware do 815mfp (v60 b1094) já tem "HC68A", "HAWKEYE Cx 36" e "Hawkeye 1 line compensation" na tabela de modelos. **Não** usar o pacote do 815mfp no Hawk.
