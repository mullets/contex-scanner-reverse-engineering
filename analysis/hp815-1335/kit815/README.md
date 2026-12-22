# HP 815mfp • Kit 815-M01 • Ajuste, foco, junção e cor

22 de dezembro de 2026 · CAMP · SCANtest 02885 · Scanner Maintenance 02747 · Firmware 6G, executável 1335

**Resultado de emulação.** As duas sequências concluíram a verificação de cor em oito estados cada. Em dois estados a transição AB ficou no limite do teste 9. O teste 10 requer avaliação visual. As três provas continuam sem medição em um HP 815mfp físico.

## Identificação

| PDF numerado | Tamanho em milímetros | Emprego no ensaio |
|---|---|---|
| [815-01-R03](kit/815-01-R03.pdf) | 1.100 × 120 | Óptica no gabarito do 27, traçado do 10 |
| [815-02-R01](kit/815-02-R01.pdf) | 1.066,8 × 240 | Foco fino no 27 e teste 9 |
| [815-03-R24](kit/815-03-R24.pdf) | 1.066,8 × 600 | Teste 11 e Scanner Maintenance com sRGB incorporado |

[Identificadores e SHA-256](kit/codigos.json) · [Registros por caso](resultados.csv) · [Orientação e fotos de referência](BANCADA.md)

Os códigos foram inseridos em títulos existentes. Nenhuma das grades de medição foi deslocada. Na R24, os 288 campos coloridos da carta continuam associados ao perfil ICC sRGB. Os códigos de identificação das provas pertencem à CAMP.

## Sequências e transferência de estado

1. Os dois vetores iniciais reúnem posição, inclinação, ampliação e desfoque. As séries 050 e 100 partiram de desvios simulados de foco de 0,050 e 0,100 mm. As combinações pp, pn, np e nn variam os sinais das perturbações nas câmeras A e B. São perturbações controladas. Oito casos relacionados não permitem estimar a probabilidade de êxito em uma máquina real.
2. O [27](kit27) regulou A, regulou B e releu ambas sem movimentos novos. As 16 releituras dos 8 pares confirmaram o ajuste. Quatro controles com desfoque inicial de 0,120 mm pararam em 13. O alvo trocado parou em 46. B imobilizada manteve ampliação pendente em 48.
3. O [9 e o 10](kit9) leram os vetores antes e depois do 27, sem modificá-los. O 9 passou de 4/8 a 8/8. Em 100pp e 100pn a junção AB ficou em 0,8000. Acrescentar 0,001 mm ao desfoque modelado de A em cópias desses dois estados reduziu AB a 0,7714. A e B continuaram OK em separado. O 10 reproduziu 34 perfis de 21.360 amostras, incluindo controles, sem diferenças. Um sinal plano também produz um traçado.
4. No ramo [hp](kitSM/hp.jsonl), o ajuste mecânico do 27 segue para a manutenção. No ramo [todos](kitSM/todos.jsonl), o [11](kit11) executa primeiro o alinhamento vertical e depois a junção. Foram 79 comandos de movimento vertical, distribuídos por 5 pares. Os 8 pares mudaram em X. Os resíduos absolutos máximos foram 0,024345 pixel em Y e 0,338601 pixel em X.
5. Em ambas as vias o SM recebe o estado mecânico e identifica o marcador da R24 a 200 ppi. Na via todos, a leitura do marcador já inclui as correções totais do 11. Os resultados de alinhamento calculados separadamente pelo SM entram na captura de cor. A via todos não precisou de movimento vertical adicional. As posições finais foram idênticas às da via hp. O verificador cruza esses estados sem somar o deslocamento duas vezes.

## Cor e memória

- O marcador V2 selecionou IT8DATA.it8 em 16/16. A resposta de uma impressão ideal foi modelada aplicando uma única transformação inversa sRGB antes da óptica. Sem medição da impressão e dos sensores, esta continua sendo uma hipótese física.
- [O transporte emulado](kitSM/sessao.py) executou os quatro pedidos de captura por caso, retornando as tabelas e matrizes derivadas do 1335. O programa pediu gama 1,0. As janelas RGB de 424 ppi começaram em Y de 1201 a 1204, em unidades de 1/1200 de polegada. Os níveis pedidos em FA/02 foram 255, 276, 254 e 276.
- [A rotina de cor](kitSM/ensaio.py) leu a carta, calculou as duas matrizes, releu a carta com as matrizes aplicadas e avaliou os limites finais. ALE de 2,060695 em NTSC e 9,015840 em sRGB, com limite 20, nos dois percursos. Trata-se da métrica interna do programa. A carta fica na câmera A e não substitui uma avaliação independente da uniformidade de B.
- [A etapa final](kitSM/fechar.py) percorreu o trecho 0x43F811 até 0x43FB2A. Os dois blocos de 18 bytes de WB 01/07 foram escritos nas posições 0 e 18 de uma RAM virtual. Os 36 bytes conferem com os coeficientes quantizados. O transporte interceptou o envio FD/05. O relógio e a indicação de prontidão são respostas simuladas. Nenhum comando foi enviado ao scanner físico.

## Auditoria local

Na raiz desta pasta, execute `python -B conferir.py` sem a opção de otimização. A biblioteca padrão do Python basta. O programa confere os registros existentes e compara a tabela CSV, os estados, os controles e os hashes. O ZIP de bancada inclui também o manual 815-M01 em A4 com fotografias e a ficha de serviço preenchível. As fontes visuais estão indicadas no manual e em BANCADA.md.

A nova execução das rotinas x86 requer as dependências e os arquivos de serviço locais. Os executáveis, drivers, firmware e arquivo IT8 proprietários foram excluídos. Use Python com Unicorn 2, PyMuPDF, NumPy, SciPy e pefile. A extração local do CD usa dissect.util. Veja os passos e entradas dos testes [27](kit27/README.md), [9 e 10](kit9/README.md) e [11](kit11/README.md). As pastas re27, serie27 e serie9 contêm os módulos de apoio. O carregador do 27 verifica ainda as referências de versões anteriores, as capturas CON e os binários originais da bancada.

Para repetir a etapa de cor em uma cópia de trabalho, coloque 1335ff.bin na raiz, SM.exe e it8data.it8 em kitSM e uma cópia de SM.exe em alvo, observando os hashes conferidos pelo código. Em kitSM, execute `python -B ensaio.py hp` e `python -B ensaio.py todos`. Essas chamadas recriam os respectivos arquivos JSONL. Execute novamente a auditoria a partir da raiz.

O ensaio liga rotinas x86 originais em instâncias separadas, com imagens obtidas dos PDFs e transferência explícita dos estados. A interface Windows, o fluxo de eventos, o motor, os CCDs, a referência branca, a memória de linearidade e parte do transporte FireWire são simulados. A sessão não equivale à execução de uma instalação completa do XP com scanner conectado. A verificação física precisa incluir escala, suporte, repetibilidade, junção e medições de cor antes de qualquer gravação no equipamento.
