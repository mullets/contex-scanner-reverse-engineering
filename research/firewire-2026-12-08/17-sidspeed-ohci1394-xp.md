# SidSpeed no ohci1394.sys do XP SP3 — por que o teste de 12h19 não fez efeito

Arquivo analisado (só leitura, da imagem HP 24.1 XPe; não publicado): ohci1394.sys **5.1.2600.5512 (xpsp.080413-2108)**, 61 696 bytes, MD5 ca33832df41afb202ee7aeb05145922f, SHA-256 9dd0089c2e13c7f81214c3b5a4a61276292052f9bbfea7fcd0f6aa27815d5f95. Endereços abaixo = VA com base 0x10000.

## Fatos (desmontagem)

- **13C82:** abre a chave `Device Parameters` da controladora (IoOpenDeviceRegistryKey tipo 1, PLUGPLAY_REGKEY_DEVICE) e lê o DWORD `SidSpeed`; sem o valor, devolve 0.
- **15E99:** guarda o valor em devext+0x15F8; acima de 3 é trocado (por esi, provável 0).
- **10B61 → 10386:** no processamento dos self-IDs, chama 10386(buffer, SidSpeed).
- **10386:** para cada quadlet de self-ID (no buffer em ordem de bytes trocada: phy_ID em `& 0x3F`, bit "more" em 0x01000000):
  - pula pacotes estendidos (`test dh,dh / js`);
  - **só altera se o campo de velocidade for 11b** (`and 0xC00000 / cmp 0xC00000 / jne`) — código "beta"/1394b;
  - nesse caso, substitui a velocidade pelo SidSpeed.
- **Conclusão (fato do código):** o SidSpeed só rebaixa nós **1394b**. A PHY do scanner anuncia **S400 (10b)**, então o SidSpeed=0 de 12h19 **não muda nada** para o scanner. O XP continua tratando o caminho como S400.

## Ligação com os testes de hoje

- Linux: o scanner **não responde a S400** (sondagens com evt_missing_ack a spd 2) e faz login completo a S200.
- XP: evento sbp2port 0x438 / C0000185 (sem resposta após o login), também com o INQUIRY já correto (14h58).
- **Dedução forte:** o XP fala com o scanner a S400 e por isso nunca recebe resposta.

## Teste proposto (não executado; precisa de aprovação)

Alterar 2 bytes para que o SidSpeed valha para **todo** nó (não só 1394b) e corrigir o checksum PE:

| Deslocamento no arquivo | Original | Novo | O quê |
|---|---|---|---|
| 0x3AD | 75 0E | 90 90 | remove o `jne` (aplica o SidSpeed a todo self-ID) |
| 0x128 | B2 51 01 00 | 34 6D 01 00 | checksum PE recalculado (0x16D34) |

MD5 esperado do arquivo alterado: 0349189f74f862e0c392524bbf42f26f. Com SidSpeed=0 → S100 para todos os nós; SidSpeed=1 → S200. Só vale se o ohci1394.sys do iMac for idêntico (conferir o MD5 antes). Substituir com o XP desligado (pelo Linux), com cópia dupla do original, para o WFP não restaurar.

## Versão do iMac (15/dez 15h15)

O ohci1394.sys do XP do iMac é outro: **5.1.2600.5706 (xpsp_sp3_qfe.081105-1301)**, 61 824 bytes, MD5 2553f7c60b8d291b5a812245e6d4da6e (a correção de FireWire do XP SP3, de nov/2008). Não há cópia em dllcache nem em ServicePackFiles. **Fato:** a rotina é a mesma e no mesmo endereço (10386, `and 0xC00000 / cmp / jne` em 103A9–103AD); o SidSpeed é lido em 13CD0, limitado a 0–3 e guardado em devext+0x15F8 (15F11–15F23), e passado ao filtro em 10B61. A cópia original está no Mac mini (Downloads/ohci1394-imac.sys).

| Deslocamento no arquivo | Original | Novo |
|---|---|---|
| 0x3AD | 75 0E | 90 90 |
| 0x128 (checksum PE) | 33 01 01 00 | B5 1C 01 00 (0x11CB5) |

MD5 esperado depois da alteração: 8868b181aaaf2a78231856677888d52d.
