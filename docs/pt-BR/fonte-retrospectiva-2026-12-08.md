# Retrospectiva — recap da fonte PPQ-1003D (8/dez/2026)

Resultado: a fonte passou de "liga e desarma" para "fica ligada, com chiado"; o scanner **ainda não parte de primeira**.

## Erros de processo
1. **Sem lista "saiu × voltou" durante a desmontagem.** Na 1ª montagem faltaram a perna do ZD8, o R17 e o C43, e a fonte ligou e desarmou. O Claude chegou a afirmar que todos os que saíram tinham peça nova, o que estava errado.
2. **O 8º capacitor da ponta das saídas ficou sem conferir.** O Rafael contou 8 e só 7 foram anotados. A diferença não foi conferida na hora: é o Ketuo junto ao dissipador, que ficou na placa sem medir.
3. **Primeira ligação sem checagem prévia:** sem lâmpada em série, sem medir curto na entrada e nas saídas, sem medir 5 V e 3,3 V. Pior: o Claude sugeriu ligar no scanner "como carga" com a fonte desarmando, e o scanner piscou. Uma fonte que desarma nunca deve ir para o scanner.
4. **Instrumento não validado antes de condenar peças.** Um jacaré ruim e o encaixe errado no soquete hFE fizeram o R17 parecer danificado e o 2SC4242 parecer sem ganho. O Claude chamou um de "achado forte" e o outro de "ruim" antes de repetir a medida. Os dois estavam bons.
5. **A leitura de ESR dos 2200 µF não foi confirmada.** Os três deram 1,1–1,2 Ω, iguais demais, e não se mediu um capacitor novo de baixa ESR para comparar. Pode ser limite do testador.
6. **Compra fora da especificação.** Os de saída vieram HYNCDZ (genérico) e o 220 µF veio Ketuo (a mesma marca dos ruins). A nota não mostra marca nem série. Os novos não foram medidos antes de soldar.
7. **Polaridade e orientação não foram reconferidas antes de ligar** (C5 de outro tamanho; SCR1 e 2SC4242 ressoldados pela serigrafia).
8. **Ilhas levantadas e emenda do ZD8 sem teste de continuidade.**
9. **Tudo trocado de uma vez, sem linha de base.** A subida do 5 V/3,3 V não foi capturada no DSO152 antes (estava no roteiro), nem foi feito o A–B–A com a ATX. Agora não dá para saber o que cada troca mudou, nem se a partida ruim é mesmo da fonte. As evidências de 7–8/dez apontavam também para o lado do scanner: a PPQ do Vagner também falha, o Hawk também falha e a ATX parte sempre.
10. **Referências trocadas na conversa por voz** (D9→D6, C34↔C44, "sem"/"cem"). Foram corrigidas, mas custaram tempo.

## O que deu certo
- Medição de cada capacitor (capacidade, Vloss, ESR), com o C19, C32, C40, C34 e C9 (solda rachada) identificados.
- Comparação com a fonte do Vagner: achou o C43 esquecido e mostrou que o ZD1 vazio é de fábrica.
- Compra feita no mesmo dia, com quantidades para as duas fontes.

## Correções para 9/dez (antes de qualquer ligação)
1. Ler e medir o Ketuo junto ao dissipador (o 8º) e a peça azul ao lado do L5. Trocar o Ketuo por um 2200 µF de reserva, se o valor bater.
2. Medir um 2200 µF HYNCDZ novo e um velho: isso resolve a dúvida da ESR.
3. Conferir a polaridade de todos os eletrolíticos novos, a orientação do SCR1 e do 2SC4242, a continuidade das ilhas consertadas e a ausência de pontes de solda.
4. Medir a resistência entre as saídas e o terra (sem curto) e, se possível, ligar a primeira vez com lâmpada em série.
5. Fonte sozinha, com a carga mínima de 2 A no 5 V (resistor de potência), **nunca no scanner antes**: medir 5 V na CN2 (alvo 5,22–5,25 V) e 3,3 V, e achar o chiado.
6. Só então no scanner: 10 partidas, contando quantas dão certo de primeira, e capturar a subida no DSO152; repetir com a ATX (A–B–A).
