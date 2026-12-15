# Resumo — 7 agentes de pesquisa de drivers + engenharia reversa (15/dez/2026)

1. **Contex drivers:** o "algo diferente" é o relato do pgodfrey (escolher "HP Scanner (1394)" à mão, Win7 64, WIDEsystem 3.9.1). Nenhum relato de Code 10 resolvido por registro, .ini, ASPI ou ordem de instalação. INFs de 2002 iguais aos atuais.
2. **HP 815mfp/irmãos (reparos):** nenhum caso resolvido; os tópicos mais completos são os nossos. Manual de serviço: cabo → Rescue Disk → Interface Board.
3. **Windows 7+:** caminho do pgodfrey; pilha 1394 legada no Win7 e KB2970191 no Win8/10; nenhuma fonte com Code 10 de SBP-2 resolvido pela pilha legada.
4. **SBP-2/Code 10:** Linux e macOS não rejeitam CRC errado (o Linux antigo só avisava). Recalculado sobre a ROM real: o correto é 848B (32 quadlets); EBE1 não bate com nenhum comprimento nem com a variante "Microsoft". A F4 fica mais fraca, sem cair (o comportamento do 1394bus do XP é desconhecido). Pista: o sbp2port compara o tipo de dispositivo do LUN na ROM (06) com o da INQUIRY.
5. **Suporte Contex:** nada oficial sobre chipset, cabo ou terra do 1394. O guia é contraditório na ordem de ligar (a tabela de problemas manda ligar o PC primeiro e depois o scanner). As notas do 3.9.1 trazem o SCANdump.
6. **HP drivers:** não existe pacote FireWire avulso; tudo vinha na imagem do PC de painel. Placa FireWire do PPC 815mfp/4200 = HP **Q1279-60034** (chip não identificado). Um caso de T1200 HD não detectado foi resolvido tirando o scanner da tomada por ~5 min.
7. **Océ:** usa o mesmo driver da Contex (entrada "Océ Scanner (1394)"); FireWire só em ME/2000/XP; nenhuma solução de Code 10.
- **Página da HP do T1200 HD MFP (Windows XP):** imagens de **recuperação do sistema 24.1** (rev A/B, ~1 GB) e **25.1** (rev C, ~3 GB) para HD-SCANNER, T1xx0 HD-MFP, 45x0 e 820 MFP. Contêm a imagem do PC de painel dessa geração, com a pilha de scanner usada de fábrica. Não baixadas (aguardando o Rafael). Não publicar.
- **Engenharia reversa:** ver ../12-engenharia-reversa-drivers.md.
- **15/dez 09h31 — Baixado (não executado, não publicado):** REL24.1.part1.rar (734003200 B, SHA-256 8a183fd434dab20355ba55ad2bfe95ccbe3896ead236980b4e8636f90439e5c6) e REL24.1.part2.rar (326864959 B, SHA-256 c7705192dab539cb1a5d8a2914f34de055019118d082cb343a1ab72e8d8cefea), em Downloads/Kiran Otter - software 815mfp/HP recuperacao 24.1/ no Mac mini.
