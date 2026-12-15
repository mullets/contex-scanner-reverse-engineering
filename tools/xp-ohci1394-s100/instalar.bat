@ECHO OFF
REM FireWire a S100 para o HP Designjet 815mfp (Contex). Rodar como Administrador.
REM Windows XP 32 bits: testado (15/dez/2026). Windows 7 32 bits com driver Legacy: experimental.
REM Windows 2000 e 64 bits: nao suportado (o script avisa e nao altera nada).
SETLOCAL
NET SESSION >NUL 2>&1
IF ERRORLEVEL 1 ( ECHO Rode como Administrador. & PAUSE & EXIT /B 1 )
cscript //nologo "%~dp0ohci_s100.vbs" conferir
IF ERRORLEVEL 1 ( PAUSE & EXIT /B 1 )
cscript //nologo "%~dp0ohci_s100.vbs"
IF ERRORLEVEL 1 ( PAUSE & EXIT /B 1 )
cscript //nologo "%~dp0sidspeed.vbs" 0
IF EXIST "%~dp0driver\ctxhp.inf" (
  IF NOT EXIST C:\815mfp-driver MKDIR C:\815mfp-driver
  COPY /Y "%~dp0driver\*.*" C:\815mfp-driver\ >NUL
  IF EXIST "%~dp0driver\CtxScsi.dll" COPY /Y "%~dp0driver\CtxScsi.dll" "%SystemRoot%\system32\" >NUL
  ECHO Driver do scanner copiado para C:\815mfp-driver
)
ECHO Pronto. Reinicie com o scanner ligado. Para desfazer: desfazer.bat
PAUSE
