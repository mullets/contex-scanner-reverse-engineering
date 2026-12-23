# Detecção do preto da folha

**A DLL classificou a faixa preta da arte R04 como preta nas duas resoluções simuladas.** O sinal do papel é uma aproximação digital. O resultado mede a transição interna de busca em CalibrateBasic e não equivale à conclusão da tarefa.

O programa usa as mesmas hipóteses do teste principal para o caminho RGB com C1[0x04] igual a 0, incluindo a referência escura artificial no início de cada segmento. A função LineIsBlack em 0x10108CC0 usa um critério independente do máximo 50 da referência escura. Emula-se o acumulador do branco de uma linha, o estado 1 de busca a partir de 0x1010C8F4 e o desvio após a chamada em 0x1010D8A2. Pulam-se trechos de formatação de mensagens. O próprio x86 decide se muda de estado.

O limite inteiro é a parte inteira de dois terços da média do branco em 300 bytes. As duas somas do preto, cada uma de 300 bytes, precisam ficar estritamente abaixo de 300 vezes esse limite. Para uma linha de cinco segmentos iguais de 5.368 ou 10.736 pixels, os centros lidos em bytes estão registrados no JSON. A DLL usa aritméticas diferentes para os dois índices. A projeção em milímetros é linear e ignora as sobreposições entre câmeras.

- O raster RGB do MuPDF deu branco 240, 241, 237 e preto 56, 57, 58. Ambas as médias do preto ficaram em 57, abaixo do limite 159. A rotina saiu de Seek para Skip. O branco manteve a busca.
- As duas regiões com 158 avançaram. Com 159 ou 160 a busca continuou. Bastou elevar apenas uma das regiões a 159 para impedir a transição. Mantendo o preto em 57, o branco uniforme de 87 permitiu avançar e o de 86 não.
- Num fluxo hipotético contínuo do final da janela branca até o preto, o primeiro resultado positivo ocorreu perto de 303,76 mm a 600 ppi e 303,75 mm a 1.200 ppi. As linhas idênticas nas duas regiões foram agrupadas. A DLL calculou uma espera de 300 e 600 linhas, respectivamente. Não se mediram a posição física, o fluxo entregue pelo scanner ou o avanço real do papel.
- Em teste separado, o somatório x86 da segunda captura em 0x10114639 recebeu três cópias da linha preta. As 80.520 e 161.040 somas coincidiram com o cálculo independente. Essa operação não tem critério de aprovação.

As linhas uniformes foram rasterizadas a 150 ppi e reamostradas para o tamanho do perfil. As duas regiões na transição foram renderizadas diretamente a 600 e 1.200 ppi. As pequenas diferenças entre as cores vetoriais arredondadas do ensaio básico e os valores rasterizados são esperadas. A resposta espectral da impressão e os dados atuais do sensor continuam desconhecidos. Este teste não abrange a leitura do marcador.

Na raiz do pacote, após definir as variáveis DLL e KIT conforme o README, execute o comando abaixo.

```sh
python -B basico/preto.py "$DLL" "$KIT" > teste_preto.json
```
