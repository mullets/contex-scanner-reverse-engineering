# Config ROM: verificação offline do CRC

`config_rom_crc.py` analisa **arquivos salvos**; não abre porta serial, FireWire, dispositivo ou sysfs ao vivo. Usa somente a biblioteca padrão do Python 3. Não modifica entrada, firmware ou parâmetros e não imprime o GUID.

## Log já existente no repositório

Na raiz do checkout:

```sh
python3 tools/firewire/config_rom_crc.py logs/console/2026-12-07-1648-boot-IMDB-rafael-sci3.txt
```

Seleciona somente o último bloco `READ CONFIG ROM`. Para outro snapshot, usar `--snapshot 0` (primeiro, índice zero) ou `--direction WRITE`. Snapshots nunca são completados com dados de outro boot ou direção.

Resultado confirmado na execução offline de 7/dez:

| Bloco | CRC calculado | Resultado |
|---|---|---|
| Cabeçalho/bus-info em 00h | não calculável com o arquivo público | Quadlets 0Ch e 10h omitidos |
| Diretório raiz em 14h | 0F09 | confere |
| Diretório da unidade em 28h | EB10 | confere |
| Folha de texto em 54h | FAD7 | confere |
| Folha de texto em 68h | B260 | confere |

**Isto confirma os quatro blocos disponíveis. Não confirma nem refuta o CRC esperado 848B do cabeçalho e não diagnostica o Código 10.** Não substituir o GUID omitido por zeros.

## ROM binária salva pelo host

Depois de obter uma cópia regular do `config_rom` correto do scanner no computador de bancada:

```sh
python3 tools/firewire/config_rom_crc.py /caminho/rom-salva.bin --format binary
```

O arquivo deve manter os quadlets em big-endian. Não usar um hexdump textual nesse modo, nem selecionar automaticamente fw0/fw1: identificar primeiro qual nó é o scanner. Dados incompletos continuam incompletos.

O resultado em JSON informa offsets, comprimentos e CRCs, sem expor valores de identidade. Código de saída: **0** todos os blocos alcançados conferem; **1** há divergência; **2** dados faltantes, sem divergência detectada; **3** entrada inválida/não suportada. Isso não é teste completo de conformidade IEEE 1212: examina o cabeçalho e diretórios/folhas alcançáveis a partir da raiz, sem validar todas as chaves ou a semântica de SBP-2. ROM mínima sem bus-info de quatro quadlets não é suportada. Outros formatos de log precisam de conversão explícita.

## Método e validação

CRC-16 polinômio 0x1021, inicial zero, sobre os bytes de quadlets em big-endian; o comprimento do cabeçalho é o campo de oito bits crc_length, enquanto diretórios/folhas usam o comprimento de 16 bits. Conferência com o código primário Linux v6.12: [core-card.c, fw_compute_block_crc](https://github.com/torvalds/linux/blob/v6.12/drivers/firewire/core-card.c) e [crc-itu-t.c](https://github.com/torvalds/linux/blob/v6.12/lib/crc-itu-t.c). Implementação própria com `binascii.crc_hqx`, sem copiar a tabela do kernel.

```sh
python3 -m unittest discover -s tools/firewire -p 'test_config_rom_crc.py' -v
```

Os testes verificam o vetor conhecido 123456789 → 31C3, quatro CRCs registrados no log, corrupção, omissões, separação de snapshots, ordem de bytes, ponteiros inválidos e entradas malformadas. São testes de análise de arquivo; nenhum resultado físico novo é alegado.
