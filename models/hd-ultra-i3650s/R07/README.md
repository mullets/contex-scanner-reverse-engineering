# CAMP · Contex HD Ultra i3650s · R07
23 de dezembro de 2026

**Próxima ação recomendada — imprimir somente a prova A4.** A bancada conseguiu ler o marcador, processar branco e preto, alinhar cinco câmeras simuladas e concluir o ajuste e a verificação de cor em cenários controlados. Não houve impressão, acesso ao scanner, execução contínua do assistente no Windows ou gravação de calibração. A compatibilidade da folha física continua em aberto.

[Relatório de três páginas](CAMP_HD_Ultra_Validacao_R07.pdf) · [Prova A4](folhas/CAMP_HD_Ultra_Prova_Grafica_A4_R07.pdf) · [Folha final](folhas/CAMP_HD_Ultra_Full_Calibration_R07.pdf) · [Plotter 24 pol.](folhas/CAMP_HD_Ultra_Plotter_24_R07.pdf)

## O que imprimir

1. Usar a prova A4 a 100%, com as mesmas configurações de tinta, papel, perfil e resolução de impressão da tiragem final. Desativar ajuste ao papel. Se necessário, imprimir em mídia maior e recortar em 210 × 297 mm sem alterar a escala. O A4 não entra no assistente.
2. Conferir 100 mm entre as marcas 10 e 20, marcador de 60 × 30 mm e moldura contínua. A trama deve ter linhas distintas com passo de 0,3048 mm. As prévias na tela podem fundir linhas. A referência da carta tem 288 campos. O marcador codifica branco e preto separados dela.
3. Se a prova for satisfatória, escolher um dos dois PDFs da folha inteira. O arquivo Full mede 1.105 × 593 mm. O arquivo Plotter usa 609,6 × 1.145 mm com o mesmo alvo girado e marcas de corte para obter 593 × 1.105 mm. Não imprimir os dois para o mesmo exemplar. Verificar dimensões nos dois eixos após a impressão.
4. Antes de qualquer calibração com escrita, confirmar a referência R220702.it8 disponível na estação e uma forma de recuperação dos ajustes atuais. O pacote traz a [referência usada em memória](r06/r05/entradas/R220702.it8). Ela descreve uma média de lote em papel fotográfico, sem medição da nossa impressão. A falta da referência provocou 0x8037020A no controle anterior. Um resultado positivo do detector não autoriza assumir fidelidade.

## Como medir a prova

- Digitalizar o A4 inteiro a 600 ppi em mesa plana, com a página em pé e alinhada às bordas do arquivo, sem ajuste automático, corte, correção de perspectiva, nitidez ou redimensionamento. Preservar o TIFF original e identificar o perfil. Para o script, gerar uma cópia RGB de 8 bits por canal em espaço conhecido. O programa de recorte exige aproximadamente 4.961 × 7.016 pixels e extrai 4.800 × 4.200 a partir de x = 80 e y = 430 pixels. A janela física começa a 3,4 e 18,2 mm do canto superior esquerdo. Verificar visualmente o recorte antes de interpretar os números.
- A digitalização combina o comportamento da mídia e do equipamento usado para a leitura. Para testar a reprodução de cor da impressão, usar espectrofotômetro e a [planilha de medições](medicao/modelo.csv) ou exportação CGATS, em Lab D50, observador de 2° e apoio branco conforme a referência. O [comparador](medicao/README.md) informa cobertura, erros de cor e resultados separados de W e B. Não preencher lacunas com zero.
- Na etapa de máquina, preservar uma leitura comum da folha integral antes da calibração, horários e capturas do assistente, SCANdump antes e depois e digitalizações do mesmo original de controle antes, depois e após reinício. Conferir as quatro emendas, neutralidade, escala e repetibilidade. Os [nove diagnósticos antigos](diagnostico/README.md) não registram um ensaio da folha nova.

## O que os arquivos demonstram

| Evidência | Resultado |
|---|---|
| [Conferência do PDF](checagens/pdfs.json) | Código com 800 módulos corretos. Os pixels dos 45 recortes de cor do PDF final conferem com os do teste de espessura. Os sete recortes A4 preservam escala 1:1. |
| [Calibração básica](basico/CICLO.md) | Dez ensaios da R07. Os nominais a 600 e 1.200 ppi chegaram ao retorno da tarefa com 60 envios simulados. A troca de preto por branco também retornou zero. |
| [Alinhamento](checagens/alinhar.json) | A faixa da R07 coincide com a da R04 em 600 ppi. Novo ciclo assimétrico com [475 leituras](checagens/assimetrico.csv), amplitude vertical de 3,481 para 0,094 pixel e quatro emendas válidas. |
| [Cor](cor/README.md) | A moldura de 0,75 mm teve 12 ganhos e nenhuma regressão em 45 pares com a R04. O código da referência e a abertura interna foram preservados. Dos 45 cenários da R07, 40 completaram o ajuste e a verificação. Os outros cinco pararam na detecção inicial com 0x8037020B. Os arquivos cadeia_*.json em checagens registram os ensaios do PDF final e suas segundas imagens calculadas. |
| [Prova A4 digital](checagens/a4_digital/externa.json) | A página A4 foi rasterizada a 600 ppi e lida pelo mesmo script destinado à futura captura. Retorno 0 e média ΔE76 de 1,53226 nos 108 campos. O nome externa identifica a entrada do software, não uma impressão. |

A R06 foi incluída como documentação e dependência de código. O relatório, o replay e as folhas dentro de r06 descrevem a R04. Para imprimir a candidata atual, usar apenas os PDFs em folhas na raiz da R07. Nenhum binário do fabricante ou SCANdump bruto é incluído.

## Reproduzir os ensaios

Usar Python 3.12 de 64 bits e as dependências listadas na R06. Trabalhar em uma pasta nova de resultados. Para executar o Worker, indicar uma cópia local da ScanTrustWorker.dll x86 do WIDEsystem 5.7.4 build 97539. A [R06](r06/README.md) documenta a obtenção e a extração. É possível conferir os resultados arquivados, medir um CSV e comparar diagnósticos sem o Worker.

```sh
sha256sum -c SHA256SUMS
python -m pip install -r r06/requirements.txt
python -B conferir.py
python -B medicao/autoteste.py
python -B basico/conferir.py
python -B diagnostico/autoteste.py
python -B medicao/medir.py leitura.csv resultado_lab --d50-2
python -B diagnostico/diagnostico.py antes.con depois.con > comparacao.json
```

Exemplo com uma digitalização da prova A4 em sRGB. A rotina não interpreta perfis ICC automaticamente. A opção linear só se aplica a uma fonte comprovadamente linear. Sem segunda imagem independente, a verificação calcula a segunda passagem a partir da primeira.

```sh
DLL="/caminho/ScanTrustWorker.dll"
python -B cor/recortar_a4.py prova.tif leitura_a4
python -B cor/avaliar_imagem.py "$DLL" leitura_a4/janela.png resultado_a4 --ppi 600 --codificacao srgb
```

Para repetir os ensaios a partir da arte vetorial fornecida, usar a sequência abaixo. O arquivo verificar.py confere também os pixels alterados nos testes de sensibilidade. Para regenerar cópias das folhas em outra pasta, usar folhas/variante.py com o diretório de destino. Uma nova serialização do PDF pode mudar seu identificador interno e o hash de arquivo.

```sh
python -B verificar.py "$DLL" repeticao
python -B basico/ciclo.py "$DLL" repeticao/base-600.json
python -B basico/ciclo.py "$DLL" repeticao/base-1200.json --ppi 1200
python -B alinhamento.py "$DLL" repeticao
python -B cor/cadeia_r07.py "$DLL" repeticao
```
