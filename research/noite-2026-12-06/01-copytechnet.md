# 01 — Copytechnet: HP Designjet 815mfp / 4200 / 4500

Pesquisa de 5/dez/2026 (noite). Só leitura. Nada foi postado, baixado ou enviado.

## Resumo

- O Copytechnet tem **uma única receita de driver que funcionou**: a do pgodfrey (2015, Windows 7 64 bits). Detalhe novo: ele baixou o WIDEsystem 3.9.1 build 38072 da página **Chroma G600 / Spectra 600e** da Contex, não da página Tx.
- Para **Windows XP** há um relato de sucesso no PC original (2016), com dois passos que o repositório não tinha: XP de varejo e ativar a conta Administrator antes de instalar. Para **Windows 10** não há nada no fórum.
- **Code 10** e **chips FireWire (VIA/TI/NEC/Agere)**: fora dos tópicos do próprio Rafael, o fórum não tem nada. As buscas internas voltam vazias.
- **"Só liga reconectando"**: nenhum caso novo com esse sintoma exato. Achado novo: um 815mfp que "não liga" foi consertado em 2013 trocando a "main power board" (sem detalhes).
- Conclusão: o Copytechnet está praticamente esgotado para estes quatro temas.

## Como foi feita a busca

- **FATO:** busca interna do fórum (vBulletin) por `815mfp` (56 resultados, 4 páginas), `scanner 4200` (4 páginas), `designjet scanner` só no título (8 páginas), `contex` (6 páginas), `widesystem`, `firewire`, `sbp2`, `1394 scanner`, `"code 10" scanner`, `"firewire card"`, `firewire chipset`, `firewire texas instruments`, `chroma`, `vidar`. Todas as páginas de resultado foram percorridas.
- **FATO:** a busca do Google/Bing com `site:copytechnet.com` quase não indexa o fórum. Voltou só tópicos já conhecidos.
- **FATO:** 24 tópicos foram abertos e lidos por inteiro. Os anexos (PDF, fotos) exigem login e não foram lidos (resposta 403).
- Tópicos já descritos em `research/foruns/README.md` e `research/psu/11-threads-read-in-full.md` (70307, 1588840, 1648425, 90579, 56890, 179088, 132620, 145990, 107270, 114196) só aparecem abaixo quando havia detalhe novo.

## Achados

### A. Instalar o scanner no Windows

**A1. "How to install an HP4200/815mfp scanner on Windows 7"** — tópico 99971
- Data e autor: 6/ago/2015, pgodfrey.
- O que fez: Windows 7 **64 bits**. Instalou o WIDEsystem 3.9.1 build 38072 e reiniciou. No Gerenciador de Dispositivos, no item "Contex hp815mfp IEEE 1394 SBP2 Device": Atualizar driver → procurar no computador → escolher da lista → **Dispositivos de imagem** → fabricante **Contex A/S** → modelo **HP Scanner (1394)** → aceitar os dois avisos.
- Resultado: o WIDEsystem passou a ver o scanner.
- **FATO novo:** o link de download no post é a página da Contex "CHROMA G600 / Spectra 600e" (`support.contex.com/Default.aspx?ID=11122`). Ou seja, o pacote que funcionou é o da **família G600**, não o 3.6.3 da página XL & TX.
- **FATO:** o PDF anexo com imagens (819,7 KB) exige login. Não foi lido.
- **DEDUÇÃO:** o repositório já diz que a família G600 recebeu o 3.9.1 com Windows 7 e a família Tx não. Este post mostra que, mesmo assim, o INF do pacote G600 traz a entrada "HP Scanner (1394)" e funcionou num 815mfp. O passo a passo já está em `docs/pt-BR/kit-xp-imac.md`. Falta lá só a origem (página G600).

**A2. "HP 815mfp"** — tópico 99935 (antes da receita A1)
- Data e autor: 5 e 6/ago/2015, pgodfrey; resposta de Itanic.
- O que tentou (detalhes que o repositório não tinha):
  - Tirou a **própria placa FireWire do PC original** (touchscreen) e pôs em outro PC. O driver da placa instalou bem.
  - Usou o driver genérico `sbp2port.sys` em XP, Vista e 7 (32 e 64 bits): tela azul sempre.
  - Copiou `SBP2.inf` e `sbp2port.sys` de um disco antigo com Vista, onde tinha funcionado uma vez: não funcionou, o Windows só se "reparou".
  - A Contex disse para usar o driver do Crystal Tx 40: não funcionou.
- Resultado: resolvido no dia seguinte com a escolha manual de A1.
- **DEDUÇÃO:** o pacote da Contex tinha o driver certo o tempo todo. O Windows é que não o escolhia sozinho e caía no SBP-2 genérico.

**A3. "Designjet 815mfp / Designjet 4200 Touchscreen PC"** — tópico 105925
- Data e autor: 10 a 17/mar/2016, pgodfrey.
- O que fez: atualizou o PC original (Pentium III 850 MHz, 256 MB) de Windows 2000 OEM para **Windows XP**.
- Passos (detalhes novos para o repositório):
  - XP OEM sobre Windows 2000 OEM não aceita atualizar. Foi preciso **XP de varejo**.
  - Antes de instalar, num prompt: `net user administrator /active:yes`. Na primeira tentativa as contas **bcc** e **bccadmin** (as que vêm na imagem HP) não davam direito de administrador.
  - Mouse USB ligado e driver de toque **ELO 5.5.3** para XP (interface serial). Com o driver do Windows 2000 a tela só apita.
  - Desligar as atualizações automáticas.
- Resultado: "Scanner Maintenance" e digitalização funcionando. Plotter não testado.
- No mesmo post: ele ouviu dizer que o equivalente Contex Crystal Tx 40 tinha versão USB e procurava uma. Ninguém respondeu.

**A4. "HP 4200 scanner or mfp815 - keeps saying log in as administrator"** — tópico 135800
- Data e autor: 13/mar/2019, pbrooks259; resposta de Phil B.
- O que houve: dois scanners. Ao ligar o scanner com o PC já ligado, aparece aviso de privilégios insuficientes e pede para entrar como administrador.
- Resposta: entrar com a conta de administrador. Sem desfecho.
- **DEDUÇÃO:** combina com A3 (contas bcc/bccadmin sem direito de administrador). Vale testar o software HP sempre como Administrator.

**A5. NextImage no Windows 7 32 bits** — tópicos 108829 e 108831
- Data e autor: 5/jul/2016, bmadams; resposta de Kiran Otter em 26/out/2017.
- O que fez: trocou o PC original por um PC novo com **Windows 7 32 bits** e usou o **NextImage v170 build 39123** (Contex) em teste de 30 dias.
- Resultado: diz que "works great". Não conseguiu comprar licença; a Contex não respondeu.
- Kiran: as imagens de recuperação rodam em outro hardware, mas continuam Windows 2000. Para o WIDEsystem completo é preciso comprar licença (cita widescansystems.com).
- **NÃO VERIFICADO:** que placa FireWire e que driver bmadams usou. O post não diz.

**A6. CDs de recuperação do PC do painel** — tópico 90383 (2 páginas, 24 posts)
- Datas e autores: 2014 a nov/2024; javier4065, Kiran Otter, pgodfrey, Plotterguy, wav, Vaslav082, Rafael.
- Fatos do tópico:
  - São **2 CDs** ("HP80_CD1" e "HP80_CD2"), que restauram o PC do painel ao estado de fábrica com Windows 2000. wav diz ter CDs de 2004 e 2005.
  - Em 2015 a HP já não enviava esses CDs, só os do 820MFP/4500 (Kiran).
  - Kiran (3/ago/2020): dá para restaurar num disco vazio de **outro PC** e até numa **máquina virtual**. O PC precisa ter driver de Windows 2000 para a placa FireWire usada.
  - Kiran (2014): o disco de 2,5" do PC do painel falha com frequência por calor.
  - Rafael recebeu os links em 20/nov/2024 e confirmou "works".
- **Regra 5:** os links dos arquivos não são reproduzidos aqui.

**A7. T1100mfp e máquina virtual** — tópico 93556
- Data e autor: 31/dez/2014 a 2/jan/2015, Kiran Otter (para dudley).
- O que diz: o scanner do T1100mfp é um Chroma G600 42" (GS67D). Downloads na mesma página G600 de A1. Precisa de driver, Scanner Maintenance e software de captura.
- Receita dele: restaurar os CDs de recuperação no VirtualBox, deixar o Windows achar o hardware, depois copiar a imagem da VM para um PC Dell antigo.
- **NÃO VERIFICADO:** ele diz que dá para ligar a porta FireWire à VM "como uma porta USB".
- **DEDUÇÃO:** o VirtualBox repassa USB, não FireWire. O caminho útil é o segundo (imagem da VM num PC físico).

**A8. Outros sobre PC do painel**
- Tópico 95844, 17/mar/2015, Kiran: os discos podiam ser pedidos de graça à HP (item de software Q1279_60037). Hoje não há mais (ver A6).
- Tópico 139988, ago/2019, pbrooks259 e Kiran (scanner 4500): disco do PC do painel trocado + DVD de recuperação. Kiran sugere adaptador IDE de 44 pinos para SSD M.2.

**A9. Windows 10**
- **FATO:** nenhum tópico do Copytechnet sobre instalar 815mfp, 4200 ou 4500 no Windows 10.

### B. Code 10

- **FATO:** a busca `"code 10" scanner` só devolve os dois tópicos do Rafael (1588840 e 1648425). A recomendação do Kiran (desinstalar, desconectar, detectar de novo; conferir o smart card) já está no repositório.
- **FATO:** os tópicos A1 e A2 não usam a expressão "Code 10". O sintoma deles é: o Windows mostra o nome do aparelho, mas o driver errado não funciona ou trava.
- **DEDUÇÃO:** a receita A1 (forçar "HP Scanner (1394)") é a única receita do fórum que mexe no driver do aparelho. Se o Code 10 da CAMP vier de driver errado, é ela que resolve. Se vier de falha de login no SBP-2, não resolve.

### C. Chips FireWire (VIA / TI / NEC / Agere)

- **FATO:** nenhum tópico do Copytechnet cita o chip da placa FireWire do PC para estes scanners. As buscas `firewire chipset` e `firewire texas instruments` voltam vazias.
- **FATO:** o que existe: pgodfrey usou a placa que veio no PC original (A2); Kiran diz que a placa precisa ter driver de Windows 2000 (A6); Kiran fala da fragilidade do conector do lado do scanner (já no repositório).
- **NÃO VERIFICADO:** o chip da placa FireWire original da HP. Nenhum post diz.

### D. "Só liga reconectando a alimentação da placa"

**D1. "Hp designjet 815 Scanner Power problem"** — tópico 71123 (NOVO)
- Data e autor: 9/jan/2013 (pergunta) e 22/out/2013 (desfecho), jzheld.
- O que tentou: o scanner não liga. Conferiu todas as placas e todos os conectores.
- Resultado: "Fixed, main power board was bad." Sem medições nem número de peça.
- **DEDUÇÃO:** "main power board" deve ser a fonte (SMPS). Mas pode ser a placa LME. O post não deixa decidir. O sintoma é "não liga", não "liga só reconectando".

**D2. "HP 800ps Plotter / HP 815 mfp Scanner"** — tópico 7893 (NOVO)
- Data e autor: 16 e 20/mai/2008, Lotar; resposta de dberisford.
- O que houve: o sistema aparece "desligado" toda manhã; é preciso desligar e ligar a chave geral.
- Resposta: há atualização de firmware do scanner e do plotter que "cura" os desligamentos do 815mfp. Não diz a versão.
- **DEDUÇÃO:** sintoma diferente do da CAMP. E o repositório já registra que a unidade roda o último firmware público (6G_1094). Pouco útil.

**D3. Tópico 70307 (Plotterguy, 2023)** — já no repositório. Conferido hoje: continua sem desfecho. A última mensagem ainda é a pergunta do Rafael (22/nov/2024).

## O que isso muda para a CAMP

1. **Driver:** nos testes em Windows 7 ou XP, usar o **WIDEsystem 3.9.1 build 38072 da página G600** (Chroma G600 / Spectra 600e) e forçar "Contex A/S → HP Scanner (1394)". Acrescentar a origem do pacote em `docs/pt-BR/kit-xp-imac.md` (fica para a sessão principal; este agente não escreve no repositório).
2. **XP no PC original:** XP de varejo, `net user administrator /active:yes` antes de instalar, trabalhar como Administrator (não bcc/bccadmin), driver ELO 5.5.3 serial. Isso também evita o aviso de privilégios de A4.
3. **Software alternativo para teste:** o NextImage (teste de 30 dias) já funcionou com um 4200 no Windows 7 32 bits (A5). Serve como segundo programa para separar "falha do WIDEsystem" de "falha do scanner". Não verificado na unidade da CAMP.
4. **PC do painel:** os CDs de recuperação já estão com o Rafael (A6). Se o disco de 2,5" estiver suspeito, trocar por SSD com adaptador IDE antes de restaurar (A8).
5. **Fonte:** D1 é mais um caso em que a fonte (provável) era o defeito de "não liga". Combina com o fato de a CAMP ter partida sempre boa com fonte ATX. Reforça seguir com a fonte substituta; não é prova.
6. **Chip FireWire:** o Copytechnet não ajuda. A única pessoa com receita comprovada no Windows 7 é o pgodfrey (ativo no fórum em nov/2024). Se o Rafael quiser, pode perguntar a ele qual placa/chip FireWire usou (este agente não posta).
7. **Parar de garimpar o Copytechnet** para Code 10, chips e partida: as buscas internas cobrem tudo e não há mais nada.

## Fontes

Tópicos novos (não estavam no repositório):
- 71123 — https://www.copytechnet.com/forum/tech-support/other-brands/71123-hp-designjet-815-scanner-power-problem
- 7893 — https://www.copytechnet.com/forum/tech-support/hp/7893-hp-800ps-plotter-hp-815-mfp-scanner
- 135800 — https://www.copytechnet.com/forum/tech-support/hp/135800-hp-4200-scanner-or-mfp815-keeps-saying-log-in-as-administrator
- 108831 — https://www.copytechnet.com/forum/tech-support/for-sale-trade-wanted/108831-scanning-software-compatable-with-hp-dj-4200-scanner-on-win7-32bit-pc
- 108829 — https://www.copytechnet.com/forum/tech-support/for-sale-trade-wanted/108829-hp-touchscreen-workstation-for-hp-dj-815mfp-4200-trade-for-nextimage
- 90383 (2 páginas) — https://www.copytechnet.com/forum/tech-support/hp/90383-hp-designjet-4000-scanner-recovery-system-software
- 170781 — https://www.copytechnet.com/forum/tech-support/hp/170781-hi-just-sorting-out-my-server-and-clearing-old-files-check-if-you-need-these
- 93556 — https://www.copytechnet.com/forum/tech-support/hp/93556-hp-dj-t100mfp-scanner
- 95844 — https://www.copytechnet.com/forum/tech-support/hp/95844-hp-designjet-815mfp
- 139988 — https://www.copytechnet.com/forum/tech-support/hp/139988-scanner-4500-hp-designjet-hard-drive-failure

Tópicos já conhecidos, relidos para detalhe novo:
- 99971 — https://www.copytechnet.com/forum/tech-support/hp/99971-how-to-install-an-hp4200-815mfp-scanner-on-windows-7
- 99935 — https://www.copytechnet.com/forum/tech-support/hp/99935-hp-815mfp
- 105925 — https://www.copytechnet.com/forum/tech-support/hp/105925-designjet-815mfp-designjet-4200-touchscreen-pc
- 70307 — https://www.copytechnet.com/forum/tech-support/hp/70307-hp-designjet-815mfp-wide-format-scanner-won-t-turn-on-help

Lidos e sem nada útil para os quatro temas: 132586 (erro 55-203, GF67D), 22635, 8468, 68165 (pedido de módulo de interface GL67D, sem resposta), 44656, 19585, 116858 (Océ TDS 450), 158769 (Océ TCS500).

Página de download citada em A1 e A7 (não aberta nesta rodada): http://support.contex.com/Default.aspx?ID=11122 (hoje equivale a https://contex.com/support/g600-series/, já no repositório).
