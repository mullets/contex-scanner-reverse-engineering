# Tema 05 — O que falta na IMDB01 para ter SCSI (IC3 e J5)

Rótulos: **FATO** (com fonte), **DEDUÇÃO** (minha conclusão), **NÃO VERIFICADO**.

## Resumo

1. A IMDB01 é a IMDA sem a parte SCSI. O manual da Contex mostra a IMDA com IC3 (controlador SCSI), IC2/IC4, D2, F1 e J5 nas mesmas posições que estão vazias na nossa placa.
2. O IC3 é um QFP de 100 terminais (30+20+30+20, retangular). O candidato mais forte é o **QLogic FAS236U** (SCSI Fast-20, 100-pin PQFP 14×20 mm, 5 V, clock de 40 MHz). O J5 é a saída para um cabo interno que leva a dois conectores SCSI HD50 no painel traseiro.
3. O firmware 6G_1094 já sabe usar a IMDA e chips SCSI dessa família. Mas ele só liga o SCSI se a placa responder com o ID **0x401** (IMDA). A nossa responde **0x402** (IMDB). Esse ID vem da própria placa (provavelmente do CPLD IC1), e não sabemos como trocá-lo.
4. Montar SCSI na nossa placa: **possível em tese, não recomendado agora**. Chip obsoleto, sem esquema, valores dos passivos desconhecidos, trava do ID e falta o cabo e os conectores traseiros.
5. Caminho mais realista, se o SCSI for desejado: conseguir uma **IMDA pronta** (6740D001R01) de um Contex/Vidar Tx. Antes disso, um teste barato com multímetro confirma o chip do IC3.

## Achados

### A. O que o manual da Contex mostra (FATO)

- **FATO.** O manual FSG/MTM/001 traz a planta da placa IMD (Fig. 3-12, pág. 52; página 56 do PDF `/mnt/user-data/uploads/6f9300da-cougar_36.pdf`). Nela estão IC3 (QFP grande, retangular), IC4 e IC2 (CIs de 2 fileiras), C32, C30, C4, C2, C6, **D2**, **F1** e **J5** (conector alongado de ~2×25). O IC6 é o chip FireWire, J10/J11 são as portas FireWire, J1 é o conector para a placa principal e J2 é a alimentação. A nossa IMDB01 tem exatamente essas posições, vazias (foto `ef921fba`).
- **FATO.** Tabela de tensões da IMD (manual §3.9.1): "D2, catodo (embaixo) +5,0 V" com a nota "SCSI Terminal Power". Ou seja, **D2 é o diodo do TERMPWR do SCSI**. Na nossa placa D2 não está montado (foto).
- **FATO.** Diagrama de blocos da IMD (Fig. 3-13, pág. 53): o controlador SCSI recebe da placa principal um clock de **40 MHz**, o canal **DMA0** e o barramento de endereço/dados. Ele liga num conector da placa, e dele saem **dois** conectores SCSI externos (entrada e passagem).
- **FATO.** Fiação do Chroma/Crystal Tx 40 (Fig. 11-10, página 192 do PDF): o J5 da placa IMx tem um cabo que sobe até os conectores do painel. O procedimento de troca da placa (§9.9) manda "desconectar o conector SCSI (só IMBA e IMDA)" antes de tirar a placa.
- **FATO.** Lista de peças: IMDA = **6740D001R01** (usada em Chroma/Crystal Tx 40, Magnum XL 54 e Cougar/Chameleon/Premier Tx 36). Acessório: cabo SCSI **HD50/HD50**, 3 m (0090B044R01). O cabo interno J5 → painel **não** aparece na lista (NÃO VERIFICADO: código e pinagem).
- **FATO.** Chave da placa do leitor de cartão (manual §3.11.4): SW1–3 = ID SCSI, SW4 = terminação ativa interna, SW5 = modo assíncrono. A nossa chave (registrada em `docs/pt-BR/hp815mfp-atualizacoes-2026-12-05.md` §3) está no padrão de fábrica: ID 2, terminação ON, síncrono.
- Cuidado com nomes: a placa principal SUCF01 também tem um **J5** (+12 V, manual). Não tem nada a ver com o J5 da IMDB.

### B. O chip do IC3

- **FATO (foto, contagem por imagem).** O IC3 tem **30 pads em cada lado longo e 20 em cada lado curto = 100**, num contorno retangular. É o padrão de um PQFP-100 de 14×20 mm, passo 0,65 mm.
- **FATO (firmware 6G_1094).** O firmware reconhece estes chips SCSI pelo registrador de identificação: "Am53CF9x", "FAS2x6", "53CF9x-2" e "FAS466". Todos são da família ESP (NCR 53C9x).
- **FATO (datasheet QLogic).** FAS216/216U = PLCC de 84 pinos. **FAS236/236U = PQFP de 100 pinos, 14×20 mm, passo 0,65 mm**; versão "U" = Fast-20 (20 MB/s); clock até 40 MHz; alimentação 4,75–5,25 V; drivers single-ended no próprio chip. Pinagem do FAS236U: CS = 81, CK = 86, INT = 76, DREQ = 100, DACK = 1, VDD = 38 e 88, VSS = 17, 18, 40, 41, 46, 47, 54, 55, 60, 61, 67, 68, 94, 95. Fonte: bitsavers, datasheet 53236-580-00C.
- **FATO (datasheet QLogic).** O FAS466 tem **144 pinos** (14+27+56+6+41 na tabela de sinais). Não cabe no IC3. No firmware ele aparece ligado às placas "SCSI ULTRA LVD" (IMAA/IMAC).
- **FATO (manual NCR em bitsavers).** O NCR 53CF94-2/96-2 também existe em QFP/TQFP de 100 pinos.
- **DEDUÇÃO (forte).** O IC3 é um **FAS236U** (ou FAS236). Bate em tudo: 100 pinos no formato certo, "SCSI FAST-20" no nome da IMDA dentro do firmware, clock de 40 MHz vindo da placa principal, 5 V na placa (+5V_D1). Segunda opção: um 53CF96-2 NCR/Emulex, se tiver a mesma pinagem (NÃO VERIFICADO).
- **DEDUÇÃO.** IC2 e IC4 são dois CIs de 16 pinos (SOIC, 8 pads por lado, foto). Com F1, D2 e os capacitores de tântalo C2/C4/C6, formam a terminação ativa do SCSI (dois terminadores de 9 linhas = 18 linhas do SCSI de 8 bits). O modelo exato (ex.: UC5603, DS2107) é **NÃO VERIFICADO**.
- **NÃO VERIFICADO.** Nenhuma foto de IMDA montada foi encontrada (eBay, busca de imagens, número 6740D001). O número só aparece na lista de peças do manual (Scribd FSG/TSM/001). Ninguém confirmou visualmente o chip.

### C. O conector J5

- **FATO (foto).** Furação de 4 colunas desencontradas, ~12–13 furos por coluna (~50 no total).
- **DEDUÇÃO.** É um conector SCSI de **50 vias de alta densidade (HD50, "half-pitch", 1,27 mm)** de furo passante. Nesse conector, as 2 fileiras de contatos viram 4 fileiras de terminais desencontrados na placa. Medi pela foto, usando o chip FireWire (LQFP-144 de 20 mm) como régua: ~2,3–2,4 mm entre furos da mesma coluna, perto dos 2,54 mm esperados. O cabo de 3 m da Contex é HD50/HD50, o que reforça a hipótese.
- **NÃO VERIFICADO.** Se o J5 é fêmea ou macho, a altura e o fabricante. Também não se sabe se o 815mfp tem furo no painel traseiro para os dois HD50.

### D. O firmware aceita SCSI? (FATO no código, conferido nesta noite)

- **FATO.** O firmware lê o ID da placa de interface na porta **0x17FC** e decide o que criar (rotina em HEX 0x54BBC):
  - **0x401 = IMDA** → cria a unidade 0 = SCSI Fast-20 **e** a unidade 1 = IEEE 1394;
  - **0x402 = IMDB** → cria **só** a unidade 1 = IEEE 1394.
  (As mensagens "IMDA board with SCSI FAST-20 and IEEE1394 present" e "IMDB board with IEEE1394 present" saem dessa mesma tabela.)
- **FATO.** O ID não é usado em mais nenhum lugar: não achei verificação de "modelo HP × placa". O erro 60-83 "wrong board version" não tem chamador encontrado.
- **DEDUÇÃO.** **Não é preciso trocar o firmware** se a placa responder 0x401. Com 0x402 o SCSI nunca é ativado, mesmo com o chip montado.
- **DEDUÇÃO (média).** O objeto SCSI usa a porta de E/S **0x300** (unidade 0) ou 0x320 (unidade 1). Pela análise do repo (`analysis/pt-BR-raw/portas.md`), essa faixa é o chip-select **CS3** do 386EX (0x300–0x33F). O módulo `sci` também programa o controlador de DMA do 386EX (portas 0xF000–0xF01D), coerente com o "DMA0" do diagrama. Então o IC3 precisa receber CS3, DMA0 (DREQ/DACK), INT e 40 MHz pelo conector J1. Se a SUCF01 da HP leva esses sinais até o J21 é **NÃO VERIFICADO**.
- **NÃO VERIFICADO.** De onde vem o 0x402. Pela análise do repo (`analysis/links/03-firewire-imdb-sbp2.md`), a porta fica no CPLD IC1 (adesivo "IMD.002-1"). O adesivo diz "IMD", não "IMDB". Pode ser o mesmo CPLD nas duas placas, com o A/B definido por um resistor de configuração. Ou pode ser um programa diferente. Sem uma IMDA para comparar, não dá para saber.

## Montar SCSI na nossa placa é viável?

**Resposta curta: tecnicamente plausível, mas hoje não vale a pena.** O que seria preciso:

| Item | Situação |
|---|---|
| IC3 = FAS236U (PQFP-100, 0,65 mm) | DEDUÇÃO. Chip fora de linha desde os anos 2000; não achei venda no Brasil (NÃO VERIFICADO). Soldar exige estação de ar quente e boa mão |
| IC2, IC4 (terminadores, SOIC-16) | Modelo NÃO VERIFICADO |
| D2 (diodo TERMPWR), F1 (fusível TERMPWR) | Função FATO (manual) para D2, DEDUÇÃO para F1; valores NÃO VERIFICADOS |
| C1–C6, C23, C27, C30, C32, C43–C46, R6, R8, R9, R11… | Vazios na foto; valores **desconhecidos** (sem esquema) |
| J5 (HD50 de furo passante) + cabo interno + 2 conectores HD50 no painel + furo no painel | DEDUÇÃO; nada disso está na lista de peças |
| **ID 0x401** no lugar de 0x402 | **Trava principal.** Depende de como o IC1 gera o ID (NÃO VERIFICADO) |
| Sinais CS3, DMA0, INT e 40 MHz chegando da SUCF01 | NÃO VERIFICADO |
| No PC: placa SCSI + cabo + driver Contex com SCSI | WIDEsystem tem modo SCSI (FATO, repo `research/equivalentes-erros/03-alemao.md`). Se o software da HP aceita SCSI: NÃO VERIFICADO |
| Firmware | Não precisa trocar, **se** o ID for 0x401 (DEDUÇÃO a partir do código) |
| Jumper | A IMD "não tem jumpers" (manual §3.9.5). Terminação e ID ficam na chave do leitor de cartão, que já está no padrão |

Sobre "remendar" o firmware para tratar 0x402 como 0x401: em tese, mudar uma comparação ativaria o SCSI. **Não recomendo.** Exige regravar a flash com arquivo alterado do fabricante, com risco de travar o scanner, e o firmware confere CRC (erro 166). E não adianta nada sem o hardware montado e testado.

## O que isso muda para a CAMP (ações concretas)

1. **Não gastar com SCSI agora.** O caminho 1 de `docs/pt-BR/sem-firewire.md` continua o melhor: uma estação com FireWire **Texas Instruments** (o iMac branco já enxerga o scanner).
2. **Teste de 10 minutos que confirma o chip (placa fora do scanner, sem energia, multímetro em continuidade):** o pino 1 do IC3 fica no canto da marca redonda da serigrafia. Conte no sentido anti-horário: 1–30 num lado longo, 31–50 no lado curto, 51–80 no outro lado longo, 81–100 no último lado curto. Se os pads 17, 18, 40, 41, 46, 47, 54, 55, 60, 61, 67, 68, 94 e 95 derem continuidade com **GND_T1**, e os pads 38 e 88 com **+5V_D1**, a pinagem é a do FAS236 → confirmado. Fotografe e anote.
3. **No mesmo teste, seguir 4 pads até o conector J1:** 81 (CS), 86 (CK), 100 (DREQ) e 1 (DACK). Se todos chegam ao J1, a placa está toda roteada para SCSI. Isso não prova que a SUCF01 manda os sinais.
4. **Fotos que faltam:** (a) de perto, do IC1 e dos resistores em volta (R5, R7, R80–R85), anotando quais estão vazios; (b) do painel traseiro do compartimento da placa de interface, por dentro e por fora, para ver se há furos para dois HD50.
5. **Se aparecer uma IMDA (6740D001R01)** em sucata de Contex Chroma/Crystal Tx 40, Cougar/Chameleon/Premier Tx 36 ou Vidar Atlas/Select (procurar no Mercado Livre): fotografar o IC1 e o IC3 e ler o ID dela pelo console J12 (`inw reg 0x17fc`, deve dar 0x401). Só depois testar no 815mfp. Compatibilidade IMDA × SUCF01: NÃO VERIFICADA.
6. **Atualizar o repo** (fazer o Rafael ou o agente de dia, não esta tarefa): em `sem-firewire.md`, trocar "provavelmente SCSI" pelos fatos acima (D2 = TERMPWR pelo manual, regra do ID 0x401/0x402 no firmware, IC3 = PQFP-100 e não FAS466).

## Fontes

- Manual Contex FSG/MTM/001 (local): `/mnt/user-data/uploads/6f9300da-cougar_36.pdf`, págs. 52–53 (Fig. 3-12 e 3-13, páginas 56–57 do PDF), §3.9 (tensões, "no jumpers"), §3.11.4 (chave SCSI), §9.9 (troca da placa), Fig. 11-10 (página 192 do PDF), lista de peças (IMDA 6740D001R01; cabo HD50/HD50). Texto também em `/home/claude/agents/placa/man.txt`.
- Fotos: `/home/claude/repo/hardware/photos/2026-12-05_imdb01-J5-IC3-vazios.jpg` e `/mnt/user-data/uploads/ef921fba-image.jpg` (contagem de pads e medidas feitas nesta noite).
- Firmware 6G_1094 (análise local, arquivo não publicado): rotina do ID em HEX 0x54BBC, impressão do nome da placa em 0x5503C, leitura de 0x17FC em 0x54B90, detecção do chip SCSI em 0xB6566, base de porta 0x300/0x320 em 0xAEDB5. Repo: `analysis/pt-BR-raw/portas.md`, `analysis/pt-BR-raw/modulos.md`, `analysis/links/03-firewire-imdb-sbp2.md`.
- Datasheet QLogic FAS216/216U/236/236U (pacotes, pinagem, Fast-20, 40 MHz, 5 V): https://bitsavers.trailing-edge.com/pdf/qlogic/53236-580-00C_FAS216_236.pdf
- Datasheet QLogic FAS466 (144 sinais, LVD, Fast-40): https://www.digchip.com/datasheets/parts/datasheet/386/FAS466.php
- NCR 53CF94/96-2 em QFP/TQFP de 100 pinos: https://bitsavers.trailing-edge.com/components/ncr_symbios/scsi/53CF94/53CF94_96-2_Fast_SCSI_Controller_Data_Manual_Apr1993.pdf
- Contex TSM FSG/TSM/001 (tabela de modelos, números de peça): https://www.scribd.com/document/252620203/FSG-TSM-001-2-4
- Buscas sem resultado útil: fotos de IMDA montada, anúncios com "IMDA"/"6740D001", fotos internas de Tx 40 (o anúncio da Boggs Equipment tem fotos externas, mas não foi possível baixá-las).
