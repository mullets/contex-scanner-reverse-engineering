@echo off
rem Backup antes do teste com o kit de fabrica (copiar a pasta BACKUP para o Mac depois)
set B=%~dp0BACKUP
mkdir "%B%" 2>nul
copy /y %windir%\system32\drivers\scsiscan.sys "%B%\scsiscan_drivers.sys"
copy /y %windir%\system32\dllcache\scsiscan.sys "%B%\scsiscan_dllcache.sys"
copy /y %windir%\setupapi.log "%B%\setupapi_antes.log"
findstr /m /i "CmdSetId104d8" %windir%\inf\oem*.inf > "%B%\lista_oem_contex.txt"
for /f %%f in ('findstr /m /i "CmdSetId104d8" %windir%\inf\oem*.inf') do copy /y "%%f" "%B%\"
reg export "HKLM\SYSTEM\CurrentControlSet\Enum\SBP2" "%B%\enum_sbp2.reg" /y
reg export "HKLM\SYSTEM\CurrentControlSet\Control\Class\{6BDD1FC6-810F-11D0-BEC7-08002BE2092F}" "%B%\classe_imagem.reg" /y
if exist %windir%\system32\CtxScsi.dll copy /y %windir%\system32\CtxScsi.dll "%B%\CtxScsi_antigo.dll"
dir "%B%"
echo.
echo Backup pronto. Copie a pasta BACKUP tambem para o Mac (segunda copia).
pause
