# Três provas · Testes 9 e 10 do SCANtest 02885

A bancada executou as rotinas x86 de Cam_Ajst.dll em Unicorn com código protegido contra escrita e conferido após cada perfil. Aquisição, Win32, MFC, apresentação e ajustes mecânicos são simulados. Os 100 casos combinam quatro cortes, cinco geometrias e cinco condições ópticas. Duas linhas de controle, uniforme e nula, completam 102 execuções por teste.

## Teste 9 · Foco

A coluna base usa a projeção inicial. As demais contagens incluem a base e as quatro geometrias finais do teste 27. A indicação OK exige aprovação simultânea em A, B e transição pela DLL.

| Corte desde o topo | Base nominal | Após ajuste, nominal | Desfoque geral | Desfoque B | Impressão simulada | Emenda desfocada |
|---|---|---|---|---|---|---|
| R01, 120 mm | OK | 4/4 | 5/5 | 0/5 | 5/5 | 0/5 |
| R03, 60 mm | B falhou | 4/4 | 0/5 | 0/5 | 0/5 | 5/5 |
| R24, 528 e 560 mm | Sem medida | Sem medida | Sem medida | Sem medida | Sem medida | Sem medida |

A R01 de foco obteve 0,990566 em A, 0,820313 em B e 0,990566 na transição nominal. A R03 de ajuste óptico obteve 0,700000, 0,693333 e 1,000000. Após o ajuste, ambas as câmeras na R03 ficaram no próprio limite de 0,70. A R03 deixou passar a degradação simulada na emenda que a R01 detectou. Use a R01 para avaliar foco. O teste 9 não decide sobre o reconhecimento da R24 para calibração.

Os cálculos de contraste, médias e estados passam pelas rotinas da DLL em 11058C60, 11059220 e 11059470. A bancada captura a indicação OK ou Failed da própria DLL, com limites padrão de 0,70 por câmera e 0,80 na transição e margem de 0,005. Todos os casos começam sem histórico.

## Condições simuladas

- O nominal usa 1.200 dpi de rasterização, σ de 0,050 mm na horizontal e níveis de 45 a 195.
- Desfoque geral usa σ de 0,060 mm nas duas câmeras. A condição B degrada somente B para 0,065 mm.
- Impressão simulada usa 600 dpi, níveis de 60 a 180 e espalhamento gaussiano adicional de 0,025 mm em quadratura. Não houve medição da gráfica.
- O cenário de emenda aplica σ de 0,120 mm até 13 mm de cada lado do centro e volta ao nominal gradualmente até 18 mm. Na tabela CSV, sigma_mm indica o valor global antes das alterações locais de B e da emenda.
- O arquivo geometrias.json contém os quatro pares finais simulados do teste 27. Os parâmetros por câmera são x e y em milímetros, inclinação, ampliação e σ. A projeção B muda em +0,06% nesses quatro pares. Isso não prescreve mudança na escala de impressão.

## Teste 10 · Conferência visual

As rotinas em 1105A670 e 1105BB8D reproduziram 2.178.720 ordenadas, inclusive nos controles, sem divergência. O teste 10 não dá aprovação automática. As correlações com o padrão HP e contagens de bordas são informações auxiliares da bancada.

## Repetição

Execute `python verificar.py` para conferir os CSVs sem originais. Para repetir a emulação, disponibilize a mídia HP, os três PDFs e o padrão CON indicados em hashes.txt. Use Python 3.12, NumPy 2.3.5, PyMuPDF 1.26.6, SciPy 1.17.0, Unicorn 2.1.4 e dissect.util. Na pasta dos scripts, execute `python extrair.py cd2.iso`, `python medir.py` e `python verificar.py`.
