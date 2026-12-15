# Pacote de instalação — Contex Hawk-Eye G36 (HC68A) para Windows 7 64 bits

> **Este repositório não contém arquivos da Contex.** O script `baixar_pacote.sh` baixa os 13 arquivos dos servidores oficiais da Contex na **sua** máquina e monta a pasta e o zip. Os arquivos baixados não vão para o git (ver `.gitignore` desta pasta).

Uso (Linux, macOS ou Git Bash no Windows):

```bash
cd tools/pacote-hawkeye-g36
bash baixar_pacote.sh          # cria Pack_HawkEye_G36_Win7x64/ e Pack_HawkEye_G36_Win7x64.zip
```

Ao final o script lista tamanho e SHA-256 de cada arquivo e diz quais links falharam (com o código HTTP). Ele não descompacta nem executa nada.

**Status (15/dez/2026):** os links foram conferidos nas páginas da Contex; nada foi baixado nem testado ainda. Ao rodar pela primeira vez, registrar os SHA-256 na tabela "Hashes conferidos" no fim deste arquivo.

## Arquivos

| Pasta | Salvar como | URL |
| --- | --- | --- |
| 01_driver_WIDEsystem | WIDEsystem391-38072.zip | https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/widesystem/WIDEsystem391-38072.zip |
| 01_driver_WIDEsystem | WIDEsystem385-33885.zip | https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/widesystem/WIDEsystem385-33885.zip |
| 01_driver_WIDEsystem | WIDEsystem370-27302.zip | https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/widesystem/WIDEsystem370-27302.zip |
| 01_driver_WIDEsystem | WIDEsystem363-26795_SOMENTE_32bits.exe | https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/widesystem/WIDEsystem363-26795.exe |
| 02_firmware | fw60079-1345.zip | https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/Scanner/HD%20Ultra/fw60079-1345.zip |
| 02_firmware | Instrucoes_firmware_G600.pdf | https://contex.com/wp-content/uploads/2018/06/G600-Installation-Instructions.pdf |
| 03_manutencao_calibracao | ScannerMaintenance21-3185.zip | https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/Scanner%20Maintenance/ScannerMaintenance21-3185.zip |
| 04_manuais | Manual_operador_HC68A_ago2006.pdf | https://contex.com/wp-content/uploads/2018/06/Opguide_WFS_600-Ge-28feb_2007.pdf |
| 04_manuais | Instrucoes_instalacao_WIDEsystem.pdf | https://contex.com/wp-content/uploads/2018/05/WIDEsystem-Installation-Instructions.pdf |
| 04_manuais | Guia_tecnico_servico_serie_G600.pdf | https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/Scanner/G600/FSGTSG1(1.3).pdf |
| 04_manuais | Notas_WIDEsystem_3.9.1.pdf | https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/widesystem/Release%20Notes/Version%203.9.1%20Build%2038072.pdf |
| 04_manuais | Notas_WIDEsystem_3.7.0.pdf | https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/widesystem/Release%20Notes/Version%203.7.0%20Build%2027302.pdf |
| 04_manuais | Notas_WIDEsystem_3.6.3.pdf | https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/widesystem/Release%20Notes/Version%203.6.3%20Build%2026795.pdf |

Páginas de origem, para conferência:

- Modelo: https://contex.com/support/hawkeye/
- WIDEsystem antigos: https://contex.com/support/software-widesystem-older/

---

## Contexto

- **Scanner:** Contex Hawk-Eye G36, modelo HC68A (também vendido como Vidar Nova 36e). 36", colorido, USB 2.0 e FireWire. Fabricado de 2006 a 2008, descontinuado e sem suporte.
- **Destino:** PC com Windows 7 SP1 de 64 bits.
- **Situação do driver:** a página oficial do modelo indica o WIDEsystem 3.6.3, apenas 32 bits (Vista, XP, 2003, 2000). O suporte a 64 bits entrou no 3.7.0 (Vista64/XP64). O Windows 7 de 64 bits aparece nas notas do 3.9.1, mas essas notas não listam scanners. **A instalação em 64 bits é uma tentativa, não é garantida.**
- **Nada deste pack foi testado.** Os links foram conferidos nas páginas da Contex em 15/12/2026; os instaladores não foram baixados nem executados.

## Roteiro de instalação (Windows 7 64 bits)

### 1. Driver, com o scanner desconectado

1. Entrar como administrador. Scanner desligado e sem cabo.
2. Instalar `01_driver_WIDEsystem/WIDEsystem391-38072.zip`.
3. Reiniciar.

### 2. Conectar

1. Cabo USB 2.0 direto numa porta traseira, sem hub. Preferir USB ao FireWire.
2. Ligar o scanner e aguardar o Windows instalar o dispositivo.
3. Conferir no Gerenciador de Dispositivos (sem triângulo amarelo) e no ícone do WIDEsystem na bandeja (modelo e versão de firmware).

Se não reconhecer:

1. Desinstalar o WIDEsystem, reiniciar, instalar o 3.8.5 e testar.
2. Se falhar, repetir com o 3.7.0.
3. Se as três falharem, o driver de 64 bits não cobre o HC68A: ir para o plano B.

Se usar FireWire: trocar o driver da controladora IEEE 1394 para "Controlador host compatível com OHCI 1394 (herdado)".

### 3. Firmware (só se precisar)

> Gravação de firmware é irreversível se falhar no meio. Fazer backup antes e só com decisão do Rafael.

- Última versão: 79 build 1345 (junho de 2008). Se o scanner já estiver na 79, não mexer.
- Para atualizar: seguir `02_firmware/Instrucoes_firmware_G600.pdf`, fechar o WIDEsystem antes, não desligar nada durante a gravação e calibrar depois.

### 4. Calibração

1. Limpar o vidro e a área de leitura.
2. Deixar o scanner ligado alguns minutos.
3. Instalar e rodar `03_manutencao_calibracao/ScannerMaintenance21-3185.zip`.
4. O assistente pede a folha de calibração que acompanha o scanner. Sem ela não há calibração.

O programa é de 2005; não está confirmado que roda em 64 bits.

### 5. Programa de digitalização (pendente)

O WIDEsystem é só o driver. Não há download oficial confirmado de programa de digitalização para o G36:

- WIDEimage NET 3.0.12 e Nextimage 1.5.x listam o G36, mas só foram achados em sites de terceiros. Ficaram fora do pack. Se houver o CD original "WIDEsystem TOOLS", usar o dele.
- Nextimage 4.5.2 não lista o G36. A chave do Nextimage vale só para a versão comprada.
- A ficha técnica indica TWAIN e WIA. Depois do driver, testar com um programa WIA (por exemplo, "Fax e Scanner do Windows") para validar que a imagem chega.
- Onde procurar versões antigas: https://contex.com/support/software-nextimage-older/

### Plano B, se o 64 bits não funcionar

1. Windows 7 de 32 bits (dual boot ou outro disco) com o WIDEsystem 3.9.1; se não reconhecer, o 3.6.3.
2. Windows XP Mode no Windows 7 Professional de 64 bits, com o scanner anexado por USB à máquina virtual e o 3.6.3 instalado nela. Só por USB, e mais lento.

## Hashes conferidos

| Arquivo | Bytes | SHA-256 |
|---|---|---|
| (preencher na primeira execução) | | |
