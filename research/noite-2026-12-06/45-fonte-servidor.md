# 45 · Fonte de servidor usada (12 V) + módulos DC-DC

Rótulos: **FATO** = li na página ou no arquivo citado. **DEDUÇÃO** = raciocínio meu. **NÃO VERIFICADO** = só vi o trecho do buscador. **IDEIA** = proposta sem prova, com o primeiro teste barato.

## Resumo

1. É viável. Uma fonte HP de servidor usada (HSTNS-PL14, 460 W, 12 V 38 A) sai por **cerca de R$ 150 numa loja de SP**. Ela funciona sem carga e tem PFC. Também tem 12 V de espera (standby) e um pino de liga/desliga.
2. O caminho completo (fonte + placa breakout + os mesmos módulos da "solução barata") fica em **cerca de R$ 300 a 400**. A rota HRP-150-24 + módulos passa de R$ 650.
3. **Mas ela não ganha da ATX que a CAMP já tem (custo zero).** Só vale comprar se a ATX der problema no teste: 12 V instável sem carga no 5 V, ou partida ruim.
4. O que ela tem de diferente e útil: liga só a saída principal por um pino, mantendo o standby ligado (bom para o relé dos temas 43/47 e para o ESP32). Também dá para ler a potência pelo PMBus (medição de consumo, NÃO VERIFICADO neste modelo).
5. Contras: é maior que a PPQ (fica fora do compartimento), tem ventoinha, o negativo vai ao terra e o 12 V fica no limite para o trilho de 12 V do scanner (pede um módulo a mais).

## Achados

### A. Preço e oferta no Brasil (vistos em 5–6/dez/2026)

| Item | Preço | Onde | Situação |
|---|---|---|---|
| HP HSTNS-PL14 460 W (P/N 499250-201), usada, "testada e validada", 15 em estoque | R$ 151,50 (R$ 145,44 no Pix) | IPLOJA (WhatsApp com DDD 11) https://iploja.com.br/produtos/fonte-servidor-hp-hstns-pl14460w-dl380-dl160-g6-g7-g8-g9-prateado/ | **FATO** |
| Mesma fonte | R$ 104,40 | Shopee https://shopee.com.br/Fonte-Hp-Proliant-460watts-Model-Hstns-pl14-12v-38-3a-Prateado-DI360-Dl380-i.532206244.22499190415 | NÃO VERIFICADO (trecho) |
| HP DPS-460EB 460 W, usada | R$ 289,00 | Net Computadores https://netcomputadores.com.br/p/499249001-fonte-redundante-hp-dps460eb/20962 | NÃO VERIFICADO (trecho) |
| Placa breakout "para fonte servidor HP" com botão de liga | ~R$ 70 | Mercado Livre https://produto.mercadolivre.com.br/MLB-5432795045-placa-breakout-para-fonte-servidor-gpu-mineraco-com-on-_JM | NÃO VERIFICADO (o ML pede captcha) |
| Dell 875 W (0W299G), usada | R$ 490 (esgotada) | mesma página da IPLOJA, "produtos similares" | FATO; mais cara que a HP |

- **DEDUÇÃO:** as breakouts do ML falam em "750 W/1200 W", que são HP "common slot". A 460 W também é common slot e usa o mesmo conector de borda de 64 vias. Então deve servir, mas **pergunte ao vendedor antes**. Sem breakout, dá para soldar os fios direto nos contatos dourados ou usar um conector de borda de 64 vias com passo de 2,54 mm.

### B. Como a fonte HP liga e o que ela entrega

- **FATO** (ficha da revendedora CASA, PDF https://www.casa.co.nz/equipment/power/psu/switching/12V38A-HSTNS-PL14/12V-38A-460W-HSTNS-PL14-Deployment.pdf):
  - saída de 12,0 V e 38,3 A, sem ajuste externo nem sensor remoto;
  - carga mínima de 1 %; a ficha diz "will run no-load" (funciona sem carga);
  - standby de 12 V com até 2,5 A, sempre ligado;
  - PFC ativo e proteções de sobrecorrente, sobretensão, subtensão e temperatura;
  - medidas de 240 x 86 x 40 mm.
- **FATO** (mesma ficha): para ligar, basta um jumper do pino 33 ao negativo e um resistor de 22 kΩ entre os pinos 36 e 37. Uma chave na linha 33–GND desliga só o 12 V principal, sem desligar o standby. Com a fonte fria, a ventoinha gira devagar. Aviso da própria ficha: **"output negatives are earthed"** (o negativo da saída vai ao terra).
- **FATO** (pinagem common slot, https://github.com/jayzosayers/Common-Slot-Server-Power-Supply-Breakout-Module):
  - 33 = EN (ativo em baixo); 36 = PRESENT; 37 = 12 V de espera;
  - 35 = PSOK (sinal de "fonte boa"); 31/32 = PMBus (I²C); 34 = monitor de corrente.
- **NÃO VERIFICADO:** o nível do ripple da HSTNS-PL14. Não achei datasheet da HP com esse número.

### C. Referência oficial de uma fonte de servidor parecida (Artesyn DS750PED-3, mesma pinagem da Dell D750E)

- **FATO** (datasheet https://www.artesyn.com/assets/ds750ped_ds_7db9fb58cc.pdf, p. 2):
  - regulação de 11,4 a 12,6 V; ripple de no máximo 120 mVp-p;
  - funciona dentro da regulação **com carga zero**;
  - da tomada até a saída: no máximo 2.200 ms;
  - **subida da saída de 5 a 50 ms**;
  - carga capacitiva aceita de 2.000 a 40.000 µF;
  - OVP com trava em 13,5–15 V;
  - leitura de potência de entrada pelo PMBus.
- **FATO** (EEVblog, https://www.eevblog.com/forum/projects/pinout-of-a-dell-d750e-s6-server-psu/): na Dell D750E, os pinos S13 (PS_ON_L) e S14 (PS_KILL_L) vão ao GND para ligar. É relato de fórum, mas confirmado pelo datasheet Artesyn acima.
- **DEDUÇÃO:** o ripple de 120 mVp-p no 12 V fica perto do limite de 150 mVp-p da PPQ no 12 V. Nos trilhos de 3,3/5,3 V, quem manda é o ripple dos módulos buck, não o da fonte.

### D. Encaixe no projeto da CAMP

- **Faixa do 12 V (DEDUÇÃO):** o scanner pede 12,0–13,0 V (`design/psu-v2/01-requirements.md`, R-V-03). A fonte de servidor entrega ~12,0–12,2 V; um relato de 12,2 V numa DPS-750RB está em reddit r/AskElectronics, NÃO VERIFICADO. Com a queda no fio, o J18 pode ficar **abaixo de 12,0 V**. Há duas saídas:
  - usar um módulo buck-boost ajustado em 12,5 V (2–3 A);
  - ou um buck alimentado pelo 24 V do conversor CY12S24V5A4L, como já prevê `docs/pt-BR/solucao-barata-fonte.md`.
  - Não recomendo subir a tensão por dentro da fonte (é parte de rede); `research/psu/09` §6 diz o mesmo.
- **3,3 V, 5,3 V e 24 V:** ficam iguais aos da "solução barata" (2 bucks de 20 A + o conversor de 24 V que a CAMP já tem). A fonte de servidor só troca a ATX como fonte do 12 V.
- **Rampa (DEDUÇÃO):** a subida de 5–50 ms (dado da Artesyn) pode ser tão lenta quanto a da PPQ (50 ms). Módulos buck sem pino de enable tendem a seguir a entrada. Então **a fonte de servidor sozinha não garante a subida rápida** que o relatório 24 aponta como suspeita principal.
  - O PS_ON ajuda pouco nisso: o standby fica pronto antes, mas a saída principal sobe no tempo da própria fonte.
  - Para garantir a subida, continue usando o relé de partida atrasada na saída (T8, temas 43/47).
- **Terra (DEDUÇÃO):** o negativo ligado ao terra é igual ao da ATX, que já funcionou. Não muda o caso do FireWire. Para isolar o laço de terra, o teste continua sendo o notebook na bateria (`research/psu/10`).
- **Espaço (FATO + DEDUÇÃO):** 240 mm de comprimento não cabe no envelope da PPQ, que tem 177,8 x 108 x 40 mm (`design/psu-v2/02-acdc-front-end.md`). A fonte fica do lado de fora, numa caixa ventilada, como a ATX hoje.
- **Para a psu-v2 (IDEIA):** uma fonte de servidor de R$ 150 poderia ser a entrada de um barramento de **12 V**, no lugar da HRP-150-24 (R$ 539,78), por um terço do preço. Mas isso perde as vantagens que justificaram o barramento de 24 V (R-BUS-03), a garantia de 5 anos e o encaixe no compartimento. Só faz sentido para protótipo de bancada.

### E. Custo comparado (DEDUÇÃO, com os preços acima)

| Rota | Fonte | Breakout/conector | Módulos (2 bucks + 12,5 V + fusíveis/TVS) | Total aprox. |
|---|---|---|---|---|
| ATX que já existe + módulos | R$ 0 | R$ 0 | ~R$ 120–160 | **~R$ 120–160** |
| Servidor HP usada + módulos | R$ 105–152 | ~R$ 70 (ou solda direta, R$ 0) | ~R$ 140–180 | **~R$ 250–400** |
| HRP-150-24 + módulos | R$ 539,78 | — | ~R$ 140–180 (os bucks precisam aceitar 24 V na entrada) | **~R$ 680–720** |

O preço do módulo buck-boost de 12,5 V não foi levantado: estimei R$ 20–40, **NÃO VERIFICADO**.

## O que isso muda para a CAMP

1. **Não compre agora.** Siga com a ATX + módulos (já planejado) e faça as 30 partidas a frio.
2. **Compre a HSTNS-PL14 (~R$ 150, IPLOJA, SP) só se a ATX falhar** por motivo de fonte: 12 V fora de 11,4–12,6 V sem carga no 5 V, quedas, ou ATX ruim. Antes, pergunte ao vendedor sobre garantia e se a breakout serve na 460 W.
3. **Se comprar, primeiro teste barato (sem o scanner):**
   - meça o 12 V sem carga e com ~5 A (resistor de potência);
   - capture a subida no osciloscópio (item OD-8);
   - meça o ruído da ventoinha com um app de decibelímetro no celular;
   - leia a potência pelo PMBus com o ESP32 (`tools/esp32-monitor`), alimentado pelo standby de 12 V. Se funcionar, a CAMP ganha um medidor do consumo total do scanner (ajuda no item OD-1).
4. Em qualquer rota, mantenha o **relé de partida atrasada** e um **módulo de 12,5 V** para o trilho de 12 V.
5. Instale **fusível na saída** de 12 V antes dos módulos. A fonte entrega 38 A, e a ficha da CASA alerta para potência "destrutiva".

## Fontes

- IPLOJA, HSTNS-PL14: https://iploja.com.br/produtos/fonte-servidor-hp-hstns-pl14460w-dl380-dl160-g6-g7-g8-g9-prateado/
- CASA (NZ), ficha de uso da HSTNS-PL14: https://www.casa.co.nz/equipment/power/psu/switching/12V38A-HSTNS-PL14/12V-38A-460W-HSTNS-PL14-Deployment.pdf
- Pinagem common slot: https://github.com/jayzosayers/Common-Slot-Server-Power-Supply-Breakout-Module
- Artesyn DS750PED-3: https://www.artesyn.com/assets/ds750ped_ds_7db9fb58cc.pdf
- EEVblog, Dell D750E: https://www.eevblog.com/forum/projects/pinout-of-a-dell-d750e-s6-server-psu/
- Trechos não verificados: Shopee e Net Computadores (acima); breakouts no ML: https://www.mercadolivre.com.br/placa-de-fuga-breakout-17-saidas-para-fontes-hp-750w-1200w/up/MLBU1938031807
- Repositório: `docs/pt-BR/solucao-barata-fonte.md`; `design/psu-v2/01-requirements.md`; `design/psu-v2/02-acdc-front-end.md`; `research/psu/09`, `research/psu/10`; relatório `24-teoria-partida.md` (T8).
