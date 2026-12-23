# Identificação, perfil e janelas de aquisição

A [conferência da seta](seta.json) usa a página R08 e compara o desenho com a R07. A zona entre 25 e 593 mm foi idêntica a 600 ppi. Os nomes internos R04, nominal_R04, R04_RGB e R04_linear continuam nos resultados por compatibilidade com os leitores antigos. Para esses ensaios, repetir.py conferiu a identificação SHA-256 da R08 e substituiu a entrada PDF e a imposição girada em memória. As entradas de referência e os controles sintéticos aparecem separados.

- [Leitor x86](ensaios.csv) · 74 leituras exatas em 103 cenários, 29 rejeições e nenhuma aceitação com bits diferentes. A imagem histórica, a página nominal e a imposição retornaram R220702.it8. A hipótese de largura de 36 polegadas deu erro 853. Há um teste independente da geometria em [janela.json](../classicos/resultados/validacao/janela.json).
- [Transporte simulado](transporte.csv) · 78 leituras exatas em 86 tentativas. As oito falhas, em pares com e sem exigência IT8, foram nos ângulos de −4°, −3°, +3° e +4° com efeitos. O ensaio não fixa tolerâncias do aparelho.
- [Carta](carta.json) · 50 entradas com dois métodos de detecção, janelas, intensidade e controles. O primeiro detector localizou o alvo nas cinco resoluções com sinal linearizado e falhou nas cinco com RGB direto. O outro o encontrou em ambas. Os 4.320 centros das 15 leituras positivas da arte ficaram dentro dos campos. A [conferência RGB](cores_pdf.csv) apresentou diferença máxima de zero nível de 8 bits. A posição detectada muda com a moldura.
- [Referência externa](lotes.json) · as duas vistas públicas de outro lote concordam entre si. Há 62 bits diferentes em relação à R08. Os arquivos de referência são diferentes e a comparação não sugere trocar o lote.
- [Largura](largura.json), [perfil ToW42](perfil.json), [IT8](referencia_it8.json) e [EmptyScan](empty.json) verificam rotinas auxiliares com entradas controladas. O teste de perfil emprega uma página sintética, sem consultar a máquina.

## Repetição a partir desta pasta

Usar as dependências da R07 e R04, com a versão indicada da DLL. A opção --cinza no primeiro comando acrescenta a referência histórica de 26.322 × 13.992 bytes. O último par de testes usa o diretório de instalação extraído do WIDEsystem 5.7.4.

```sh
python -B repetir.py "$DLL" novos
python -B lotes.py --jpg "$JPEG"
python -B ../../seta.py --dll "$DLL"
python -B ../../../R07/r06/r05/diagnostico/validar_largura.py "$WS"
python -B ../../../R07/r06/r05/perfil/verifica_perfil.py "$WS"
```
