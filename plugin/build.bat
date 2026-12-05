@echo off
rem Builds Kingdom.dll with the portable VC++ 2010 x64 toolchain in ..\..\deps (same layout as KenshiKin).
rem Output: plugin\out\Kingdom.dll
setlocal
set "ROOT=%~dp0..\.."
set "VC=%ROOT%\deps\vc2010\vc_stdamd64\Program Files(64)\Microsoft Visual Studio 10.0\VC"
set "VCX86=%ROOT%\deps\vc2010\vc_stdx86\Program Files\Microsoft Visual Studio 10.0\VC"
set "SDK=%ROOT%\deps\vc2010\WinSDKBuild_amd64\Program Files\Microsoft SDKs\Windows\v7.1"
set "KLIB=%ROOT%\deps\KenshiLib\Include"
set "KLIBS=%ROOT%\deps\KenshiLib_Examples_deps\KenshiLib\Libraries"
set "BOOST=%ROOT%\deps\KenshiLib_Examples_deps\boost_1_60_0"

set "PATH=%VC%\bin\amd64;%PATH%"
set "INCLUDE=%VCX86%\include;%SDK%\Include;%KLIB%;%KLIB%\ogre;%BOOST%"
set "LIB=%VC%\lib\amd64;%SDK%\Lib\x64;%KLIBS%;%BOOST%\stage\lib"

cd /d "%~dp0"
if not exist out mkdir out
rem /GL + /LTCG are required (see KenshiKin's build.bat): &Class::method must resolve to the real function.
cl /nologo /c /O2 /GL /MD /EHsc /W3 /Zi /DNDEBUG /D_WINDOWS /D_USRDLL /DUNICODE /D_UNICODE /Foout\ /Fdout\Kingdom_cl.pdb Kingdom.cpp KingdomWeather.cpp || exit /b 1
link /nologo /DLL /LTCG /DEBUG /OPT:REF /OPT:ICF /OUT:out\Kingdom.dll /PDB:out\Kingdom.pdb out\Kingdom.obj out\KingdomWeather.obj KenshiLib.lib OgreMain_x64.lib user32.lib advapi32.lib || exit /b 1
echo Built %~dp0out\Kingdom.dll
rem Loader for games without RE_Kenshi (MyGUI plugin, see Loader.cpp). KenshiLib is delay-loaded: the
rem loader picks which KenshiLib.dll to load before the first call.
cl /nologo /c /O2 /MD /EHsc /W3 /DNDEBUG /D_WINDOWS /D_USRDLL /Foout\ Loader.cpp || exit /b 1
link /nologo /DLL /OUT:out\Kingdom_Loader.dll out\Loader.obj KenshiLib.lib delayimp.lib advapi32.lib /DELAYLOAD:KenshiLib.dll || exit /b 1
echo Built %~dp0out\Kingdom_Loader.dll
