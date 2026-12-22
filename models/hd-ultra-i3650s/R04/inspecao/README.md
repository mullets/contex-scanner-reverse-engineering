# Como conferir a R04 antes de usar o scanner

[Relatório](../testes/CAMP_HD_Ultra_Ensaios_R04.pdf) · [Prova A4](../testes/CAMP_HD_Ultra_Prova_Grafica_A4_R04.pdf) · [PDF para bobina de 24 polegadas](CAMP_HD_Ultra_Plotter_24_R04.pdf) · [Leitor local](CAMP_HD_Ultra_Leitor_R04.html)

## Impressão

Comece pela prova A4 com o mesmo processo da impressão final. Confira a referência de 100 mm e a separação dos traços. A A4 não serve para calibrar o scanner. Use uma única página grande a 100% e desative o ajuste à mídia. Escolha um destes arquivos.

- O [PDF no tamanho final](../CAMP_HD_Ultra_Full_Calibration_R04.pdf) mede 1.105 × 593 mm. Use papel maior para imprimir até as bordas e refilar.
- O PDF de bobina mede 609,6 × 1.145 mm. A página já está girada. Confira primeiro se a área imprimível alcança as marcas, que chegam a cerca de 5,3 mm das laterais. Se alguma marca for cortada, use mídia maior e o PDF no tamanho final. Confira as duas distâncias de 1.000 mm nas laterais e as duas de 500 mm transversais antes do corte. Refile pelas marcas. As sobras teóricas são de 8,3 mm de cada lado e de 20 mm em cada ponta da página. As duas faixas avançam 2 mm no descarte. A peça final mede 593 × 1.105 mm.

No [controle de imposição](plotter.json), o fluxo de desenho interno permaneceu idêntico ao da folha vetorial. Os centros da carta, as faixas e os módulos foram conferidos a 127 e 254 ppi. As quatro distâncias externas foram verificadas a 508 ppi. Essas medições são digitais. Na pasta da revisão, rode `python fonte/plotter.py` após gerar a folha para repetir o teste.

## Conferência do marcador

1. Salve o HTML no computador e abra o arquivo baixado em um navegador com JavaScript. O visualizador do GitHub ou do Drive pode mostrar apenas o código. O leitor funciona localmente, sem servidor. Os botões de exemplo usam dados sintéticos.
2. Fotografe apenas o marcador no alto à direita, de frente, com as duas barras inteiras, margem clara em volta e legenda embaixo. Recorte antes de abrir se necessário. Use JPEG, PNG ou WebP de até 36 MB. O lado maior é limitado internamente a 2.800 px.
3. Oriente as barras na horizontal e confira se os pontos verdes caíram nos cantos externos. Para correção manual, indique os cantos superior esquerdo, superior direito, inferior direito e inferior esquerdo. Sobreposição de pontos, contraste baixo e enquadramento insuficiente podem impedir a leitura.
4. Uma leitura coincidente requer 800 módulos iguais e nenhuma incerteza. As células incertas também entram na comparação. Se houver falha, repita a foto, reveja as margens e depois examine o impresso. O JSON registra os cantos, o contraste e as posições das diferenças. A referência é fixa para R220702 / Batch 180119.

O localizador estima a inclinação pelas bordas externas das barras, com ajuste de retas e rejeição de pontos discrepantes. Há uma segunda busca por sequências horizontais. Nenhuma das duas otimiza o enquadramento pela coincidência dos bits. A leitura por perspectiva amostra nove pontos por módulo. O algoritmo usa o contraste das barras contra uma região de fundo. Adotamos limiar de 45 níveis para contraste e margem de incerteza de 14% do contraste em torno da decisão binária. São critérios do leitor experimental da CAMP.

## O que foi testado

- [Navegador](teste_leitor.json). O Chromium em modo offline leu automaticamente cinco recortes do PDF. A comparação com cantos conhecidos detectou 800 inversões isoladas e leu 16 projeções sintéticas feitas com a mesma transformação. O ensaio inclui controles manuais, exportação e largura de 390 px. Nenhuma solicitação HTTP foi registrada.
- [Digitalização de referência](referencia_leitor.json). A busca inicial por linhas contíguas falhou com lacunas nas barras. Após a correção, o leitor localizou a matriz em um recorte de luminância da digitalização. O teste combinou quatro larguras de recorte, de 223 a 1.784 px, PNG, JPEG e WebP com rotações de 0°, ±1° e ±3°. Houve 60 leituras coincidentes. Em 60 controles negativos, uma inversão antes da rotação e da compressão foi localizada sempre na linha 7, coluna 18, sem outras divergências. Os dados vêm de uma única digitalização. Nenhuma foto de uma impressão nova entrou no ensaio.
- [Carta e marcador](alvos.md), [branco e preto](faixas.md), [trama em duas orientações](rip.md), [cor e perfis ICC](ICC.md) e [regravações de PDF](ROTAS.md). Cada nota traz método, limites e comandos.

O leitor funciona sem instalar Python. Para repetir os ensaios de navegador, instale as dependências da revisão, Playwright para Python e Chromium. Se necessário, defina a variável CHROMIUM com o caminho do executável. Execute na raiz desta revisão. A opção `--visual` gera duas capturas dos exemplos. A opção `--referencia referencia.tif` repete também os 120 ensaios do recorte com o TIFF conhecido. O arquivo de referência não é distribuído.

```sh
python -m pip install playwright
python -m playwright install chromium
python -B inspecao/teste_leitor.py --saida nova_inspecao --visual
```

**Limite de uso.** A leitura da matriz não verifica dimensões, cores, densidade, estabilidade da mídia ou aceitação no WIDEsystem. Confira a geometria no papel, meça os campos e as faixas e garanta a recuperação dos parâmetros anteriores antes de testar qualquer gravação. [Procedimento completo](../README.md).
