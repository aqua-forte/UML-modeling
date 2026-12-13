@echo off
chcp 65001 > nul
if not exist bin mkdir bin
"C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /utf8output /out:bin\UniversityInfoSystem.exe src\*.cs
if %ERRORLEVEL% NEQ 0 (
    echo Compilation failed!
    exit /b %ERRORLEVEL%
)
echo Compilation succeeded: bin\UniversityInfoSystem.exe
bin\UniversityInfoSystem.exe --demo
