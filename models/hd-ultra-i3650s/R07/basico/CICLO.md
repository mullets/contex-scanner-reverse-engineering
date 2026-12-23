# Calibração básica da R07 no Worker 5.7.4

**Resultado condicional.** O corpo da tarefa retornou 0 em dois ensaios nominais, um a 600 e outro a 1.200 ppi. A R06 havia parado antes desse retorno. Nesta revisão, a própria tarefa também propagou as falhas de leitura e de envio. A execução foi isolada em memória e nenhum perfil foi enviado a um equipamento.

## Caminho executado

O ponto inicial é a leitura do marcador da R07. Os seis valores efetivos extraídos da tarefa de identificação foram aproximadamente (226,789, 227,040, 217,393) para o branco e (3,845, 3,935, 4,357) para o preto. O valor de verde foi duplicado para a referência em cinza, por hipótese. Os valores se referem à representação interna da tarefa. Não são medições colorimétricas da prova.

A bancada inicializa a geometria e executa o corpo de CTaskCalibrateBasic em 0x1009CDF0, o controlador 0x10116F30, a aquisição 0x10113540 / 0x101137E0, a preparação dos perfis em 0x1010FA80 e a sua divisão por câmera em 0x10119400. A bancada confere o retorno ao endereço sentinela e a restauração da pilha. Os resultados registram EAX ao final e, separadamente, o campo interno em +0x788.

Os arquivos em [ciclos](ciclos) incluem as médias centrais capturadas nas cinco câmeras, a contagem de linhas, as janelas, os eventos e as solicitações de transferência. Os conjuntos 2, 0 e 1 correspondem ao preto, ao branco e ao fundo. Em perfis, os canais 0, 1, 2 e 4 são R, G, B e cinza. Em transferencias, os três primeiros campos são conjunto, câmera de 0 a 4 e canal de 0 a 3, com o cinza codificado como 3. Cada perfil de largura total foi repartido em cinco vetores. Os perfis de fundo coincidiram com os de branco no teste nominal.

| Condição | Retorno da tarefa | Perfis antes da divisão | Envios tentados |
|---|---|---:|---:|
| Base a 600 ppi | 0 | 12 | 60 |
| Base a 1.200 ppi | 0 | 12 | 60 |
| Branco em lugar do preto | 0 | 12 | 60 |
| Inversa sRGB aproximada | 0 | 12 | 60 |
| Inversa sRGB e branco em lugar do preto | 0 | 12 | 60 |
| Inversa sRGB e preto forçado a zero fora da faixa escura | 0 | 12 | 60 |
| Referência interna RGB simulada em 51 | 0x843703DE | 0 | 0 |
| Interrupção no branco | 0x1234 | 0 | 0 |
| Interrupção no preto | 0x1234 | 0 | 0 |
| Falha no sétimo envio | 0x1234 | 2 | 7 |

Salvo indicação em contrário, usou-se 600 ppi. O código 0x1234 foi injetado deliberadamente na interface simulada. Na falha de envio, o campo interno permaneceu zero e a tarefa devolveu o erro. O programa gerou 0x843703DE na condição de referência interna em 51, distinta da faixa preta impressa.

## Por que não liberar a impressão grande

No ensaio base, as médias RGB centrais capturadas na faixa preta mudaram de (56, 57, 58) para (240, 241, 237) ao usar o branco em seu lugar. Mesmo assim, os vetores de saída dos dois ensaios coincidiram. Na alternativa linear, as médias passaram de (10, 10, 11) para (222, 224, 216) e os bytes centrais do perfil de preto mudaram de (231, 231, 229) para (225, 225, 225). Esses bytes descrevem o conteúdo do perfil calculado, sem interpretação como intensidade de luz. As duas variantes terminaram com sucesso. O resultado depende do modelo de sinal e não demonstra que a máquina possa prescindir da faixa de preto.

## Fronteira da emulação

- Os dez ensaios usam o PDF final R07. A [série de aquisição](README.md) com onze cenários auxiliares usa a R04. As faixas de referência permaneceram iguais. Foram repetidas linhas centrais rasterizadas em ambas as passagens, conforme a geometria daquele ensaio. No modo linear, a inversa da função de transferência sRGB é aplicada às amostras. O sensor físico pode seguir outra curva.
- As referências de sensor são sintéticas. Os primeiros 24 ou 48 pixels de cada segmento receberam nível 2 nos testes nominais. O segmento completo contém 5.368 ou 10.736 pixels. A forma de término dos blocos, o fluxo separado para cada faixa e o modo RGB seguido de cinza são premissas. A busca de transição contínua foi exercitada separadamente na R06.
- A inicialização completa do assistente, a leitura de perfis preexistentes, o ajuste ao vivo de ganho e offset, consultas de estado e a detecção da placa K não foram validados. Quatro respostas favoráveis foram substituídas em 0x1010B160, 0x10109690, 0x10109E60 e 0x10102050. O arquivo de cada ensaio lista esses pontos em etapas. Outros serviços da interface, do sistema operacional e do transporte foram simulados em ciclo.py e captura.py. A preparação com valores diferentes pode mudar o caminho do programa.
- As 60 chamadas de transferência de cada ensaio nominal terminam em um receptor em RAM, em 0x10030570. A execução não exercita a gravação persistente, o recarregamento, a recuperação dos ajustes ou o desempenho de uma digitalização posterior. A saída não contém um perfil instalável.

## Repetir

Na raiz do pacote, com a variável DLL apontando para a versão indicada no README principal, o exemplo abaixo repete o cenário alternativo em uma pasta de trabalho existente. As demais condições usam --ppi 1200, --modo sem_preto, --modo linear, --modo linear_zero, --modo falha_rgb, --modo erro_leitura, --modo erro_preto ou --falha 7. O cenário base a 600 ppi dispensa opções.

```sh
python -B basico/ciclo.py "$DLL" linear_sem_preto.json --modo linear_sem_preto
```
