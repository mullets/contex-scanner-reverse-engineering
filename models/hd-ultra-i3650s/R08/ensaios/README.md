# Contex HD Ultra i3650s · Ensaios da folha R08 com seta

**23 de dezembro de 2026.** A R08 concluiu as etapas nominais emuladas de identificação, calibração básica, alinhamento das cinco câmeras e cor. O assistente completo não rodou no scanner. A validação física exige uma prova impressa.

[Relatório de duas páginas](CAMP_HD_Ultra_Testes_R08.pdf) · [Folha exata do ensaio](../CAMP_HD_Ultra_Full_Calibration_R08.pdf) · [Prévia](../CAMP_HD_Ultra_Folha_R08.png)

| Conjunto | Resultado principal | Limite que apareceu |
|---|---|---|
| [Identificação e transporte](identificacao/) | 800 módulos corretos. A DLL selecionou R220702.it8. | Uma janela central de 36 polegadas perdeu parte do marcador. Confirmar a janela efetiva do perfil de serviço. |
| [Branco, preto e alinhamento](basico/) | Retorno zero nas duas resoluções nominais. Quatro emendas válidas nas 465 leituras nominais e nas 475 com desalinhamento. | O retorno zero também ocorreu quando o ensaio trocou preto por branco. O alinhamento parou com 1 pixel de desfoque. |
| [Ajuste e verificação de cor](cor/) | Cinco resoluções nominais concluídas. Foram 40 de 45 na série principal e 93 de 125 na ampliada. | As duas séries se sobrepõem. Uma falha local em 42 campos escapou ao critério de média. |
| [Geometria e leitura](classicos/) | A seta e os 800 módulos ficaram visíveis nas 15 páginas renderizadas. | Houve recorte da trama em alguns caminhos de alta resolução. |
| [Impressão e referência RGB](impressao/) | 3.625 traços a 600 ppi nos cinco caminhos. Os 290 centros conferem com a prova A4 anterior. | O tratamento do RGB antes da emulação muda a detecção. O TIFF histórico não tem perfil ICC. |

## Uso da folha

Para a primeira prova, usar [uma cópia da R08](../CAMP_HD_Ultra_Full_Calibration_R08.pdf) em escala real, 1.105 × 593 mm. Manter a seta. Conferir os 1.000 mm longitudinais, os 500 mm transversais e as linhas finas. Se houver uma prova A4 de papel e tinta, reservar essa prova para medições fora do scanner. [Guia de impressão](../../R07/IMPRESSAO.md) e [centros de medição](impressao/centros_mm.csv).

Guardar uma captura sem ajustes, medir os campos em Lab D50/2° sobre fundo branco e registrar o resultado de cada etapa no aparelho. Em caso de falha, preservar o código e os diagnósticos de antes e depois do teste. A simulação não escreveu parâmetros no equipamento.

## Auditoria

A conferência abaixo usa apenas Python 3 e os resultados arquivados. Para repetir cada bateria, seguir o README da respectiva pasta. O pacote inclui os scripts e as entradas públicas de referência. Os binários da Contex, diagnósticos particulares, digitalização integral e fotografias originais não são distribuídos.

```sh
python -B conferir.py
```

A bancada executou rotinas individuais da ScanTrustWorker.dll x86 do WIDEsystem 5.7.4, build 97539. O emulador forneceu imagens e respostas de periféricos e guardou os resultados em memória. Isso deixa em aberto a aquisição óptica, alimentação, sequência do assistente no Windows e persistência dos ajustes. Os testes de arquivos, modelos e renderização são independentes dessas rotinas. As contagens de séries diferentes não devem ser somadas.
