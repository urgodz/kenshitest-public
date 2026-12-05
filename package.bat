@echo off
rem Builds the plugin and assembles dist\Kingdom\ = the folder to copy into [Kenshi]\mods\
setlocal
cd /d "%~dp0"
call plugin\build.bat || exit /b 1
set "D=dist\Kingdom"
if exist "%D%" rmdir /s /q "%D%"
mkdir "%D%"
copy /y plugin\out\Kingdom.dll "%D%\" >nul
copy /y plugin\out\Kingdom_Loader.dll "%D%\" >nul
copy /y Kingdom.mod "%D%\" >nul
copy /y RE_Kenshi.json "%D%\" >nul
copy /y LICENSE "%D%\" >nul
copy /y README.md "%D%\" >nul
rem KenshiLib (RE_Kenshi 0.3.5's build, GPLv3) and the address table of the stock Steam 1.0.68 build,
rem named as KenshiLib expects it (see KenshiKin's tools\README.md).
copy /y ..\deps\re_release\install\KenshiLib.dll "%D%\" >nul || exit /b 1
mkdir "%D%\rva\RE_Kenshi\RVAs"
copy /y tools\rva\Steam_1.0.68.br "%D%\rva\RE_Kenshi\RVAs\Steam_1.0.65.br" >nul
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\make_gui_xml.ps1" -Dir "%~dp0%D%" || exit /b 1
echo Package ready: %~dp0%D%
