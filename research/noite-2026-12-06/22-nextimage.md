# 22 — Nextimage com o HP 815mfp/4200 (GB67M): reconhece? licença? XP? (pesquisa de 5→6/dez/2026)

## Resumo

- Há **um** relato público de Nextimage funcionando com um HP 4200: versão **1.7.0 build 39123** (jun/2011), em teste de 30 dias, Windows 7 32 bits. Nenhuma nota de versão da Contex cita HP 4200/815mfp nem a família Tx como scanner suportado.
- O Nextimage **não resolve** o Code 10 nem a partida: ele fica em cima do driver do WIDEsystem. Se o Windows não enxerga o scanner, o Nextimage também não.
- Licença: **chave de produto em texto** (capa do CD ou PDF), **presa à versão** (chave 1.x não abre a 4.x). Não achei dongle. Versões 1 a 4 **não são mais vendidas**. A 5 ainda é, mas a lista de scanners dela não tem Tx nem HP.
- XP 32 bits: Nextimage **1.6.7 até 4.2.1** (a 4.2.1 é a "Final XP"). Windows 10/11: 4.5.x/5.x (5.4.4+ no 11), 6 e 7 só 64 bits; nenhuma delas é conhecida por aceitar este scanner.
- Uso prático para a CAMP: **ferramenta de teste** (trial) no XP do iMac, para separar "falha do software" de "falha do scanner". Não é caminho de produção sem uma chave antiga legítima.

## Achados

### 1. O Nextimage reconhece o 815mfp/4200?

- **FATO (relato, Copytechnet 108831, 5/jul/2016, bmadams).** Trocou o PC original (touchscreen HP com Windows 2000) por um PC com Windows 7 32 bits. Rodou o Nextimage "v170-build 39123" em teste de 30 dias e disse que funciona bem ("It works great"). Não conseguiu comprar a licença; a Contex não respondeu. https://www.copytechnet.com/forum/tech-support/for-sale-trade-wanted/108831-scanning-software-compatable-with-hp-dj-4200-scanner-on-win7-32bit-pc
- **FATO (Copytechnet 108829, mesmo autor e data).** Ofereceu o PC touchscreen original em troca de uma licença dessa mesma versão. https://www.copytechnet.com/forum/tech-support/for-sale-trade-wanted/108829-hp-touchscreen-workstation-for-hp-dj-815mfp-4200-trade-for-nextimage
- **NÃO VERIFICADO.** Que placa FireWire, que driver (WIDEsystem 3.9.1? HP?) e que recursos ele testou (só digitalizar? copiar?). O post não diz.
- **FATO.** "v170 build 39123" é o **Nextimage 1.7.0 build 39123, de junho de 2011**, ainda listado na página oficial de versões antigas. https://contex.com/support/software-nextimage-older/
- **FATO.** As notas de versão que li (1.7.0, 3.1.5, 4.2.1) **não têm lista de scanners**; só citam impressoras. As notas da 5.4.9 têm lista de scanners: só CG, IQ, IQ Flex, IQ Quattro (X), SD, SD One (MF), HD iFLEX, HD Ultra e HD Ultra X. **Nenhum Tx, Sx, XL, Cougar, Chameleon ou HP.** https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/nextimage/release_notes/Version%205.4.9%20Build%20109074-109156.pdf
- **FATO.** A revenda Contex do Reino Unido diz que scanners antigos ("legacy") não rodam no Nextimage 7 e manda conferir na lista da versão 5. https://contexscanners.co.uk/upgrade-from-nextimage-6-to-nextimage-7/
- **FATO (já no repositório, agente 02).** O WIDEsystem da 4.0 em diante não reconhece scanners fora da lista (mudança 23294). Ver `02-widesystem.md`.
- **DEDUÇÃO.** O Nextimage conversa com o scanner pelo driver do WIDEsystem. Então ele só vai achar o 815mfp quando o WIDEsystem achar (no XP: 3.9.1 com "HP Scanner (1394)" escolhido à mão, como em `docs/pt-BR/kit-xp-imac.md`). A combinação de mesma época é **WIDEsystem 3.9.1 (abr/2011) + Nextimage 1.7.0 (jun/2011)**.
- **DEDUÇÃO.** Nextimage 5, 6 e 7 quase certamente **não** aceitam o 815mfp (lista fechada + WIDEsystem novo sem o modelo). Para as 2.x a 4.x não há prova nem a favor nem contra.

### 2. Licença: como é

- **FATO (Contex).** Todo Nextimage precisa de chave de produto. Ela vem impressa na capa do CD ou num PDF. https://contex.com/support/software-nextimage-older/
- **FATO (FAQ Contex).** A chave é **presa à versão**: a FAQ dá o exemplo de que uma chave da versão 1 não funciona na versão 4. Quem atualiza tem de voltar à versão antiga ou comprar chave nova. A FAQ também mostra onde a chave fica gravada num PC que já tem o programa: 1.x no registro (`HKLM\SOFTWARE\Ctx\Ni\User Info`); 2 e 3 em `C:\ProgramData\Ctx\Nextimage\Userinfo.ini`; 4, 5 e 6 em `C:\ProgramData\Contex\Nextimage\Userinfo.ini`. https://contex.com/support-faq/
- **FATO (Contex).** Chave do Nextimage 5 também serve no Nextimage **4.5.2 ou posterior** (32 bits). A 5 exige chave nova; não há upgrade a partir de 1.x–4.x. As chaves da 6 e da 7 não abrem versões anteriores. https://contex.com/support/software-nextimage/ · https://contex.com/support/software-nextimage-6/ · https://contex.com/support/software-nextimage-7/
- **FATO (revenda UK).** Versões 1 a 4 **não podem mais ser compradas novas**. No Nextimage 7, **cada scanner precisa da sua própria chave**. https://contexscanners.co.uk/upgrade-from-nextimage-6-to-nextimage-7/
- **DEDUÇÃO.** O "agora cada scanner precisa" sugere que, nas versões antigas, uma chave rodava com mais de um scanner no mesmo PC. A 2.0 trouxe "troca entre scanners" (notas 4.2.1, mudanças da 2.0).
- **FATO (notas 1.7.0 e 4.2.1).** Na 1.6.1 surgiram "licenças para modelos de 24 polegadas". Na 2.0 surgiram as edições **MFP, SCAN+ARCHIVE e REPRO**; o teste de 30 dias roda com os recursos da REPRO (2.0.1). Na 4.0.1: teste de 30 dias quando instalado em PC com versão antiga. https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/nextimage/release_notes/Version%204.2.1%20Build%2061527.pdf
- **DEDUÇÃO.** A chave antiga provavelmente codifica edição e classe de largura do scanner. O 815mfp é de 42". Uma chave "24 polegadas" pode não servir.
- **FATO.** Sem chave, o programa roda em modo de avaliação por alguns dias (relato EzeScan) ou em modo demo (páginas da 6 e da 7). https://ezescan.com.au/faqs/131-using-ezescan-contex-scanners
- **FATO (Contex).** A ativação **com número de série do scanner** (site license.contex.com) é a "licença de hardware" que começou no HD Ultra e no SD3600. É do scanner, não do Nextimage. https://contex.com/support/license-and-activation/
- **DEDUÇÃO.** O 815mfp (2003) é anterior a esse sistema; não deve pedir licença de hardware.
- **NÃO ENCONTRADO.** Nenhuma menção a dongle (chave USB) para o Nextimage.
- **FATO (preço, só referência, loja dos EUA).** Nextimage 7 Scan+Archive US$ 689; Repro US$ 1.373; upgrade S+A→Repro US$ 1.113. A loja avisa que 6 e 7 podem não ser compatíveis com modelos descontinuados. https://www.scantastik.com/hardware/contex-scanners/large-format-scanner-Nextimage.html
- **FATO (já no repositório, agente 18).** A Scansystem (São Paulo) lista o Nextimage no site, sem preço. https://www.scansystem.com.br/app.smart_equipamentos%26s=Scanner%26t=Grande%2BFormato%26m=CONTEX
- **NÃO VERIFICADO.** O Kiran Otter (Copytechnet 108831) diz que é preciso comprar licença do "WIDEsystem" na widescansystems.com. O WIDEsystem é gratuito no site da Contex; ele provavelmente quis dizer Nextimage. Não abri esse site.

### 3. Que versões rodam em qual Windows

| Versão | Data | Sistemas (fonte oficial) |
|---|---|---|
| 1.7.0 build 39123 | jun/2011 | XP Pro 32 e 64, Server 2003, Vista, Windows 7 (notas 1.7.0) |
| 3.1.5 build 52447 | jun/2013 | XP Pro 32 e 64, 2003, Vista, 7, 8 (notas 3.1.5) |
| **4.2.1 build 61527** | jan/2015 | **"Final XP"**: XP 32/64, 2003, Vista, 7, 2008, 8 (notas 4.2.1) |
| 4.5.2 a 4.5.8 | 2017–2020 | 32 bits; aceitam chave da 5 (página da 5) |
| 5.0 a 5.4.9 | 2016–2024 | 64 bits (a partir da 5.0); 5.4.2+ também em 32 bits; Windows 11 a partir da 5.4.4; notas da 5.4.9: 10, 11, Server 2022 |
| 6.0.0 a 6.0.2 | 2024–2025 | só Windows 10/11 64 bits |
| 7.0.0 a 7.0.1 | 2025 | só Windows 10/11 64 bits e Server 2025 |

- Fontes: https://contex.com/support/software-nextimage-older/ (1.6.7 a 3.1.5) · https://contex.com/support/software-nextimage/ (4.0.0 a 5.4.9) · notas 1.7.0: https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/nextimage/release_notes/Version%201.7.0%20Build%2039123.pdf · notas 3.1.5: https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/nextimage/release_notes/Version%203.1.5%20Build%2052447.pdf
- **DEDUÇÃO.** Para o XP 32 bits do iMac, as candidatas são **1.7.0** (única com relato no 4200) e **4.2.1** (última para XP). A 3.1.5 fica no meio.
- **DEDUÇÃO.** No Windows 10/11 o gargalo não é o Nextimage, é o driver: a Contex só publicou para a família Tx o WIDEsystem 3.6.3, de 32 bits (`research/equivalentes-erros/10`). O relato de Windows 7 64 bits do pgodfrey (agente 02) é com o WIDEsystem, não com Nextimage.
- **NÃO VERIFICADO.** Se a 1.7.0 instala no Windows 10. Não consta nas notas.

### 4. Onde baixar o teste

- **FATO.** Não existe "download de trial" separado. O instalador normal, sem chave, entra em teste. Os instaladores estão nas páginas oficiais:
  - 1.7.0: https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/nextimage/Nextimage170-39123.zip
  - 3.1.5: https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/nextimage/Nextimage315-52447.zip
  - 4.2.1: https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/nextimage/Nextimage-Installer-4.2.1-61527.zip
  - Instruções de instalação (PDF da Contex): https://contex.com/wp-content/uploads/2018/05/Nextimage-Installation-Instructions.pdf
- **NÃO VERIFICADO.** Se esses .zip baixam de fato. O proxy daqui bloqueia o servidor S3 da Contex, então não testei. O agente 02 viu que os .zip do WIDEsystem estão no ar e os .exe dão "Access Denied"; os do Nextimage já são .zip.

### 5. O Nextimage substituiria o software da HP?

- **FATO.** A 1.7.0 e a 4.2.1 listam a **HP DesignJet 800 e 800PS** entre as impressoras suportadas (para cópia). O conjunto 815mfp é scanner + 800ps. Notas 1.7.0 e 4.2.1 (links acima).
- **FATO.** Cópia, cópia em lote, CLC e modo touchscreen são da edição **Repro**; a Scan+Archive só digitaliza e salva (Scantastik, link acima). O teste de 30 dias roda como Repro (2.0.1).
- **FATO (já no repositório, agente 17).** O Nextimage só digitaliza; a calibração é do WIDEsystem / Scanner Maintenance.
- **DEDUÇÃO.** Em função, sim: digitalizar para TIFF/PDF e copiar na 800ps. Na prática, não: (a) sem chave antiga, só 30 dias; (b) nenhuma prova de que versões além da 1.7.0 aceitam o scanner; (c) não mexe nos defeitos de partida e de FireWire.

## O que isso muda para a CAMP

1. **Não comprar Nextimage para o 815mfp.** As versões à venda (5, 6, 7) não listam o scanner; as que talvez sirvam (1 a 4) não são mais vendidas.
2. **Usar o Nextimage como teste, depois do WIDEsystem.** Quando o 815mfp aparecer no WIDEsystem 3.9.1 no XP do iMac (TI FireWire), instalar o **Nextimage 1.7.0** sem chave e digitalizar uma folha. Se der certo, é prova de que o caminho FireWire está bom. Anotar a versão, o build e o resultado no `hp815mfp-registro-de-testes.md` (sessão principal).
3. **Fazer esse teste num XP separado**, não no Windows 11 de produção. O trial cria arquivos de licença e a instalação mexe em drivers (TWAIN/WIA). Não instalar dois Nextimage no mesmo PC.
4. **Conferir qual Nextimage a CAMP já tem** no Windows 11 de produção (Ajuda → Sobre, ou o `Userinfo.ini` em `C:\ProgramData\Contex\Nextimage\`). **Não copiar a chave para nenhum lugar público.** Se for **Nextimage 5**, a chave serve na 4.5.2+, mas só vale a pena tentar depois que o teste com a 1.7.0 funcionar, e num PC com Windows 7 32 bits. Se for 6 ou 7, a chave não serve em versão antiga.
5. **Produção continua no HD Ultra com o Nextimage atual.** O 815mfp, se voltar, pode ficar com o WIDEsystem (que tem digitalização básica e WIA) ou com o software HP no PC original com Windows 2000.
6. **Se surgir uma chave antiga (1.x a 4.x) de alguém que desativou um Contex**, perguntar antes à revenda (Scansystem) se a transferência é permitida e de que largura/edição é a chave. Não verificado se a Contex aceita transferência.

## Fontes

- Contex, versões antigas do Nextimage (1.6.7–3.1.5): https://contex.com/support/software-nextimage-older/
- Contex, Nextimage 4 e 5: https://contex.com/support/software-nextimage/
- Contex, Nextimage 6: https://contex.com/support/software-nextimage-6/
- Contex, Nextimage 7: https://contex.com/support/software-nextimage-7/
- Contex, FAQ de suporte (chave por versão, onde fica a chave): https://contex.com/support-faq/
- Contex, licença e ativação (licença de hardware): https://contex.com/support/license-and-activation/
- Notas 1.7.0: https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/nextimage/release_notes/Version%201.7.0%20Build%2039123.pdf
- Notas 3.1.5: https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/nextimage/release_notes/Version%203.1.5%20Build%2052447.pdf
- Notas 4.2.1: https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/nextimage/release_notes/Version%204.2.1%20Build%2061527.pdf
- Notas 5.4.9 (lista de scanners): https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/nextimage/release_notes/Version%205.4.9%20Build%20109074-109156.pdf
- Contex Scanners UK, upgrade 6→7 (versões 1–4 fora de venda, chave por scanner): https://contexscanners.co.uk/upgrade-from-nextimage-6-to-nextimage-7/
- EzeScan, modo de avaliação: https://ezescan.com.au/faqs/131-using-ezescan-contex-scanners
- Scantastik, preços e edições (EUA, só referência): https://www.scantastik.com/hardware/contex-scanners/large-format-scanner-Nextimage.html
- Copytechnet 108831: https://www.copytechnet.com/forum/tech-support/for-sale-trade-wanted/108831-scanning-software-compatable-with-hp-dj-4200-scanner-on-win7-32bit-pc
- Copytechnet 108829: https://www.copytechnet.com/forum/tech-support/for-sale-trade-wanted/108829-hp-touchscreen-workstation-for-hp-dj-815mfp-4200-trade-for-nextimage
- Relatórios desta noite usados: `01-copytechnet.md`, `02-widesystem.md`, `17-folha-hd-ultra.md`, `18-tecnicos-brasil.md`; repositório: `research/equivalentes-erros/10-firewire-codigo10.md`, `docs/pt-BR/kit-xp-imac.md`.
