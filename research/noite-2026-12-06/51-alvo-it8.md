# 51 — Calibrar o HD Ultra com alvo IT8 comprado ou impresso

Pesquisa de 6/dez/2026. Só leitura. Complementa o relatório 17 (folha oficial 6798G016/6779G014) sem repetir.

## Resumo

1. No **WIDEsystem**, alvo IT8 de terceiros **não substitui** a folha Contex. A folha oficial faz duas coisas: nivela branco/preto e costura as 5 câmeras em 1,1 m de largura, e só depois mede cor. Um IT8 de 13×18 cm só cobre a parte da cor.
2. No **Open.NEXT**, a cor já é calculada com um IT8.7/2 comum (264 cores + 24 cinzas, arquivo CGATS padrão). Trocar a folha Contex por um IT8 de terceiros é viável no código, mas **o nivelamento de branco/preto continua precisando de uma faixa branca e uma preta de 42"**.
3. Caminho barato e realista: **(a)** faixa de papel branco de plotter 44" + **(b)** IT8.7/2 de ~US$ 45 (LaserSoft ou similar) ou ColorChecker vendido no Brasil (~R$ 660) + **(c)** perfil ICC grátis com ArgyllCMS.
4. Alvo **impresso em casa** só serve para conferir geometria e costura. Para cor, precisa de espectrofotômetro para medir as cores impressas.
5. Para acervo de desenhos de arquitetura, nivelamento e costura importam mais que cor exata. A folha oficial (ou emprestada) segue sendo a melhor opção para o WIDEsystem.

## Achados

### 1. O que a calibração do HD Ultra realmente faz

- **FATO.** O Open.NEXT, que lê o HD Ultra como sensor bruto, descreve a folha oficial (6779G014, lote R170829) com dois blocos: faixas ópticas de **preto e branco**, usadas no nivelamento por coluna das 5 câmeras, e um **alvo ANSI IT8.7/2 de 264 cores**, usado para a matriz de cor. Mediana ΔE*ab = 2,30. https://github.com/Axotopia/contex_scanner_open (seção "Calibration Sheet Requirements")
- **FATO (código).** Em `ctx/calibration.py` há a posição de cada bloco na folha a 300 dpi: mosaico IT8 de 22×12 cores + 24 cinzas, faixa branca e faixa preta em regiões separadas. A matriz de cor é ajustada sobre os níveis da **Câmera 1**. As outras câmeras são igualadas pelo nivelamento. https://github.com/Axotopia/contex_scanner_open/blob/main/ctx/calibration.py (linhas ~99–115)
- **FATO (código).** O programa lê a tabela de cores no formato CGATS (blocos `BEGIN_DATA_FORMAT`/`BEGIN_DATA`, 288 linhas). Sem o arquivo do lote, ele usa uma tabela aproximada que "ajusta visivelmente pior". Mesmo arquivo, função `it8_reference_source`.
- **FATO.** O README diz que o código pode ser adaptado para "qualquer folha de terceiros" (Kodak/Wolf Faust IT8, ColorChecker, escala de cinza).
- **DEDUÇÃO.** Os arquivos .it8 por lote que a Contex publica de graça (relatório 17) são esse mesmo formato. Então, se a CAMP pegar emprestada uma folha Contex de **qualquer lote**, basta baixar o .it8 daquele lote e apontar o Open.NEXT para ele. Não precisa ser o R170829.
- **DEDUÇÃO.** Como a matriz de cor é ajustada numa câmera só, um IT8 pequeno (13×18 cm) colocado sob a Câmera 1 basta para a parte da cor no Open.NEXT. O que ele **não** resolve é o nivelamento de 42".

### 2. Fabricantes de alvo IT8.7/2 (e Q-60)

- **FATO.** A LaserSoft (SilverFast) vende IT8.7/2 reflexivo nos tamanhos 10×15 cm e 13×18 cm, em papel Fujicolor Crystal Archive, de acordo com a ISO 12641. Os arquivos de referência são baixados no site pelo número do lote. https://www.silverfast.com/products-overview-products-company-lasersoft-imaging/it8-targets-for-scanner-calibration-profiling-for-predictable-brilliant-colors/ e https://www.silverfast.com/it8calibration/en.html
- **FATO (só resumo de busca).** Anúncio de "IT8.7/2 Fuji Reflective 7×5" a US$ 45,39 no eBay. Vendedor não conferido. https://www.ebay.com/shop/it8-target?_nkw=it8+target
- **FATO.** Wolf Faust (Alemanha) foi a fonte mais barata de IT8 (fórum fala em ~10 euros). https://www.dpreview.com/forums/threads/profiling-going-mad.1581008/ e http://www.targets.coloraid.de/
- **NÃO VERIFICADO.** Um tópico do Reddit (só o resumo da busca) diz que a Wolf Faust "parece fora do mercado há cerca de um ano". O site abre, mas não confirmei se vende. https://www.reddit.com/r/AnalogCommunity/comments/1p6u31j/it87_targets/
- **NÃO VERIFICADO.** Kodak Q-60 é a versão Kodak do IT8.7/2. Não achei fonte atual de venda; tratar como item de usado.
- **Brasil:** não achei IT8.7/2 à venda em loja brasileira. **FATO:** o Calibrite ColorChecker Classic (24 cores, 20,6×28,9 cm) está na Amazon Brasil e no Magazine Luiza (R$ 661,50 no resumo da busca). https://www.amazon.com.br/Calibrite-CCC-ColorChecker-Classic/dp/B0973JYKQD e https://m.magazineluiza.com.br/busca/colorchecker+nano+calibrite/
- **DEDUÇÃO.** O IT8.7/2 (288 cores) dá perfil melhor que o ColorChecker de 24 cores. O ColorChecker serve bem para **verificação** (conferir se a cor está no lugar), não tanto para criar o perfil.

### 3. Fluxo com WIDEsystem/Nextimage (sem Open.NEXT)

- **FATO.** O ArgyllCMS (grátis) cria perfil ICC de scanner: `scanin` lê a digitalização do IT8.7/2 com o arquivo de referência do lote, e `colprof` gera o perfil. https://www.argyllcms.com/doc/scanin.html e http://www.argyllcms.com/doc/Scenarios.html
- **DEDUÇÃO.** Esse perfil corrige **só a cor**, depois da digitalização (pode entrar no pipeline TIF→JPG). Ele não corrige listras entre câmeras nem nivelamento. Só vale se a calibração guardada hoje no scanner ainda estiver boa.
- **DEDUÇÃO.** O WIDEsystem continua exigindo a folha Contex para "Full Calibration" (ver relatório 17: checagem "folha certa" e bloco legível por máquina). Alvo de terceiros não entra ali.

### 4. Alvo impresso

- **FATO.** O ArgyllCMS consegue usar um scanner já perfilado para estimar cores de uma prova impressa, mas a própria documentação marca isso como "NOT recommended". http://www.argyllcms.com/doc/Scenarios.html
- **DEDUÇÃO.** Imprimir um IT8 no plotter da CAMP sem medir as cores com espectrofotômetro dá um alvo de valores desconhecidos. Ele serve para conferir **geometria, costura e listras**, não para cor.
- **IDEIA.** Para a faixa branca de 42" do nivelamento: um rolo de papel fosco de plotter de 44" (1.118 mm), que é largura padrão. O primeiro teste barato: digitalizar 1 m desse papel em modo bruto no Open.NEXT e ver se a curva por coluna fica lisa. A faixa preta pode ser um cartão preto fosco; conferir no código se o Open.NEXT aceita leitura com lâmpada apagada em vez disso (**NÃO VERIFICADO**).

### 5. Limites de qualidade para acervo

- **FATO.** As diretrizes FADGI (3ª edição, 2023) tratam de digitalização de grande formato e usam alvos de medição (DICE/GoldenThread) e software de conformidade (OpenDICE, grátis). https://www.digitizationguidelines.gov/guidelines/FADGI%20Technical%20Guidelines%20for%20Digitizing%20Cultural%20Heritage%20Materials_3rd%20Edition_05092023.pdf e https://www.digitizationguidelines.gov/guidelines/digitize-OpenDice.html
- **FATO.** O GoldenThread Device/DICE Level Target é vendido para validar fluxos FADGI 3 estrelas em scanners de folha. Preço não publicado. https://thecrowleycompany.com/digitization-products/accessories/targets/goldenthread-device-dice-level-target/
- **DEDUÇÃO.** Um alvo de terceiros com perfil ICC entrega cor "boa para acervo" se o scanner estiver nivelado. Sem nivelamento correto (folha oficial ou faixa branca de qualidade), as listras entre câmeras aparecem e nenhum perfil de cor resolve. Não conferi os limites numéricos de ΔE da FADGI; ver a tabela na edição de 2023 antes de declarar "conformidade".

## O que isso muda para a CAMP

1. **Prioridade continua sendo a folha oficial**, comprada ou emprestada (relatório 17). Qualquer lote serve: baixar o .it8 do lote no site da Contex.
2. **Comprar um IT8.7/2 reflexivo 13×18 cm** (~US$ 45, LaserSoft ou similar) só quando já houver caminho de uso: Open.NEXT, ou perfil ICC com ArgyllCMS. Não há loja no Brasil; avaliar com o caixa da CAMP.
3. **Para verificação de cor no dia a dia**, o ColorChecker Classic vendido no Brasil (~R$ 660) é suficiente; ele também serve para as câmeras de fotografia da CAMP.
4. **Não rodar "Full Calibration" no WIDEsystem com alvo improvisado.**
5. **Teste barato no Open.NEXT (só leitura, PC Linux à parte):** digitalizar 1 m de papel branco de plotter 44" e ver o perfil por coluna. Se ficar liso, o kit "papel 44" + IT8 de terceiros" é viável como plano B.
6. **Medir a qualidade com o OpenDICE** (grátis) antes de afirmar que o acervo segue padrão FADGI.

## Fontes

- Open.NEXT, README e `ctx/calibration.py`: https://github.com/Axotopia/contex_scanner_open
- LaserSoft, alvos IT8: https://www.silverfast.com/products-overview-products-company-lasersoft-imaging/it8-targets-for-scanner-calibration-profiling-for-predictable-brilliant-colors/
- LaserSoft, arquivos de referência: https://www.silverfast.com/it8calibration/en.html
- Wolf Faust: http://www.targets.coloraid.de/
- Reddit r/AnalogCommunity (só resumo): https://www.reddit.com/r/AnalogCommunity/comments/1p6u31j/it87_targets/
- DPReview, preço Wolf Faust: https://www.dpreview.com/forums/threads/profiling-going-mad.1581008/
- eBay, IT8 (só resumo): https://www.ebay.com/shop/it8-target?_nkw=it8+target
- ColorChecker no Brasil: https://www.amazon.com.br/Calibrite-CCC-ColorChecker-Classic/dp/B0973JYKQD e https://m.magazineluiza.com.br/busca/colorchecker+nano+calibrite/
- ArgyllCMS: https://www.argyllcms.com/doc/scanin.html e http://www.argyllcms.com/doc/Scenarios.html
- FADGI 3ª ed.: https://www.digitizationguidelines.gov/guidelines/FADGI%20Technical%20Guidelines%20for%20Digitizing%20Cultural%20Heritage%20Materials_3rd%20Edition_05092023.pdf
- OpenDICE: https://www.digitizationguidelines.gov/guidelines/digitize-OpenDice.html
- GoldenThread (Crowley): https://thecrowleycompany.com/digitization-products/accessories/targets/goldenthread-device-dice-level-target/
- Relatório 17 desta pasta (folha oficial, lotes .it8)
