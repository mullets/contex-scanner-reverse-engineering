@echo off
rem Volta o scsiscan.sys original a partir da pasta BACKUP
set B=%~dp0BACKUP
copy /y "%B%\scsiscan_dllcache.sys" %windir%\system32\dllcache\scsiscan.sys
copy /y "%B%\scsiscan_drivers.sys" %windir%\system32\drivers\scsiscan.sys
echo Original restaurado. Reinicie, desinstale o scanner e reinstale o ctxwia.inf (Com disco).
pause
