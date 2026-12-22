# HP 815mfp · M02 · Recuperação de foco entre A e B

22 de dezembro de 2026 · SCANtest 02885 · Scanner Maintenance 02747 · Firmware 6G 1335

**Correção do ensaio M01.** Dois pares receberam OK no limite em M01. Com amostragem mais fiel das barras da R01, os dois falharam até refinar o foco de A. A mesma DLL original deu OK após o ajuste. Os três PDFs preservam o SHA-256 da versão anterior. O M02 identifica o manual e o ensaio. A aprovação continua restrita à emulação.

| Estado dos casos 100pp e 100pn | Fim de A | Início de B | AB | Veredicto AB |
|---|---:|---:|---:|---|
| Resultado anterior reproduzido, prévia de 1.200 ppi | 84 | 105 | 0,800000 | OK |
| Mesma geometria e cálculo direto das barras | 85 | 107 | 0,794393 | Failed |
| Segundo 27 isolado, sem refinar o foco | 85 | 107 | 0,794393 | Failed |
| Regulagem guiada pelo contraste e revisão no 27 | 108 | 107 | 0,990741 | OK |

## Por que só dois pares

1. A [análise do assistente 27](ab27/README.md) mostrou que o operador virtual avançava ao primeiro quadro habilitado. Em pp e pn, A começava em X positivo. Menos picos da margem branca entraram no bloco inicial. A razão interna de uniformidade atingiu o nível de avanço antes do máximo de contraste. A mesma posição de A com outro estado de B repetiu o resultado. Zerar somente a inclinação deixou AB praticamente inalterado.
2. O [teste 9](ab9/README.md) usa os blocos válidos das pontas internas. Em cada bloco coleta 30 máximos e 30 mínimos e usa o oitavo de cada extremo. A razão menor/maior dos dois contrastes alimenta uma média de dez leituras válidas. Os indicadores de A e B têm critério próprio. O controle com dois contrastes muito baixos produziu AB igual a um e falha individual nas duas câmeras. A decisão é sempre a da rotina x86. Em particular, a comparação próxima de 0,795 depende da precisão da expressão usada pelo x87.
3. O [estudo de amostragem](abopt/README.md) explica por que 0,8000 era frágil. A 1.200 ppi, uma barra de 0,15 mm ocupa cerca de sete pixels. A fase da rasterização alterou picos e vales. O [modelo novo](vetorial.py) lê as 3.480 barras da faixa central e integra a distribuição gaussiana sobre os retângulos antes de quantizar o sinal. A amostragem discreta do CCD permanece. Projeções de alta resolução confirmaram a mudança de decisão. O cálculo contínuo se aplica à R01. A R03 e a R24 conservam suas projeções específicas.

## O que mudou na sequência

- A pasta [replica](replica) contém a reexecução do 27 com o modelo anterior. Os hashes dos históricos anteriores foram conferidos. A [primeira passagem corrigida](primeiro) usa o cálculo contínuo da R01 e confirma o mesmo estado mecânico nos oito pares. O 9 aprovou quatro pares antes e seis após o primeiro 27.
- O [operador virtual de foco](kit9/refinar.py) observa A, B e AB. O valor 0,90 é uma margem interna de investigação da bancada, separada do limite original do SCANtest. Abaixo dela ou com falha, o operador compara os dois sentidos de ajuste e procura o maior contraste do lado fraco, preservando o outro. Espera dez leituras válidas por posição na mesma instância do 9. Os seis pares com margem mantiveram a posição. Os dois restantes tiveram séries 85 → 98 → 72 → 104 → 108 → 107, com retorno ao máximo 108. A direção inversa do desfoque recuperou o mesmo contraste na experiência de controle. Os [registros](kit9/malha.json) incluem a leitura durante cada mudança e a posição escolhida.
- A curva de desfoque da busca é simétrica, em quadratura, com base de 0,050 mm herdada do ensaio anterior. Foi aplicada uma resolução virtual de 0,010 mm na componente de desfoque. O operador utiliza as medições de contraste para escolher a posição. Nenhum passo equivale a uma rotação ou deslocamento real do anel. O estado final de A nos dois casos foi σ 0,050100151 mm. Não se fixou a origem ou o veredicto de nenhuma câmera.
- [A nova verificação do 27](kit27/rever.py) parte dos dois vetores deixados pelo 9 e volta a selecionar A e B. Nos dois casos críticos a inclinação residual de A passou de 0,36 a zero no modelo. A largura permaneceu estável no percurso principal. Em quatro [controles separados](kit27/largura.json), uma mudança de ampliação de ±0,1% acionou a etapa 48 e terminou com aprovação no 27 e no 9. O [controle sem ajuste fino](kit27/sem_refinar.json) passou no 27 e voltou a falhar no 9.
- O [teste 9 final](kit9/leituras.csv) aprovou 8/8 em A, B e AB. O 10 reproduziu 726.240 ordenadas em 34 traçados, contando os controles. O 10 é visual e não dá aprovação automática. Os testes 9 e 10 foram refeitos usando a geometria efetiva saída do assistente. Os controles de sensibilidade usam cópias sem alterar a via principal.
- O [11 a 424 ppi](kit11) recebeu os estados conferidos. Em 8 pares, foram 60 comandos verticais F8 e correções horizontais nos oito. Resíduos absolutos máximos de 0,338601 pixel em X e 0,039174 em Y, contra 0,338601 e 0,024345 no ensaio anterior. A pior leitura vertical aumentou e ficou dentro dos critérios. O verificador manteve os limites do teste e registra separadamente a quantidade de movimentos e os extremos observados nesta nova série.
- [Sem o 11 prévio](kitSM/hp.jsonl) e [preservando o 11](kitSM/todos.jsonl), o SM concluiu os oito pares por via com posições finais iguais. No segundo percurso, não emitiu novo movimento vertical. O marcador V2 selecionou IT8DATA.it8 a 200 ppi. A carta foi relida a 424 ppi com as duas matrizes aplicadas, ALE 2,060695 em NTSC e 9,015840 em sRGB, limite 20. Os dois blocos de 18 bytes e o envio FD/05 foram interceptados em memória virtual. [Tabela por cenário e percurso](resultados.csv).

## Margem e limites

Nas [perturbações](kit9/estabilidade.csv), foram usados 13 deslocamentos de −0,030 a +0,030 mm e 5 escalas de 99,9% a 100,1%. Em pp e pn da série 100, 68 de 130 combinações passaram antes do refinamento e 130 depois. Os oito pares finais passaram em 520 de 520 condições. Mínimo AB 0,972727. Cada posição usa uma instância reinicializada para medir o efeito isolado. Outra série de 240 leituras consecutivas confere a média móvel sem reinicialização. Os controles de desfoque de A e B foram avaliados separadamente. A margem de posição não representa tolerância de produção ou probabilidade de sucesso.

As quatro partidas mais severas, com σ de 0,120 mm, continuaram parando na etapa 13. O operador de foco não atua se o 27 não identificar o padrão. Em bancada real, verifique o suporte e a imagem antes de prosseguir. A HP recomenda conferir a largura após intervir no foco, conforme o [capítulo 5 do manual de serviço](https://www.scribd.com/document/518970983/cc800-815-4200-series). O 27 usa R03 montada e R01 para o foco. O auxiliar 11 foi comparado nos dois percursos porque a manutenção inclui a própria junção.

O ensaio executa trechos nativos em instâncias separadas. Óptica, luz, movimento, aquisição, interfaces Windows, parte do FireWire e memória são simulados. O desfoque é uma aproximação espacial, sem medição de cada lente ou do papel. A calibração da R24 pressupõe uma impressão ideal com sRGB interpretado uma vez. O 11 e o SM podem gravar dados no equipamento. As provas são experimentais e ainda não servem como validação de cor para o acervo.

## Como conferir

Após extrair o pacote, execute `python -B conferir.py` na raiz, sem otimização. Basta a biblioteca padrão. A auditoria compara os três PDFs, os históricos, os estados antes e depois, a tabela de resultados, os controles e as matrizes. Os três PDFs de alvo estão em [kit](kit). A edição de bancada do ZIP inclui o manual ilustrado M02, com a orientação sobre AB na página 6.

Para refazer as execuções nativas, consulte as [dependências do kit anterior](https://github.com/mullets/contex-scanner-reverse-engineering/tree/main/analysis/hp815-1335/kit815). Os binários, drivers, amostras HP, firmware, arquivo IT8 e imagens dos CDs são insumos locais. Os módulos de emulação e os dados de conferência estão incluídos. As análises ab9, ab27 e abopt preservam os parâmetros originais para reproduzir a divergência. Em uma cópia de trabalho com os insumos verificados, use um processo por script na seguinte ordem.

1. Na raiz, execute `python replica/bancada.py`, `python primeiro/bancada.py`, `python kit9/refinar.py`, `python kit27/rever.py`, `python kit27/controle.py` e `python kit27/largura.py`.
2. Dentro de kit9, execute `python medir.py` e `python estabilidade.py`.
3. Dentro de kit11, execute `python bancada.py`, `python bancada.py --direto100` e `python controles.py`.
4. Dentro de kitSM, execute `python ensaio.py hp` e `python ensaio.py todos`. Volte à raiz para a conferência.
