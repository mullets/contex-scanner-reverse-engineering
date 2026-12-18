# Correção do travamento do JETimage (ifl.dll 1.0.0.5)

**Sintoma:** o JETimage 6.2.10 (pacote HP 24.1 do 815mfp) fecha com 0xC0000005 em `ifl.dll` 1.0.0.5, offset **0x71608**.

**Causa** (desmontagem, 16/dez e 18/dez): a rotina 0x100715f0 converte 2 caracteres hexadecimais em 1 byte do "DeviceMode" (DEVMODE do Windows) do formato de impressão. Ela testa só o tamanho e faz `strlen()` no ponteiro. Quando o valor "DeviceMode" não existe, o chamador (0x10071670) passa ponteiro NULL com tamanho não iniciado (lixo da pilha) → leitura em NULL.

**Correção:** 10 bytes no arquivo, offset **0x709F8** (VA 0x100715F8):
- antes: `83 7D 0C 00 57 8B 7D 08 74 47` (testa o tamanho);
- depois: `57 8B 7D 08 85 FF 74 49 90 90` (testa o ponteiro; NULL → devolve 0).

Efeito: com "DeviceMode" ausente, o DEVMODE fica zerado em vez de travar. Nada mais muda.

**Arquivo original:** MD5 `1de856c7cd584f38cb7e28b94b73f44d`. **Corrigido:** MD5 `fefc1890eb5ce7f9a374344f8e5680e2`.
O `ifl.dll` é da HP/Contex e **não vai para o repositório**; só o script `patch_ifl.py`.

**Instalar (XP):** fechar o JETimage → renomear `C:\Program Files\HP\JETimage\ifl.dll` para `ifl.dll.orig` → copiar o corrigido para a mesma pasta. Para desfazer: apagar o corrigido e voltar o nome do `.orig`. Não mexer no `ifl.dll` da pasta do Scanner Maintenance.

## Correção completa no XP (`corrigir-tudo-XP.bat`)
Script do kit privado `Correcao-815mfp-XP` (o kit leva arquivos da HP/Contex e não está no repositório): backup duplo, chaves do JETimage que faltarem (configuração de fábrica da imagem de recuperação HP 24.1), ifl.dll com as 2 correções, novo registro dos componentes COM a partir de Program Files, driver ctxhp e FireWire a S100. Testado aos poucos em 18/dez; o JETimage abriu.
