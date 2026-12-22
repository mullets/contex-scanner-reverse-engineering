# Localização automática do marcador R220702

[Resultado em JSON](localizador.json) · [966 casos em CSV](localizador.csv) · [Localizador](localizar.py) · [Ensaios](ensaiar_localizador.py)

**Diagnóstico de leitura.** O localizador pesquisa a página inteira, sem receber a posição do marcador, a orientação da folha ou a resolução. A saída `matriz_exata` significa que o leitor encontrou um candidato único, recuperou os 800 módulos da referência e não observou módulos incertos. Ela não aprova a calibração do scanner e não atesta as dimensões, a densidade, as cores ou a integridade de toda a folha.

## Usar uma digitalização

Com as dependências da pasta do modelo instaladas, a partir dela execute um dos comandos abaixo. Use uma digitalização plana, de preferência RGB ou cinza de 8 bits, com margem clara nas quatro bordas do marcador. É possível usar a folha ou um recorte que contenha o marcador inteiro. O programa lê a primeira página e imprime JSON sem modificar o arquivo.

```sh
python validacao/localizar.py digitalizacao.png
python validacao/localizar.py recorte_com_margens.tif
python validacao/localizar.py prova_inteira.tif --prova-grande
python validacao/localizar.py referencia.tif --tiff-600
```

Para um TIFF local confiável, a opção `--prova-grande` permite até 420 milhões de pixels e até 29.000 pixels por lado. A última opção destina-se apenas ao TIFF conhecido de 26.322 × 13.992 px. O Pillow pode exigir vários GB de RAM para a decodificação. A opção não fornece coordenadas ao detector. O código de saída é 0 para correspondência exata, 1 para leitura divergente, incerta, ambígua ou ausente e 2 para erro de entrada. Os quatro cantos estimados em pixels seguem a ordem superior esquerdo, superior direito, inferior direito e inferior esquerdo do marcador em sua orientação de leitura. A origem é o canto superior esquerdo do arquivo sem rotação EXIF. O ângulo é positivo no sentido horário na imagem. As coordenadas são estimativas para encontrar o símbolo e não servem como medidas de precisão.

## Método e limites

- A busca reduz a resolução para, no máximo, 4.000 px no lado maior. O filtro de suavização auxilia a segmentação de componentes escuros. O eixo principal de uma barra alongada isolada fornece duas hipóteses de orientação. A barra inferior dentro da matriz fornece a pista inicial.
- Os perfis de intensidade da barra superior e da inferior definem o enquadramento, independentemente dos bits esperados. Nove amostras por módulo na grade alinhada fornecem a leitura de cada célula. O leitor não corrige bits.
- Se houver mais de um candidato plausível, o programa informa ambiguidade. Se o contraste estiver abaixo de 35 níveis em 8 bits, ele rejeita a leitura. Um valor a menos de 12% do contraste em relação ao ponto de corte torna a leitura incerta se os bits coincidem. A matriz de referência é verificada antes da comparação.
- A barra precisa ter comprimento de cerca de 92 px ou mais depois da redução. Há casos em que a imagem fica sem detecção por causa do ruído, da falta de margem, de sujeira na barra ou de perspectiva forte. A rotação no próprio plano é tolerada. O leitor não foi projetado para corrigir a curvatura do papel ou a perspectiva de fotografias oblíquas.
- Uma mancha que altera apenas parte de um módulo pode não alcançar os pontos amostrados. A redução de escala também pode ocultar detalhes finos. Este diagnóstico compara os valores lidos da matriz e não equivale a conferir cada pixel impresso.

## Resultados observados

| Grupo | Resultado |
|---|---|
| Digitalização de referência completa a 600 ppi | 800 módulos exatos, nenhum incerto. Limites aproximados x 22.622–24.040 e y 1.528–2.235 px. |
| Página R04 inteira a 50, 72 e 90 ppi | 3 de 3 exatas. |
| Página a 72 ppi, rotacionada em −7°, 4°, 27°, 90°, 180° e 270° | 6 de 6 exatas. |
| Recorte a 127 ppi, de 0° a 355° em passos de 5° | 72 de 72 exatas. |
| Inversão de um módulo por vez no recorte do PDF | 800 de 800 rejeitadas. O leitor sinalizou 735 divergências e não localizou 65 matrizes alteradas. |
| Corte de 0,3, 1, 2, 5 e 10 mm em cada borda do marcador | 20 de 20 rejeitados. |
| Outros negativos | 7 de 7 rejeitados. Incluem negativo fotográfico, espelho, duplicidade, ausência de marcador, branco, preto e ruído puro. |
| Ruído gaussiano em 8 bits | 25 leituras exatas até σ 40, 10 sem localização para σ 60 e 80. |
| Desfoque gaussiano | Sete leituras exatas até σ 2,5 px. Em 3 px houve cinco células incertas. Em 4 e 5 px houve divergências. |
| Escala do recorte | 12 leituras exatas entre 35% e 190%. O leitor se adapta ao tamanho do marcador, por isso não detecta se houve ajuste para caber na página. |

A varredura contém 82 casos de leitura esperada, 827 casos de rejeição esperada e 57 casos exploratórios. Os resultados das simulações não estabelecem limites físicos da Contex. Na tabela CSV, campos vazios indicam etapas sem medição. A numeração das adulterações vai de 1 a 800 em ordem de leitura, a partir da primeira célula da barra superior.

## Repetir

```sh
python validacao/ensaiar_localizador.py --tiff referencia.tif --saida ensaio_local
```

Sem a opção `--tiff`, o programa executa apenas os 965 cenários derivados da prova e dos negativos. O argumento `--saida` evita sobrescrever os registros desta revisão.
