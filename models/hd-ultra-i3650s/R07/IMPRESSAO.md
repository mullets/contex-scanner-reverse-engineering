# Como produzir a primeira prova do HD Ultra i3650s

**CAMP · R07 · 23 de dezembro de 2026**  
[Prova A4](folhas/CAMP_HD_Ultra_Prova_Grafica_A4_R07.pdf) · [Folha integral](folhas/CAMP_HD_Ultra_Full_Calibration_R07.pdf) · [Bobina de 24″](folhas/CAMP_HD_Ultra_Plotter_24_R07.pdf) · [Relatório](CAMP_HD_Ultra_Validacao_R07.pdf)

## Pedido para o laboratório fotográfico

> Uma prova A4 em Fujicolor Crystal Archive Digital Paper Type DP II Lustre, semibrilho fino, referência de 235 g/m² e espessura de 0,230 mm. Exposição fotográfica RGB a laser em Durst Lambda a 400 ppi ou equipamento equivalente, com processamento RA-4. Usar a mesma máquina, resolução, papel, perfil e processo previstos para a peça final. Manter escala de 100% nos dois eixos, sem expansão automática, recorte da imagem, nitidez, correção fotográfica, laminação ou verniz. Confirmar a área útil para uma peça única de 1.105 × 593 mm e informar o perfil de cor aceito antes da conversão.

Esse é o primeiro processo que eu testaria para aproximar a carta de cor. O [arquivo de referência R220702](r06/r05/entradas/R220702.it8) identifica um alvo fotográfico OEM de 5 × 7 polegadas em Fujicolor Crystal Archive DP II, medido por média de lote. O [registro da referência física](../R04/README.md) descreve semibrilho. Daí a escolha do acabamento Lustre. **O suporte, o acabamento exato, a espessura e a gramatura da folha completa da Contex não estão confirmados.** Os 235 g/m² vêm da ficha de um laboratório para o DP II Lustre. A Fujifilm informa 230 µm de espessura para essa superfície. Solicitar a ficha do rolo disponível e registrar o lote.

## Opção para gráfica com plotter

[Análise da Epson SureColor P8000, margens e 144 testes de rasterização](p8000/README.md)

Se o laboratório não conseguir garantir a escala ou o tratamento das cores, pedir a mesma prova em **papel de prova RC semimate de 240 g/m²**, com jato de tinta pigmentada e perfil ICC medido para o conjunto de impressora, tinta, papel e modo de qualidade. O Epson Standard Proofing Paper (240), S045112, é uma referência de 24″ com espessura de 9 milésimos de polegada, cerca de 0,229 mm. A semelhança de espessura não garante a mesma resposta espectral.

Se houver acesso às duas rotas, fazer uma única prova A4 de cada. Escolher pelo resultado medido, pela nitidez das linhas e pela planicidade. Se mudar a tecnologia de impressão, repetir a prova. Evitar Silk com textura evidente, acabamentos metálicos, montagem rígida, alvos colados ou emendas.

## Preparação da imagem

- A arte contém campos em Lab D50 e traços vetoriais. Entregar o PDF e combinar um fluxo de cor com o laboratório. Manter o conteúdo vetorial até o processamento final quando possível. Se a máquina exigir um arquivo RGB, confirmar espaço de entrada e resolução, rasterizar com gestão de cor e fornecer TIFF com perfil incorporado conforme o fluxo aceito. Evitar conversão prévia para CMYK genérico, imagem de tela, JPEG e dupla aplicação de perfil. Ver [ensaio de perfis](../R04/inspecao/ICC.md) e [comparação dos rasterizadores](../R04/inspecao/rip.md).
- O passo da trama é 0,3048 mm. A largura de traço é 0,1524 mm. A 400 ppi são 4,8 amostras por período e 2,4 por traço. A 200 ppi são 2,4 e 1,2. Por isso, preferir o modo de 400 ppi da Lambda para a prova e inspecionar com lupa. Esses valores expressam amostragem geométrica. A resolução óptica resultante requer medição.
- O arquivo de bobina mede 609,6 × 1.145 mm. Conferir se a largura útil preserva o corte e as marcas. Em caso de margem não imprimível, usar mídia maior. Refilar para 593 × 1.105 mm. O PDF integral já está no tamanho final, em orientação horizontal. Usar uma das versões.

## Como conferir o papel e a impressão

O A4 é uma prova para a bancada e não deve ser carregado no assistente. Imprimir a 100%, estabilizar conforme o processo e verificar 100 mm entre as marcas 10 e 20 e 60 × 30 mm no marcador. Verificar com lupa se há falhas na moldura de 0,75 mm e se os traços permanecem separados. Na peça grande, conferir 1.000 mm entre 10 e 110 e a altura de 90 mm das faixas. Verificar também se a peça permanece plana.

Medir o papel sem impressão e os campos com espectrofotômetro. Usar CIELAB D50, observador de 2°, fundo branco, abertura menor que o campo e a mesma condição de medição nas comparações. Registrar instrumento, abertura e condição de iluminação. As coordenadas do [mapa dos 290 centros](medicao/centros.csv) estão em milímetros a partir do canto superior esquerdo do **Full horizontal** ou do **A4** já refilado. O mapa não se aplica à bobina ainda girada. As duas faixas longas também devem ser medidas em outros pontos ao longo da largura.

| Região | L* | a* | b* | Origem |
|---|---:|---:|---:|---|
| Faixa branca W | 95,44 | −0,45 | +2,30 | Marcador, valores arredondados |
| Faixa escura B | 23,99 | −0,04 | −0,83 | Marcador, valores arredondados |
| Primeiro cinza GS0 | 93,01 | +0,18 | −2,14 | Tabela da carta |
| Último cinza GS23 | 4,71 | +0,21 | −1,02 | Tabela da carta |

A faixa B é um cinza escuro específico. Preservar a diferença entre B, o preto da moldura e o extremo GS23. Também é importante conservar a diferença entre W e o branco do papel. No arquivo vetorial, as duas faixas usam os valores arredondados a uma casa decimal. Usar W, B, GS0 e GS23 como triagem antes de avaliar todos os campos.

Preencher uma cópia do [modelo de medição](medicao/modelo.csv) com os valores efetivamente medidos. O [comparador](medicao/README.md) aceita CSV ou CGATS. A comparação numérica de uma captura do scanner inclui a resposta do próprio aparelho. A foto de celular serve apenas para identificar defeitos visíveis. O arquivo de referência da R07 descreve outro lote físico. Uma nova impressão precisa ser medida mesmo quando o marcador é reconhecido.

A [emulação](README.md) completou o ajuste e a verificação em 40 de 45 cenários. As cinco falhas de detecção têm o mesmo parâmetro de preto simulado. Esse valor não é uma receita de tinta, densidade ou L*. Nenhuma prova física foi aprovada. Manter a calibração existente até confirmar as medições e uma forma de recuperação.

### Dados usados na escolha

- [Contex · arquivos IT8 e correspondência por lote](https://contex.com/support/it8-data-files/). A referência R220702 está na lista da Contex.
- [Fujifilm · DP II e espessuras por acabamento](https://originalphotopaper.com/products/dp-ii/) e [boletim técnico, seções 15 e 16](https://www.originalphotopaper.com/wp-content/uploads/2025/02/PIB-DPII.pdf).
- [nPhoto · gramatura de referência do DP II Lustre](https://nphoto.com/en/prints-and-large-formats/prints) e [Metro Imaging · exposição Lambda a 200 ou 400 ppi](https://metroimaging.co.uk/what-is-a-lambda-printer/).
- [Epson · dados do papel de prova S045112](https://epson.com/For-Work/Paper/Pro-Imaging/Standard-Proofing-Paper-%28240%29/m/S045112).
