# Fonte nova do HP 815mfp: base de 12 V / 250 W com quatro trilhos regulados

**Decisão do Rafael, 15/dez/2026:** aposentar a PPQ-1003D (partida não confiável desde o início; em 15/dez o indutor de 4 enrolamentos partiu ao ser retirado) e montar uma fonte nova para o scanner. Material comprado no Mercado Livre; montagem prevista para **16/dez**.

Substitui o plano [solucao-barata-fonte.md](solucao-barata-fonte.md) (ATX + módulos): a ideia é a mesma, mas a base passa a ser uma fonte de 12 V / 250 W que o Rafael já tem.

## Arquitetura (definida pelo Rafael)

```
Fonte 12 V / 250 W ──┬── elevador (step-up) 12→~26 V ── regulador 24 V ── voltímetro ──► 24 V  (V4)
                     ├────────────────────────────────── voltímetro ────────────────► 12 V  (V3)
                     ├── regulador (step-down) → 5 V ── voltímetro ─────────────────► 5 V
                     └── regulador (step-down) → 3,3 V ─ voltímetro ────────────────► 3,3 V
Terra da fonte ─────────── terra comum de tudo ──────────────────────────────────► GND
```

- **24 V:** o 12 V é elevado por um conversor step-up e depois passa por um regulador, para estabilizar em 24 V.
- **12 V:** sai direto da fonte base, já regulado.
- **5 V e 3,3 V:** reguladores próprios.
- **Cada trilho tem um voltímetro digital**, para ver a tensão o tempo todo.

## O que o repositório já sabe e vale para a montagem

- **Faixas do scanner (manual Contex):** 3,3 V ± 0,1 V (mínimo 3,20 V). O trilho de "5 V" da Contex é **5,3 V (+0/−0,1 V)**; a ATX não servia justamente por entregar 5,0 V ([solucao-barata-fonte.md](solucao-barata-fonte.md)). Ajustar o regulador de 5 V para 5,3 V medidos no J18, a confirmar na placa.
- **Conectores da PPQ (manual FSG/MTM/001 §3.3.2):** CN3 = 3,3 V e GND; CN2 = 5 V, V3 (12 V) e V4 (24 V). A numeração dos pinos no manual é a inversa da do datasheet: **guiar-se pela serigrafia** ("3.3V", "G", "5V", "V3", "V4"), nunca pelo número. Pinagem do **J18** do lado do scanner: conferir com multímetro antes de energizar.
- **Medir no J18, não na saída do módulo:** a queda nos fios tira o 3,3 V da faixa. Fio de 18 AWG ou mais grosso no 5 V, no 3,3 V e no terra.
- **Sequência de subida:** a hipótese principal do problema de partida da PPQ era o 3,3 V subir **depois** do 5 V (mag-amp). Com a ATX (trilhos subindo juntos) o scanner sempre partiu. Na fonte nova, ligar tudo pela mesma chave e observar a partida.
- **Medições pendentes que a montagem resolve:** corrente real de cada trilho (para dimensionar fusíveis e reguladores) e ripple/ruído do 3,3 V, suspeito na falha a S400 do FireWire.
- **Proteção:** falha de um regulador pode jogar a entrada na saída. Fusível na entrada de cada trilho e proteção de sobretensão no 3,3 V e no 5 V antes de ligar ao scanner (ver a seção de proteção do plano anterior, ainda não validada).

## Dimensionamento (15/dez 17h45)

- **Fato (datasheet Mean Well, research/psu/01):** a PPQ-1003D entrega nominalmente **3,3 V 10 A, 5 V 10 A, 12 V 2 A e 24 V 0,3 A**. As cargas grandes são o 3,3 V e o 5 V; o 24 V é pequeno.
- **Dedução:** a base de 12 V é a escolha certa (o step-up do 24 V só precisa de ~0,7 A na entrada para 0,3 A na saída). Uma base de 24 V só faria sentido se o 24 V fosse a carga grande, e não é.
- **Módulo comprado: LM2596 com display** (anúncio: entrada 4–40 V, saída 1,25–37 V, **2 A contínuos**, 3 A com dissipador). **Não verificado** se basta para o 3,3 V e o 5,3 V: a corrente real do scanner ainda não foi medida (a PPQ é de 10 A nesses trilhos). Usar o LM2596 nesses trilhos só se a corrente medida ficar abaixo de ~1,5 A; acima disso, módulo buck de maior corrente (o plano anterior previa os de 20 A) e o LM2596 fica como mostrador/trilho auxiliar. O LM2596 é step-down: não serve para gerar 24 V a partir de 12 V.

## Ensaio antes de ligar ao scanner

1. Cada trilho ajustado no voltímetro **sem o scanner**, com carga de teste.
2. Subida e desligamento com o osciloscópio (DSO152), sem sobressinal.
3. Pinagem do J18 conferida.
4. Ligar ao scanner, medir de novo **no J18** e ajustar.
5. Registrar tensões, corrente de cada trilho e número de partidas certas em [hp815mfp-registro-de-testes.md](hp815mfp-registro-de-testes.md).

Pendente: lista do material comprado (modelos e correntes nominais dos módulos e da fonte de 250 W).
