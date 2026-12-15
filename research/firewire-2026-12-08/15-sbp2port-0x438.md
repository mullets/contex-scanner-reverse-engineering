# sbp2port evento 4 com UniqueErrorValue 0x438 — engenharia reversa (15/dez/2026)

## O que o XP mostrou (fotos 12h09, iMac XP)
- Gerenciador: "hp 815 mfp (1394)" com triângulo amarelo; Driver Contex A/S, 2/1/2001, 1.0.0.1, não assinado (= ctxhp.inf); Matching Device Id `sbp2\contex__&hp_815mfp_______&cmdsetid104d8`.
- Hardware IDs: `...&CmdSetId104D8&GenScanner`, `...&CmdSetId104D8`, `...&LUN0`, `SBP2\GenScanner`, `GenScanner`. Compatible ID `SBP2\24734&66776&6` (= 0x609E / 0x104D8 / tipo 6 scanner, bate com a ROM).
- **Arquivo do driver: `scsiscan.sys` 5.1.2600.5512 (o do XP)** → a troca pela versão 2195.1 não ficou (a Proteção de Arquivos do Windows restaurou; ela também usa ServicePackFiles\i386 e o sp3.cab).
- Evento Sistema, sbp2port, ID 4, "Driver detected an internal error in its data structures". Dados: ErrorCode 0xC0040004, **UniqueErrorValue 0x438**, FinalStatus **0xC0000185**. Os mesmos 3 erros já estavam em 14/dez 20:14–20:15.

## Disassembly do sbp2port.sys 5.1.2600.5512 (o mesmo do XP SP3; tirado da imagem HP 24.1)
- **0x438 aparece num só lugar** (seção PAGE, VA 0x18D25): é o erro geral da rotina de START do dispositivo SBP-2 (o LUN).
- Sequência da rotina: (1) até 4 tentativas de LOGIN (função 0x14438 com tipo 0 → 0x14120); (2) se o login "deu certo", manda um **INQUIRY interno (0x12)** pela função 0x167BA; (3) para tipo 2/6/0xE, outros passos (MODE SENSE 0x1A).
- **O FinalStatus 0xC0000185 só é criado em um ponto** (VA 0x18CDC): quando o INQUIRY interno volta com STATUS_DEVICE_BUSY (0x80000011, depois de 6 esperas) ou STATUS_DEVICE_DOES_NOT_EXIST (0xC00000C0). Em seguida ele faz LOGOUT (tipo 7) e grava o evento 0x438.
- A rotina de login (0x14120) tem um caminho assíncrono: arma um timer, manda a escrita no Management Agent e **retorna STATUS_PENDING (0x103)**, que o START trata como sucesso (≥ 0).
## Leitura (DEDUÇÃO)
- O Windows **mandou** a escrita de login (ou tentou); o START seguiu para o INQUIRY, que nunca foi respondido porque o login não completou → DEVICE_BUSY → C0000185 → Código 10.
- Do lado do scanner não aparece nenhuma escrita no Management Agent nem login. Então a escrita de login do Windows **não chega** ao agente do scanner (endereço do agente calculado diferente, ou o pacote se perde no cabo/PHY/velocidade), enquanto o login do firmware EFI do iMac chega.
- **O scsiscan.sys não entra nessa conta**: a falha está dentro do START do sbp2port, antes de qualquer comando da Contex. Trocar o scsiscan (kit de fábrica) não deve mudar o Código 10.
## Próximos testes sugeridos (reversíveis)
1. **Forçar S100 no controlador FireWire do iMac**: `HKLM\SYSTEM\CurrentControlSet\Enum\PCI\<controlador 1394>\<instância>\Device Parameters`, DWORD `SidSpeed` = 0 (S100). Valor lido pelo ohci1394.sys do XP SP3 (string "SidSpeed" no binário). Reiniciar e repetir.
2. Linux (firewire-sbp2) no iMac: mostra o erro exato do login (já no roteiro desde 6/dez).
3. Continuar a engenharia reversa: de onde o sbp2port tira o endereço do Management Agent (ROM, chave 0x54 = 0x004000 → 0xFFFFF0010000) e com que velocidade manda a escrita.
