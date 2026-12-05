# Busca multilíngue: parentes do scanner e os dois erros (05/12/2026)

Dez buscas em paralelo, uma por grupo de idiomas. Rótulos: FATO (lido na página), RELATO (fórum), NÃO VERIFICADO / DEDUÇÃO. Os relatórios estão em português; quando o original foi escrito em inglês, ele fica no arquivo `.en.md` ao lado.

| # | Relatório | Resultado |
|---|---|---|
| 01 | [Português](01-portugues.md) | Nada em português; documentos HP sobre "scanner não encontrado" no software 3.0.1 |
| 02 | [Espanhol](02-espanhol.md) | Oficina Electrónica Pascual (Madri); caso Yoreparo igual ao nosso; fonte doadora Q1277-60090 |
| 03 | [Alemão](03-alemao.md) | Chameleon Tx36 sem FireWire no WIDEsystem; correção UpperFilters/LowerFilters; VueScan não serve |
| 04 | [Nórdicos](04-nordicos.md) | Só o tópico sueco já conhecido; FAQs antigas da Contex (desligar FireWire com software aberto, erro 30) |
| 05 | [Russo e polonês](05-russo-polones.md) | Mean Well da mesma família que só partia com a saída ajustada mais baixa; controladora VIA dá Código 10 |
| 06 | [Francês, italiano, holandês](06-frances-italiano-holandes.md) | Q1277-60090 serve em 4500, 820mfp, T1100mfp, HD; tiristor de proteção com fuga impede partida |
| 07 | [Leste Europeu e turco](07-europa-leste-turco.md) | Tópico romeno lido inteiro: circuito de partida, capacitores a trocar |
| 08 | [Ásia](08-asia.md) | PPQ-1003 fora de linha desde 07/2017; substituta QP-150 não serve; faixas de ajuste e OVP |
| 09 | [Inglês e outras marcas](09-ingles-rebrands.md) | Cougar 36 não tem FireWire; parentes são os Tx; chave de ID do 815mfp `00011011` |
| 10 | [FireWire Código 10](10-firewire-codigo10.md) | Chip FireWire precisa de 3,0 V no mínimo; KBs da Microsoft; Linux funciona sem driver |

> **Correção (05/12, à tarde):** os 2,9 V no 3,3 V são uma medida antiga (tópico do Copytechnet de 2024, antes do ajuste). Em 4/dez, com a fonte original numa partida boa, a placa principal mediu **+3 = 3,23 V, 5V_CAM = 5,27 V, +5 = 5,03 V, 12V_CAM = 12,19 V**, todos dentro da faixa do manual ([registro de testes](../../docs/pt-BR/hp815mfp-registro-de-testes.md)). Então a tensão média **não** explica o Código 10 nem o erro de câmera. Continuam em aberto: ripple e quedas rápidas (só o osciloscópio mostra), a queda até as placas de câmera (não medida) e a fonte ATX, que deu +3 = 3,16 V e 5V_CAM = 4,98 V (abaixo da faixa).

## O que a busca mostrou (conferido nas fontes)

**Erro 1, fonte**
- FATO: o 3,3 V da PPQ-1003D ajusta de 3,14 a 3,63 V e o 5 V de 4,75 a 5,5 V. Os 2,9 V medidos estão **abaixo da faixa**: o trimpot não corrige; o defeito é o regulador mag-amp do 3,3 V ou sobrecarga nesse trilho (dedução).
- FATO: a proteção de sobretensão trava a saída até tirar da tomada. Atua com 3,6–4,3 V no 3,3 V e 5,75–6,75 V no 5 V. Com o 5 V já em 5,5 V, sobra pouca margem (dedução: um pico na partida pode travar a fonte).
- FATO: carga mínima de 2 A no 5 V **e de 0,2 A no 12 V**.
- FATO: a FAQ da Mean Well diz que uma carga que puxa corrente com tensão baixa pode travar a partida. Bate com "só liga replugando o J18" (dedução).
- RELATO: vários casos iguais ao nosso (Yoreparo, 2023 Copytechnet), nenhum com conserto publicado. No fórum romeno, o moderador mandou trocar os capacitores 2 × 1 µF/50 V, 4,7 µF/50 V e 470 µF/25 V do circuito de partida.
- FATO: a PPQ-1003 saiu de linha em julho de 2017. A substituta oficial (QP-150) não tem os quatro trilhos.
- Fontes doadoras: a Q1277-60090 é anunciada como PPQ-1003-R4 e servia em 4500 scanner/mfp, 820mfp, T1100mfp e HD scanner (RELATO de vendedor, conector a confirmar). Outro número citado: Q1261-60001.

**Erro 2, FireWire Código 10**
- FATO: o chip FireWire da placa IMDB (TSB43AA82A) trabalha de 3,0 a 3,6 V. **2,9 V está abaixo do mínimo**, se esse trilho chegar ao chip sem outro regulador (dedução).
- FATO: Código 10 = o driver falhou ao iniciar (sem driver seria Código 28).
- FATO: KB 319274 (Windows 2000): aparelho 1394 conectado com o PC já ligado dá Código 10; corrigido no `ohci1394.sys` 5.0.2195.5032.
- FATO: KB 894480 (XP SP1/SP2): reset do barramento durante a enumeração dá Código 10. O firmware do scanner força reset a cada ~20 s sem comandos (achado nosso), o que combina com esse defeito.
- FATO: o driver da Contex reconhece o scanner pelo nome "CONTEX SCANNER"; o nosso se apresenta como HP 815MFP, então depende do pacote HP 3.0.1. Ter os dois pacotes pode gerar conflito (dedução).
- FATO: o software HP 3.0.1 tem defeito conhecido de "scanner não encontrado" (HP c00264132): fechar o JetImage antes da lâmpada desligar, ou voltar a um CD de recuperação anterior.
- RELATO: controladoras FireWire VIA dão Código 10; preferir chip TI ou NEC.
- FATO: no Linux, o `firewire-sbp2` se liga ao scanner sem driver do fabricante.

**Parentes e peças**
- FATO: o Cougar 36 / Vidar Atlas 36 (GB67D) só tem USB e SCSI. Os parentes com FireWire são os Tx (Cougar/Chameleon/Premier Tx 36, Chroma/Crystal Tx 40). SUCF01 e IMDB01 não estão nas tabelas da Contex (exclusivas HP, dedução).
- FATO: chave de ID no painel: 815mfp `00011011`, cc800ps `00011000`, 4200 `00100101`. Mudar a chave apaga stitching e calibrações.

## Plano de bancada que sai daqui

1. Fotografar a chave de ID do painel e não mexer nela.
2. Fonte original: baixar o 5,3 V (SVR1) para 5,25–5,30 V; medir o 3,3 V; se continuar abaixo de 3,14 V, o defeito é no mag-amp (não adianta trimpot).
3. Numa partida que falhar: medir se o tiristor BT169D disparou (proteção travada).
4. Teste de carga mínima: 2,5 Ω/25 W no 5,3 V e 56 Ω/5 W no 12 V.
5. Corrigir o 3,3 V (solução barata) e confirmar 3,25–3,35 V no J18 e na placa IMDB.
6. PC: conferir Windows 2000 SP4; ver qual chip tem a placa FireWire (TI/NEC bom, VIA ruim); ligar com tudo conectado e o PC por último; remover o scanner do Gerenciador, deixar só um pacote de driver; se preciso, apagar UpperFilters/LowerFilters (com backup do registro).
7. Se continuar: capturar no Linux com `firewire_ohci debug=3`.

---

## English summary

Ten parallel searches across languages. Strongest verified points: the PPQ-1003D 3.3 V adjust range is 3.14–3.63 V, so the measured 2.9 V cannot be trimmed and points to the mag-amp or an overload; OVP latches until AC is removed (5 V trips at 5.75–6.75 V, while it was set to 5.5 V); minimum load is also 0.2 A on 12 V; the PPQ-1003 was discontinued in July 2017 and its official successor (QP-150) lacks the four rails. The FireWire chip (TSB43AA82A) needs 3.0–3.6 V, so 2.9 V is below spec; Code 10 means start failure, with known Windows 2000/XP causes (KB 319274, KB 894480); the Contex INF matches "CONTEX SCANNER" while our unit reports as HP 815MFP, so two driver packages may conflict; HP doc c00264132 covers a 3.0.1 "scanner not found" bug. The Cougar 36 / Vidar Atlas 36 has no FireWire; the closest relatives are the Tx models. The 815mfp ID switch value is `00011011`; changing it wipes calibration. The bench plan above lists the resulting tests.
