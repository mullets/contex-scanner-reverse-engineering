# R08 · Branco, preto e alinhamento de cinco câmeras

A bancada executou a DLL x86 ScanTrustWorker do WIDEsystem 5.7.4, build 97539, com o PDF integral da R08. **A seta não alterou os resultados observados.** Ela fica nos primeiros 22 mm da borda de entrada. As janelas de medição de branco, preto e alinhamento começaram respectivamente em 219,6, 337,3 e 440 mm.

[Resumo numérico](resumo.json) · [Cenários e retornos](casos.csv) · [Leituras das cinco câmeras](alinhamento/assimetrico.csv)

| Ensaio | Resultado em memória |
|---|---|
| Tarefa básica | Nos dez cenários, os dados coincidiram com os da R07, exceto pelo nome e pela identificação do PDF. As duas execuções nominais a 600 e 1.200 ppi retornaram 0 e pediram 60 envios cada. |
| Aquisição de faixas | Oito dos onze casos chegaram ao retorno. O ensaio interrompeu três na segunda repetição solicitada. Os onze registros e os três conjuntos de somas coincidiram com a série de captura anterior. |
| Sinal e detecção de preto | Os 38 controles de sinal e as transições da R06 foram reproduzidos. No fluxo hipotético, a rotina reconheceu a entrada da faixa preta em 303,763 mm a 600 ppi e 303,752 mm a 1.200 ppi. |
| Alinhamento nominal | As quatro emendas foram válidas nas 465 leituras. Retorno 0. |
| Alinhamento assimétrico | As quatro emendas foram válidas nas 475 leituras. A amplitude vertical passou de 3,481 para 0,094 pixel. Retorno 0. |
| Controle de desfoque | O cenário de desfoque de 1 pixel parou na primeira leitura com 0x80370401, como na R06. |
| Controles das emendas | Cinco deslocamentos, 126 combinações de posição e desfoque e onze verificações finais coincidiram com a R06. O controle vertical rejeitou deslocamentos de +6 e −6 pixels na câmera C. |

Os retornos de erro e as interrupções deliberadas dos controles também se repetiram. No teste que substitui preto por branco a tarefa voltou a retornar zero. Isso impede inferir fidelidade óptica a partir do retorno. As faixas foram modeladas com linhas repetidas da arte. Preparação, captura e transporte, referências de sensor, atuadores e gravação física dependem de simulações. Não houve comunicação com o scanner nem escrita persistente.

A comparação opcional com 16 perfis de dois diagnósticos antigos conferiu os testes históricos. Esses perfis são anteriores à R08. Os arquivos pessoais de origem e a DLL não acompanham os resultados.

## Reprodução

Usar a pasta deste documento, Python 3.12 com as dependências da R07 e uma cópia local da DLL x86 indicada. O primeiro comando Python confere os arquivos arquivados sem carregar a DLL. O segundo reexecuta os quatro grupos em uma pasta nova. Para incluir os perfis antigos, adicionar a opção `--con primeiro.con segundo.con` na mesma ordem da R06. O último comando confere os resultados recalculados. Sem os dois diagnósticos, somente a comparação histórica opcional é omitida.

```sh
R07="../../../R07"
PDF="../../CAMP_HD_Ultra_Full_Calibration_R08.pdf"
DLL="/caminho/ScanTrustWorker.dll"
export OPENBLAS_NUM_THREADS=1
python -B comparar.py "$R07" "$PDF" .
python -B repetir.py "$R07" "$DLL" "$PDF" nova_execucao
python -B comparar.py "$R07" "$PDF" nova_execucao --gravar
```

A opção `--parte` aceita `capturas`, `ciclos`, `basico6` ou `alinhamento`. O programa carrega diretamente a página R08 em lugar da entrada compactada antiga. Os arquivos em basico6 e alinhamento usam os métodos da R06 e os demais usam os da R07. A comparação de JSON é feita campo a campo, a dos CSVs de alinhamento por texto e a dos NPZ pelos valores de cada vetor.

DLL SHA-256 `c0591ffff90a1a5488fc0a6238662b181110c7b78e5670c69000bc9e2095e174`.
