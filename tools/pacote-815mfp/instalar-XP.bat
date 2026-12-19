@ECHO OFF
REM HP Designjet 815mfp - instalacao completa no Windows XP SP3 (32 bits). Rodar como Administrador.
SETLOCAL
SET ORIG=%~dp0
SET SYS=%SystemRoot%\system32
NET SESSION >NUL 2>&1
IF ERRORLEVEL 1 ( ECHO Rode este arquivo como Administrador. & PAUSE & EXIT /B 1 )
ECHO Feche WIDEsystem, JETimage, Scanner Maintenance, SCANtest, SCANdump e Nextimage.
PAUSE

ECHO *** 1. Backup duplo ***
FOR %%B IN (C:\backup-815mfp-1 C:\backup-815mfp-2) DO (
  IF NOT EXIST %%B MKDIR %%B
  IF EXIST "%SystemRoot%\ctx_scan_2000.dll" COPY /Y "%SystemRoot%\ctx_scan_2000.dll" %%B\ >NUL
  IF EXIST "%SystemRoot%\ctx_scan_2000.ini" COPY /Y "%SystemRoot%\ctx_scan_2000.ini" %%B\ >NUL
  IF EXIST "%SYS%\CtxScsi.dll" COPY /Y "%SYS%\CtxScsi.dll" %%B\ >NUL
  REG EXPORT HKLM\SOFTWARE\Ctx %%B\Ctx-antes.reg >NUL 2>NUL
  REG EXPORT HKLM\SYSTEM\CurrentControlSet\Services\ohci1394 %%B\ohci1394-servico-antes.reg >NUL 2>NUL
  REG QUERY "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion" /v DevicePath > %%B\DevicePath-antes.txt 2>NUL
)

ECHO *** 2. Bibliotecas de execucao (so as que faltam) ***
FOR %%F IN ("%ORIG%runtime71\*.*" "%ORIG%runtime100\*.*") DO IF NOT EXIST "%SYS%\%%~nxF" COPY "%%F" "%SYS%\" >NUL

ECHO *** 3. Driver do scanner (ctxhp.inf "hp 815 mfp (1394)") ***
NET STOP stisvc >NUL 2>NUL
IF NOT EXIST C:\815mfp-driver MKDIR C:\815mfp-driver
COPY /Y "%ORIG%driver\ctxhp.inf" C:\815mfp-driver\ >NUL
COPY /Y "%ORIG%driver\CtxScsi.dll" C:\815mfp-driver\ >NUL
COPY /Y "%ORIG%driver\CtxScsi.dll" "%SYS%\" >NUL
REG ADD "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion" /v DevicePath /t REG_EXPAND_SZ /d "%%SystemRoot%%\inf;C:\815mfp-driver" /f >NUL

ECHO *** 4. Programas HP/Contex ***
XCOPY "%ORIG%software\Program Files\HP" "%ProgramFiles%\HP" /E /I /Y /Q
XCOPY "%ORIG%software\Program Files\Common Files\ctx" "%CommonProgramFiles%\ctx" /E /I /Y /Q
COPY /Y "%ORIG%software\WINDOWS\ctx_scan_2000.dll" "%SystemRoot%\" >NUL
IF NOT EXIST "%SystemRoot%\ctx_scan_2000.ini" COPY /Y "%ORIG%software\WINDOWS\ctx_scan_2000.ini" "%SystemRoot%\" >NUL
REGEDIT /S "%ORIG%software\registro-hp-jetimage.reg"
PUSHD "%CommonProgramFiles%\ctx"
CALL ctxcm_reg.bat
POPD
PUSHD "%ProgramFiles%\HP\JETimage"
CALL Ji_reg.bat
POPD
NET START stisvc >NUL 2>NUL

ECHO *** 5. FireWire a S100 (ohci1394s.sys + SidSpeed=0) ***
cscript //nologo "%ORIG%scripts\ohci_s100.vbs"
IF ERRORLEVEL 1 ECHO ATENCAO: o patch do FireWire NAO foi aplicado. Leia a mensagem acima.
cscript //nologo "%ORIG%scripts\sidspeed.vbs" 0

ECHO *** 6. JETimage: registro, ifl.dll corrigido e componentes COM ***
CALL "%ORIG%correcao-jetimage\corrigir-tudo-XP.bat"

ECHO.
ECHO Pronto. REINICIE o Windows com o scanner ligado e conectado.
ECHO Quando aparecer "Novo hardware encontrado", escolha instalar automaticamente.
ECHO Se nao achar o driver: Gerenciador de dispositivos > Atualizar driver > pasta C:\815mfp-driver
ECHO Se algum programa oferecer atualizacao de firmware, recuse.
PAUSE
