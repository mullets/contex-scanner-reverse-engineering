# Janelas de junção do HP 815mfp

Com a folha centralizada, trocar 42″ por 40″ conserva a área exigida para a junção das duas câmeras. O programa consulta a largura configurada no equipamento, 50.400 unidades de 1/1.200″ ou 42″. O centro físico da folha deve coincidir com o centro de leitura. A análise cobre apenas a junção. Não verifica a cobertura lateral das faixas de calibração nem a alimentação em máquina.

| Abertura | Y nominal desde a borda de entrada | Dimensões físicas | Quadro em 424 ppi |
|---|---|---|---|
| Primeira | 106,68 mm | 101,60 × 101,60 mm | 1.696 × 1.696 |
| Segunda | 495,30 mm | 101,60 × 63,50 mm | 1.696 × 1.060 |

X no equipamento é de 19″ a 23″. Na R24 de 42″, corresponde aos 482,6–584,2 mm da folha. Na R25 de 40″, corresponde aos 457,2–558,8 mm. Não se reescala o PDF. O recorte usa a coordenada Y efetiva de cada solicitação.

## Evidência x86

* O firmware 1335 retorna as páginas C1 e C3 pelos dois perfis HP 38 e 39, placa 0. A C1 no byte 28 traz a largura. A C3 no byte 8 traz 424 ppi. A bancada de imagem usa o perfil 38.
* Para tipo de aquisição zero, a janela é calculada por `Stitch.dll` 02885 em `111E43A0–111E45D9` e por `SM.exe` 02747 em `402100–402339`. O argumento de 79 bytes de `scanSetWindow` foi lido antes das chamadas em `111ED716` e `42F2D6`. A partir do byte 10 vêm dois inteiros de 16 bits em ppi e quatro de 32 bits, X, Y, largura e altura em 1/1.200″, todos big-endian. Os 80 registros de `janelas.csv` combinam os dois módulos, os dois perfis, as duas janelas e as dez fases do contador, com correção inicial nula.
* O teste 11 começa na primeira janela. Se faltar detecção, `111E1CDD` ativa a segunda. O controle branco percorreu ambas e falhou. No SM, a classe 2 lida nos marcadores aciona `43145B`, que seleciona a segunda janela via objeto + 0x4A8. Isso também muda a busca em `402FBF` e `40339D`. O controle de classe 1 só serve para comparar a primeira janela.
* As rotinas somam o campo de realimentação +0x1148 em polegadas antes da conversão inteira de Y. Depois, `111ED020` e `42EB40` acrescentam um contador cíclico de 0 a 9 unidades de 1/1.200″ com dispositivo +0x3C zerado. O 11 parte de zero e o SM de um, correspondente à aquisição anterior do marcador. Cada linha em `trilha*.json` reúne índice da janela, posição X, posição Y relativa, hash do quadro, contador após aquisição, Y comandado, campo +0x1148 e hash da solicitação. O contador ao fim da junção segue em `contador`.
* Em `ava.py`, o SM mantém o objeto e o quadro da AVA ao chamar `43D0B0`. A porta `4053C0` verifica a medida vertical. A passagem por `43D19F` e `43D1C6` com ponteiro não nulo evita outra leitura inicial. O último quadro vertical consta também como primeiro horizontal, com o mesmo hash e contador. `releitura.py` reproduz separadamente o controle anterior, com nova instância da etapa horizontal, referência Y herdada e uma aquisição adicional. Os resultados desse controle ficam em `releitura/kit11`.

## Resultados

As duas larguras passaram nos oito estados por percurso emulado. Em cada largura, o 11 e o SM direto emitiram 60 comandos F8 cada, enquanto a execução do SM após os ajustes do 11 não exigiu outros pulsos. O controlador opera com um ganho mecânico hipotético de 0,00005 µm por unidade de comando, limites de resposta simulados e geometria herdada do teste 27. A abertura principal resultou em contagens internas A/B de 3/3, a segunda em 2/2. O sucesso requer também o encerramento esperado, as tolerâncias e nenhuma nova tentativa pendente.

| Percurso | Maior resíduo X na R24, px | Maior resíduo X na R25, px |
|---|---:|---:|
| Teste 11 | 0,445322 | 0,445322 |
| SM com estado persistido | 0,411175 | 0,410468 |
| SM direto | 0,345644 | 0,358108 |
| Controle de classe 1 | 0,342327 | 0,342327 |

No segundo recorte, nas posições Y efetivamente usadas de 23.402 a 23.404, a subtração encontrou 9.211 pixels diferentes nos números da régua e 34 ou 35 pixels em uma coluna da graduação. O primeiro recorte foi idêntico. `diferencas.csv` informa os valores em mm em relação ao centro horizontal e à borda de entrada. `isolar.csv` testa a substituição de um grupo de pixels por vez, apenas na imagem sintética do SM direto na série 050. Nos quatro estados, substituir só os números da R24 pelos da R25 reproduziu exatamente os resultados da R25. Trocar apenas a coluna da graduação conservou os resultados da R24. A maior alteração no resíduo X foi 0,012464 px, sem mudar o comando horizontal.

Os testes negativos foram feitos sem AVA prévia, com papel branco e sem resposta ao comando horizontal. Todos falharam pelos critérios compostos. O último mostra por que o endereço de saída sozinho seria insuficiente.

## Reprodução

Conferência com Python padrão, a partir da raiz do ensaio, sem binários.

```sh
for l in 40 42; do FOLHA=$l python -B kit11/verificar.py; done
```

Para repetir a emulação, são necessários os binários legítimos com os hashes verificados nos scripts, PDFs, firmware, estados do 27, leituras do 9 e 10, marcadores e Python com Unicorn, NumPy, SciPy e PyMuPDF. Colocar os originais locais em `kit11/Stitch.dll`, `kit11/SM.exe`, `kitSM/SM.exe` e `1335ff.bin`. Os comandos a seguir regravam os resultados locais. Acrescentar `--conferir` a cada execução de `releitura.py` compara os JSONs existentes sem gravá-los.

```sh
python -B diag11/janelas.py
python -B diag11/diferenca.py
cd kit11
for l in 40 42; do
  export FOLHA=$l
  python -B bancada.py
  python -B bancada.py --direto100
  python -B controles.py
  python -B releitura.py
  python -B releitura.py --direto100
done
FOLHA=40 python -B isolar.py
```

O ensaio executa trechos x86 preservando a seção de código de cada módulo e usa chamadas emuladas para sistema operacional e transporte. Liga as etapas pela memória do objeto e por registros de estado, com o pacote da janela gerado em instância separada. O deslocamento e o desfoque são sintéticos. A execução não conecta hardware FireWire, não abre a interface completa e não comprova uma regulagem física.
