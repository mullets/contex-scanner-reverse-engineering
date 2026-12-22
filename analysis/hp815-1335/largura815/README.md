# HP 815mfp • Área de leitura, largura do papel e calibração

[**Folhas e manual em português e inglês / Print sheets and technical manual**](../../../HP-815mfp/) · [Verificação das traduções / English validation](bilingual/)

**A folha selecionada para prova é a [R24 de 42″](kit/815-03-R24.pdf).** A [R25 de 40″](kit/815-04-R25.pdf) é uma variante de comparação. As duas são experimentais. A numeração maior não indica a folha para impressão.

[Comparação em A4](815-R24_Comparativo_A4.pdf) · [Resultados por cenário](resultados.csv) · [Medidas vetoriais](medidas.json)

**English.** The 815mfp takes 43-inch originals and scans up to 42 inches. The service manual calls for a 40-inch maintenance sheet. Both centered designs passed the simulated sequences. R24 is the selected print proof. R25 is a width comparison only. The scanner, paper feed and printed color response still need physical validation. Neither print is a measured color reference.

## Largura

A [ficha do 815mfp, p. 8 do PDF](https://impredu.com/wp-content/uploads/2017/02/HP-PLOTTER-DESIGNJET-815-MFP.pdf#page=8) indica 43″ de entrada e 42″ de digitalização. O [manual de serviço, p. 5-14](https://www.scribd.com/document/518970983/cc800-815-4200-series) especifica folha de manutenção de 40″ no conjunto Q1261-60037. A alimentação segue o [guia da HP, p. 35 do PDF](https://h10032.www1.hp.com/ctg/Manual/bpp03953.pdf#page=35), com a face impressa para baixo e as setas centrais alinhadas.

- A R24 ocupa a largura de digitalização com 12,7 mm de folga mecânica nominal de cada lado. A régua vai de 0 a 104 cm. O centro cai em 52 cm.
- Para a R25, a largura da página diminuiu 25,4 mm de cada lado. A régua de 0 a 100 cm mantém o passo de 1 mm e a mesma fase da graduação. Os alvos preservam as posições em relação ao centro do equipamento. Redimensionar a R24 para 40″ reduziria a escala para 95,24% e invalidaria as medidas.
- Os 600 mm de altura são uma escolha do projeto. O marcador V2 e a carta são reconstruções. A HP não validou os desenhos. A R03 de 1.100 mm é um gabarito para montagem no suporte, nunca uma tira solta no alimentador.

## Ensaios de 22 de dezembro de 2026

| Etapa | R24 | R25 |
|---|---:|---:|
| SCANtest 02885, teste 11 a 424 ppi | 8 de 8 | 8 de 8 |
| Scanner Maintenance 02747 após o 27, sem o 11 separado | 8 de 8 | 8 de 8 |
| Scanner Maintenance mantendo os ajustes do 11 | 8 de 8 | 8 de 8 |
| Controle de aquisição horizontal adicional, sem o 11 | 8 de 8 | 8 de 8 |
| Maior resíduo horizontal do SM direto, em pixels | 0,345644 | 0,358108 |
| Maior resíduo horizontal do SM após o 11, em pixels | 0,411175 | 0,410468 |
| ALE em NTSC e sRGB, limite 20 | 2,061 e 9,016 | 2,061 e 9,016 |

A [sequência comum](comum/reexecucao.md) reexecutou o 27 com a R03 e o foco com a R01, conferiu o 9, refinou o foco de A em dois casos e verificou novamente o 27, o 9 e o 10. Oito pares tiveram AB igual a 107/108. O 10 é uma leitura visual. A reprodução de 726.240 ordenadas em 34 traçados inclui os controles. Os quatro casos de partida com desfoque de 0,12 mm não ultrapassaram a etapa 13 do 27. Não entram nos oito estados de junção.

A [medição do firmware 1335 e das janelas](diagSM/README.md) encontrou 50.400 unidades de 1/1.200″ em 38 combinações. O ensaio leu a página C1 de largura real do equipamento para ambas as artes. A classe 2 do marcador selecionou IT8DATA.it8 e a segunda janela no SM. A hipótese de alterar a página C1 para 40″ foi examinada à parte. O primeiro pedido do marcador consome uma posição do contador cíclico. As demais requisições preservam a contagem da junção. O transporte da cor verifica a classe recebida e as quatro janelas de cor em cada ciclo.

A [análise da junção](diag11/README.md) descreve o reuso do quadro vertical e a correção da bancada anterior. Nos quatro casos isolados, a troca apenas dos algarismos da régua reproduziu a variação máxima de 0,012464 pixel no resíduo horizontal. O comando horizontal continuou igual. Os trajetos com e sem o 11 produziram os mesmos coeficientes finais, mas a posição vertical entre eles diferiu em até 0,061 pixel na R24. Ver os registros [R24](r42/kit11) e [R25](r40/kit11).

Cada arquivo de cor registra os dois cálculos, as duas releituras, o avanço de estado e os comandos de gravação em RAM simulada. Houve 32 percursos principais e 16 controles de recaptura. São comparações pareadas, não 48 amostras físicas independentes. O marcador e a carta usam janelas em lados opostos. A carta está na câmera A, portanto mudanças na câmera B podem deixar as cores idênticas.

| Resposta de luz no caso 050pp, após o 11 | ALE NTSC | ALE sRGB |
|---|---:|---:|
| sRGB interpretado uma vez | 2,061 | 9,016 |
| Faixa sintética de reflexão de 3,245% a 87,63% | 5,699 | 10,597 |
| Potência 2,2 nas quatro leituras | 3,012 | 8,726 |
| Códigos de cor usados diretamente como luz | 24,660 | Interrompido |

Os [controles de cor da R24](r42/curvas.jsonl) e os [da R25](r40/curvas.jsonl) usam a sequência corrente. A curva 2,2 é uma hipótese adicional e não uma indicação de configuração. A óptica, parte do transporte, a luz, os motores e o armazenamento foram modelados. Os trechos executados em instâncias separadas preservam os dados de entrada e saída relevantes. Nenhum comando foi enviado a um scanner. Não houve medição da tinta, da resposta espectral ou das condições do papel. O ALE interno não certifica a fidelidade de cor.

## Conferência e reprodução

Com Python 3 na raiz desta pasta, execute `python -B conferir.py` para conferir os resultados salvos sem binários proprietários. O arquivo SHA256SUMS permite auditar toda a pasta. Os scripts de nova execução exigem cópias locais legítimas, nas posições indicadas em [comum](comum/reexecucao.md), [diagSM](diagSM/README.md) e [diag11](diag11/README.md). Nenhuma DLL, firmware, arquivo IT8 ou instalador acompanha o pacote.

1. Confira a R24 de origem e rode `python -B gerar40.py` com a versão compatível do PyMuPDF se precisar reconstruir a R25. A verificação dos hashes usa exatamente os PDFs arquivados. O script `preflight.py` usa PyMuPDF, NumPy, Pillow, Poppler e Ghostscript.
2. Reproduza a sequência comum. Rode os diagnósticos de largura em diagSM. Antes da junção, dentro de kitSM rode `FOLHA=40 python -B preliminar.py` e repita com 42. Gere as janelas e execute a sequência de diag11.
3. A partir de kitSM, execute os comandos abaixo com as dependências do projeto. Os arquivos de resultados serão escritos novamente. A palavra R24 na função de transporte do firmware designa a rotina de aplicação da matriz nos dois formatos. O nome e o hash de cada PDF efetivo ficam nos JSONL.

```sh
export OPENBLAS_NUM_THREADS=1
for l in 40 42
do
  export FOLHA=$l
  python -B ensaio.py todos
  python -B ensaio.py hp
  RELEITURA=1 python -B ensaio.py hp
  python -B curvas.py
done
cd ..
python -B conferir.py
```


## Manuais públicos / Public manuals

[Português](manual_pt_BR.py) · [English](manual_en.py). Os scripts geram manuais de nove páginas e 25 campos com ilustrações vetoriais próprias. Aponte INTER_FOLDER para a pasta das fontes Inter_400Regular.ttf e Inter_700Bold.ttf e MONO_TTF para o arquivo DejaVuSansMono.ttf. Execute em pasta de saída com Python, PyMuPDF e ReportLab.

Both scripts generate nine-page A4 manuals with 25 form fields and original vector diagrams. Run from an output directory with Python, PyMuPDF and ReportLab. Set INTER_FOLDER to the directory containing Inter_400Regular.ttf and Inter_700Bold.ttf, and MONO_TTF to the DejaVuSansMono.ttf file.
