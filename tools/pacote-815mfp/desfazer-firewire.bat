@ECHO OFF
REM Volta o servico ohci1394 para o ohci1394.sys original da Microsoft.
cscript //nologo "%~dp0scripts\ohci_s100.vbs" desfazer
PAUSE
