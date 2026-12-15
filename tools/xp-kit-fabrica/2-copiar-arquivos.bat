@echo off
rem Rodar SO depois do 1-backup.bat e com o scanner DESINSTALADO no Gerenciador e cabo FireWire desligado
copy /y "%~dp0CtxScsi.dll" %windir%\system32\
copy /y "%~dp0scsiscan.sys" %windir%\system32\dllcache\
copy /y "%~dp0scsiscan.sys" %windir%\system32\drivers\
echo.
echo Se o Windows pedir o CD do XP: Cancelar e depois Sim (manter os arquivos).
echo Depois REINICIE e confira a versao de drivers\scsiscan.sys = 5.00.2195.1
pause
