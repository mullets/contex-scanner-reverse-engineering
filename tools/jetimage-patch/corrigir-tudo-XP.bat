@ECHO OFF
REM HP Designjet 815mfp - correcao completa no Windows XP SP3 32 bits (18/dez/2026)
REM 1 backup duplo  2 registro do JETimage  3 ifl.dll corrigido  4 componentes COM
REM 5 driver do scanner  6 FireWire a S100
SETLOCAL
SET ORIG=%~dp0
SET JI=%ProgramFiles%\HP\JETimage
SET CM=%CommonProgramFiles%\ctx
SET SYS=%SystemRoot%\system32
NET SESSION >NUL 2>&1
IF ERRORLEVEL 1 ( ECHO Rode este arquivo como Administrador. & PAUSE & EXIT /B 1 )
IF NOT EXIST "%JI%\JI.EXE" ( ECHO Nao achei o JETimage em "%JI%". Instale o pacote completo antes. & PAUSE & EXIT /B 1 )
ECHO Feche JETimage, WIDEsystem, Scanner Maintenance, SCANtest e Nextimage.
PAUSE
TASKKILL /IM ji.exe /F >NUL 2>NUL

ECHO.
ECHO *** 1. Backup duplo (C:\backup-815mfp-1 e -2) ***
FOR %%B IN (C:\backup-815mfp-1 C:\backup-815mfp-2) DO (
  IF NOT EXIST %%B MKDIR %%B
  REG EXPORT HKCU\Software\Ctx %%B\HKCU-Ctx-antes-jetimage.reg >NUL 2>NUL
  REG EXPORT HKLM\SOFTWARE\Ctx %%B\HKLM-Ctx-antes-jetimage.reg >NUL 2>NUL
  REG EXPORT HKLM\SYSTEM\CurrentControlSet\Services\ohci1394 %%B\ohci1394-servico-antes-jetimage.reg >NUL 2>NUL
  IF NOT EXIST %%B\ifl.dll.antes COPY /Y "%JI%\ifl.dll" %%B\ifl.dll.antes >NUL 2>NUL
)
ECHO    ok

ECHO.
ECHO *** 2. Registro do JETimage ***
REG QUERY "HKLM\SOFTWARE\Ctx\ji" /v Path >NUL 2>NUL
IF ERRORLEVEL 1 ( REGEDIT /S "%ORIG%jetimage\hklm-ctx.reg" & ECHO    HKLM\SOFTWARE\Ctx criado ) ELSE ( ECHO    HKLM\SOFTWARE\Ctx ja existe )
REG QUERY "HKCU\Software\Ctx\Ji\Appl\Printers" >NUL 2>NUL
IF ERRORLEVEL 1 (
  REG QUERY "HKCU\Software\Ctx\Ji\Appl" >NUL 2>NUL
  IF NOT ERRORLEVEL 1 REG COPY "HKCU\Software\Ctx\Ji\Appl" "HKCU\Software\Ctx\Ji\Appl-antes-correcao" /s /f >NUL
  IF NOT ERRORLEVEL 1 REG DELETE "HKCU\Software\Ctx\Ji\Appl" /f >NUL
  REGEDIT /S "%ORIG%jetimage\appl-fabrica.reg"
  ECHO    Configuracao de fabrica do JETimage aplicada ^(a anterior ficou em Appl-antes-correcao^)
) ELSE ( ECHO    Ji\Appl\Printers ja existe: configuracao mantida )
REG QUERY "HKCU\Software\Ctx\Ji\ifl\PrintOptions" >NUL 2>NUL
IF ERRORLEVEL 1 ( REGEDIT /S "%ORIG%jetimage\ifl-printoptions.reg" & ECHO    ifl\PrintOptions criado ) ELSE ( ECHO    ifl\PrintOptions ja existe )

ECHO.
ECHO *** 3. ifl.dll corrigido ***
IF NOT EXIST "%JI%\ifl.dll.orig" COPY /Y "%JI%\ifl.dll" "%JI%\ifl.dll.orig" >NUL
COPY /Y "%ORIG%jetimage\ifl.dll" "%JI%\ifl.dll" >NUL
FC /B "%ORIG%jetimage\ifl.dll" "%JI%\ifl.dll" >NUL
IF ERRORLEVEL 1 ( ECHO    ERRO: a copia do ifl.dll nao confere. ) ELSE ( ECHO    ok ^(original em ifl.dll.orig^) )

ECHO.
ECHO *** 4. Componentes COM (sempre a partir de Program Files) ***
IF EXIST "%USERPROFILE%\Desktop\HP-JETimage-815mfp" ECHO    ATENCAO: existe uma copia do JETimage na Area de Trabalho. Nao rode nada dela.
SET PATH=%JI%;%SYS%;%CM%;%PATH%
IF EXIST "%CM%" (
  PUSHD "%CM%"
  FOR %%F IN (CtxImageIOComp.dll CtxScannerComp.dll CtxImageTransferComp.dll CtxFilterComp.dll CtxPropertyInterfacesComp.dll CtxImageTransferCompps.dll CtxFilterCompps.dll CtxScannerCompps.dll) DO CALL :REG "%%F"
  POPD
)
PUSHD "%JI%"
FOR %%F IN (ctx_oj.ocx CtxViewerComp.dll CtxImageTransferComp.dll CtxFilterComp.dll CtxDataManagerComp.dll CtxViewerCompps.dll CtxImageTransferCompps.dll CtxFilterCompps.dll CtxDataManagerCompps.dll CtxImageIOComp.dll CtxPropertyInterfacesComp.dll CtxThumbnailReaderComp.dll) DO CALL :REG "%%F"
POPD

ECHO.
ECHO *** 5. Driver do scanner (ctxhp.inf "hp 815 mfp (1394)") ***
IF NOT EXIST C:\815mfp-driver MKDIR C:\815mfp-driver
COPY /Y "%ORIG%driver\ctxhp.inf" C:\815mfp-driver\ >NUL
COPY /Y "%ORIG%driver\CtxScsi.dll" C:\815mfp-driver\ >NUL
IF NOT EXIST "%SYS%\CtxScsi.dll" COPY /Y "%ORIG%driver\CtxScsi.dll" "%SYS%\" >NUL
REG QUERY "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion" /v DevicePath | FIND /I "815mfp-driver" >NUL
IF ERRORLEVEL 1 REG ADD "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion" /v DevicePath /t REG_EXPAND_SZ /d "%%SystemRoot%%\inf;C:\815mfp-driver" /f >NUL
ECHO    ok ^(pasta C:\815mfp-driver^)

ECHO.
ECHO *** 6. FireWire a S100 ***
cscript //nologo "%ORIG%scripts\ohci_patch.vbs"
IF ERRORLEVEL 1 ECHO    ATENCAO: o FireWire NAO foi alterado. Leia a mensagem acima.
cscript //nologo "%ORIG%scripts\sidspeed.vbs" 0

ECHO.
ECHO Pronto. Reinicie o Windows com o scanner ligado e abra o JETimage
ECHO por "%JI%\JI.EXE".
PAUSE
EXIT /B 0

:REG
IF NOT EXIST %1 GOTO :EOF
regsvr32 /s %1
IF ERRORLEVEL 1 ( ECHO    FALHOU: %~1 ) ELSE ( ECHO    ok: %~1 )
GOTO :EOF
