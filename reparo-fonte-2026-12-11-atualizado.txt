# Registro de manutenção — fonte chaveada Contex

Data: 2026-12-11

## Componentes incluídos na intervenção

| Silk | Componente | Tipo | Estado |
|---|---|---|---|
| SHR1 | TL431A | Referência de tensão ajustável | Trocado |
| ZD3 | 2SK2850 | MOSFET | Trocado |
| Q1 | 2SK1940 | MOSFET | Trocado conforme relato |
| Q4 | A1020 | Transistor PNP | Trocado |
| U1 | PC123 | Optoacoplador | Troca presumida; marcação à direita |
| U2 | PC123 | Optoacoplador | Troca presumida |
| J18 | FAN4803 | Controlador PFC/PWM | Troca sem confirmação explícita |
| U5 | LM358N | Amplificador operacional duplo | Trocado |
| SCR1 | BT169D | Tiristor SCR | Troca presumida |

Total: 9 componentes incluídos na intervenção (5 trocas registradas como concluídas e 4 sem confirmação explícita de conclusão).

## Pendências de substituição e compra

| Componente | Quantidade | Situação |
|---|---:|---|
| FSF05A60 | 1 | Não substituído; procurando original ou equivalente validado |
| SBL3040PT | 2 (a conferir) | Pendente segundo confronto com lista original |
| BYQ28X-200 | 1 (a conferir) | Pendente segundo confronto com lista original |
| AN7924T | 1 | Comprado, disponível na bancada, ainda não substituído |

A quantidade e o sufixo dos retificadores devem ser conferidos diretamente na placa. O usuário relatou três componentes restantes antes de esclarecer a situação do AN7924T; a contagem física ainda precisa ser reconciliada.

### Busca pelo FSF05A60

- Ainda não foi localizada uma opção de compra confirmada no Brasil.
- O P5F60HP2-5600 foi considerado, mas não deve ser adquirido como substituto sem validação dos datasheets; não há equivalência demonstrada.
- Antes de comprar outro modelo, conferir tensão reversa, corrente, recuperação reversa, queda direta, encapsulamento, isolamento e pinagem.

## Componente não substituído

- L7: identificação do componente não confirmada; intervenção adiada.

## Resultado do teste

- A falha original de inicialização persistiu após a intervenção.
- O equipamento não inicializou normalmente na primeira tentativa.
- Foi necessário reencaixar o conector para inicializar.
- A causa raiz permanece indeterminada.

## Próximos passos

- Verificar a sequência de partida, os transientes e o ripple das saídas da fonte com osciloscópio, utilizando sondas e procedimentos adequados à segurança elétrica.
- Investigar o circuito de reset e a alimentação da placa lógica.
- Confirmar as quatro substituições sem registro explícito de conclusão.
- Reconciliar a contagem física das peças pendentes e localizar o FSF05A60.
- Reinstalar dissipadores, isoladores e fixações antes de energizar. Não reconectar cabos com a fonte energizada.
- Evitar novas substituições indiscriminadas: a falha de partida ainda precisa ser diagnosticada.

## Estado ao encerrar a sessão

Fonte e scanner ainda não reparados. A intervenção não eliminou o sintoma original. O próximo teste deve registrar a partida a frio e comparar os sinais com uma inicialização bem-sucedida, preferencialmente por técnico equipado para trabalhar com fontes ligadas à rede.
