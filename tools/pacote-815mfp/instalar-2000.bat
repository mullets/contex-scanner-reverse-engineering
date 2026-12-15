@ECHO OFF
REM HP Designjet 815mfp - instalacao no Windows 2000 SP4. Rodar como Administrador.
REM Sem JETimage (precisa do Visual C++ 2010, que nao roda no Windows 2000).
REM ATENCAO: a correcao de velocidade do FireWire (S100) para o Windows 2000 AINDA NAO EXISTE.
SETLOCAL
SET ORIG=%~dp0
SET SYS=%SystemRoot%\system32
ECHO Feche WIDEsystem, Scanner Maintenance e SCANtest.
PAUSE

ECHO *** 1. Backup duplo ***
FOR %%B IN (C:\backup-815mfp-1 C:\backup-815mfp-2) DO (
  IF NOT EXIST %%B MKDIR %%B
  IF EXIST "%SystemRoot%\ctx_scan_2000.dll" COPY /Y "%SystemRoot%\ctx_scan_2000.dll" %%B\ >NUL
  IF EXIST "%SYS%\CtxScsi.dll" COPY /Y "%SYS%\CtxScsi.dll" %%B\ >NUL
  IF EXIST "%SYS%\drivers\ohci1394.sys" COPY /Y "%SYS%\drivers\ohci1394.sys" %%B\ >NUL
  IF EXIST "%SYS%\drivers\1394bus.sys" COPY /Y "%SYS%\drivers\1394bus.sys" %%B\ >NUL
)

ECHO *** 2. Bibliotecas de execucao (so as que faltam) ***
FOR %%F IN ("%ORIG%runtime71\*.*") DO IF NOT EXIST "%SYS%\%%~nxF" COPY "%%F" "%SYS%\" >NUL

ECHO *** 3. Driver do scanner ***
IF NOT EXIST C:\815mfp-driver MKDIR C:\815mfp-driver
COPY /Y "%ORIG%driver\ctxhp.inf" C:\815mfp-driver\ >NUL
COPY /Y "%ORIG%driver\CtxScsi.dll" C:\815mfp-driver\ >NUL
COPY /Y "%ORIG%driver\CtxScsi.dll" "%SYS%\" >NUL

ECHO *** 4. WIDEsystem, Scanner Maintenance e SCANtest6 ***
FOR %%D IN (WIDEsystem "Scanner Maintenance" SCANtest6) DO XCOPY "%ORIG%software\Program Files\HP\%%~D" "%ProgramFiles%\HP\%%~D" /E /I /Y /Q
IF NOT EXIST "%CommonProgramFiles%\ctx" MKDIR "%CommonProgramFiles%\ctx"
COPY /Y "%ORIG%software\Program Files\Common Files\ctx\CtxScannerComp*.dll" "%CommonProgramFiles%\ctx\" >NUL
COPY /Y "%ORIG%software\WINDOWS\ctx_scan_2000.dll" "%SystemRoot%\" >NUL
IF NOT EXIST "%SystemRoot%\ctx_scan_2000.ini" COPY /Y "%ORIG%software\WINDOWS\ctx_scan_2000.ini" "%SystemRoot%\" >NUL
REGEDIT /S "%ORIG%software\registro-hp-jetimage.reg"
regsvr32 /s "%CommonProgramFiles%\ctx\CtxScannerComp.dll"
regsvr32 /s "%CommonProgramFiles%\ctx\CtxScannerCompps.dll"

ECHO.
ECHO Pronto. Copias do ohci1394.sys e 1394bus.sys deste Windows ficaram em C:\backup-815mfp-1:
ECHO mande esses dois arquivos para preparar a correcao de velocidade do Windows 2000.
ECHO Driver do scanner: Gerenciador de dispositivos > Atualizar driver > pasta C:\815mfp-driver
PAUSE
