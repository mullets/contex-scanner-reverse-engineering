# HD Ultra i3650s • Comparação de nove SCANdump

**Os registros de 5 e 9 de novembro de 2026 não permitem confirmar que a folha R04 passou pelo scanner.** A data de última calibração permanece em 17/06/2021 às 16h19min32s, enquanto o contador de calibrações registra zero. O significado dessa divergência permanece em aberto. Os nove arquivos têm SM.log e LastError.txt vazios. Os quatro logs examinados não trazem R04, R220702, 180119 ou códigos da série 55.

## Mudanças entre registros

O horário vem do início dos oito perfis de cada arquivo. A coluna de atolamentos conta ocorrências de 100-1006 com mensagem de papel preso no Nextimage. Os registros são cumulativos e pertencem à mesma unidade.

| Dia e hora | Leituras | Gravações em flash | Atolamentos no histórico | Perfis RGB que atenderam aos dois testes |
|---|---:|---:|---:|---:|
| 05/11 13h40 | 1.746 | 617 | 64 | 4 de 4 |
| 05/11 16h31 | 1.833 | 621 | 76 | 4 de 4 |
| 05/11 16h52 | 1.834 | 625 | 76 | 2 de 4 |
| 05/11 17h01 | 1.835 | 629 | 76 | 3 de 4 |
| 09/11 11h08 | 2.015 | 671 | 83 | 4 de 4 |
| 09/11 11h31 | 2.016 | 675 | 83 | 4 de 4 |
| 09/11 11h57 | 2.017 | 681 | 83 | 4 de 4 |
| 09/11 12h16 | 2.019 | 685 | 83 | 4 de 4 |
| 09/11 12h26 | 2.020 | 685 | 83 | 4 de 4 |

Houve 274 leituras a mais, 42,54 m de documentos, 64,80 m de movimento, 68 gravações em flash e 19 ocorrências adicionais de 100-1006 entre os extremos. O contador de erros do equipamento ficou em 5. Ele é independente da contagem de mensagens dos aplicativos. O aumento de gravações em flash, sem alteração da data ou do contador de calibração, não comprova que se tenha gravado uma calibração.

O histórico de 09/11 inclui duas falhas de escrita de cabeçalho eLPF na consulta HasCalibrationTimestampChanged e duas ocorrências de SubmitSFWrites com ASC 9216. A leitura dos registros originais situa os dois pares às 10h20 e 10h29. Não há identificação da folha ou de uma causa física nessas mensagens. O total de ocorrências de parâmetro inválido 36 subiu de zero para 17.

## Sinais históricos e resposta de 22 bytes

Cada arquivo contém oito perfis do osciloscópio, com e sem correção, em RGB e cinza, a 600 e 1.200 ppi. A superfície lida é desconhecida. As medições de perfil são relacionadas entre si e não representam tentativas independentes de calibração.

- A chamada scanReadBuffer observada em CalibrateBasic pede 22 bytes. A hipótese testada preserva o identificador de pedido 00 06 e interpreta os 20 bytes seguintes como cinco pares de início e comprimento, inteiros de 16 bits em ordem big-endian. Nenhum bloco identificado guarda essa resposta. A busca não exclui outro formato nem uma resposta sem o identificador.
- Em `historico.json`, a sequência `assinaturas_RGB` conta ocorrências de 00 06 com espaço suficiente, ocorrências que permitem cinco intervalos válidos no respectivo perfil e ocorrências nas quais todas as médias de canal dos cinco intervalos são de no máximo 50. Os totais foram **101, 13 e 0**. São coincidências nos bytes de imagem. Não há base para tratá-las como metadados. Nos perfis cinza e demais blocos, a contagem inicial foi zero.
- Em 90 segmentos RGB a 600 ppi, o primeiro pixel com algum canal acima de 10 teve índice 24 em 49 casos e 25 em 41, contando a partir de zero. Nos 90 segmentos a 1.200 ppi foi sempre o índice 49. O corte em 10 descreve a transição do sinal. Foi uma escolha de análise, sem função de aprovação.
- A hipótese de usar os primeiros 24 ou 48 pixels para o escuro em cada câmera ficou dentro do limite de média 50 nos 36 perfis RGB. A maior média foi 0,72917. Essa faixa de referência do sensor deve ser distinguida do preto impresso na carta.
- No teste do branco, o x86 avalia os 100 pixels centrais da câmera A e exige média inteira de pelo menos 50 em cada canal. Houve 33 resultados compatíveis entre 36 perfis. Os três restantes ocorreram em 05/11, a 600 ppi. No terceiro arquivo, as médias RGB foram 49, 51 e 64 em ambos os modos. No quarto, foram 49, 51 e 65 com correção. Esses resultados reproduzem os desvios do programa sob as hipóteses descritas. Não diagnosticam falha do sensor nem rejeição de uma folha.

## Origem dos parâmetros usados na emulação

Os 72 cabeçalhos registram WIDEsystem 5.7.4 build 97539, firmware 57947, geração 9, família 5, cinco câmeras e largura 50.400 unidades de 1/1.200 pol. O ensaio adicional `consulta.py` executa trechos do SCANdump.exe e da GS.Calib.Scanner.dll x86 em memória, com páginas INQUIRY sintéticas. Os resultados de oito cenários estão em `consulta.json`.

| Campo | Origem no caminho observado | Início da leitura x86 |
|---|---|---|
| Generation | C0, deslocamento 0x3C, inteiro de 32 bits | 0x4136DA |
| ColorScanner | C1, deslocamento 0x08, byte diferente de zero | 0x413689 |
| CameraCount | C1, deslocamento 0x13 | 0x4136A2 |
| ScannerFamily | C1, deslocamento 0x80 com valor 5 | 0x4136EE |

Os valores 0, 7 e 8 em C1/04 combinados com o bit zero de C1/7C ligado ou desligado produziram os mesmos quatro campos. Dois controles alterando as origens produziram as mudanças esperadas. Assim, a geração 9 do cabeçalho não resolve a escolha da segunda janela de CalibrateBasic. A largura C1/1C foi testada separadamente na R05.

## Analisar registros novos

Na raiz R07, com Python 3, execute os comandos abaixo. O primeiro usa apenas a biblioteca padrão. Arquivos individuais ou pastas contendo arquivos com extensão `.con` são aceitos.

```sh
python -B diagnostico/diagnostico.py antes.con depois.con > comparacao.json
python -B diagnostico/autoteste.py
```

A ferramenta compara internamente a identificação do equipamento e ordena pela data dos perfis. Ela interrompe comparações entre unidades diferentes, arquivos duplicados, formatos inesperados ou perfis incompletos. O JSON omite identificadores individuais, nomes dos arquivos, caminhos, logs brutos e amostras de imagem. Mantém datas e contadores técnicos para a comparação.

Para localizar indícios, examine `comparacao_com_anterior`, `mudou_data_calibracao`, `delta.calibracoes`, `logs.marcadores`, `logs.mencoes_55` e `logs.erros`. O campo `aumentos` compara quantidades entre os históricos disponíveis. A rotação dos logs pode ocultar eventos. Um horário atualizado ou uma calibração a mais sugere atividade de calibração. A referência IT8 R220702 e o lote 180119 podem ser compartilhados com outras folhas. Uma ocorrência isolada desses textos, ou a ausência de erros, não confirma uso nem aprovação da R04. Para atribuir o resultado à prova, é preciso correlacionar os horários com a folha usada e o resultado mostrado pelo assistente.

### Conferência opcional em x86

Com as dependências da R06 e os binários correspondentes à versão analisada, os comandos abaixo reproduzem a conferência dos limiares e a origem dos metadados. A pasta de binários precisa conter SCANdump.exe e GS.Calib.Scanner.dll. Os arquivos de diagnóstico particulares e os binários do fabricante ficam fora deste kit.

```sh
python -B diagnostico/diagnostico.py pasta_dos_diagnosticos --dll ScanTrustWorker.dll > historico_local.json
python -B diagnostico/consulta.py pasta_dos_binarios > consulta_local.json
```

O primeiro comando usa o módulo Basico da R06 para conferir os cálculos com o código da DLL em memória. O segundo para antes de formatar os textos de saída. Os scripts trabalham somente com arquivos locais e dados em memória, sem comunicação com o scanner.
