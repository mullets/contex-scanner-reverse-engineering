# Tema 42: caminho SCSI barato (se a IMDA aparecer)

Rótulos: **FATO** (com fonte), **DEDUÇÃO** (conclusão minha), **NÃO VERIFICADO**. Não repete o relatório 05 (o que falta na IMDB01). Aqui o assunto é o **lado do PC**.

## Resumo

1. O lado do PC é **barato**: placa SCSI usada + cabo HD50 sai entre R$ 150 e R$ 600 no Brasil. O caro e o incerto é **conseguir a IMDA**. Sem ela, nada disto serve.
2. O scanner seria um aparelho SCSI **estreito (8 bits), single-ended, Fast-20**, com conector **HD50** e **terminação interna já ligada** (chave SW4 ON de fábrica). Uma placa Adaptec com saída HD50 externa liga direto, sem terminador.
3. O SCSI **não** escapa de um eventual problema no firmware: os comandos SCSI passam pelo mesmo código, seja FireWire ou SCSI. Ele só tira do caminho o chip FireWire e a pilha 1394 do Windows.
4. O driver HP ("HP Scanner") só tem linhas para 1394 e USB. Por SCSI, o Windows não vai achar o driver sozinho. Pode funcionar escolhendo o driver à mão ou pelo acesso direto do WIDEsystem: **NÃO VERIFICADO**.
5. Recomendação: **não comprar nada de SCSI antes de ter a IMDA na mão.** Uma placa FireWire TI (relatórios 03/27) custa menos e resolve o mesmo problema, se o culpado for o chip VIA.

## Achados

### A. O que o scanner espera do outro lado do cabo

- **FATO (manual FSG/MTM/001, §3.11.4, pág. 60; texto local `/home/claude/agents/placa/man.txt`).** A chave DIP do leitor de cartão define: SW1–3 = ID SCSI; **SW4 = terminação interna ativa** (ON, o normal) ou externa passiva (OFF); SW5 = modo assíncrono (só para depurar falha de comunicação). Padrão de fábrica: ID 2, SW4 ON, SW5 OFF. As chaves só são lidas na partida.
- **FATO (relatório 05, pela foto e pelo manual).** A IMD tem diodo de TERMPWR (D2) e dois CIs de terminação. O cabo de fábrica da Contex é **HD50/HD50, 3 m** (peça 0090B044R01).
- **DEDUÇÃO (relatório 05).** O controlador é um QLogic FAS236U: SCSI de 8 bits, Fast-20, single-ended.
- **FATO (manual, §2).** Nas famílias com duas interfaces, o software oferece escolher entre elas se o PC estiver ligado nas duas. Ou seja, FireWire e SCSI podem ficar ligados ao mesmo tempo para comparar.
- **DEDUÇÃO.** Ligação mínima: placa SCSI → cabo → scanner, o scanner na ponta e com terminação própria. A placa Adaptec termina a outra ponta sozinha (modo automático). Não precisa de terminador avulso.
- **DEDUÇÃO (regra conhecida do SCSI Ultra/Fast-20 single-ended, não conferida em fonte nesta noite).** O cabo total pode ter até ~3 m com poucos aparelhos. O cabo de 3 m da Contex fica no limite. Prefira **1–2 m**.

### B. Que placa comprar (do mais simples ao mais moderno)

| Opção | Saída externa | Cabo necessário | Windows | Observação |
|---|---|---|---|---|
| Adaptec **AHA-2940AU / 2940U / 2930U** (PCI, 8 bits) | HD50 | **HD50 ↔ HD50** (o mesmo tipo do cabo Contex) | XP: driver aic78xx. Win 7 32 bits: driver 6.2.23 de 2006 listado para Vista/7/10 de **32 bits** (FATO, driverscape) | A mais "casada" com o scanner: 8 bits com 8 bits. Precisa de PC com slot **PCI** comum |
| Adaptec **29160 / 29160N** (PCI, Ultra160) | HD68 (29160N) ou VHDCI (29160) | HD68 → HD50 (ou adaptador 68/50) | Driver oficial para Win 7; um usuário relata o 29160N funcionando no Win 7 64 bits com o driver oficial (FATO, comentário em savagetaylor.com) | Liga 8 bits em placa de 16 bits: usar cabo/adaptador próprio para isso. Precisa de slot PCI |
| **LSI20320IE** ou Adaptec **29320LPE** (PCI Express) | VHDCI 68 | VHDCI → HD50 (mais raro) | 29320LPE: há drivers Win 7 32/64 (adpu320, FATO, driverscloud). LSI20320IE: aceita SE (FATO, folheto Broadcom) | A única saída para um PC atual sem slot PCI. No Win 10/11 64 bits há relatos de briga com assinatura de driver (FATO, savagetaylor.com) |

- **FATO (folheto Broadcom).** A LSI20320IE é PCIe x4, LVD e também "Wide Ultra SE (Single-Ended)". Aceita aparelho single-ended como o scanner.
- **FATO (savagetaylor.com, comentários).** Placas 2940 funcionam no Windows 7/10 64 bits com drivers adaptados e scanners SCSI antigos (Nikon, Canon, Imacon). O próprio autor diz que um método deixou de funcionar no Win 10. **Conclusão (DEDUÇÃO):** para o scanner, usar **XP 32 bits ou Windows 7 32 bits**. É o ambiente do WIDEsystem 3.9.1 (relatório 02), e nele os drivers SCSI são nativos ou oficiais.
- **DEDUÇÃO.** No Linux, todas essas placas têm driver no kernel (aic7xxx, aic79xx, mptspi). O scanner aparece como `/dev/sgN`, igual ao caminho FireWire do relatório 04. **Para um programa próprio no futuro, o SCSI é o caminho mais estável que existe.**

### C. Preços vistos no Brasil (6/dez/2026)

O Mercado Livre bloqueou a leitura das páginas (captcha). Os valores abaixo vêm do **trecho mostrado pelo buscador**. Confira na página antes de comprar.

| Item | Preço visto | Fonte |
|---|---|---|
| Adaptec ASC-29320ALP (PCI-X 64 bits, Ultra320) | R$ 227,95 | Mercado Livre, MLBU1122920467 |
| Adaptec 29160N, "nova, só testada" | preço não visível | Mercado Livre, MLBU1555928771 |
| Lote AHA-1520 + 2× AHA-2940 + cabos (usado) | preço não visível | Mercado Livre, MLBU4060393572 |
| LSI20320IE (Dell 0NU947), PCIe | R$ 460 | trecho do Google Shopping, loja não identificada |
| Cabo HD68 macho → HD50 macho | preço não visível | Mercado Livre, MLBU3886804706 |
| Cabo HD50 ↔ HD50 1,80 m | indisponível | Mercado Livre, MLBU2811215544 |
| Cabo "DB50 macho-macho de passo médio" (provavelmente HD50; NÃO VERIFICADO) | a partir de R$ 101,40 | Mercado Livre, MLB2078791483 |
| Adaptador SCSI 50/68 pinos macho/macho 90° | R$ 122,92 | Oficina do HD (oficinadohd.com.br) |
| Terminador SCSI-2 50 pinos interno (não deve ser necessário) | R$ 55,00 | Net Computadores |

**Custo total estimado (DEDUÇÃO):**

| Cenário | Peças | Faixa |
|---|---|---|
| Mínimo (PC velho com slot PCI que a CAMP já tenha + XP) | AHA-2940AU/U usada + cabo HD50↔HD50 | **R$ 150–300** |
| Médio | 29160N + cabo HD68→HD50 | **R$ 250–450** |
| PC atual sem PCI | LSI20320IE ou 29320LPE + cabo VHDCI→HD50 | **R$ 550–800** (o cabo VHDCI→HD50 é o item mais difícil de achar no Brasil; NÃO VERIFICADO) |
| Em todos | a **IMDA** (6740D001R01), além de eventual cabo interno J5→painel e furação | **desconhecido** (relatório 41) |

### D. Riscos e pontos cegos

- **FATO (repo `analysis/links/03-firewire-imdb-sbp2.md` §3 e §4.5).** INQUIRY e demais comandos são tratados pelo mesmo módulo `psp`, e o vendor/product do INQUIRY vem das mesmas strings de RAM usadas no FireWire. **DEDUÇÃO:** se o Code 10 for a hipótese H4 (scanner em erro devolvendo CHECK CONDITION), o SCSI vai falhar igual. Se for o chip VIA ou a pilha 1394, o SCSI resolve.
- **FATO (relatório 02, Treexy).** O `ctxwia.inf` com "HP Scanner" tem só as linhas `SBP2\HP…` e `USB\VID_0CEF&PID_0053`. Não há linha SCSI para o modelo HP. **NÃO VERIFICADO:** se, por SCSI, dá para escolher à mão outro modelo Contex Tx ou se o WIDEsystem fala com o scanner sem driver de imagem. Há a função "procurar barramentos SCSI/USB" do WIDEsystem (FATO, relatório alemão `research/equivalentes-erros/03-alemao.md`).
- **NÃO VERIFICADO:** se a SUCF01 da HP leva até a IMD os sinais que o SCSI usa (CS3, DMA0, INT, 40 MHz; relatório 05). Se não levar, nem uma IMDA perfeita funciona no 815mfp.
- **NÃO VERIFICADO:** se o chassi do 815mfp tem furo para os conectores HD50 no painel traseiro.

## O que isso muda para a CAMP (ações concretas)

1. **Não comprar placa nem cabo SCSI agora.** Primeiro a IMDA. Depois o teste de bancada.
2. **Antes de procurar placa SCSI, olhar o que já existe na CAMP:** algum PC antigo com slot PCI branco (XP ou 7 de 32 bits) e alguma placa Adaptec esquecida em gaveta, de scanner de mesa SCSI antigo. Se houver, o custo do lado do PC cai para só o cabo.
3. **Se a IMDA aparecer, ordem do teste (tudo só leitura):**
   a) IMDA no scanner, conferir pelo console J12 se o firmware diz "IMDA board with SCSI FAST-20 and IEEE1394 present";
   b) deixar a chave DIP no padrão (ID 2, SW4 ON, SW5 OFF);
   c) **testar primeiro no Linux** (live USB): `lsscsi -g` e `sg_inq /dev/sgN`. Mostra se o caminho elétrico funciona, sem depender de driver Windows;
   d) só então o XP com o WIDEsystem 3.9.1;
   e) se der erro de comunicação, SW5 ON (assíncrono) e cabo mais curto.
4. **Compra, se chegar a esse ponto:** placa Adaptec com **saída HD50** (2940AU/2940U/2930U) + cabo **HD50↔HD50 de 1–2 m**, em loja no Brasil. Conferir na foto do anúncio o **conector externo** (50 pinos de alta densidade, e não Centronics CN50 nem DB50 grosso).
5. **Para o programa próprio a longo prazo:** o SCSI no Linux é o transporte mais simples e durável. Vale lembrar disso se a CAMP decidir manter o 815mfp por muitos anos.

## Fontes

- Manual Contex FSG/MTM/001, §2 (interfaces por modelo), §3.11.4 (chave DIP SCSI, pág. 60), §4.2. Texto local: `/home/claude/agents/placa/man.txt`, linhas ~640–985 e 2895–2960.
- Relatórios desta pasta: 02 (WIDEsystem, INF), 04 (Linux/sg), 05 (IMDA, FAS236U, ID 0x401/0x402).
- Repo: `analysis/links/03-firewire-imdb-sbp2.md` (módulo psp, INQUIRY, H4); `research/equivalentes-erros/03-alemao.md`.
- Windows 7/10 com Adaptec 2940/29160/29320LPE (relatos): https://www.savagetaylor.com/2018/02/11/scsi-on-windows-10-adaptec-aha-2940-adaptec-29xx-ultra-or-aic-7870-adaptec-78xx/
- Driver AHA-2940 6.2.23 (32 bits, Vista/7/10): https://www.driverscape.com/download/adaptec-aha-2940-2940w-pci-scsi-controller
- Driver adpu320 Win 7 32 bits (29320): https://www.driverscloud.com/en/services/GetInformationDriver/23189-0/adaptec-adpu320-win7-2k8r2-x86-v70012exe
- Folheto LSI20320IE (PCIe x4, LVD e SE): https://docs.broadcom.com/doc/12352276
- Mercado Livre (trechos do buscador, páginas bloqueadas por captcha): MLBU1122920467, MLBU1555928771, MLBU4060393572, MLBU3886804706, MLBU2811215544, MLB2078791483.
- Oficina do HD, adaptador 50/68: https://www.oficinadohd.com.br/produtos/adaptador-scsi-50-68-pinos-macho-macho-90/
- Net Computadores, terminador 50 pinos: https://netcomputadores.com.br/p/f2n957rsa-terminador-scsi2-50-pinos/8385
- WIDEsystem (página atual, sistemas suportados): https://contex.com/support/software-widesystem/
