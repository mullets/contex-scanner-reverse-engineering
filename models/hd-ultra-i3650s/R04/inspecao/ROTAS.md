# Regravação do PDF no fluxo da gráfica

**Envie o PDF original e peça impressão a 100%, sem ajuste à mídia.** As cinco regravações com Ghostscript preservaram a leitura dos 800 módulos, inclusive após converter toda a carta para cinza. Portanto, a leitura correta do marcador sozinha não valida a folha.

A página do arquivo original mede 1.105 × 593 mm. Nas cinco variantes, a medida da caixa da página foi de 1.104,99878 × 592,99828 mm, sem rotação. A diferença nominal ficou abaixo de 0,002 mm em cada eixo. Todas as variantes perderam a preferência de impressão `/PrintScaling /None`. A ausência dessa preferência permite que o software de impressão adote seus padrões. O teste digital não determina o fator de escala de uma impressora. Verifique a distância de 1.000 mm entre 10 e 110 na régua impressa.

## Diferenças encontradas

| Estratégia do pdfwrite | Lab depois de regravar | Centros RGB alterados em 288 | Maior mudança em um canal de 8 bits | Módulos corretos |
|---|---|---:|---:|---:|
| LeaveColorUnchanged | ICCBased Lab | 49 | 1 | 800 |
| UseDeviceIndependentColor | ICCBased Lab | 49 | 1 | 800 |
| RGB | Ausente | 263 | 20 | 800 |
| Gray | Ausente | 286 | 195 | 800 |
| CMYK | Ausente | 286 | 51 | 800 |

O PDF original declara Lab nativo. Nas duas primeiras estratégias, o Ghostscript produziu Lab por meio de um perfil ICC e arredondou os números. Dos 290 trios na sequência de pintura, incluindo as faixas W e B, um permaneceu idêntico. A maior mudança absoluta de uma componente foi 0,06. As outras três estratégias removeram os comandos de cor em Lab.

O teste usa Ghostscript 10.05.1 com o dispositivo pdfwrite, desabilita a rotação automática e varia apenas a estratégia de conversão de cor. Cada PDF derivado é descartado após o ensaio. O mesmo MuPDF 1.26.11 renderiza a referência e cada cópia. Em cada centro da carta, o programa mede a mediana de 5 × 5 pixels por canal a 150 ppi. Para o marcador, usa os centros dos módulos a 300 ppi com limiar fixo de 128 na média dos canais. O [CSV](rotas_gs.csv) contém a maior diferença absoluta entre os três canais para cada ID, na escala digital de 0 a 255. Os resultados dependem dos motores, versões e perfis instalados. Esses números não representam ΔE nem uma leitura do papel.

## Diagnóstico das fontes

As versões R03 da folha e da prova A4 apresentaram avisos de excesso de mapeamentos CMap e de reparação durante a regravação. Na R04, o maior bloco `beginbfchar` passou de 128 para 100 entradas. O total observado permaneceu em 256 entradas por arquivo. Os dois avisos desapareceram na folha e na A4. A ausência do arquivo de sistema `cidfmap` gerou outro aviso, inclusive no controle de uma página em branco construída pelo próprio Ghostscript sem arquivo de entrada.

Consulte os [resultados detalhados](rotas_gs.json) para comparar avisos e medidas. A análise identifica os alertas específicos deste ensaio e não certifica toda a especificação PDF.

## Reprodução

Execute a partir da raiz do pacote com Ghostscript disponível no sistema. A opção `--gs` permite indicar o executável. Use uma pasta de saída nova.

```sh
python inspecao/rotas_gs.py --destino ensaio_gs
```

Para incluir os diagnósticos de uma revisão anterior, acrescente os caminhos dos dois arquivos após `--anteriores`. Apenas os arquivos da revisão atual são submetidos às cinco estratégias. A versão anterior e a prova A4 entram na comparação de fontes em LeaveColorUnchanged.

```sh
python inspecao/rotas_gs.py --destino ensaio_comparado --anteriores folha_R03.pdf prova_A4_R03.pdf
```
