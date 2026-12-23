# Tentativa do assistente original Scanner Maintenance 3185 — R12

## Resultado e limites

Executado o handler original de avanço `OnNext` em 0x44e9e0 no emulador x86 (SM.exe SHA-256 aa18b952b3f8cb5307de1ee82ab98610ad8e21bcb1a8f80802984aa39e4385cc). É diferente da R11, que só chamava o dispatcher dos nomes. O handler tem tabela de saltos 0x450014; o despacho em 0x44eadb seleciona os corpos reais do assistente.

Nesta máquina Linux não há Windows/Wine, USB do scanner nem KVM/QEMU. Não foi possível executar a aplicação MFC inteira, estabelecer a comunicação do driver ctx_ldr ou inicializar todas as classes OEM. Não se retorna sucesso artificial para chamadas não modeladas. A execução não é o wizard completo. Não houve escrita real em hardware.

### Sondagens do handler

`wizard_attempt.py` entra em estados independentes 8–22, 25–31 e 34–39, com objetos e respostas sintéticas (geração 6, ID HC68A, uma câmera hipotética, feature habilitada) e stubs limitados de UI. O papel ausente/presente é testado no estado 8. Foram 29 chamadas independentes, não sequência completa.

- Estado 8, papel ausente: retorno normal a 0x300000, permanece em 8, log OEM `OnNext::CTX_CALIBRATION_WIZARD_STEP_LOAD_PAPER::Paper Not Present`. O indicador de ausência foi injetado, não medido.
- Estado 8, papel presente: o corpo original 0x44f333 chama scanRead, scanObjectPosition, scanTestUnitReady e nova scanRead; o código aceita resposta de posicionamento sintética 0x30 e alcança scanInquiryPage, chamador 0x433134, com handle ainda nulo do objeto não inicializado. A emulação para explicitamente. Valores de resposta não confirmados no Hawk.
- 27 sondagens adicionais esbarram em ordinais MFC não modelados, objetos internos não inicializados ou scanReadBuffer. Várias alteram os números de estado antes de falhar. Isso não significa que executaram o trabalho de calibração daquele estado, e o estado 22 injetado não significa calibração aprovada.
- Nenhum estado destrutivo 40–49 de apagamento PMB/restauração foi sondado. Eventuais comandos send do estado 22 foram capturados apenas por stub; nenhum driver/dispositivo real existe.
- Em particular, PC Basic (25), aquisição Gray/RGB completa, ACS, Gray Test e Check Calibration não foram validados como assistentes ponta a ponta.

Veja `wizard_attempt.json` para PC, estados, logs, chamadas, stubs e falhas. Um retorno normal nos 29 ensaios (negativo folha ausente); 28 interrupções explícitas. O ambiente não é um substituto da estação XP ou do firmware.

### Replay independente de laboratório em sequência

`replay_lab.py` executa operações nativas separadas sobre R12: prontidão/transporte simulado, identificação original e IT8 original, modelo independente de branco/preto/cinza/ganho/registro e rotinas originais de matriz + Delta E em NTSC e sRGB. É uma orquestração CAMP, não o assistente original.

A aquisição digital R12 deu 288 campos; RGB idêntico a R11. Resultados da nova execução: NTSC 21,3759193 → 20,0988864; sRGB 20,1626206 → 19,7510071 (DN digital direto, reaquisição simulada por matriz, não leitura de impresso). Modelo de sinal: nominal e desequilíbrio corrigível passaram, seis condições anormais sinalizadas; cinco deslocamentos hipotéticos recuperados. A aceitação cromática fica indefinida sem lotes e limites OEM. O replay encerra expressamente **BLOQUEADO; approved=false; write=false**, não uma aprovação final.

### Reprodução

Na pasta R12 e com Python 3, dependências da R11, SM e referência extraídos de R09:

```sh
python wizard_attempt.py "$SM" wizard_attempt.json
python replay_lab.py "$SM" "$R12" "$REF" replay_lab.json
```

Não execute estes scripts com driver físico. Eles não se comunicam com o scanner.

## Próxima condição de trabalho

O passo faltante é disponibilizar a estação Windows XP/Windows com o SM3185 e driver instalados, e o Hawk funcional após reparo de alimentação e câmera, ou obter capturas de um scanner equivalente inicializado. Preservar backup restaurável e referência IT8 medida; registrar logs do assistente e os comandos/retornos do driver (inclusive inquiry/ReadBuffer), confirmar topologia e parâmetros. Executar inicialmente em ambiente isolado de firmware/PMB ou com estratégia de restauração verificada. Não iniciar gravação de produção com a folha LAB.
