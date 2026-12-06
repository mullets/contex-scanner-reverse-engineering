# 43 — Kit de "partida atrasada" (teste T8 do relatório 24) com peças do Brasil

Madrugada de 6/dez/2026. Só pesquisa e conta. **Nada foi montado nem medido.**
Base: relatório 24 (T7, T8, H1–H9), relatórios 12, 23 e 28, `docs/pt-BR/solucao-barata-fonte.md`, `design/psu-v2/01-requirements.md`, `research/psu/14`.
Rótulos: **FATO** (fonte citada), **DEDUÇÃO** (raciocínio meu), **NÃO VERIFICADO**, **IDEIA** (sem prova, com o primeiro teste barato).

## Resumo

1. O kit deve ficar **só no caminho do J18**, numa extensão Mini-Fit 2x4 encaixada entre o plugue original e a placa. Assim ele repete o reencaixe, sem cortar o chicote nem mexer na IMDB e na LMx.
2. Duas versões. **A (relés automotivos, ~R$ 70–110)**: copia o reencaixe, inclusive o "quique" do contato. **B (MOSFET IRLB3034, ~R$ 90–140)**: dá uma subida **limpa, monotônica e com tempo escolhido** (de ~4 a ~40 ms trocando um capacitor).
3. Fato que pesa contra a versão A: um relé automotivo de 40 A típico garante só **< 100 mΩ** de contato. A 5 A, isso pode tirar até 0,5 V do 5,3 V. É preciso medir a queda; o MOSFET (2,0 mΩ máx.) não tem esse problema.
4. Enquanto o kit espera (2 s), a PPQ fica quase sem carga. Na versão A, use o contato NF (87a) de cada relé para pendurar uma **carga fictícia só durante a espera**. Na B, use a carga do T7.
5. Ideia nova: a versão B permite **variar o tempo de subida** e achar o limite em que a placa deixa de partir. Isso testa a hipótese H1 diretamente, sem precisar achar o circuito de reset.

---

## Achados

### A. Onde ligar o kit (DEDUÇÃO, com base em arquivos)

- **FATO**: a PPQ alimenta três destinos: J18 da SUC, J10 da LMx e o cabo J2 da placa de interface (IMDB). O 3,3 V da IMDB vem direto da fonte (`design/psu-v2/01-requirements.md`, tabela da seção 2).
- **FATO**: a distribuição dos 13 fios é só hipótese: 2 fios de 3,3 V, 2 de 5,3 V, 1 de 12 V e 3 de GND no J18 (relatório 12, seção G). A pinagem do J18 está **NÃO VERIFICADA**.
- **DEDUÇÃO**: hoje, o que faz o scanner partir é tirar e repor **só o J18**, com a fonte ligada e os outros cabos no lugar. Um kit no J18 repete essa condição de forma exata. Um kit na saída da PPQ (CN2/CN3) seria outro teste: atrasaria também a IMDB e a LMx.
- **DEDUÇÃO**: não chavear o terra. Os três GND passam direto pela extensão (mesmo argumento do relatório 24, notas do T8).
- **DEDUÇÃO**: se o teste T3 (relatório 24) mostrar pré-alimentação da SUC pelo cabo da IMDB (J21), o kit no J18 **não** remove isso. Nesse caso, acrescente um quarto canal no 3,3 V do cabo J2 da IMDB.

### B. Peças vendidas no Brasil (FATO, páginas lidas em 6/dez)

| Peça | Onde | Preço visto | Observação |
|---|---|---|---|
| Módulo temporizador 12 V com NE555, atraso de 0 a 10 s, relé de 10 A | Usinainfo (HW-010, R$ 16,07, **sem estoque**); Saravati; Mercado Livre; Shopee | ~R$ 16–30 | Descrição: alimentado com 12 V, espera o tempo ajustado e liga o relé. Confirmar na bancada que ele **fica ligado** (há módulos de pulso único) |
| Relé auxiliar automotivo 12 V 40 A, 5 terminais (30, 85, 86, 87, 87a) | Eletroparts (R$ 11,82); ML com chicote 5 vias (R$ 19,80); Ampec (R$ 20,61, com suporte) | R$ 12–20 cada | Comprar **com chicote/soquete**, para não soldar no terminal faston |
| MOSFET IRLB3034 (TO-220, 40 V) | Eletronic Brasil, ETI Componentes, ML (kit 2 peças), Amazon BR | não anotado | Peça muito falsificada: comprar de loja com nota fiscal |
| Extensão Mini-Fit Jr 2x4 | Peças Molex (Digi-Key, frete alto) ou genéricos do ML (kit R$ 33) e Achei Componentes (terminais R$ 16) | ver relatório 28 | No plugue que vai no J18, terminal Molex genuíno (relatório 28) |

Links na seção Fontes.

### C. Dados das peças que mudam o projeto (FATO)

**Relé automotivo** (AZ973, Zettler, mini-ISO 40 A; modelo descontinuado, usado como **referência típica** da classe, não é a peça vendida no Brasil):
- Resistência de contato: **< 100 mΩ no início** (método de queda a 6 V e 1 A).
- Bobina de 12 V: 85 Ω (≈ 141 mA, ≈ 1,7 W). Fecha a partir de 7,8 V.
- Tempo para fechar: até 7 ms. Para abrir: até 5 ms.
- Há versões com diodo 1N4007 já ligado na bobina; a polaridade importa.

**IRLB3034** (Infineon):
- RDS(on) máx.: **1,7 mΩ com VGS = 10 V; 2,0 mΩ com VGS = 4,5 V**.
- VGS máx.: ±20 V. Limiar VGS(th): 1,0 a 2,5 V.
- Capacitância de entrada típica: ~10,3 nF.

**DEDUÇÃO (contas minhas)**, com a corrente do J18 ainda **não medida** (supondo 5 A por trilho):

| Elemento | Queda a 5 A | Efeito |
|---|---|---|
| Relé, pior caso da ficha (100 mΩ) | 0,5 V | Inaceitável no 5,3 V (tolerância +0/−0,1 V) e no 3,3 V (±0,1 V) |
| Relé "bom" (5–10 mΩ, valor comum, NÃO VERIFICADO para o relé comprado) | 25–50 mV | Aceitável |
| IRLB3034 (2 mΩ) | 10 mV | Desprezível; dissipa ~0,05 W, sem dissipador |

Conclusão: na versão A, **medir a queda em cada contato com o scanner rodando**. Acima de 30 mV, trocar o relé ou ligar dois contatos em paralelo.

### D. Versão A — relés automotivos (copia o reencaixe)

```
PPQ 12 V (tirado do fio 12 V antes do relé)
  └─ fusível 1 A ─┬─ módulo temporizador (VCC/GND) ── contato NA do módulo ─┐
                  │                                                         │
                  │   bobinas 85/86 dos 3 relés em paralelo  ◄──────────────┘
                  │   (1N4007 invertido em cada bobina)
Plugue original ──┤ 3,3 V ─► 30 │relé 1│ 87 ─► J18 3,3 V      87a ─► carga 3,3 Ω/10 W ─► GND
do chicote        │ 5,3 V ─► 30 │relé 2│ 87 ─► J18 5,3 V      87a ─► carga 2,5 Ω/50 W ─► GND
                  │ 12 V  ─► 30 │relé 3│ 87 ─► J18 12 V       87a ─► livre (ou 56 Ω/5 W)
                  └ GND (3 fios) ───────── direto ─────────► J18 GND
```

- Se um trilho tiver 2 fios no J18, os dois saem juntos do terminal 87.
- **Carga só na espera (IDEIA, DEDUÇÃO)**: no relé de 5 terminais, o 87a fica ligado ao 30 enquanto a bobina está desligada. Pendurando a carga no 87a, a PPQ tem 2,1 A no 5,3 V (2,5 Ω, valor do `research/psu/14`) e ~1 A no 3,3 V **só durante os 2 s**. Quando o relé fecha, a carga sai e a placa entra. O resistor esquenta só por instantes.
- Isso mantém o teste "limpo": durante a operação não há carga extra, então um 20/20 não pode ser atribuído à carga mínima (H3). O T7 testa H3 à parte.
- Risco (DEDUÇÃO): na troca do 87a para o 87 há alguns ms sem carga nenhuma. A PPQ pode dar um pequeno sobressinal. Medir com osciloscópio na bancada, sem o scanner.
- Consumo extra no 12 V: 3 bobinas ≈ 0,42 A, mais o módulo (dezenas de mA, NÃO VERIFICADO). A PPQ dá 2 A no 12 V e o consumo do scanner nesse trilho não foi medido. Medir antes.
- O diodo na bobina é obrigatório: sem ele, o desligamento da bobina joga um pico no 12 V que alimenta as câmeras.

### E. Versão B — MOSFET com subida controlada (copia a fonte ATX)

```
Timer (contato NA) ─► bobina do relé 3 (12 V) ─► relé 3 fecha: 12 V chega ao J18 primeiro
                                                     │
               12 V já chaveado (lado do J18) ──┬────┴─ 10 kΩ ─┬─ gate Q1 (5,3 V)
                                                │              C1 ─ GND ; 100 kΩ ─ GND
                                                └─ 15 kΩ ─┬─ gate Q2 (3,3 V)
                                                          C2 ─ GND ; 100 kΩ ─ GND
Q1 IRLB3034: dreno = 5,3 V da PPQ ; fonte = J18 5,3 V
Q2 IRLB3034: dreno = 3,3 V da PPQ ; fonte = J18 3,3 V
GND direto. Carga do T7 ligada do lado da PPQ durante os testes.
```

Como funciona (DEDUÇÃO):
- O MOSFET trabalha como **seguidor**: a saída acompanha a tensão do gate menos ~2–3 V. O gate sobe pelo RC; a saída sobe junto, **sem degrau e sem quique**.
- Ordem garantida: 12 V primeiro (relé), depois 5,3 V, depois 3,3 V (resistor maior no Q2). É a regra ATX "5 V e 12 V nunca abaixo do 3,3 V" (relatório 24, B1).
- Com 10 kΩ e 100 kΩ, o gate para em ~10,9 V. VGS final: 5,6 V no 5,3 V e 7,6 V no 3,3 V. Os dois acima dos 4,5 V da ficha. Nunca passa de 20 V.
- O diodo interno do MOSFET fica no sentido certo: com o MOSFET desligado, ele bloqueia a PPQ → placa.
- No desligamento, os dois gates descarregam juntos pelos 100 kΩ: os trilhos caem juntos.

Tempo de subida do 5,3 V, aproximado (DEDUÇÃO, conta com τ = 10 kΩ × C1; curva de transferência do MOSFET não lida, NÃO VERIFICADO):

| C1 | Subida aproximada | Corrente para carregar 4,7 mF (estimativa da psu-v2, NÃO VERIFICADA) |
|---|---|---|
| 0,47 µF | ~4 ms | ~6 A |
| 1 µF | ~9 ms | ~3 A |
| 2,2 µF | ~20 ms (limite ATX) | ~1,3 A |
| 4,7 µF | ~40 ms (parecido com a PPQ) | ~0,6 A |

- Não descer abaixo de ~4 ms: a corrente de carga dos capacitores da placa passaria do limite da PPQ (10 A nominal).
- A energia no MOSFET durante a subida é de dezenas de mJ: TO-220 aguenta sem dissipador (DEDUÇÃO).

**IDEIA — varredura do tempo de subida (o ganho principal da versão B):**
- Fazer 10 partidas com cada C1 (0,47 → 1 → 2,2 → 4,7 µF).
- Se a placa parte sempre com subidas curtas e começa a falhar a partir de um certo tempo, H1 (reset por RC sensível à rampa) fica quase provada. Esse limite também vira requisito para a psu-v2.
- Se falha mesmo com 4 ms limpos, H1 e H2 enfraquecem; sobem H7 (contato) e H9 (soft-power).
- Primeiro teste barato: montar só o Q1 e o Q2 numa barra de terminais, na bancada, com a PPQ e os resistores de carga do T7 no lugar da placa, e olhar a subida no osciloscópio.

### F. Cuidados com o mag-amp sem carga (DEDUÇÃO, com `research/psu/14`)

- Com o J18 "aberto", a PPQ parte só com a IMDB e a LMx. No 5,3 V isso fica muito abaixo dos 2 A mínimos (FATO para o mínimo, `research/psu/14`).
- Com pouca carga, o 3,3 V do mag-amp pode subir na partida (FATO, ST AN1007 citado no `research/psu/14`). A OVP dispara a partir de 3,6 V e trava.
- A IMDB fica ligada direto nesse 3,3 V. Ela já vê qualquer pico de partida hoje, mas com o kit o 3,3 V fica **mais leve** do que no uso normal.
- Por isso: carga no 87a (versão A) ou carga do T7 (versão B) **sempre ligada nos testes**.
- Na primeira vez, ligar a PPQ com o kit **sem o scanner**, só com as cargas. Medir 3,3 V e 5,3 V com osciloscópio. Se o 3,3 V passar de 3,45 V na partida, não ligar ao scanner.
- Sinal de OVP travada: todas as saídas em 0 V, e só voltam tirando da tomada (relatório 24, H8). Não danifica, mas o teste não vale.

### G. Segurança e montagem (DEDUÇÃO)

- Montar e desmontar **com o scanner fora da tomada**. A PPQ é de quadro aberto, com rede exposta.
- Tudo fica no secundário (até 24 V), mas 3,3 V e 5,3 V entregam mais de 10 A em curto. Usar fio 18 AWG e isolar todos os faston.
- Fusível de 1 A só na derivação de 12 V para o módulo e as bobinas (fiação nova). Nos trilhos principais, a PPQ já limita a corrente; um fusível ali poderia abrir com a corrente de carga dos capacitores.
- Antes de ligar: conferir a pinagem do J18 por continuidade (relatório 24, nota do T8; relatório 12). Testar o módulo temporizador sozinho com uma lâmpada de 12 V.
- Encaixe da extensão: um cabo de extensão "EPS 8 pinos" de PC também é Mini-Fit 2x4, mas a chaveta (pinos quadrados e chanfrados) pode não bater com o J18 (NÃO VERIFICADO). Testar o encaixe com o scanner desligado e não forçar. Mais seguro: carcaças Molex genuínas (relatório 28).
- Desligar sempre pela chave traseira. Parar de reencaixar o J18 energizado (relatório 24, item 6).

### H. Custo estimado (DEDUÇÃO; preços vistos em 6/dez, sem frete)

| Item | Versão A | Versão B |
|---|---|---|
| Módulo temporizador 12 V | R$ 16–30 | R$ 16–30 |
| Relés 40 A com chicote | 3 × R$ 12–20 | 1 × R$ 12–20 |
| IRLB3034 | — | 2 × (preço não anotado; estimo R$ 10–20) |
| Resistores, capacitores, 1N4007, barra de terminais, fusível | R$ 15 | R$ 15 |
| Cargas (2,5 Ω/50 W e 3,3 Ω/10 W) | R$ 30–40 (servem ao T7) | R$ 30–40 (as do T7) |
| Extensão Mini-Fit 2x4 | R$ 20–50 (genérico) | R$ 20–50 |
| **Total** | **~R$ 120–190** | **~R$ 110–175** |

O relatório 24 estimou R$ 50–80 sem as cargas e sem a extensão; os números batem.

---

## O que isso muda para a CAMP

1. **Ordem**: T0–T3 (custo zero) → T7 (carga) → só depois o kit. Se o T7 já resolver, o kit não é necessário.
2. **Comprar as duas versões juntas** (a diferença é pequena): 1 módulo temporizador, 3 relés 40 A com chicote, 2 IRLB3034 de loja com nota, capacitores 0,47/1/2,2/4,7 µF, resistores 10 k/15 k/100 k, 1N4007, cargas do T7.
3. **Montar primeiro a versão B na bancada sem o scanner**, olhar a subida no osciloscópio. Depois, 20 partidas no scanner com C1 = 1 µF.
4. Se der 20/20: fazer a varredura de C1 (seção E) e anotar o limite. Esse número vai para a psu-v2.
5. Se a versão B falhar e a A (com quique) funcionar: sinal de que a placa precisa de algo que só o reencaixe dá. Registrar e repensar.
6. Se o kit resolver, ele pode ficar como correção provisória, preso com abraçadeira perto do J18. Lembrar que a solução ATX + módulos (~R$ 120) e a psu-v2 continuam sendo os caminhos definitivos.
7. **Hawk G36**: o mesmo kit serve, mas só depois de saber qual conector "conserta" o Hawk (relatório 24, T10).

---

## Fontes

Web (lidas em 6/dez/2026):
- Zettler AZ973, relé automotivo mini-ISO 40 A (resistência de contato, bobina, tempos): https://www.azettler.com/pdfs/az973.pdf
- Infineon IRLB3034PbF, datasheet (RDS(on), VGS, Ciss): https://www.infineon.com/assets/row/public/documents/24/49/infineon-irlb3034-datasheet-en.pdf
- Usinainfo, relé de atraso 12 V NE555 HW-010: https://www.usinainfo.com.br/rele-arduino/rele-de-atraso-12v-0-a-10s-ne555-acdc-5016.html
- Saravati, módulo de retardo NE555 12 V 10 A: https://www.saravati.com.br/modulo-de-retardo-delay-com-ne555-rele-12v-10a.html
- Mercado Livre, módulo temporizador NE555 12 V: https://www.mercadolivre.com.br/modulo-rele-temporizador-atraso-na-ativacao-12v-com-ne555/up/MLBU3533288719
- Eletroparts, relé auxiliar 12 V 40 A 5 terminais: https://www.eletropartscomponentes.com.br/produto/rele-auxiliar-12v-40a-com-5-terminais/
- Mercado Livre, relés 12 V 40 A 5 pinos (com chicote): https://lista.mercadolivre.com.br/rele-12v-40a-5-pinos
- Ampec, relé 40/30 A 5 terminais com suporte: https://www.ampec.com.br/rele-auxiliar-reversor-4030a-5-terminais-12v-universal-com-suporte-dni0116.html
- Eletronic Brasil, IRLB3034: https://eletronicbrasil.com.br/produtos/transistor-irlb-3034-irlb-3034-irlb3034-original-1-peca/
- ETI Componentes, IRLB3034: https://eticomponentes.com.br/irlb3034pbf-to220ab
- Mercado Livre, kit 2 IRLB3034: https://www.mercadolivre.com.br/kit-2pc-irlb3034-irlb-3034-pbf-transistor-mosfet/up/MLBU754745183

Arquivos locais:
- `/home/claude/agents/noite/24-teoria-partida.md` (T7, T8, H1–H9)
- `/home/claude/agents/noite/12-pinagem-chicote.md` (seção G), `23-sucf01-partida.md`, `28-compras-chicotes.md`
- `/home/claude/repo/design/psu-v2/01-requirements.md` (seções 2, 5, 6, 7)
- `/home/claude/repo/research/psu/14-magamp-minload-ovp-deep-dive.md` (carga de teste, mag-amp, OVP)
- `/home/claude/repo/docs/pt-BR/solucao-barata-fonte.md`

Não verificado nesta rodada: quique (bounce) do relé comprado; queda real de contato dos relés vendidos no Brasil; preço do IRLB3034 nas lojas citadas; curva VGS × corrente do IRLB3034 na faixa de poucos ampères; se o módulo NE555 mantém o relé ligado.
