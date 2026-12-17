@echo off
rem ============================================================
rem  Cherry Cosmetics - Build-Starter (ersetzt den Gradle-Wrapper)
rem  Laedt Gradle bei Bedarf selbst herunter und installiert,
rem  falls noetig, Java 21 (Temurin) per winget.
rem  Aufruf:  gradlew.bat build      (ohne Angabe wird "build" genutzt)
rem ============================================================
setlocal EnableExtensions
cd /d "%~dp0"
set "GRADLE_VER=9.2.0"
set "DIST=%~dp0.gradle-dist"
set "GRADLE_BAT=%DIST%\gradle-%GRADLE_VER%\bin\gradle.bat"

call :findjdk
if not defined JDK_OK (
  echo.
  echo Java 21 JDK nicht gefunden. Installiere "Temurin 21" mit winget ...
  winget install -e --id EclipseAdoptium.Temurin.21.JDK --accept-package-agreements --accept-source-agreements
  call :findjdk
)
if not defined JDK_OK (
  echo.
  echo FEHLER: Java 21 JDK wurde nicht gefunden und konnte nicht installiert werden.
  echo Bitte "Temurin 21 JDK" von https://adoptium.net installieren und dann nochmal starten.
  exit /b 1
)

if not exist "%GRADLE_BAT%" (
  echo.
  echo Lade Gradle %GRADLE_VER% herunter ^(einmalig, ca. 130 MB^) ...
  if not exist "%DIST%" mkdir "%DIST%"
  powershell -NoProfile -ExecutionPolicy Bypass -Command "$ProgressPreference='SilentlyContinue'; [Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -UseBasicParsing -Uri 'https://services.gradle.org/distributions/gradle-%GRADLE_VER%-bin.zip' -OutFile '%DIST%\gradle.zip'; Expand-Archive -Force -Path '%DIST%\gradle.zip' -DestinationPath '%DIST%'"
)
if not exist "%GRADLE_BAT%" (
  echo.
  echo FEHLER: Gradle konnte nicht heruntergeladen werden. Internetverbindung pruefen.
  exit /b 1
)

set "ARGS=%*"
if "%ARGS%"=="" set "ARGS=build"
call "%GRADLE_BAT%" %ARGS%
exit /b %errorlevel%

:findjdk
set "JDK_OK="
javac -version 2>&1 | findstr /C:"javac 21" >nul && set "JDK_OK=1"
if defined JDK_OK exit /b 0
for /d %%D in ("%ProgramFiles%\Eclipse Adoptium\jdk-21*") do (
  if exist "%%D\bin\javac.exe" (
    set "JAVA_HOME=%%D"
    set "PATH=%%D\bin;%PATH%"
    set "JDK_OK=1"
  )
)
exit /b 0
